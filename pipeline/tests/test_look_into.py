"""Tests for the "What to look into and ask" rules.

Expected values were worked out by hand. Never paste in the module's own output.
"""

from __future__ import annotations

import json
import re

import pytest

from pipeline.config import DATA_DIR, REPO_ROOT
from pipeline.insights import SMALL_SCHOOL_CAVEAT
from pipeline.look_into import COUNT_CAVEAT, TOPICS, build_look_into, typical_ranges

PRIMARY = {"centre_type": "State School", "school_phase": "primary"}


def _survey(**values: float) -> list[dict]:
    """``other`` is a result that only a survey with plenty of responses can have."""
    statements = {
        "child_safe": "My child feels safe at this school.",
        "i_feel_safe": "I feel safe at my school.",
        "parent_behaviour": "Student behaviour is well managed at this school.",
        "learning": "My child's learning needs are being met at this school.",
        "listening": "This school takes parents’ opinions seriously.",
        "supported": "Staff are well supported at this school.",
        "other": "This is a good school.",
    }
    return [{"statement": statements[k], "values": [None, v]} for k, v in values.items()]


def _report(
    parent=None, student=None, staff=None, attendance=None, sda=None, classes=None,
    students=400, year=2025, cancellations=False,
) -> dict:
    rows = [] if sda is None else [{"category": "Total", "values": [0, sda]}]
    if cancellations:
        rows.insert(0, {"category": "Cancellation", "values": [0, 1]})
    return {
        "year": year,
        "enrolments": [{"year_level": "Total", "february": [None, students]}],
        "parent_survey": _survey(other=71.3, **(parent or {})),
        "student_survey": _survey(other=71.3, **(student or {})),
        "staff_survey": _survey(other=71.3, **(staff or {})),
        "overall_attendance": [None, attendance],
        "sda": rows,
        "class_sizes": [
            {"phase_range": k, "values": [None, v]} for k, v in (classes or {}).items()
        ],
    }


def _group(reports: list[dict], school: dict = PRIMARY) -> dict:
    return typical_ranges([(school, [r]) for r in reports])


# 31 schools: results of 60% to 90%, and 0 to 30 suspensions for every 100 students. The
# quarter points are the 8.5th and 23.5th schools: 67.5 and 82.5, and 7.5 and 22.5.
# Rounded half up, the ranges are 68 to 83, and 8 to 23.
RANGES = _group(
    [
        _report(
            parent=dict.fromkeys(["child_safe", "parent_behaviour", "learning", "listening"], v),
            student={"i_feel_safe": v},
            staff={"supported": v},
            attendance=v,
            sda=4 * (v - 60),
        )
        for v in range(60, 91)
    ]
)


def _build(school=PRIMARY, ranges=RANGES, **report) -> dict:
    return build_look_into(school, _report(**report), ranges)


def _listed(result: dict) -> dict[str, list[tuple]]:
    return {t["topic"]: [(f["text"], f["caveat"]) for f in t["figures"]] for t in result["topics"]}


def test_survey_text_and_range():
    result = _build(parent={"child_safe": 61.2}, student={"i_feel_safe": 67.4})
    assert _listed(result) == {
        "safety": [
            (
                "61.2% of parents agreed “My child feels safe at this school”. "
                "Similar schools: 68% to 83%.",
                None,
            ),
            (
                "67.4% of students agreed “I feel safe at my school”. "
                "Similar schools: 68% to 83%.",
                None,
            ),
        ]
    }
    assert result["similar"] == "state primary schools with 200 or more students"


def test_attendance_and_suspension_text():
    assert _listed(_build(attendance=64, sda=97)) == {
        # 97 for 400 students is 24.25 for every 100.
        "behaviour": [
            (
                "The school recorded 97 suspensions and exclusions in 2025, or 24 for every "
                "100 students. Similar schools: 8 to 23.",
                None,
            )
        ],
        "attendance": [
            ("Students attended 64% of school days in 2025. Similar schools: 68% to 83%.", None)
        ],
    }
    (text, _), = _listed(_build(sda=97, cancellations=True))["behaviour"]
    assert "97 suspensions, exclusions and cancelled enrolments in 2025" in text


@pytest.mark.parametrize(
    "report",
    [
        {"parent": {"child_safe": 67.5}},  # rounds to the bottom of the range
        {"parent": {"child_safe": 98.4}},  # over the range, but not something to ask about
        {"attendance": 97},
        {"sda": 93},  # 23.25 for every 100 rounds to the top of the range
        {"sda": 0},
    ],
)
def test_other_figures_are_not_listed(report):
    result = _build(**report)
    assert result["topics"] == []
    assert result["similar"]


def test_class_size_uses_the_target_not_a_range():
    at_target = {"Prep – Year 3": 25, "Year 4 – Year 6": 28}
    assert _build(classes=at_target)["topics"] == []
    result = _build(ranges={}, classes={"Prep – Year 3": 26, "Year 4 – Year 6": 28})
    assert _listed(result) == {
        "class_size": [
            (
                "Classes in Prep to Year 3 averaged 26 students in 2025. "
                "The Department of Education's target is 25.",
                None,
            )
        ]
    }
    assert result["similar"] is None
    assert "class_size" not in result["unchecked"]


