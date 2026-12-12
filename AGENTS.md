# AGENTS.md

## Scope & Security
- Public, unclassified, openly releasable data only. Never ingest CUI, controlled technical data, or anything behind a login.
- Naming: "Department of War (DoW)" is current; historical sources may say "Department of Defense (DoD)." Check for and preserve both.

## Data Integrity Rules
- Never hardcode a field name, agency string, or FPDS code from memory. Open the real file or data dictionary, print the actual columns and values, then write code.
- Every metric must report its match rate and exact row counts (total, matched, unresolved, dropped). Never silently drop rows.
- Label all Phase III records with a confidence tier: `FPDS-coded`, `description-matched`, or `both`.
- Label dollar totals "Net Federal Obligations" and preserve negative de-obligation modifications.
- Report patterns in aggregate. Never label, score, or accuse individual named firms on compliance, watchlists, or "mill" behavior.
- Cache raw downloads in `/data/raw` with the download date (`YYYY-MM-DD`). Treat raw files as immutable.
- Log anything unverified in `/docs/open_questions.md`, never into code as fact.

## Working Style
- One task at a time. Finish, run it, show the actual terminal/file output as evidence, then stop and wait for my review.
