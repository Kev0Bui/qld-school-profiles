# Project: QLD School Profiles (v1)

A free, non-commercial public website with a profile page for every Queensland school.
Before writing code: read this whole brief, propose a plan, and wait for my OK.
Stop and report at the end of each milestone.

## Setup
- I'm on macOS with git and gh signed in. If it doesn't exist, create a private repo
  `Kev0Bui/qld-school-profiles` with gh and work in it. Keep this file as CLAUDE.md in the root.
- Ask me before anything public or hard to undo: making the repo public, adding a domain,
  deleting data, deploying to production.

## Hard rules
1. No ACARA or My School data. Don't scrape myschool.edu.au. Don't use ACARA's
   downloadable files (School Profile, School Location, etc.). The My School terms only allow
   personal, non-commercial use, and publishing on a public website needs ACARA's written
   permission, which I don't have yet. So: no ICSEA, no NAPLAN, no My School enrolment or
   staff figures anywhere. Profiles link out to My School instead.
2. No rankings, league tables, composite scores or "best schools" lists. Show each school's
   own figures and how they've changed over time. Two kinds of context are allowed:
   - Typical range: the middle half of similar state schools, shown next to a school's own
     figure. Never show a school's position, percentile or a score.
   - Comparison: 2–4 schools the parent picks, side by side. No sorting by a figure, no
     winners, no good/bad colours, and no suggested "better" schools.
3. No reviews or sentiment in v1.
4. Only openly licensed Queensland Government sources (below), always attributed.

## Data sources

### A. Queensland schools directory (all schools)
- Queensland Open Data Portal (CKAN). Find current resources through the CKAN API
  (`https://www.data.qld.gov.au/api/3/action/package_show?id=...` and `package_search`).
  Don't hardcode file URLs. Start with these datasets: `state-and-non-state-school-details`,
  `queensland-state-schools-geographic-information`, `non-state-school-and-governing-body-details`.
- Some resources are years old. Pick the most recent, and record each one's URL,
  last-modified date and licence.
- Fields: centre code, name, sector (state/Catholic/independent), school type, year levels,
  address, suburb, postcode, region, phone, website, latitude/longitude.

### B. State school annual reports (state schools only)
- Every state school publishes a standard-template PDF, usually at
  `https://{subdomain}.eq.edu.au/supportandresources/formsanddocuments/annualreports/annual-report-{YEAR}.pdf`
  ({subdomain} comes from the school's website in the directory).
- Collect 2023, 2024 and 2025 (2025 reports were due by 30 June 2026). If the URL 404s,
  look for the link on the school's annual reports page before giving up. Log every miss.
- Expected sections (confirm against real PDFs, don't assume): school context (co-ed,
  Independent Public School, year levels), average class size by phase, enrolments,
  parent/caregiver, student and staff survey results (e.g. "This is a good school", staff morale),
  staff composition incl. Indigenous staff, teacher qualifications, attendance by year level,
  Year 12 outcomes and post-school destinations (secondary). Do NOT extract NAPLAN.
- Department of Education material is CC BY 4.0 unless noted. Check several report footers
  for exceptions and tell me if you find any.
- Polite crawling: respect robots.txt, at most 1 request/second, User-Agent
  `qld-school-profiles/1.0 (+https://github.com/Kev0Bui/qld-school-profiles; <contact email>)`,
  retry with backoff, cache by URL + SHA-256 so reruns don't re-download.

### C. Catholic and independent schools
- v1: directory info + link to the school's website. No report parsing (every school's
  format is different). Show a short note on the page explaining why.

## Pipeline (Python 3.12, /pipeline)
- `fetch_directory.py` → `data/directory.json`
- `fetch_reports.py` → PDFs to a local cache (gitignored; use actions/cache in CI). Never commit PDFs.
- `parse_reports.py` → one JSON per school per year: `source_url`, `sha256`, `fetched_at`,
  `parse_status` (ok/partial/failed), and per-field values. Rule-based parsing (pdfplumber
  or similar), no LLM calls. Never guess: if a value can't be read reliably, set it to null and log why.
- `build_site_data.py` → merged data for the site, plus `data/coverage.md`
  (per year: found/parsed/partial/failed; fill rate per field).
- pytest fixtures from ~15 real reports: primary, secondary, P–12, special school,
  small rural school, every year. Type the expected values in by reading the PDF.
  Never copy them from the parser's own output.

## GitHub Actions
- `data.yml`: manual trigger + monthly schedule. Runs the pipeline, then opens a PR with the
  changed data and the coverage report. Never push straight to main.
- `ci.yml`: tests + site build on every PR.

## Site (Astro, static, TypeScript)
- Home: search by school name or suburb; filters for region, suburb/postcode, sector, and
  primary/secondary/P–12/special; map (Leaflet + OpenStreetMap tiles with the required
  attribution); client-side search (Pagefind or similar).
- School page `/schools/{slug}`:
  - Header: name, sector, type, year levels, address, phone, website, map pin.
  - "At a glance" from the latest report (state schools).
  - 3-year trends as small, accessible charts, each with a data table: class size by phase,
    attendance, parent and staff survey items.
  - Every metric gets a one-line plain-English explainer: what it tells you and what it
    doesn't (e.g. small schools' survey results swing a lot year to year; show response
    counts if the report has them).
  - "ICSEA and NAPLAN" box linking to My School. Link to the school's own My School page if
    you can build a stable URL from openly licensed data; otherwise link to My School's search.
    Ask me before using any ACARA file to get school IDs.
  - Sources box: links to each annual report PDF, data dates, licence.
- About page: what this is; sources and licences; why there's no ICSEA, NAPLAN or rankings;
  not affiliated with the Department of Education or ACARA; how to report an error.
- Footer: "Contains information from the State of Queensland (Department of Education),
  licensed under CC BY 4.0", plus the directory dataset's licence and data date.
- Writing: plain Australian English, sentence case, no jargon.
- Accessibility: WCAG 2.2 AA, keyboard-friendly, mobile-first.
- No cookies, ads or tracking. Ask me before adding any analytics.

## Deploy
- Vercel (Hobby), connected to the GitHub repo. main = production, PRs get preview deploys.
  I'll handle login prompts.

## Milestones (stop and report after each)
1. Discovery: directory downloaded; 15 sample reports downloaded; an inventory of the
   fields the template actually contains in each year, and what changed between years.
   Don't write the parser yet.
2. Parser: parser + tests passing on the samples; coverage report for the samples.
3. Site: running locally with ~20 schools.
4. Full run: pipeline run in Actions for all state schools; coverage report; failures
   grouped by cause.
5. Deploy: Vercel preview URL for me to review before production.
