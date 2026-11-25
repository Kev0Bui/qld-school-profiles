"""Typed schema for a parsed Queensland state school annual report.

Every parsed field is either a confirmed value or `None`. The parser never
guesses: if a cell can't be read confidently, it writes `null` and appends a
line to `parse_issues`. The `parse_status` summarises the whole report:

- ``ok``       — every expected section parsed cleanly.
- ``partial``  — at least one expected section had issues but the report is
                 structurally intact (useful data was still extracted).
- ``failed``   — the PDF couldn't be opened or the template wasn't recognised.

All list fields align positionally to ``census_years`` — the three years the
tables report on, ordered oldest → newest. For a 2024 report that's
``[2022, 2023, 2024]``.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


ParseStatus = Literal["ok", "partial", "failed"]


class EnrolmentRow(BaseModel):
    year_level: str
    february: list[int | None] = Field(default_factory=list)
    august: list[int | None] = Field(default_factory=list)


class ClassSizeRow(BaseModel):
    phase_range: str
    values: list[int | None] = Field(default_factory=list)


class SurveyItem(BaseModel):
    statement: str
    nationally_agreed: bool
    values: list[float | None] = Field(default_factory=list)


class SDARow(BaseModel):
    category: str
    values: list[int | None] = Field(default_factory=list)


class WorkforceRow(BaseModel):
    """One row of Table 7. ``<5`` is preserved verbatim as a string, not
    coerced to a number, so the site can show the suppression marker correctly."""

    measure: str  # Headcount | FTE
    teaching: list[int | str | None] = Field(default_factory=list)
    non_teaching: list[int | str | None] = Field(default_factory=list)
    indigenous: list[int | str | None] = Field(default_factory=list)


class AttendanceRow(BaseModel):
    year_level: str
    values: list[float | None] = Field(default_factory=list)


class ContactDetails(BaseModel):
    postal_address: str | None = None
    phone: str | None = None
    fax: str | None = None
    email: str | None = None
    website: str | None = None


class SchoolContext(BaseModel):
    coeducational_or_single_sex: str | None = None
    independent_public_school: bool | None = None
    year_levels_offered: str | None = None


class ParsedReport(BaseModel):
    # Provenance
    source_url: str
    sha256: str
    fetched_at: str
    centre_code: str
    school_name: str
    year: int

    # Years covered by the three-year tables (oldest → newest, newest == year)
    census_years: list[int] = Field(default_factory=list)

    parse_status: ParseStatus = "ok"
    parse_issues: list[str] = Field(default_factory=list)

    contact: ContactDetails = Field(default_factory=ContactDetails)
    school_context: SchoolContext = Field(default_factory=SchoolContext)

    enrolments: list[EnrolmentRow] = Field(default_factory=list)
    class_sizes: list[ClassSizeRow] = Field(default_factory=list)
    parent_survey: list[SurveyItem] = Field(default_factory=list)
    student_survey: list[SurveyItem] = Field(default_factory=list)
    staff_survey: list[SurveyItem] = Field(default_factory=list)
    sda: list[SDARow] = Field(default_factory=list)
    workforce: list[WorkforceRow] = Field(default_factory=list)
    overall_attendance: list[float | None] = Field(default_factory=list)
    attendance_by_year_level: list[AttendanceRow] = Field(default_factory=list)
