/**
 * Checks the "Report a mistake" form can reach us, and that no email address is published.
 *
 * Reads every built page, so run `npm run build` first.
 */
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const DIST = join(import.meta.dirname, "../dist");
const read = (path) => readFileSync(join(DIST, path), "utf8");
const built = readdirSync(DIST, { recursive: true });

test("the form has an access key", () => {
  const key = read("report/index.html").match(/name="access_key" value="([^"]*)"/)?.[1];
  assert.match(
    key ?? "",
    /^[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}$/i,
    "Add the Web3Forms access key to src/data/report-form.ts, or reports won't arrive.",
  );
});

test("every school page links to the form", () => {
  const pages = built.filter((path) => /^schools[\\/][^\\/]+[\\/]index\.html$/.test(path));
  assert.ok(pages.length > 0);
  assert.deepEqual(pages.filter((path) => !read(path).includes('href="/report/?school=')), []);
});

test("no email address is published", () => {
  const files = built.filter((path) => /\.(?:html|js|json|xml|txt)$/.test(path));
  const found = files.flatMap((path) =>
    (read(path).match(/[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|au|io)\b/gi) ?? []).map(
      (address) => `${address.replace(/^.*@/, "…@")} in ${path}`,
    ),
  );
  assert.deepEqual(found.slice(0, 10), []);
});
