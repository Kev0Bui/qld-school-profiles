/**
 * Compare page: parents pick 2 to 4 schools and see their latest figures side by side.
 *
 * Schools stay in the order they were picked. Don't add sorting, highlighting or
 * suggested schools: see hard rule 2 in CLAUDE.md. The choice is kept in the page
 * address (`?schools=59,471`), so nothing is stored on the visitor's device.
 */

import { phaseLabel, sectorLabel, type Phase, type Sector } from "../data/labels";

const MAX_SCHOOLS = 4;
const MAX_RESULTS = 8;
const SMALL_SCHOOL_STUDENTS = 200;

/** Why a figure is blank, from `pipeline/compare.py`. */
type Blank =
  | "not_given"
  | "no_enrolments"
  | "few_answers"
  | "few_students"
  | "few_teachers"
  | "not_taught"
  | "no_report"
  | "not_available";

interface School {
  code: string;
  slug: string;
  name: string;
  sector: Sector;
  phase: Phase;
  distance: boolean;
  suburb: string | null;
  low: string;
  high: string;
  year: number | null;
  students: number | "<5" | null;
  /** Null for Catholic and independent schools. */
  figures: Record<string, number | Blank> | null;
}

interface Row {
  label: string;
  note?: string;
  key: string;
  format: (value: number) => string;
}

const BLANKS: Record<Blank, { cell: string; meaning: string }> = {
  not_given: {
    cell: "Not given",
    meaning: "The school's annual report doesn't give this figure, or we couldn't read it.",
  },
  no_enrolments: {
    cell: "None yet",
    meaning: "We don't have enrolment figures for this school yet.",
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
  not_available: {
    cell: "Not available",
    meaning: "Enrolments are the only figures we can show for Catholic and independent schools.",
  },
};

const whole = (value: number) => Intl.NumberFormat("en-AU").format(Math.round(value));
const percent = (value: number) => `${Math.round(value)}%`;
const survey = (key: string, statement: string): Row => ({
  key,
  label: `“${statement}”`,
  format: percent,
});

const GROUPS: { title: string; note?: string; rows: Row[] }[] = [
  {
    title: "Teachers and class size",
    rows: [
      {
        key: "students_per_teacher",
        label: "Students per teacher",
        note: "Teachers include school leaders, so this isn't the same as class size.",
        format: (value) => value.toFixed(1),
      },
      {
        key: "class_size_prep_3",
        label: "Average class, Prep to Year 3",
        note: "The Department's target is 25.",
        format: whole,
      },
      {
        key: "class_size_4_6",
        label: "Average class, Year 4 to Year 6",
        note: "The Department's target is 28.",
        format: whole,
      },
      {
        key: "class_size_7_10",
        label: "Average class, Year 7 to Year 10",
        note: "The Department's target is 28.",
        format: whole,
      },
      {
        key: "class_size_11_12",
        label: "Average class, Year 11 to Year 12",
        note: "The Department's target is 25.",
        format: whole,
      },
    ],
  },
  {
    title: "Attendance and suspensions",
    rows: [
      {
        key: "attendance",
        label: "Attendance",
        note: "Share of school days attended. Every absence counts, whatever the reason.",
        format: percent,
      },
      {
        key: "suspensions",
        label: "Suspensions and exclusions for every 100 students",
        note: "Includes cancelled enrolments. One student can be counted more than once.",
        format: whole,
      },
    ],
  },
  {
    title: "Parents who agreed",
    note: "These show how the parents who answered feel, not why.",
    rows: [
      survey("safety_parent", "My child feels safe at this school"),
      survey("behaviour_parent", "Student behaviour is well managed at this school"),
      survey("learning_needs_parent", "My child's learning needs are being met at this school"),
      survey("listening_parent", "This school takes parents’ opinions seriously"),
    ],
  },
  {
    title: "Students who agreed",
    note: "These show how the students who answered feel, not why.",
    rows: [
      survey("safety_student", "I feel safe at my school"),
      survey("behaviour_student", "Student behaviour is well managed at my school"),
    ],
  },
  {
    title: "Staff who agreed",
    note: "This shows how the staff who answered feel. It doesn't measure teaching.",
    rows: [survey("staff_support_staff", "Staff are well supported at this school")],
  },
];

const byId = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const schools = JSON.parse(byId("compare-data").textContent ?? "[]") as School[];
const byCode = new Map(schools.map((s) => [s.code, s]));
const list = new Intl.ListFormat("en-AU");

const input = byId<HTMLInputElement>("compare-q");
const status = byId("compare-status");
const results = byId("compare-results");
const picked: School[] = [];

/** Builds an element. Text only, so school names are never read as HTML. */
function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  attributes: Record<string, string> = {},
  ...children: (Node | string)[]
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  node.append(...children);
  return node;
}

