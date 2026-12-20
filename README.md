# Hafen

Hafen is a production-style platform that runs fully locally: a FastAPI service
built, tested, scanned and pushed by CI, deployed by Argo CD onto a kind cluster
from a separate GitOps repository, with Prometheus and Grafana for metrics. It
is a learning project, and every choice is recorded as an ADR in
[docs/adr/](docs/adr/).

> Status: `hello-api`, its CI, the Helm chart, the kind and Argo CD
> configuration and the GitOps repository exist. Logs (Loki), RED metrics,
> `make` targets and Terraform are not started; see
> [What is not built yet](#what-is-not-built-yet).

## Architecture (current)

```
 git push ──► GitHub Actions ──► GHCR (hello-api:<git-sha>)
               ruff · mypy · pytest   │
               build · Trivy scan     │
                   │                  │
                   └── bump image tag ─► hafen-gitops repo (envs/dev/hello-api/values.yaml)
                                           │  watched by
                                           ▼
   kind cluster (1 control-plane, 2 workers) ◄──── Argo CD (app-of-apps)
   ├─ Traefik ──► hello-api (Helm chart) ──► Postgres (StatefulSet)
   ├─ Sealed Secrets (secrets live encrypted in git)
   └─ kube-prometheus-stack (Prometheus, Grafana) ◄── /metrics
```

## What exists

| Piece | Where | Record |
|---|---|---|
| `hello-api`: FastAPI with `/healthz`, `/readyz`, `/metrics` and tests | `apps/hello-api/` | [ADR-0002](docs/adr/0002-fastapi.md), [ADR-0006](docs/adr/0006-prometheus-client-metrics.md) |
| Multi-stage, non-root image with Debian security updates applied at build | `apps/hello-api/Dockerfile` | [ADR-0007](docs/adr/0007-container-image-build.md) |
| CI: quality gate, image build, Trivy scan that fails on fixable CRITICAL/HIGH, push to GHCR tagged by commit SHA, never `latest` | `.github/workflows/hello-api.yml` | [ADR-0009](docs/adr/0009-ci-github-actions.md) |
| Secret scan of the full history with gitleaks; PRs are scanned with the base branch's allow-list | `.github/workflows/secrets.yml` | [ADR-0009](docs/adr/0009-ci-github-actions.md) |
| Dependabot for the SHA-pinned actions | `.github/dependabot.yml` | [ADR-0009](docs/adr/0009-ci-github-actions.md) |
| Reusable Helm chart: rolling update with zero unavailable, `restricted` Pod Security Standard, probes, requests and limits | `deploy/helm/service/` | |
| kind cluster config, node image pinned by digest, host ports 80/443 mapped to Traefik | `deploy/kind/` | [ADR-0011](docs/adr/0011-kind-local-cluster.md), [ADR-0012](docs/adr/0012-traefik-ingress.md) |
| Argo CD bootstrap values; CI writes each new image tag into `hafen-gitops` with a deploy key | `deploy/argocd/`, job `bump-gitops` | [ADR-0014](docs/adr/0014-argocd-gitops.md), [ADR-0016](docs/adr/0016-ci-gitops-deploy-key.md) |
| Desired state per environment: Traefik, Sealed Secrets, Postgres, kube-prometheus-stack, hello-api | [hafen-gitops](https://github.com/AhmedGhliss0/hafen-gitops) | [ADR-0013](docs/adr/0013-postgres-in-cluster.md), [ADR-0015](docs/adr/0015-sealed-secrets.md) |

## What is not built yet

- Logs: Loki is not deployed; only metrics are collected.
- RED metrics in `hello-api`: `/metrics` exposes the default Python and process metrics so far.
- `make` targets ([ADR-0004](docs/adr/0004-make-task-runner.md)): the commands below are still typed by hand.
- `infra/terraform/` ([ADR-0001](docs/adr/0001-monorepo.md)): planned for cloud resources, not started. Nothing in this repository runs on a cloud account.

## Repository layout

| Path | Contents |
|---|---|
| `apps/` | Application code, one uv project per app |
| `deploy/helm/` | Reusable Helm chart (how to deploy a service) |
| `deploy/kind/` | Local cluster configuration |
| `deploy/argocd/` | Argo CD bootstrap values |
| `.github/workflows/` | CI pipelines |
| `docs/adr/` | Architecture decision records |

The desired state per environment (image tags, values) lives in the separate
[hafen-gitops](https://github.com/AhmedGhliss0/hafen-gitops) repository
([ADR-0001](docs/adr/0001-monorepo.md)).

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

The cluster path (kind, Argo CD, then the apps from hafen-gitops) is described
in [ADR-0011](docs/adr/0011-kind-local-cluster.md) and
[ADR-0014](docs/adr/0014-argocd-gitops.md).

## Docs

- [Architecture decisions (ADRs)](docs/adr/)
- [hafen-gitops](https://github.com/AhmedGhliss0/hafen-gitops): desired state, deployed by Argo CD
