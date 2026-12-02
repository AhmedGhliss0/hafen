# 0008. Docker Compose at the repo root for the local stack

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

hello-api needs Postgres to be ready (`/readyz`). More services will follow.
CLAUDE.md promises `docker compose up` from the repo root, and ADR-0004 adds
`make up` on top of it.

## Alternatives considered

1. **`compose.yaml` at the repo root**: one local stack for the platform;
   each service builds from its own folder (`context: apps/<name>`).
2. `compose.yaml` in `apps/hello-api/`: self-contained, but every service
   needs its own file and shared services (Postgres) get duplicated. Not
   chosen.

## Decision

We will keep one `compose.yaml` at the repo root, with per-machine settings
in a git-ignored `compose.override.yaml` (template:
`compose.override.example.yaml`).

## Consequences

- Secrets come from a git-ignored `.env` (`POSTGRES_PASSWORD`); compose stops
  with a clear message if it's missing.
- Postgres uses host port 5436 because 5432–5435 are taken on this laptop;
  inside the compose network it is still `postgres:5432`.
- `depends_on: condition: service_healthy` orders local startup. Kubernetes
  has no equivalent, so the app must still tolerate a missing database
  (`/readyz`, `open(wait=False)`).
- Compose is for local development only; Kubernetes manifests (item 5) are
  the deployment source of truth.
