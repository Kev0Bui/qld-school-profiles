"""Discover and download the current Queensland school directory from the
Queensland Open Data Portal (CKAN).

Design notes:

- We do not hardcode resource URLs — `package_show` finds current resources.
- The direct file-download URLs on data.qld.gov.au are fronted by CloudFront
  with AWS WAF bot-challenges that return HTTP 202 to non-browser clients.
  The CKAN Action API (including `datastore_search`) is not challenged, so we
  read tabular resources through the datastore API instead. Provenance still
  records the underlying CSV resource URL so viewers can download it manually.

Outputs:
- data/directory.json     — one record per school, normalised field names
- data/sources.json       — provenance for every CKAN resource used
- data/raw_directory/*.json — per-dataset raw payload for inspection
"""

from __future__ import annotations

import json
import logging
import sys
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pipeline.config import CKAN_BASE, DATA_DIR, DIRECTORY_DATASETS
from pipeline.http_client import PoliteClient

log = logging.getLogger("pipeline.fetch_directory")

DATASTORE_PAGE_SIZE = 1000


@dataclass(slots=True)
class ResourceRef:
    dataset_id: str
    dataset_title: str
    resource_id: str
    resource_name: str
    url: str  # the official downloadable file URL (may be WAF-blocked)
    format: str
    last_modified: str | None
    created: str | None
    license_id: str | None
    license_title: str | None
    license_url: str | None
    access_method: str = "datastore_search"
    api_url: str | None = None
    row_count: int | None = None
    fetched_at: str | None = None


@dataclass(slots=True)
class DirectoryRecord:
    centre_code: str
    name: str
    sector: str  # state | catholic | independent | other
    sector_raw: str
    centre_type: str
    status: str
    low_year: str
    high_year: str
    school_phase: str  # primary | secondary | p-12 | special | combined | other
    website: str | None
    phone: str | None
    address_line1: str
    address_line2: str
    address_line3: str
    postcode: str | None
    region: str | None
    local_government_area: str | None
    latitude: float | None
    longitude: float | None
    remoteness: str | None
    source_dataset: str
    source_resource_id: str
    extras: dict[str, Any] = field(default_factory=dict)


def _parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _str(v: Any) -> str:
    if v is None:
        return ""
    return str(v).strip()


def _float_or_none(v: Any) -> float | None:
    s = _str(v)
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _normalise_website(raw: str) -> str | None:
    s = _str(raw).lower()
    if not s:
        return None
    if s.startswith(("http://", "https://")):
        return s
    return f"https://{s}"


def _classify_sector(centre_type: str, non_state_sector: str) -> str:
    """State vs Catholic vs Independent. Any centre_type not explicitly non-state
    is treated as state — covers 'State School', 'State High School', 'Special
    School', 'Specific Purpose School', etc."""
    ct = centre_type.strip().lower()
    nss = non_state_sector.strip().lower()
    if "non-state" in ct or "non state" in ct:
        if "catholic" in nss:
            return "catholic"
        if "independent" in nss:
            return "independent"
        return "independent"  # best guess when sub-sector is blank
    if ct:
        return "state"
    # Absent centre_type → fall back on non-state-sector field
    if "catholic" in nss:
        return "catholic"
    if "independent" in nss:
        return "independent"
    return "other"


def _year_rank(year: str) -> int | None:
    """Map year-level labels to a rank; -1 for early childhood, 0 for Prep,
    N for Year N. Returns None if unrecognised."""
    s = year.strip().lower()
    if not s:
        return None
    if "early childhood" in s or "kindy" in s or "pre-prep" in s or "pre prep" in s:
        return -1
    if "prep" in s:
        return 0
    for n in range(12, 0, -1):  # match "Year 12" before "Year 1"
        if f"year {n}" == s or s.endswith(f"year {n}"):
            return n
    return None


