"""Rule-based parsers for the Queensland state school annual report template.

Each parser takes a list of text lines (the whole PDF) and returns the parsed
value(s) plus any issues it noticed. Parsers never raise on bad input — they
return ``None`` for cells they can't read and append a reason to ``issues``.

Some tables (enrolments, workforce composition) can have cells that are
visually blank in the PDF — they're not printed as ``-`` or ``<5``, the number
is just absent. For those tables we parse by **word x-coordinate alignment**
against the year-header row rather than splitting on whitespace.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable

import pdfplumber

from pipeline.models import (
    AttendanceRow,
    ClassSizeRow,
    ContactDetails,
    EnrolmentRow,
    SchoolContext,
    SDARow,
    SurveyItem,
    WorkforceRow,
)


@dataclass(slots=True)
class ParseResult:
    issues: list[str]


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------


def _to_int(cell: str) -> int | None:
    s = cell.strip().replace(",", "")
    if not s:
        return None
    if s == "-":
        return None
    try:
        return int(s)
    except ValueError:
        return None


def _to_pct(cell: str) -> float | None:
    """Convert e.g. '96.7%' or '96.7' to a float (percent, so 96.7 → 96.7)."""
    s = cell.strip().rstrip("%").strip()
    if not s or s == "-":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _workforce_cell(cell: str) -> int | str | None:
    """Table 7 cells may be `<5` (privacy-suppressed). Preserve verbatim."""
    s = cell.strip()
    if not s:
        return None
    if s == "-":
        return None
    if s.startswith("<"):
        return s  # keep as "<5"
    try:
        return int(s.replace(",", ""))
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Positional extraction (for tables with blank/elided cells)
# ---------------------------------------------------------------------------


def _lines_from_words(
    words: list[dict[str, Any]], line_tolerance: float = 3.0
) -> list[list[dict[str, Any]]]:
    """Group pdfplumber words into visual lines by their ``top`` coordinate."""
    lines: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    last_top: float | None = None
    for w in sorted(words, key=lambda w: (w["top"], w["x0"])):
        if last_top is not None and abs(w["top"] - last_top) > line_tolerance:
            lines.append(current)
            current = []
        current.append(w)
        last_top = w["top"]
    if current:
        lines.append(current)
    return lines


def _year_header_row(
    page: Any,
    expected_year_tokens: list[str],
    below_y: float = 0.0,
) -> tuple[list[float], float, float] | None:
    """Find the x-centres of the year-number header tokens (e.g.
    ``['2022','2023','2024','2022','2023','2024']``), the row's y-top, and
    the row's y-bottom. Only considers rows with y-top > ``below_y`` so the
    caller can anchor the search below a specific heading. Returns ``None``
    if the exact sequence isn't found."""
    lines = _lines_from_words(page.extract_words())
    for ln in lines:
        ln_sorted = sorted(ln, key=lambda w: w["x0"])
        top = min(w["top"] for w in ln_sorted)
        if top < below_y:
            continue
        texts = [w["text"] for w in ln_sorted]
        if len(texts) < len(expected_year_tokens):
            continue
        for start in range(0, len(texts) - len(expected_year_tokens) + 1):
            window = texts[start : start + len(expected_year_tokens)]
            if window == expected_year_tokens:
                picked = ln_sorted[start : start + len(expected_year_tokens)]
                centres = [(w["x0"] + w["x1"]) / 2 for w in picked]
                return (
                    centres,
                    min(w["top"] for w in picked),
                    max(w["bottom"] for w in picked),
                )
    return None


def _heading_y_top(page: Any, heading_prefix: str) -> float:
    """Return the y-top of the first line starting with ``heading_prefix``,
    or 0 if not found on this page."""
    for ln in _lines_from_words(page.extract_words()):
        ln_sorted = sorted(ln, key=lambda w: w["x0"])
        text = " ".join(w["text"] for w in ln_sorted)
        if text.startswith(heading_prefix):
            return min(w["top"] for w in ln_sorted)
    return 0.0


