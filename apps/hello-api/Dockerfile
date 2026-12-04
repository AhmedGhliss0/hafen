# syntax=docker/dockerfile:1
# hello-api image: multi-stage build (ADR-0007).
# Build:  docker compose build            (from the repo root)
# Check:  docker build --check apps/hello-api

# Pinned by tag AND digest: the tag is for humans, the digest makes the build reproducible.
ARG PYTHON_IMAGE=python:3.14.10-slim-trixie@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604
ARG UV_IMAGE=ghcr.io/astral-sh/uv:0.13.10@sha256:a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f

# Named stage so later stages can `COPY --from=uv /uv /usr/local/bin/uv`.
FROM ${UV_IMAGE} AS uv

# ---------- builder: has uv and network access; produces /app/.venv ----------
FROM ${PYTHON_IMAGE} AS builder
COPY --from=uv /uv /usr/local/bin/uv

# Compile .pyc at build time (faster start; the runtime user can't write them anyway),
# copy instead of hardlink (cache mount is another filesystem), never download a Python:
# use the image's own 3.14 so the venv matches the runtime stage exactly.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# 1) Dependencies only. These files change rarely, so this layer stays cached
#    and code edits don't reinstall FastAPI & co.
COPY pyproject.toml uv.lock ./
RUN --mount=type=secret,id=corp_ca,required=false \
    --mount=type=cache,target=/root/.cache/uv \
    if [ -f /run/secrets/corp_ca ]; then export SSL_CERT_FILE=/run/secrets/corp_ca; fi; \
    uv sync --locked --no-dev --no-install-project

# 2) The project itself. --no-editable copies the package into .venv instead of
#    linking to /app/src, which won't exist in the runtime stage.
#    Needs the CA too: building the package downloads the uv_build backend.
COPY src/ src/
RUN --mount=type=secret,id=corp_ca,required=false \
    --mount=type=cache,target=/root/.cache/uv \
    if [ -f /run/secrets/corp_ca ]; then export SSL_CERT_FILE=/run/secrets/corp_ca; fi; \
    uv sync --locked --no-dev --no-editable

# ---------- runtime: only Python + .venv; no uv, no CA, no source tree ----------
FROM ${PYTHON_IMAGE} AS runtime

# Fixed numeric UID: Kubernetes `runAsNonRoot` can only verify numeric users.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app

# Apply every Debian security fix published since the base image was built
# (ADR-0007 update 2026-12-04). CI rebuilds this stage without cache, so each
# build gets the fixes of its day; the Trivy gate then checks the result.
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip uninstall -y pip

WORKDIR /app
# Owned by root, readable by everyone: the app user can run the code but not modify it.
COPY --from=builder /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

USER 10001
EXPOSE 8000

# slim has no curl; Python's urllib is already there. Non-2xx or no answer = unhealthy.
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]

# Exec form: uvicorn is PID 1 and receives SIGTERM directly for a graceful shutdown.
# 0.0.0.0: listen on the container's network interface, not only its loopback.
CMD ["uvicorn", "hello_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
