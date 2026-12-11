# MotoGP Pulselive API — `v1` Endpoints Reference

> **Base URL**: `https://api.motogp.pulselive.com/motogp/v1`
> **Authentication**: None (public read-only `GET` JSON)
> **Last Verified Live**: 2026-12-11

All routes below were cross-checked against the official `motogp.com` production bundle (`bundle-es.min.js`) and verified live.

---

## 1. Results API (`/v1/results/...`)

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /results/seasons` | *(none)* | `200 OK` | All 79+ championship seasons (`id`, `year`, `current`). |
| `GET /results/categories` | `seasonUuid={uuid}` **or** `eventUuid={uuid}` | `200 OK` | Categories for a season or specific event (`id`, `name`, `legacy_id`). |
| `GET /results/events` | `seasonUuid={uuid}`, `isFinished={bool}` *(optional — see quirk #13)* | `200 OK` | Season Grands Prix and official tests (`id`, `toad_api_uuid`, `test`, `status`, `country`, `circuit`, `event_files`). |
| `GET /results/sessions` | `eventUuid={uuid}`, `categoryUuid={uuid}` | `200 OK` | Sessions for an event/category (`id`, `type`, `number`, `status`, `date`, `condition`, `session_files`). |
| `GET /results/sessions/{sessionUuid}` | *(none)* | `200 OK` | Single session detail including weather `condition`, `session_files`, `category`, and parent `event`. *(Note plural `sessions` path vs singular `session` on `/classification`!)* |
| `GET /results/session/{sessionUuid}/classification` | `test={bool}` | `200 OK` *(v2 exists)* | Session classification, `records`, `file`, `files`. Prefer [`/v2/results/classifications`](v2-endpoints.md#2-session-classifications). |
| `GET /results/event/{eventUuid}/category/{categoryUuid}/grid` | *(none)* | `200 OK` | Starting grid (`qualifying_position`, `qualifying_time`, `team_name`, `rider`). |
| `GET /results/event/{eventUuid}/category/{categoryUuid}/files` | *(none)* | `200 OK` | Per-event/category official PDF reports (`entry`, `entry_biographical`, `event_maximum_speed`, `riders_performance`, `rookie_of_the_year`, `season_statistics`, `world_standing`, etc.). |
| `GET /results/standings` | `seasonUuid={uuid}`, `categoryUuid={uuid}` | **`410 Gone`** | **Deprecated!** Returns `{"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}`. |
| `GET /results/standings/bmwaward` | `seasonUuid={uuid}` | `200 OK` *(v2 exists)* | BMW M Award qualifying standings. Prefer [`/v2/results/bmw-award`](v2-endpoints.md#3-bmw-m-award). |
| `GET /results/standings/files` | `seasonUuid={uuid}`, `categoryUuid={uuid}` | `200 OK` | Official championship PDF links (`riders_results`, `riders_championship`, `constructors`, `teams`). |
| `GET /results/circuit/{circuitUuid}/records` | *(none)* | `200 OK` | All-time circuit records per class (`topSpeed`, `allTimeLap`, `bestRaceLap`, `bestPole`). See [`circuit-records.json`](../examples/v1/circuit-records.json). |
| `GET /results/riders-placement` | `circuitUuid={uuid}`, `categoryName={name}` | `200 OK` | Most wins / placements at a circuit (e.g., `categoryName=MotoGP`). |
| `GET /results/riders-poles` | `circuitUuid={uuid}`, `categoryName={name}` | `200 OK` | Most pole positions at a circuit (e.g., `categoryName=MotoGP`). |

---

## 2. Broadcast & Roster API (`/v1/...`)

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /categories` | `seasonYear={int}` | `200 OK` | Broadcast-API category UUIDs (different from Results UUIDs — match via `legacy_id`!). |
| `GET /events` | `seasonYear={int}` *(plus optional filters)* | `200 OK` | Broadcast-enriched calendar with circuit tracks/assets (`info.svg`, `simple.png`), accurate timezone `broadcasts[]` schedule, and `event_categories`. |
| `GET /events/{eventUuid}` | *(none)* | `200 OK` | Detailed single event (use `toad_api_uuid` from Results API). |
| `GET /riders` | `seasonYear={int}` *(optional)* | `200 OK` | Rider directory with nationality SVG flags, portraits, and `current_career_step` team hex colors. Accepts `Accept-Language` header. |
| `GET /riders/{riderUuid}` | *(none)* | `200 OK` | Single rider detail (use `riders_api_uuid`) with full season-by-season `career[]` and `legend` flag. |
| `GET /riders/{riderLegacyId}/stats` | *(none)* | `200 OK` | Rider career milestones (`first_grand_prix`, `first_podium`, `first_win`, `first_pole`, etc.) keyed by integer `legacy_id` (e.g. `7444` for Marc Marquez). |
| `GET /riders/{riderLegacyId}/statistics` | *(none)* | `200 OK` | Season-by-season career statistics table (`starts`, `first_position`, `second_position`, `third_position`, `podiums`, `poles`, `points`, `position`). See [`rider-statistics.json`](../examples/v1/rider-statistics.json). |
| `GET /teams` | `categoryUuid={broadcastUuid}`, `seasonYear={int}` | `200 OK` | Official teams with hex `color`, `text_color`, `picture`, `background_picture`, `riders`, and `social_media`. |
| `GET /sessions/last` | `event-type`, `broadcast-type`, `event-kind`, `category` *(all optional)* | `200 OK` | Most recent broadcast/timing session with embedded event & circuit metadata. |
| `GET /sessions/next` | `live=true` | `200 OK` / `404` | Next upcoming live broadcast session (`404 next_broadcast_not_found` during off-season). |

---

## 3. Timing Gateway (`/v1/timing-gateway/...`)

`Cache-Control: public, max-age=5, stale-while-revalidate=5` — poll no faster than every 2–3 seconds during active sessions.

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /timing-gateway/livetiming-lite` | *(none)* | `200 OK` | Active/latest session live timing (`head`, `rider` map keyed by order `"1"`, `"2"`, ..., `event` with `circuit.asset` SVG URL). |
| `GET /timing-gateway/live-standing` | *(none)* | `200 OK` | Live championship standings projection during active sessions (`head` + live standings payload). See [`timing-live-standing.json`](../examples/v1/timing-live-standing.json). |

---

## 4. Sportsdata Gateway (`/v1/sportsdata-gateway/...`)

Rich statistics, career profiles, head-to-head rider comparisons, and weekend event timelines powered by Pulselive's Sportsdata service.

| Endpoint | Query Parameters | Live Status | Description |
| :--- | :--- | :---: | :--- |
| `GET /sportsdata-gateway/riders/pulse/rider/{riderUuid}` | *(none)* | `200 OK` | Extended rider profile with `physical_attributes` (`height`, `weight`) and HTML `biography`. |
| `GET /sportsdata-gateway/riders/pulse/statistics` | `rider_id={uuid}`, `show_career={bool}` | `200 OK` | Current season summary + overall `career` + per-class (`career_MotoGP™`) totals including sprint wins/podiums. See [`sportsdata-rider-stats.json`](../examples/v1/sportsdata-rider-stats.json). |
| `GET /sportsdata-gateway/riders/pulse/event-stats` | `rider_id={uuid}` | `200 OK` | Complete GP-by-GP results matrix across seasons (`qualifying_position`, `grid_time`, `SPR`, `RAC`, `total_points`). |
| `GET /sportsdata-gateway/riders/pulse/statistics/comparison` | `season={int}`, `rider_id1={uuid}`, `rider_id2={uuid}` | `200 OK` | Side-by-side head-to-head stats comparison between two riders. |
| `GET /sportsdata-gateway/riders/pulse/statistics/world-champions` | `category={name}`, `limit={int}` | `200 OK` | All-time World Champions leaderboard (e.g., `category=MotoGP&limit=100`). |
| `GET /sportsdata-gateway/riders/pulse/statistics/{accessor}` | `season={int}`, `category={name}`, `limit={int}` | `200 OK` | Dynamic stat leaderboards by metric accessor. |
| `GET /sportsdata-gateway/events/pulse/event` | `season={int}`, `shortname={code}` | `200 OK` | Enriched event metadata with multi-unit circuit measurements (`meters`, `kiloMeters`, `miles`, `feet`). See [`sportsdata-event.json`](../examples/v1/sportsdata-event.json). |
| `GET /sportsdata-gateway/events/pulse/grid` | `season={int}`, `shortname={code}`, `category={name}` | `200 OK` | Starting grid enriched with Broadcast team hex colors (`color`, `text_color`) and flag SVGs. |
| `GET /sportsdata-gateway/events/pulse/event-timeline` | `season={int}`, `shortname={code}`, `category={name}` | `200 OK` | Chronological session-by-session leader timeline (`FP1`, `PR`, `Q1`, `Q2`, `SPR`, `RAC`) with winning lap times. See [`sportsdata-event-timeline.json`](../examples/v1/sportsdata-event-timeline.json). |
