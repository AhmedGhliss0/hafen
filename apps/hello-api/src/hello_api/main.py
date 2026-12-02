"""HTTP entry point. Run locally with: uv run uvicorn hello_api.main:app --reload"""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Any

import psycopg
from fastapi import Depends, FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from psycopg_pool import ConnectionPool

# No password in the default: real credentials come from the environment
# (.env locally, a Kubernetes Secret in the cluster).
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://hafen@localhost:5432/hafen")

# Pool size 5: pods x pool size must stay under Postgres max_connections,
# including the extra pods created during a rolling update.
POOL_MAX_SIZE = int(os.environ.get("DB_POOL_MAX_SIZE", "5"))


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Runs once at startup (before yield) and once at shutdown (after yield)."""
    pool: ConnectionPool[Any] = ConnectionPool(
        DATABASE_URL, min_size=1, max_size=POOL_MAX_SIZE, open=False
    )
    # wait=False: start even if Postgres is down. /readyz reports it;
    # liveness must not depend on the database, or a DB outage restarts every pod.
    pool.open(wait=False)
    app.state.pool = pool
    try:
        yield
    finally:
        pool.close()


app = FastAPI(title="hello-api", lifespan=lifespan)


def get_pool(request: Request) -> ConnectionPool[Any]:
    """Dependency: hands endpoints the app's pool. Tests override this with a fake."""
    pool: ConnectionPool[Any] = request.app.state.pool
    return pool


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "hello from hafen"}


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readyz")
def readyz(
    pool: Annotated[ConnectionPool[Any], Depends(get_pool)], response: Response
) -> dict[str, str]:
    try:
        with pool.connection(timeout=0.5) as conn:
            conn.execute("SELECT 1")
    except psycopg.OperationalError:
        response.status_code = 503
        return {"status": "unavailable"}
    return {"status": "ok"}


@app.get("/metrics")
def metrics() -> Response:
    # Prometheus scrapes this (pull model). Default registry: Python/GC metrics for now;
    # RED metrics (rate, errors, duration) are added in item 7.
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
