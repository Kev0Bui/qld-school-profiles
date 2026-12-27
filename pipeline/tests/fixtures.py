"""Expected values for pytest fixtures.

Every value here was typed in by a human reading the source PDF directly
(via pdfplumber ``extract_text``). Nothing is derived from the parser's own
output. If a value needs updating because the Department of Education reissued
a report, update it by re-reading the PDF — never by copying from the current
parse.

Keep fixtures sparse: cover the shape (enrolments, class size, surveys, SDA,
workforce, attendance) plus every known edge case (``<5``, ``DW``, blank
Indigenous columns, "not available" sections, sparse small-school rows).
"""

from __future__ import annotations

# --- Brisbane State High School 2024 — golden-path secondary ---------------
# centre_code 2003, URL annual-report-2024.pdf
# Full Table 1, 2, 3 (first 3 items), 6, 7, 8, 9 values hand-read from PDF.

BRISBANE_SHS_2024 = {
    "centre_code": "2003",
    "year": 2024,
    "census_years": [2022, 2023, 2024],
    "contact": {
        "postal_address": "Cnr Cordelia and Glenelg Streets South Brisbane 4101",
        "phone": "(07) 3291 4111",
        "fax": None,
        "email": "principal@brisbaneshs.eq.edu.au",
        "website": "https://brisbaneshs.eq.edu.au",
    },
    "school_context": {
        "coeducational_or_single_sex": "Coeducational",
        "independent_public_school": True,
        "year_levels_offered": "Year 7 – Year 12",
    },
    "enrolments_by_label": {
        "Year 7": {"february": [503, 523, 543], "august": [505, 526, 550]},
        "Year 12": {"february": [570, 581, 554], "august": [563, 574, 561]},
        "Total": {"february": [3417, 3475, 3521], "august": [3419, 3457, 3541]},
    },
    "class_sizes_by_phase": {
        "Year 7 – Year 10": [26, 26, 26],
        "Year 11 – Year 12": [22, 22, 22],
    },
    "parent_survey_sample": {
        # Statement : (nationally_agreed, [values])
        "This is a good school.": (False, [96.7, 96.4, 96.4]),
        "My child likes being at this school.": (True, [94.6, 94.1, 92.8]),
        "This school is well maintained.": (True, [95.9, 94.0, 93.6]),
    },
    "student_survey_sample": {
        "I like being at my school.": (True, [77.1, 79.7, 81.0]),
        "My school takes students’ opinions seriously.": (True, [55.4, 59.6, 43.8]),
    },
    "staff_survey_sample": {
        "I enjoy working at this school.": (True, [93.0, 91.3, 88.0]),
        "Student behaviour is well managed at this school.": (True, [71.3, 59.3, 52.2]),
    },
    "sda_by_category": {
        "Short suspension": [123, 136, 99],
        "Long suspension": [5, 2, 4],
        "Exclusion": [1, 2, 4],
        "Cancellation": [2, 6, 1],
        "Total": [131, 146, 108],
    },
    "workforce_by_measure": {
        # measure: (teaching, non_teaching, indigenous)
        "Headcount": ([232, 245, 239], [86, 91, 84], [6, 5, "<5"]),
        "FTE": ([222, 233, 227], [68, 73, 69], [5, 5, "<5"]),
    },
    "overall_attendance": [90.0, 92.0, 92.0],
    "attendance_by_year_sample": {
        "Year 7": [92.0, 95.0, 95.0],
        "Year 12": [89.0, 91.0, 90.0],
    },
}


# --- Birdsville State School 2024 — tiny remote primary --------------------
# centre_code 1679; tests the small-school elision cases where many cells are
# visually blank and the parser falls back to None by column alignment.

BIRDSVILLE_2024 = {
    "centre_code": "1679",
    "year": 2024,
    "census_years": [2022, 2023, 2024],
    "contact": {
        # Postal address line from PDF — we don't assert exact string here,
        # just that something non-empty was captured.
        "website_startswith": "https://birdsvilless.eq.edu.au",
    },
    # Full roll from Table 1:
    #   Prep Year  1 1 1  2 1 1
    #   Year 1    [blank] 3 1 [blank] 3 1   (blanks in 2022 Feb & 2022 Aug)
    #   Year 2    [blank] [blank] 2  [blank] [blank] 2
    #   Total:    2 10 7  3 9 7
    "enrolments_by_label": {
        "Prep Year": {"february": [1, 1, 1], "august": [2, 1, 1]},
        "Year 2": {"february": [None, None, 2], "august": [None, None, 2]},
        "Total": {"february": [2, 10, 7], "august": [3, 9, 7]},
    },
    "workforce_by_measure": {
        # Tiny school — every staff cell is ``<5`` (privacy-suppressed).
        # Indigenous 2022 and 2023 cells are visually blank in the PDF
        # (suppressed to under-5 and blank); only 2024 shows a value.
        "Headcount": (["<5", "<5", "<5"], ["<5", "<5", "<5"], [None, None, "<5"]),
        "FTE": (["<5", "<5", "<5"], ["<5", "<5", "<5"], [None, None, "<5"]),
    },
}


