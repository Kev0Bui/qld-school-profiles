"""Tests for which report years are fetched, and how the coverage report lists them."""

from __future__ import annotations

import json
from datetime import date

import pytest

from pipeline import build_site_data
from pipeline.fetch_reports import years_due


@pytest.mark.parametrize(
    ("today", "years"),
    [
        (date(2026, 12, 28), (2023, 2024, 2025)),
        (date(2027, 1, 2), (2023, 2024, 2025)),
        (date(2027, 6, 30), (2023, 2024, 2025)),
        (date(2027, 7, 1), (2023, 2024, 2025, 2026)),
        (date(2028, 7, 2), (2023, 2024, 2025, 2026, 2027)),
    ],
)
def test_a_year_is_fetched_from_1_july_after_it_ends(today, years):
    assert years_due(today) == years


def test_coverage_has_a_column_for_every_year(tmp_path, monkeypatch):
    summary = []
    for code, name, year in [
        ("1", "First State School", 2025),
        ("1", "First State School", 2026),
        ("2", "Second State School", 2025),
    ]:
        path = tmp_path / f"{code}-{year}.json"
        path.write_text(json.dumps({"parse_status": "ok"}))
        summary.append(
            {
                "centre_code": code,
                "school_name": name,
                "year": year,
                "parse_status": "ok",
                "path": str(path),
            }
        )
    (tmp_path / "index.json").write_text(json.dumps(summary))
    monkeypatch.setattr(build_site_data, "PARSED_DIR", tmp_path)
    monkeypatch.setattr(build_site_data, "DATA_DIR", tmp_path)

    lines = build_site_data.build_coverage_md().read_text().splitlines()

    start = lines.index("| Centre | School | 2025 | 2026 |")
    assert lines[start + 1 : start + 4] == [
        "|---|---|---|---|",
        "| `1` | First State School | ok | ok |",
        "| `2` | Second State School | ok | — |",
    ]
