"""Rule-based parsers for the Queensland state school annual report template.

Each parser takes a list of text lines (the whole PDF) and returns the parsed
value(s) plus any issues it noticed. Parsers never raise on bad input — they
return ``None`` for cells they can't read and append a reason to ``issues``.

Some tables (enrolments, workforce composition) can have cells that are
visually blank in the PDF — they're not printed as ``-`` or ``<5``, the number
is just absent. For those tables we parse by **word x-coordinate alignment**
against the year-header row rather than splitting on whitespace.

Class sizes, surveys, disciplinary absences and attendance normally have a value
in every year column, so they're read from the text. When a row has fewer values
than years (a tiny school with no students one year, say), the text can't show
which years they belong to, so the whole table is read by position instead.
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


def _table_body(lines: list[str], table_num: int) -> list[str]:
    block = _table_block(lines, lambda s: s.strip().startswith(f"Table {table_num}:"))
    return block[1] if block else []


def _says_not_available(body: list[str]) -> bool:
    """Whether a table is replaced by the template's placeholder sentence, e.g.
    "Enrolment data is not available for this school." The "is" matters: the
    footnote "* data not available" also appears below populated tables."""
    return any("data is not available" in raw.lower() for raw in body)


# ---------------------------------------------------------------------------
# Sparse tables: rows with fewer values than years
# ---------------------------------------------------------------------------


_YEAR_TOKEN = re.compile(r"20\d{2}")
_GRID_END = re.compile(r"^(Notes\b|Table\s+\d+:|\d{4} School annual report)")

# Values sit within a few points of their year's centre, and columns are at
# least 40 points apart, so anything further out than this is not a clean read.
_COLUMN_TOLERANCE = 15.0


@dataclass(slots=True)
class _Grid:
    """A table on the page: its year columns and the lines around them."""

    years: list[int]
    centres: list[float]
    above: list[list[dict[str, Any]]]  # between the heading and the year row
    rows: list[list[dict[str, Any]]]  # below the year row


def _centre(word: dict[str, Any]) -> float:
    return (word["x0"] + word["x1"]) / 2


def _line_text(line: list[dict[str, Any]]) -> str:
    return " ".join(w["text"] for w in line)


def _table_grid(pdf: Any, table_num: int) -> _Grid | None:
    """Locate a table by its heading and read whichever year columns it has."""
    for page in pdf.pages:
        lines = [
            sorted(ln, key=lambda w: w["x0"]) for ln in _lines_from_words(page.extract_words())
        ]
        block: list[list[dict[str, Any]]] | None = None
        for ln in lines:
            text = _line_text(ln)
            if block is None:
                if text.startswith(f"Table {table_num}:"):
                    block = []
            elif _GRID_END.match(text):
                break
            else:
                block.append(ln)
        if block is None:
            continue
        for i, ln in enumerate(block):
            columns: list[dict[str, Any]] = []
            for w in reversed(ln):
                if not _YEAR_TOKEN.fullmatch(w["text"]):
                    break
                columns.insert(0, w)
            if columns:
                return _Grid(
                    years=[int(w["text"]) for w in columns],
                    centres=[_centre(w) for w in columns],
                    above=block[:i],
                    rows=block[i + 1 :],
                )
        return None
    return None


def _grid_rows(
    grid: _Grid, cell: re.Pattern[str]
) -> tuple[list[tuple[str, list[str | None]]], list[str]]:
    """Split each line into (label, one cell per column). A row is dropped, with
    a reason, if any value isn't a valid cell sitting under its own column."""
    left = grid.centres[0] - _COLUMN_TOLERANCE
    rows: list[tuple[str, list[str | None]]] = []
    problems: list[str] = []
    for ln in grid.rows:
        label = _line_text([w for w in ln if _centre(w) < left])
        cells: list[str | None] = [None] * len(grid.centres)
        for w in ln:
            if _centre(w) < left:
                continue
            distance, i = min((abs(_centre(w) - c), i) for i, c in enumerate(grid.centres))
            if distance > _COLUMN_TOLERANCE or cells[i] or not cell.fullmatch(w["text"]):
                problems.append(f"can't place {w['text']!r} under a year in {_line_text(ln)!r}")
                break
            cells[i] = w["text"]
        else:
            rows.append((label, cells))
    return rows, problems


