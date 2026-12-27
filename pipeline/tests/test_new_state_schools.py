"""Tests for adding state schools that are missing from the main directory.

The pages below copy the structure of real location files and Queensland Schools
Directory pages. Expected values were typed from the live pages.
"""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from pipeline import fetch_directory as fd
from pipeline.config import DATA_DIR
from pipeline.new_state_schools import Site, latest_site_files, parse_details, parse_sites


def _placemark(name: str, code: str, lng: str, lat: str) -> str:
    return (
        f"<Placemark><name><![CDATA[{name}]]></name><description><![CDATA[<table>"
        f"<tr><td>Centre_name</td><td>{name}</td></tr>"
        f"<tr><td>Centre_code</td><td>{code}</td></tr>]]></description>"
        f"<Point><coordinates>{lng},{lat},0</coordinates></Point></Placemark>"
    )


KML = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<kml xmlns="http://earth.google.com/kml/2.1"><Folder>'
    + _placemark("Abercorn SS", "0591", "151.127", "-25.135")
    + _placemark("Nirimba State Primary School", "B018", "153.05273799351", "-26.822477995688")
    + _placemark("Yarrabah SS - Primary Campus", "6127", "145.868", "-16.907")
    + _placemark("Short Code SS", "0082", "142.0", "-12.0")
    + _placemark("Norfolk Island Central School", "B059", "167.95", "-29.04")
    + "</Folder></kml>"
).encode()


def _page(fields: dict[str, list[str]]) -> str:
    return "".join(
        f'<div><label class="col-xs-12 control-label">{label}</label>'
        + "".join(f'<p class="form-control-static">\n  {v}\n</p>' for v in values)
        + "</div>"
        for label, values in fields.items()
    )


NIRIMBA = {
    "Centre name": ["Nirimba State Primary School (B018)"],
    "Centre type": ['State School <span class="badge">OSHC</span>'],
    "School type": ["Primary school"],
    "Year levels": ["Prep Year to Year 6"],
    "Website": ['<a href="https://nirimbass.eq.edu.au">nirimbass.eq.edu.au</a>'],
    "Education geographic region": ["North Coast"],
    "Actual address": ["100 Park Avenue", "Nirimba 4551"],
    "Postal address": ["100 Park Avenue", "Nirimba", "4551"],
    "Telephone": ["(07) 5413 7777"],
    "Local government area": ["Sunshine Coast (R)"],
    "Remoteness area (2021)": ["Major Cities of Australia"],
}
YARRABAH_CAMPUS = NIRIMBA | {
    "Centre name": ["Yarrabah State School - Primary Campus (6127)"],
    "Centre type": ["Campus"],
    "Host centre": ["Yarrabah State School (1303)"],
}
NORFOLK_ISLAND = NIRIMBA | {
    "Centre name": ["Norfolk Island Central School (B059)"],
    "Actual address": ["14 Cascade Road", "Norfolk Island 2899"],
}
SHORT_CODE = NIRIMBA | {"Centre name": ["Short Code State School (0082)"]}
PAGES = {"0082": SHORT_CODE, "B018": NIRIMBA, "6127": YARRABAH_CAMPUS, "B059": NORFOLK_ISLAND}
SITE = Site("Nirimba State Primary School", -26.822478, 153.052738)


def _normalise(**changes: list[str]) -> fd.DirectoryRecord | None:
    fields = NIRIMBA | {k.replace("_", " "): v for k, v in changes.items()}
    return fd.normalise_new_school("B018", SITE, parse_details(_page(fields)), "res")


def test_location_file_codes_match_the_main_directory():
    sites = parse_sites(KML)
    assert set(sites) == {"591", "82", "B018", "6127", "B059"}
    assert sites["B018"] == SITE


def test_only_the_latest_location_files_are_used():
    def kml(name):
        return {"name": name, "format": "KML"}

    package = {
        "resources": [
            kml("Primary sites - 2025"),
            kml("Primary sites - 2026"),
            kml("Special school sites - 2026"),
            kml("Primary catchments - 2026"),
            {"name": "EdMap—state schools", "format": "HTML"},
        ]
    }
    names = [r["name"] for r in latest_site_files(package)]
    assert names == ["Primary sites - 2026", "Special school sites - 2026"]


