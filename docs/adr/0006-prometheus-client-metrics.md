# 0006. prometheus-client for application metrics

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

hello-api must expose `/metrics` for Prometheus to scrape, and item 7 adds
RED metrics (rate, errors, duration) and an SLO. The goal is to be able to
explain every metric in an interview.

## Alternatives considered

1. **prometheus-client**: the official Prometheus Python client. Metrics are
   written by hand.
2. **prometheus-fastapi-instrumentator**: automatic RED metrics in two lines,
   built on prometheus-client. Hides how the metrics are built. Not chosen.
3. **OpenTelemetry**: vendor-neutral standard for metrics, traces and logs,
   and the industry direction. Much more setup and concepts. Not chosen now;
   a possible later upgrade.

## Decision

We will expose metrics with `prometheus-client` on a plain `GET /metrics`
route, and write the RED metrics ourselves in item 7.

## Consequences

- A route returning `generate_latest()` avoids the `/metrics` → `/metrics/`
  redirect that mounting the client's ASGI app causes.
- Today only default Python/GC metrics are exposed; RED metrics are manual
  work in item 7.
- Moving to OpenTelemetry later means replacing the instrumentation, not the
  Prometheus/Grafana side.