def _rows_by_position(
    pdf: Any, table_num: int, census_years: list[int], cell: re.Pattern[str]
) -> tuple[list[tuple[str, list[str | None]]], list[str]]:
    """Read a one-value-per-year table by position. Cells are aligned to
    ``census_years``: a blank cell, or a year with no column, is ``None``."""
    if len(census_years) != 3:
        return [], ["census_years not detected; can't align columns"]
    grid = _table_grid(pdf, table_num)
    if grid is None:
        return [], [f"Table {table_num} year-header row not found"]
    if grid.years != sorted(set(grid.years)) or not set(grid.years) <= set(census_years):
        return [], [f"Table {table_num} has unexpected year columns {grid.years}"]
    rows, problems = _grid_rows(grid, cell)
    aligned = [
        (label, [dict(zip(grid.years, cells, strict=True)).get(y) for y in census_years])
        for label, cells in rows
    ]
    return aligned, problems


# ---------------------------------------------------------------------------
# Years detection
# ---------------------------------------------------------------------------


_YEAR_TRIPLE = re.compile(r"\b(20\d{2})\s+(20\d{2})\s+(20\d{2})\b")
_TABLE_NUMBERS = range(1, 10)


def has_numbered_tables(lines: list[str]) -> bool:
    """Whether this is the department's template, where every table is numbered."""
    return any(re.match(r"\s*Table\s+[1-9]:", line) for line in lines)


def _year_triple(body: list[str]) -> list[int] | None:
    for line in body:
        m = _YEAR_TRIPLE.search(line)
        if m:
            years = [int(y) for y in m.groups()]
            return years if years == list(range(years[0], years[0] + 3)) else None
    return None


def detect_census_years(lines: list[str]) -> tuple[list[int], str | None]:
    """Read the three years the report covers from its table headers.
    Returns ([y1, y2, y3], None) or ([], reason).

    Table 1 normally has them. It's missing years, or missing altogether, when a
    school had no students for part of the period. The other tables still print
    all three, so fall back to those as long as they agree with each other.
    """
    if _find_line(lines, "Table 1:") is None:
        return [], "no Table 1 heading"
    bodies = [_table_body(lines, n) for n in _TABLE_NUMBERS]
    years = _year_triple(bodies[0])
    if years:
        return years, None

    found = {tuple(t) for t in map(_year_triple, bodies) if t}
    if len(found) == 1:
        return list(found.pop()), None
    if found:
        return [], f"tables disagree about the years covered: {sorted(found)}"
    if all(_says_not_available(b) or _workforce_not_yet_available(b) for b in bodies):
        return [], "every table in this report says its data is not available"
    return [], "no table has three consecutive year columns"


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


_ENROLMENT_CELL = re.compile(r"[\d,]+|-")

# The 2025 template labels the August census columns "CEN".
_ENROLMENT_GROUPS = {"February": "february", "August": "august", "CEN": "august"}


