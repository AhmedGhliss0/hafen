# 0009. CI pipeline for hello-api on GitHub Actions

- **Status:** Proposed
- **Date:** 2026-12-02

## Context

Every change to hello-api must be checked (lint, types, tests), built into an
image, scanned, and published before Argo CD can deploy it (item 6). The repo
is a public monorepo (ADR-0001). CI runs on GitHub-hosted runners, which are
not behind the corporate proxy. The registry is GHCR, reachable with the
built-in `GITHUB_TOKEN`, so there is no stored password.

Four sub-decisions were made together.

## Alternatives considered

**Layout**
1. **One workflow per app with a path filter** (`hello-api.yml`): chosen.
2. One `ci.yml` that always runs everything: every docs edit would rebuild
   and scan the image. Not chosen.
3. A reusable workflow plus thin callers: right for many apps, but extra
   indirection for one. Easy refactor when app #2 arrives.

**Pinning third-party actions**
1. **Full commit SHA + version comment, updated by Dependabot**: chosen.
2. Full SHA, updated by hand: pins go stale silently. Not chosen.
3. Version tags (`@v5`): tags are mutable; whoever controls the action repo
   can change what runs with our token (tj-actions, March 2025). Not chosen.

**Trivy gate**
1. **Fail on CRITICAL and HIGH that have a fix** (`--ignore-unfixed`): chosen.
2. Fail on CRITICAL and HIGH, fixed or not: red builds we cannot fix lead to
   "ignore fatigue". Not chosen.
3. Report only: a gate in name only. Not chosen.

**When to push to GHCR**
1. **Only on push to `main`**; PRs check, build and scan but don't push:
   chosen.
2. Every push on every branch: the registry fills with throwaway images.
   Not chosen.

## Decision

We will run `.github/workflows/hello-api.yml` on pushes and PRs that touch
`apps/hello-api/**`: a `quality` job (ruff, mypy, pytest), then an `image` job
that builds once, scans with Trivy, and pushes
`ghcr.io/<owner>/hello-api:<full git SHA>` only on `main`. Every `uses:` is
pinned to a commit SHA, with Dependabot keeping the pins fresh. A separate
`secrets.yml` runs gitleaks on every push and PR, with no path filter.

Reason (mine, in my own words): _TODO: write one or two sentences, then set
Status to Accepted._

## Consequences

- The image that is pushed is byte-for-byte the image that was scanned (one
  build, `docker push` after the scan).
- The SHA tag is immutable and traceable to a commit. There is no `latest`:
  a moving tag makes "what is running?" and rollbacks ambiguous.
- Workflows default to `permissions: {}`; each job asks only for what it needs
  (`packages: write` only on the image job).
- Trivy and gitleaks run as digest-pinned container images instead of their
  marketplace actions: fewer third-party scripts with access to the token.
  Dependabot does not update image references inside `run:` steps, so those
  two digests are bumped by hand.
- The Dockerfile's optional `corp_ca` secret is simply absent in CI. The
  same Dockerfile builds locally and in CI.
- gitleaks is outside the path filter on purpose: a secret can land in any
  file, not only in the app.
- Revisit the layout when a second app is added (reusable workflow).