def _classify_phase(low: str, high: str, centre_type: str) -> str:
    """primary | secondary | p-12 | special | combined."""
    ct = centre_type.lower()
    if "special" in ct or "specific purpose" in ct:
        return "special"
    lo = _year_rank(low)
    hi = _year_rank(high)
    if lo is None or hi is None:
        return "combined"
    # Primary: starts at/before Prep, ends at Year 6 or 7
    if lo <= 0 and 6 <= hi <= 7:
        return "primary"
    # Secondary: starts at Year 7+ (typically 7 or 8), ends at Year 10, 11 or 12
    if lo >= 7 and hi >= 10:
        return "secondary"
    # P-12: starts at/before Prep, ends at Year 12
    if lo <= 0 and hi == 12:
        return "p-12"
    return "combined"


def _pick_resource(package: dict[str, Any]) -> dict[str, Any] | None:
    """Pick the most recently modified CSV/XLSX resource."""
    tabular = [
        r
        for r in package.get("resources", [])
        if (r.get("format") or "").strip().upper() in {"CSV", "XLSX"}
    ]
    if not tabular:
        return None

    def key(r: dict[str, Any]) -> datetime:
        return (
            _parse_dt(r.get("last_modified"))
            or _parse_dt(r.get("created"))
            or datetime.min
        )

    return sorted(tabular, key=key, reverse=True)[0]


def fetch_package(client: PoliteClient, dataset_id: str) -> dict[str, Any]:
    url = f"{CKAN_BASE}/package_show?id={dataset_id}"
    result = client.fetch(url, use_cache=False)
    if result.status != 200:
        raise RuntimeError(f"package_show {dataset_id} → HTTP {result.status}")
    payload = json.loads(result.content)
    if not payload.get("success"):
        raise RuntimeError(f"package_show {dataset_id} returned success=false")
    return payload["result"]