def _enrolments_missing_years(
    pdf: Any, census_years: list[int]
) -> tuple[list[EnrolmentRow], list[str]]:
    """Table 1 when it doesn't have all six columns. A year with no students is
    left out, and so is the whole August group if there were none in any year."""
    grid = _table_grid(pdf, 1)
    if grid is None:
        return [], ["enrolments: Table 1 year-header row not found on any page"]

    # Years restart at the first column of each group.
    starts = [i for i, y in enumerate(grid.years) if i == 0 or y <= grid.years[i - 1]]
    columns: list[tuple[str, int]] = []
    for start, end in zip(starts, [*starts[1:], len(grid.years)], strict=True):
        labels = {
            _ENROLMENT_GROUPS[w["text"]]
            for ln in grid.above
            for w in ln
            if w["text"] in _ENROLMENT_GROUPS
            and grid.centres[start] - 30 < _centre(w) < grid.centres[end - 1] + 30
        }
        if len(labels) != 1:
            return [], ["enrolments: can't tell February columns from August columns"]
        group = labels.pop()
        columns += [(group, y) for y in grid.years[start:end]]
    if len(set(columns)) != len(columns) or not {y for _, y in columns} <= set(census_years):
        return [], [f"enrolments: Table 1 has unexpected year columns {grid.years}"]

    raw_rows, problems = _grid_rows(grid, _ENROLMENT_CELL)
    rows: list[EnrolmentRow] = []
    for label, cells in raw_rows:
        if not _ENROLMENT_LABEL.fullmatch(label):
            continue
        by_column = dict(zip(columns, cells, strict=True))
        feb, aug = (
            [_to_int(by_column.get((group, y)) or "") for y in census_years]
            for group in ("february", "august")
        )
        rows.append(EnrolmentRow(year_level=label, february=feb, august=aug))
    issues = [f"enrolments: {p}" for p in problems]
    if not rows:
        issues.append("enrolments: no data rows parsed by positional alignment")
    return rows, issues


def parse_enrolments_positional(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[EnrolmentRow], list[str]]:
    """Parse Table 1 using x-coordinate alignment against the year-header row.

    This is needed for small-roll schools (e.g. Birdsville) whose rows have
    blank cells that drop out of simple whitespace-split text extraction.
    """
    issues: list[str] = []
    if _says_not_available(_table_body(lines, 1)):
        return [], []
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
        return _enrolments_missing_years(pdf, census_years)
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


_PHASE = r"(?:Prep|Year\s+\d+)\s*[-–—]\s*Year\s+\d+"
_CLASSSIZE_ROW = re.compile(rf"^({_PHASE})\s+(.+)$")
_CLASSSIZE_CELL = re.compile(r"\d+|-")


def _class_sizes_by_position(
    pdf: Any, census_years: list[int]
) -> tuple[list[ClassSizeRow], list[str]]:
    raw_rows, problems = _rows_by_position(pdf, 2, census_years, _CLASSSIZE_CELL)
    rows = [
        ClassSizeRow(phase_range=label, values=[_to_int(c or "") for c in cells])
        for label, cells in raw_rows
        if re.fullmatch(_PHASE, label) and any(cells)
    ]
    issues = [f"class_sizes: {p}" for p in problems]
    if not rows and not issues:
        issues.append("class_sizes: no data rows parsed")
    return rows, issues


def parse_class_sizes(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[ClassSizeRow], list[str]]:
    issues: list[str] = []
    block = _table_block(
        lines,
        lambda s: s.strip().startswith("Table 2:")
        and "class size" in s.lower(),
    )
    if block is None:
        return [], ["class_sizes: Table 2 heading not found"]
    _, body = block
    if _says_not_available(body):
        return [], []
    rows: list[ClassSizeRow] = []
    for raw in body:
        m = _CLASSSIZE_ROW.match(raw)
        if not m:
            continue
        phase = m.group(1).strip()
        nums = re.findall(r"[-\d]+", m.group(2))
        if len(nums) != 3:
            return _class_sizes_by_position(pdf, census_years)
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


_SURVEY_PARTIAL_ROW = re.compile(rf"\s{_SURVEY_CELL}\s*$")
# Every statement is a sentence; ¹ and ² are footnote markers.
_STATEMENT_END = re.compile(r"[.?!][¹²³]*$")
# Lines that can follow the last row and are never part of a statement.
_NOT_A_STATEMENT = re.compile(
    r"^(\*|\d+\.\s|Notes\b|Table\s+\d+:|\d{4} School annual report|Percentage of )"
)


