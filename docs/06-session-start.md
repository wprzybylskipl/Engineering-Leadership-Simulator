# Session Start

Use this file after a restart to get back to a working state quickly.

## Current Status
- The docs are split into scoped files.
- The Python app skeleton exists.
- Dockerfile and CI workflow are in place.
- The simulation engine is still a stub.
- Local Docker could not be validated because the Docker engine was not available in this environment.

## What To Do First After Restart
1. Start Docker Desktop.
2. Wait until the Docker engine is fully running.
3. Open PowerShell in the project root.
4. Run `docker version` to confirm the server is reachable.
5. Run `docker build -t engineering-leadership-simulator:local .`
6. Run `docker run --rm -p 8000:8000 engineering-leadership-simulator:local`
7. Open `http://localhost:8000/health`

## Project Root
Run commands from:
- `C:\private\Engineering Leadership Simulator`

## Known Good Files
- [README.md](../README.md)
- [Dockerfile](../Dockerfile)
- [pyproject.toml](../pyproject.toml)
- [src/engineering_leadership_simulator/main.py](../src/engineering_leadership_simulator/main.py)
- [docs/03-architecture.md](./03-architecture.md)
- [docs/04-deployment.md](./04-deployment.md)

## Next Build Step
After Docker is working locally, implement the first real game turn endpoint and connect it to the simulation state model.
