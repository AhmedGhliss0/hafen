# 0015. Sealed Secrets for secrets in git

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

With GitOps everything the cluster runs must be in git, including the Postgres
password, but secrets may never be committed in clear text (public repo). The
scope names Sealed Secrets. The project's old Helm repository URL
(`bitnami-labs.github.io/sealed-secrets`) returns 404, and its chart at tag
v0.41.2 still defaults to controller 0.40.0. `kubeseal` has no winget package.

## Alternatives considered

1. **Sealed Secrets**: encrypt with the cluster's public key; only the
   controller can decrypt. No external service. Chosen (scope).
2. External Secrets Operator + a vault (AWS Secrets Manager, HashiCorp Vault):
   the common production choice, but needs an external secret store.
3. SOPS + age: encrypted files decrypted by Argo CD via a plugin. Not chosen.

**Installing kubeseal**
1. **Pinned v0.41.2 binary in git-ignored `.local/bin`, SHA-256 verified
   against the release checksums**: chosen.
2. Run kubeseal from a container: long commands, cert juggling. Not chosen.

## Decision

We will run the Sealed Secrets controller (v0.41.2, image pinned by digest) in
`kube-system` as `sealed-secrets-controller`, deployed by Argo CD from the
chart in the project's git repo at tag v0.41.2. Secrets are sealed locally
with `kubeseal` and committed as `SealedSecret` objects to hafen-gitops.

Reason (mine): recommended options.

## Consequences

- The sealing key lives only in the cluster. **Recreating the kind cluster
  creates a new key: existing SealedSecrets can't be decrypted** and must be
  resealed (or the key backed up and restored outside git).
- A SealedSecret is bound to its name and namespace (default strict scope).
- The existing hand-made Secret `postgres-auth` is adopted by sealing the
  same value, so Postgres (initialised with that password) keeps working.
- Rotate = reseal a new value and change it in Postgres; the old encrypted
  value stays in git history, but only this cluster's key can open it.