def _join_wrapped_statements(
    rows: list[tuple[str, list[str | None]]],
) -> tuple[list[tuple[str, list[str | None]]], list[str]]:
    """Rejoin statements that wrap. The values are printed beside the first line,
    so a line without values continues the row above it, but only while that
    row's sentence is unfinished. That keeps footnotes out."""
    joined: list[tuple[str, list[str | None]]] = []
    unfinished = False
    for text, cells in rows:
        if any(cells):
            joined.append((text, cells))
        elif unfinished and not _NOT_A_STATEMENT.match(text):
            joined[-1] = (f"{joined[-1][0]} {text}", joined[-1][1])
        else:
            unfinished = False
            continue
        unfinished = not _STATEMENT_END.search(joined[-1][0])
    cut_off = [
        f"statement may be cut off: {text!r}"
        for text, _ in joined
        if not _STATEMENT_END.search(text)
    ]
    return joined, cut_off


def _parse_survey_block(
    lines: list[str], pdf: Any, census_years: list[int], table_num: int, kind_marker: str
) -> tuple[list[SurveyItem], list[str]]:
    needle = f"Table {table_num}:"
    block = _table_block(
        lines,
        lambda s: s.strip().startswith(needle) and kind_marker.lower() in s.lower(),
    )
    if block is None:
        return [], [f"survey: Table {table_num} ({kind_marker}) heading not found"]
    _, body = block
    if _says_not_available(body):
        return [], []

    raw_rows: list[tuple[str, list[str | None]]] = []
    problems: list[str] = []
    for raw in body:
        m = _SURVEY_ROW.match(raw)
        if m:
            raw_rows.append((m.group("stmt").strip(), [m.group("a"), m.group("b"), m.group("c")]))
        elif _SURVEY_PARTIAL_ROW.search(raw):
            raw_rows, problems = _rows_by_position(
                pdf, table_num, census_years, re.compile(_SURVEY_CELL)
            )
            break
        else:
            raw_rows.append((raw, [None, None, None]))

    joined, cut_off = _join_wrapped_statements(raw_rows)
    rows = [
        SurveyItem(
            statement=text.rstrip("¹²³").strip(),
            nationally_agreed=text.endswith("²"),
            values=[_survey_value(cell or "") for cell in cells],
        )
        for text, cells in joined
    ]
    issues = [f"survey Table {table_num}: {p}" for p in problems + cut_off]
    if not rows and not issues:
        issues.append(f"survey Table {table_num}: no data rows parsed")
    return rows, issues


def parse_parent_survey(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[SurveyItem], list[str]]:
    return _parse_survey_block(lines, pdf, census_years, 3, "Parent/Caregiver Survey")


def parse_student_survey(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[SurveyItem], list[str]]:
    return _parse_survey_block(lines, pdf, census_years, 4, "Student Survey")


def parse_staff_survey(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[SurveyItem], list[str]]:
    return _parse_survey_block(lines, pdf, census_years, 5, "Staff Survey")


# ---------------------------------------------------------------------------
# Table 6 — School disciplinary absences
# ---------------------------------------------------------------------------

_SDA_CATEGORY = r"(?:Short suspension|Long suspension|Exclusion|Cancellation|Total)"
_SDA_ROW = re.compile(rf"^({_SDA_CATEGORY})\s+(.+)$", re.IGNORECASE)
_SDA_CELL = re.compile(r"[\d,]+|-")


def _sda_by_position(pdf: Any, census_years: list[int]) -> tuple[list[SDARow], list[str]]:
    raw_rows, problems = _rows_by_position(pdf, 6, census_years, _SDA_CELL)
    issues = [f"sda: {p}" for p in problems]
    table = [
        (label, cells)
        for label, cells in raw_rows
        if re.fullmatch(_SDA_CATEGORY, label, re.IGNORECASE)
    ]
    if not table and not issues:
        issues.append("sda: no data rows parsed")
    # A school with no students all period prints the categories and no counts,
    # which isn't the same as zero: leave those rows out.
    rows = [
        SDARow(category=label, values=[_to_int(c or "") for c in cells])
        for label, cells in table
        if any(cells)
    ]
    return rows, issues


