# 0013. Postgres in the cluster as a plain StatefulSet

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

hello-api is only Ready when Postgres answers (`/readyz`). The kind cluster
needs a database. This is a local learning platform: one instance, small
data, recreated often. Item 6 adds Sealed Secrets for the password.

## Alternatives considered

1. **Hand-written StatefulSet + headless Service**, same `postgres:18.7`
   image as compose: chosen. Every line is visible and explainable.
2. An operator (CloudNativePG): backups, failover, replicas; what serious
   in-cluster Postgres uses. More CRDs to learn first. Not chosen now.
3. A third-party Helm chart: fast, but hides the details, and the most
   popular one (Bitnami) changed its image distribution in 2025. Not chosen.
4. Reuse the compose Postgres outside the cluster: couples the cluster to
   Docker Compose. Not chosen.

## Decision

We will run one Postgres pod as a StatefulSet in namespace `hafen` with a
1 GiB PersistentVolumeClaim, running as non-root (UID 999) under the
`restricted` Pod Security Standard. The password lives only in the Secret
`postgres-auth`, created from the command line.

Reason: fastest path that stays explainable (decided by Claude, user asked
to move fast).

## Consequences

- No backups, no failover: deleting the PVC or the cluster loses the data.
  Acceptable for a demo app; not for production (use a managed database like
  RDS/Cloud SQL, or an operator).
- The Secret is created by hand until Sealed Secrets (item 6).
- Revisit with CloudNativePG if the platform needs real data.
