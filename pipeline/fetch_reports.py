"""Download state school annual report PDFs politely.

The brief's URL template:
    https://{subdomain}.eq.edu.au/supportandresources/formsanddocuments/annualreports/annual-report-{YEAR}.pdf

Many schools serve the same file from the `www.` host too. We try both and
record whichever returns a PDF. Every miss is logged so we can inspect them
individually rather than silently skipping schools.
"""

from __future__ import annotations

import json
import logging
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from pipeline.config import DATA_DIR
from pipeline.http_client import DisallowedByRobotsError, PoliteClient

log = logging.getLogger("pipeline.fetch_reports")

DEFAULT_YEARS: tuple[int, ...] = (2023, 2024, 2025)


@dataclass(slots=True)
class ReportAttempt:
    centre_code: str
    school_name: str
    year: int
    subdomain: str
    url: str
    status: int | None
    sha256: str | None
    content_type: str
    bytes_len: int
    from_cache: bool
    ok: bool
    error: str | None = None


def subdomain_from_website(website: str) -> str | None:
    """`https://www.brisbaneshs.eq.edu.au` → `brisbaneshs`."""
    if not website:
        return None
    host = urlparse(website).netloc.lower()
    if not host.endswith(".eq.edu.au"):
        return None
    label = host[: -len(".eq.edu.au")]
    if label.startswith("www."):
        label = label[4:]
    return label or None


def candidate_urls(subdomain: str, year: int) -> list[str]:
    tail = (
        f"/supportandresources/formsanddocuments/annualreports/"
        f"annual-report-{year}.pdf"
    )
    return [
        f"https://{subdomain}.eq.edu.au{tail}",
        f"https://www.{subdomain}.eq.edu.au{tail}",
    ]


def fetch_one(
    client: PoliteClient, centre_code: str, name: str, subdomain: str, year: int
) -> ReportAttempt:
    last_error: str | None = None
    last_status: int | None = None
    last_url = ""
    for url in candidate_urls(subdomain, year):
        last_url = url
        try:
            result = client.fetch(url)
        except DisallowedByRobotsError as exc:
            last_error = f"robots.txt: {exc}"
            continue
        except Exception as exc:  # noqa: BLE001 — want full visibility in M1
            last_error = f"{type(exc).__name__}: {exc}"
            continue
        last_status = result.status
        if result.status == 200 and result.content_type.startswith("application/pdf"):
            return ReportAttempt(
                centre_code=centre_code,
                school_name=name,
                year=year,
                subdomain=subdomain,
                url=url,
                status=result.status,
                sha256=result.sha256,
                content_type=result.content_type,
                bytes_len=len(result.content),
                from_cache=result.from_cache,
                ok=True,
            )
        # Non-PDF 200 is probably an HTML "not found" page.
        if result.status == 200:
            last_error = f"content-type {result.content_type!r}, not a PDF"
        else:
            last_error = f"HTTP {result.status}"
    return ReportAttempt(
        centre_code=centre_code,
        school_name=name,
        year=year,
        subdomain=subdomain,
        url=last_url,
        status=last_status,
        sha256=None,
        content_type="",
        bytes_len=0,
        from_cache=False,
        ok=False,
        error=last_error,
    )


def load_samples(path: Path) -> list[dict]:
    doc = json.loads(path.read_text())
    return doc["schools"]


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s | %(message)s",
    )
    argv = argv or sys.argv[1:]
    samples_path = Path(argv[0]) if argv else Path("docs/samples.json")
    years = DEFAULT_YEARS

    samples = load_samples(samples_path)
    log.info("fetching %d schools × %d years", len(samples), len(years))

    attempts: list[ReportAttempt] = []
    with PoliteClient() as client:
        for school in samples:
            subdomain = school["subdomain"]
            for year in years:
                attempt = fetch_one(
                    client,
                    school["centre_code"],
                    school["name"],
                    subdomain,
                    year,
                )
                attempts.append(attempt)
                if attempt.ok:
                    log.info(
                        "  OK  %s %d  %s  (%d bytes%s)",
                        school["centre_code"],
                        year,
                        subdomain,
                        attempt.bytes_len,
                        ", cached" if attempt.from_cache else "",
                    )
                else:
                    log.warning(
                        "  MISS %s %d  %s  %s",
                        school["centre_code"],
                        year,
                        subdomain,
                        attempt.error,
                    )

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "samples": samples_path.name,
        "years": list(years),
        "attempts": [asdict(a) for a in attempts],
    }
    out_path = DATA_DIR / "sample_reports_log.json"
    out_path.write_text(json.dumps(report, indent=2))
    log.info("wrote %s", out_path)

    ok = sum(1 for a in attempts if a.ok)
    log.info("summary: %d/%d reports retrieved", ok, len(attempts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
