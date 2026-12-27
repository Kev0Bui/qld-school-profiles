"""Find state schools that opened after the main directory file was published.

The main directory CSV hasn't been updated for years, so newer schools aren't in
it. Two other openly licensed Department of Education sources fill the gap:

- the yearly state school location files (KML) on the Queensland Open Data
  Portal, which list every current state school and campus with its map point
- the Queensland Schools Directory website, which has a page of details for each

The location files list campuses separately. A campus belongs to a host school
that already has a profile, so campuses are skipped.
"""

from __future__ import annotations

import logging
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import UTC, datetime
from html.parser import HTMLParser
from typing import Any

from pipeline.http_client import PoliteClient

log = logging.getLogger("pipeline.new_state_schools")

SITES_NAME = re.compile(r"\bsites\b.*\b(20\d\d)\b", re.IGNORECASE)
SITE_CODE = re.compile(r"<td>Centre_code</td><td>\s*0*(\w+)\s*</td>")


@dataclass(slots=True)
class Site:
    name: str
    latitude: float
    longitude: float


@dataclass(slots=True)
class NewSchools:
    """Details pages by centre code, plus the codes whose page couldn't be read."""

    sites: dict[str, Site]
    details: dict[str, dict[str, list[str]]] = field(default_factory=dict)
    unread: set[str] = field(default_factory=set)
    fetched_at: str = ""


def latest_site_files(package: dict[str, Any]) -> list[dict[str, Any]]:
    """The location files for the most recent year in the dataset."""
    by_year: dict[str, list[dict[str, Any]]] = {}
    for resource in package.get("resources", []):
        match = SITES_NAME.search(resource.get("name") or "")
        if match and (resource.get("format") or "").strip().upper() == "KML":
            by_year.setdefault(match.group(1), []).append(resource)
    return by_year[max(by_year)] if by_year else []


def parse_sites(kml: bytes) -> dict[str, Site]:
    """Centre code → name and map point. Codes lose their leading zeros, as in
    the main directory."""
    root = ET.fromstring(kml)
    ns = root.tag[: root.tag.index("}") + 1]
    sites: dict[str, Site] = {}
    for placemark in root.iter(f"{ns}Placemark"):
        name = (placemark.findtext(f"{ns}name") or "").strip()
        code = SITE_CODE.search(placemark.findtext(f"{ns}description") or "")
        point = placemark.findtext(f"{ns}Point/{ns}coordinates")
        if not code or not point:
            log.warning("location file entry without a code or map point: %r", name)
            continue
        longitude, latitude = (round(float(v), 6) for v in point.split(",")[:2])
        sites[code.group(1)] = Site(name, latitude, longitude)
    return sites


class _DetailsParser(HTMLParser):
    """Collect each label's values. Badges (``<span>``) inside a value are skipped."""

    def __init__(self) -> None:
        super().__init__()
        self.fields: dict[str, list[str]] = {}
        self._tag: str | None = None
        self._text = ""
        self._label = ""
        self._span_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        css = (dict(attrs).get("class") or "").split()
        if (tag == "label" and "control-label" in css) or (
            tag == "p" and "form-control-static" in css
        ):
            self._tag, self._text = tag, ""
        elif tag == "span" and self._tag:
            self._span_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "span" and self._span_depth:
            self._span_depth -= 1
        elif tag == self._tag:
            text = " ".join(self._text.split())
            if tag == "label":
                self._label = text
            elif text and self._label:
                self.fields.setdefault(self._label, []).append(text)
            self._tag = None

    def handle_data(self, data: str) -> None:
        if self._tag and not self._span_depth:
            self._text += data


def parse_details(page: str) -> dict[str, list[str]]:
    """Label → values from one Queensland Schools Directory page."""
    parser = _DetailsParser()
    parser.feed(page)
    return parser.fields


def fetch_new_schools(
    client: PoliteClient,
    site_files: list[dict[str, Any]],
    directory_url: str,
    known_codes: set[str],
) -> NewSchools:
    """Read the details page of every school in the location files that isn't
    already in the main directory. Raises if a location file can't be read."""
    sites: dict[str, Site] = {}
    for resource in site_files:
        result = client.fetch(resource["url"], use_cache=False)
        if result.status != 200:
            raise RuntimeError(f"{resource['name']} → HTTP {result.status}")
        sites.update(parse_sites(result.content))

    found = NewSchools(sites=sites)
    for code in sorted(sites.keys() - known_codes):
        padded = code.zfill(4)  # the website keeps the leading zeros
        url = f"{directory_url.rstrip('/')}/Details/{padded}"
        try:
            result = client.fetch(url, use_cache=False)
        except Exception as exc:  # noqa: BLE001 — one bad page mustn't stop the refresh
            log.warning("%s %s: %s", code, sites[code].name, exc)
            found.unread.add(code)
            continue
        details = parse_details(result.content.decode("utf-8", "replace"))
        if result.status != 200 or f"({padded})" not in " ".join(details.get("Centre name", [])):
            log.warning("%s %s: no details page (HTTP %s)", code, sites[code].name, result.status)
            found.unread.add(code)
            continue
        found.details[code] = details
    found.fetched_at = datetime.now(UTC).isoformat()
    return found
