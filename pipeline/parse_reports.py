"""Parse every cached state school annual report PDF into a typed JSON record.

Emits one JSON file per report at ``data/parsed/{centre_code}/{year}.json``.
Writes a JSON array summary at ``data/parsed/index.json``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import pdfplumber

from pipeline.config import DATA_DIR, REPO_ROOT
from pipeline.models import ParsedReport
from pipeline.parsers import (
    detect_census_years,
    has_numbered_tables,
    parse_attendance_by_year_positional,
    parse_class_sizes,
    parse_contact,
    parse_enrolments_positional,
    parse_overall_attendance,
    parse_parent_survey,
    parse_sda,
    parse_school_context,
    parse_staff_survey,
    parse_student_survey,
    parse_workforce_positional,
)

log = logging.getLogger("pipeline.parse_reports")

CACHE_DIR = REPO_ROOT / "pipeline" / "cache"
PARSED_DIR = DATA_DIR / "parsed"


def _cache_path_for(url: str) -> Path:
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return CACHE_DIR / key[:2] / f"{key}.bin"


def pdf_to_lines(path: Path) -> list[str]:
    lines: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            lines.extend(text.splitlines())
    return lines


def parse_one(
    centre_code: str,
    school_name: str,
    year: int,
    source_url: str,
    sha256: str,
    fetched_at: str,
    pdf_path: Path,
) -> ParsedReport:
    report = ParsedReport(
        source_url=source_url,
        sha256=sha256,
        fetched_at=fetched_at,
        centre_code=centre_code,
        school_name=school_name,
        year=year,
    )

    if not pdf_path.exists():
        report.parse_status = "failed"
        report.parse_issues.append(f"cached PDF missing: {pdf_path}")
        return report

    try:
        pdf = pdfplumber.open(pdf_path)
    except Exception as exc:  # noqa: BLE001 — want full visibility
        report.parse_status = "failed"
        report.parse_issues.append(f"pdf open failed: {type(exc).__name__}: {exc}")
        return report

    try:
        lines: list[str] = []
        for page in pdf.pages:
            text = page.extract_text() or ""
            lines.extend(text.splitlines())

        if not has_numbered_tables(lines):
            report.parse_status = "failed"
            report.parse_issues.append(
                "layout: not the department's report template (no numbered tables); "
                "figures not read"
            )
            return report

        years, reason = detect_census_years(lines)
        if not years:
            report.parse_issues.append(f"census_years: {reason}")
        else:
            report.census_years = years
            if years[-1] != year:
                report.parse_issues.append(
                    f"census_years newest ({years[-1]}) != report year ({year})"
                )

        ctx, ctx_issues = parse_school_context(lines)
        report.school_context = ctx
        report.parse_issues.extend(ctx_issues)

        contact, c_issues = parse_contact(lines)
        report.contact = contact
        report.parse_issues.extend(c_issues)

        enrolments, en_issues = parse_enrolments_positional(
            lines, pdf, report.census_years
        )
        report.enrolments = enrolments
        report.parse_issues.extend(en_issues)

        class_sizes, cs_issues = parse_class_sizes(lines, pdf, report.census_years)
        report.class_sizes = class_sizes
        report.parse_issues.extend(cs_issues)

        parent_survey, p_issues = parse_parent_survey(lines, pdf, report.census_years)
        report.parent_survey = parent_survey
        report.parse_issues.extend(p_issues)

        student_survey, st_issues = parse_student_survey(lines, pdf, report.census_years)
        report.student_survey = student_survey
        report.parse_issues.extend(st_issues)

        staff_survey, sf_issues = parse_staff_survey(lines, pdf, report.census_years)
        report.staff_survey = staff_survey
        report.parse_issues.extend(sf_issues)

        sda, sda_issues = parse_sda(lines, pdf, report.census_years)
        report.sda = sda
        report.parse_issues.extend(sda_issues)

        workforce, wf_issues = parse_workforce_positional(
            lines, pdf, report.census_years
        )
        report.workforce = workforce
        report.parse_issues.extend(wf_issues)

        overall, oa_issues = parse_overall_attendance(lines, pdf, report.census_years)
        report.overall_attendance = overall
        report.parse_issues.extend(oa_issues)

        att, att_issues = parse_attendance_by_year_positional(
            lines, pdf, report.census_years
        )
        report.attendance_by_year_level = att
        report.parse_issues.extend(att_issues)
    finally:
        pdf.close()

    # Decide overall parse_status
    if report.parse_issues:
        core_empty = (
            not report.enrolments
            and not report.class_sizes
            and not report.parent_survey
            and not report.workforce
        )
        # Without its years, nothing in the report can be labelled on the site.
        unusable = core_empty or not report.census_years
        report.parse_status = "failed" if unusable else "partial"
    else:
        report.parse_status = "ok"

    return report


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s | %(message)s"
    )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--from",
        dest="from_log",
        type=Path,
        help="Reports log JSON to parse (default: data/sample_reports_log.json, "
        "or data/full_reports_log.json if that file exists).",
    )
    parser.add_argument(
        "--only",
        dest="only_code",
        help="Only parse this centre_code (useful for debugging).",
    )
    args = parser.parse_args(argv or sys.argv[1:])

    if args.from_log:
        log_path = args.from_log
    elif (DATA_DIR / "full_reports_log.json").exists():
        log_path = DATA_DIR / "full_reports_log.json"
    else:
        log_path = DATA_DIR / "sample_reports_log.json"
    log.info("reading fetch log from %s", log_path)

    reports_log = json.loads(log_path.read_text())
    PARSED_DIR.mkdir(parents=True, exist_ok=True)

    summary: list[dict] = []
    for a in reports_log["attempts"]:
        if not a["ok"]:
            continue
        if args.only_code and a["centre_code"] != args.only_code:
            continue
        pdf_path = _cache_path_for(a["url"])
        report = parse_one(
            centre_code=a["centre_code"],
            school_name=a["school_name"],
            year=a["year"],
            source_url=a["url"],
            sha256=a["sha256"],
            fetched_at=a.get("fetched_at")
            or datetime.now(timezone.utc).isoformat(),
            pdf_path=pdf_path,
        )
        sub = PARSED_DIR / a["centre_code"]
        sub.mkdir(parents=True, exist_ok=True)
        out_path = sub / f"{a['year']}.json"
        out_path.write_text(report.model_dump_json(indent=2))
        summary.append(
            {
                "centre_code": a["centre_code"],
                "year": a["year"],
                "school_name": a["school_name"],
                "parse_status": report.parse_status,
                "issue_count": len(report.parse_issues),
                "path": str(out_path.relative_to(REPO_ROOT)),
            }
        )
        log.info(
            "%s %d  %s  (%d issues)  %s",
            a["centre_code"],
            a["year"],
            report.parse_status,
            len(report.parse_issues),
            a["school_name"],
        )

    index_path = PARSED_DIR / "index.json"
    index_path.write_text(json.dumps(summary, indent=2))
    log.info("wrote %s (%d reports)", index_path, len(summary))
    ok = sum(1 for r in summary if r["parse_status"] == "ok")
    part = sum(1 for r in summary if r["parse_status"] == "partial")
    fail = sum(1 for r in summary if r["parse_status"] == "failed")
    log.info("summary: %d ok, %d partial, %d failed", ok, part, fail)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
