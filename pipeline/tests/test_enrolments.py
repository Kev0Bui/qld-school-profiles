"""Tests for Catholic and independent school enrolments.

Campus names and counts copy real rows from the Board's June 2026 files. Expected totals
were added up by hand.
"""

from __future__ import annotations

import io
import json
from types import SimpleNamespace

import openpyxl
import pytest

from pipeline import fetch_enrolments as fe
from pipeline.insights import build_enrolment_insights

SEXES = ("male", "female", "unspecified")
GROUPS = [
    "Prep year",
    *(f"Year {n}" for n in range(1, 7)),
    "Primary ungraded special",
    "Primary ungraded non-special",
    *(f"Year {n}" for n in range(7, 13)),
    "Secondary ungraded special under 15 years of age",
    "Secondary ungraded special over 15 years of age",
    "Secondary ungraded non-special under 15 years of age",
    "Secondary ungraded non-special over 15 years of age",
]
COUNT_COLUMNS = [f"{group} {sex}" for group in GROUPS for sex in SEXES]


def _row(school, suburb, code, year, mode="Classroom", **counts):
    """``year_7=(83, 59)`` means 83 boys and 59 girls in Year 7."""
    row = dict.fromkeys(COUNT_COLUMNS, 0) | {
        "School": school,
        "Site suburb": suburb,
        "Site centre code": code,
        "Census year": year,
        "Delivery mode": mode,
    }
    for group, values in counts.items():
        name = next(g for g in GROUPS if g.lower().replace(" ", "_").startswith(group))
        row |= {f"{name} {sex}": n for sex, n in zip(SEXES, values, strict=False)}
    return row


def _campus(school, code, campus_code):
    return {"School name": school, "School centre code": code, "Site centre code": campus_code}


def _build(rows, campuses, codes):
    return fe.build_enrolments(rows, campuses, set(codes))


def test_one_campus():
    rows = [
        _row("A B Paterson College", "Arundel", "5817", 2026, prep=(55, 57), year_7=(83, 59)),
        _row("A B Paterson College", "Arundel", "5817", 2025, prep=(48, 64), year_7=(80, 72)),
    ]
    school = _build(rows, [_campus("A B Paterson College", "5817", "5817")], ["5817"])["5817"]
    assert school == {
        "years": [2025, 2026],
        "total": [264, 254],
        "year_levels": [
            {"year_level": "Prep", "values": [112, 112]},
            {"year_level": "Year 7", "values": [152, 142]},
        ],
        "other_campuses": [],
        "distance_education": False,
    }


def test_campuses_are_added_up_and_named():
    name = "Lighthouse College"
    rows = [
        _row(name, "Reedy Creek", "0082", 2026, prep=(10, 10)),
        _row(name, "Pimpama", "A100", 2026, prep=(20, 5)),
        # Open in 2025, closed since: counted then, but not named as a campus now.
        _row(name, "Coomera", "A200", 2025, prep=(7, 0)),
        _row(name, "Coomera", "A200", 2026),
    ]
    campuses = [_campus(name, "0082", c) for c in ("0082", "A100", "A200")]
    school = _build(rows, campuses, ["82"])["82"]
    assert (school["years"], school["total"]) == ([2025, 2026], [7, 45])
    assert school["other_campuses"] == ["Pimpama"]


def test_unrelated_schools_with_one_name_stay_apart():
    name = "Holy Spirit College"
    rows = [
        _row(name, "Fitzgibbon", "A800", 2026, year_7=(50, 50)),
        _row(name, "Cooktown", "A900", 2026, year_7=(9, 8)),
        _row(name, "Nowhere", "n/a", 2026, year_7=(30, 30)),  # could be either
    ]
    campuses = [_campus(name, "A800", "A800"), _campus(name, "A900", "A900")]
    schools = _build(rows, campuses, ["A800", "A900"])
    assert {code: s["total"] for code, s in schools.items()} == {"A800": [100], "A900": [17]}


def test_campus_without_a_code_is_matched_by_a_name_only_one_school_has():
    rows = [
        _row("Arethusa College", "Deception Bay", "A740", 2024, year_9=(60, 60)),
        _row("Arethusa College", "West End", "n/a", 2024, year_9=(59, 50)),
    ]
    schools = _build(rows, [_campus("Arethusa College", "A740", "A740")], ["A740"])
    assert schools["A740"]["total"] == [229]


def test_school_listed_in_the_directory_under_its_campus_code():
    name = "The Industry School - Redlands"
    rows = [_row(name, "Cleveland", "9979", 2026, year_11=(100, 50))]
    campuses = [_campus(name, "9979", "9979"), _campus(name, "9979", "B440")]
    assert _build(rows, campuses, ["B440"])["B440"]["total"] == [150]


