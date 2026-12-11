# motogp-api-docs Agent Journal — Latest Entries

> Rolling window of the **10 most recent agent modifications**. Always read this file at the start of every session. Full monthly archives live in `.agents/journal/YYYY-MM.md`.

## Active Issues & Known Gotchas

- **`/motogp/v1/results/standings` Retired (`410 Gone`)**: Returns `{"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}` across all seasons.
- **v1 Endpoints With v2 Replacements (Still `200 OK` on v1)**: `/v1/results/session/{id}/classification` → `/v2/results/classifications` and `/v1/results/standings/bmwaward` → `/v2/results/bmw-award`. Watch `scripts/check_api.py` for future `410 Gone` cutovers.
- **Singular vs Plural Quirks**: `GET /v1/results/sessions/{id}` is plural while `/v1/results/session/{id}/classification` is singular; `v2/results/entries` emits singular `rider_api_uuid` while other v2/v1 routes emit plural `riders_api_uuid`.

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
