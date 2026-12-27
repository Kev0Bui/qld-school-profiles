"""Catholic and independent school enrolments, from the regulator's open data.

The Non-State Schools Accreditation Board counts full-time students at every campus on
the last Friday of February and publishes the last five years as a spreadsheet. The
Queensland Open Data Portal lists the same dataset, but its links and its own copy are
out of date, so the files are found through the Board's open data page.

The count is per campus and a parent thinks in schools, so campuses are added up. The
Board's school details file says which school each campus belongs to.

Output: ``data/nonstate_enrolments.json``. If anything about the download looks wrong,
the last run's file is kept.
"""

from __future__ import annotations

import html
import io
import json
import logging
import re
import sys
from collections import defaultdict
from datetime import datetime
from typing import Any
from urllib.parse import urljoin

import openpyxl

from pipeline.config import DATA_DIR
from pipeline.fetch_directory import fetch_package
from pipeline.http_client import FetchResult, PoliteClient

log = logging.getLogger("pipeline.fetch_enrolments")

OPEN_DATA_PAGE = (
    "https://nssab.qld.edu.au/resources-and-publications/data-and-reports/open-data"
)
# The portal's entry for this dataset, which carries its licence.
PORTAL_DATASET = "non-state-school-enrolment-information"
ENROLMENTS_LINK = "Non-state school full-time enrolments"
CAMPUSES_LINK = "Non-state schools details"

OUT_PATH = DATA_DIR / "nonstate_enrolments.json"

# Counts of 1 to 4 are published as "<5", as the Department does in annual reports.
SUPPRESS_BELOW = 5
# Fewer of the directory's schools than this having figures means something has changed.
MIN_COVERAGE = 0.9

# "Year 7 female" → "Year 7". The two ungraded groups also split by age and type.
_COUNT_COLUMN = re.compile(
    r"(Prep|Year \d+|Primary ungraded|Secondary ungraded)\b.* (?:male|female|unspecified)"
)
YEAR_LEVELS = [
    "Prep",
    *(f"Year {n}" for n in range(1, 7)),
    "Primary ungraded",
    *(f"Year {n}" for n in range(7, 13)),
    "Secondary ungraded",
]


def _code(value: Any) -> str | None:
    """A centre code as the directory writes it, or None for a campus without one."""
    code = str(value or "").strip().lstrip("0")
    return None if code in ("", "n/a") else code


def _text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def read_sheet(content: bytes) -> list[dict[str, Any]]:
    sheet = openpyxl.load_workbook(io.BytesIO(content), data_only=True).worksheets[0]
    rows = sheet.iter_rows(values_only=True)
    header = [_text(cell) for cell in next(rows)]
    return [dict(zip(header, row, strict=True)) for row in rows if any(row)]


def find_file(page: str, link_text: str) -> tuple[str, str | None]:
    """The address and export date (ISO) of a dataset on the Board's open data page."""
    for row in re.findall(r"<tr\b.*?</tr>", page, re.S | re.I):
        for href, label in re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', row, re.S | re.I):
            label = _text(html.unescape(re.sub(r"<[^>]+>|\u200b", "", label)))
            if not label.lower().startswith(link_text.lower()):
                continue
            date = re.search(r"\b\d{1,2} [A-Z][a-z]+ 20\d\d\b", re.sub(r"<[^>]+>", " ", row))
            exported = (
                datetime.strptime(date[0], "%d %B %Y").date().isoformat() if date else None
            )
            return urljoin(OPEN_DATA_PAGE, html.unescape(href)), exported
    raise RuntimeError(f"no link to {link_text!r} on {OPEN_DATA_PAGE}")


def match_campuses(
    campuses: list[dict[str, Any]], directory_codes: set[str]
) -> tuple[dict[str, str], dict[str, str]]:
    """Which directory entry each campus belongs to: by campus code, and by school name.

    The name lookup is for campuses that have closed or never had a code. It only holds
    names that belong to one school, because unrelated schools can share a name.
    """
    sites: dict[str, set[str]] = defaultdict(set)
    names: dict[str, set[str]] = defaultdict(set)
    for row in campuses:
        school = _code(row["School centre code"])
        names[_text(row["School name"])].add(school)
        sites[school].add(_code(row["Site centre code"]))

    entry: dict[str, str] = {}
    for school, codes in sites.items():
        listed = codes & directory_codes
        if school in directory_codes:
            entry[school] = school
        elif len(listed) == 1:  # the directory lists the school under its campus's code
            entry[school] = next(iter(listed))

    by_code = {
        code: entry[school]
        for school, codes in sites.items()
        if school in entry
        for code in codes | {school}
        if code
    }
    by_name = {
        name: entry[next(iter(schools))]
        for name, schools in names.items()
        if len(schools) == 1 and next(iter(schools)) in entry
    }
    return by_code, by_name


