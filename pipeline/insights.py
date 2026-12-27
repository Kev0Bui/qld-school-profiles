"""Rule-based "What changed" summary: a state school's latest annual report, or a
Catholic or independent school's enrolments.

Deterministic: fixed thresholds and sentence templates, no language models.
Every figure is compared only with the same school's own earlier figures, and
the wording says which way a number moved, never whether that is good or bad.
"""

from __future__ import annotations

ATTENDANCE_POINTS = 2
YEAR_LEVEL_ATTENDANCE_POINTS = 3
SURVEY_POINTS = 5
CLASS_SIZE_STUDENTS = 2
ENROLMENT_PERCENT = 10

MIN_COHORT = 15
SMALL_SCHOOL_STUDENTS = 200
FEW_RESPONSES = 10
MAX_SURVEY_ITEMS = 2
MAX_ITEMS = 5

# report field: (noun in lists, adjective, page anchor, link label)
SURVEYS = {
    "parent_survey": ("parents", "Parent", "parent-survey", "parent survey"),
    "student_survey": ("students", "Student", "student-survey", "student survey"),
    "staff_survey": ("staff", "Staff", "staff-survey", "staff survey"),
}

SMALL_SCHOOL_CAVEAT = "This is a small school, so survey results can swing from year to year."
COHORT_CAVEAT = "These are different groups of students each year."


def _numbers(values: list | None) -> list | None:
    """The series if every year is a number; None if any is blank or suppressed."""
    if values and all(isinstance(v, int | float) for v in values):
        return values
    return None


def _verb(change: float) -> str:
    return "rose" if change > 0 else "fell"


def _join(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} and {parts[-1]}"


def _item(text: str, links: list[tuple[str, str]], caveat: str | None = None) -> dict:
    return {
        "text": text,
        "caveat": caveat,
        "links": [{"anchor": anchor, "label": label} for anchor, label in links],
    }


def _enrolment(report: dict, year_level: str) -> list | None:
    for row in report["enrolments"]:
        if row["year_level"] == year_level:
            return row["february"]
    return None


def _overall_attendance(report: dict, total: list | None) -> list[dict]:
    values = _numbers(report["overall_attendance"])
    if not values or not total or min(total[0], total[-1]) < MIN_COHORT:
        return []
    change = values[-1] - values[0]
    if abs(change) < ATTENDANCE_POINTS:
        return []
    years = report["census_years"]
    text = (
        f"Attendance across the whole school {_verb(change)} from {values[0]:g}% in {years[0]} "
        f"to {values[-1]:g}% in {years[-1]}."
    )
    return [_item(text, [("attendance", "attendance")])]


def _year_level_attendance(report: dict) -> list[dict]:
    drops = []
    for row in report["attendance_by_year_level"]:
        values = _numbers(row["values"][-2:])
        cohort = _numbers((_enrolment(report, row["year_level"]) or [])[-2:])
        if not values or not cohort or min(cohort) < MIN_COHORT:
            continue
        change = values[1] - values[0]
        if change <= -YEAR_LEVEL_ATTENDANCE_POINTS:
            drops.append((change, row["year_level"], values))
    if not drops:
        return []
    _, year_level, values = min(drops, key=lambda d: d[0])
    years = report["census_years"]
    text = (
        f"{year_level} attendance fell from {values[0]:g}% in {years[-2]} "
        f"to {values[1]:g}% in {years[-1]}."
    )
    return [_item(text, [("attendance", "attendance")], COHORT_CAVEAT)]


def _few_responses(survey: list[dict], year_index: int) -> bool:
    """Whether every result that year could come from fewer than FEW_RESPONSES people.

    Reports don't publish response counts, but tiny samples give themselves
    away: 3 people can only produce 0, 33.3, 66.7 or 100 per cent.
    """
    values = [item["values"][year_index] for item in survey]
    return all(
        any(round(100 * round(v * n / 100) / n, 1) == v for n in range(1, FEW_RESPONSES))
        for v in values
        if v is not None
    )


def _survey_text(statement: str, moves: list[tuple], years: list[int]) -> str:
    if len(moves) == 1:
        change, field, values = moves[0]
        return (
            f"{SURVEYS[field][1]} agreement with “{statement}” {_verb(change)} "
            f"from {values[0]:g}% in {years[0]} to {values[-1]:g}% in {years[-1]}."
        )
    clauses = []
    for verb in dict.fromkeys(_verb(change) for change, _, _ in moves):
        groups = [
            f"{SURVEYS[field][0]} ({values[0]:g}% to {values[-1]:g}%)"
            for change, field, values in moves
            if _verb(change) == verb
        ]
        clauses.append(f"{verb} among {_join(groups)}")
    return (
        f"Agreement with “{statement}” {' and '.join(clauses)} between {years[0]} and {years[-1]}."
    )


