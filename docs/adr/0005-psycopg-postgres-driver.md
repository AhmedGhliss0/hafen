# 0005. psycopg 3 with psycopg-pool as the Postgres driver

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

hello-api's `/readyz` must check Postgres through a shared connection pool,
not a new connection per probe (3 pods probed every 10 s would open about
26,000 connections a day, each a new Postgres server process). The driver
must work with FastAPI, pass `mypy --strict` and run on Windows for
development.

## Alternatives considered

1. **psycopg 3 + psycopg-pool**: successor of psycopg2, the most-used Python
   Postgres driver; sync and async APIs; official pool package; works under
   SQLAlchemy later.
2. **asyncpg**: fastest async driver with a built-in pool. Async-only and not
   the standard DB-API. Not chosen.
3. **SQLAlchemy async + a driver**: adds an ORM/query layer. Too much for a
   `SELECT 1` health check today. Not chosen.

## Decision

We will use `psycopg[binary,pool]` with a **sync** `ConnectionPool`, created
in FastAPI's `lifespan` handler and handed to endpoints through a dependency
(`get_pool`).

## Consequences

- Sync, because psycopg's async mode does not work with Windows' default
  event loop. FastAPI runs `def` endpoints in a thread pool, so nothing blocks.
- The pool opens with `wait=False`: the app starts even if Postgres is down,
  and `/readyz` reports it.
- Pool size defaults to 5 (`DB_POOL_MAX_SIZE`): pods × pool size must stay
  under Postgres `max_connections`, including the rolling-update surge.
- `binary` bundles libpq, so the Docker image needs no system Postgres
  libraries.
- `/readyz` is unit-tested with a fake pool through dependency overrides, plus
  one manual check against a real Postgres.
- Revisit if hello-api needs real queries (consider SQLAlchemy) or async I/O
  in production on Linux.
