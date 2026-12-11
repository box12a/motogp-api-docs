# MotoGP Pulselive API — `v2` Endpoints Reference

> **Base URLs**: `https://api.pulselive.motogp.com/motogp/v2` *(primary host called by `www.motogp.com`)* · `https://api.motogp.pulselive.com/motogp/v2` *(equivalent production mirror)*
> **Authentication**: None (public read-only `GET` JSON)
> **Default Cache Header**: `Cache-Control: stale-while-revalidate=600, stale-if-error=86400, max-age=30`
> **Last Verified Live**: 2026-12-11

---

## 1. World Standings

`GET /motogp/v2/results/world-standings`

Replaces the deprecated `v1` endpoint `GET /motogp/v1/results/standings` (which now returns `HTTP 410 Gone`). Provides **official FIM Rider, Constructor, and Team championship standings**, with optional filtering by `season` or `event`.

### Query Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `category` | `UUID` | **Yes** | **Results API** category UUID (from `GET /v1/results/categories`). E.g. MotoGP™ = `e8c110ad-64aa-4e8e-8a86-f2f152f6a942`, Moto2™ = `549640b8-fd9c-4245-acfd-60e4bc38b25c`, Moto3™ = `954f7e65-2ef2-4423-b949-4961cc603e45`, MotoE™ = `3bda82ba-0445-440c-9375-cd48d777bd95`. |
| `type` | `string` | **Yes** | Classification type (see table below). |
| `season` | `UUID` | No | Season UUID (from `GET /v1/results/seasons`). When omitted, returns the **latest season that has published standings** (skipping unstarted future seasons like `2027`). |
| `event` | `UUID` | No | Results Event UUID (**verified active filter**). Returns historical championship standings **as of that specific Grand Prix** (e.g., passing Round 1 Thailand returns Round 1 standings). |
| `session` | `UUID` | No | Results Session UUID. Accepted without error, though live probing with a Sprint session UUID (with or without `season`) currently still returns final Race standings *(observed no-op)*. |

### Valid `type` Values (Verified Live)

| `type` Value | Populated Response Key | Notes |
| :--- | :--- | :--- |
| `rider` | `classification.rider[]` | World Championship Riders Standings (wins, podiums, sprint wins/podiums, `last_positions`, `position_change`, `pointsFromFirst`, `pointsFromPrevious`). |
| `constructor` | `classification.constructor[]` | Official FIM Constructors Championship Standings (`ordering`, `constructor`, `points`, `season`, `category`, `session`, `event`). |
| `team` | `classification.team[]` | Official FIM Teams Championship Standings (`ordering`, `team`, `points`, `season`, `category`, `session`, `event`). |
| `independent-rider` | `classification.rider[]` | Accepted (`200 OK`); **currently returns a payload byte-identical to `type=rider`**. |
| `best-independent-rider` | `classification.rider[]` | Accepted (`200 OK`); **currently returns a payload byte-identical to `type=rider`**. |
| `independent-team` | `classification.team[]` | Accepted (`200 OK`); **currently returns a payload byte-identical to `type=team`**. |
| `best-independent-team` | `classification.team[]` | Accepted (`200 OK`); **currently returns a payload byte-identical to `type=team`**. |

> Invalid `type` values (e.g., `rookie`, `rookie-of-the-year`, `best-rookie`, `independent`, `bmw-award`, `all`) return `HTTP 400`:
> ```json
> {"error_type":"world_standing_type_not_found","message":"The selected type: <value> is not valid."}
> ```

### Response Envelope

```json
{
  "classification": {
    "rider": [ ... ],
    "constructor": null,
    "team": null
  },
  "files": {
    "pdf": "https://resources.motogp.com/files/results/2026/VAL/MotoGP/RAC/worldstanding.pdf",
    "xml": "https://resources.motogp.com/files/results/2026/VAL/MotoGP/RAC/worldstanding.XML"
  },
  "official": true
}
```

- Only the key matching the requested `type` (`rider`, `constructor`, or `team`) is populated; the other two are `null`.
- Points (`points`) can be **floating-point numbers** (e.g., `302.5` in Moto2 after red-flagged half-point races).
- `session` on rider rows can be `"RAC2"` (e.g., MotoE double-header seasons such as 2024).
- `files.pdf` can be `null` on older historical seasons (e.g., 1995 `500cc`).
- See synthetic examples: [`world-standings-rider.json`](../examples/v2/world-standings-rider.json), [`world-standings-constructor.json`](../examples/v2/world-standings-constructor.json), [`world-standings-team.json`](../examples/v2/world-standings-team.json).

### Error Responses

| HTTP Status | Example Body | Trigger |
| :---: | :--- | :--- |
| `400` | `{"details":"Required request parameter 'category' for method parameter type UUID is not present"}` | Missing `category` or `type` |
| `400` | `{"error_type":"world_standing_type_not_found","message":"The selected type: ... is not valid."}` | Unknown `type` value |
| `404` | `{"error_type":"session_not_found","message":"Session with world standing not found."}` | Season/category has no raced sessions yet (e.g., `2027`) |

---

## 2. Session Classifications

`GET /motogp/v2/results/classifications`

Query-parameter replacement for `GET /motogp/v1/results/session/{sessionUuid}/classification`.