def datastore_pages(
    client: PoliteClient, resource_id: str, page_size: int = DATASTORE_PAGE_SIZE
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Fetch all records from a CKAN datastore resource. Returns (records, fields)."""
    records: list[dict[str, Any]] = []
    fields: list[dict[str, Any]] = []
    offset = 0
    while True:
        url = (
            f"{CKAN_BASE}/datastore_search"
            f"?resource_id={resource_id}&limit={page_size}&offset={offset}"
        )
        result = client.fetch(url, use_cache=False)
        if result.status != 200:
            raise RuntimeError(f"datastore_search → HTTP {result.status}")
        payload = json.loads(result.content)
        if not payload.get("success"):
            # No datastore available for this resource — surface clearly.
            err = payload.get("error", {}).get("message", "unknown datastore error")
            raise RuntimeError(f"datastore_search failed: {err}")
        res = payload["result"]
        if not fields:
            fields = res.get("fields", [])
        page = res.get("records", [])
        records.extend(page)
        if len(page) < page_size:
            break
        offset += page_size
        if offset > 100_000:  # hard safety stop
            raise RuntimeError("datastore pagination runaway (>100k rows)")
    return records, fields


def normalise_record(
    row: dict[str, Any],
    dataset_id: str,
    resource_id: str,
) -> DirectoryRecord | None:
    """Map one CKAN row to the site's directory schema. Returns None for blank rows."""
    centre_code = _str(row.get("Centre Code"))
    name = _str(row.get("Centre Name"))
    if not centre_code or not name:
        return None
    centre_type = _str(row.get("Centre Type"))
    status = _str(row.get("Centre Status"))
    non_state_sector = _str(row.get("Non-State Sector"))
    low = _str(row.get("Official Low Year Level"))
    high = _str(row.get("Official High Year Level"))

    return DirectoryRecord(
        centre_code=centre_code,
        name=unicodedata.normalize("NFC", name),
        sector=_classify_sector(centre_type, non_state_sector),
        sector_raw=non_state_sector or centre_type,
        centre_type=centre_type,
        status=status,
        low_year=low,
        high_year=high,
        school_phase=_classify_phase(low, high, centre_type),
        website=_normalise_website(_str(row.get("Internet Site"))),
        phone=_str(row.get("Phone Number")) or None,
        address_line1=_str(row.get("Actual Address Line 1")),
        address_line2=_str(row.get("Actual Address Line 2")),
        address_line3=_str(row.get("Actual Address Line 3")),
        postcode=_str(row.get("Actual Address Post Code")) or None,
        region=_str(row.get("Education Geographic Region")) or None,
        local_government_area=_str(row.get("Local Government Area")) or None,
        latitude=_float_or_none(row.get("Latitude")),
        longitude=_float_or_none(row.get("Longitude")),
        remoteness=_str(row.get("Remoteness Area")) or None,
        source_dataset=dataset_id,
        source_resource_id=resource_id,
    )


def discover_and_download(
    client: PoliteClient,
) -> tuple[dict[str, ResourceRef], dict[str, list[dict[str, Any]]]]:
    picks: dict[str, ResourceRef] = {}
    raw: dict[str, list[dict[str, Any]]] = {}
    for dataset_id in DIRECTORY_DATASETS:
        log.info("package_show: %s", dataset_id)
        pkg = fetch_package(client, dataset_id)
        latest = _pick_resource(pkg)
        if latest is None:
            log.warning("no tabular resource for dataset %s — skipping", dataset_id)
            continue
        ref = ResourceRef(
            dataset_id=dataset_id,
            dataset_title=pkg.get("title", ""),
            resource_id=latest["id"],
            resource_name=latest.get("name") or "",
            url=latest["url"],
            format=(latest.get("format") or "").upper(),
            last_modified=latest.get("last_modified"),
            created=latest.get("created"),
            license_id=pkg.get("license_id"),
            license_title=pkg.get("license_title"),
            license_url=pkg.get("license_url"),
            api_url=(
                f"{CKAN_BASE}/datastore_search?resource_id={latest['id']}"
            ),
        )
        log.info(
            "  → %s [%s], last_modified=%s",
            ref.resource_name,
            ref.format,
            ref.last_modified,
        )
        try:
            records, _fields = datastore_pages(client, ref.resource_id)
        except RuntimeError as exc:
            log.warning("    datastore unavailable (%s) — recording metadata only", exc)
            picks[dataset_id] = ref
            continue
        ref.row_count = len(records)
        ref.fetched_at = datetime.now(timezone.utc).isoformat()
        raw[dataset_id] = records
        picks[dataset_id] = ref
        log.info("    %d rows via datastore API", len(records))
    return picks, raw


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s | %(message)s"
    )
    argv = argv or sys.argv[1:]
    out_dir = Path(argv[0]) if argv else DATA_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    with PoliteClient() as client:
        picks, raw = discover_and_download(client)

    raw_dir = out_dir / "raw_directory"
    raw_dir.mkdir(parents=True, exist_ok=True)
    for dataset_id, records in raw.items():
        (raw_dir / f"{dataset_id}.json").write_text(json.dumps(records, indent=2))
        log.info("wrote %s", raw_dir / f"{dataset_id}.json")

    # Normalise the main state-and-non-state-school-details into directory.json.
    # (The other two datasets are kept as raw — geographic KMLs and non-state XLSX
    # need separate handling in later milestones.)
    primary_id = "state-and-non-state-school-details"
    directory: list[dict[str, Any]] = []
    if primary_id in raw and primary_id in picks:
        resource_id = picks[primary_id].resource_id
        for row in raw[primary_id]:
            rec = normalise_record(row, primary_id, resource_id)
            if rec is None:
                continue
            directory.append(asdict(rec))
        log.info("normalised %d directory records from %s", len(directory), primary_id)

    (out_dir / "directory.json").write_text(json.dumps(directory, indent=2))
    log.info("wrote %s", out_dir / "directory.json")

    sources = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "datasets": {ds: asdict(ref) for ds, ref in picks.items()},
    }
    (out_dir / "sources.json").write_text(json.dumps(sources, indent=2))
    log.info("wrote %s", out_dir / "sources.json")

    # Quick summary
    by_sector: dict[str, int] = {}
    by_phase: dict[str, int] = {}
    by_status: dict[str, int] = {}
    for d in directory:
        by_sector[d["sector"]] = by_sector.get(d["sector"], 0) + 1
        by_phase[d["school_phase"]] = by_phase.get(d["school_phase"], 0) + 1
        by_status[d["status"]] = by_status.get(d["status"], 0) + 1
    log.info("summary — sectors: %s", by_sector)
    log.info("summary — phases: %s", by_phase)
    log.info("summary — statuses: %s", by_status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
