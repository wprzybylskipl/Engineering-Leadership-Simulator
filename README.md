# Engineering Leadership Simulator

Engineering Leadership Simulator is a turn-based FastAPI game about leading an engineering organization through hiring pressure, incidents, delivery tradeoffs, reliability work, and stakeholder management. Each decision changes the state of the team, the product, and the business over time.

## Why This Exists

Most engineering leadership tools focus on reporting, status tracking, or operations dashboards. This project is different: it is a playable simulation that lets people practice the judgment calls leaders make under pressure.

The goal is to make abstract leadership tradeoffs concrete. Players can see how reliability work, delivery pressure, team health, and stakeholder trust interact across turns, which makes the simulation useful for practice, discussion, and training.

## Highlights

- Scenario-driven gameplay with branching leadership choices
- Multiple difficulty levels for different pacing and challenge
- Leadership decisions that affect delivery, reliability, morale, support load, and business outcomes
- Persistent local storage with SQLite by default and Postgres support in Docker Compose
- Scenario cards and simulation summaries designed for repeatable playthroughs

## Technology

- FastAPI for the web application and routing
- Server-rendered HTML pages with custom CSS for the UI
- Python 3.12 for the game logic and backend
- SQLite for local development and Postgres for containerized development
- Pytest and FastAPI `TestClient` for automated testing

## Architecture

The application is structured around a small number of focused modules:

- `main.py` wires up the FastAPI app, routes, and startup behavior
- `pages.py` and `admin_pages.py` render the player and admin experiences
- `simulation.py` contains the turn system, decision scoring, and state updates
- `storage.py` manages simulation persistence and session state
- `auth.py` handles signup, login, and session helpers
- `content/` stores scenario data, turn scripts, and supporting narrative text

The game follows a data-driven flow:

1. Scenario data defines the campaign setup, forces, and baseline metrics.
2. Turn scripts define the narrative prompt and context for each turn.
3. Decision pools provide leadership options with metric and business effects.
4. Player choices update the simulation state and carry forward into later turns.
5. End-of-run summaries show the outcome of the campaign and the tradeoffs made.

## Architecture Diagram

```text
Player
  |
  v
FastAPI routes
  |
  +--> pages.py / admin_pages.py
  |
  +--> simulation.py
  |      |
  |      +--> content/scenarios/*.json
  |      +--> content/scenarios.json
  |
  +--> storage.py
  |
  +--> auth.py
  |
  v
Rendered HTML + persisted game state
```

## Requirements

- Python 3.12+
- Optional: Docker and Docker Compose

## Quick Start

### Run locally

```bash
python -m uvicorn engineering_leadership_simulator.main:app --reload
```

The app will be available at `http://localhost:8000`.

### Run tests

```bash
python -m pytest
```

### Run with Docker

```powershell
docker build -t engineering-leadership-simulator:local .
docker run --rm -p 8000:8000 engineering-leadership-simulator:local
```

### Run with Docker Compose

```powershell
docker compose up --build
```

Docker Compose starts the app with Postgres for persistent local development.

## Local Configuration

When the app runs outside Docker Compose, it uses SQLite at `data/els.db` unless `ELS_DATABASE_URL` is set.

Useful environment variables:

- `ELS_DATABASE_URL` - override the database connection string
- `ELS_DATABASE_PATH` - override the local SQLite path
- `ELS_SESSION_SECRET` - set the session signing secret
- `ADMIN_PASSWORD` - set the bootstrap admin password

Development-only defaults:

- Admin email: `admin@example.com`
- Admin password: `admin1234`

## Main Routes

- `/` - landing page
- `/play` - simulation setup
- `/simulations/{id}` - simulation board
- `/simulations/{id}/summary` - end-of-run summary
- `/signup` - guest or account signup
- `/login` - login page
- `/join/{public_code}` - public join link
- `/admin` - admin panel

## Project Structure

- `src/engineering_leadership_simulator/main.py` - FastAPI app setup and routes
- `src/engineering_leadership_simulator/pages.py` - game board and page rendering
- `src/engineering_leadership_simulator/admin_pages.py` - admin views
- `src/engineering_leadership_simulator/simulation.py` - turn logic and decision effects
- `src/engineering_leadership_simulator/storage.py` - persistence helpers
- `src/engineering_leadership_simulator/auth.py` - authentication and session helpers
- `src/engineering_leadership_simulator/content/` - scenarios and narrative data
- `src/engineering_leadership_simulator/static/` - CSS and images
- `tests/` - automated tests

## Notes For Contributors

- Keep gameplay rules data-driven when possible.
- Prefer small, focused route handlers and move reusable logic into `simulation.py`, `storage.py`, or dedicated helpers.
- Add or update tests when changing the turn flow, scenario catalog, or decision selection logic.
- Keep scenario writing specific and operationally grounded.
- Prefer choices that teach a leadership tradeoff instead of a clearly dominant answer.
- Verify new content with tests so the gameplay stays stable across scenarios and difficulties.

## Contributing

1. Create a branch for your change.
2. Make the smallest change that solves the problem cleanly.
3. Run `python -m pytest` before opening a pull request.
4. Update tests and scenario content together when the game logic changes.
5. Include screenshots or short notes for visible UI changes.

## Deployment

The container is production-style and suitable for local verification before deployment.

```powershell
docker build -t engineering-leadership-simulator:local .
docker run --rm -p 8000:8000 engineering-leadership-simulator:local
```

If you are setting this up in a fresh environment, make sure your database and session secret are configured for the target deployment.
