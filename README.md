# Personal AI Job Agent — LinkedIn-focused MVP

A local, human-in-the-loop job research and application-assistance tool. It accepts manually supplied LinkedIn/job details or CSV files, stores and scores jobs, explains matches, creates truth-preserving application drafts, and tracks progress. **It does not scrape protected pages, fill forms, or submit applications.**

## Quick start

Requires Python 3.12.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Open <http://localhost:8000>. API documentation is at `/docs`. Alternatively, run `docker compose up --build`. Seed safe fictional data with `python scripts/seed.py`.

Copy `config/candidate.example.yaml` to a gitignored private location, edit it, and set `PROFILE_PATH` in `.env`. Scoring weights and penalties live in `config/scoring.yaml`. CSV imports require `title`, `company`, and `description`; optional columns are documented on the Add job screen.

## Features

- Manual URL/details entry and CSV import; URL metadata provider interface deliberately returns no scraped content.
- SQLite persistence, duplicate URL and normalized company/title protection, Alembic migration.
- Deterministic configurable 0–100 matching, strengths, gaps, red flags, and Strong apply/Review/Skip outcome.
- Template application package that uses supplied facts only; optional LLM and job-provider interfaces for later implementations.
- Dashboard, detailed match explanation, filters, profile view, and application status tracker.
- Explicit `approved` state. Applied status is only a record entered by the user—not evidence of an action by this application.

## Development

```bash
ruff check .
ruff format --check .
mypy app
pytest --cov=app
```

See [architecture](docs/architecture.md), [security and privacy](docs/security.md), and [roadmap](docs/roadmap.md).

## Assumptions and limitations

- Job details are supplied by the user; public metadata extraction is not enabled.
- Compensation matching awards disclosure points but cannot reliably interpret every currency/rate format yet.
- The YAML profile is local configuration; the UI is read-only in this MVP.
- Generated drafts are editable in the browser but edits are not persisted yet.
- No authentication is included: bind only to localhost unless you add access control and TLS.
- The LLM interface is intentionally disabled; the product works without a key.

## LinkedIn warning

Use LinkedIn in accordance with its current User Agreement and applicable law. Automated scraping, account automation, or attempts to bypass authentication, CAPTCHAs, rate limits, robots controls, or other access restrictions can lead to account restrictions and legal/privacy risk. This MVP stores no LinkedIn password, cookie, or session token and performs no such automation.