def test_school_details():
    record = _normalise()
    assert record.name == "Nirimba State Primary School"
    assert (record.sector, record.centre_type) == ("state", "State School")
    assert (record.low_year, record.high_year) == ("Prep Year", "Year 6")
    assert record.school_phase == "primary"
    assert record.website == "https://nirimbass.eq.edu.au"
    assert record.phone == "(07) 5413 7777"
    assert (record.address_line2, record.address_line3, record.postcode) == (
        "100 Park Avenue",
        "Nirimba",
        "4551",
    )
    assert record.region == "North Coast"
    assert record.remoteness == "Major Cities of Australia"
    assert (record.latitude, record.longitude) == (-26.822478, 153.052738)


def test_new_secondary_school_without_senior_years_is_still_secondary():
    record = _normalise(
        Centre_type=["State High School"],
        School_type=["Secondary school"],
        Year_levels=["Year 7 to Year 9"],
    )
    assert record.school_phase == "secondary"


def test_metropolitan_regions_use_the_main_directory_name():
    record = _normalise(Education_geographic_region=["Metropolitan South"])
    assert record.region == "Metropolitan"
    assert record.extras["current_region"] == "Metropolitan South"


@pytest.mark.parametrize("label", ["Year levels", "Actual address", "Centre type"])
def test_missing_details_are_never_guessed(label):
    with pytest.raises(ValueError, match="missing required"):
        _normalise(**{label.replace(" ", "_"): []})


class FakeClient:
    """Serves the pages above. ``broken`` is a piece of a URL that returns a 500."""

    def __init__(self, broken: str | None = None):
        self.broken = broken
        self.urls: list[str] = []

    def fetch(self, url, **_kwargs):
        self.urls.append(url)
        if self.broken and self.broken in url:
            return SimpleNamespace(status=500, content=b"")
        if url.endswith(".kml"):
            return SimpleNamespace(status=200, content=KML)
        return SimpleNamespace(status=200, content=_page(PAGES[url.rsplit("/", 1)[1]]).encode())


PACKAGES = {
    fd.LOCATIONS_DATASET: {
        "id": "geo",
        "title": "Queensland state schools—geographic information",
        "license_id": "CC-BY-4.0",
        "resources": [
            {
                "id": "k",
                "name": "Primary sites - 2026",
                "format": "KML",
                "url": "https://example.test/primary.kml",
                "last_modified": "2026-04-01T00:00:00",
            }
        ],
    },
    fd.PRIMARY_DATASET: {
        "license_id": "CC-BY-4.0",
        "resources": [
            {
                "id": "dir",
                "name": "The Queensland Schools Directory",
                "url": "https://schoolsdirectory.eq.edu.au/",
            }
        ],
    },
}
KNOWN = {"centre_code": "591", "name": "Abercorn State School", "source_dataset": "main"}


def _run(client, previous=()):
    directory = [KNOWN]
    refs = fd.add_new_state_schools(client, PACKAGES, directory, list(previous))
    return directory, refs


def test_adds_schools_but_not_campuses_or_schools_outside_queensland():
    client = FakeClient()
    directory, refs = _run(client)
    assert [(s["centre_code"], s["name"]) for s in directory[1:]] == [
        ("82", "Short Code State School"),
        ("B018", "Nirimba State Primary School"),
    ]
    assert not any("591" in url for url in client.urls)
    assert refs[fd.LOCATIONS_DATASET].last_modified == "2026-04-01T00:00:00"
    assert refs[fd.SCHOOLS_DIRECTORY].license_id == "CC-BY-4.0"


@pytest.mark.parametrize("broken", [".kml", "/Details/B018"])
def test_failed_download_keeps_schools_from_an_earlier_run(broken):
    earlier, _ = _run(FakeClient())
    directory, _ = _run(FakeClient(broken), previous=earlier)
    assert sorted(directory, key=str) == sorted(earlier, key=str)


def test_directory_has_every_new_school_once():
    directory = json.loads((DATA_DIR / "directory.json").read_text())
    codes = [s["centre_code"] for s in directory]
    assert len(codes) == len(set(codes))
    names = {s["name"] for s in directory if s["source_dataset"] == fd.SCHOOLS_DIRECTORY}
    assert {
        "Baringa State Secondary College",
        "Bellbird Park State School",
        "Brisbane South State Secondary College",
        "Collingwood Park State Secondary College",
        "Coomera State Special School",
        "Corymbia State School",
        "Everleigh State School",
        "Gainsborough State School",
        "Nirimba State Primary School",
        "Palmview State Primary School",
        "Palmview State Secondary College",
        "Palmview State Special School",
        "Ripley Central State School",
        "Scenic Shores State School",
        "South Rock State School",
        "Woogaroo Creek State School",
    } <= names
