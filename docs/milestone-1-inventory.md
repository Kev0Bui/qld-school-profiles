# Milestone 1 — Template inventory

Scanned 45 state school annual report PDFs (15 schools × 3 years: 2023, 2024, 2025).
Sample list in [`samples.json`](samples.json); per-report data in
[`milestone-1-inventory.json`](milestone-1-inventory.json); fetch log at
[`data/sample_reports_log.json`](../data/sample_reports_log.json).

The 15 schools cover all 7 Queensland education regions, all 5 remoteness
bands (Major Cities → Very Remote), and all 5 school phases (primary,
secondary, P–12, special, combined P-10).

## Key findings

1. **Template is highly stable across 2023, 2024 and 2025.** Every one of the
   28 core sections appears in 100% of reports in every year. Only the three
   Year-12-outcomes sections vary by school, and they vary with whether the
   school actually offers Year 12 — not by year. This is good news for the parser:
   the same rule-based extractor will work for all three years.

2. **URL template is reliable: 45/45 PDFs retrieved on first try.** The brief's
   URL pattern — `https://{subdomain}.eq.edu.au/supportandresources/formsanddocuments/annualreports/annual-report-{YEAR}.pdf`
   — hit all 45 reports without fallback. No per-school lookup of the annual-
   reports landing page was needed for the sample. We should still log misses
   and fall back gracefully in the full run.

3. **Cover page tagline changes year to year**, but the body template is
   unchanged.
   - 2023: cover reads `Equity and Excellence — Realising the potential of every student — Department of Education`
   - 2024: cover drops the tagline, keeps `Department of Education`
   - 2025: cover drops `Department of Education` too — just the title block
   Content differences in body text are confined to photos and small wording
   tweaks. No field has moved or been removed.

4. **File size swings (500 KB → 1.7 MB) are image compression, not content.**
   2024 PDFs are consistently 2–3× the byte size of 2023/2025 because the 2024
   template uses higher-resolution header photography. Text and tables are
   identical in structure.

5. **Tables are rendered without visible grid lines.** pdfplumber's default
   line-detection (`find_tables()`) only picks up 2 tables per report; the
   others are flow-text with aligned columns. **For the parser in M2, use
   the text-based table strategy** (`page.extract_tables(table_settings={"vertical_strategy":"text","horizontal_strategy":"text"})`).
   A spot check on Brisbane SHS 2024 shows that strategy picks up a candidate
   table on every content page.

