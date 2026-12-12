# MotoGP Pulselive API — `v1` Endpoints Reference

> **Base URLs**: `https://api.pulselive.motogp.com/motogp/v1` *(primary host called by `www.motogp.com`)* · `https://api.motogp.pulselive.com/motogp/v1` *(equivalent production mirror)*
> **Authentication**: None (public read-only `GET` JSON)
> **Last Verified Live**: 2026-12-11

All routes below were verified live against production responses and public `www.motogp.com` XHR requests. Machine-readable schemas for every route live in [`openapi/motogp-v1.yaml`](../openapi/motogp-v1.yaml).

---

## 1. Results API (`/v1/results/...`)

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /results/seasons` | *(none)* | `200 OK` | All 79+ championship seasons (`id`, `name`, `year`, `current`). |
| `GET /results/categories` | `seasonUuid={uuid}` **or** `eventUuid={uuid}` *(omitting both returns `400`)* | `200 OK` | Categories for a season or specific event (`id`, `name`, `legacy_id`). |
| `GET /results/events` | `seasonUuid={uuid}`, `isFinished={bool}` *(optional — see quirk #8)* | `200 OK` | Season Grands Prix and official tests (`id`, `toad_api_uuid`, `test`, `status`, `country`, `circuit`, `event_files`). |
| `GET /results/sessions` | `eventUuid={uuid}`, `categoryUuid={uuid}` | `200 OK` | Sessions for an event/category (`id`, `type`, `number`, `status`, `date`, `condition`, `session_files`). |
| `GET /results/sessions/{sessionUuid}` | *(none)* | `200 OK` | Single session detail including weather `condition`, `session_files`, `category`, and parent `event`. *(Note plural `sessions` path vs singular `session` on `/classification`!)* |
| `GET /results/session/{sessionUuid}/classification` | `seasonYear={int}` *(optional)*, `test={bool}` *(optional)* | `200 OK` *(v2 exists)* | Session classification, `records`, `file`, `files`. Prefer [`/v2/results/classifications`](v2-endpoints.md#2-session-classifications). |
| `GET /results/event/{eventUuid}/category/{categoryUuid}/grid` | *(none)* | `200 OK` | Starting grid (`qualifying_position`, `qualifying_time`, `team_name`, `rider`, `category`, `event`). |
| `GET /results/event/{eventUuid}/category/{categoryUuid}/files` | *(none)* | `200 OK` | Per-event/category official PDF reports (`id`, `event_category_files.{entry, entry_biographical, event_maximum_speed, riders_performance, rookie_of_the_year, season_statistics, world_standing, ...}`). |
| `GET /results/standings` | `seasonUuid={uuid}`, `categoryUuid={uuid}` | **`410 Gone`** | **Deprecated!** Returns `{"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}`. |
| `GET /results/standings/bmwaward` | `seasonUuid={uuid}` | `200 OK` *(v2 exists)* | BMW M Award qualifying standings (`file`, `classification[]`). Prefer [`/v2/results/bmw-award`](v2-endpoints.md#3-bmw-m-award). |
| `GET /results/standings/files` | `seasonUuid={uuid}`, `categoryUuid={uuid}` | `200 OK` / `404` | Official championship PDF links grouped under `riders_results` and `riders_championship`. Returns **`404 event_not_found`** for unstarted future seasons (e.g., `2027`). |
| `GET /results/circuit/{circuitUuid}/records` | *(none)* | `200 OK` | All-time circuit records per class (`topSpeed`, `fastestLap`, `bestPole`, `circuitRecord`, `mostWins`, `mostPoles`). See [`circuit-records.json`](../examples/v1/circuit-records.json). |
| `GET /results/riders-placement` | `circuitUuid={uuid}`, `categoryName={name}` *(case-insensitive: `motogp`, `moto2`, `moto3`, `motoe`)* | `200 OK` | Paginated (`{ data, pagination }`) list of riders with the most wins/placements at a circuit. |
| `GET /results/riders-poles` | `circuitUuid={uuid}`, `categoryName={name}` *(case-insensitive)* | `200 OK` | Paginated (`{ data, pagination }`) list of riders with the most pole positions at a circuit. |

> **Legacy `v1` Entry List Note**: `GET /motogp/v1/results/event/{eventUuid}/entry?categoryUuid={categoryUuid}` (documented historically as `/event/{id}/entry` in community notes) now returns `HTTP 424 Failed Dependency` (`WAF block detected.`). Use [`GET /motogp/v2/results/entries`](v2-endpoints.md#4-event-entries) instead.

---

## 2. Broadcast & Roster API (`/v1/...`)

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /categories` | `seasonYear={int}` | `200 OK` | Broadcast-API category UUIDs (distinct from Results UUIDs; note `500cc` emits `legacy_id = -1` on Broadcast vs `3` on Results — see [quirk #1](quirks-and-gotchas.md#1-distinct-category-uuids-across-apis--historical-500cc-legacy_id---1-quirk)). |
| `GET /events` | `seasonYear={int}`, `kind={GP\|TEST\|MEDIA}` *(optional active filter)*, `status={string}` *(optional)* | `200 OK` | Broadcast-enriched calendar with circuit tracks/assets (`info`, `simple`), accurate timezone `broadcasts[]` schedule, and `event_categories`. *(Note: `test=false` is ignored on Broadcast `/v1/events`.)* |
| `GET /events/{eventUuid}` | *(none)* | `200 OK` | Detailed single event (use `toad_api_uuid` from Results API). Exposes reverse-bridge keys **`results-api-event-uuid`** and **`results-api-circuit-uuid`**. |
| `GET /riders` | *(none — query params & `Accept-Language` are ignored)* | `200 OK` | Active current-season rider directory across all classes with nationality SVG flags, portraits, and `current_career_step` team hex colors. For historical seasons, use `GET /v1/teams?categoryUuid=...&seasonYear=...`. |
| `GET /riders/{riderUuid}` | *(none)* | `200 OK` | Single rider detail (use `riders_api_uuid`) with full season-by-season `career[]`, `legend` flag, and multilingual `biography.text` map (`en`, `es`, `fr`, `de`, `it`, ...). |
| `GET /riders/{riderLegacyId}/stats` | *(none)* | `200 OK` | Rider career milestones (`first_grand_prix`, `first_podiums`, `last_wins`, sprint & GP counts) keyed by integer `legacy_id` (e.g., `7444`). |
| `GET /riders/{riderLegacyId}/statistics` | *(none)* | `200 OK` | Season-by-season career statistics table (`starts`, `first_position`, `second_position`, `third_position`, `podiums`, `poles`, `points`, `position`). See [`rider-statistics.json`](../examples/v1/rider-statistics.json). |
| `GET /teams` | `categoryUuid={broadcastUuid}`, `seasonYear={int}` | `200 OK` | Official teams with hex `color`, `text_color`, `picture`, `background_picture`, and full `riders[]` lineup (supports historical classes including `500cc` via `5a2a0bae-2060-475e-867d-3b6a34dbe370`; see full 10-class UUID table in [quirk #1](quirks-and-gotchas.md#1-distinct-category-uuids-across-apis--historical-500cc-legacy_id---1-quirk)). |
| `GET /sessions/last` | `event-type={sport\|media}`, `broadcast-type={session\|media}`, `event-kind={GP\|TEST\|MEDIA}`, `category={int}` *(all optional active filters)* | `200 OK` | Most recent broadcast/timing session with embedded event & circuit metadata. `category` uses integer timing/legacy ID (`3` = MotoGP, `2` = Moto2, `1` = Moto3, `19` = MotoE). |
| `GET /sessions/next` | `live={bool}` *(optional)* | `200 OK` / `404` | Next upcoming broadcast session. Omitting `live` (or `live=false`) returns **`200 OK`** with the next scheduled session even off-season; `live=true` returns `404 next_broadcast_not_found` when no live broadcasts are scheduled. |

---

## 3. Content API (`/v1/content/...`)

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /content/riders/photos` | `tag={string}` *(e.g. `sport-data-image:rider:main`)*, `motogp_category={broadcastCategoryUuid}` *(optional active filter)* | `200 OK` | Map of editorial rider photo metadata keyed by Broadcast rider UUID (`imageUrl`, `canonicalUrl`, `originalDetails`, `tags`, `references`). See [`content-riders-photos.json`](../examples/v1/content-riders-photos.json). |

> **Separate Pulselive CMS Namespace**: `www.motogp.com` also queries a separate public CMS namespace outside `/motogp/v1|v2` at `https://api.pulselive.motogp.com/content/motogp/{PHOTO|PROMO|playlist}/en?...` for editorial galleries and promos. That CMS API is intentionally kept outside `openapi/motogp-v1.yaml`.

---

## 4. Timing Gateway (`/v1/timing-gateway/...`)

`Cache-Control: public, max-age=5, stale-while-revalidate=5` — poll no faster than every 2–3 seconds during active sessions.

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /timing-gateway/livetiming-lite` | *(none)* | `200 OK` | Active/latest session live timing (`head`, `rider` map keyed by order `"1"`, `"2"`, ..., `event` with `circuit.asset` SVG URL). |
| `GET /timing-gateway/live-standing` | *(none)* | `200 OK` | Live championship standings projection during active sessions (`head` + `rider` payload; emits `"rider": []` during off-season). See [`timing-live-standing.json`](../examples/v1/timing-live-standing.json). |

---

## 5. Sportsdata Gateway (`/v1/sportsdata-gateway/...`)

Rich statistics, career profiles, head-to-head rider comparisons, season leaderboards, and weekend event timelines powered by Pulselive's Sportsdata service.

> **Important Path Quirk**: **`/statistics/gp-wins`** and **`/statistics/world-champions`** live under `/riders/pulse/statistics/...`, whereas **`/podiums`**, **`/poles`**, **`/fastest-laps`**, and **`/sprint-wins`** live **directly** under `/riders/pulse/...` (calling `/statistics/podiums`, `/statistics/poles`, etc. returns `400 No static resource`).

| Endpoint | Query Parameters | Live Status | Response Shape / Description |
| :--- | :--- | :---: | :--- |
| `GET /sportsdata-gateway/riders/pulse/rider/{riderUuid}` | *(none)* | `200 OK` | Extended rider profile with `physical_attributes` (`height`, `weight`), `social_media`, `career[]`, and `biography`. |
| `GET /sportsdata-gateway/riders/pulse/statistics` | `rider_id={uuid}`, `show_career={bool}` | `200 OK` | Current `season` + overall `career` (+ per-class `career_MotoGP™` when `show_career=true`; omitted when `false`). See [`sportsdata-rider-stats.json`](../examples/v1/sportsdata-rider-stats.json). |
| `GET /sportsdata-gateway/riders/pulse/event-stats` | `rider_id={uuid}` | `200 OK` | Complete GP-by-GP results matrix keyed by `"<year> <category>"` (`qualifying_position`, `grid_time`, `SPR`, `RAC`, `total_points`). |
| `GET /sportsdata-gateway/riders/pulse/statistics/comparison` | `season={int}`, `rider_id1={uuid}`, `rider_id2={uuid}` | `200 OK` | Side-by-side head-to-head stats comparison keyed by rider UUID (`profile`, `career_stats`, `career_<Class>`, `season`). |
| `GET /sportsdata-gateway/riders/pulse/statistics/world-champions` | `category={name}`, `limit={int}` | `200 OK` | All-time World Champions leaderboard (`[{ quantity, rider }]`). |
| `GET /sportsdata-gateway/riders/pulse/statistics/gp-wins` | `season={int}` *(required)*, `category={name}`, `limit={int}` | `200 OK` | Season Grand Prix wins leaderboard (`[{ times, position, rider }]`). See [`sportsdata-leaderboards.json`](../examples/v1/sportsdata-leaderboards.json). |
| `GET /sportsdata-gateway/riders/pulse/podiums` | `season={int}` *(required)*, `category={name}`, `limit={int}` | `200 OK` | Season podium finishes leaderboard (`[{ times, rider }]`). |
| `GET /sportsdata-gateway/riders/pulse/poles` | `season={int}` *(required)*, `category={name}`, `limit={int}` | `200 OK` | Season pole positions leaderboard (`[{ times, rider }]`). |
| `GET /sportsdata-gateway/riders/pulse/fastest-laps` | `season={int}` *(required)*, `category={name}`, `limit={int}` | `200 OK` | Season race fastest laps leaderboard (`[{ times, rider }]`). |
| `GET /sportsdata-gateway/riders/pulse/sprint-wins` | `season={int}` *(required)*, `category={name}`, `limit={int}` | `200 OK` | Season Sprint wins leaderboard (`[{ full_name, position, quantity, rider }]`). |
| `GET /sportsdata-gateway/events/pulse/event` | `season={int}`, `shortname={code}` | `200 OK` | Enriched event metadata with multi-unit circuit measurements (`meters`, `kiloMeters`, `miles`, `feet`) and integer `left_corners`/`right_corners`. See [`sportsdata-event.json`](../examples/v1/sportsdata-event.json). |
| `GET /sportsdata-gateway/events/pulse/grid` | `season={int}`, `shortname={code}`, `category={name}` | `200 OK` | Starting grid (`{ grid: [...], penalty: ... }`) enriched with Broadcast team hex colors and flag SVGs. |
| `GET /sportsdata-gateway/events/pulse/event-timeline` | `season={int}`, `shortname={code}`, `category={name}` | `200 OK` | Chronological session-by-session leader timeline (`FP1`, `PR`, `Q1`, `Q2`, `SPR`, `RAC`) with winning lap times. See [`sportsdata-event-timeline.json`](../examples/v1/sportsdata-event-timeline.json). |