# --- Allora P-10 State School 2024 — combined (P-10) phase -----------------
# Has Year 7-10 enrolments and Prep-Year 6 enrolments in one table.

ALLORA_2024 = {
    "centre_code": "3",
    "year": 2024,
    "census_years": [2022, 2023, 2024],
    "school_context": {
        "year_levels_offered_contains": "Prep",
    },
}


# --- Aspley Special School 2024 — "data not available" sections -----------
# Class sizes and Student Survey are both printed as:
#   "Class size data is not available for this school."
#   "Survey data is not available for this school."
# Parser must emit empty lists cleanly without raising issues.

ASPLEY_SPECIAL_2024 = {
    "centre_code": "3031",
    "year": 2024,
    "class_sizes_should_be_empty": True,
    "student_survey_should_be_empty": True,
    "parent_survey_sample": {
        # Table 3 IS present for the special school.
        "This is a good school.": (False, [96.6, 97.1, 96.4]),
    },
}


# --- Bwgcolman Community School 2024 — student survey with DW ------------
# Student survey shows "DW" (data withheld) in the 2024 column because the
# sample was too small. 2022 and 2023 values are present.

BWGCOLMAN_2024 = {
    "centre_code": "379",
    "year": 2024,
    # At least one student-survey row with 2024 DW.
    "student_survey_dw_sample": {
        # Statement : (2022 value, 2023 value, 2024 value which must be None)
        "I like being at my school.": (95.0, 91.3, None),
    },
}


# --- Cooktown State School 2025 — workforce indigenous col blank ----------
# The 2025 Cooktown workforce row shows only two ``<5`` cells for Indigenous
# staff; one of the three Indigenous year columns is blank. The parser must
# place the two ``<5`` values in their actual columns (not all three).

COOKTOWN_2025 = {
    "centre_code": "177",
    "year": 2025,
    # Expect exactly 2 `<5` entries and 1 `None` across the three indigenous cells.
    "workforce_indigenous_counts_headcount": {"<5": 2, "None": 1},
}


# ===========================================================================
# Reports outside the 15-school sample. Values typed in from the rendered PDF
# pages. To put these PDFs in the local cache:
#
#   uv run python -m pipeline.fetch_reports \
#     --from-samples docs/edge_case_samples.json --years 2024 2025 --out <any path>
# ===========================================================================


# --- Wrapped survey statements ---------------------------------------------
# The statement takes two lines and the values sit beside the first. The ²
# (nationally agreed) marker, if there is one, is at the end of the second.

# Brisbane State High School 2025, page 5, all of Table 5
BRISBANE_SHS_2025_STAFF_SURVEY = [
    (
        "I feel confident embedding Aboriginal and Torres Strait Islander "
        "perspectives across the learning areas.",
        False,
        [70.3, 72.9, 77.8],
    ),
    ("I enjoy working at this school.", True, [91.3, 88.0, 93.3]),
    ("I feel this school is a safe place in which to work.", True, [90.4, 87.9, 97.3]),
    ("I receive useful feedback about my work at this school.", True, [69.8, 64.6, 79.5]),
    ("Students are encouraged to do their best at this school.", True, [96.9, 97.1, 100.0]),
    ("Students are treated fairly at this school.", True, [88.1, 87.0, 94.5]),
    ("Student behaviour is well managed at this school.", True, [59.3, 52.2, 72.5]),
    ("Staff are well supported at this school.", True, [60.6, 60.3, 77.7]),
    ("This school takes staff opinions seriously.", True, [46.1, 57.1, 75.8]),
    ("This school looks for ways to improve.", True, [89.8, 86.1, 93.9]),
    ("This school is well maintained.", True, [87.6, 83.9, 83.7]),
]

# Brisbane State High School 2023, page 4, rows 6 to 8 of Table 3's 15
BRISBANE_SHS_2023_PARENT_SURVEY_ROWS_6_TO_8 = [
    ("Teachers at this school expect my child to do his or her best.", True, [97.9, 97.0, 97.9]),
    (
        "Teachers at this school provide my child with useful feedback about "
        "his or her school work.",
        True,
        [94.3, 92.8, 94.0],
    ),
    ("Teachers at this school motivate my child to learn.", True, [92.7, 92.0, 92.9]),
]


# --- Gogango State School 2025: no students in 2025 -------------------------
# Tables 1, 8 and 9 have no 2025 column. The others have one, left blank.
# "DW" and blank cells are both None.