def _block_end_top(page: Any, header_bottom: float) -> float:
    """Return the top y-coord of the first "Notes" or "Table N:" line that
    appears below ``header_bottom``. Returns infinity if none is found."""
    for ln in _lines_from_words(page.extract_words()):
        top = min(w["top"] for w in ln)
        if top <= header_bottom + 2:
            continue
        text = " ".join(w["text"] for w in sorted(ln, key=lambda w: w["x0"]))
        if re.match(r"^(Notes|Table\s+\d+:)", text):
            return top
    return float("inf")


def _bucket_cells(
    cells: list[dict[str, Any]],
    column_centres: list[float],
    tolerance: float = 30.0,
) -> list[str | None]:
    """Bucket each cell into its nearest column centre (within tolerance)."""
    out: list[str | None] = [None] * len(column_centres)
    used: set[int] = set()
    for cell in cells:
        cx = (cell["x0"] + cell["x1"]) / 2
        best_idx = None
        best_dist = tolerance
        for i, cc in enumerate(column_centres):
            if i in used:
                continue
            d = abs(cx - cc)
            if d < best_dist:
                best_dist = d
                best_idx = i
        if best_idx is not None:
            out[best_idx] = cell["text"]
            used.add(best_idx)
    return out


def _find_line(lines: list[str], needle: str, start: int = 0) -> int | None:
    needle_l = needle.lower()
    for i in range(start, len(lines)):
        if needle_l in lines[i].lower():
            return i
    return None


def _table_block(
    lines: list[str],
    heading_match: Callable[[str], bool],
    *,
    start: int = 0,
    stop_markers: tuple[str, ...] = ("Notes", "Table ", "School annual report"),
) -> tuple[int, list[str]] | None:
    """Return (heading_line_index, lines_up_to_next_stop) for a table found by
    matching the heading line. ``stop_markers`` are case-insensitive prefixes
    on a line that signal the table has ended."""
    for i in range(start, len(lines)):
        if heading_match(lines[i]):
            body: list[str] = []
            for j in range(i + 1, len(lines)):
                stripped = lines[j].strip()
                if not stripped:
                    continue
                if any(stripped.lower().startswith(m.lower()) for m in stop_markers):
                    break
                body.append(stripped)
            return i, body
    return None


# ---------------------------------------------------------------------------
# Years detection
# ---------------------------------------------------------------------------


_YEAR_TRIPLE = re.compile(r"\b(20\d{2})\s+(20\d{2})\s+(20\d{2})\b")


def detect_census_years(lines: list[str]) -> tuple[list[int], str | None]:
    """Find the first `YYYY YYYY YYYY` triple that appears between the Table 1
    heading and the first data row. Returns ([y1, y2, y3], None) or ([], reason)."""
    t1 = _find_line(lines, "Table 1:")
    if t1 is None:
        return [], "no Table 1 heading"
    for j in range(t1 + 1, min(t1 + 10, len(lines))):
        m = _YEAR_TRIPLE.search(lines[j])
        if m:
            years = [int(m.group(1)), int(m.group(2)), int(m.group(3))]
            if years != sorted(years):
                return [], f"year triple out of order: {years}"
            return years, None
    return [], "no year triple near Table 1"


# ---------------------------------------------------------------------------
# School context + contact details
# ---------------------------------------------------------------------------


_IPS_PATTERN = re.compile(r"Independent Public School\s+(Yes|No)\b", re.IGNORECASE)
_COED_PATTERN = re.compile(
    r"Coeducational or single sex\s+(Coeducational|All boys|All girls|Single sex.*)$"
)
_YLO_PATTERN = re.compile(r"Year levels offered in \d{4}\s+(.+)$")


