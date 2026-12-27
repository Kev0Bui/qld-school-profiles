"""Tests for the "What changed" summary rules.

The ``GOLDEN`` bullets were worked out by hand from each school's 2025 figures.
Never paste in the generator's own output: redo the arithmetic instead.

Their input is a frozen copy in ``insights_reports/``, so a data refresh can't
change what these tests check.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from pipeline.config import DATA_DIR
from pipeline.insights import build_insights

SMALL = "This is a small school, so survey results can swing from year to year."
COHORT = "These are different groups of students each year."


def _report(code: str) -> dict:
    return json.loads((Path(__file__).parent / "insights_reports" / f"{code}.json").read_text())


# code: (small school, students per teacher (2023, 2025), [(text, caveat)])
GOLDEN = {
    # Bowen State School, large primary
    "10": (
        False,
        (14.6, 15.1),
        [
            ("Year 3 attendance fell from 89% in 2024 to 86% in 2025.", COHORT),
            (
                "Agreement with “Student behaviour is well managed at this school” fell among "
                "staff (88.1% to 43.2%), students (80.7% to 65.2%) and parents (88.9% to 80.8%) "
                "between 2023 and 2025.",
                None,
            ),
            (
                "Staff agreement with “This school takes staff opinions seriously” fell from "
                "75.6% in 2023 to 54.3% in 2025.",
                None,
            ),
            ("Enrolment rose 13%, from 454 students in 2023 to 513 in 2025.", None),
        ],
    ),
    # Severnlea State School, 26 students: no year level reaches 15 students,
    # teaching FTE is "<5", and the 2024 student survey was withheld.
    "1007": (
        True,
        None,
        [
            (
                "Parent agreement with “My child's learning needs are being met at this school” "
                "rose from 85.7% in 2023 to 100% in 2025.",
                SMALL,
            ),
            (
                "Parent agreement with “My child is making good progress at this school” "
                "rose from 85.7% in 2023 to 100% in 2025.",
                SMALL,
            ),
            (
                "Average class size in Year 4 – Year 6 rose from 5 students in 2023 to 16 in 2025.",
                None,
            ),
        ],
    ),
    # Ravenshoe State School, P-12. Every 2023 student result is 66.7% or 100%,
    # which is what 3 responses look like, so the student survey is left out.
    "1315": (
        False,
        (10.5, 9.8),
        [
            ("Attendance across the whole school fell from 80% in 2023 to 78% in 2025.", None),
            ("Year 3 attendance fell from 89% in 2024 to 81% in 2025.", COHORT),
            (
                "Agreement with “This school looks for ways to improve” fell among "
                "parents (90% to 73.3%) and rose among staff (83.8% to 93.5%) "
                "between 2023 and 2025.",
                None,
            ),
            (
                "Staff agreement with “This school is well maintained” fell from "
                "75.7% in 2023 to 63% in 2025.",
                None,
            ),
            (
                "Average class size in Year 4 – Year 6 "
                "fell from 26 students in 2023 to 21 in 2025.",
                None,
            ),
        ],
    ),
    # Glenala State High School. Two statements tie on 10.8 points for the
    # second survey spot; the one that moved in two surveys wins.
    "1592": (
        False,
        (11.7, 12.2),
        [
            ("Attendance across the whole school rose from 82% in 2023 to 85% in 2025.", None),
            ("Year 11 attendance fell from 86% in 2024 to 83% in 2025.", COHORT),
            (
                "Parent agreement with “This school looks for ways to improve” fell from "
                "90.1% in 2023 to 78.4% in 2025.",
                None,
            ),
            (
                "Agreement with “This school is well maintained” rose among "
                "staff (79.2% to 90%) and students (63.3% to 70.9%) between 2023 and 2025.",
                None,
            ),
        ],
    ),
    # Dirranbandi P-10 State School, 73 students, partly readable report.
    # Year 10 attendance went from 84% to 43%, but only 3 students are enrolled.
    "1001": (
        True,
        (6.1, 6.6),
        [
            ("Attendance across the whole school fell from 82% in 2023 to 77% in 2025.", None),
            (
                "Agreement with “This school is well maintained” fell among "
                "parents (100% to 76.9%) and staff (88.9% to 83.3%) between 2023 and 2025.",
                SMALL,
            ),
            (
                "Staff agreement with “I enjoy working at this school” rose from "
                "77.8% in 2023 to 100% in 2025.",
                SMALL,
            ),
            ("Enrolment rose 20%, from 61 students in 2023 to 73 in 2025.", None),
            (
                "Average class size in Year 4 – Year 6 "
                "rose from 11 students in 2023 to 20 in 2025.",
                None,
            ),
        ],
    ),
}


@pytest.mark.parametrize("code", GOLDEN)
def test_golden_schools(code):
    small, ratio, expected = GOLDEN[code]
    result = build_insights(_report(code))
    assert [(i["text"], i["caveat"]) for i in result["items"]] == expected
    assert result["small_school"] is small
    got = result["students_per_teacher"]
    assert (got and (got["first"], got["latest"])) == ratio


def test_notes_say_which_report_was_used():
    assert build_insights(_report("10"))["note"] == (
        "Based on the school's 2025 annual report, which covers 2023 to 2025."
    )
    assert build_insights(_report("1001"))["note"] == (
        "Based on the school's 2025 annual report, which covers 2023 to 2025. "
        "Some figures in that report couldn't be read."
    )


def test_unreadable_report_has_no_items():
    result = build_insights({"year": 2025, "parse_status": "failed", "census_years": []})
    assert result["items"] == []
    assert result["from_year"] is None
    assert result["note"] == "The school's 2025 annual report couldn't be read automatically."


def test_report_without_comparable_figures():
    # Schools with no students still publish staff numbers.
    staff_only = _made_up(
        enrolments=[],
        overall_attendance=[90.0, None, None],
        workforce=[{"measure": "FTE", "teaching": ["<5", "<5", None]}],
    )
    text = "There aren't enough figures in the school's 2025 annual report to compare across years."
    result = build_insights(staff_only)
    assert (result["from_year"], result["items"], result["note"]) == (None, [], text)

    partial = build_insights(staff_only | {"parse_status": "partial"})
    assert partial["note"] == f"{text} Some figures in that report couldn't be read."


@pytest.mark.parametrize(
    ("total", "expected"),
    [
        ([50, 40, 20], {"first": 10.0, "latest": 4.0}),
        ([50, 0, 20], {"first": 10.0, "latest": 4.0}),
        ([50, 20, 0], None),
        ([0, 20, 50], None),
    ],
)
def test_students_per_teacher_needs_students(total, expected):
    report = _made_up(
        enrolments=[{"year_level": "Total", "february": total}],
        workforce=[{"measure": "FTE", "teaching": [5, 5, 5]}],
    )
    assert build_insights(report)["students_per_teacher"] == expected


# --- Individual rules, on made-up figures ----------------------------------


def _made_up(**overrides) -> dict:
    base = {
        "year": 2025,
        "census_years": [2023, 2024, 2025],
        "parse_status": "ok",
        "enrolments": [
            {"year_level": "Year 1", "february": [40, 40, 40]},
            {"year_level": "Total", "february": [400, 400, 400]},
        ],
        "class_sizes": [],
        "parent_survey": [],
        "student_survey": [],
        "staff_survey": [],
        "workforce": [],
        "overall_attendance": [90.0, 90.0, 90.0],
        "attendance_by_year_level": [],
    }
    return base | overrides


def _item(statement: str, *values) -> dict:
    return {"statement": statement, "values": list(values)}


# Keeps a made-up survey from looking like a handful of responses.
LARGE_SAMPLE = _item("Filler.", 91.3, 91.3, 91.3)


def _texts(**overrides) -> list[str]:
    return [i["text"] for i in build_insights(_made_up(**overrides))["items"]]


def test_nothing_moved():
    assert _texts() == []


@pytest.mark.parametrize(
    ("values", "fires"),
    [([90.0, 89.0, 88.0], True), ([90.0, 89.0, 89.0], False), ([90.0, None, 80.0], False)],
)
def test_overall_attendance_threshold(values, fires):
    assert bool(_texts(overall_attendance=values)) is fires


def test_overall_attendance_needs_15_students():
    enrolments = [{"year_level": "Total", "february": [14, 14, 14]}]
    assert _texts(enrolments=enrolments, overall_attendance=[90.0, 85.0, 80.0]) == []


@pytest.mark.parametrize(
    ("cohort", "fires"), [([40, 15, 15], True), ([40, 40, 14], False), ([40, 14, 40], False)]
)
def test_year_level_attendance_needs_15_students_in_both_years(cohort, fires):
    texts = _texts(
        enrolments=[
            {"year_level": "Year 1", "february": cohort},
            {"year_level": "Total", "february": [400, 400, 400]},
        ],
        attendance_by_year_level=[{"year_level": "Year 1", "values": [90.0, 90.0, 87.0]}],
    )
    assert bool(texts) is fires


@pytest.mark.parametrize(
    ("total", "text"),
    [
        ([1000, 1050, 1100], "Enrolment rose 10%, from 1,000 students in 2023 to 1,100 in 2025."),
        ([4, 8, 12], "Enrolment rose from 4 students in 2023 to 12 in 2025."),
        ([1, 3, 7], "Enrolment rose from 1 student in 2023 to 7 in 2025."),
    ],
)
def test_enrolment_percentage_dropped_for_tiny_schools(total, text):
    assert _texts(enrolments=[{"year_level": "Total", "february": total}]) == [text]


def test_opposite_moves_on_one_statement_are_reported_together():
    assert _texts(
        parent_survey=[LARGE_SAMPLE, _item("This school is well maintained.", 70.1, 75.3, 80.2)],
        staff_survey=[LARGE_SAMPLE, _item("This school is well maintained.", 90.4, 80.3, 60.2)],
    ) == [
        "Agreement with “This school is well maintained” fell among staff (90.4% to 60.2%) "
        "and rose among parents (70.1% to 80.2%) between 2023 and 2025."
    ]


def test_survey_items_skipped_when_withheld_or_cut_off():
    assert (
        _texts(
            staff_survey=[
                LARGE_SAMPLE,
                _item("I enjoy working at this school.", 90.4, None, 60.2),
                _item("I feel confident embedding perspectives across the", 90.4, 80.3, 60.2),
            ]
        )
        == []
    )


@pytest.mark.parametrize("values", [(100.0, 80.4, 60.2), (60.2, 80.4, 100.0)])
def test_surveys_with_few_responses(values):
    # 100% and 66.7% are the only results in one of the compared years.
    survey = [
        _item("One.", *values),
        _item("Two.", *(66.7 if v == 100.0 else v for v in values)),
    ]
    assert _texts(student_survey=survey) == []

    small = [{"year_level": "Total", "february": [100, 100, 100]}]
    items = build_insights(_made_up(student_survey=survey, enrolments=small))["items"]
    assert [i["caveat"] for i in items] == [SMALL, SMALL]


def test_at_most_two_survey_items():
    survey = [_item(f"Statement {n}.", 90.3, 80.3, 50.3 + n) for n in range(4)]
    assert len(_texts(staff_survey=survey)) == 2


def test_capped_at_five_with_class_size_dropped_first():
    texts = _texts(
        overall_attendance=[90.0, 88.0, 86.0],
        attendance_by_year_level=[{"year_level": "Year 1", "values": [90.0, 90.0, 80.0]}],
        staff_survey=[_item("One.", 90.3, 80.3, 50.3), _item("Two.", 90.3, 80.3, 51.3)],
        enrolments=[
            {"year_level": "Year 1", "february": [40, 40, 40]},
            {"year_level": "Total", "february": [400, 450, 500]},
        ],
        class_sizes=[{"phase_range": "Prep – Year 3", "values": [20, 22, 24]}],
    )
    assert len(texts) == 5
    assert not any("class size" in t for t in texts)


# --- Every parsed school ---------------------------------------------------

BANNED = re.compile(
    r"\b(low|high|strong|weak|good|poor|concerning|impressive|better|worse|best|worst)\b", re.I
)


def test_every_school_follows_the_wording_rules():
    paths = sorted((DATA_DIR / "parsed").glob("*/2025.json"))
    assert len(paths) > 1000
    for path in paths:
        result = build_insights(json.loads(path.read_text()))
        assert len(result["items"]) <= 5, path
        for item in result["items"]:
            own_words = re.sub(r"“.*?”", "", item["text"]) + (item["caveat"] or "")
            assert not BANNED.search(own_words), (path, item)
            assert item["links"], (path, item)