### Query Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `session` | `UUID` | **Yes** | Results Session UUID (from `GET /v1/results/sessions`). |
| `seasonYear` | `integer` | No | Championship year (e.g., `2026`). Accepted as an optional no-op (omitting it returns an identical payload). |
| `test` | `boolean` | No | Sent by `www.motogp.com` (`true` for official pre/post-season tests, `false` for Grand Prix sessions); live probing returns identical data when omitted or toggled. |

### Response Envelope & Polymorphic Row Shapes

Top-level JSON keys: **`classification`**, **`official`** (`boolean`), **`files`** (PDF URL map), **`session`** (`{ id, type, number, date, status }`), and **`records`** (`SessionRecord[]`, omitted on official `TEST` sessions). *(Note: unlike `v1`, there is **no** top-level `file` field.)*

Classification rows vary by session type:

| Session Type | Unique Row Fields | `gap` Object Keys | `status` Field |
| :--- | :--- | :--- | :---: |
| **Race / Sprint** (`RAC`, `SPR`) | `average_speed`, `time`, `points`, `total_laps` | `{ "first", "lap" }` | Present (`INSTND`, `OUTSTND`, `NOTFINISHFIRST`) |
| **Practice / Qualifying / Warm-Up** (`FP1`, `FP2`, `PR`, `Q1`, `Q2`, `WUP`) | `best_lap` (`{ "number", "time" }`), `top_speed`, `total_laps` | `{ "first", "prev" }` | Present (`INSTND`, etc.) |
| **Official Test** (`TEST`) | `fastest_lap`, **`laps`** *(lap number of fastest lap)*, `total_laps` | `{ "first", "prev" }` | **Omitted** |

### Key Schema Details vs `v1`

- `team` object is flattened to a string field **`team_name`** (`"Example Factory Team"`).
- `constructor` is promoted to a top-level object on each classification entry (`{"id", "name", "legacy_id"}`).
- `records[]` items use camelCase keys (`bestLap`, `isNewRecord`) and emit **`speed` as a string** (e.g. `"160.1"`), not a number.
- Missing required parameters return `HTTP 400`: `{"error_type":"missing_parameters","message":"Missing parameters exception"}`.
- Synthetic examples: [`classifications-race.json`](../examples/v2/classifications-race.json), [`classifications-qualifying.json`](../examples/v2/classifications-qualifying.json), [`classifications-test.json`](../examples/v2/classifications-test.json).

---

## 3. BMW M Award

`GET /motogp/v2/results/bmw-award`

Replacement for `GET /motogp/v1/results/standings/bmwaward`. Returns MotoGP™ qualifying standings for the BMW M Award directly by **integer season year** (no season UUID lookup required).

### Query Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `season_year` | `integer` | **Yes** | Championship season year (e.g., `2026`, `2025`). |

### Response Envelope & Key Fields

Returns `{ "classification": [ ... ], "file": "https://.../BMW_Award.pdf" }`, where each entry contains:
- `id`, `position`, `points`, `countryShortName` (3-letter IOC code, e.g. `"ESP"` / `"SPA"`)
- `rider`: `{ id, full_name, country, legacy_id, riders_id, number, riders_api_uuid }`
- `constructor`: `{ id, name, legacy_id }`
- `team_name`: string
- `event`: latest counted Grand Prix metadata (`id`, `name`, `sponsored_name`, `short_name`, `test`, `season`, `circuit`, `country`)

### Error Responses

| HTTP Status | Example Body | Trigger |
| :---: | :--- | :--- |
| `400` | `{"details":"Required request parameter 'season_year' for method parameter type Integer is not present"}` | Missing `season_year` |
| `404` | `{"error_type":"event_not_found","message":"Event  not found."}` | Season year has no qualifying events counted yet (e.g., `2027`) |

- Synthetic example: [`bmw-award.json`](../examples/v2/bmw-award.json).

---

## 4. Event Entries

`GET /motogp/v2/results/entries`

Replaces the legacy `v1` entry list route (`/v1/results/event/{id}/entry`, now blocked with `HTTP 424`). Returns the official entry list for a given Grand Prix and championship category, including wildcard, replacement, rookie, and independent rider metadata.

### Query Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `eventId` | `UUID` | **Yes** | Results Event UUID (from `GET /v1/results/events`). |
| `categoryId` | `UUID` | **Yes** | Results Category UUID (from `GET /v1/results/categories`). |

### Response Envelope & Key Fields

Returns `{ "entry": [ ... ], "file": "https://.../Entry.pdf" }`, where each item contains:
- `id` (UUID), `number` (entry list index)
- `rider`: `{ id, full_name, country, legacy_id, riders_id, number, rider_api_uuid }` *(note singular **`rider_api_uuid`**!)*
- `team_name` (string), `constructor` (`{ id, name, legacy_id }`)
- Flags & metadata:
  - `wildcard`: `boolean | null`
  - `replacement`: **`integer | null`** *(racing number of the replaced rider, e.g., `63`, `12`, `7` — NOT a boolean or string!)*
  - `replaced`: `boolean | null`
  - `rookieOfTheYear`: `boolean | null`
  - `independentTeamRider`: `boolean | null`

- Synthetic example: [`entries.json`](../examples/v2/entries.json).