def parse_school_context(lines: list[str]) -> tuple[SchoolContext, list[str]]:
    issues: list[str] = []
    ctx = SchoolContext()
    for line in lines:
        s = line.strip()
        if ctx.independent_public_school is None:
            m = _IPS_PATTERN.search(s)
            if m:
                ctx.independent_public_school = m.group(1).lower() == "yes"
        if ctx.coeducational_or_single_sex is None:
            m = _COED_PATTERN.search(s)
            if m:
                ctx.coeducational_or_single_sex = m.group(1).strip()
        if ctx.year_levels_offered is None:
            m = _YLO_PATTERN.search(s)
            if m:
                ctx.year_levels_offered = m.group(1).strip()
    if ctx.coeducational_or_single_sex is None:
        issues.append("school_context: coeducational line not found")
    if ctx.independent_public_school is None:
        issues.append("school_context: Independent Public School line not found")
    if ctx.year_levels_offered is None:
        issues.append("school_context: year levels offered line not found")
    return ctx, issues


_PHONE_PATTERN = re.compile(r"Phone\s+(.+?)\s*$")
_FAX_PATTERN = re.compile(r"Fax\s+(.+?)\s*$")
_EMAIL_PATTERN = re.compile(r"Email\s+(\S+@\S+)\s*$")
_WEBSITE_PATTERN = re.compile(r"Website\s+(https?://\S+)\s*$")
_POSTAL_PATTERN = re.compile(r"Postal Address\s+(.+?)\s*$")


def parse_contact(lines: list[str]) -> tuple[ContactDetails, list[str]]:
    issues: list[str] = []
    c = ContactDetails()
    # Find the Contact details section
    start = _find_line(lines, "Contact details")
    if start is None:
        issues.append("contact: section heading not found")
        return c, issues
    # Postal address can span multiple lines until we hit another labeled field.
    postal_parts: list[str] = []
    collecting_postal = False
    for j in range(start + 1, min(start + 40, len(lines))):
        s = lines[j].strip()
        if not s:
            continue
        if s.lower().startswith(("disclaimer", "contact details")):
            continue
        # Labelled lines end postal-collection
        m_postal = _POSTAL_PATTERN.match(s)
        if m_postal:
            postal_parts = [m_postal.group(1).strip()]
            collecting_postal = True
            continue
        # Phone/Fax/Email/Website end postal-collection
        for pat, setter in (
            (_PHONE_PATTERN, "phone"),
            (_FAX_PATTERN, "fax"),
            (_EMAIL_PATTERN, "email"),
            (_WEBSITE_PATTERN, "website"),
        ):
            m = pat.match(s)
            if m:
                setattr(c, setter, m.group(1).strip())
                collecting_postal = False
                break
        else:
            # If we're still collecting postal address lines, append.
            if collecting_postal and not any(
                s.lower().startswith(k) for k in ("phone", "fax", "email", "website")
            ):
                postal_parts.append(s)
    if postal_parts:
        c.postal_address = " ".join(postal_parts).strip()
    else:
        issues.append("contact: no postal address found")
    return c, issues


# ---------------------------------------------------------------------------
# Table 1 — Student enrolments by year level
# ---------------------------------------------------------------------------


_ENROLMENT_LABEL = re.compile(
    r"^(Year\s+\d+|Prep Year|Prep|Early Childhood|Kindy|Total)$",
    re.IGNORECASE,
)


def parse_enrolments_positional(
    pdf: Any, census_years: list[int]
) -> tuple[list[EnrolmentRow], list[str]]:
    """Parse Table 1 using x-coordinate alignment against the year-header row.

    This is needed for small-roll schools (e.g. Birdsville) whose rows have
    blank cells that drop out of simple whitespace-split text extraction.
    """
    issues: list[str] = []
    if len(census_years) != 3:
        return [], ["enrolments: census_years not detected; can't align columns"]
    year_tokens = [str(y) for y in census_years] * 2  # Feb cols then Aug cols

    found = None
    for page in pdf.pages:
        if "Table 1:" in (page.extract_text() or ""):
            header = _year_header_row(page, year_tokens)
            if header is not None:
                found = (page, header)
                break
    if found is None:
        return [], ["enrolments: Table 1 year-header row not found on any page"]
    page, (centres, header_top, header_bottom) = found
    end_top = _block_end_top(page, header_bottom)

    rows: list[EnrolmentRow] = []
    for ln in _lines_from_words(page.extract_words()):
        ln_sorted = sorted(ln, key=lambda w: w["x0"])
        if not ln_sorted:
            continue
        top = ln_sorted[0]["top"]
        if top <= header_bottom + 2:
            continue
        if top >= end_top:
            break
        for n_label_words in (3, 2, 1):
            if n_label_words > len(ln_sorted):
                continue
            label = " ".join(w["text"] for w in ln_sorted[:n_label_words])
            if _ENROLMENT_LABEL.fullmatch(label):
                data_cells = ln_sorted[n_label_words:]
                bucketed = _bucket_cells(data_cells, centres)
                feb = [_to_int(x) if x else None for x in bucketed[:3]]
                aug = [_to_int(x) if x else None for x in bucketed[3:]]
                rows.append(EnrolmentRow(year_level=label, february=feb, august=aug))
                break
    if not rows:
        issues.append("enrolments: no data rows parsed by positional alignment")
    return rows, issues


