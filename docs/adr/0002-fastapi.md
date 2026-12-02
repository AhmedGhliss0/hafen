# 0002. FastAPI as the web framework for Python services

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

hello-api is the first service Hafen builds and deploys. It needs HTTP
endpoints for health probes (`/healthz`, `/readyz`) and metrics (`/metrics`),
must pass `mypy --strict`, and should reflect what Python backend and AI/LLM
services use in industry.

## Alternatives considered

1. **FastAPI**: type hints drive request validation and an auto-generated
   OpenAPI page (`/docs`); fits mypy strict; the usual choice for AI/LLM APIs.
   Pulls in pydantic and uvicorn.
2. **Flask**: fewest concepts, very mature. No type-driven validation and less
   common in new AI services. Not chosen.
3. **Standard library `http.server`**: zero dependencies, but nobody deploys
   it; patterns learned would not transfer. Not chosen.

## Decision

We will build Python services with FastAPI, served by uvicorn.

## Consequences

- Runtime dependencies are `fastapi` and `uvicorn`; tests need an HTTP client
  for FastAPI's `TestClient`.
- Type hints are part of the API contract, which suits `mypy --strict`.
- The interactive `/docs` page makes manual testing easy.
- Revisit if a service needs something FastAPI handles poorly (e.g. heavy
  CPU-bound work in the request path).
