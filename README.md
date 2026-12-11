# MotoGP Pulselive API — Unofficial Documentation (v1 & v2)

> **Unofficial, community-maintained reference** for the public read-only JSON API powering `www.motogp.com` (`https://api.pulselive.motogp.com/` and mirror `https://api.motogp.pulselive.com/`).
>
> **Status**: Verified live on **2026-12-11** directly against production responses and public `www.motogp.com` XHR requests.

[![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1.0-6BA539?logo=openapiinitiative&logoColor=white)](openapi/motogp-v2.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Legal Notice, Disclaimer & API Politeness

This repository is an **independent, unofficial, non-commercial** technical interoperability reference and is **not affiliated with, endorsed by, sponsored by, or connected to Dorna Sports, S.L., MotoGP™, or Pulselive**.

- **Trademarks**: `MotoGP™` and all related championship, team, and event names are trademarks of their respective owners and are used here strictly for descriptive/interoperability identification. No official logos, images, or proprietary frontend JavaScript code are redistributed in this repository.
- **Public Read-Only Interfaces**: All documented routes are publicly accessible, unauthenticated `GET` JSON interfaces. No authentication, paywall, DRM, or access control is bypassed.
- **Schema-Faithful Synthetic Examples**: All JSON files under [`examples/`](examples/) are anonymized, synthetic schema illustrations (not redistributed race databases or copyrighted media/biographies).
- **API Politeness**: Cache historical seasons/results locally, respect `Cache-Control` headers (`max-age=30` on Results/Broadcast, `max-age=5` on Live Timing), use a descriptive `User-Agent`, and never hammer, scrape aggressively, or fuzz endpoints.
- **Takedown / Removal**: If you represent Dorna Sports, S.L. or Pulselive and have concerns about any material in this repository, please open an issue or contact the maintainer for prompt review and removal.

---

## Base URLs

`www.motogp.com` sends all production API requests to **`https://api.pulselive.motogp.com/`**; **`https://api.motogp.pulselive.com/`** remains live as an equivalent production mirror with identical responses and cache headers.

| Version | Primary Base URL | Mirror Base URL | Scope |
| :--- | :--- | :--- | :--- |
| **v2** *(active migration)* | `https://api.pulselive.motogp.com/motogp/v2` | `https://api.motogp.pulselive.com/motogp/v2` | World Standings (`rider`, `constructor`, `team`), Session Classifications, BMW M Award, Event Entries |
| **v1** *(active except `results/standings`)* | `https://api.pulselive.motogp.com/motogp/v1` | `https://api.motogp.pulselive.com/motogp/v1` | Seasons, Categories, Events, Sessions, Grid, Circuit Records, Broadcast Calendar/Riders/Teams, Content Photos, Timing Gateway, Sportsdata Gateway |

---

## Quick Overview — What Changed in `v2`?

Pulselive is actively migrating core Results endpoints from `/motogp/v1/results/...` to `/motogp/v2/results/...`. Notably, **`GET /motogp/v1/results/standings` now returns HTTP `410 Gone`** for all seasons with:

```json
{"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}
```

| v1 Endpoint | v1 Live Status | v2 Replacement | Key Improvements |
| :--- | :---: | :--- | :--- |
| `GET /v1/results/standings` | **`410 Gone`** | [`GET /v2/results/world-standings`](docs/v2-endpoints.md#1-world-standings) | Native **Riders**, **Constructors**, and **Teams** standings (`type=rider\|constructor\|team`), optional `season` / `event` snapshot filters |
| `GET /v1/results/session/{id}/classification` | `200 OK` *(legacy)* | [`GET /v2/results/classifications`](docs/v2-endpoints.md#2-session-classifications) | Query-based (`?session=...&test=...`), top-level `official` + `session` + `files` map, flat `team_name` & top-level `constructor` |
| `GET /v1/results/standings/bmwaward` | `200 OK` *(legacy)* | [`GET /v2/results/bmw-award`](docs/v2-endpoints.md#3-bmw-m-award) | Takes integer `season_year=2026` directly (no season UUID lookup required) |
| `GET /v1/results/event/{id}/entry` | **`424 Blocked`** | [`GET /v2/results/entries`](docs/v2-endpoints.md#4-event-entries) | Official per-event entry list (`entry[]` + `file` PDF) with `wildcard`, `replacement` (int), `replaced`, `rookieOfTheYear`, `independentTeamRider` |

---

## Repository Contents

| Path | Description |
| :--- | :--- |
| [`docs/v2-endpoints.md`](docs/v2-endpoints.md) | Complete reference for all live `/motogp/v2/...` endpoints, query parameters, enum values, and error responses |
| [`docs/v1-endpoints.md`](docs/v1-endpoints.md) | Complete reference for all `/motogp/v1/...` families (Results, Broadcast, Content, Timing Gateway, Sportsdata Gateway) |
| [`docs/migration-v1-to-v2.md`](docs/migration-v1-to-v2.md) | Step-by-step migration guide (`v1` → `v2`) including query parameter renames and JSON schema diffs |
| [`docs/quirks-and-gotchas.md`](docs/quirks-and-gotchas.md) | Verified upstream quirks (distinct category UUIDs & MotoE `legacy_id=19`, reverse UUID bridges, `rider_api_uuid`, integer `replacement`, `lenght` typo, `+00:00` local time trap, silent no-ops, `410`/`424`/`404`/`400` error shapes) |
| [`openapi/motogp-v2.yaml`](openapi/motogp-v2.yaml) | Fully typed **OpenAPI 3.1.0** specification for `/motogp/v2` |
| [`openapi/motogp-v1.yaml`](openapi/motogp-v1.yaml) | Fully typed **OpenAPI 3.1.0** specification for `/motogp/v1` (40 verified routes + full component schemas) |
| [`examples/`](examples/) | Anonymized, schema-faithful JSON response examples matching live `v2` and `v1` payloads |
| [`scripts/check_api.py`](scripts/check_api.py) | Zero-dependency Python 3 polite drift-check, schema-assertion & v1-deprecation detector |

---

## Quick Start (`curl`)

```bash
# 1. Fetch MotoGP 2026 World Standings (Riders, Constructors, or Teams)
CAT="e8c110ad-64aa-4e8e-8a86-f2f152f6a942"     # MotoGP (Results API UUID)
SEASON="e88b4e43-2209-47aa-8e83-0e0b1cedde6e"  # 2026

curl -sS "https://api.pulselive.motogp.com/motogp/v2/results/world-standings?category=${CAT}&season=${SEASON}&type=rider" | jq '.classification.rider[:3]'
curl -sS "https://api.pulselive.motogp.com/motogp/v2/results/world-standings?category=${CAT}&season=${SEASON}&type=constructor" | jq '.classification.constructor'
curl -sS "https://api.pulselive.motogp.com/motogp/v2/results/world-standings?category=${CAT}&season=${SEASON}&type=team" | jq '.classification.team[:5]'

# 2. Fetch BMW M Award 2026 (no season UUID needed in v2!)
curl -sS "https://api.pulselive.motogp.com/motogp/v2/results/bmw-award?season_year=2026" | jq '.classification[:3]'

# 3. Run the polite live drift-check & lightweight schema verifier
python3 scripts/check_api.py
```

---

## Verification & Drift Detection

Run the included zero-dependency Python script periodically to confirm documented endpoints still respond with expected HTTP status codes and top-level JSON structure, and catch newly deprecated `v1` (`410 Gone`) routes:

```bash
python3 scripts/check_api.py
# Or output machine-readable JSON for CI:
python3 scripts/check_api.py --json
```

---

## Prior Art & Community Credits

- [`robschmitt/MotoGP-API`](https://github.com/robschmitt/MotoGP-API) — pioneering community documentation of the MotoGP Pulselive `v1` Results & Broadcast APIs (including community issue reports `#5` on local-time `+00:00` session dates and `#6` on `isFinished=false` / `CURRENT` events).
- All `v2` endpoints, `content/riders/photos`, `timing-gateway`, `sportsdata-gateway`, full OpenAPI 3.1.0 specifications, and live drift checks in this repository were independently verified and authored from live HTTP observations.

---

## License

Licensed under the [MIT License](LICENSE).

> The MIT License applies solely to this repository's original documentation, OpenAPI specifications, synthetic examples, and utility scripts — it grants no rights over any MotoGP™, Dorna Sports, S.L., or Pulselive APIs, data, media, or trademarks.
