/**
 * Fails if the site's own words rank schools or call them good or bad (rule 2 in CLAUDE.md).
 *
 * Reads every built page, so run `npm run build` first. Official text is skipped: school
 * names, addresses and survey statements, such as "This is a good school".
 */
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const SITE = join(import.meta.dirname, "..");
const DIST = join(SITE, "dist");
const SCHOOLS = join(SITE, "src/data/schools");
const SCRIPTS = join(SITE, "src/scripts");
const BLANKS = join(SITE, "src/data/blanks.ts");

const JUDGING = new RegExp(
  [
    // Ranking
    "rank(?:s|ed|ing|ings)?",
    "league tables?",
    "(?:percent|dec|quart|quint)iles?",
    "scor(?:e|es|ed|ing)",
    "(?:star|stars|rated|ratings?)",
    "(?:top|bottom|highest|lowest)",
    "(?:first|second|third|last) place",
    "\\d+(?:st|nd|rd|th)",
    "\\d+ out of (?:\\d|all)[\\d,]*",
    "(?:above|below|than)(?: the)? (?:state |national )?average",
    "(?:winn(?:er|ers|ing)|losers?)",
    // Good or bad
    "(?:good|better|best|bad|badly|worse|worst|poor|poorly|poorer|poorest)",
    "(?:great|excellent|outstanding|exceptional|impressive|superior|elite|prestigious)",
    "(?:inferior|disappointing|concerning|worrying|alarming|failing|underperform\\w*|outperform\\w*)",
    "(?:strong|stronger|strongest|weak|weaker|weakest)",
    "(?:do|does|doing|perform|performs|performed|performing) well",
    "recommend(?:s|ed|ation|ations)?",
  ]
    .map((words) => `\\b${words}\\b`)
    .join("|"),
  "gi",
);

/**
 * Sentences that use one of these words to say what the site doesn't do. Add to this list
 * only if the new sentence doesn't judge or rank a school.
 */
const ALLOWED = [
  "No ICSEA. No NAPLAN. No rankings.",
  'No rankings, league tables, composite scores, or "best schools" lists.',
  "We never show a school's position or give it a score.",
  "No reviews or ratings.",
  "No rankings or scores.",
  "About a quarter of schools will always be below a typical range, even if every school is doing well.",
];

const tidy = (text) => text.replace(/\s+/g, " ").trim();

const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " " };
const decode = (text) =>
  text.replace(/&(?:#x([\da-f]+)|#(\d+)|(\w+));/gi, (whole, hex, dec, name) => {
    if (hex) return String.fromCodePoint(parseInt(hex, 16));
    if (dec) return String.fromCodePoint(Number(dec));
    return ENTITIES[name] ?? whole;
  });

/** Everything a page says, including text that only a screen reader or search engine sees. */
function pageText(html) {
  const page = html.replace(/<!--.*?-->|<(script|style)\b.*?<\/\1>/gs, "");
  const spoken = [
    ...page.matchAll(/\s(?:alt|aria-label|title|placeholder|content)="([^"]*)"/g),
  ].map((m) => m[1]);
  // Inline tags sit inside a sentence. Any other tag ends one.
  const visible = page
    .replace(/<\/?(?:a|strong|em|code|span)\b[^>]*>/g, "")
    .split(/<[^>]+>/);
  return [...visible, ...spoken].map((t) => tidy(decode(t))).filter(Boolean);
}

/**
 * The text a script can put on the page: its strings, without comments or code. A single
 * lowercase word is code, such as a tag name. The site's labels start with a capital.
 */