def _publishable(count: int) -> int | str:
    return f"<{SUPPRESS_BELOW}" if 0 < count < SUPPRESS_BELOW else count


def build_enrolments(
    rows: list[dict[str, Any]], campuses: list[dict[str, Any]], directory_codes: set[str]
) -> dict[str, dict[str, Any]]:
    """Full-time students at each school, by census year and year level."""
    columns = {}
    for name in rows[0]:
        if re.search(r"\b(male|female|unspecified)$", name):
            match = _COUNT_COLUMN.fullmatch(name)
            if not match or match[1] not in YEAR_LEVELS:
                raise RuntimeError(f"unknown enrolment column {name!r}")
            columns[name] = match[1]
    if set(columns.values()) != set(YEAR_LEVELS):
        raise RuntimeError("enrolment columns don't cover every year level")

    by_code, by_name = match_campuses(campuses, directory_codes)
    counts: dict[str, dict[int, dict[str, int]]] = {}
    suburbs: dict[str, set[str]] = defaultdict(set)
    distance: set[str] = set()
    latest = max(int(row["Census year"]) for row in rows)
    unmatched: dict[str, int] = defaultdict(int)
    for row in rows:
        code, name = _code(row["Site centre code"]), _text(row["School"])
        school = by_code.get(code) or by_name.get(name)
        if not school:
            unmatched[name] += 1
            continue
        year = int(row["Census year"])
        levels = counts.setdefault(school, {}).setdefault(year, dict.fromkeys(YEAR_LEVELS, 0))
        students = 0
        for column, level in columns.items():
            levels[level] += int(row[column] or 0)
            students += int(row[column] or 0)
        if year == latest and students:
            if row["Delivery mode"] == "Distance":
                distance.add(school)
            if code != school:
                suburbs[school].add(_text(row["Site suburb"]))
    for name, n in sorted(unmatched.items()):
        log.info("not in the directory, left out: %s (%d rows)", name, n)

    schools = {}
    for school, by_year in sorted(counts.items()):
        years = sorted(by_year)
        schools[school] = {
            "years": years,
            "total": [_publishable(sum(by_year[y].values())) for y in years],
            "year_levels": [
                {
                    "year_level": level,
                    "values": [_publishable(by_year[y][level]) for y in years],
                }
                for level in YEAR_LEVELS
                if any(by_year[y][level] for y in years)
            ],
            "other_campuses": sorted(suburbs[school]),
            "distance_education": school in distance,
        }
    return schools


def _source(result: FetchResult, title: str, exported: str | None, package: dict) -> dict:
    return {
        "dataset_title": title,
        "url": result.url,
        "page_url": OPEN_DATA_PAGE,
        "sha256": result.sha256,
        "last_modified": exported,
        "fetched_at": result.fetched_at,
        "license_id": package.get("license_id"),
        "license_title": package.get("license_title"),
        "license_url": package.get("license_url"),
    }


def _get(client: PoliteClient, url: str) -> FetchResult:
    result = client.fetch(url, use_cache=False)
    if result.status != 200:
        raise RuntimeError(f"{url} → HTTP {result.status}")
    return result


def fetch(client: PoliteClient, directory_codes: set[str]) -> dict[str, Any]:
    package = fetch_package(client, PORTAL_DATASET)
    page = _get(client, OPEN_DATA_PAGE).content.decode("utf-8", "replace")
    sheets, sources = {}, {}
    for title in (ENROLMENTS_LINK, CAMPUSES_LINK):
        url, exported = find_file(page, title)
        result = _get(client, url)
        sheets[title] = read_sheet(result.content)
        sources[title] = _source(result, title, exported, package)

    schools = build_enrolments(sheets[ENROLMENTS_LINK], sheets[CAMPUSES_LINK], directory_codes)
    if len(schools) < MIN_COVERAGE * len(directory_codes):
        raise RuntimeError(f"figures for only {len(schools)} of {len(directory_codes)} schools")
    return {
        "source": sources[ENROLMENTS_LINK],
        "campus_source": sources[CAMPUSES_LINK],
        "schools": schools,
    }


def main() -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s | %(message)s"
    )
    directory = json.loads((DATA_DIR / "directory.json").read_text())
    codes = {s["centre_code"] for s in directory if s["sector"] != "state"}
    try:
        with PoliteClient() as client:
            data = fetch(client, codes)
    except Exception as exc:  # noqa: BLE001 — keep the rest of the refresh going
        kept = "keeping the last run's" if OUT_PATH.exists() else "there is no earlier run"
        log.warning("couldn't refresh non-state enrolments (%r); %s", exc, kept)
        return 0
    OUT_PATH.write_text(json.dumps(data, indent=2) + "\n")
    log.info("wrote enrolments for %d of %d schools", len(data["schools"]), len(codes))
    for code in sorted(codes - data["schools"].keys()):
        log.warning("no enrolments for %s", code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