6. **PDFs contain no licence, copyright or © marks.** My scan for `©`,
   `Creative Commons`, `CC BY`, `copyright`, `licence`, `license`, and
   `rights reserved` returned zero hits across 45 reports. **This is the
   standard behaviour for Qld state school reports**: the Department of
   Education publishes its website content under CC BY 4.0
   (<https://education.qld.gov.au/copyright>) and that blanket licence covers
   the reports. Nothing in the reports themselves overrides it.
   **For the site, we should attribute by linking to the Department's copyright
   page and the source CKAN dataset's licence, not to any per-report notice.**

7. **The underlying CKAN directory data is stale (May 2020, last modified
   September 2022).** The CSV filename itself is `centredetails_may_2020.csv`,
   and the most recent CKAN resource update was 2022. The CKAN API still
   returns all 1,774 current-looking schools because the datastore layer has
   been maintained, but the published resource metadata hasn't caught up.
   I've recorded this in `data/sources.json` and we should surface it on the
   site's Sources box. If freshness becomes an issue the Queensland Schools
   Directory (`schoolsdirectory.eq.edu.au`) is the live alternative, but it's
   HTML scraping.

8. **CKAN file downloads are WAF-blocked; the Action API is not.** Direct
   downloads of `.csv` / `.xlsx` resources from `data.qld.gov.au` are fronted
   by CloudFront with AWS WAF bot challenges that return HTTP 202 to non-browser
   clients. The CKAN Action API (`/api/3/action/package_show`,
   `datastore_search`) passes through fine. The pipeline uses `datastore_search`
   paginated at 1000 rows per call.

## What the directory CSV gives us

1,774 schools returned from `state-and-non-state-school-details`:

| Sector | Count |
|---|---:|
| State | 1,249 |
| Catholic | 307 |
| Independent | 218 |

| Phase | Count (state only) |
|---|---:|
| Primary | 920 |
| Secondary | 184 |
| P–12 | 44 |
| Combined (P-10 etc.) | 55 |
| Special / Specific Purpose | 46 |

**Every state school has an `eq.edu.au` website**, which means the brief's
annual-report URL template applies to all 1,249. Normalised directory fields:
centre code, name, sector, centre_type, status, low/high year, school phase,
website, phone, address (3 lines), postcode, region (one of 7), LGA, latitude,
longitude, remoteness (5 bands).

## State school annual report — fields the template actually contains

Confirmed by reading real 2023/2024/2025 PDFs (not assumed from the brief).
Numbering follows the template's `Table N` labels.

### Narrative sections (non-tabular)

- **Contact details** — postal address, phone, fax, email, website.
- **School context** — `Coeducational or single sex`, `Independent Public School` (Yes/No), `Year levels offered in {YEAR}`.
- **Characteristics of the student body** — free-text narrative.
- **Respectful relationships education** — boilerplate paragraph, no data.
- **Managing non-attendance** — boilerplate paragraph.
- **Teacher standards and qualifications** — boilerplate (qualifications policy).
- **Student attendance** — intro paragraph.
- **School funding** — a *link-out only* to My School. No data in the report itself.
- **NAPLAN** — a *link-out only* to My School. No data in the report itself. Will not be parsed per the brief's hard rule.
- **Year 12 Outcomes** (schools offering Year 12 only) — mostly a link-out to QCAA + My School.
- **Early school leavers** — narrative.
- **Next Step — Post-school destinations** — narrative, references the external Next Step report.

### Tables with structured data (parse targets for M2)

| Table | Content | Every year? |
|---|---|:---:|
| Table 1 | Student enrolments by year level, split by February / August census, for the last 3 years | ✓ |
| Table 2 | Average class size by phase of schooling (Prep–Year 3, Year 4–Year 6, Year 7–Year 10, Year 11–Year 12), 3 years | ✓ |
| Table 3 | Parent/Caregiver Survey — ~15 items, % who agree, 3 years | ✓ |
| Table 4 | Student Survey — ~12 items, % who agree, 3 years | ✓ |
| Table 5 | Staff Survey — ~12 items, % who agree, 3 years | ✓ |
| Table 6 | School disciplinary absences (short/long suspension, exclusion, cancellation, total), 3 years | ✓ |
| Table 7 | Workforce composition — Teaching staff / Non-teaching staff / Indigenous staff × Headcount & FTE × 3 years | ✓ |
| Table 8 | Overall student attendance rate (%), 3 years | ✓ |
| Table 9 | Student attendance rate by year level (%), 3 years | ✓ |

### Important edge cases found in the sample

- **Privacy suppression.** Workforce composition uses `<5` instead of a number
  when a group has fewer than 5 people (e.g. Brisbane SHS 2024 Indigenous staff
  Headcount and FTE). Parser must preserve `<5` as a non-numeric value, not
  coerce it to zero or null silently.
- **Year-level table shape varies by phase.** Primary schools list Prep → Year 6;
  secondary schools list Year 7 → Year 12; P-12 lists both; P-10 (Allora) lists
  Prep → Year 10; special schools list enrolments as a single row. The parser
  must not assume a fixed set of year-level rows.
- **No NAPLAN data in reports.** The NAPLAN section is link-out boilerplate. We
  will never see NAPLAN values here — nothing to filter out.
- **School Funding is link-out only** — no finance figures in the report.
- **COVID footnote recurs**: the 2020 opinion-survey hiatus is mentioned under
  every survey table. Should be ignored when parsing values.

### What is *not* in the template

The brief's expected sections mention "parent/caregiver, student and staff
survey results (e.g. 'This is a good school', staff morale)" — confirmed, all
three surveys are there.

The brief mentions "Year 12 outcomes and post-school destinations
(secondary)" — the Year 12 Outcomes and Next Step sections exist but **mostly
point out to QCAA and the Next Step report hosted elsewhere**. The reports
themselves rarely have structured post-school tables. Worth flagging: this
means "Year 12 outcomes" on our site will likely be a link-out rather than a
trend chart.

The brief also mentions "teacher qualifications" — the template has a boilerplate
paragraph about registration requirements, not per-school qualification counts.
No data.

## Parser implications for M2

1. Use pdfplumber with `strategy="text"` for all table extraction.
2. Build a table locator: find the heading line (e.g. `Table 3: Parent/Caregiver Survey`),
   then extract the table beneath it. The heading is the stable anchor — table
   numbers are consistent across years.
3. Values are all percentages (surveys, attendance) or integers (enrolments,
   SDA, workforce). Preserve `<5` verbatim. Treat `-` or blank cells as null.
4. Keep "footnote" lines (text starting with a number followed by `.`) out of
   the value cells — they appear directly under every table.
5. Every table has a stable 3-year column layout; latest is right-most.
6. For schools without Year 12, the three Y12 sections are absent entirely —
   parser should mark them as `not applicable`, not `missing`.

## Section presence by year (auto-generated)

A cell shows the percentage of the 15 sample reports in that year where
pdfplumber's text scan found the section heading.

| Section | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| `contact_details` | 100% | 100% | 100% |
| `disclaimer` | 100% | 100% | 100% |
| `school_context` | 100% | 100% | 100% |
| `coeducational_or_single_sex` | 100% | 100% | 100% |
| `independent_public_school_flag` | 100% | 100% | 100% |
| `year_levels_offered` | 100% | 100% | 100% |
| `characteristics_of_student_body` | 100% | 100% | 100% |
| `student_enrolments` | 100% | 100% | 100% |
| `table_enrolments_by_year_level` | 100% | 100% | 100% |
| `average_class_sizes` | 100% | 100% | 100% |
| `social_climate` | 100% | 100% | 100% |
| `respectful_relationships_education` | 100% | 100% | 100% |
| `parent_student_staff_satisfaction` | 100% | 100% | 100% |
| `table_parent_caregiver_survey` | 100% | 100% | 100% |
| `table_student_survey` | 100% | 100% | 100% |
| `table_staff_survey` | 100% | 100% | 100% |
| `managing_non_attendance` | 100% | 100% | 100% |
| `school_disciplinary_absences` | 100% | 100% | 100% |
| `school_funding` | 100% | 100% | 100% |
| `staff_profile` | 100% | 100% | 100% |
| `teacher_standards_and_qualifications` | 100% | 100% | 100% |
| `workforce_composition` | 100% | 100% | 100% |
| `table_workforce_composition` | 100% | 100% | 100% |
| `student_performance` | 100% | 100% | 100% |
| `student_attendance` | 100% | 100% | 100% |
| `table_overall_student_attendance` | 100% | 100% | 100% |
| `table_attendance_by_year_level` | 100% | 100% | 100% |
| `naplan` | 100% | 100% | 100% |
| `year_12_outcomes` | 67% | 67% | 67% |
| `early_school_leavers` | 67% | 67% | 67% |
| `next_step_post_school_destinations` | 67% | 67% | 67% |

The 67% figures correspond exactly to the 10/15 schools offering Year 12
(5 secondary + 3 P-12 + 2 special schools; the 4 primary schools and 1 P-10
do not include those sections).

## Per-school page counts

| Centre | School | 2023 | 2024 | 2025 |
|---|---|---:|---:|---:|
| `1067` | Mount Isa Central State School | 9 | 9 | 9 |
| `1679` | Birdsville State School | 8 | 8 | 8 |
| `177` | Cooktown State School | 10 | 10 | 11 |
| `190` | Albany Creek State School | 9 | 9 | 9 |
| `2003` | Brisbane State High School | 10 | 10 | 11 |
| `2005` | Cairns State High School | 11 | 10 | 11 |
| `2034` | Indooroopilly State High School | 11 | 10 | 11 |
| `2083` | Beaudesert State High School | 10 | 10 | 11 |
| `2085` | Biloela State High School | 10 | 10 | 11 |
| `2409` | Kelvin Grove State College | 10 | 10 | 11 |
| `25` | Acacia Ridge State School | 9 | 9 | 9 |
| `3` | Allora P-10 State School | 9 | 9 | 9 |
| `3029` | Bundaberg Special School | 9 | 10 | 11 |
| `3031` | Aspley Special School | 9 | 9 | 10 |
| `379` | Bwgcolman Community School | 11 | 10 | 11 |

2025 reports are often one page longer — a new "School disciplinary absences"
note or additional post-school content, to confirm during M2.

## Risks carried into Milestone 2

- **pdfplumber text-strategy table extraction is sensitive to column
  alignment.** We'll need per-table specs plus a few rows of expected values
  typed by hand from the PDF (not from parser output) as fixtures.
- **"<5" and "N/A" values** — need explicit handling.
- **Year-level table shape varies by school type** — fixtures must include a
  primary, a secondary, a P-12, a P-10 and a special school.
- **No per-report licence text** — document the blanket Dept of Education
  CC BY 4.0 licence source on the site's About page, and link out.

## How to regenerate

```
uv run python -m pipeline.fetch_directory
uv run python -m pipeline.fetch_reports
uv run python -m pipeline.inspect_reports
```