const typeOf = (s: School) => (s.distance ? "Distance education" : phaseLabel(s.phase));
const describe = (s: School) =>
  [sectorLabel(s.sector), typeOf(s), s.suburb].filter(Boolean).join(" · ");
const isSmall = (s: School) =>
  typeof s.students === "number" && s.students < SMALL_SCHOOL_STUDENTS;

function button(text: string, school: School, onClick: () => void): HTMLButtonElement {
  const node = el("button", { type: "button", class: "button", "aria-label": `${text} ${school.name}` }, text);
  node.addEventListener("click", onClick);
  return node;
}

function schoolItem(school: School, name: Node | string, action: HTMLButtonElement): HTMLLIElement {
  return el("li", {}, el("div", {}, name, el("span", { class: "compare-meta" }, describe(school))), action);
}

const schoolLink = (s: School) => el("a", { href: `/schools/${s.slug}/` }, s.name);

function countText(): string {
  if (picked.length === MAX_SCHOOLS) {
    return "You've picked 4 schools, which is the most this page shows. Remove one to add another.";
  }
  if (picked.length === 0) return "";
  if (picked.length === 1) return "1 school picked. Add at least one more to compare.";
  return `${picked.length} schools picked. You can add ${MAX_SCHOOLS - picked.length} more.`;
}

function change(message: string) {
  const url = new URL(location.href);
  // Commas are safe in a query, and easier to read than %2C.
  url.search = picked.length ? `?schools=${picked.map((s) => s.code).join(",")}` : "";
  history.replaceState(null, "", url);
  input.value = "";
  render();
  status.textContent = `${message} ${countText()}`.trim();
}

function add(school: School) {
  picked.push(school);
  change(`${school.name} added.`);
  // The button just pressed is gone, so move focus somewhere useful.
  (picked.length < MAX_SCHOOLS ? input : byId("compare-table-heading")).focus();
}

function remove(school: School) {
  picked.splice(picked.indexOf(school), 1);
  change(`${school.name} removed.`);
  input.focus();
}

function search() {
  const query = input.value.trim().toLowerCase();
  results.replaceChildren();
  if (!query) {
    status.textContent = countText();
    return;
  }
  const available = schools.filter((s) => !picked.includes(s));
  // Schools with the search in their name come first, then those only matched by suburb.
  const named = available.filter((s) => s.name.toLowerCase().includes(query));
  const nearby = available.filter(
    (s) => !named.includes(s) && (s.suburb ?? "").toLowerCase().includes(query),
  );
  const byName = (a: School, b: School) => a.name.localeCompare(b.name);
  const found = [...named.sort(byName), ...nearby.sort(byName)];
  for (const school of found.slice(0, MAX_RESULTS)) {
    results.append(schoolItem(school, school.name, button("Add", school, () => add(school))));
  }
  status.textContent =
    found.length === 0
      ? "No schools match. Check the spelling, or try the suburb."
      : found.length > MAX_RESULTS
        ? `Showing ${MAX_RESULTS} of ${found.length} matching schools. Keep typing to narrow them down.`
        : `${found.length} matching ${found.length === 1 ? "school" : "schools"}.`;
}

function notes(): string[] {
  const found: string[] = [];
  const state = picked.filter((s) => s.sector === "state");
  const small = state.filter(isSmall);
  if (small.length > 0) {
    found.push(
      `${list.format(small.map((s) => s.name))} ${small.length === 1 ? "has" : "have"} fewer than ` +
        `${SMALL_SCHOOL_STUDENTS} students, so ${small.length === 1 ? "its" : "their"} figures can swing a lot from year to year.`,
    );
  }
  if (new Set(state.map(typeOf)).size > 1) {
    found.push(
      "The state schools here are different types. Attendance, class sizes and survey results usually differ between types, so take care comparing them.",
    );
  }
  if (state.length < picked.length) {
    found.push("Enrolments are the only figures we can show for Catholic and independent schools.");
  }
  if (state.length > 0 && state.length < picked.length) {
    found.push(
      "Student numbers are counted differently. State schools include part-time students, and Catholic and independent schools only count full-time students.",
    );
  }
  if (new Set(picked.map((s) => s.year).filter(Boolean)).size > 1) {
    found.push("These figures are from different years. Check the “Figures from” row.");
  }
  if (state.length > 1) found.push("Small gaps between schools often don't mean much.");
  return found;
}

