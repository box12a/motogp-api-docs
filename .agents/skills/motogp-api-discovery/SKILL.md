---
name: motogp-api-discovery
description: >-
  Structured runbook for politely probing, verifying, and documenting endpoints of
  the undocumented MotoGP Pulselive API (v1 & v2) in motogp-api-docs. Use whenever
  investigating API drift, verifying 410 Gone deprecations, discovering new v2 routes,
  or updating OpenAPI 3.1 specs and synthetic JSON examples.
---

# MotoGP Pulselive API Discovery & Documentation Runbook

## 1. Check Existing Documentation First

- Read [`docs/v2-endpoints.md`](../../../docs/v2-endpoints.md), [`docs/v1-endpoints.md`](../../../docs/v1-endpoints.md), [`docs/migration-v1-to-v2.md`](../../../docs/migration-v1-to-v2.md), and [`docs/quirks-and-gotchas.md`](../../../docs/quirks-and-gotchas.md).
- Read [`.agents/journal/LATEST.md`](../../journal/LATEST.md) for recent drift observations.

## 2. Polite Live Verification

1. Only send public, unauthenticated `GET` requests with a clean `User-Agent` and `>= 250ms` delay between requests.
2. Never brute-force or fuzz endpoints; stop immediately on HTTP `429` or any anti-bot/CAPTCHA challenge.
3. Inspect:
   - HTTP status code (`200`, `400` missing param hints, `404` structured `error_type`, `410` deprecation target).
   - `Cache-Control` and `ETag` headers.
   - Exact query parameter names, types (`UUID`, `Integer`, `Boolean`, `String` enum), and optionality.
   - Schema quirks (nullable fields, fractional numbers, singular/plural naming drift, empty map as `[]`).

## 3. Update All Four Documentation Layers

1. **OpenAPI 3.1.0**: Update `openapi/motogp-v2.yaml` and/or `openapi/motogp-v1.yaml`.
2. **Markdown Guides**: Update `docs/v2-endpoints.md`, `docs/v1-endpoints.md`, `docs/migration-v1-to-v2.md`, and `docs/quirks-and-gotchas.md`.
3. **Synthetic Examples**: Add or update compact, anonymized JSON examples under `examples/v2/` or `examples/v1/` (never redistribute bulk real data, JS source code, or copyrighted media/biographies).
4. **Drift Checker**: Add or update the endpoint assertion in `scripts/check_api.py`.

## 4. Validate & Journal

Run all offline validation commands (YAML, JSON, `py_compile`), run `python3 scripts/check_api.py` when network access is approved, log the entry in `.agents/journal/`, commit, and merge `--no-ff` into `main`.
