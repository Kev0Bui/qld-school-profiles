"""Parser fixture tests.

Each ``test_*_fixture`` parses the real cached PDF for a sample school and
asserts specific values that a human typed by reading the PDF. The expected
values live in ``fixtures.py`` and are never derived from the parser's output.

There are also ``test_all_reports_*`` integrity tests that run across every
cached sample PDF to catch regressions in shape (correct row counts, required
fields populated, etc).
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest

from pipeline.config import DATA_DIR, REPO_ROOT
from pipeline.parse_reports import parse_one
from pipeline.parsers import _parse_survey_block, _rows_by_position, detect_census_years
from pipeline.tests import fixtures as F

CACHE_DIR = REPO_ROOT / "pipeline" / "cache"


def _cache_path_for(url: str) -> Path:
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return CACHE_DIR / key[:2] / f"{key}.bin"


@pytest.fixture(scope="session")
def reports_log() -> dict:
    return json.loads((DATA_DIR / "sample_reports_log.json").read_text())


@pytest.fixture(scope="session")
def _parsed_cache(reports_log):
    """Parse every cached sample and edge-case PDF once; return
    {(centre_code, year): report}."""
    cache: dict[tuple[str, int], object] = {}
    full_log = json.loads((DATA_DIR / "full_reports_log.json").read_text())
    edge_cases = [
        a for a in full_log["attempts"] if (a["centre_code"], a["year"]) in F.EDGE_CASE_REPORTS
    ]
    for a in reports_log["attempts"] + edge_cases:
        if not a["ok"]:
            continue
        path = _cache_path_for(a["url"])
        if not path.exists():
            continue
        cache[(a["centre_code"], a["year"])] = parse_one(
            centre_code=a["centre_code"],
            school_name=a["school_name"],
            year=a["year"],
            source_url=a["url"],
            sha256=a["sha256"],
            fetched_at=a.get("fetched_at", "unknown"),
            pdf_path=path,
        )
    return cache


@pytest.fixture(scope="session")
def report_for(_parsed_cache):
    """Return a callable (centre_code, year) → parsed ReportParsed."""

    def _fetch(centre_code: str, year: int):
        r = _parsed_cache.get((centre_code, year))
        if r is None:
            pytest.skip(f"no cached report for {centre_code} {year}")
        return r

    return _fetch


# ---------------------------------------------------------------------------
# Hand-typed fixtures
# ---------------------------------------------------------------------------


def test_brisbane_shs_2024_fixture(report_for):
    exp = F.BRISBANE_SHS_2024
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert r.census_years == exp["census_years"]

    c = r.contact
    assert c.postal_address == exp["contact"]["postal_address"]
    assert c.phone == exp["contact"]["phone"]
    assert c.fax == exp["contact"]["fax"]
    assert c.email == exp["contact"]["email"]
    assert c.website == exp["contact"]["website"]

    ctx = r.school_context
    assert ctx.coeducational_or_single_sex == exp["school_context"]["coeducational_or_single_sex"]
    assert ctx.independent_public_school is exp["school_context"]["independent_public_school"]
    assert ctx.year_levels_offered == exp["school_context"]["year_levels_offered"]

    by_label = {row.year_level: row for row in r.enrolments}
    for label, expected in exp["enrolments_by_label"].items():
        assert label in by_label, f"missing enrolment row {label}"
        row = by_label[label]
        assert row.february == expected["february"]
        assert row.august == expected["august"]

    cs = {row.phase_range: row.values for row in r.class_sizes}
    for phase, vals in exp["class_sizes_by_phase"].items():
        assert cs[phase] == vals, (phase, cs[phase])

    # Surveys
    parent = {item.statement: (item.nationally_agreed, item.values) for item in r.parent_survey}
    for stmt, (nat, vals) in exp["parent_survey_sample"].items():
        assert parent[stmt] == (nat, vals), (stmt, parent.get(stmt))
    student = {item.statement: (item.nationally_agreed, item.values) for item in r.student_survey}
    for stmt, (nat, vals) in exp["student_survey_sample"].items():
        assert student[stmt] == (nat, vals), (stmt, student.get(stmt))
    staff = {item.statement: (item.nationally_agreed, item.values) for item in r.staff_survey}
    for stmt, (nat, vals) in exp["staff_survey_sample"].items():
        assert staff[stmt] == (nat, vals), (stmt, staff.get(stmt))

    sda = {row.category: row.values for row in r.sda}
    for cat, vals in exp["sda_by_category"].items():
        assert sda[cat] == vals, (cat, sda[cat])

    wf = {row.measure: (row.teaching, row.non_teaching, row.indigenous) for row in r.workforce}
    for measure, expected in exp["workforce_by_measure"].items():
        assert wf[measure] == expected, (measure, wf[measure])

    assert r.overall_attendance == exp["overall_attendance"]

    att = {row.year_level: row.values for row in r.attendance_by_year_level}
    for yl, vals in exp["attendance_by_year_sample"].items():
        assert att[yl] == vals, (yl, att[yl])


def test_birdsville_2024_fixture_sparse(report_for):
    exp = F.BIRDSVILLE_2024
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert r.census_years == exp["census_years"]
    assert (r.contact.website or "").startswith(exp["contact"]["website_startswith"])

    by_label = {row.year_level: row for row in r.enrolments}
    for label, expected in exp["enrolments_by_label"].items():
        row = by_label[label]
        assert row.february == expected["february"], (label, "Feb", row.february)
        assert row.august == expected["august"], (label, "Aug", row.august)

    wf = {row.measure: (row.teaching, row.non_teaching, row.indigenous) for row in r.workforce}
    for measure, expected in exp["workforce_by_measure"].items():
        assert wf[measure] == expected, (measure, wf[measure])


def test_aspley_special_2024_not_available(report_for):
    exp = F.ASPLEY_SPECIAL_2024
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert r.class_sizes == []
    assert r.student_survey == []
    # Parent survey IS present.
    parent = {i.statement: (i.nationally_agreed, i.values) for i in r.parent_survey}
    for stmt, (nat, vals) in exp["parent_survey_sample"].items():
        assert parent[stmt] == (nat, vals), parent.get(stmt)


def test_bwgcolman_2024_dw_survey(report_for):
    exp = F.BWGCOLMAN_2024
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    student = {i.statement: i.values for i in r.student_survey}
    for stmt, (v22, v23, v24) in exp["student_survey_dw_sample"].items():
        assert student[stmt] == [v22, v23, v24], (stmt, student.get(stmt))


def test_cooktown_2025_workforce_sparse(report_for):
    exp = F.COOKTOWN_2025
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    headcount = next(w for w in r.workforce if w.measure == "Headcount")
    count_lt5 = sum(1 for x in headcount.indigenous if x == "<5")
    count_none = sum(1 for x in headcount.indigenous if x is None)
    exp_counts = exp["workforce_indigenous_counts_headcount"]
    assert count_lt5 == exp_counts["<5"], headcount.indigenous
    assert count_none == exp_counts["None"], headcount.indigenous


def test_allora_2024_year_levels(report_for):
    exp = F.ALLORA_2024
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert exp["school_context"]["year_levels_offered_contains"] in (
        r.school_context.year_levels_offered or ""
    )


def _survey(items):
    return [(i.statement, i.nationally_agreed, i.values) for i in items]


def _workforce(report):
    return {w.measure: (w.teaching, w.non_teaching, w.indigenous) for w in report.workforce}


def test_wrapped_statement_staff_2025(report_for):
    r = report_for("2003", 2025)
    assert _survey(r.staff_survey) == F.BRISBANE_SHS_2025_STAFF_SURVEY


def test_wrapped_statement_parent_2023(report_for):
    r = report_for("2003", 2023)
    assert len(r.parent_survey) == 15
    assert _survey(r.parent_survey[5:8]) == F.BRISBANE_SHS_2023_PARENT_SURVEY_ROWS_6_TO_8


def test_gogango_2025_missing_year_columns(report_for):
    exp = F.GOGANGO_2025
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert r.census_years == exp["census_years"]
    assert {e.year_level: (e.february, e.august) for e in r.enrolments} == exp["enrolments"]
    assert {c.phase_range: c.values for c in r.class_sizes} == exp["class_sizes"]
    assert len(r.parent_survey) == exp["parent_survey_count"]
    assert len(r.staff_survey) == exp["staff_survey_count"]
    assert r.student_survey == []
    assert all(i.values == exp["survey_values"] for i in r.parent_survey + r.staff_survey)
    assert r.staff_survey[0].statement == exp["staff_survey_first"]
    assert {s.category: s.values for s in r.sda} == exp["sda"]
    assert _workforce(r) == {"Headcount": exp["workforce"], "FTE": exp["workforce"]}
    assert r.overall_attendance == exp["overall_attendance"]
    assert {a.year_level: a.values for a in r.attendance_by_year_level} == exp["attendance_by_year"]


def test_urandangi_2025_single_year_column(report_for):
    exp = F.URANDANGI_2025
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert r.census_years == exp["census_years"]
    assert {e.year_level: e.february for e in r.enrolments} == exp["enrolments_february"]
    assert all(e.august == [None, None, None] for e in r.enrolments)
    assert (r.class_sizes, r.parent_survey, r.student_survey, r.staff_survey) == ([], [], [], [])
    assert r.sda == []  # blank, not zero
    assert _workforce(r) == {"Headcount": exp["workforce"], "FTE": exp["workforce"]}
    assert r.overall_attendance == exp["overall_attendance"]
    assert [a.year_level for a in r.attendance_by_year_level] == exp["attendance_year_levels"]
    assert all(a.values == [None, None, None] for a in r.attendance_by_year_level)


def test_bungunya_2025_withheld_attendance(report_for):
    exp = F.BUNGUNYA_2025
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert r.census_years == exp["census_years"]
    assert _workforce(r) == {"Headcount": exp["workforce"], "FTE": exp["workforce"]}
    assert r.overall_attendance == exp["overall_attendance"]
    assert {a.year_level: a.values for a in r.attendance_by_year_level} == exp["attendance_by_year"]


@pytest.mark.parametrize("exp", [F.QLD_CHILDRENS_HOSPITAL_2025, F.GROSMONT_2025])
def test_only_workforce_table_printed(report_for, exp):
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "ok", r.parse_issues
    assert r.census_years == exp["census_years"]
    assert _workforce(r) == exp["workforce_by_measure"]
    for field in (
        "enrolments",
        "class_sizes",
        "parent_survey",
        "student_survey",
        "staff_survey",
        "sda",
        "overall_attendance",
        "attendance_by_year_level",
    ):
        assert getattr(r, field) == [], field


@pytest.mark.parametrize("exp", [F.TRESSWELL_2025, F.CORINDA_2024])
def test_unreadable_reports_fail_with_one_clear_reason(report_for, exp):
    r = report_for(exp["centre_code"], exp["year"])
    assert r.parse_status == "failed"
    assert len(r.parse_issues) == 1
    assert exp["reason"] in r.parse_issues[0]


# ---------------------------------------------------------------------------
# Rules that don't need a PDF, so they also run in CI
# ---------------------------------------------------------------------------


def _staff_survey(*body: str):
    return _parse_survey_block(["Table 5: Staff Survey", *body], None, [], 5, "Staff Survey")


@pytest.mark.parametrize(
    "after",
    [
        "* data not available",
        "Notes",
        "1. Agree represents the percentage of respondents who agree.",
        "2025 School annual report",
        "Table 6: Count of school disciplinary absences at this school",
    ],
)
def test_wrapped_last_row_does_not_swallow_what_follows(after):
    rows, issues = _staff_survey(
        "Percentage of staff who agree¹ that: 2023 2024 2025",
        "A statement that carries on 70.3% 72.9% DW",
        "over a second line",
        "and a third.²",
        after,
        "Some later text.",
    )
    assert issues == []
    assert _survey(rows) == [
        ("A statement that carries on over a second line and a third.", True, [70.3, 72.9, None])
    ]


def test_text_after_a_finished_statement_is_not_joined():
    rows, issues = _staff_survey("One line.² 70.3% 72.9% 77.8%", "Unrelated text")
    assert issues == []
    assert [r.statement for r in rows] == ["One line."]


def test_statement_with_no_ending_is_reported():
    rows, issues = _staff_survey("A statement that stops 70.3% 72.9% 77.8%", "* data not available")
    assert [r.statement for r in rows] == ["A statement that stops"]
    assert issues == ["survey Table 5: statement may be cut off: 'A statement that stops'"]


def test_census_years_fall_back_to_other_tables():
    lines = [
        "Table 1: Student enrolments by year level",
        "2023 2024 2023 2024",
        "Table 2: Average class size information for each phase of schooling",
        "Year Levels 2023 2024 2025",
    ]
    assert detect_census_years(lines) == ([2023, 2024, 2025], None)


def test_census_years_are_not_guessed_when_tables_disagree():
    lines = [
        "Table 1: Student enrolments by year level",
        "Table 2: Average class size information for each phase of schooling",
        "Year Levels 2023 2024 2025",
        "Table 6: Count of school disciplinary absences at this school",
        "Type of school disciplinary absence 2022 2023 2024",
    ]
    years, reason = detect_census_years(lines)
    assert years == []
    assert "disagree" in reason


class _FakePdf:
    """One page of words, given as {top: [(text, x-centre), ...]}."""

    def __init__(self, lines):
        self.pages = [self]
        self._words = [
            {"text": text, "x0": x - 5, "x1": x + 5, "top": top, "bottom": top + 9}
            for top, line in lines.items()
            for text, x in line
        ]

    def extract_words(self):
        return self._words


def test_value_between_two_years_is_dropped_not_guessed():
    pdf = _FakePdf(
        {
            10: [("Table", 40), ("2:", 60)],
            30: [("2023", 170), ("2024", 215), ("2025", 260)],
            50: [("Clear", 40), ("7", 260)],
            70: [("Unclear", 40), ("7", 192)],
        }
    )
    rows, problems = _rows_by_position(pdf, 2, [2023, 2024, 2025], re.compile(r"\d+"))
    assert rows == [("Clear", [None, None, "7"])]
    assert problems == ["can't place '7' under a year in 'Unclear 7'"]


# ---------------------------------------------------------------------------
# Integrity tests across every cached sample PDF
# ---------------------------------------------------------------------------


def _every_sample(reports_log):
    for a in reports_log["attempts"]:
        if a["ok"]:
            yield a


def test_every_report_parses_ok(reports_log, report_for):
    """All 45 sample reports should reach parse_status == 'ok'."""
    for a in _every_sample(reports_log):
        r = report_for(a["centre_code"], a["year"])
        assert r.parse_status == "ok", (
            a["centre_code"],
            a["year"],
            r.parse_issues,
        )


def test_survey_statements_are_complete(reports_log, report_for):
    for a in _every_sample(reports_log):
        r = report_for(a["centre_code"], a["year"])
        for item in r.parent_survey + r.student_survey + r.staff_survey:
            assert item.statement.endswith("."), (a["centre_code"], a["year"], item.statement)


def test_census_years_match_report_year(reports_log, report_for):
    for a in _every_sample(reports_log):
        r = report_for(a["centre_code"], a["year"])
        assert len(r.census_years) == 3
        assert r.census_years[-1] == a["year"]
        # oldest year is report year - 2
        assert r.census_years[0] == a["year"] - 2


def test_core_tables_populated(reports_log, report_for):
    """Enrolments, workforce and attendance appear in every report. Surveys
    can be legitimately empty (special schools and tiny schools print
    "Survey data is not available for this school.")."""
    for a in _every_sample(reports_log):
        r = report_for(a["centre_code"], a["year"])
        assert r.enrolments, (a["centre_code"], a["year"])
        assert r.workforce, (a["centre_code"], a["year"])
        assert r.overall_attendance, (a["centre_code"], a["year"])
        assert r.attendance_by_year_level, (a["centre_code"], a["year"])


def test_enrolment_rows_have_valid_shape(reports_log, report_for):
    for a in _every_sample(reports_log):
        r = report_for(a["centre_code"], a["year"])
        for row in r.enrolments:
            assert len(row.february) == 3, (a["centre_code"], row.year_level)
            assert len(row.august) == 3, (a["centre_code"], row.year_level)


def test_workforce_rows_have_valid_shape(reports_log, report_for):
    for a in _every_sample(reports_log):
        r = report_for(a["centre_code"], a["year"])
        for row in r.workforce:
            assert row.measure in {"Headcount", "FTE"}, row.measure
            assert len(row.teaching) == 3
            assert len(row.non_teaching) == 3
            assert len(row.indigenous) == 3


def test_survey_values_look_like_percents(reports_log, report_for):
    for a in _every_sample(reports_log):
        r = report_for(a["centre_code"], a["year"])
        for group in (r.parent_survey, r.student_survey, r.staff_survey):
            for item in group:
                for v in item.values:
                    if v is None:
                        continue
                    assert 0.0 <= v <= 100.0, (a["centre_code"], item.statement, v)
