# 0016. CI writes image tags to hafen-gitops with a deploy key

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

After pushing `hello-api:<sha>` (ADR-0009), CI must commit the new tag to
`hafen-gitops/envs/dev/hello-api/values.yaml`. The workflow's `GITHUB_TOKEN`
is issued for the `hafen` repo only and can't push to another repo.

## Alternatives considered

1. **Deploy key**: an SSH key pair; public key on hafen-gitops with write
   access, private key as the `GITOPS_DEPLOY_KEY` secret in hafen. Scoped to
   one repo, not tied to a person. Chosen.
2. GitHub App with short-lived tokens: what organisations standardise on;
   more setup (app, private key, installation). Not chosen now.
3. Fine-grained personal access token: acts as me, expires and then CI breaks.
   Not chosen.

## Decision

We will add a job `bump-gitops` to `hello-api.yml`, running only after a
successful push on `main`: check out hafen-gitops with the deploy key, set
`image.tag` to the commit SHA with `yq`, commit as `github-actions[bot]`, push.

Reason (mine): recommended: scoped to one repo, no expiry to babysit.

## Consequences

- The private key is long-lived: rotate it manually (new key pair, update
  both sides) at least yearly or when someone with access leaves.
- Anyone who can change workflows on hafen's `main` can write to hafen-gitops:
  protect `main` (rulesets) once working through PRs.
- Two quick pushes can race on the gitops repo; the job rebases and retries.
- Revisit with a GitHub App when more repos or people are involved.
