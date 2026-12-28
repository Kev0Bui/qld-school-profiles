"""Download state school annual report PDFs politely.

The brief's URL template:
    https://{subdomain}.eq.edu.au/supportandresources/formsanddocuments/annualreports/annual-report-{YEAR}.pdf

Many schools serve the same file from the `www.` host too. We try both and
record whichever returns a PDF. Every miss is logged so we can inspect them
individually rather than silently skipping schools.

Two input modes:
- ``--from-samples docs/samples.json`` (default): the 15-school sample set
  used for parser development.
- ``--from-directory data/directory.json``: every state school in the
  directory whose website is an ``.eq.edu.au`` host. Used by the full-run
  GitHub Action.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from pipeline.config import DATA_DIR
from pipeline.http_client import DisallowedByRobotsError, PoliteClient

log = logging.getLogger("pipeline.fetch_reports")

FIRST_YEAR = 2023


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
    fetched_at: str | None = None
    error: str | None = None


def years_due(today: date) -> tuple[int, ...]:
    """Every report year from ``FIRST_YEAR`` to the latest one due.

    Reports are due by 30 June of the next year, and the 2024 and 2025 ones we checked were
    all made that June. Asking from 1 July avoids months of requests for missing reports.
    """
    latest = today.year - (1 if today.month >= 7 else 2)
    return tuple(range(FIRST_YEAR, latest + 1))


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
                fetched_at=result.fetched_at,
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
    """Shape used by docs/samples.json: {"schools": [{centre_code, name, subdomain}, ...]}."""
    doc = json.loads(path.read_text())
    return doc["schools"]


def load_directory_state_schools(path: Path) -> list[dict]:
    """Every state school in directory.json whose website is an eq.edu.au host.

    Returns the same shape fetch_one expects: centre_code, name, subdomain.
    Schools whose website doesn't yield a subdomain are dropped and logged;
    those are counted in the attempt log so nothing is silently skipped.
    """
    directory = json.loads(path.read_text())
    out: list[dict] = []
    dropped = 0
    for school in directory:
        if school.get("sector") != "state":
            continue
        sub = subdomain_from_website(school.get("website") or "")
        if not sub:
            dropped += 1
            log.warning(
                "no eq.edu.au subdomain for %s %s (website=%r); skipping",
                school.get("centre_code"),
                school.get("name"),
                school.get("website"),
            )
            continue
        out.append(
            {
                "centre_code": school["centre_code"],
                "name": school["name"],
                "subdomain": sub,
            }
        )
    log.info(
        "directory: %d state schools, %d with eq.edu.au subdomain, %d dropped",
        sum(1 for s in directory if s.get("sector") == "state"),
        len(out),
        dropped,
    )
    return out


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s | %(message)s",
    )
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group()
    src.add_argument(
        "--from-samples",
        type=Path,
        help="Path to docs/samples.json (small set used for parser development).",
    )
    src.add_argument(
        "--from-directory",
        type=Path,
        help="Path to data/directory.json; fetches every state school with an "
        "eq.edu.au subdomain. Used by the full-run GitHub Action.",
    )
    parser.add_argument(
        "--years",
        type=int,
        nargs="+",
        help=f"Years to fetch (default: every year due so far, from {FIRST_YEAR}).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Only fetch this many schools (useful for CI smoke tests).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="Output log path (default depends on mode).",
    )
    # Back-compat: a single positional arg = samples path (older callers).
    parser.add_argument("positional", nargs="?", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv or sys.argv[1:])

    years = tuple(args.years) if args.years else years_due(date.today())

    if args.from_directory:
        schools = load_directory_state_schools(args.from_directory)
        default_out = DATA_DIR / "full_reports_log.json"
        mode_label = f"directory:{args.from_directory.name}"
    else:
        samples_path = args.from_samples or args.positional or Path("docs/samples.json")
        schools = load_samples(samples_path)
        default_out = DATA_DIR / "sample_reports_log.json"
        mode_label = f"samples:{samples_path.name}"

    if args.limit and args.limit > 0:
        schools = schools[: args.limit]
        log.info("limited to first %d schools", len(schools))

    out_path = args.out or default_out

    log.info("fetching %d schools × %d years (mode=%s)", len(schools), len(years), mode_label)

    attempts: list[ReportAttempt] = []
    with PoliteClient() as client:
        for i, school in enumerate(schools, start=1):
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
            if i % 50 == 0:
                log.info("progress: %d/%d schools processed", i, len(schools))

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": mode_label,
        "years": list(years),
        "attempts": [asdict(a) for a in attempts],
    }
    out_path.write_text(json.dumps(report, indent=2))
    log.info("wrote %s", out_path)

    ok = sum(1 for a in attempts if a.ok)
    log.info("summary: %d/%d reports retrieved", ok, len(attempts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
