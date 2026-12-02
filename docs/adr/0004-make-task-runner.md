# 0004. GNU make as the task runner (`make up`)

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

Hafen needs one entry point that brings the whole platform up from scratch
(`make up`) and runs common tasks (test, lint, cluster create). Development
happens on Windows; CI runs on Linux GitHub runners. `make` is not installed
on the Windows laptop. The choice was delegated to Claude.

## Alternatives considered

1. **GNU make**: preinstalled on Linux CI runners, the most recognised
   convention in platform repos. Needs installing on Windows; Makefile syntax
   is strict (tabs).
2. **just / Task**: friendlier syntax and good Windows support. Must be
   installed on every machine, including CI. Not chosen.
3. **PowerShell script**: nothing to install on Windows, but does not run on
   Linux CI runners. Not chosen.

## Decision

We will use GNU make with a root `Makefile`, running recipes with bash
(Git Bash on Windows) so the same targets work locally and in CI.

## Consequences

- make must be installed on the Windows laptop when the first target is
  needed.
- Recipes must be POSIX shell, not PowerShell.
- CI can call the same `make` targets as the laptop, so local and CI
  behaviour stay identical.