# ---------------------------------------------------------------------------
# Table 2 — Average class sizes
# ---------------------------------------------------------------------------


_CLASSSIZE_ROW = re.compile(
    r"^((?:Prep|Year\s+\d+)\s*[-–—]\s*(?:Year\s+\d+|Year\s+\d+))\s+(.+)$"
)


def parse_class_sizes(lines: list[str]) -> tuple[list[ClassSizeRow], list[str]]:
    issues: list[str] = []
    block = _table_block(
        lines,
        lambda s: s.strip().startswith("Table 2:")
        and "class size" in s.lower(),
    )
    if block is None:
        return [], ["class_sizes: Table 2 heading not found"]
    _, body = block
    # Some schools print "Class size data is not available for this school."
    # instead of a table. Match the exact sentence, not any "not available".
    for raw in body:
        if "class size data is not available" in raw.lower():
            return [], []
    rows: list[ClassSizeRow] = []
    for raw in body:
        m = _CLASSSIZE_ROW.match(raw)
        if not m:
            continue
        phase = m.group(1).strip()
        nums = re.findall(r"[-\d]+", m.group(2))
        if len(nums) != 3:
            issues.append(
                f"class_sizes: expected 3 numeric cells in {raw!r}, got {len(nums)}"
            )
            continue
        rows.append(ClassSizeRow(phase_range=phase, values=[_to_int(x) for x in nums]))
    if not rows:
        issues.append("class_sizes: no data rows parsed")
    return rows, issues


# ---------------------------------------------------------------------------
# Tables 3-5 — Parent / Student / Staff surveys
# ---------------------------------------------------------------------------


# A cell may be a percentage (``96.7%``) or ``DW`` (data withheld — appears
# when results are suppressed, e.g. for small cohorts).
_SURVEY_CELL = r"(?:\d+\.\d+%|DW)"
_SURVEY_ROW = re.compile(
    rf"^(?P<stmt>.+?)\s+(?P<a>{_SURVEY_CELL})\s+(?P<b>{_SURVEY_CELL})\s+(?P<c>{_SURVEY_CELL})\s*$"
)


def _survey_value(cell: str) -> float | None:
    s = cell.strip()
    if s == "DW":
        return None
    return _to_pct(s)


def _parse_survey_block(
    lines: list[str], table_num: int, kind_marker: str
) -> tuple[list[SurveyItem], list[str]]:
    issues: list[str] = []
    needle = f"Table {table_num}:"
    block = _table_block(
        lines,
        lambda s: s.strip().startswith(needle) and kind_marker.lower() in s.lower(),
    )
    if block is None:
        return [], [f"survey: Table {table_num} ({kind_marker}) heading not found"]
    _, body = block
    # Special schools (and some tiny schools) print "Survey data is not available
    # for this school." as a complete placeholder line in place of the whole
    # table. Match that exact sentence so we don't trip on footnotes like
    # "* data not available" that can appear below a partially-populated table.
    for raw in body:
        if "survey data is not available" in raw.lower():
            return [], []
    rows: list[SurveyItem] = []
    for raw in body:
        # Skip header rows like "Percentage of parents/caregivers who agree¹ that: 2022 2023 2024"
        if "agree" in raw.lower() and "%" not in raw and "DW" not in raw:
            continue
        m = _SURVEY_ROW.match(raw)
        if not m:
            continue
        stmt = m.group("stmt").strip()
        nationally = stmt.endswith("²")
        stmt_clean = stmt.rstrip("²").rstrip("¹").strip()
        rows.append(
            SurveyItem(
                statement=stmt_clean,
                nationally_agreed=nationally,
                values=[
                    _survey_value(m.group("a")),
                    _survey_value(m.group("b")),
                    _survey_value(m.group("c")),
                ],
            )
        )
    if not rows:
        issues.append(f"survey Table {table_num}: no data rows parsed")
    return rows, issues


