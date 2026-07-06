# Architecture

## Chosen Stack
Primary stack:
- Python 3.12+
- FastAPI
- Pydantic
- Pytest
- Docker
- AWS
- GitHub Actions for CI
- HTML/CSS landing page for the first browser experience
- SVG hero artwork for the landing page background
- Account and session persistence layer
- Email reminder delivery

## Architecture Principle
Keep the simulation engine separate from the interface.

That means:
- The engine contains rules and state transitions
- The API exposes game actions and state
- The UI only presents choices and results

Concrete ownership:
- Scenario files define content: story, setup defaults, stakeholders, events, decisions, and decision effects.
- The simulation engine applies rules: initial state, available decisions, turn advancement, metric changes, history, and ending conditions.
- Storage persists sessions, setup, state, turns, and decision audit data.
- Pages render the current saved state; they should not own gameplay rules.

## System Layers
### 1. Domain Layer
Contains the core simulation logic.

Responsibilities:
- Define game state
- Apply decisions
- Resolve events
- Calculate outcomes
- Score leadership skills

Current module:
- `src/engineering_leadership_simulator/simulation.py`

### 2. Content Layer
Contains scenario and rules data.

Responsibilities:
- Starting profiles
- Events
- Action definitions
- Difficulty tuning values
- Scenario file definitions
- Configurable force profiles

Recommended format:
- Markdown for human-readable design docs
- JSON or YAML for game content

### 3. API Layer
Exposes the simulation over HTTP.

Responsibilities:
- Start a new game
- Load a scenario
- Submit a turn
- Return updated state
- Return score summary

### 3b. Identity And Persistence Layer
The game needs player accounts and durable state.

Responsibilities:
- Register and authenticate users
- Save player progress
- Restore active games
- Track last activity time
- Support reminder scheduling

### 3b.1 Persistence Model
The persisted game data should be separated from transient UI state.

Stored data:
- User account
- Game session
- Campaign setup
- Current turn
- Scenario key
- Selected difficulty
- Selected forces
- Current game state
- Leadership skill scores
- Event history
- Decision history
- Last activity timestamp
- Reminder preferences

Transient data:
- Screen-specific UI state
- Temporary form validation state
- Hover or animation state

Recommended database shape:
- `users`
- `game_sessions`
- `game_turns`
- `game_events`
- `game_decisions`
- `email_templates`

Each session should be tied to one user and one active campaign.

### 3b.2 Authentication Model
The first version should support:
- Email/password accounts
- Guest accounts with a public code plus password
- Admin accounts with elevated visibility into the system

Guest accounts are useful when a player does not want to share an email address.

### 3c. Setup Layer
The game should persist the campaign setup chosen before the first turn.

Responsibilities:
- Store scenario date
- Store play speed
- Store campaign length
- Load setup defaults from scenario data
- Store difficulty
- Store selected forces

### 3d. Resume Flow
When a player comes back, the app should restore:
- The active game session
- The most recent turn state
- The campaign setup
- The last decision timestamp
- The current reminder status

The UI should reopen the board at the exact turn where the player left off.

### 3e. Admin Visibility
The admin panel should provide:
- User list
- Active game sessions
- Current turn state
- Email template previews
- User management actions such as suspend and reactivate

### 4. Presentation Layer
The first UI can be simple.

Possible options:
- CLI
- Minimal web UI
- Admin/debug screen

For the first browser experience, the presentation layer is a branded landing page served by FastAPI with custom HTML and CSS.

The main game screen should evolve into a board-style dashboard with visible state, events, actions, and progress history.

## Suggested Repository Shape
```text
docs/
src/
  engine/
  api/
  content/
tests/
```

## Design Rules
- Keep rules deterministic where possible
- Keep content outside core logic
- Make state serializable
- Avoid coupling the UI to the rule engine
- Prefer small pure functions in the simulation core

## Why Python
Python fits this project because:
- The simulation logic will stay readable
- Scenario tuning will be fast
- It is easy to prototype and test
- It works well with Docker and AWS

## Frontend Direction
The initial browser screen should use:
- FastAPI for serving the page
- Custom CSS for the visual system
- SVG artwork for the hero background

This keeps the first release lightweight while still giving the game a distinctive identity.

## Scenario Data
Scenario definitions should include:
- Company story
- Starting metrics
- Pressure profile
- Event seeds
- Progression rules
- Default date
- Default play speed
- Default number of turns
- Default difficulty
- Force toggles

This keeps the game board driven by content instead of hardcoded presentation logic.

## Delivery Pipeline
The first pipeline should be:
1. Run tests on push or pull request
2. Build a Docker image
3. Publish or deploy the image to AWS

This keeps the project deployable from the beginning instead of adding deployment later as a retrofit.

## Persistence And Reminders
Because play is asynchronous, the system should include:
- A database for user accounts and game state
- A reminder job or scheduled task
- Email delivery for inactivity reminders

The first version can keep the reminder content simple, but the architecture should reserve a place for it.

## Local Database Topology
For local development, use:
- One FastAPI app container
- One Postgres database container
- One persistent Docker volume for the database files

This keeps the app close to the production topology without adding extra infrastructure.
