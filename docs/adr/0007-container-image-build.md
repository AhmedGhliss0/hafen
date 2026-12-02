# 0007. Container image build: slim base pinned by digest, uv from its image, CA as optional build secret

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

hello-api needs a small, non-root, reproducible image built with uv. Builds
on the development laptop pass through a corporate TLS-inspecting proxy:
tests showed that `docker run` **and** `docker build` fail on PyPI and the
Debian mirror with `CERTIFICATE_VERIFY_FAILED`, while Maven Central, npm and
GitHub are not inspected (which is why earlier Java/Angular builds never hit
this). GitHub Actions runners are not behind that proxy. Hafen will be a
public repo, so the company CA must never enter git or an image.

## Alternatives considered

Base image:
1. **`python:3.14.10-slim-trixie`, tag + digest**: Debian, works with all
   wheels, has a shell for debugging, fully reproducible.
2. Same, tag only: readable, but a tag can be re-pushed with other content.
   Not chosen.
3. Distroless runtime: smallest attack surface, no shell, harder to debug.
   Not chosen.

uv in the builder:
1. **`COPY --from=ghcr.io/astral-sh/uv:0.13.10`** (pinned): Astral's
   documented pattern, one binary.
2. `pip install uv`: goes through PyPI and adds a layer. Not chosen.
3. Astral's uv+python image as the builder: Python could differ from the
   runtime stage and break `.venv`. Not chosen.

Corporate CA:
1. **Optional BuildKit secret** (`--mount=type=secret,id=corp_ca`): visible
   only during the `RUN` that mounts it, never in a layer; absent in CI.
2. `COPY` the CA into the builder stage: the file must sit in the build
   context, with a risk of committing it. Not chosen.
3. Build only in CI: no local `make up`, slow feedback. Not chosen.

## Decision

We will build hello-api in two stages from `python:3.14.10-slim-trixie`
pinned by digest, copy uv 0.13.10 from Astral's image, and pass the corporate
CA bundle as an optional build secret, exposed to `uv` through
`SSL_CERT_FILE` only inside the `RUN` steps that download packages.

## Consequences

- The CA bundle lives outside the repo (`%USERPROFILE%\.hafen\corp-ca.pem`,
  exported from the Windows trust store) and reaches the build through a
  git-ignored `compose.override.yaml`. `*.pem` and `*.crt` are git-ignored.
- No `apt-get` in the Dockerfile: the Debian mirror is inspected too, and
  `psycopg[binary]` needs no system libraries.
- Digest pins must be updated by hand (Renovate/Dependabot could automate it
  later).
- The same Dockerfile builds in CI without any secret.
- Revisit if the company provides an internal PyPI mirror, or if the build
  moves fully to CI.

## Update 2026-12-01

The CA bundle moved from `%USERPROFILE%\.hafen\` to `.local/corp-ca.pem`
inside the repo folder, git-ignored twice (`.local/` and `*.pem`) and outside
every build context. Reason: buildx bake (used by Compose v5) refuses to read
files outside the project without `--allow=fs.read=…`. The decision itself
(optional build secret) is unchanged. Symptom when the file is outside the
project: "failed to execute bake: exit status 1".