function scriptText(source) {
  const code = source.replace(/\/\*.*?\*\//gs, "").replace(/^\s*(?:\/\/|import ).*$/gm, "");
  return [...code.matchAll(/"([^"\n]*)"|'([^'\n]*)'|`([^`]*)`/g)]
    .map((m) => tidy(m[1] ?? m[2] ?? m[3]))
    .filter((text) => text && !/^[a-z][\w-]*$/.test(text));
}

/** The judging words left in some text, once allowed sentences and official text are out. */
function judgingWords(text, official = []) {
  let own = text;
  for (const known of [...ALLOWED, ...official]) own = own.replaceAll(known, " ");
  return own.match(JUDGING) ?? [];
}

const bare = (statement) => statement.replace(/\.$/, "");

function readSchools() {
  return readdirSync(SCHOOLS).map((file) => {
    const school = JSON.parse(readFileSync(join(SCHOOLS, file), "utf8"));
    const names = [
      ...(school.enrolments?.other_campuses ?? []),
      school.name,
      school.address_line1,
      school.address_line2,
      school.address_line3,
      school.suburb,
    ].filter(Boolean);
    const statements = (school.reports ?? [])
      .flatMap((r) => [...r.parent_survey, ...r.student_survey, ...r.staff_survey])
      .map((item) => bare(tidy(item.statement)));
    return { slug: school.slug, names, statements };
  });
}

function builtPages() {
  return readdirSync(DIST, { recursive: true }).filter((path) => path.endsWith(".html"));
}

test("the check catches ranking and good or bad wording", () => {
  for (const sentence of [
    "Ranked 3rd in Brisbane",
    "This school is in the top 10%",
    "One of Queensland's best schools",
    "Attendance is better than at similar schools",
    "Parents gave a poor result for safety",
    "Attendance is above the state average",
    "Class sizes are worse than last year",
    "The highest attendance in the region",
    "This school scores 82 for safety",
    "14 out of 1,247 state schools",
    "Recommended for your child",
    "This school is doing well",
    "Its 90th percentile result",
  ]) {
    assert.notDeepEqual(judgingWords(sentence), [], `should be caught: ${sentence}`);
  }
});

test("the check leaves neutral wording and official text alone", () => {
  for (const sentence of [
    "74.1% of parents agreed. Similar schools: 85% to 94%.",
    "Average class size in Prep to Year 3 fell from 24 students in 2023 to 22 in 2025.",
    "This is an average, so your child's class could be bigger or smaller.",
    "We list survey results when they're lower than the typical range.",
    "Student behaviour is well managed at this school",
    ...ALLOWED,
  ]) {
    assert.deepEqual(judgingWords(sentence), [], `should be fine: ${sentence}`);
  }
  assert.deepEqual(judgingWords("Good Counsel College", ["Good Counsel College"]), []);
});

test("no page ranks schools or calls them good or bad", () => {
  assert.ok(existsSync(DIST), "There's no built site to check. Run `npm run build` first.");
  const schools = readSchools();
  // Pages can mention other schools, so skip every name that has one of the words in it.
  const names = [...new Set(schools.flatMap((s) => s.names))].filter(
    (name) => judgingWords(name).length > 0,
  );
  const bySlug = new Map(schools.map((s) => [s.slug, s]));
  const paths = builtPages();
  const checked = new Set();
  const found = new Set();

  for (const path of paths) {
    const slug = path.match(/^schools[\\/]([^\\/]+)[\\/]/)?.[1];
    const school = bySlug.get(slug);
    if (school) checked.add(slug);
    const official = [...(school?.statements ?? []), ...names];
    for (const text of pageText(readFileSync(join(DIST, path), "utf8"))) {
      const words = judgingWords(text, official);
      if (words.length > 0) found.add(`"${words.join('", "')}" in: ${text} (${path})`);
    }
  }

  assert.equal(checked.size, schools.length, "Some schools have no built page.");
  assert.deepEqual([...found].slice(0, 20), [], `${found.size} uses of judging words`);
});

test("no script adds words that rank schools or call them good or bad", () => {
  const scripts = readdirSync(SCRIPTS).filter((file) => file.endsWith(".ts"));
  assert.ok(scripts.length > 0);
  // The compare script also uses the wording in blanks.ts.
  const files = [...scripts.map((file) => join(SCRIPTS, file)), BLANKS];
  const found = files.flatMap((file) =>
    scriptText(readFileSync(file, "utf8"))
      .filter((text) => judgingWords(text).length > 0)
      .map((text) => `${file}: ${text}`),
  );
  assert.deepEqual(found, []);
});

test("every allowed sentence is still on the site", () => {
  const unused = new Set(ALLOWED);
  for (const path of builtPages()) {
    if (unused.size === 0) break;
    const page = pageText(readFileSync(join(DIST, path), "utf8")).join(" ");
    for (const sentence of unused) if (page.includes(sentence)) unused.delete(sentence);
  }
  assert.deepEqual([...unused], [], "Remove sentences the site no longer uses.");
});