const row = (label: string, note: string | undefined, cells: (Node | string)[]) =>
  el(
    "tr",
    { role: "row" },
    el("th", { scope: "row", role: "rowheader" }, label, ...(note ? [el("span", { class: "compare-note" }, note)] : [])),
    ...cells.map((cell) => {
      const isNumber = typeof cell === "string" && /^<?[\d.,]+%?$/.test(cell);
      return el("td", { role: "cell", class: isNumber ? "compare-number" : "" }, cell);
    }),
  );

function groupHeading(title: string, note?: string): HTMLTableRowElement {
  const columns = String(picked.length + 1);
  return el(
    "tr",
    { role: "row", class: "compare-group" },
    el(
      "th",
      { scope: "rowgroup", role: "rowheader", colspan: columns, "aria-colspan": columns },
      title,
      ...(note ? [el("span", { class: "compare-note" }, note)] : []),
    ),
  );
}

function renderTable() {
  const used = new Set<Blank>();
  const blank = (reason: Blank) => {
    used.add(reason);
    return el("span", { class: "compare-blank" }, BLANKS[reason].cell);
  };
  const students = (s: School) => {
    if (typeof s.students === "number") return whole(s.students);
    if (s.students) return s.students;
    if (s.sector !== "state") return blank("no_enrolments");
    return blank(s.year ? "not_given" : "no_report");
  };
  const source = (s: School) => {
    if (!s.year) return blank(s.sector === "state" ? "no_report" : "no_enrolments");
    return s.sector === "state" ? `${s.year} annual report` : `February ${s.year} enrolments`;
  };

  const head = el(
    "thead",
    { role: "rowgroup" },
    el(
      "tr",
      { role: "row" },
      el("th", { scope: "col", role: "columnheader" }, "Figure"),
      ...picked.map((s) => el("th", { scope: "col", role: "columnheader" }, schoolLink(s))),
    ),
  );
  const bodies = [
    el(
      "tbody",
      { role: "rowgroup" },
      row("Sector", undefined, picked.map((s) => sectorLabel(s.sector))),
      row("Type", undefined, picked.map(typeOf)),
      row("Suburb", undefined, picked.map((s) => s.suburb ?? "")),
      row("Year levels", undefined, picked.map((s) => (s.low === s.high ? s.low : `${s.low} to ${s.high}`))),
      row("Figures from", undefined, picked.map(source)),
      row("Students", "Enrolled in February.", picked.map(students)),
    ),
  ];
  for (const group of GROUPS) {
    const rows = [];
    for (const { key, label, note, format } of group.rows) {
      const values = picked.map((s) => s.figures?.[key] ?? "not_available");
      // Nothing to say when none of the schools could have this figure.
      if (values.every((v) => v === "not_taught" || v === "not_available")) continue;
      rows.push(row(label, note, values.map((v) => (typeof v === "number" ? format(v) : blank(v)))));
    }
    if (rows.length > 0) {
      bodies.push(el("tbody", { role: "rowgroup" }, groupHeading(group.title, group.note), ...rows));
    }
  }

  const table = byId("compare-table");
  table.style.setProperty("--compare-schools", String(picked.length));
  table.replaceChildren(head, ...bodies);

  byId("compare-source").hidden = picked.every((s) => s.sector !== "state");
  const meanings = (Object.keys(BLANKS) as Blank[]).filter((reason) => used.has(reason));
  byId("compare-blanks").hidden = meanings.length === 0;
  byId("compare-blanks").querySelector("ul")!.replaceChildren(
    ...meanings.map((r) => el("li", {}, el("strong", {}, `${BLANKS[r].cell}:`), ` ${BLANKS[r].meaning}`)),
  );
}

function render() {
  byId("compare-picked").replaceChildren(
    ...picked.map((s) => schoolItem(s, schoolLink(s), button("Remove", s, () => remove(s)))),
  );
  byId("compare-add").hidden = picked.length === MAX_SCHOOLS;
  results.replaceChildren();
  status.textContent = countText();

  const ready = picked.length >= 2;
  byId("compare-output").hidden = !ready;
  if (ready) {
    byId("compare-notes").querySelector("ul")!.replaceChildren(...notes().map((n) => el("li", {}, n)));
    renderTable();
  }
}

const asked = [...new Set((new URLSearchParams(location.search).get("schools") ?? "").split(",").filter(Boolean))];
const known = asked.flatMap((code) => byCode.get(code) ?? []);
picked.push(...known.slice(0, MAX_SCHOOLS));
input.addEventListener("input", search);
byId("compare-app").hidden = false;
render();
if (known.length < asked.length) {
  status.textContent = `Some schools in this link aren't on this site. ${countText()}`.trim();
}
