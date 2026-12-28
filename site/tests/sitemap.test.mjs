/**
 * Checks search engines can find every page through robots.txt and the sitemap.
 *
 * Reads every built page, so run `npm run build` first.
 */
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const DIST = join(import.meta.dirname, "../dist");
const read = (path) => readFileSync(join(DIST, path), "utf8");
const addresses = (path) => [...read(path).matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
const fileFor = (address) => new URL(address).pathname;

test("robots.txt points to the sitemap", () => {
  const address = read("robots.txt").match(/^Sitemap: (\S+)$/m)?.[1];
  assert.ok(address, "robots.txt has no Sitemap line.");
  assert.ok(addresses(fileFor(address)).length > 0);
});

test("the sitemap lists every page except the thanks page", () => {
  const listed = addresses("sitemap-index.xml").flatMap((address) => addresses(fileFor(address)));
  const pages = readdirSync(DIST, { recursive: true })
    .filter((path) => path.endsWith(".html") && !/^report[\\/]thanks[\\/]/.test(path))
    .map((path) => read(path).match(/<link rel="canonical" href="([^"]+)"/)?.[1]);
  assert.ok(pages.length > 0);
  assert.deepEqual(listed.sort(), pages.sort());
});
