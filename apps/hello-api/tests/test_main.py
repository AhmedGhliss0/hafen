from collections.abc import Iterator
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from psycopg_pool import PoolTimeout

from hello_api.main import app, get_pool

# No `with TestClient(...)`: the lifespan (real pool) does not run in unit tests.
client = TestClient(app)


class FakeConnection:
    def execute(self, query: str) -> None:
        pass


class FakePool:
    """Stands in for psycopg_pool.ConnectionPool. down=True simulates Postgres unreachable."""

    def __init__(self, down: bool) -> None:
        self.down = down

    @contextmanager
    def connection(self, timeout: float | None = None) -> Iterator[FakeConnection]:
        if self.down:
            # What the real pool raises when no connection is available in time.
            raise PoolTimeout("couldn't get a connection after 2.00 sec")
        yield FakeConnection()


@pytest.fixture
def db_up() -> Iterator[None]:
    app.dependency_overrides[get_pool] = lambda: FakePool(down=False)
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def db_down() -> Iterator[None]:
    app.dependency_overrides[get_pool] = lambda: FakePool(down=True)
    yield
    app.dependency_overrides.clear()


def test_root_returns_message() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "hello from hafen"}


def test_health_returns_message() -> None:
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_healthz_ignores_database(db_down: None) -> None:
    # Liveness must stay green when Postgres is down (else a DB outage restarts every pod).
    assert client.get("/healthz").status_code == 200


def test_readyz_ok_when_database_up(db_up: None) -> None:
    assert client.get("/readyz").status_code == 200


def test_readyz_503_when_database_down(db_down: None) -> None:
    assert client.get("/readyz").status_code == 503


def test_metrics_exposes_prometheus_format() -> None:
    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert "python_info" in response.text
