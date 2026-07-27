# Architecture

## Modules

- `app/main.py`: FastAPI HTTP/API and server-rendered UI composition.
- `app/models.py`, `database.py`, `schemas.py`: SQLAlchemy persistence and validated transport models.
- `app/services/scoring.py`: deterministic, side-effect-free configurable scoring.
- `app/services/generation.py`: template generator and LLM provider contract.
- `app/services/jobs.py`: ingestion, normalization, duplicate checking, scoring, generation, tracking.
- `app/providers.py`: provider protocol and deliberately passive LinkedIn adapter.
- `config/`: safe example profile and scoring policy.
- `migrations/`: schema versioning; `tests/`: unit and API-flow integration tests.

The web layer delegates to services, and services depend on provider protocols rather than website automation. SQLite can later be replaced through `DATABASE_URL`. Application-content generation is isolated so an OpenAI-compatible provider can be introduced without making it mandatory.

## Approval boundary

`saved → reviewing → approved` is an explicit user-controlled workflow. No component implements submission. A future form-filling interface must check persisted `approved` status immediately before every action, present a preview, retain an audit trail, and stop before the final submit control. Revocation must take effect immediately.

## Provider evolution

Implement `JobProvider.fetch_public_metadata` for sources such as Greenhouse, Lever, Ashby, Workday, and JobServe, using official/public APIs where permitted. Provider failures should fall back to manual entry. Never share credentials across providers.

