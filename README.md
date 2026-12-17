# JBS DevOps Demo

A tiny 3-container app that demonstrates core DevOps skills: Docker, Docker
Compose multi-container orchestration, a reverse proxy, a stateful backing
service, automated tests, and a CI pipeline.

## Architecture

```
curl / browser
      |
      v
  nginx (port 8080)   <-- reverse proxy
      |
      v
  web (Flask app, port 5000)   <-- business logic, /health endpoint
      |
      v
  redis   <-- stores a visit counter (survives app restarts via a volume)
```

- **nginx** – reverse proxy, the only container exposed to the host (`localhost:8080`).
- **web** – Python/Flask app. `/` increments a visit counter in Redis, `/health` is used by Docker's healthcheck.
- **redis** – in-memory data store, keeps the counter in a named volume so it survives container restarts.

## Project layout

```
jbs-devops-project/
├── app/
│   ├── app.py              # Flask application
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .dockerignore
│   └── tests/
│       └── test_app.py     # pytest unit tests
├── nginx/
│   └── nginx.conf          # reverse proxy config
├── docker-compose.yml       # wires the 3 services together
└── .github/workflows/ci.yml # CI: run tests + build image on every push
```

## Prerequisites

- Docker Desktop for Windows (running, with WSL2 backend)
- (Optional, only for running tests outside Docker) Python 3.12+

## Running it

From the `jbs-devops-project` folder:

```powershell
docker compose up -d --build
```

This builds the Flask image and starts all 3 containers. Check status:

```powershell
docker compose ps
```

You should see `jbs_nginx`, `jbs_web` (healthy), and `jbs_redis` all `Up`.

## Demonstrating / testing it

```powershell
# Hit the app through the reverse proxy — each call increments the counter
curl http://localhost:8080/

# Call it again to show the counter incrementing
curl http://localhost:8080/

# Health check endpoint (used by Docker's HEALTHCHECK)
curl http://localhost:8080/health

# Prove Redis is the source of truth: restart only the app container,
# the counter keeps going instead of resetting to 0
docker compose restart web
curl http://localhost:8080/

# Look at logs for any service
docker compose logs web
docker compose logs nginx

# See the healthcheck status directly
docker inspect --format="{{json .State.Health}}" jbs_web
```

Stop everything:

```powershell
docker compose down
```

Stop and also wipe the Redis volume (counter resets to 0 next run):

```powershell
docker compose down -v
```

## Running the unit tests (without Docker)

```powershell
cd app
pip install -r requirements.txt
pytest -v
```

Both tests pass standalone (the app gracefully reports `redis: "unavailable"`
if Redis isn't reachable, instead of crashing — useful to point out in the
interview as defensive error handling).

## CI/CD pipeline

`.github/workflows/ci.yml` runs automatically on every push/PR to `main` if
this folder is pushed to GitHub:
1. Checks out the code
2. Installs dependencies and runs `pytest`
3. Builds the Docker image to confirm it's deployable

This is the same pipeline shape used in real projects: **test → build →
(deploy)**, just without a paid deployment target.

## Talking points for the interview

- **Containerization**: multi-stage-free, minimal Dockerfile with a `HEALTHCHECK`.
- **Orchestration**: `docker-compose.yml` defines service dependencies (`depends_on`), an internal-only network (no ports published for `web`/`redis`, only `nginx` is exposed), and a named volume for persistence.
- **Reverse proxy**: nginx terminates the client connection and forwards to the app — the pattern used in front of real microservices.
- **Statelessness vs. state**: the app itself is stateless/disposable; Redis holds the only state, so the app container can be killed/rebuilt freely (demoed above).
- **Testing & CI**: unit tests run both locally and in GitHub Actions before the image is built, catching failures before they reach a container.
