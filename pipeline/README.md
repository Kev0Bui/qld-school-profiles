# Pipeline

Python 3.12. Fetches openly licensed Queensland school data and builds JSON for the site.

## Scripts

- `fetch_directory.py` — discover current CKAN resources and build `data/directory.json`.
- `new_state_schools.py` — used by `fetch_directory.py` to find state schools that opened
  after the main directory file was published.
- `fetch_reports.py` — download state school annual report PDFs into a local cache.
- `parse_reports.py` — rule-based extraction from cached PDFs (no LLMs).
- `insights.py` — rules behind the "What changed" summary on each state school page (no LLMs).
- `build_site_data.py` — merge directory + parsed reports into site inputs and a coverage report.

## Conventions

- Polite crawling: robots.txt-aware, ≤1 request/second per host, retry with backoff,
  cache keyed by URL + SHA-256.
- Never guess parsed values. If a field can't be read reliably, emit `null` and log why.
- No ACARA/My School sources, ever. The fetcher refuses those hosts.
