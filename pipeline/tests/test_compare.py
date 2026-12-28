"""Tests for the compare page's figures. Expected values were worked out by hand."""

from __future__ import annotations

import json

import pytest

from pipeline.compare import build_comparison
from pipeline.config import DATA_DIR, REPO_ROOT

SCHOOL = {
    "centre_code": "1", "name": "Example State School", "sector": "state",
    "centre_type": "State School", "school_phase": "primary",
    "low_year": "Early Childhood", "high_year": "Year 6",
    "address_line2": "1 Main Street", "address_line3": "Exampleton",
}
REPORT = {
    "year": 2025,
    "enrolments": [{"year_level": "Total", "february": [None, 400, 410]}],
    "workforce": [
        {"measure": "Headcount", "teaching": [30, 31, 32]},
        {"measure": "FTE", "teaching": [28, 28, 29]},
    ],
    "class_sizes": [{"phase_range": "Prep – Year 3", "values": [22, 23, 21]}],
    "overall_attendance": [90, 91, 88],
    "sda": [{"category": "Total", "values": [4, 5, 51]}],
    "parent_survey": [
        {"statement": "My child feels safe at this school.", "values": [80.1, 81.2, 91.3]},
        {"statement": "This school takes parents’ opinions seriously.", "values": [71, 72, None]},
    ],
    "student_survey": [],
    # 66.7% and 33.3% are what three people's answers look like.
    "staff_survey": [
        {"statement": "Staff are well supported at this school.", "values": [80.1, 81.2, 66.7]},
        {"statement": "This is a good school.", "values": [80.1, 81.2, 33.3]},
    ],
}


def _figures(school: dict | None = None, **report) -> dict:
    return build_comparison(SCHOOL | (school or {}), "example", REPORT | report, None)["figures"]


def test_figures_and_reasons_for_blanks():
    assert _figures() == {
        "students_per_teacher": 14.1,  # 410 / 29 = 14.14
        "class_size_prep_3": 21,
        "class_size_4_6": "not_given",
        "class_size_7_10": "not_taught",
        "class_size_11_12": "not_taught",
        "attendance": 88,
        "suspensions": 12,  # 51 for 410 students is 12.4 for every 100
        "safety_parent": 91.3,
        "safety_student": "not_given",
        "behaviour_parent": "not_given",
        "behaviour_student": "not_given",
        "learning_needs_parent": "not_given",
        "listening_parent": "not_given",
        "staff_support_staff": "few_answers",
    }


def test_very_small_school():
    figures = _figures(
        enrolments=[{"year_level": "Total", "february": [None, 12, 14]}],
        workforce=[{"measure": "FTE", "teaching": ["<5", "<5", "<5"]}],
    )
    assert figures["students_per_teacher"] == "few_teachers"
    assert figures["attendance"] == figures["suspensions"] == "few_students"


@pytest.mark.parametrize(
    ("low", "high", "not_taught"),
    [
        ("Prep Year", "Year 10", ["class_size_11_12"]),
        ("Year 7", "Year 12", ["class_size_prep_3", "class_size_4_6"]),
        ("Year 7", "Year 9", ["class_size_prep_3", "class_size_4_6", "class_size_11_12"]),
        ("Year 5", "Year 12", ["class_size_prep_3"]),
    ],
)
def test_year_levels_a_school_does_not_teach(low, high, not_taught):
    figures = _figures({"low_year": low, "high_year": high}, class_sizes=[])
    assert [key for key, value in figures.items() if value == "not_taught"] == not_taught


def test_state_school_without_a_report():
    record = build_comparison(SCHOOL, "example", None, None)
    assert (record["year"], record["students"]) == (None, None)
    assert record["figures"].keys() == _figures().keys()
    assert set(record["figures"].values()) == {"no_report"}


def test_private_school_only_has_enrolments():
    school = SCHOOL | {"sector": "catholic", "centre_type": "Non-State School"}
    record = build_comparison(school, "example", None, {"years": [2025, 2026], "total": [300, 310]})
    assert (record["year"], record["students"], record["figures"]) == (2026, 310, None)


def test_youth_detention_schools_are_left_out():
    assert build_comparison(SCHOOL | {"centre_type": "Educational Unit"}, "x", REPORT, None) is None


def test_published_data_matches_the_school_pages():
    data = REPO_ROOT / "site" / "src" / "data"
    records = {r["code"]: r for r in json.loads((data / "compare.json").read_text())}
    checked = 0
    for entry in json.loads((DATA_DIR / "directory.json").read_text()):
        school = json.loads((data / "schools" / f"{entry['centre_code']}.json").read_text())
        record = records.pop(entry["centre_code"], None)
        if school["centre_type"] == "Educational Unit":
            assert record is None
            continue
        assert record["slug"] == school["slug"]
        if school["sector"] != "state":
            assert record["figures"] is None
            assert record["students"] == ((school["enrolments"] or {}).get("total") or [None])[-1]
            continue
        # Figures the school page works out separately must agree with these.
        ratio = (school["insights"] or {}).get("students_per_teacher")
        if ratio:
            checked += 1
            assert record["figures"]["students_per_teacher"] == ratio["latest"]
        for topic in (school["look_into"] or {"topics": []})["topics"]:
            for figure in topic["figures"]:
                if figure["source"] == "suspensions":
                    checked += 1
                    rate = record["figures"]["suspensions"]
                    assert f"or {rate} for every 100 students" in figure["text"]
    assert not records
    assert checked > 1000
