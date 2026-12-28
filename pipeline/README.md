# Pipeline

Python 3.12. Fetches openly licensed Queensland school data and builds JSON for the site.

## Scripts

- `fetch_directory.py` — discover current CKAN resources and build `data/directory.json`.
- `schools_directory.py` — used by `fetch_directory.py` to get every school's current
  details from the Queensland Schools Directory.
- `fetch_enrolments.py` — Catholic and independent school enrolments from the Non-State
  Schools Accreditation Board's open data, added up across each school's campuses.
- `fetch_reports.py` — download state school annual report PDFs into a local cache. Each new
  year's reports are included from 1 July, after they're due on 30 June.
- `parse_reports.py` — rule-based extraction from cached PDFs (no LLMs).
- `insights.py` — rules behind the "What changed" summary on each school page (no LLMs).
- `look_into.py` — rules behind "What to look into and ask" on each state school page, including
  the typical ranges. The questions themselves are in the site's components.
- `key_figures.py` — the six figures at the top of each state school page, with the typical range
  for every figure that can have one.
- `compare.py` — each school's latest figures for the compare page, with a reason for every blank.
- `build_site_data.py` — merge directory + parsed reports into site inputs and a coverage report.

## Conventions

- Polite crawling: robots.txt-aware, ≤1 request/second per host, retry with backoff,
  cache keyed by URL + SHA-256.
- Never guess parsed values. If a field can't be read reliably, emit `null` and log why.
- No ACARA/My School sources, ever. The fetcher refuses those hosts.
