# MotoGP Pulselive API — Unofficial Documentation (v1 & v2)

> **Unofficial, community-maintained reference** for the public read-only JSON API powering `www.motogp.com` (`https://api.motogp.pulselive.com/`).
>
> **Status**: Verified live on **2026-12-11** directly against production responses and the official web client bundle.

[![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1.0-6BA539?logo=openapiinitiative&logoColor=white)](openapi/motogp-v2.yaml)
[![License: MIT OR Apache-2.0](https://img.shields.io/badge/License-MIT%20OR%20Apache--2.0-blue.svg)](LICENSE-MIT)

---

## Disclaimer & API Politeness

This repository is an **independent, unofficial** documentation project and is **not affiliated with, endorsed by, or connected to Dorna Sports, S.L., MotoGP™, or Pulselive**.

- All documented endpoints are **public, read-only `GET` JSON routes** requiring no authentication.
- **Be polite**: cache historical seasons/results locally, respect `Cache-Control` headers (`max-age=30` on Results/Broadcast, `max-age=5` on Live Timing), use a descriptive `User-Agent`, and never hammer or fuzz endpoints.

---

## Base URLs

| Version | Base URL | Scope |
| :--- | :--- | :--- |
| **v2** *(active migration)* | `https://api.motogp.pulselive.com/motogp/v2` | World Standings (`rider`, `constructor`, `team`), Session Classifications, BMW M Award, Event Entries |
| **v1** *(still active except `results/standings`)* | `https://api.motogp.pulselive.com/motogp/v1` | Seasons, Categories, Events, Sessions, Grid, Circuit Records, Broadcast Calendar/Riders/Teams, Timing Gateway, Sportsdata Gateway |

---

## Quick Overview — What Changed in `v2`?

Pulselive is actively migrating core Results endpoints from `/motogp/v1/results/...` to `/motogp/v2/results/...`. Notably, **`GET /motogp/v1/results/standings` now returns HTTP `410 Gone`** for all seasons with:

```json
{"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}
```

| v1 Endpoint | v1 Live Status | v2 Replacement | Key Improvements |
| :--- | :---: | :--- | :--- |
| `GET /v1/results/standings` | **`410 Gone`** | [`GET /v2/results/world-standings`](docs/v2-endpoints.md#1-world-standings) | Native **Riders**, **Constructors**, and **Teams** standings (`type=rider\|constructor\|team`), optional `season` / `event` / `session` snapshot filters |
| `GET /v1/results/session/{id}/classification` | `200 OK` *(legacy)* | [`GET /v2/results/classifications`](docs/v2-endpoints.md#2-session-classifications) | Query-based (`?session=...&seasonYear=...&test=...`), flat `team_name` & top-level `constructor` |
| `GET /v1/results/standings/bmwaward` | `200 OK` *(legacy)* | [`GET /v2/results/bmw-award`](docs/v2-endpoints.md#3-bmw-m-award) | Takes integer `season_year=2026` directly (no season UUID lookup required) |
| *(none in v1 — returned `400`)* | — | [`GET /v2/results/entries`](docs/v2-endpoints.md#4-event-entries) | Official per-event entry list with `wildcard`, `replacement`, `rookieOfTheYear`, `independentTeamRider` flags |

---

## Repository Contents

| Path | Description |
| :--- | :--- |
| [`docs/v2-endpoints.md`](docs/v2-endpoints.md) | Complete reference for all live `/motogp/v2/...` endpoints, query parameters, enum values, and error responses |
| [`docs/v1-endpoints.md`](docs/v1-endpoints.md) | Complete reference for all `/motogp/v1/...` families (Results, Broadcast, Sessions, Timing Gateway, Sportsdata Gateway) |
| [`docs/migration-v1-to-v2.md`](docs/migration-v1-to-v2.md) | Step-by-step migration guide (`v1` → `v2`) including query parameter renames and JSON schema diffs |
| [`docs/quirks-and-gotchas.md`](docs/quirks-and-gotchas.md) | Verified upstream quirks (distinct category UUIDs, `rider_api_uuid` vs `riders_api_uuid`, `lenght` typo, `+00:00` local time trap, `410`/`404`/`400` error shapes) |
| [`openapi/motogp-v2.yaml`](openapi/motogp-v2.yaml) | Machine-readable **OpenAPI 3.1.0** specification for `/motogp/v2` |
| [`openapi/motogp-v1.yaml`](openapi/motogp-v1.yaml) | Machine-readable **OpenAPI 3.1.0** specification for `/motogp/v1` |
| [`examples/`](examples/) | Real, trimmed JSON response payloads captured live from `v2` and `v1` |
| [`scripts/check_api.py`](scripts/check_api.py) | Zero-dependency Python 3 polite drift-check & v1-deprecation detector |

---

## Quick Start (`curl`)

```bash
# 1. Fetch MotoGP 2026 World Standings (Riders, Constructors, or Teams)
CAT="e8c110ad-64aa-4e8e-8a86-f2f152f6a942"     # MotoGP (Results API UUID)
SEASON="e88b4e43-2209-47aa-8e83-0e0b1cedde6e"  # 2026

curl -sS "https://api.motogp.pulselive.com/motogp/v2/results/world-standings?category=${CAT}&season=${SEASON}&type=rider" | jq '.classification.rider[:3]'
curl -sS "https://api.motogp.pulselive.com/motogp/v2/results/world-standings?category=${CAT}&season=${SEASON}&type=constructor" | jq '.classification.constructor'
curl -sS "https://api.motogp.pulselive.com/motogp/v2/results/world-standings?category=${CAT}&season=${SEASON}&type=team" | jq '.classification.team[:5]'

# 2. Fetch BMW M Award 2026 (no season UUID needed in v2!)
curl -sS "https://api.motogp.pulselive.com/motogp/v2/results/bmw-award?season_year=2026" | jq '.classification[:3]'

# 3. Run the polite live drift-check script
python3 scripts/check_api.py
```

---

## Verification & Drift Detection

Run the included zero-dependency Python script periodically to confirm documented endpoints still respond cleanly and catch newly deprecated `v1` (`410 Gone`) routes:

```bash
python3 scripts/check_api.py
# Or output machine-readable JSON for CI:
python3 scripts/check_api.py --json
```

---

## License

Dual-licensed under either of:

- [MIT License](LICENSE-MIT)
- [Apache License, Version 2.0](LICENSE-APACHE)

at your option.
