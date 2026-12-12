# motogp-api-docs Agent Journal — Latest Entries

> Rolling window of the **10 most recent agent modifications**. Always read this file at the start of every session. Full monthly archives live in `.agents/journal/YYYY-MM.md`.

## Active Issues & Known Gotchas

- **Dual Production Hostnames**: `www.motogp.com` now calls `https://api.pulselive.motogp.com/` (while `https://api.motogp.pulselive.com/` remains live as an identical mirror).
- **`/motogp/v1/results/standings` Retired (`410 Gone`)**: Returns `{"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}` across all seasons.
- **`/motogp/v1/results/event/{id}/entry` Blocked (`424 Failed Dependency`)**: Returns `WAF block detected.`; use `/motogp/v2/results/entries`.
- **v1 Endpoints With v2 Replacements (Still `200 OK` on v1)**: `/v1/results/session/{id}/classification` → `/v2/results/classifications` and `/v1/results/standings/bmwaward` → `/v2/results/bmw-award`. Watch `scripts/check_api.py` for future `410 Gone` cutovers.
- **Singular vs Plural & Type Quirks**: `GET /v1/results/sessions/{id}` is plural while `/v1/results/session/{id}/classification` is singular; `v2/results/entries` emits singular `rider_api_uuid` and integer `replacement` (replaced rider racing number); `legacy_id` values: `1`=Moto3, `2`=Moto2, `3`=MotoGP, `5`=250cc, `7`=80cc, `8`=50cc, `9`=350cc, `10`=125cc, `19`=MotoE — while `500cc` emits `legacy_id = 3` on Results vs `-1` (and distinct UUID `5a2a0bae-2060-475e-867d-3b6a34dbe370`) on Broadcast APIs; `sportsdata-gateway` leaderboards split across `/riders/pulse/{podiums,poles,fastest-laps,sprint-wins}` vs `/riders/pulse/statistics/{gp-wins,world-champions}`.
- **Silent No-Op Parameters**: `GET /v1/riders` ignores query params and `Accept-Language`; `v2/results/world-standings` accepts `independent*` types (`independent-rider`, `best-independent-rider`, `independent-team`, `best-independent-team`) and `session` without currently changing the output.

---

## [2026-12#004] Document full 10-class category UUID registry and 500cc Broadcast legacy_id = -1 quirk

- **Timestamp (UTC)**: 2026-12-12T19:03:00Z
- **Agent**: `Antigravity`
- **Branch**: `docs/historical-category-uuids-and-500cc-quirk`
- **Scope**: `docs`
- **Commit**: Linked via `Journal-Ref: 2026-12#004`

### Summary
Added the live-verified 10-class category registry (Results & Broadcast `/v1/categories` / `/v1/teams` UUIDs and `legacy_id`s from 1949–present, confirming `5`=250cc, `10`=125cc, `19`=MotoE, `9`=350cc, `8`=50cc, `7`=80cc) and documented the `500cc` Broadcast `legacy_id = -1` quirk in `docs/quirks-and-gotchas.md`, `docs/v1-endpoints.md`, and `openapi/motogp-v1.yaml`.

### Files Changed
- `[MOD]` `docs/quirks-and-gotchas.md`, `docs/v1-endpoints.md`, `openapi/motogp-v1.yaml`, `.agents/journal/{2026-12.md,LATEST.md}`

### Verification
- `py_compile`, OpenAPI YAML parse, 16 JSON examples parse, 24 polite live GET probes -> PASS

### Known Issues & Follow-ups
- None.

---

## [2026-12#003] Switch repository license from dual MIT/Apache-2.0 to MIT and harden legal scope note

- **Timestamp (UTC)**: 2026-12-11T17:10:00Z
- **Agent**: `Antigravity`
- **Branch**: `chore/switch-license-to-mit`
- **Scope**: `docs`
- **Commit**: Linked via `Journal-Ref: 2026-12#003`

