# MotoGP Pulselive API — `v2` Endpoints Reference

> **Base URL**: `https://api.motogp.pulselive.com/motogp/v2`
> **Authentication**: None (public read-only `GET` JSON)
> **Default Cache Header**: `Cache-Control: stale-while-revalidate=600, stale-if-error=86400, max-age=30`
> **Last Verified Live**: 2026-12-11

---

## 1. World Standings

`GET /motogp/v2/results/world-standings`

Replaces the deprecated `v1` endpoint `GET /motogp/v1/results/standings` (which now returns `HTTP 410 Gone`). Provides **official FIM Rider, Constructor, and Team championship standings**, with optional point-in-time filtering by `season`, `event`, or `session`.

### Query Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `category` | `UUID` | **Yes** | **Results API** category UUID (from `GET /v1/results/categories`). E.g. MotoGP™ = `e8c110ad-64aa-4e8e-8a86-f2f152f6a942`, Moto2™ = `549640b8-fd9c-4245-acfd-60e4bc38b25c`, Moto3™ = `954f7e65-2ef2-4423-b949-4961cc603e45`. |
| `type` | `string` | **Yes** | Classification type (see table below). |
| `season` | `UUID` | No | Season UUID (from `GET /v1/results/seasons`). When omitted, returns the **latest season that has published standings** (skipping unstarted future seasons like `2027`). |
| `event` | `UUID` | No | Results Event UUID. Returns historical championship standings **as of that specific Grand Prix** (e.g., passing Round 1 Thailand returns Round 1 standings). |
| `session` | `UUID` | No | Results Session UUID. Returns standings snapshot as of that specific session. |

### Valid `type` Values (Verified Live)

| `type` Value | Populated Response Key | Notes |
| :--- | :--- | :--- |
| `rider` | `classification.rider[]` | World Championship Riders Standings (wins, podiums, sprint wins/podiums, `last_positions`, `position_change`, `pointsFromFirst`, `pointsFromPrevious`). |
| `constructor` | `classification.constructor[]` | Official FIM Constructors Championship Standings (e.g., Aprilia 635 pts, Ducati 614 pts in 2026). |
| `team` | `classification.team[]` | Official FIM Teams Championship Standings (e.g., Aprilia Racing 835 pts, Ducati Lenovo Team 639 pts in 2026). |
| `independent-rider` | `classification.rider[]` | Accepted (`200 OK`); returns rider standings shape. |
| `independent-team` | `classification.team[]` | Accepted (`200 OK`); returns team standings shape. |
| `best-independent-rider` | `classification.rider[]` | Accepted (`200 OK`); returns rider standings shape. |

> Invalid `type` values (e.g., `rookie`, `bmw`, `all`, `riders`) return `HTTP 400`:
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
- Points (`points`) can be **floating-point numbers** (e.g. `302.5` or `518.5` in Moto2 half-point races).
- See real examples: [`world-standings-rider.json`](../examples/v2/world-standings-rider.json), [`world-standings-constructor.json`](../examples/v2/world-standings-constructor.json), [`world-standings-team.json`](../examples/v2/world-standings-team.json).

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
| `seasonYear` | `integer` | No | Championship year (e.g., `2026`). Used by the official web client alongside `session`. |
| `test` | `boolean` | No | Set to `true` for official pre/post-season tests, `false` for Grand Prix sessions. |

### Key Schema Differences vs `v1`

- `team` object is flattened to a string field **`team_name`** (`"SuperFile Trackhouse MotoGP Team"`).
- `constructor` is promoted to a top-level object on each classification entry (`{"id", "name", "legacy_id"}`).
- Preserves `classification[]`, `file` (PDF), `files` (PDF map), `records[]`, `average_speed` (races), `top_speed` / `best_lap` (practice/qualifying), `gap`, `total_laps`, `time`, `points`, and `status` (`INSTND`, `OUTSTND`, `NOTFINISHFIRST`, etc.).
- Missing required parameters return `HTTP 400`: `{"error_type":"missing_parameters","message":"Missing parameters exception"}`.
- Real example: [`classifications-race.json`](../examples/v2/classifications-race.json).

---

## 3. BMW M Award

`GET /motogp/v2/results/bmw-award`

Replacement for `GET /motogp/v1/results/standings/bmwaward`. Returns MotoGP™ qualifying standings for the BMW M Award directly by **integer season year** (no season UUID lookup required).

### Query Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `season_year` | `integer` | **Yes** | Championship season year (e.g., `2026`, `2025`). |

### Key Fields

Each entry in `classification[]` contains:
- `id`, `position`, `points`, `countryShortName` (3-letter IOC code, e.g. `"SPA"`)
- `rider`: `{ id, full_name, country, legacy_id, riders_id, number, riders_api_uuid }`
- `constructor`: `{ id, name, legacy_id }`
- `team_name`: string
- `event`: latest counted Grand Prix metadata (`id`, `name`, `sponsored_name`, `short_name`, `circuit`, `country`)

- Missing `season_year` returns `HTTP 400`: `{"details":"Required request parameter 'season_year' for method parameter type Integer is not present"}`.
- Real example: [`bmw-award.json`](../examples/v2/bmw-award.json).

---

## 4. Event Entries

`GET /motogp/v2/results/entries`

New in `v2` (no equivalent existed in `v1`). Returns the official entry list for a given Grand Prix and championship category, including wildcard, replacement, rookie, and independent rider metadata.

### Query Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `eventId` | `UUID` | **Yes** | Results Event UUID (from `GET /v1/results/events`). |
| `categoryId` | `UUID` | **Yes** | Results Category UUID (from `GET /v1/results/categories`). |

### Key Fields

Returns `{ "entry": [ ... ] }`, where each item contains:
- `id` (UUID), `number` (entry list index)
- `rider`: `{ id, full_name, country, legacy_id, riders_id, number, rider_api_uuid }` *(note singular **`rider_api_uuid`**!)*
- `team_name` (string), `constructor` (`{ id, name, legacy_id }`)
- Boolean/nullable flags: `wildcard`, `replacement`, `replaced`, `rookieOfTheYear`, `independentTeamRider`

- Real example: [`entries.json`](../examples/v2/entries.json).
