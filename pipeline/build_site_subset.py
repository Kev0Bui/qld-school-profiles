"""Copy a 20-school subset of site data into site/src/data/ for Milestone 3.

Picks the 15 state school samples (which have 3 years of parsed reports) plus
5 non-state schools (for the directory-only track). Writes:

- site/src/data/schools/{centre_code}.json
- site/src/data/index.json

The full build in M4 will regenerate data/site/ via build_site_data.py; this
script is only for the local M3 demo.
"""

from __future__ import annotations

import json
import logging
import shutil
from pathlib import Path

from pipeline.build_site_data import build, slugify
from pipeline.config import DATA_DIR, REPO_ROOT

log = logging.getLogger("pipeline.build_site_subset")

SITE_SRC_DATA = REPO_ROOT / "site" / "src" / "data"


def main() -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s | %(message)s"
    )
    build()  # ensure data/site/* is fresh

    sample_codes = {
        s["centre_code"]
        for s in json.loads((REPO_ROOT / "docs" / "samples.json").read_text())["schools"]
    }

    directory = json.loads((DATA_DIR / "directory.json").read_text())
    # Pick 5 well-known non-state schools for the directory-only track.
    extra_non_state_names = {
        "A B Paterson College (Arundel)",
        "All Hallows' School (Brisbane)",
        "Ambrose Treacy College (Indooroopilly)",
        "Brisbane Boys' College (Toowong)",
        "Somerville House (South Brisbane)",
    }
    extras = [r for r in directory if r["name"] in extra_non_state_names]
    log.info("matched %d non-state extras", len(extras))

    SITE_SRC_DATA.mkdir(parents=True, exist_ok=True)
    (SITE_SRC_DATA / "schools").mkdir(parents=True, exist_ok=True)
    # Wipe previous subset
    for f in (SITE_SRC_DATA / "schools").glob("*.json"):
        f.unlink()

    picked = []
    source_dir = DATA_DIR / "site" / "schools"
    for school in directory:
        if school["centre_code"] in sample_codes or school in extras:
            src = source_dir / f"{school['centre_code']}.json"
            if not src.exists():
                log.warning("missing site json: %s", src)
                continue
            dst = SITE_SRC_DATA / "schools" / f"{school['centre_code']}.json"
            shutil.copyfile(src, dst)
            record = json.loads(dst.read_text())
            picked.append(
                {
                    "centre_code": school["centre_code"],
                    "slug": record.get("slug") or slugify(school["name"]),
                    "name": school["name"],
                    "sector": school["sector"],
                    "phase": school["school_phase"],
                    "suburb": school["address_line3"] or school["address_line2"],
                    "postcode": school["postcode"],
                    "region": school["region"],
                    "lat": school["latitude"],
                    "lng": school["longitude"],
                    "website": school["website"],
                    "has_reports": bool(record.get("reports")),
                }
            )
    (SITE_SRC_DATA / "index.json").write_text(json.dumps(picked, indent=2))

    # Also copy sources.json so the site footer can attribute the directory.
    shutil.copyfile(DATA_DIR / "sources.json", SITE_SRC_DATA / "sources.json")

    log.info("wrote %d schools to %s", len(picked), SITE_SRC_DATA / "schools")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
