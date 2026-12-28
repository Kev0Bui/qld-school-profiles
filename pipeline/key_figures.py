"""The six figures at the top of a state school's page, with their typical ranges.

Values come from ``compare.py``, so this page and the compare page always agree,
including on which figures are held back. A range is given for every figure that can have
one, whichever side of it the school is on. Nothing here says which side that is.

Student numbers have no range, because similar schools are grouped partly by size. Class
sizes have the Department's target instead, as in ``look_into.py``.
"""

from __future__ import annotations

import re

from pipeline.compare import CLASS_SIZES, NOT_TAUGHT, latest_school_figures
from pipeline.look_into import (
    ATTENDANCE,
    CLASS_SIZE_TARGETS,
    SUSPENSIONS,
    Ranges,
    latest_students,
    similar_schools,
)

# key in compare.json: key in the typical ranges
RANGED = {
    "attendance": ATTENDANCE,
    "suspensions": SUSPENSIONS,
    "safety_parent": ("safety", "parent_survey"),
    "learning_needs_parent": ("learning_needs", "parent_survey"),
}


def _years(phase: str) -> str:
    """“Year 4 – Year 6” as “Years 4 to 6”, which fits on one line on a phone."""
    return re.sub(r"^Year (\d+) – Year ", r"Years \1 to ", phase).replace(" – ", " to ")


def build_key_figures(school: dict, report: dict, ranges: Ranges) -> dict | None:
    """The latest report's key figures. A value that can't be shown is a reason instead.

    ``similar`` is None when no typical range could be worked out. None overall for the
    schools in youth detention centres, which families don't choose.
    """
    if school["centre_type"] == "Educational Unit":
        return None
    figures = latest_school_figures(school, report)
    students = latest_students(report)
    similar = similar_schools(school, students)

    ranged = {}
    for key, figure in RANGED.items():
        value = figures[key]
        typical = None if isinstance(value, str) else ranges.get((report["year"], similar, figure))
        ranged[key] = {"value": value, "typical": list(typical) if typical else None}

    return {
        "year": report["year"],
        "similar": similar if any(f["typical"] for f in ranged.values()) else None,
        "students": students,
        "class_sizes": [
            {
                "years": _years(phase),
                "average": figures[key],
                "target": CLASS_SIZE_TARGETS[phase],
            }
            for phase, (key, _, _) in CLASS_SIZES.items()
            if figures[key] != NOT_TAUGHT
        ],
        **ranged,
    }
