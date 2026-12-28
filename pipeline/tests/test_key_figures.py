"""Tests for the figures at the top of state school pages.

Expected values were worked out by hand. Never paste in the module's own output.
"""

from __future__ import annotations

import json

import pytest

from pipeline.config import DATA_DIR, REPO_ROOT
from pipeline.key_figures import RANGED, build_key_figures
from pipeline.look_into import ATTENDANCE, SUSPENSIONS

SCHOOL = {
    "centre_type": "State School", "school_phase": "primary",
    "low_year": "Prep Year", "high_year": "Year 6",
}
REPORT = {
    "year": 2025,
    "enrolments": [{"year_level": "Total", "february": [None, 400, 410]}],
    "workforce": [],
    "class_sizes": [{"phase_range": "Prep – Year 3", "values": [22, 23, 21]}],
    "overall_attendance": [90, 91, 88],
    "sda": [{"category": "Total", "values": [4, 5, 51]}],
    "parent_survey": [
        {"statement": "My child feels safe at this school.", "values": [80.1, 81.2, 91.3]},
        {
            "statement": "My child's learning needs are being met at this school.",
            "values": [80.1, 81.2, 71.3],
        },
    ],
    "student_survey": [],
    "staff_survey": [],
}
LARGE = "state primary schools with 200 or more students"
SMALL = "state primary schools with fewer than 200 students"


def _ranges(similar: str) -> dict:
    return {
        (2025, similar, ATTENDANCE): (88, 92),
        (2025, similar, SUSPENSIONS): (2, 12),
        (2025, similar, ("safety", "parent_survey")): (85, 94),
        (2025, similar, ("learning_needs", "parent_survey")): (83, 91),
    }


def _build(school: dict | None = None, ranges: dict | None = None, **report) -> dict:
    ranges = _ranges(LARGE) if ranges is None else ranges
    return build_key_figures(SCHOOL | (school or {}), REPORT | report, ranges)


def test_every_figure_has_its_range():
    assert _build() == {
        "year": 2025,
        "similar": LARGE,
        "students": 410,
        "class_sizes": [
            {"years": "Prep to Year 3", "average": 21, "target": 25},
            {"years": "Years 4 to 6", "average": "not_given", "target": 28},
        ],
        "attendance": {"value": 88, "typical": [88, 92]},
        "suspensions": {"value": 12, "typical": [2, 12]},  # 51 for 410 is 12.4 for every 100
        "safety_parent": {"value": 91.3, "typical": [85, 94]},
        "learning_needs_parent": {"value": 71.3, "typical": [83, 91]},
    }


@pytest.mark.parametrize("attendance", [70, 88, 90, 92, 99])
def test_the_range_is_the_same_whichever_side_the_figure_is_on(attendance):
    result = _build(overall_attendance=[90, 91, attendance])
    assert result["attendance"] == {"value": attendance, "typical": [88, 92]}


def test_very_small_school_has_reasons_and_no_ranges():
    result = _build(
        ranges=_ranges(SMALL),
        enrolments=[{"year_level": "Total", "february": [None, 12, 14]}],
        # 66.7% and 33.3% are what three people's answers look like.
        parent_survey=[
            {"statement": "My child feels safe at this school.", "values": [80.1, 81.2, 66.7]},
            {"statement": "This is a good school.", "values": [80.1, 81.2, 33.3]},
        ],
    )
    assert result["students"] == 14
    assert result["similar"] is None
    assert {key: result[key] for key in RANGED} == {
        "attendance": {"value": "few_students", "typical": None},
        "suspensions": {"value": "few_students", "typical": None},
        "safety_parent": {"value": "few_answers", "typical": None},
        "learning_needs_parent": {"value": "not_given", "typical": None},
    }


def test_no_range_without_enough_similar_schools():
    for result in (
        _build(ranges={}),
        _build(year=2024),
        _build({"centre_type": "School of Distance Education"}),
    ):
        assert result["similar"] is None
        assert result["attendance"] == {"value": 88, "typical": None}


def test_youth_detention_schools_have_no_key_figures():
    assert _build({"centre_type": "Educational Unit"}) is None


def test_published_data_agrees_with_the_rest_of_the_site():
    data = REPO_ROOT / "site" / "src" / "data"
    compare = {r["code"]: r for r in json.loads((data / "compare.json").read_text())}
    ranges: dict[tuple, set] = {}
    outside_listed = 0
    for entry in json.loads((DATA_DIR / "directory.json").read_text()):
        school = json.loads((data / "schools" / f"{entry['centre_code']}.json").read_text())
        key_figures = school["key_figures"]
        if not school["reports"] or school["centre_type"] == "Educational Unit":
            assert key_figures is None, school["name"]
            continue
        record = compare[entry["centre_code"]]
        assert key_figures["year"] == record["year"]
        assert key_figures["students"] == record["students"]
        listed = {
            (topic["topic"], figure["source"]): figure["text"]
            for topic in school["look_into"]["topics"]
            for figure in topic["figures"]
        }
        for key, figure in RANGED.items():
            value, typical = key_figures[key]["value"], key_figures[key]["typical"]
            assert value == record["figures"][key]
            if not typical:
                continue
            low, high = typical
            assert low <= high
            # Every school in a group is shown the same range.
            ranges.setdefault((key_figures["year"], key_figures["similar"], key), set()).add(
                (low, high)
            )
            # "What to look into and ask" gives the same range lower down the page.
            if figure in listed:
                outside_listed += 1
                unit = "" if figure == SUSPENSIONS else "%"
                assert listed[figure].endswith(f"Similar schools: {low}{unit} to {high}{unit}.")
    assert all(len(found) == 1 for found in ranges.values())
    assert len(ranges) == 24  # four figures for six groups of schools
    assert outside_listed > 500
