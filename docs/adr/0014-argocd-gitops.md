# 0014. Argo CD with app-of-apps in the hafen-gitops repo

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

Until now components were installed by hand (`helm install`, `kubectl
apply`). ADR-0001 keeps the desired state in a separate `hafen-gitops` repo;
the reusable chart stays in `hafen` (`deploy/helm/service`). Inside the
cluster, Argo CD's repo-server downloads Helm charts from hosts the corporate
proxy re-signs (`*.github.io`, `ghcr.io`); `github.com` itself is not
inspected.

## Alternatives considered

**Structure**
1. **App-of-apps**: one root Application syncs `apps/`, one Application per
   component: chosen. One `kubectl apply` bootstraps everything.
2. ApplicationSet generating apps from folders: powerful for many
   environments/clusters, more abstraction than one dev cluster needs. Not
   chosen.

**Repo-server and the proxy**
1. **Overlay values** (`deploy/argocd/values.corp-ca.yaml`) mounting a Secret
   `corp-ca` (created from `.local/`) and setting `SSL_CERT_FILE`: chosen.
   Same pattern as the kind configs.
2. Vendor every third-party chart into hafen-gitops: no CA needed, but big
   commits and manual updates. Not chosen.
3. Argo CD's per-host `argocd-tls-certs-cm`: every chart host must be listed.
   Not chosen.

## Decision

We will install Argo CD (chart argo-cd 10.20.4, Argo CD v3.6.4) once with Helm
from `hafen/deploy/argocd/`, then apply `hafen-gitops/bootstrap/root.yaml`.
The root app syncs `apps/`: `traefik`, `sealed-secrets`, `postgres`,
`hello-api`, all with automated sync, prune and selfHeal. hello-api is a
multi-source Application: chart from `hafen`, values from `hafen-gitops`.

Reason (mine): recommended options; the CA overlay matches what we already do
for kind and compose.

## Consequences

- No more `helm install`/`kubectl apply` for components: changes go through
  git. Manual cluster edits are reverted by selfHeal.
- Traefik and hello-api were installed by Helm before; Argo CD adopts the
  existing objects. Their Helm release records must be removed with
  `kubectl delete secret -l owner=helm,name=<release>`, NOT `helm uninstall`
  (which would delete the objects Argo CD now manages).
- Argo CD itself is not managed by Argo CD (bootstrap problem). Could be added
  later as a self-managed app.
- `hello-api` follows the chart on `hafen` `main`: a chart change reaches dev
  without a version bump. Revisit (publish the chart as an OCI artifact with a
  version) when there is more than one environment.
- Login is the local `admin` user (Dex disabled); production would use SSO.
- Git is polled every ~60 s; production would add a webhook.