### Summary
Switched repository licensing from dual `MIT OR Apache-2.0` to single `MIT` (`LICENSE`), added an explicit MIT scope clarification in `README.md`, updated OpenAPI 3.1 `info.license` (`identifier: MIT`), and replaced remaining `VAL` sample URLs in `examples/v2/world-standings-*.json` with synthetic `EXP` paths.

### Files Changed
- `[NEW]` `LICENSE` · `[DEL]` `LICENSE-MIT`, `LICENSE-APACHE`
- `[MOD]` `README.md`, `AGENTS.md`, `openapi/{motogp-v1.yaml,motogp-v2.yaml}`, `examples/v2/world-standings-{rider,constructor,team}.json`, `.agents/journal/{2026-12.md,LATEST.md}`

### Verification
- `py_compile`, OpenAPI YAML parse, 16 JSON examples parse -> PASS

### Known Issues & Follow-ups
- None.

---

## [2026-12#002] Complete v1/v2 live API audit, full OpenAPI 3.1 schemas, parameter fixes, and check_api.py schema assertions

- **Timestamp (UTC)**: 2026-12-11T16:55:00Z
- **Agent**: `Antigravity`
- **Branch**: `docs/audit-v1-v2-schemas-and-params`
- **Scope**: `openapi`
- **Commit**: Linked via `Journal-Ref: 2026-12#002`

### Summary
Completed a full live audit of the MotoGP Pulselive v1 and v2 APIs (`robschmitt/MotoGP-API` + public `www.motogp.com` XHR + 136 polite stratified GET probes). Updated `openapi/motogp-v2.yaml`, fully typed `openapi/motogp-v1.yaml` (40 routes / 57 schemas), synchronized Markdown docs and 16 anonymized JSON examples, and upgraded `scripts/check_api.py` with 35 live status + lightweight schema checks.

### Files Changed
- `[MOD]` `openapi/{motogp-v2.yaml,motogp-v1.yaml}`, `README.md`, `docs/{v2-endpoints,v1-endpoints,migration-v1-to-v2,quirks-and-gotchas}.md`, `scripts/check_api.py`
- `[MOD]` `examples/v2/{classifications-race,bmw-award,entries}.json`
- `[NEW]` `examples/v2/{classifications-qualifying,classifications-test}.json`, `examples/v1/{sportsdata-leaderboards,content-riders-photos}.json`
- `[MOD]` `.agents/journal/{2026-12.md,LATEST.md}`

### Verification
- `py_compile`, OpenAPI YAML + `$ref` integrity, 16 JSON examples, `python3 scripts/check_api.py` (35/35 live PASS) -> PASS

### Known Issues & Follow-ups
- Verify live in-race `timing-gateway/live-standing` `rider` row fields during the next active race session (observed off-season as `[]`).

---

## [2026-12#001] Add multi-agent governance setup, simplified trunk-based Git workflow, journal protocol, and GitHub Actions CI

- **Timestamp (UTC)**: 2026-12-11T15:51:49Z
- **Agent**: `Antigravity`
- **Branch**: `chore/agents-setup-and-ci`
- **Scope**: `agents`
- **Commit**: Linked via `Journal-Ref: 2026-12#001`

### Summary
Added full multi-agent setup (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/motogp-api-docs.mdc`, `.agents/rules/`, `.agents/journal/`, `.agents/skills/`) using simplified trunk-based Git Flow (`main` + short-lived branches merged `--no-ff`, no `develop`, human-gated `git push`, Conventional Commits + `Journal-Ref`) and added GitHub Actions CI (`validate.yml` + weekly `drift-check.yml`).

### Files Changed
- `[MOD]` `AGENTS.md`
- `[NEW]` `CLAUDE.md`, `.cursor/rules/motogp-api-docs.mdc`, `.agents/{rules,journal,skills}/**`, `.github/workflows/{validate,drift-check}.yml`

### Verification
- `py_compile`, OpenAPI + GitHub Actions YAML parse, 12 synthetic JSON examples parse -> PASS

### Known Issues & Follow-ups
- None.