def parse_parent_survey(lines: list[str]) -> tuple[list[SurveyItem], list[str]]:
    return _parse_survey_block(lines, 3, "Parent/Caregiver Survey")


def parse_student_survey(lines: list[str]) -> tuple[list[SurveyItem], list[str]]:
    return _parse_survey_block(lines, 4, "Student Survey")


def parse_staff_survey(lines: list[str]) -> tuple[list[SurveyItem], list[str]]:
    return _parse_survey_block(lines, 5, "Staff Survey")


# ---------------------------------------------------------------------------
# Table 6 — School disciplinary absences
# ---------------------------------------------------------------------------

_SDA_ROW = re.compile(
    r"^(Short suspension|Long suspension|Exclusion|Cancellation|Total)\s+(.+)$",
    re.IGNORECASE,
)


def parse_sda(lines: list[str]) -> tuple[list[SDARow], list[str]]:
    issues: list[str] = []
    block = _table_block(
        lines,
        lambda s: s.strip().startswith("Table 6:")
        and "disciplinary" in s.lower(),
    )
    if block is None:
        return [], ["sda: Table 6 heading not found"]
    _, body = block
    rows: list[SDARow] = []
    for raw in body:
        m = _SDA_ROW.match(raw)
        if not m:
            continue
        cat = m.group(1).strip()
        nums = re.findall(r"[-\d,]+", m.group(2))
        if len(nums) != 3:
            issues.append(
                f"sda: expected 3 numeric cells in {raw!r}, got {len(nums)}"
            )
            continue
        rows.append(SDARow(category=cat, values=[_to_int(x) for x in nums]))
    if not rows:
        issues.append("sda: no data rows parsed")
    return rows, issues


# ---------------------------------------------------------------------------
# Table 7 — Workforce composition
# ---------------------------------------------------------------------------


_WORKFORCE_LABEL = re.compile(r"^(Headcount|FTE)$")


def parse_workforce_positional(
    pdf: Any, census_years: list[int]
) -> tuple[list[WorkforceRow], list[str]]:
    """Parse Table 7 by column alignment. Handles schools with zero-count
    Indigenous staff (cells visually blank) and 2025 reports whose latest
    Indigenous column is suppressed."""
    issues: list[str] = []
    if len(census_years) != 3:
        return [], ["workforce: census_years not detected; can't align columns"]
    year_tokens = [str(y) for y in census_years] * 3  # 3 staff groups × 3 years

    found = None
    for page in pdf.pages:
        if "Table 7:" in (page.extract_text() or ""):
            header = _year_header_row(page, year_tokens)
            if header is not None:
                found = (page, header)
                break
    if found is None:
        return [], ["workforce: Table 7 year-header row not found on any page"]
    page, (centres, header_top, header_bottom) = found
    end_top = _block_end_top(page, header_bottom)

    rows: list[WorkforceRow] = []
    for ln in _lines_from_words(page.extract_words()):
        ln_sorted = sorted(ln, key=lambda w: w["x0"])
        if not ln_sorted:
            continue
        top = ln_sorted[0]["top"]
        if top <= header_bottom + 2:
            continue
        if top >= end_top:
            break
        label = ln_sorted[0]["text"]
        if not _WORKFORCE_LABEL.fullmatch(label):
            continue
        data_cells = ln_sorted[1:]
        bucketed = _bucket_cells(data_cells, centres)
        teaching = [_workforce_cell(x) if x else None for x in bucketed[0:3]]
        non_teaching = [_workforce_cell(x) if x else None for x in bucketed[3:6]]
        indigenous = [_workforce_cell(x) if x else None for x in bucketed[6:9]]
        rows.append(
            WorkforceRow(
                measure=label,
                teaching=teaching,
                non_teaching=non_teaching,
                indigenous=indigenous,
            )
        )
    if not rows:
        issues.append("workforce: no data rows parsed")
    return rows, issues