def test_five_topics_at_most_in_a_fixed_order():
    result = _build(
        staff={"supported": 60.1},
        parent={"listening": 60.1, "learning": 60.1, "parent_behaviour": 60.1, "child_safe": 60.1},
        attendance=60,
        classes={"Year 4 – Year 6": 29},
    )
    assert [t["topic"] for t in result["topics"]] == [
        "safety", "behaviour", "attendance", "learning_needs", "listening",
    ]
    assert result["more"] == ["class_size", "staff_support"]


def test_unchecked_topics():
    assert _build(parent={"child_safe": 75.2}, attendance=75)["unchecked"] == [
        "behaviour", "learning_needs", "listening", "class_size", "staff_support",
    ]


def test_too_few_responses():
    # 66.7% and 33.3% for every item is what three people's answers look like.
    report = _report()
    report["parent_survey"] = _survey(child_safe=33.3, other=66.7)
    result = build_look_into(PRIMARY, report, RANGES)
    assert result["topics"] == []
    assert "safety" in result["unchecked"]


def test_small_school_caveats():
    ranges = _group(
        [
            _report(parent={"child_safe": v, "parent_behaviour": v}, student={"i_feel_safe": v},
                    sda=v - 60, students=100)
            for v in range(60, 91)
        ]
    )
    result = _build(
        ranges=ranges, students=100, sda=40,
        parent={"child_safe": 60.1, "parent_behaviour": 60.1}, student={"i_feel_safe": 60.1},
    )
    caveats = {t: [c for _, c in figures] for t, figures in _listed(result).items()}
    assert caveats == {
        "safety": [None, SMALL_SCHOOL_CAVEAT],
        "behaviour": [SMALL_SCHOOL_CAVEAT, COUNT_CAVEAT],
    }


def test_very_small_schools_have_no_attendance_or_suspension_check():
    group = [_report(attendance=v, sda=1, students=100) for v in range(60, 91)]
    result = _build(ranges=_group(group), attendance=50, sda=9, students=14)
    assert result["topics"] == []
    assert {"attendance", "behaviour"} <= set(result["unchecked"])


def test_a_range_needs_30_similar_schools_from_the_same_year():
    reports = [_report(attendance=v) for v in range(60, 90)]
    assert len(_group(reports)) == 1
    assert _group(reports[1:]) == {}
    assert _group([*reports[1:], _report(attendance=60, year=2024)]) == {}
    assert _build(attendance=50, year=2024)["similar"] is None


@pytest.mark.parametrize(
    ("centre_type", "phase"),
    [
        ("School of Distance Education", "p-12"),
        ("Specific Purpose School", "special"),
        ("State High School", "secondary"),  # compared only with secondary schools
    ],
)
def test_schools_outside_the_group_are_not_compared_with_it(centre_type, phase):
    result = _build({"centre_type": centre_type, "school_phase": phase}, attendance=50)
    assert (result["topics"], result["similar"]) == ([], None)


def test_youth_detention_schools_have_no_section():
    assert _build({"centre_type": "Educational Unit", "school_phase": "combined"}) is None


def _committed_schools() -> list[dict]:
    codes = [s["centre_code"] for s in json.loads((DATA_DIR / "directory.json").read_text())]
    folder = REPO_ROOT / "site" / "src" / "data" / "schools"
    return [json.loads((folder / f"{code}.json").read_text()) for code in codes]


def test_published_data_follows_the_rules():
    """Checks every listed figure on the site against its school's own report."""
    listed = 0
    for school in _committed_schools():
        section = school["look_into"]
        if school["sector"] != "state" or not school["reports"]:
            assert section is None, school["name"]
            continue
        if section is None:
            assert school["centre_type"] == "Educational Unit", school["name"]
            continue
        report = max(school["reports"], key=lambda r: r["year"])
        order = [t["topic"] for t in section["topics"]] + section["more"]
        assert order == [t for t in TOPICS if t in order]
        assert len(section["topics"]) <= 5
        for figure in (f for t in section["topics"] for f in t["figures"]):
            listed += 1
            text, source = figure["text"], figure["source"]
            assert not re.search(r"\b(rank|best|worst|better|worse|percentile|score)", text)
            numbers = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*\.?\d*", text)]
            if source.endswith("_survey"):
                statement = re.search("“(.+)”", text)[1] + "."
                row = next(r for r in report[source] if r["statement"] == statement)
                assert numbers[0] == row["values"][-1]
                assert numbers[0] < numbers[1] < numbers[2]
            elif source == "attendance":
                assert numbers[0] == report["overall_attendance"][-1] < numbers[2]
            elif source == "suspensions":
                assert numbers[2] > numbers[-1]
            else:
                assert numbers[-1] in (25, 28)
                assert numbers[-3] > numbers[-1]
    assert listed > 1000
