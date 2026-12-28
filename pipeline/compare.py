"""Figures for the compare page, where parents put 2 to 4 schools side by side.

One record per school, with only its latest figures. A figure that can't be shown is a
reason instead of a number, so the page can say why it's blank. Nothing here compares
one school with another: the page shows schools in the order the parent picked them.
"""

from __future__ import annotations

from pipeline.insights import MIN_COHORT, few_responses
from pipeline.look_into import (
    SURVEY_STATEMENTS,
    latest_students,
    latest_suspensions,
    latest_value,
    whole,
)

# Reasons for a blank. `compare.ts` has the wording for each.
NOT_GIVEN = "not_given"
FEW_ANSWERS = "few_answers"
FEW_STUDENTS = "few_students"
FEW_TEACHERS = "few_teachers"
NOT_TAUGHT = "not_taught"
NO_REPORT = "no_report"

# report label: (key, first year level, last year level), counting Prep as 0
CLASS_SIZES = {
    "Prep – Year 3": ("class_size_prep_3", 0, 3),
    "Year 4 – Year 6": ("class_size_4_6", 4, 6),
    "Year 7 – Year 10": ("class_size_7_10", 7, 10),
    "Year 11 – Year 12": ("class_size_11_12", 11, 12),
}


def _level(name: str) -> int:
    """Early Childhood is -1, Prep is 0 and Year 7 is 7."""
    early = {"Early Childhood": -1, "Prep Year": 0}
    return early[name] if name in early else int(name.removeprefix("Year "))


def _survey_key(topic: str, source: str) -> str:
    return f"{topic}_{source.removesuffix('_survey')}"


def _students_per_teacher(report: dict) -> float | str:
    teachers = next(
        (r["teaching"][-1] for r in report["workforce"] if r["measure"] == "FTE" and r["teaching"]),
        None,
    )
    if teachers == "<5":
        return FEW_TEACHERS
    students = latest_students(report)
    return round(students / teachers, 1) if students and teachers else NOT_GIVEN


def latest_school_figures(school: dict, report: dict) -> dict[str, float | str]:
    """The report's latest figures, each a number or the reason it's blank."""
    figures: dict[str, float | str] = {"students_per_teacher": _students_per_teacher(report)}

    sizes = {row["phase_range"]: latest_value(row["values"]) for row in report["class_sizes"]}
    low, high = _level(school["low_year"]), _level(school["high_year"])
    for label, (key, first, last) in CLASS_SIZES.items():
        taught = low <= last and high >= first
        size = sizes.get(label)
        figures[key] = size if size is not None else NOT_GIVEN if taught else NOT_TAUGHT

    students = latest_students(report)
    suspensions = latest_suspensions(report)
    if students and suspensions is not None:
        suspensions = whole(100 * suspensions / students)
    for key, value in (
        ("attendance", latest_value(report["overall_attendance"])),
        ("suspensions", suspensions),
    ):
        if value is None or not students:
            value = NOT_GIVEN
        elif students < MIN_COHORT:
            value = FEW_STUDENTS
        figures[key] = value

    for (topic, source), statement in SURVEY_STATEMENTS.items():
        row = next((r for r in report[source] if r["statement"] == statement), None)
        value = latest_value(row and row["values"])
        if value is None:
            value = NOT_GIVEN
        elif few_responses(report[source], -1):
            value = FEW_ANSWERS
        figures[_survey_key(topic, source)] = value
    return figures


def build_comparison(
    school: dict, slug: str, report: dict | None, enrolments: dict | None
) -> dict | None:
    """One school's record, or None for the schools in youth detention centres.

    ``figures`` is None for Catholic and independent schools, which only have
    enrolments. ``students`` can be the string "<5".
    """
    if school["centre_type"] == "Educational Unit":
        return None
    record = {
        "code": school["centre_code"],
        "slug": slug,
        "name": school["name"],
        "sector": school["sector"],
        "phase": school["school_phase"],
        "distance": "Distance Education" in school["centre_type"],
        "suburb": school["address_line3"] or school["address_line2"],
        "low": school["low_year"],
        "high": school["high_year"],
        "year": None,
        "students": None,
        "figures": None,
    }
    if report:
        record |= {
            "year": report["year"],
            "students": latest_students(report),
            "figures": latest_school_figures(school, report),
        }
    elif school["sector"] == "state":
        keys = [
            "students_per_teacher",
            *(key for key, _, _ in CLASS_SIZES.values()),
            "attendance",
            "suspensions",
            *(_survey_key(*figure) for figure in SURVEY_STATEMENTS),
        ]
        record["figures"] = dict.fromkeys(keys, NO_REPORT)
    elif enrolments:
        record |= {"year": enrolments["years"][-1], "students": enrolments["total"][-1]}
    return record
