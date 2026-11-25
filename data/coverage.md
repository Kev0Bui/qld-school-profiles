# Parser coverage

Generated 2026-11-25 04:39 UTC from 45 parsed state school annual reports.

## Parse status by year

| Year | ok | partial | failed | total |
|---:|---:|---:|---:|---:|
| 2023 | 15 | 0 | 0 | 15 |
| 2024 | 15 | 0 | 0 | 15 |
| 2025 | 15 | 0 | 0 | 15 |
| **All** | **45** | **0** | **0** | **45** |

## Field fill rate

Percentage of reports where the field has at least one non-null, non-empty value. Fields marked with †  can be legitimately empty for some school types (special schools, tiny schools); the fill rate reflects actual presence, not an error.

| Field | Fill rate |
|---|---:|
| `contact.postal_address` | 100% (45/45) |
| `contact.phone` | 100% (45/45) |
| `contact.email` | 100% (45/45) |
| `contact.website` | 100% (45/45) |
| `school_context.coeducational_or_single_sex` | 100% (45/45) |
| `school_context.independent_public_school` | 100% (45/45) |
| `school_context.year_levels_offered` | 100% (45/45) |
| `enrolments (any row)` | 100% (45/45) |
| `class_sizes (any row) †` | 87% (39/45) |
| `parent_survey (any item) †` | 93% (42/45) |
| `student_survey (any item) †` | 82% (37/45) |
| `staff_survey (any item) †` | 98% (44/45) |
| `sda (any row)` | 100% (45/45) |
| `workforce (any row)` | 100% (45/45) |
| `overall_attendance` | 100% (45/45) |
| `attendance_by_year_level (any row)` | 100% (45/45) |

## Per-school summary

| Centre | School | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| `1067` | Mount Isa Central State School | ok | ok | ok |
| `1679` | Birdsville State School | ok | ok | ok |
| `177` | Cooktown State School | ok | ok | ok |
| `190` | Albany Creek State School | ok | ok | ok |
| `2003` | Brisbane State High School | ok | ok | ok |
| `2005` | Cairns State High School | ok | ok | ok |
| `2034` | Indooroopilly State High School | ok | ok | ok |
| `2083` | Beaudesert State High School | ok | ok | ok |
| `2085` | Biloela State High School | ok | ok | ok |
| `2409` | Kelvin Grove State College | ok | ok | ok |
| `25` | Acacia Ridge State School | ok | ok | ok |
| `3` | Allora P-10 State School | ok | ok | ok |
| `3029` | Bundaberg Special School | ok | ok | ok |
| `3031` | Aspley Special School | ok | ok | ok |
| `379` | Bwgcolman Community School | ok | ok | ok |

## Failures grouped by cause

No partial or failed reports in this run.

## Legitimate empty states

These sections can appear with `[]` and no `parse_issues`. The parser detects the standard template placeholder text and emits an empty list rather than an error.

- `class_sizes` — `"Class size data is not available for this school."` (special schools, some P-12s).
- `parent_survey` / `student_survey` / `staff_survey` — `"Survey data is not available for this school."` (tiny schools, special schools).
- Any survey cell can be `null` where the PDF shows `DW` (data withheld — small cohort).
- Enrolment / workforce / year-level attendance cells can be `null` where the PDF leaves the cell visually blank (small-school privacy / zero counts).
- `workforce.indigenous` values can be the string `"<5"` when the Department suppresses counts under 5.
