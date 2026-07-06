# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

- Run locally: `python -m uvicorn engineering_leadership_simulator.main:app --reload`
- Run tests: `python -m pytest` (or `python -m pytest tests/test_health.py::test_health` for a single test)
- Install for dev: `pip install -e .[dev]`
- Build Docker image: `docker build -t engineering-leadership-simulator:local .`
- Run container: `docker run --rm -p 8000:8000 engineering-leadership-simulator:local`
- Run with a real local Postgres (matches CI/prod topology more closely): `docker compose up --build`

Outside Docker Compose, the app falls back to SQLite at `data/els.db` unless `ELS_DATABASE_URL` is set. CI (`.github/workflows/ci.yml`) runs `pytest` then does a plain `docker build` — there is no lint step configured.

## Architecture

FastAPI app in `src/engineering_leadership_simulator/`, packaged from `src/` per `pyproject.toml`. The guiding principle (see `docs/03-architecture.md`) is to keep the simulation engine separate from the interface: scenario files define content, `simulation.py` applies rules, `storage.py` persists state, and page builders only render already-computed state.

- `main.py` — all FastAPI routes. Routes are thin: load user/session, delegate to `simulation.py` for game logic and `storage.py` for persistence, then hand data to a page builder. Note the `/games/...` routes are legacy aliases that 303-redirect to the current `/simulations/...` routes — keep both in sync if you touch URL shape.
- `simulation.py` — the domain layer. Game state is a plain `dict` (not a Pydantic model) so it can be JSON-serialized directly into `game_sessions.state_json`. Key entry points: `build_initial_state`, `get_decision_options`, `apply_decision`, `advance_turn`. State tracks several parallel metric groups (`metrics`, `business_metrics`, `team_metrics`, `dora_metrics`, `sre_metrics`, `goal_scores`) plus `customers` (contract/satisfaction simulation), `pending_effects` (delayed effects that land N turns later), and `decision_counters` (drives escalating consequences for repeated risky choices, e.g. repeated `overtime` or `quality_tradeoff` decisions). Decisions cost "turn management points" (10/turn); available decision options are scored/filtered per turn by scenario "forces" and turn focus.
- `content/scenarios.py` — loads `Scenario` definitions from `content/scenarios.json` (static profile/metrics/decision options) and per-scenario `content/scenarios/<key>/turns.json` (turn-by-turn narrative/focus). Scenario content is data, not code — add new scenarios/turns by editing these files, not `simulation.py`.
- `storage.py` — persistence layer with a dual SQLite/Postgres backend selected by whether `ELS_DATABASE_URL` is set (`get_database_backend()`). Every query is written twice (`%s` placeholders for Postgres, `?` for SQLite) inside the same function — follow this pattern when adding queries rather than introducing an ORM. Tables: `users`, `game_sessions` (setup + state stored as JSON blobs), `game_turns` (decision audit log), `email_templates`.
- `auth.py` — password hashing (PBKDF2) and signed session cookie tokens (HMAC, not JWT). Supports three account types: email/password, guest (public code + password, no email), and admin (seeded on startup from `ADMIN_EMAIL`/`ADMIN_PASSWORD` env vars).
- `pages.py` / `admin_pages.py` — server-rendered HTML page builders (no template engine; HTML assembled in Python). They only read/format state produced by `simulation.py`/`storage.py` and must not contain gameplay rules.
- `email_templates.py` — seeds the `email_templates` table on startup for the (not yet implemented) reminder system.

A game session's `state_json` is the full authoritative simulation state; `setup_json` is the campaign configuration chosen at creation time (scenario, difficulty, forces, turn count). A session is only editable (`_session_is_editable` in `main.py`) before turn 1's first decision — after that, setup is frozen for the life of the session.

## Product context

This is docs-first: `docs/00-overview.md` is the entry point into `docs/01-game-vision.md`, `02-game-logic.md`, `03-architecture.md`, `04-deployment.md`, `05-decision-log.md`. `docs/05-decision-log.md` records confirmed vs. still-open product/architecture decisions — check it before assuming a design choice is settled. Development goals per `README.md`: keep simulation rules data-driven, run in Docker from the start, deploy to AWS.
