"""Tests for refreshing state schools from the Queensland Schools Directory.

Rows copy the real download's columns. Expected values were typed from the live site.
"""

from __future__ import annotations

import csv
import io
import json
from types import SimpleNamespace

import pytest

from pipeline import fetch_directory as fd
from pipeline.config import DATA_DIR
from pipeline.http_client import ForbiddenHostError, PoliteClient

NIRIMBA = {
    "Centre Code": "B018",
    "Centre Name": "Nirimba State Primary School",
    "Centre Type": "State School",
    "Centre Status": "Open",
    "Official Low Year Level": "Prep Year",
    "Official High Year Level": "Year 6",
    "Internet Site": "nirimbass.eq.edu.au",
    "Phone Number": "(07) 5413 7777",
    "Actual Address Line 1": "",
    "Actual Address Line 2": "100 Park Avenue",
    "Actual Address Line 3": "Nirimba",
    "Actual Address Post Code": "4551",
    "Education Geographic Region": "North Coast",
    "Local Government Area": "Sunshine Coast (R)",
    "Remoteness Area": "Major Cities of Australia",
    "Non-State Sector": "",
    "Longitude": "153.052738",
    "Latitude": "-26.822478",
}
ALLORA = NIRIMBA | {
    "Centre Code": "0003",
    "Centre Name": "Allora P-10 State School",
    "Official High Year Level": "Year 10",
}
NORFOLK_ISLAND = NIRIMBA | {
    "Centre Code": "B059",
    "Centre Name": "Norfolk Island Central School",
    "Actual Address Post Code": "2899",
}
OUTDOOR_CENTRE = NIRIMBA | {
    "Centre Code": "3553",
    "Centre Name": "Amaroo Environmental Education Centre",
    "Official Low Year Level": "",
    "Official High Year Level": "",
}
ROWS = [NIRIMBA, ALLORA, NORFOLK_ISLAND, OUTDOOR_CENTRE]
PACKAGE = {
    "license_id": "CC-BY-4.0",
    "resources": [
        {"id": "csv", "url": "https://www.data.qld.gov.au/centredetails.csv"},
        {"id": "dir", "url": "https://schoolsdirectory.eq.edu.au/"},
    ],
}


class FakeClient:
    """``fail`` breaks one of the two requests. ``dropped`` leaves a row out."""

    def __init__(self, rows=ROWS, fail=None, dropped=None):
        self.rows, self.fail, self.dropped = rows, fail, dropped

    def _result(self, url, text):
        status = 500 if self.fail and self.fail in url else 200
        return SimpleNamespace(url=url, status=status, content=text.encode())

    def fetch(self, url, **_kwargs):
        features = [
            {"properties": {"CentreCode": r["Centre Code"], "SchoolType": "Primary school"}}
            for r in self.rows
        ]
        return self._result(url, json.dumps({"features": features}))

    def post_form(self, url, data):
        assert data["centreCodes[]"] == [r["Centre Code"] for r in self.rows]
        out = io.StringIO()
        writer = csv.DictWriter(out, NIRIMBA)
        writer.writeheader()
        writer.writerows(r for r in self.rows if r["Centre Code"] != self.dropped)
        return self._result(url, "\ufeff" + out.getvalue())


def _school(code: str, sector: str = "state", name: str = "Old name") -> dict:
    return {"centre_code": code, "name": name, "sector": sector}


MAIN_FILE = [_school("3"), _school("50", "catholic")]


def _refresh(client, directory=MAIN_FILE, previous=()):
    return fd.refresh_state_schools(client, PACKAGE, list(directory), list(previous))


def test_state_schools_are_replaced_and_new_ones_added():
    directory, ref = _refresh(FakeClient())
    assert [(s["centre_code"], s["name"]) for s in directory] == [
        ("3", "Allora P-10 State School"),
        ("50", "Old name"),
        ("B018", "Nirimba State Primary School"),
    ]
    assert (ref.license_id, ref.row_count) == ("CC-BY-4.0", 2)


def test_record_fields():
    directory, _ = _refresh(FakeClient())
    nirimba = directory[-1]
    expected = {
        "sector": "state",
        "school_phase": "primary",
        "website": "https://nirimbass.eq.edu.au",
        "phone": "(07) 5413 7777",
        "address_line2": "100 Park Avenue",
        "address_line3": "Nirimba",
        "postcode": "4551",
        "region": "North Coast",
        "latitude": -26.822478,
        "longitude": 153.052738,
        "source_dataset": "queensland-schools-directory",
    }
    assert {k: nirimba[k] for k in expected} == expected


@pytest.mark.parametrize(
    "client",
    [
        FakeClient(fail="/api/search/state"),
        FakeClient(fail="/api/download/centreprofile"),
        FakeClient(dropped="B018"),
    ],
)
def test_failed_or_partial_download_keeps_the_last_run(client):
    previous = [_school("3", name="Last run"), _school("9", name="Added last run")]
    directory, ref = _refresh(client, previous=previous)
    assert [(s["centre_code"], s["name"]) for s in directory] == [
        ("3", "Last run"),
        ("50", "Old name"),
        ("9", "Added last run"),
    ]
    assert ref is None


def test_closed_school_is_removed_but_a_mass_removal_is_not_believed():
    few = [_school("3"), _school("9")]
    assert "9" not in {s["centre_code"] for s in _refresh(FakeClient(), few, few)[0]}
    many = [_school(str(n)) for n in range(100, 100 + fd.MAX_CLOSURES + 1)]
    directory, ref = _refresh(FakeClient(), many, many)
    assert (directory, ref) == (many, None)


@pytest.mark.parametrize(
    ("low", "high", "centre_type", "school_type", "phase"),
    [
        ("Year 7", "Year 9", "State High School", "Secondary school", "secondary"),
        ("Early Childhood", "Year 12", "State High School", "Secondary school", "secondary"),
        ("Prep Year", "Year 10", "State School", "Primary/Secondary school", "combined"),
        ("Prep Year", "Year 12", "State School", "Primary/Secondary school", "p-12"),
        ("Year 7", "Year 12", "Specific Purpose School", "Secondary school", "special"),
        ("Prep Year", "Year 12", "Non-State School", "", "p-12"),
    ],
)
def test_school_type(low, high, centre_type, school_type, phase):
    assert fd._classify_phase(low, high, centre_type, school_type) == phase


def test_post_refuses_my_school(tmp_path):
    with PoliteClient(cache_dir=tmp_path) as client, pytest.raises(ForbiddenHostError):
        client.post_form("https://www.myschool.edu.au/search", {})


def test_directory_is_current():
    """Spot checks on the committed data, typed from the live site."""
    schools = {
        s["centre_code"]: s for s in json.loads((DATA_DIR / "directory.json").read_text())
    }
    state = [s for s in schools.values() if s["sector"] == "state"]
    assert {s["source_dataset"] for s in state} == {fd.SCHOOLS_DIRECTORY}
    assert "Metropolitan" not in {s["region"] for s in state}
    assert schools["1025"]["region"] == "Metropolitan South"  # Corinda State School
    assert schools["1420"]["name"] == "Mundubbera State College"
    assert schools["A789"]["school_phase"] == "secondary"  # Yarrabilba, once Years 7–8 only
    assert schools["B018"]["name"] == "Nirimba State Primary School"
