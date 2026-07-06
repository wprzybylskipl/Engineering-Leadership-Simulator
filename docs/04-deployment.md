# Deployment

## Goal
Run the game as a Python application inside Docker on AWS.

## Recommended Path
Use:
- FastAPI for the application server
- Docker for packaging
- AWS App Runner or ECS Fargate for hosting

## Recommendation
Best default for a small team:
- Start with AWS App Runner if you want the simplest operational path
- Move to ECS Fargate if you need more control later

## Local Development
Local setup should support:
- Running the app directly with Python
- Running the app in Docker
- Running tests locally

## Local Docker Prerequisite
Docker commands require the Docker engine to be running on the local machine.

If `docker build` reports that it cannot connect to `dockerDesktopLinuxEngine`, start Docker Desktop and try again.

If the shell cannot read the default Docker config directory, point `DOCKER_CONFIG` at a writable temp directory before building.

## Verified Local Docker Flow
The local Docker flow has been verified in this repository:
1. Build image from the project root
2. Run the container on port `8000`
3. Confirm `GET /health` returns `{"status":"ok"}`

## Deployment Flow
1. Developer changes code or content
2. Tests run locally or in CI
3. Docker image is built
4. Image is pushed to AWS container registry
5. AWS runs the container
6. Logs and metrics are reviewed

## Initial Pipeline Shape
Recommended first pipeline:
- GitHub Actions runs tests
- GitHub Actions builds the Docker image
- AWS pulls or receives the image for deployment

This gives you one repeatable path from code change to runnable service.

## Environment Variables
Keep configuration outside the codebase.

Examples:
- App environment
- Debug flag
- Secret keys
- Scenario source path
- Database URL if persistence is added later

## Operational Boundaries
For MVP, keep ops simple:
- One container
- No distributed services
- No complex queueing
- Persistent local storage is required for accounts and saved games

## Account And Reminder Needs
Because the game is asynchronous and single-player:
- Each player needs an account
- Game state must persist between sessions
- Email reminders should be scheduled when the player has not acted for some time

This implies that the deployment will eventually need:
- A database
- A background job or scheduler
- An email provider

These do not need to be fully implemented on day one, but the deployment plan should allow for them.

## Recommended Data Store
The first persistence layer should use PostgreSQL in Docker for local development and a relational database service for production.

Recommendation:
- PostgreSQL in Docker for local development
- PostgreSQL for production

Why:
- Game sessions have clear relational structure
- Turns, decisions, and events are easier to query and audit
- It supports future analytics and reminders well

## Local Persistence Setup
Local persistence should be provided by a Postgres container with a persistent Docker volume so player data survives restarts.

Recommended local Compose services:
- `app`
- `db`

Recommended environment variables:
- `ELS_DATABASE_URL=postgresql://els:els_dev_password@db:5432/els`
- `ELS_SESSION_SECRET=development-secret-change-me`
- `ADMIN_EMAIL=admin@example.com`
- `ADMIN_PASSWORD=admin1234`

## Local Auth Bootstrap
The first boot of the local app should create a seeded admin account so the admin panel is available immediately.

Local-only default values:
- Email: `admin@example.com`
- Password: `admin1234`

## Return Player Flow
When a returning player logs in, the backend should:
1. Find the active session
2. Load the latest saved turn
3. Restore the scenario setup
4. Resume the board at the last known state
5. Check whether a reminder should be sent

## Later Additions
Potential future deployment needs:
- Player save storage
- Analytics tracking
- Leaderboards
- Background jobs
- More detailed observability