def test_schools_not_in_the_directory_are_left_out():
    rows = [
        _row("Mercy College", "South Mackay", "5412", 2022, year_7=(100, 100)),
        _row("St Rita's School", "South Johnstone", "5200", 2022, prep=(8, 8)),
    ]
    schools = _build(rows, [_campus("St Rita's School", "5200", "5200")], ["5200"])
    assert list(schools) == ["5200"]


def test_small_counts_ungraded_groups_and_distance_education():
    rows = [
        _row("Hinchinbrook", "Ingham", "5001", 2026, prep=(1, 2), year_1=(3, 2)),
        _row("Hinchinbrook", "Ingham", "5001", 2026, "Distance", secondary_ungraded=(5, 1)),
    ]
    school = _build(rows, [_campus("Hinchinbrook", "5001", "5001")], ["5001"])["5001"]
    assert school["total"] == [14]
    assert school["year_levels"] == [
        {"year_level": "Prep", "values": ["<5"]},
        {"year_level": "Year 1", "values": [5]},
        {"year_level": "Secondary ungraded", "values": [6]},
    ]
    assert school["distance_education"] is True


@pytest.mark.parametrize("change", [{"Year 13 male": 4}, {"Kindy female": 4}])
def test_unknown_column_stops_the_run(change):
    row = _row("A", "B", "1", 2026) | change
    with pytest.raises(RuntimeError, match="unknown enrolment column"):
        _build([row], [_campus("A", "1", "1")], ["1"])


PAGE = """
<table><tr><th>Date exported</th><th>Dataset name</th></tr>
<tr><td>16 June 2026</td><td><a href="/docs/details.xlsx">Non-state schools details</a></td></tr>
<tr><td>17 June 2026</td><td> <a class="x" href="/docs/full-time.xlsx">
  Non-state school full-time enrolments</a></td></tr></table>
"""


def test_find_file():
    assert fe.find_file(PAGE, fe.ENROLMENTS_LINK) == (
        "https://nssab.qld.edu.au/docs/full-time.xlsx",
        "2026-06-17",
    )
    with pytest.raises(RuntimeError, match="no link"):
        fe.find_file("<table></table>", fe.ENROLMENTS_LINK)


def _sheet(rows: list[dict]) -> bytes:
    book = openpyxl.Workbook()
    book.active.append(list(rows[0]))
    for row in rows:
        book.active.append(list(row.values()))
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


class FakeClient:
    def __init__(self, rows, campuses):
        self.files = {"full-time.xlsx": _sheet(rows), "details.xlsx": _sheet(campuses)}

    def fetch(self, url, **_kwargs):
        name = url.rsplit("/", 1)[-1]
        package = {"success": True, "result": {"license_id": "CC-BY-4.0"}}
        content = self.files.get(name) or (
            json.dumps(package).encode() if "package_show" in url else PAGE.encode()
        )
        return SimpleNamespace(url=url, status=200, content=content, sha256="", fetched_at="")


def test_fetch_and_the_coverage_check():
    client = FakeClient(
        [_row("St Rita's School", "South Johnstone", "5200", 2026, prep=(8, 8))],
        [_campus("St Rita's School", "5200", "5200")],
    )
    data = fe.fetch(client, {"5200"})
    assert data["schools"]["5200"]["total"] == [16]
    assert (data["source"]["license_id"], data["source"]["last_modified"]) == (
        "CC-BY-4.0",
        "2026-06-17",
    )
    with pytest.raises(RuntimeError, match="only 1 of 2 schools"):
        fe.fetch(client, {"5200", "5201"})


def _summary(years, total):
    return build_enrolment_insights({"years": years, "total": total})


def test_summary_uses_the_latest_three_years():
    # South Johnstone: 93 to 109 is 16 more, or 17%. The 2022 figure is not used.
    summary = _summary([2022, 2023, 2024, 2025, 2026], [50, 60, 93, 100, 109])
    assert [i["text"] for i in summary["items"]] == [
        "Full-time enrolment rose 17%, from 93 students in 2024 to 109 in 2026."
    ]
    assert (summary["from_year"], summary["to_year"], summary["small_school"]) == (2024, 2026, True)


@pytest.mark.parametrize(
    ("years", "total"),
    [([2025, 2026], [80, 200]), ([2024, 2025, 2026], ["<5", 20, 40])],
)
def test_summary_without_enough_figures(years, total):
    summary = _summary(years, total)
    assert (summary["from_year"], summary["items"]) == (None, [])
    assert summary["note"] == "There aren't enough enrolment figures to compare."


def test_small_change_is_not_listed():
    summary = _summary([2024, 2025, 2026], [1627, 1652, 1618])
    assert (summary["from_year"], summary["items"]) == (2024, [])