def _surveys(report: dict, small_school: bool) -> list[dict]:
    # Students are asked about "my school" where parents and staff are asked
    # about "this school"; treat those as one statement.
    by_statement: dict[str, list[tuple]] = {}
    wording: dict[tuple[str, str], str] = {}
    for field in SURVEYS:
        # Small schools keep theirs, with a caveat.
        if not small_school and any(_few_responses(report[field], i) for i in (0, -1)):
            continue
        for row in report[field]:
            statement, values = row["statement"], _numbers(row["values"])
            # The parser cuts off statements that wrap onto a second line.
            if not values or not statement.endswith("."):
                continue
            change = round(values[-1] - values[0], 1)
            if abs(change) < SURVEY_POINTS:
                continue
            key = statement.lower().replace("my school", "this school")
            by_statement.setdefault(key, []).append((change, field, values))
            wording[key, field] = statement.removesuffix(".")

    for moves in by_statement.values():
        moves.sort(key=lambda m: -abs(m[0]))
    ranked = sorted(by_statement.items(), key=lambda kv: (-abs(kv[1][0][0]), -len(kv[1])))

    items = []
    for key, moves in ranked[:MAX_SURVEY_ITEMS]:
        fields = [field for _, field, _ in moves]
        items.append(
            _item(
                _survey_text(wording[key, fields[0]], moves, report["census_years"]),
                [SURVEYS[field][2:] for field in fields],
                SMALL_SCHOOL_CAVEAT if small_school else None,
            )
        )
    return items


def _enrolments(report: dict, total: list | None, measure: str = "Enrolment") -> list[dict]:
    if not total or not total[0]:
        return []
    percent = 100 * (total[-1] - total[0]) / total[0]
    if abs(percent) < ENROLMENT_PERCENT:
        return []
    years = report["census_years"]
    # Percentages off a tiny base mislead: 4 students to 12 is "200%".
    size = f" {abs(percent):.0f}%," if total[0] >= MIN_COHORT else ""
    text = (
        f"{measure} {_verb(percent)}{size} from {total[0]:,} "
        f"{'student' if total[0] == 1 else 'students'} "
        f"in {years[0]} to {total[-1]:,} in {years[-1]}."
    )
    return [_item(text, [("enrolments", "enrolments")])]


def _class_size(report: dict) -> list[dict]:
    moves = []
    for row in report["class_sizes"]:
        values = _numbers(row["values"])
        if values and abs(values[-1] - values[0]) >= CLASS_SIZE_STUDENTS:
            moves.append((values[-1] - values[0], row["phase_range"], values))
    if not moves:
        return []
    change, phase, values = max(moves, key=lambda m: abs(m[0]))
    years = report["census_years"]
    text = (
        f"Average class size in {phase} {_verb(change)} from {values[0]} students "
        f"in {years[0]} to {values[-1]} in {years[-1]}."
    )
    return [_item(text, [("class-size", "class size")])]


def _students_per_teacher(report: dict, total: list | None) -> dict | None:
    fte = next((r["teaching"] for r in report["workforce"] if r["measure"] == "FTE"), None)
    fte = _numbers(fte)
    if not total or not fte or not all([total[0], total[-1], *fte]):
        return None
    return {
        "first": round(total[0] / fte[0], 1),
        "latest": round(total[-1] / fte[-1], 1),
    }


def _has_comparable_figures(report: dict, total: list | None) -> bool:
    rows = [*report["class_sizes"], *(row for field in SURVEYS for row in report[field])]
    series = [total, report["overall_attendance"], *(row["values"] for row in rows)]
    return any(_numbers(values) for values in series)


def build_insights(report: dict) -> dict:
    """Summarise one parsed report (the ``ParsedReport`` shape, as a dict)."""
    year = report["year"]
    if report["parse_status"] == "failed":
        return {
            "from_year": None,
            "to_year": None,
            "small_school": False,
            "students_per_teacher": None,
            "items": [],
            "note": f"The school's {year} annual report couldn't be read automatically.",
        }

    years = report["census_years"]
    total = _numbers(_enrolment(report, "Total"))
    small_school = bool(total) and total[-1] < SMALL_SCHOOL_STUDENTS
    items = [
        *_overall_attendance(report, total),
        *_year_level_attendance(report),
        *_surveys(report, small_school),
        *_enrolments(report, total),
        *_class_size(report),
    ]
    comparable = _has_comparable_figures(report, total)
    if comparable:
        note = (
            f"Based on the school's {year} annual report, "
            f"which covers {years[0]} to {years[-1]}."
        )
    else:
        note = (
            f"There aren't enough figures in the school's {year} annual report "
            "to compare across years."
        )
    if report["parse_status"] == "partial":
        note += " Some figures in that report couldn't be read."
    return {
        "from_year": years[0] if comparable else None,
        "to_year": years[-1] if comparable else None,
        "small_school": small_school,
        "students_per_teacher": _students_per_teacher(report, total),
        "items": items[:MAX_ITEMS],
        "note": note,
    }


def build_enrolment_insights(enrolments: dict) -> dict:
    """Summarise a Catholic or independent school's enrolments, the only figures it has.

    Looks at the latest three years, like the annual reports, so the same threshold
    means the same thing on every page.
    """
    years = enrolments["years"][-3:]
    total = _numbers(enrolments["total"][-3:])
    comparable = bool(total) and len(years) == 3
    note = (
        "Based on the number of full-time students in February each year."
        if comparable
        else "There aren't enough enrolment figures to compare."
    )
    return {
        "from_year": years[0] if comparable else None,
        "to_year": years[-1] if comparable else None,
        "small_school": bool(total) and total[-1] < SMALL_SCHOOL_STUDENTS,
        "students_per_teacher": None,
        "items": (
            _enrolments({"census_years": years}, total, "Full-time enrolment")
            if comparable
            else []
        ),
        "note": note,
    }
