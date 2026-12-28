"""Merge directory.json + parsed/*.json into per-school site data,
and write a human-readable coverage report.

Outputs:
- ``data/site/schools/{centre_code}.json`` — one record per school, used by the
  Astro site. For state schools this includes every parsed report, and
  for Catholic and independent schools up to 5 years of enrolments.
- ``data/site/index.json`` — slim list for the home page (name, sector, phase,
  suburb, lat/lng, website).
- ``data/site/compare.json`` — each school's latest figures, for the compare page.
- ``data/coverage.md`` — per-year parse status breakdown and per-field fill rate.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import shutil
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from pipeline.compare import build_comparison
from pipeline.config import DATA_DIR, REPO_ROOT
from pipeline.insights import build_enrolment_insights, build_insights
from pipeline.key_figures import build_key_figures
from pipeline.look_into import build_look_into, typical_ranges

log = logging.getLogger("pipeline.build_site_data")

PARSED_DIR = DATA_DIR / "parsed"
SITE_DIR = DATA_DIR / "site"
SITE_SCHOOLS_DIR = SITE_DIR / "schools"
ENROLMENTS_PATH = DATA_DIR / "nonstate_enrolments.json"
SITE_SRC_DATA = REPO_ROOT / "site" / "src" / "data"


def slugify(name: str) -> str:
    """Site-safe slug derived from the school name."""
    s = unicodedata.normalize("NFKD", name)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = s.strip("-")
    return s or "school"


def _load_parsed_for(centre_code: str) -> list[dict]:
    folder = PARSED_DIR / centre_code
    if not folder.exists():
        return []
    reports: list[dict] = []
    for p in sorted(folder.glob("*.json")):
        reports.append(json.loads(p.read_text()))
    return reports


def build() -> dict:
    directory = json.loads((DATA_DIR / "directory.json").read_text())
    sources = json.loads((DATA_DIR / "sources.json").read_text())
    enrolments = json.loads(ENROLMENTS_PATH.read_text())
    sources["datasets"]["non-state-school-enrolments"] = enrolments["source"]
    SITE_SCHOOLS_DIR.mkdir(parents=True, exist_ok=True)

    # Drop any stale per-school JSONs for schools that have left the directory.
    current_codes = {s["centre_code"] for s in directory}
    for f in SITE_SCHOOLS_DIR.glob("*.json"):
        if f.stem not in current_codes:
            f.unlink()
            log.info("removed stale %s", f.name)

    parsed = {
        s["centre_code"]: _load_parsed_for(s["centre_code"])
        for s in directory
        if s["sector"] == "state"
    }
    ranges = typical_ranges(
        [(s, parsed[s["centre_code"]]) for s in directory if s["sector"] == "state"]
    )

    index: list[dict] = []
    comparisons: list[dict] = []
    for school in directory:
        reports = parsed.get(school["centre_code"], [])
        latest = max(reports, key=lambda r: r["year"]) if reports else None
        record = {
            **school,
            "slug": slugify(school["name"]),
            "reports": reports,
            "insights": build_insights(latest) if latest else None,
            "key_figures": build_key_figures(school, latest, ranges) if latest else None,
            "look_into": build_look_into(school, latest, ranges) if latest else None,
        }
        if school["sector"] != "state":
            record["enrolments"] = enrolments["schools"].get(school["centre_code"])
            if record["enrolments"]:
                record["insights"] = build_enrolment_insights(record["enrolments"])
        comparison = build_comparison(school, record["slug"], latest, record.get("enrolments"))
        if comparison:
            comparisons.append(comparison)
        out = SITE_SCHOOLS_DIR / f"{school['centre_code']}.json"
        out.write_text(json.dumps(record, indent=2))
        index.append(
            {
                "centre_code": school["centre_code"],
                "slug": record["slug"],
                "name": school["name"],
                "sector": school["sector"],
                "phase": school["school_phase"],
                "suburb": school["address_line3"] or school["address_line2"],
                "postcode": school["postcode"],
                "region": school["region"],
                "lat": school["latitude"],
                "lng": school["longitude"],
                "website": school["website"],
                "has_reports": bool(reports),
            }
        )

    (SITE_DIR / "index.json").write_text(json.dumps(index, indent=2))
    # One school per line, so a data refresh is easy to review.
    lines = ",\n".join(json.dumps(c, ensure_ascii=False) for c in comparisons)
    (SITE_DIR / "compare.json").write_text(f"[\n{lines}\n]\n")
    (SITE_DIR / "sources.json").write_text(json.dumps(sources, indent=2))
    log.info(
        "wrote %d school records to %s (indexed in index.json)",
        len(directory),
        SITE_SCHOOLS_DIR,
    )
    return {"directory_sources": sources}


# ---------------------------------------------------------------------------
# Coverage report
# ---------------------------------------------------------------------------


def _fill_rate(reports: list[dict], predicate) -> tuple[int, int]:
    present = sum(1 for r in reports if predicate(r))
    return present, len(reports)


def _pct(n: int, d: int) -> str:
    if d == 0:
        return "—"
    return f"{100 * n / d:.0f}% ({n}/{d})"


# Rule-based bucketing of parse_issues strings into coarse causes. Keep these
# patterns in sync with the messages the parsers actually emit; an unknown
# issue falls through to the "other" bucket so nothing is silently dropped.
_ISSUE_PATTERNS: tuple[tuple[str, str], ...] = (
    ("pdf open failed", "pdf_open_failed"),
    ("cached PDF missing", "pdf_cache_missing"),
    ("layout:", "non_standard_layout"),
    ("census_years", "census_years_detection"),
    ("enrolments", "enrolments_table"),
    ("class size", "class_sizes_table"),
    ("class_sizes", "class_sizes_table"),
    ("parent", "parent_survey_table"),
    ("student", "student_survey_table"),
    ("staff", "staff_survey_table"),
    ("workforce", "workforce_table"),
    ("sda", "sda_table"),
    ("attendance", "attendance_table"),
    ("contact", "contact_block"),
    ("school_context", "school_context_block"),
    ("coeducational", "school_context_block"),
    ("year_levels", "school_context_block"),
)


def _issue_bucket(issue: str) -> str:
    """Classify a parse_issues string into a coarse cause bucket.

    Deterministic and rule-based; no NLP. Unknown shapes land in "other" so
    the next run surfaces them for the parser to handle properly.
    """
    s = issue.lower()
    for needle, bucket in _ISSUE_PATTERNS:
        if needle in s:
            return bucket
    return "other"


def sync_to_site_src() -> int:
    """Mirror data/site/{schools,index.json,compare.json,sources.json} → site/src/data/.

    The Astro site reads from site/src/data via import.meta.glob at build
    time, so this step is what makes a fresh pipeline run visible to the
    site. Drops any stale per-school JSONs so a school leaving the directory
    disappears from the site.
    """
    SITE_SRC_DATA.mkdir(parents=True, exist_ok=True)
    (SITE_SRC_DATA / "schools").mkdir(parents=True, exist_ok=True)

    source_dir = SITE_SCHOOLS_DIR
    target_dir = SITE_SRC_DATA / "schools"

    source_codes = {p.stem for p in source_dir.glob("*.json")}
    for f in target_dir.glob("*.json"):
        if f.stem not in source_codes:
            f.unlink()

    copied = 0
    for src in source_dir.glob("*.json"):
        dst = target_dir / src.name
        shutil.copyfile(src, dst)
        copied += 1

    for name in ("index.json", "compare.json", "sources.json"):
        shutil.copyfile(SITE_DIR / name, SITE_SRC_DATA / name)

    log.info("synced %d schools → %s", copied, target_dir)
    return copied


def build_coverage_md() -> Path:
    index_path = PARSED_DIR / "index.json"
    if not index_path.exists():
        raise RuntimeError("parsed/index.json missing; run parse_reports first")
    summary = json.loads(index_path.read_text())

    reports_by_year: dict[int, list[dict]] = {}
    for row in summary:
        r = json.loads((REPO_ROOT / row["path"]).read_text())
        reports_by_year.setdefault(row["year"], []).append(r)

    lines: list[str] = []
    lines.append("# Parser coverage")
    lines.append("")
    lines.append(
        f"Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} "
        f"from {len(summary)} parsed state school annual reports."
    )
    lines.append("")
    lines.append("## Parse status by year")
    lines.append("")
    lines.append("| Year | ok | partial | failed | total |")
    lines.append("|---:|---:|---:|---:|---:|")
    status_by_year = {}
    for year, items in sorted(reports_by_year.items()):
        c = Counter(r["parse_status"] for r in items)
        status_by_year[year] = c
        lines.append(
            f"| {year} | {c.get('ok', 0)} | {c.get('partial', 0)} | "
            f"{c.get('failed', 0)} | {len(items)} |"
        )
    all_items = [r for items in reports_by_year.values() for r in items]
    total_c = Counter(r["parse_status"] for r in all_items)
    lines.append(
        f"| **All** | **{total_c.get('ok', 0)}** | **{total_c.get('partial', 0)}** | "
        f"**{total_c.get('failed', 0)}** | **{len(all_items)}** |"
    )

    # Per-field fill rate (across every year) ---------------------------
    lines.append("")
    lines.append("## Field fill rate")
    lines.append("")
    lines.append(
        "Percentage of reports where the field has at least one non-null, "
        "non-empty value. Fields marked with †  can be legitimately empty "
        "for some school types (special schools, tiny schools); the fill "
        "rate reflects actual presence, not an error."
    )
    lines.append("")
    lines.append("| Field | Fill rate |")
    lines.append("|---|---:|")

    checks: list[tuple[str, callable]] = [
        ("contact.postal_address", lambda r: bool((r.get("contact") or {}).get("postal_address"))),
        ("contact.phone", lambda r: bool((r.get("contact") or {}).get("phone"))),
        ("contact.email", lambda r: bool((r.get("contact") or {}).get("email"))),
        ("contact.website", lambda r: bool((r.get("contact") or {}).get("website"))),
        ("school_context.coeducational_or_single_sex", lambda r: bool((r.get("school_context") or {}).get("coeducational_or_single_sex"))),
        ("school_context.independent_public_school", lambda r: (r.get("school_context") or {}).get("independent_public_school") is not None),
        ("school_context.year_levels_offered", lambda r: bool((r.get("school_context") or {}).get("year_levels_offered"))),
        ("enrolments (any row)", lambda r: bool(r.get("enrolments"))),
        ("class_sizes (any row) †", lambda r: bool(r.get("class_sizes"))),
        ("parent_survey (any item) †", lambda r: bool(r.get("parent_survey"))),
        ("student_survey (any item) †", lambda r: bool(r.get("student_survey"))),
        ("staff_survey (any item) †", lambda r: bool(r.get("staff_survey"))),
        ("sda (any row)", lambda r: bool(r.get("sda"))),
        ("workforce (any row)", lambda r: bool(r.get("workforce"))),
        ("overall_attendance", lambda r: bool(r.get("overall_attendance"))),
        ("attendance_by_year_level (any row)", lambda r: bool(r.get("attendance_by_year_level"))),
    ]
    for label, pred in checks:
        n, d = _fill_rate(all_items, pred)
        lines.append(f"| `{label}` | {_pct(n, d)} |")

    # Per-school summary
    lines.append("")
    lines.append("## Per-school summary")
    lines.append("")
    years = sorted(reports_by_year)
    lines.append(f"| Centre | School | {' | '.join(map(str, years))} |")
    lines.append("|---|---|" + "---|" * len(years))
    by_school: dict[str, dict[int, str]] = {}
    names: dict[str, str] = {}
    for row in summary:
        by_school.setdefault(row["centre_code"], {})[row["year"]] = row["parse_status"]
        names[row["centre_code"]] = row["school_name"]
    for code in sorted(by_school):
        cells = [by_school[code].get(y, "—") for y in years]
        lines.append(f"| `{code}` | {names[code]} | {' | '.join(cells)} |")

    # Failures by cause ----------------------------------------------------
    # Group parse_issues from partial + failed reports into buckets so a
    # 1,249-school run can be scanned at a glance and fixes can be prioritised.
    fail_items = [r for r in all_items if r["parse_status"] in ("partial", "failed")]
    lines.append("")
    lines.append("## Failures grouped by cause")
    lines.append("")
    if not fail_items:
        lines.append("No partial or failed reports in this run.")
    else:
        buckets: Counter = Counter()
        examples: dict[str, list[str]] = {}
        for r in fail_items:
            for issue in r.get("parse_issues") or []:
                bucket = _issue_bucket(issue)
                buckets[bucket] += 1
                ex = examples.setdefault(bucket, [])
                if len(ex) < 3:
                    ex.append(
                        f"{r.get('centre_code', '?')} {r.get('year', '?')}: {issue}"
                    )
        lines.append(f"{len(fail_items)} reports with issues, {sum(buckets.values())} issues total.")
        lines.append("")
        lines.append("| Cause | Count | Examples |")
        lines.append("|---|---:|---|")
        for bucket, n in buckets.most_common():
            ex_text = "<br />".join(f"`{e}`" for e in examples.get(bucket, []))
            lines.append(f"| {bucket} | {n} | {ex_text} |")

    # Known legitimate empties
    lines.append("")
    lines.append("## Legitimate empty states")
    lines.append("")
    lines.append(
        "These sections can appear with `[]` and no `parse_issues`. The parser "
        "detects the standard template placeholder text and emits an empty "
        "list rather than an error."
    )
    lines.append("")
    lines.append("- `class_sizes` — `\"Class size data is not available for this school.\"` (special schools, some P-12s).")
    lines.append("- `parent_survey` / `student_survey` / `staff_survey` — `\"Survey data is not available for this school.\"` (tiny schools, special schools).")
    lines.append("- `enrolments`, `sda`, `overall_attendance`, `attendance_by_year_level` — the same sentence for each (schools with no students, or whose students are enrolled elsewhere).")
    lines.append("- Any cell can be `null` where the report has no column for that year, because the school had no students then.")
    lines.append("- Any survey cell can be `null` where the PDF shows `DW` (data withheld — small cohort).")
    lines.append("- Enrolment / workforce / year-level attendance cells can be `null` where the PDF leaves the cell visually blank (small-school privacy / zero counts).")
    lines.append("- `workforce.indigenous` values can be the string `\"<5\"` when the Department suppresses counts under 5.")

    out_path = DATA_DIR / "coverage.md"
    out_path.write_text("\n".join(lines) + "\n")
    log.info("wrote %s", out_path)
    return out_path


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s | %(message)s"
    )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sync",
        action="store_true",
        help="After building, mirror data/site/* into site/src/data/* so the "
        "Astro site picks up the fresh data.",
    )
    args = parser.parse_args(argv or sys.argv[1:])

    build()
    build_coverage_md()
    if args.sync:
        sync_to_site_src()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
