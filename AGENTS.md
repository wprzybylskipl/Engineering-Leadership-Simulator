# Repository Guidelines

## Project Structure & Module Organization

This is a Python 3.12 FastAPI application packaged from `src/`. Application code lives in `src/engineering_leadership_simulator/`, with route setup in `main.py`, page rendering in `pages.py` and `admin_pages.py`, persistence in `storage.py`, auth in `auth.py`, and simulation logic in `simulation.py`. Scenario data and loaders are in `src/engineering_leadership_simulator/content/`; static CSS and images are in `src/engineering_leadership_simulator/static/`. Tests live in `tests/`, and project notes are in `docs/`.

## Build, Test, and Development Commands

- `python -m uvicorn engineering_leadership_simulator.main:app --reload` runs the app locally with reload enabled.
- `python -m pytest` runs the test suite configured in `pyproject.toml`.
- `docker build -t engineering-leadership-simulator:local .` builds the production-style container.
- `docker run --rm -p 8000:8000 engineering-leadership-simulator:local` runs the container on port 8000.
- `docker compose up --build` starts the app with a persistent local Postgres database.

When running outside Docker Compose, the app falls back to SQLite unless `ELS_DATABASE_URL` is set.

## Coding Style & Naming Conventions

Use standard Python style with 4-space indentation, type hints for public helpers and tests where practical, and snake_case for modules, functions, variables, and scenario keys. Keep route handlers thin when possible; put reusable business logic in focused modules such as `simulation.py` or `storage.py`. Static assets should use clear kebab-case filenames, matching the existing `static/forces/*.png` pattern.

## Testing Guidelines

Tests use `pytest` and FastAPI's `TestClient`. Add tests under `tests/` with names like `test_<behavior>.py` and test functions named `test_<expected_behavior>`. For database-backed behavior, prefer isolated temporary paths via `tmp_path` or explicit test database environment variables so local state does not leak between tests.

## Commit & Pull Request Guidelines

Git history was not available during guide generation, so use concise imperative commit messages such as `Add guest signup flow` or `Fix simulation creation redirect`. Pull requests should include a short description, test results, linked issue when applicable, and screenshots for visible UI changes. Mention configuration or database changes explicitly.

## Security & Configuration Tips

Do not commit real secrets. Local defaults such as `ADMIN_PASSWORD`, `ELS_SESSION_SECRET`, and the Compose Postgres password are development-only values and should be replaced in deployed environments.
