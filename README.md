# Hafen

Hafen is a production-style platform that runs fully locally. It builds,
tests and deploys services through CI and GitOps onto a Kubernetes cluster,
with observability and infrastructure as code. It is a learning project, and
every choice is recorded as an ADR in [docs/adr/](docs/adr/).

> Status: early. `hello-api`, its container image and CI exist so far.

## Architecture (target)

```
 git push ──► GitHub Actions ──► GHCR (image:<git-sha>)
               lint/test/scan        │
                   │                 │
                   └── commit tag ──► hafen-gitops repo
                                         │  watched by
                                         ▼
   kind cluster ◄──── Argo CD ◄──────────┘
   ├─ ingress-nginx ──► hello-api (Helm chart) ──► Postgres
   └─ Prometheus / Grafana / Loki ◄── /metrics, logs
```

## Repository layout

| Path | Contents |
|---|---|
| `apps/` | Application code, one uv project per app |
| `deploy/helm/` | Reusable Helm chart (how to deploy a service) |
| `infra/terraform/` | Infrastructure as code (validated locally against LocalStack) |
| `.github/workflows/` | CI pipelines |
| `docs/adr/` | Architecture decision records |

The desired state per environment (image tags, values) lives in a separate
`hafen-gitops` repository ([ADR-0001](docs/adr/0001-monorepo.md)).

## Run locally

Requires Docker with Compose v2+.

```bash
cp .env.example .env              # set POSTGRES_PASSWORD
docker compose up --build         # hello-api on :8000, Postgres on :5436
curl -i http://localhost:8000/readyz
```

Behind a TLS-inspecting corporate proxy, also put your CA bundle in
`.local/corp-ca.pem` and copy `compose.override.example.yaml` to
`compose.override.yaml` ([ADR-0007](docs/adr/0007-container-image-build.md)).

For app development without Docker (needs [uv](https://docs.astral.sh/uv/)):

```bash
cd apps/hello-api
uv sync
uv run uvicorn hello_api.main:app --reload   # http://localhost:8000/docs
```

Later this becomes `make up` ([ADR-0004](docs/adr/0004-make-task-runner.md)).

## Docs

- [Architecture decisions (ADRs)](docs/adr/)
