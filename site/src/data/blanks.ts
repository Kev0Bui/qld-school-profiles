/** Why a state school's figure is blank, from `pipeline/compare.py`. */
export type FigureBlank =
  | "not_given"
  | "few_answers"
  | "few_students"
  | "few_teachers"
  | "not_taught"
  | "no_report";

export const FIGURE_BLANKS: Record<FigureBlank, { cell: string; meaning: string }> = {
  not_given: {
    cell: "Not given",
    meaning: "The school's annual report doesn't give this figure, or we couldn't read it.",
  },
  few_answers: {
    cell: "Too few answers",
    meaning: "Fewer than 10 people may have answered, so one person could shift the result a lot.",
  },
  few_students: {
    cell: "Too few students",
    meaning: "The school has fewer than 15 students, so one student could shift the figure a lot.",
  },
  few_teachers: {
    cell: "Under 5 teachers",
    meaning: "The school's annual report doesn't give exact staff numbers under 5.",
  },
  not_taught: {
    cell: "Not taught",
    meaning: "The school doesn't teach these year levels.",
  },
  no_report: {
    cell: "No report",
    meaning: "We couldn't find the school's annual report.",
  },
};
