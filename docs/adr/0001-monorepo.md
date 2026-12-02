# 0001. Monorepo for code and infra, separate GitOps repository

- **Status:** Proposed
- **Date:** 2026-12-01

## Context

Hafen is a learning project for DevOps/cloud and AI engineering, built by one
person. Its goal is to automate building and deploying applications. It has
several parts that change at different speeds:

- `apps/`: application code (starting with `hello-api`), changes often
- `.github/workflows/`: CI that tests, builds and pushes images
- `infra/terraform/`: the cluster and cloud resources, changes rarely
- `deploy/helm/`: Helm charts (how to deploy an app)
- `gitops/`: desired state per environment (which image tag runs where),
  changes on every release and is watched by Argo CD

We need to decide how these parts are split across git repositories.

## Alternatives considered

1. **Polyrepo**: one repo per app, plus separate infra and gitops repos.
   Clean boundaries and permissions, but many repos to wire together
   (cross-repo CI tokens, versioning) for a single learner.
2. **Monorepo, everything included**: one repo for apps, infra, charts and
   gitops. One place to look; CI must use path filters, and CI commits to
   `gitops/` can retrigger CI in the same repo.
3. **Monorepo + separate gitops repo**: the common industry setup. Clean
   deploy history and permissions, but two repos and a cross-repo token
   from day one.

## Decision

We will keep application code, CI workflows, Terraform and Helm charts in this repo, and keep the per-environment desired state (image tags, values) in a separate repository, `hafen-gitops`, watched by Argo CD.

## Consequences

- CI must use path filters so that changing one app doesn't rebuild every app or touch Terraform.
- CI's tag-bump commits land in `hafen-gitops`, so they cannot retrigger this repo's CI, and deploy history stays separate from code history.
- CI in this repo has to push tag commits to `hafen-gitops`, so we will need to manage credentials with write access to another repo.
- Argo CD must combine the chart from this repo with values from `hafen-gitops`.
- Revisit (possibly polyrepo) if CI takes longer than 10 minutes despite path filters, or if infra gets a different owner than the apps.
- The `gitops/` folder in this repo will be removed; desired state lives only in `hafen-gitops`.