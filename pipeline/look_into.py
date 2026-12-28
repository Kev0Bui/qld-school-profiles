"""Rules for the "What to look into and ask" section on state school pages.

A school's latest figures are set beside a typical range: the middle half of similar
state schools. A figure is listed when it's outside that range on the side parents would
ask about: lower for surveys and attendance, higher for suspensions. Class size is listed
when it's over the Department's target instead, because its ranges are only a student or
two wide.

Deterministic, like ``insights.py``. The output never says where a school sits among
others, and topics keep a fixed order so the first isn't read as the most serious.
The explainers and questions are in ``WhatToAsk.astro``.
"""

from __future__ import annotations

from statistics import quantiles

from pipeline.insights import (
    MIN_COHORT,
    SMALL_SCHOOL_CAVEAT,
    SMALL_SCHOOL_STUDENTS,
    SURVEYS,
    enrolment,
    few_responses,
)

MIN_SIMILAR_SCHOOLS = 30
MAX_TOPICS = 5

TOPICS = (
    "safety",
    "behaviour",
    "attendance",
    "learning_needs",
    "listening",
    "class_size",
    "staff_support",
)

SURVEY_STATEMENTS = {
    ("safety", "parent_survey"): "My child feels safe at this school.",
    ("safety", "student_survey"): "I feel safe at my school.",
    ("behaviour", "parent_survey"): "Student behaviour is well managed at this school.",
    ("behaviour", "student_survey"): "Student behaviour is well managed at my school.",
    ("learning_needs", "parent_survey"): "My child's learning needs are being met at this school.",
    ("listening", "parent_survey"): "This school takes parents’ opinions seriously.",
    ("staff_support", "staff_survey"): "Staff are well supported at this school.",
}
ATTENDANCE = ("attendance", "attendance")
SUSPENSIONS = ("behaviour", "suspensions")

# From the notes under the class size table in every annual report.
CLASS_SIZE_TARGETS = {
    "Prep – Year 3": 25,
    "Year 4 – Year 6": 28,
    "Year 7 – Year 10": 28,
    "Year 11 – Year 12": 25,
}

# (school phase, under 200 students): how the page describes the group. The other
# combinations have fewer than ten schools each, too few for a range.
SIMILAR_SCHOOLS = {
    ("primary", False): "state primary schools with 200 or more students",
    ("primary", True): "state primary schools with fewer than 200 students",
    ("secondary", False): "state secondary schools with 200 or more students",
    ("p-12", False): "state schools that run from Prep to Year 12, with 200 or more students",
    ("combined", True): (
        "state schools with both primary and secondary years, mostly to Year 10, "
        "with fewer than 200 students"
    ),
}
# Leaves out distance education, hospital and youth detention schools: their
# attendance and survey figures don't mean the same thing.
MAINSTREAM = ("State School", "State High School", "Community School")

COUNT_CAVEAT = "This is a small school, so one or two students can shift this figure a lot."

Figure = tuple[str, str]  # (topic, source)
Ranges = dict[tuple[int, str, Figure], tuple[int, int]]


def whole(value: float) -> int:
    """Round half up. Python's ``round`` takes 82.5 down to 82."""
    return int(value + 0.5)


def latest_value(values: list | None) -> float | None:
    value = values[-1] if values else None
    return value if isinstance(value, int | float) else None


def latest_students(report: dict) -> int | None:
    return latest_value(enrolment(report, "Total"))


def _similar_schools(school: dict, students: int | None) -> str | None:
    if school["centre_type"] == "Special School":
        return "state special schools"
    if students is None or school["centre_type"] not in MAINSTREAM:
        return None
    return SIMILAR_SCHOOLS.get((school["school_phase"], students < SMALL_SCHOOL_STUDENTS))


def latest_suspensions(report: dict) -> int | None:
    total = next((r["values"] for r in report["sda"] if r["category"] == "Total"), None)
    return latest_value(total)


def latest_figures(report: dict) -> dict[Figure, float]:
    """The report's latest figures that can have a typical range."""
    figures = {}
    for (topic, source), statement in SURVEY_STATEMENTS.items():
        if few_responses(report[source], -1):
            continue
        row = next((r for r in report[source] if r["statement"] == statement), None)
        figures[topic, source] = latest_value(row and row["values"])
    students = latest_students(report)
    if students and students >= MIN_COHORT:
        figures[ATTENDANCE] = latest_value(report["overall_attendance"])
        suspensions = latest_suspensions(report)
        if suspensions is not None:
            figures[SUSPENSIONS] = 100 * suspensions / students
    return {figure: value for figure, value in figures.items() if value is not None}