GOGANGO_2025 = {
    "centre_code": "552",
    "year": 2025,
    "census_years": [2023, 2024, 2025],
    "enrolments": {
        # year level: (February, August; the PDF labels August "CEN")
        "Prep Year": ([2, 2, None], [2, 1, None]),
        "Year 1": ([None, 1, None], [None, None, None]),
        "Year 2": ([3, None, None], [3, None, None]),
        "Year 3": ([1, 3, None], [1, 1, None]),
        "Year 4": ([None, 1, None], [None, 1, None]),
        "Year 6": ([1, None, None], [1, None, None]),
        "Total": ([7, 7, None], [7, 3, None]),
    },
    # The Year 4 – Year 6 row is printed with no values at all.
    "class_sizes": {"Prep – Year 3": [7, 3, None]},
    # Every parent and staff item is 100.0% in 2023 and blank after that.
    "survey_values": [100.0, None, None],
    "parent_survey_count": 15,
    "staff_survey_count": 11,
    "staff_survey_first": (
        "I feel confident embedding Aboriginal and Torres Strait Islander "
        "perspectives across the learning areas."
    ),
    "sda": {
        "Short Suspension": [0, None, None],
        "Long Suspension": [0, None, None],
        "Exclusion": [0, None, None],
        "Total": [0, None, None],
    },
    "workforce": (["<5", "<5", "<5"], ["<5", "<5", "<5"], [None, None, None]),
    "overall_attendance": [85.0, 89.0, None],
    "attendance_by_year": {
        "Prep Year": [None, 86.0, None],
        "Year 1": [None, None, None],
        "Year 2": [92.0, None, None],
        "Year 3": [None, 92.0, None],
        "Year 4": [None, None, None],
        "Year 6": [None, None, None],
    },
}


# --- Urandangi State School 2025: students in February 2023 only -----------
# Table 1 has a single column. Table 6 lists the categories with no counts.

URANDANGI_2025 = {
    "centre_code": "1755",
    "year": 2025,
    "census_years": [2023, 2024, 2025],
    "enrolments_february": {
        "Year 2": [1, None, None],
        "Year 3": [1, None, None],
        "Year 4": [1, None, None],
        "Year 5": [1, None, None],
        "Year 6": [1, None, None],
        "Total": [5, None, None],
    },
    "workforce": (["<5", None, None], ["<5", None, None], [None, None, None]),
    "overall_attendance": [69.0, None, None],
    "attendance_year_levels": ["Year 2", "Year 3", "Year 4", "Year 5", "Year 6"],
}


# --- Bungunya State School 2025: attendance withheld -----------------------
# Table 8 has one column, 2023, showing DW. Table 9 has one row, Year 4, also DW.

BUNGUNYA_2025 = {
    "centre_code": "1508",
    "year": 2025,
    "census_years": [2023, 2024, 2025],
    "workforce": ([None, None, None], ["<5", None, None], [None, None, None]),
    "overall_attendance": [None, None, None],
    "attendance_by_year": {"Year 4": [None, None, None]},
}


# --- Reports with nothing but Table 7 --------------------------------------
# Every other table says "... data is not available for this school."

QLD_CHILDRENS_HOSPITAL_2025 = {
    "centre_code": "3102",
    "year": 2025,
    "census_years": [2023, 2024, 2025],
    "workforce_by_measure": {
        "Headcount": ([60, 64, 67], [31, 32, 34], ["<5", None, "<5"]),
        "FTE": ([51, 54, 59], [21, 21, 23], ["<5", None, "<5"]),
    },
}

# Table 7 is printed too, but all its cells are blank.
GROSMONT_2025 = {
    "centre_code": "1056",
    "year": 2025,
    "census_years": [2023, 2024, 2025],
    "workforce_by_measure": {
        "Headcount": ([None, None, None], [None, None, None], [None, None, None]),
        "FTE": ([None, None, None], [None, None, None], [None, None, None]),
    },
}


# --- Reports that stay failed ----------------------------------------------

# Table 7 is "* data not yet available" with no year columns, and every other
# table is marked not available, so there isn't a year anywhere in the tables.
TRESSWELL_2025 = {"centre_code": "420", "year": 2025, "reason": "every table"}

# The school's own 58-page document rather than the department's template.
CORINDA_2024 = {"centre_code": "2055", "year": 2024, "reason": "not the department's"}

EDGE_CASE_REPORTS = [
    (r["centre_code"], r["year"])
    for r in (
        GOGANGO_2025,
        URANDANGI_2025,
        BUNGUNYA_2025,
        QLD_CHILDRENS_HOSPITAL_2025,
        GROSMONT_2025,
        TRESSWELL_2025,
        CORINDA_2024,
    )
]
