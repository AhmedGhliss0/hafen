# 0012. Traefik as the ingress controller

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

HTTP traffic from the laptop must reach Services in the kind cluster by host
and path. The original scope named ingress-nginx, but the Kubernetes project
retired ingress-nginx (announced November 2025, best-effort maintenance until
March 2026, no security fixes after that; verify against the Kubernetes blog
when citing this). The scope also asks for a hand-written `Ingress`
manifest, and item 8 provisions a k3s node, which ships Traefik by default.

## Alternatives considered

1. **Traefik** (Helm chart v43.0.0): maintained, serves the classic `Ingress`
   resource and Gateway API, and is the k3s default. Chosen.
2. Gateway API with Envoy Gateway: the official successor to `Ingress`, but
   more CRDs and fewer tutorials, and no classic `Ingress` to write. Not
   chosen now; Traefik can serve Gateway API later.
3. ingress-nginx as in the scope: the most tutorials and still common in
   companies, but no security fixes since March 2026. Not chosen.

## Decision

We will install Traefik with its Helm chart (pinned version) as the cluster's
ingress controller, exposed through NodePorts 30080/30443 that kind maps to
host ports 80/443 (ADR-0011). Applications use standard `Ingress` objects
with `ingressClassName: traefik`.

Reason (mine): it is maintained, supports both `Ingress` and Gateway API,
and matches the k3s default in item 8.

## Consequences

- nginx-specific annotations from tutorials (`nginx.ingress.kubernetes.io/*`)
  do not apply; Traefik uses its own annotations or Middleware CRDs.
- Migrating companies off ingress-nginx is a real-world task; this ADR is the
  short version of that story.
- Revisit if we move to Gateway API (`HTTPRoute`) instead of `Ingress`.
