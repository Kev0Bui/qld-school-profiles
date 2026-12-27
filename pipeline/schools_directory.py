"""Current details for every state school, from the Queensland Schools Directory.

The main directory file on the Queensland Open Data Portal hasn't been updated for
years. The Department of Education's Queensland Schools Directory website is current,
and its "Centre profile" download has the same columns as that file. The portal lists
the website in the same openly licensed dataset.

Two requests get everything: the list of state schools the website's map uses, then the
download for those schools.
"""

from __future__ import annotations

import csv
import io
import json

from pipeline.http_client import FetchResult, PoliteClient

LIST_PATH = "/api/search/state"
DOWNLOAD_PATH = "/api/download/centreprofile"


def fetch_state_schools(client: PoliteClient, directory_url: str) -> list[dict[str, str]]:
    """One row per state school, plus a "School Type" column taken from the list.

    Raises if either request fails or the download doesn't cover the whole list.
    """
    base = directory_url.rstrip("/")
    listing = json.loads(_ok(client.fetch(base + LIST_PATH, use_cache=False)).content)
    types = {
        f["properties"]["CentreCode"]: f["properties"]["SchoolType"] for f in listing["features"]
    }
    download = _ok(
        client.post_form(
            base + DOWNLOAD_PATH,
            {"centreCodes[]": list(types), "reportformat": "comma", "SelectedTab": "ss"},
        )
    )
    rows = list(csv.DictReader(io.StringIO(download.content.decode("utf-8-sig"))))
    if {row.get("Centre Code") for row in rows} != types.keys():
        raise RuntimeError(f"download has {len(rows)} schools; the list has {len(types)}")
    return [row | {"School Type": types[row["Centre Code"]]} for row in rows]


def is_queensland_school(row: dict[str, str]) -> bool:
    """Leaves out outdoor education centres, which have no year levels of their own,
    and Norfolk Island's school, which Queensland runs but isn't in the state."""
    return bool(row["Official Low Year Level"]) and row["Actual Address Post Code"].startswith("4")


def _ok(result: FetchResult) -> FetchResult:
    if result.status != 200:
        raise RuntimeError(f"{result.url} → HTTP {result.status}")
    return result
