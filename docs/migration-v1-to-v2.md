# Migration Guide: MotoGP Pulselive API `v1` → `v2`

> **Last Verified Live**: 2026-12-11

Pulselive is progressively migrating endpoints under `/motogp/v1/results/...` to `/motogp/v2/results/...`, and `www.motogp.com` now sends production traffic to **`https://api.pulselive.motogp.com/`** (while `https://api.motogp.pulselive.com/` remains live as an equivalent mirror). As of **December 2026**, **`GET /motogp/v1/results/standings` is permanently retired (`HTTP 410 Gone`)** for all seasons (historical and current).

---

## Summary Table

| Feature | Legacy `v1` Route | `v1` Status | Recommended `v2` Route | Breaking Changes |
| :--- | :--- | :---: | :--- | :--- |
| **World Standings (Riders)** | `GET /v1/results/standings?seasonUuid={s}&categoryUuid={c}` | **`410 Gone`** | `GET /v2/results/world-standings?category={c}&season={s}&type=rider` | Query params renamed (`seasonUuid`→`season`, `categoryUuid`→`category`, new required `type=rider`). `classification` changed from `Array` to `{ rider, constructor, team }`. `files` changed from top-level `file`/`xmlFile` to `files.{pdf,xml}`. `team` object flattened to `team_name`. |
| **World Standings (Constructors)** | *(none in v1 — `400`)* | — | `GET /v2/results/world-standings?category={c}&season={s}&type=constructor` | **New native official standings!** No longer need client-side rider aggregation. |
| **World Standings (Teams)** | *(none in v1 — `400`)* | — | `GET /v2/results/world-standings?category={c}&season={s}&type=team` | **New native official standings!** No longer need client-side rider aggregation. |
| **Session Classification** | `GET /v1/results/session/{id}/classification?test={b}` | `200 OK` | `GET /v2/results/classifications?session={id}&test={b}` | Session UUID moved from path to `session` query param; top-level `file` removed and replaced by `official` + `session` + `files` map; `team` flattened to `team_name`; `constructor` promoted to top level. |
| **BMW M Award** | `GET /v1/results/standings/bmwaward?seasonUuid={s}` | `200 OK` | `GET /v2/results/bmw-award?season_year={y}` | Season UUID replaced by integer `season_year` (e.g., `2026`); `team` flattened to `team_name`; `constructor` promoted to top level; keeps top-level `file` PDF URL; returns `404 event_not_found` for unstarted seasons. |
| **Event Entry List** | `GET /v1/results/event/{id}/entry?categoryUuid={c}` | **`424 Blocked`** | `GET /v2/results/entries?eventId={e}&categoryId={c}` | Replaces legacy v1 entry route (blocked upstream with `424 WAF block detected`). Keeps top-level `file` PDF URL; watch out for singular `rider.rider_api_uuid` and integer `replacement` (replaced rider number). |

---

## Detailed Field Diff: `v1/results/standings` → `v2/results/world-standings`

### Request

```text
# Before (v1 — now returns HTTP 410 Gone)
GET /motogp/v1/results/standings?seasonUuid=e88b4e43-2209-47aa-8e83-0e0b1cedde6e&categoryUuid=e8c110ad-64aa-4e8e-8a86-f2f152f6a942

# After (v2 — 200 OK)
GET /motogp/v2/results/world-standings?category=e8c110ad-64aa-4e8e-8a86-f2f152f6a942&season=e88b4e43-2209-47aa-8e83-0e0b1cedde6e&type=rider
```

### Top-Level JSON Envelope

| Field | `v1` | `v2` |
| :--- | :--- | :--- |
| Classification rows | `classification: [...]` (array) | `classification: { "rider": [...], "constructor": null, "team": null }` (object) |
| PDF report URL | `file: "https://..."` | `files: { "pdf": "https://...", "xml": "https://..." }` |
| XML report URL | `xmlFile: "https://..."` | `files.xml` |
| Official status | *(absent)* | `official: true` |

### Rider Row Fields

| Concept | `v1` | `v2` (`type=rider`) |
| :--- | :--- | :--- |
| Team name | `team.name` (nested object) | `team_name` (string) |
| Constructor | `constructor` (`{ id, name, legacy_id }`) | `constructor` (`{ id, name, legacy_id }`) |
| Points | `points` (number) | `points` (number, can be `.5` in Moto2) |
| Gap to leader / prev | *(absent)* | `pointsFromFirst`, `pointsFromPrevious` |
| Sprint stats | *(absent in older v1)* | `sprint_wins`, `sprint_podiums`, `sprint_last_positions` |
| Trend | *(absent)* | `position_change` (`int \| null`) |

### Handling Future / Unstarted Seasons (e.g., `2027`)

Unstarted seasons return structured **`HTTP 404`** JSON across multiple endpoints:
- `v2/results/world-standings`: `{"error_type":"session_not_found","message":"Session with world standing not found."}`
- `v2/results/bmw-award`: `{"error_type":"event_not_found","message":"Event  not found."}`
- `v1/results/standings/files`: `{"error_type":"event_not_found","message":"Event With season <uuid> not found."}`

Clients should treat these `404` error types as an empty/unpublished standings state rather than a hard network error.

---

## Which Endpoints Stay on `v1`?

As of 2026-12-11, the official `www.motogp.com` web client still uses **`/motogp/v1/...`** for:
- `/v1/results/seasons`, `/v1/results/categories`, `/v1/results/events`, `/v1/results/sessions`, `/v1/results/sessions/{id}`
- `/v1/results/event/{eventUuid}/category/{categoryUuid}/grid` & `/files`
- `/v1/results/standings/files`
- `/v1/results/circuit/{circuitUuid}/records`, `/v1/results/riders-placement`, `/v1/results/riders-poles`
- `/v1/categories`, `/v1/events`, `/v1/events/{id}`, `/v1/riders`, `/v1/riders/{id}`, `/v1/riders/{legacyId}/stats`, `/v1/riders/{legacyId}/statistics`, `/v1/teams`
- `/v1/sessions/last`, `/v1/sessions/next`
- `/v1/content/riders/photos`
- `/v1/timing-gateway/livetiming-lite`, `/v1/timing-gateway/live-standing`
- `/v1/sportsdata-gateway/...`
