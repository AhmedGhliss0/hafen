# 0011. Local Kubernetes with kind, trusting the corporate CA in the nodes

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

Hafen needs a multi-node Kubernetes cluster on a laptop (scope item 5):
1 control-plane and 2 workers, reachable from the browser. kind runs each
node as a Docker container; inside each node, **containerd** pulls images
with the node's own trust store, not Docker Desktop's.

On this laptop a TLS-inspecting corporate proxy re-signs the certificates of
every container registry tested (`registry.k8s.io`, Docker Hub, `ghcr.io`,
`quay.io`). From inside a container all of them fail verification; with the
exported Windows trust store (`.local/corp-ca.pem`, ADR-0007) all of them
pass, and so do hosts the proxy does not inspect (e.g. `github.com`).

Tools: kubectl v1.36.1 ships with Docker Desktop; kind and Helm are missing.

## Alternatives considered

**Making pulls work in the nodes (D4)**
1. **Mount the CA bundle read-only over the node's
   `/etc/ssl/certs/ca-certificates.crt`** (kind `extraMounts`): chosen.
2. Pre-load every image with `kind load docker-image`: every image of
   Traefik, Argo CD and the Prometheus stack by hand, breaks on chart
   upgrades. Not chosen.
3. A local pull-through registry mirror: realistic (like Artifactory or
   Harbor), but one more service that itself needs the CA. Not chosen for now.

**Installing kind and Helm**
1. **winget, pinned versions** (same as uv): chosen.
2. Release binaries in a git-ignored `.local/bin`: exact, but manual PATH and
   updates. Not chosen.

## Decision

We will run a kind cluster named `hafen` with 1 control-plane and 2 workers,
node image `kindest/node:v1.37.0` pinned by digest (the default of kind
v0.33.0). Two committed configs: `deploy/kind/cluster.yaml` (standard) and
`deploy/kind/cluster.corp-ca.yaml` (same plus the CA mount, for machines
behind a TLS-inspecting proxy). Host ports 80/443 map to NodePorts
30080/30443 on `127.0.0.1` only. kind v0.33.0 and Helm v4.3.2 are installed
with winget.

Reason (mine): recommended options accepted: the CA mount keeps the cluster
standard and fixes every pull at once, and winget is how uv is installed.

## Consequences

- The CA mount must exist before the node starts (containerd reads the
  bundle at start), which `extraMounts` guarantees. Run `kind create cluster`
  from the repo root: the `hostPath` is relative.
- Nodes trust exactly what Windows trusts. If a pull fails with `x509` after
  the Windows store changes, re-export the bundle and recreate the cluster.
- Two kind configs must stay in sync (only the `extraMounts` blocks differ).
- `listenAddress: 127.0.0.1`: the ingress is reachable from this laptop only,
  not from the office network.
- kubectl (1.36) is one minor version behind the server (1.37): inside the
  supported skew of ±1. Revisit when Docker Desktop updates kubectl.
- Helm 4 is a new major version; most tutorials still show Helm 3 syntax.
