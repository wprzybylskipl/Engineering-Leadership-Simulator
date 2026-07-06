# Decision Log

Use this file to keep track of choices that should not be re-litigated every time we build a new feature.

## Current Decisions
| Area | Decision | Status |
| --- | --- | --- |
| Language | Python | Confirmed |
| App framework | FastAPI | Confirmed |
| Packaging | Docker | Confirmed |
| Hosting | AWS | Confirmed |
| Content format | Markdown for docs, JSON or YAML for structured data | Confirmed |
| Simulation design | Data-driven and separate from UI | Confirmed |
| Game format | Turn-based leadership simulation | Confirmed |
| Assessment focus | Measure engineering leadership skills | Confirmed |
| Starting states | Startup, mature org, fast growth, struggling company | Proposed |
| First runnable surface | FastAPI in Docker | Confirmed |
| Local Docker status | Verified with health endpoint | Confirmed |
| First browser UI | FastAPI landing page with custom CSS and SVG art | Confirmed |
| Player cadence | Asynchronous, one turn advances one in-game week | Proposed |
| Player account | Required for persistence and reminders | Proposed |
| Email reminders | Required for inactivity nudges | Proposed |
| Scenario story | Required for company context | Proposed |
| Main game screen | Board-style dashboard | Proposed |
| Campaign setup | Date, speed, and turn count required | Proposed |
| Default campaign length | 20 turns | Proposed |
| First board layout | Atlas | Confirmed |
| Scenario storage | Structured content file | Confirmed |
| Setup difficulty | Easy, moderate, challenge me | Confirmed |
| Setup forces | Sales, delivery, support, product owner, strategy, external factors | Confirmed |
| Persistence store | PostgreSQL in Docker for local development and production | Confirmed |
| Saved state | User, session, turns, decisions, events, setup, reminders | Confirmed |
| Resume flow | Restore the last saved turn and board state | Confirmed |
| Admin panel | Required for user and session oversight | Confirmed |
| Guest access | Public code plus password | Confirmed |
| Local admin bootstrap | Seeded admin account for first access | Confirmed |

## Open Decisions
- Exact skill rubric size
- Exact state variables for the first MVP
- Whether the first UI is CLI or web
- Whether persistence is required in MVP
- Whether App Runner or ECS Fargate is the first deployment target
- Whether to replace the landing page with a React/Tailwind frontend after the MVP shell is stable
- Exact reminder timing rules
- Whether reminders are daily, weekly, or configurable by user preference
- Authentication method for player accounts
- Whether saved games can branch or only have one active campaign per user

## Decision Rule
If a choice affects the simulation rules, document it here before implementation.