def typical_ranges(schools: list[tuple[dict, list[dict]]]) -> Ranges:
    """The middle half of each group's figures, by report year, in whole numbers.

    ``schools`` pairs each state school with its parsed reports.
    """
    values: dict[tuple[int, str, Figure], list[float]] = {}
    for school, reports in schools:
        for report in reports:
            similar = _similar_schools(school, latest_students(report))
            if similar:
                for figure, value in latest_figures(report).items():
                    values.setdefault((report["year"], similar, figure), []).append(value)
    ranges = {}
    for key, group in values.items():
        if len(group) >= MIN_SIMILAR_SCHOOLS:
            low, _, high = quantiles(group, n=4, method="inclusive")
            ranges[key] = (whole(low), whole(high))
    return ranges


def _outside(figure: Figure, value: float, low: int, high: int) -> bool:
    return whole(value) > high if figure == SUSPENSIONS else whole(value) < low


def _text(figure: Figure, value: float, low: int, high: int, report: dict) -> str:
    year = report["year"]
    if figure == SUSPENSIONS:
        kinds = "suspensions and exclusions"
        if any(row["category"] == "Cancellation" for row in report["sda"]):
            kinds = "suspensions, exclusions and cancelled enrolments"
        return (
            f"The school recorded {latest_suspensions(report):,} {kinds} in {year}, or "
            f"{whole(value)} for every 100 students. Similar schools: {low} to {high}."
        )
    if figure == ATTENDANCE:
        text = f"Students attended {value:g}% of school days in {year}."
    else:
        statement = SURVEY_STATEMENTS[figure].removesuffix(".")
        text = f"{value:g}% of {SURVEYS[figure[1]][0]} agreed “{statement}”."
    return f"{text} Similar schools: {low}% to {high}%."


def _class_sizes(report: dict) -> tuple[bool, list[dict]]:
    """Whether the report has class sizes, and those over the Department's target."""
    sizes = [(r["phase_range"], latest_value(r["values"])) for r in report["class_sizes"]]
    sizes = [(phase, size) for phase, size in sizes if size is not None]
    over = [
        {
            "source": "class_size",
            "text": (
                f"Classes in {phase.replace(' – ', ' to ')} averaged {size:g} students in "
                f"{report['year']}. The Department of Education's target is "
                f"{CLASS_SIZE_TARGETS[phase]}."
            ),
            "caveat": None,
        }
        for phase, size in sizes
        if size > CLASS_SIZE_TARGETS[phase]
    ]
    return bool(sizes), over


def build_look_into(school: dict, report: dict, ranges: Ranges) -> dict | None:
    """The section for one state school's latest report.

    ``similar`` is None when no typical range could be worked out. None overall for the
    schools in youth detention centres, which families don't choose.
    """
    if school["centre_type"] == "Educational Unit":
        return None
    students = latest_students(report)
    similar = _similar_schools(school, students)
    small = students is not None and students < SMALL_SCHOOL_STUDENTS

    has_class_sizes, over_target = _class_sizes(report)
    listed = {topic: [] for topic in TOPICS}
    listed["class_size"] = over_target
    checked = {"class_size"} if has_class_sizes else set()
    has_range = False
    for figure, value in latest_figures(report).items():
        typical = ranges.get((report["year"], similar, figure))
        if not typical:
            continue
        has_range = True
        topic, source = figure
        checked.add(topic)
        if _outside(figure, value, *typical):
            caveat = SMALL_SCHOOL_CAVEAT if source in SURVEYS else COUNT_CAVEAT
            # Say it once, under the topic's last survey result.
            if listed[topic] and listed[topic][-1]["caveat"] == caveat:
                listed[topic][-1]["caveat"] = None
            listed[topic].append(
                {
                    "source": source,
                    "text": _text(figure, value, *typical, report),
                    "caveat": caveat if small else None,
                }
            )

    topics = [{"topic": t, "figures": listed[t]} for t in TOPICS if listed[t]]
    return {
        "year": report["year"],
        "similar": similar if has_range else None,
        "topics": topics[:MAX_TOPICS],
        "more": [t["topic"] for t in topics[MAX_TOPICS:]],
        "unchecked": [t for t in TOPICS if t not in checked],
    }
