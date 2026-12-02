# 0010. Public GitHub repository under the MIT license

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

CI (ADR-0009) needs the code on GitHub. Hafen is a portfolio project for
DevOps/platform job applications, so recruiters and interviewers should be
able to read it. A public repo without a license means "all rights reserved":
people may look at it but may not legally reuse it.

## Alternatives considered

1. **MIT**: short, permissive, reuse with attribution, no warranty. The most
   common license on GitHub.
2. Apache-2.0: permissive plus an explicit patent grant (used by Kubernetes,
   Argo CD, Helm). Longer, with NOTICE-file conventions; more than a learning
   repo needs. Not chosen.
3. No license: looks unfinished, and some engineers won't read unlicensed
   code. Not chosen.

## Decision

We will publish `hafen` as a **public** repository on my personal GitHub
account under the **MIT** license. It is created empty (no README, .gitignore
or license from GitHub) so that the local history is pushed as it is.

Reason (mine): recommended option accepted; I want people to read and reuse it.

## Consequences

- Everything committed is world-readable, forever (forks and caches). No
  secrets, CA bundles or employer names (`.gitignore`, gitleaks in CI, GitHub
  push protection).
- Commits use my GitHub `noreply` email, not a personal address.
- Public repos get free Actions minutes and free GHCR storage.
- `hafen-gitops` (ADR-0001) will follow the same rules when it is created.