# ---------------------------------------------------------------------------
# Table 8 — Overall attendance rate
# ---------------------------------------------------------------------------


_OVERALL_ATT = re.compile(
    r"Overall attendance rate for students at this school\s+(.+)$"
)


def parse_overall_attendance(lines: list[str]) -> tuple[list[float | None], list[str]]:
    issues: list[str] = []
    # Find the row — it always appears directly after Table 8 heading.
    block = _table_block(
        lines,
        lambda s: s.strip().startswith("Table 8:")
        and "overall" in s.lower(),
    )
    if block is None:
        return [], ["overall_attendance: Table 8 heading not found"]
    _, body = block
    for raw in body:
        m = _OVERALL_ATT.match(raw)
        if not m:
            continue
        nums = re.findall(r"\d+(?:\.\d+)?", m.group(1))
        if len(nums) != 3:
            issues.append(
                f"overall_attendance: expected 3 numbers in {raw!r}, got {len(nums)}"
            )
            continue
        return [_to_pct(n) for n in nums], issues
    issues.append("overall_attendance: data row not found")
    return [], issues


# ---------------------------------------------------------------------------
# Table 9 — Attendance by year level
# ---------------------------------------------------------------------------


_YEAR_LEVEL_LABEL = re.compile(
    r"^(Year\s+\d+|Prep Year|Prep|Early Childhood|Kindy|Total)\s+(.+)$",
    re.IGNORECASE,
)


_ATTENDANCE_LABEL = re.compile(
    r"^(Year\s+\d+|Prep Year|Prep|Early Childhood|Kindy)$",
    re.IGNORECASE,
)


def _attendance_cell(cell: str) -> float | None:
    s = cell.strip()
    if s == "DW" or not s:
        return None
    return _to_pct(s)


def parse_attendance_by_year_positional(
    pdf: Any, census_years: list[int]
) -> tuple[list[AttendanceRow], list[str]]:
    """Positional parse of Table 9 — handles elided blank cells and DW."""
    issues: list[str] = []
    if len(census_years) != 3:
        return [], ["attendance_by_year: census_years not detected"]
    year_tokens = [str(y) for y in census_years]

    found = None
    for page in pdf.pages:
        if "Table 9:" in (page.extract_text() or ""):
            # Anchor the search below the Table 9 heading so we don't pick up
            # Table 8's year row, which has the same tokens.
            below = _heading_y_top(page, "Table 9:")
            header = _year_header_row(page, year_tokens, below_y=below)
            if header is not None:
                found = (page, header)
                break
    if found is None:
        return [], ["attendance_by_year: Table 9 year-header row not found"]
    page, (centres, header_top, header_bottom) = found
    end_top = _block_end_top(page, header_bottom)

    rows: list[AttendanceRow] = []
    for ln in _lines_from_words(page.extract_words()):
        ln_sorted = sorted(ln, key=lambda w: w["x0"])
        if not ln_sorted:
            continue
        top = ln_sorted[0]["top"]
        if top <= header_bottom + 2:
            continue
        if top >= end_top:
            break
        for n_label_words in (2, 1):
            if n_label_words > len(ln_sorted):
                continue
            label = " ".join(w["text"] for w in ln_sorted[:n_label_words])
            if _ATTENDANCE_LABEL.fullmatch(label):
                data_cells = ln_sorted[n_label_words:]
                bucketed = _bucket_cells(data_cells, centres)
                rows.append(
                    AttendanceRow(
                        year_level=label,
                        values=[_attendance_cell(x) if x else None for x in bucketed],
                    )
                )
                break
    if not rows:
        issues.append("attendance_by_year: no data rows parsed")
    return rows, issues
