"""Scan every cached sample PDF and produce a structural inventory.

Not a parser — just a sweep that records, per report:
- page count
- which standard section headings are present
- how many tables pdfplumber finds and on which pages
- any surprising copyright / licence text found in the footer

Writes docs/milestone-1-inventory.json and docs/milestone-1-inventory.md.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pdfplumber

from pipeline.config import DATA_DIR, REPO_ROOT

log = logging.getLogger("pipeline.inspect")

CACHE_DIR = REPO_ROOT / "pipeline" / "cache"
DOCS_DIR = REPO_ROOT / "docs"

# Section headings we expect from the Queensland state school reporting template.
# Keys are stable ids; values are case-insensitive substring matches on text.
# Ordered roughly as they appear in the template.
SECTIONS: dict[str, list[str]] = {
    "contact_details": ["Contact details"],
    "disclaimer": ["Disclaimer"],
    "school_context": ["School context"],
    "coeducational_or_single_sex": ["Coeducational or single sex"],
    "independent_public_school_flag": ["Independent Public School"],
    "year_levels_offered": ["Year levels offered"],
    "characteristics_of_student_body": ["Characteristics of the student body"],
    "student_enrolments": ["Student enrolments"],
    "table_enrolments_by_year_level": ["Student enrolments by year level"],
    "average_class_sizes": ["Average class size"],
    "social_climate": ["Social climate"],
    "respectful_relationships_education": ["Respectful relationships education"],
    "parent_student_staff_satisfaction": ["Parent, student and staff satisfaction"],
    "table_parent_caregiver_survey": ["Parent/Caregiver Survey"],
    "table_student_survey": ["Student Survey"],
    "table_staff_survey": ["Staff Survey"],
    "managing_non_attendance": [
        "how this school manages non-attendance",
        "Description of how this school manages",
    ],
    "school_disciplinary_absences": ["School disciplinary absences"],
    "school_funding": ["School funding"],
    "staff_profile": ["Staff profile"],
    "teacher_standards_and_qualifications": ["Teacher standards and qualifications"],
    "workforce_composition": ["Workforce composition"],
    "table_workforce_composition": ["Workforce composition for this school"],
    "student_performance": ["Student performance"],
    "student_attendance": ["Student attendance"],
    "table_overall_student_attendance": ["Overall student attendance"],
    "table_attendance_by_year_level": ["Student attendance rates for each year level"],
    "naplan": ["NAPLAN"],
    "year_12_outcomes": ["Year 12 Outcomes", "Year 12 outcomes"],
    "early_school_leavers": ["Early school leavers"],
    "next_step_post_school_destinations": [
        "Next Step",
        "Post-school destinations",
    ],
}

# Footer licence / copyright phrases we want to flag (any non-CC-BY-4.0
# phrasing is worth surfacing to the user).
LICENCE_PHRASES = [
    r"creative commons",
    r"CC[- ]?BY",
    r"© State of Queensland",
    r"all rights reserved",
    r"copyright",
]


@dataclass(slots=True)
class ReportInventory:
    centre_code: str
    school_name: str
    year: int
    subdomain: str
    pdf_bytes: int
    pages: int
    sections_present: dict[str, int] = field(default_factory=dict)  # section -> page#
    tables_per_page: dict[int, int] = field(default_factory=dict)
    licence_phrases: list[str] = field(default_factory=list)
    unexpected_headings: list[str] = field(default_factory=list)


def _cache_path_for(url: str) -> Path:
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return CACHE_DIR / key[:2] / f"{key}.bin"


def _scan_pdf(path: Path, school_name: str, year: int) -> tuple[dict[str, int], dict[int, int], list[str], int]:
    sections_found: dict[str, int] = {}
    tables_per_page: dict[int, int] = {}
    licence_hits: Counter[str] = Counter()
    with pdfplumber.open(path) as pdf:
        pages = len(pdf.pages)
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            lower = text.lower()
            for sec_id, needles in SECTIONS.items():
                if sec_id in sections_found:
                    continue
                for needle in needles:
                    if needle.lower() in lower:
                        sections_found[sec_id] = i
                        break
            tables = page.find_tables() if hasattr(page, "find_tables") else []
            tables_per_page[i] = len(tables)
            for pattern in LICENCE_PHRASES:
                m = re.search(pattern, text, flags=re.IGNORECASE)
                if m:
                    licence_hits[m.group(0)] += 1
    return sections_found, tables_per_page, [f"{k}×{v}" for k, v in licence_hits.most_common()], pages


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s | %(message)s",
    )
    reports_log = json.loads((DATA_DIR / "sample_reports_log.json").read_text())
    inventories: list[ReportInventory] = []
    for a in reports_log["attempts"]:
        if not a["ok"]:
            continue
        path = _cache_path_for(a["url"])
        if not path.exists():
            log.warning("missing cache for %s %s", a["centre_code"], a["year"])
            continue
        log.info("scanning %s %s %s", a["centre_code"], a["year"], a["subdomain"])
        sections, tables, licence, pages = _scan_pdf(path, a["school_name"], a["year"])
        inv = ReportInventory(
            centre_code=a["centre_code"],
            school_name=a["school_name"],
            year=a["year"],
            subdomain=a["subdomain"],
            pdf_bytes=a["bytes_len"],
            pages=pages,
            sections_present=sections,
            tables_per_page=tables,
            licence_phrases=licence,
        )
        inventories.append(inv)

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    out_json = DOCS_DIR / "milestone-1-inventory.json"
    out_json.write_text(json.dumps([asdict(i) for i in inventories], indent=2))
    log.info("wrote %s", out_json)

    # ------------------------------------------------------------------
    # Build the Markdown inventory doc
    # ------------------------------------------------------------------
    lines: list[str] = []
    lines.append("# Milestone 1 — Template inventory")
    lines.append("")
    lines.append(
        f"Scanned {len(inventories)} state school annual report PDFs "
        f"({len({i.centre_code for i in inventories})} schools × up to 3 years)."
    )
    lines.append("")
    lines.append("## Section presence by year")
    lines.append("")
    lines.append(
        "A cell shows the page number where the section first appears, or `—` if "
        "pdfplumber found no match. Cells are means across the schools scanned "
        "for that year; the per-school data is in `milestone-1-inventory.json`."
    )
    lines.append("")

    by_year: dict[int, list[ReportInventory]] = defaultdict(list)
    for i in inventories:
        by_year[i.year].append(i)
    years = sorted(by_year)

    header = "| Section | " + " | ".join(f"{y}" for y in years) + " |"
    sep = "|---|" + "|".join(["---:"] * len(years)) + "|"
    lines.append(header)
    lines.append(sep)
    for sec_id in SECTIONS:
        cells: list[str] = []
        for y in years:
            hits = [i for i in by_year[y] if sec_id in i.sections_present]
            if not hits:
                cells.append("—")
                continue
            pct = int(round(100 * len(hits) / len(by_year[y])))
            cells.append(f"{pct}%")
        lines.append(f"| `{sec_id}` | " + " | ".join(cells) + " |")

    # Year-over-year template change detection ---------------------------
    lines.append("")
    lines.append("## Year-over-year template changes")
    lines.append("")
    all_sections = set(SECTIONS)
    for y in years:
        present = set.intersection(
            *[set(i.sections_present) for i in by_year[y]]
        ) if by_year[y] else set()
        missing = all_sections - present
        lines.append(f"- **{y}**: {len(present)}/{len(all_sections)} sections present in every scanned report.")
        if missing:
            lines.append(f"  - Not reliably present: {', '.join(sorted(missing))}")

    # Per-school break-outs ---------------------------------------------
    lines.append("")
    lines.append("## Per-school page counts")
    lines.append("")
    lines.append("| Centre | School | " + " | ".join(f"{y}" for y in years) + " |")
    lines.append("|---|---|" + "|".join(["---:"] * len(years)) + "|")
    schools = sorted({(i.centre_code, i.school_name) for i in inventories})
    for code, name in schools:
        cells = []
        for y in years:
            match = [i for i in inventories if i.centre_code == code and i.year == y]
            cells.append(str(match[0].pages) if match else "—")
        lines.append(f"| `{code}` | {name} | " + " | ".join(cells) + " |")

    # Licence phrases ---------------------------------------------------
    lines.append("")
    lines.append("## Licence / copyright phrases found in reports")
    lines.append("")
    seen = Counter()
    for i in inventories:
        for p in i.licence_phrases:
            label = p.split("×", 1)[0]
            seen[label] += 1
    for phrase, n in seen.most_common():
        lines.append(f"- `{phrase}` — {n} reports")
    if not seen:
        lines.append("_None detected. Check licence attribution by hand in the next pass._")

    # Table counts ------------------------------------------------------
    lines.append("")
    lines.append("## pdfplumber table counts per report")
    lines.append("")
    lines.append("Helps spot layouts where a table is rendered as flowed text (no table grid).")
    lines.append("")
    lines.append("| Centre | " + " | ".join(f"tables {y}" for y in years) + " |")
    lines.append("|---|" + "|".join(["---:"] * len(years)) + "|")
    for code, _name in schools:
        cells = []
        for y in years:
            match = [i for i in inventories if i.centre_code == code and i.year == y]
            if match:
                total = sum(match[0].tables_per_page.values())
                cells.append(str(total))
            else:
                cells.append("—")
        lines.append(f"| `{code}` | " + " | ".join(cells) + " |")

    out_md = DOCS_DIR / "milestone-1-inventory.md"
    out_md.write_text("\n".join(lines) + "\n")
    log.info("wrote %s", out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