def parse_sda(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[SDARow], list[str]]:
    issues: list[str] = []
    block = _table_block(
        lines,
        lambda s: s.strip().startswith("Table 6:")
        and "disciplinary" in s.lower(),
    )
    if block is None:
        return [], ["sda: Table 6 heading not found"]
    _, body = block
    if _says_not_available(body):
        return [], []
    rows: list[SDARow] = []
    for raw in body:
        m = _SDA_ROW.match(raw)
        if not m:
            continue
        cat = m.group(1).strip()
        nums = re.findall(r"[-\d,]+", m.group(2))
        if len(nums) != 3:
            return _sda_by_position(pdf, census_years)
        rows.append(SDARow(category=cat, values=[_to_int(x) for x in nums]))
    if not rows:
        return _sda_by_position(pdf, census_years)
    return rows, issues


# ---------------------------------------------------------------------------
# Table 7 — Workforce composition
# ---------------------------------------------------------------------------


_WORKFORCE_LABEL = re.compile(r"^(Headcount|FTE)$")


def _workforce_not_yet_available(body: list[str]) -> bool:
    """Table 7's own placeholder: "* data not yet available" under a header with
    no year columns. With year columns it's only a footnote."""
    return any("data not yet available" in raw.lower() for raw in body) and not any(
        _YEAR_TOKEN.search(raw) for raw in body
    )


def parse_workforce_positional(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[WorkforceRow], list[str]]:
    """Parse Table 7 by column alignment. Handles schools with zero-count
    Indigenous staff (cells visually blank) and 2025 reports whose latest
    Indigenous column is suppressed."""
    issues: list[str] = []
    if _workforce_not_yet_available(_table_body(lines, 7)):
        return [], []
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


_ATTENDANCE_CELL = re.compile(r"\d+(?:\.\d+)?%|DW")


def _overall_attendance_by_position(
    pdf: Any, census_years: list[int]
) -> tuple[list[float | None], list[str]]:
    rows, problems = _rows_by_position(pdf, 8, census_years, _ATTENDANCE_CELL)
    if problems:
        return [], [f"overall_attendance: {p}" for p in problems]
    for label, cells in rows:
        if label.startswith("Overall attendance rate"):
            return [_attendance_cell(c or "") for c in cells], []
    return [], ["overall_attendance: data row not found"]


def parse_overall_attendance(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[float | None], list[str]]:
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
    if _says_not_available(body):
        return [], []
    for raw in body:
        m = _OVERALL_ATT.match(raw)
        if not m:
            continue
        nums = re.findall(r"\d+(?:\.\d+)?", m.group(1))
        if len(nums) != 3:
            return _overall_attendance_by_position(pdf, census_years)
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


def _attendance_missing_years(
    pdf: Any, census_years: list[int]
) -> tuple[list[AttendanceRow], list[str]]:
    """Table 9 when it has fewer than three year columns."""
    raw_rows, problems = _rows_by_position(pdf, 9, census_years, _ATTENDANCE_CELL)
    rows = [
        AttendanceRow(year_level=label, values=[_attendance_cell(c or "") for c in cells])
        for label, cells in raw_rows
        if _ATTENDANCE_LABEL.fullmatch(label)
    ]
    issues = [f"attendance_by_year: {p}" for p in problems]
    if not rows and not issues:
        issues.append("attendance_by_year: no data rows parsed")
    return rows, issues


def parse_attendance_by_year_positional(
    lines: list[str], pdf: Any, census_years: list[int]
) -> tuple[list[AttendanceRow], list[str]]:
    """Positional parse of Table 9 — handles elided blank cells and DW."""
    issues: list[str] = []
    if _says_not_available(_table_body(lines, 9)):
        return [], []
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
        return _attendance_missing_years(pdf, census_years)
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
