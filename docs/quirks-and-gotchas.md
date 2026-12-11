# Quirks, Gotchas & Defensive Parsing Guide

Because `api.motogp.pulselive.com` aggregates multiple upstream Dorna/Pulselive microservices (Results, Broadcast/TOAD, Timing Gateway, Sportsdata), schemas have several subtle quirks that break naive clients. Every item below has been **verified live**.

---

## 1. Distinct Category UUIDs Across APIs

The same championship class (`MotoGP`) has **three different UUIDs** depending on which API family you query:

| API Family | MotoGP UUID | Name / Acronym | Stable Numeric Bridge |
| :--- | :--- | :--- | :---: |
| **Results (`v1` & `v2`)** | `e8c110ad-64aa-4e8e-8a86-f2f152f6a942` | `"MotoGP™"` | `legacy_id = 3` |
| **Broadcast `/v1/teams` & `/v1/categories`** | `737ab122-76e1-4081-bedb-334caaa18c70` | `"MotoGP"` | `legacy_id = 3` |
| **Broadcast `/v1/events` (`event_categories`)** | `93888447-8746-4161-882c-e08a1d48447e` | `"MGP"` | `category_timing_id = 3` |

**Rule**: Never assume category UUID equality across families. Always bridge via the numeric ID (`3` = MotoGP, `2` = Moto2, `1` = Moto3, `5` = MotoE).

---

## 2. Cross-API Event & Rider UUID Bridges

- **Event (Results → Broadcast)**: Use `results_event.toad_api_uuid` → `GET /v1/events/{toad_api_uuid}`.
- **Rider (Results → Broadcast / Sportsdata)**: Use `results_rider.riders_api_uuid` (or `riders_id`) → `GET /v1/riders/{uuid}` or `GET /v1/sportsdata-gateway/riders/pulse/rider/{uuid}`.
- **Rider Legacy Stats**: `GET /v1/riders/{legacyId}/stats` and `/statistics` take the integer `legacy_id` (e.g., `7444` for Marc Marquez), **not** a UUID.

---

## 3. Singular `rider_api_uuid` vs Plural `riders_api_uuid` (`v2/results/entries`)

- In `v1/results/*`, `v2/results/world-standings`, `v2/results/classifications`, and `v2/results/bmw-award`, the Broadcast rider UUID field is named **`riders_api_uuid`** (plural).
- In **`v2/results/entries`**, it is named **`rider_api_uuid`** (singular)!
- Always accept both field names (e.g. `serde(alias = "rider_api_uuid")`).

---

## 4. `HTTP 410 Gone` on `/v1/results/standings`

`GET /motogp/v1/results/standings` returns `HTTP 410 Gone` for all seasons (both historical and current):

```json
{"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}
```

Previously, some 2026 queries returned `HTTP 424 Failed Dependency` before the hard `410` cutover.

---

## 5. `HTTP 400` Instead of `HTTP 404` on Non-Existent Routes

Spring Boot's static resource handler returns **`HTTP 400 Bad Request`** (not `404`) for unknown API paths:

```json
{"details":"No static resource motogp/v2/results/seasons."}
```

Conversely, valid endpoints whose data doesn't exist yet (e.g. `2027` world standings or off-season `/v1/sessions/next?live=true`) return structured **`HTTP 404`** JSON with `error_type` and `message`.

---

## 6. Fractional Championship Points (`f64`)

Points in `v2/results/world-standings` can be half-points (e.g., `302.5`, `518.5` in Moto2 after red-flagged half-distance races). Never deserialize `points` as an integer!

---

## 7. Mislabeled `+00:00` Offset on `/v1/results/sessions` `date`

`GET /v1/results/sessions` emits `date` with a `+00:00` suffix (e.g. `"2026-11-27T10:45:00+00:00"`), even though the wall-clock time is actually **local circuit time**, not UTC!

- **Rule**: For accurate UTC timestamps, countdowns, or timezone conversion, always read `broadcasts[].date_start` / `date_end` from `GET /v1/events?seasonYear={year}` (which include real offsets like `+0700` or `+01:00`).
- Note that Broadcast timestamps sometimes use **colonless** timezone offsets (`+0700` instead of `+07:00`).

---

## 8. `isFinished=false` Omits Currently Active Grand Prix Weekends

Calling `GET /v1/results/events?seasonUuid={uuid}&isFinished=false` can omit an event that is currently in progress, and ongoing Grands Prix may have `"status": "CURRENT"` instead of `"LIVE"`.

- **Rule**: Omit `isFinished` when fetching a season calendar, and treat both `"LIVE"` and `"CURRENT"` as active.

---

## 8b. Singular vs Plural `session` / `sessions` Paths in Results `v1`

- Single session detail uses **plural** `sessions`: `GET /motogp/v1/results/sessions/{sessionUuid}` (`200 OK`).
- Session classification uses **singular** `session`: `GET /motogp/v1/results/session/{sessionUuid}/classification` (`200 OK`), while `GET /v1/results/session/{sessionUuid}` returns `400 No static resource`.

---

## 9. Upstream Spelling Typo: `lenght` / `lenght_units`

In Broadcast `GET /v1/events`, circuit track objects spell length as **`"lenght"`** and **`"lenght_units"`** instead of `"length"`. (Note: `sportsdata-gateway/events/pulse/event` spells `"length"` correctly with `kiloMeters` camelCase!)

---

## 10. Empty JSON Maps Emitted as `[]` or `null`

PHP/Symfony-backed endpoints emit empty associative maps (such as `events[].circuit.tracks[].assets` or `classification.files`) as an empty JSON array **`[]`** or explicit **`null`**, instead of `{}`. Always parse maps defensively.

---

## 11. Inconsistent Hex Color Formatting

- **Timing Gateway** (`/v1/timing-gateway/livetiming-lite`): emits hex colors **without** a leading `#` (`"e50000"`, `"ffffff"`).
- **Broadcast & Sportsdata** (`/v1/teams`, `/v1/riders`, `/v1/sportsdata-gateway/...`): emits hex colors **with** a leading `#` (`"#ad0000"`, `"#ffffff"`).

---

## 12. Negative Position Sentinel (`pos: -1`) in Live Timing

Unclassified (`status_name: "NC"`) riders who have not yet set a lap time in `/v1/timing-gateway/livetiming-lite` appear with `"pos": -1` and omit `last_lap`.

---

## 13. Polymorphic `session_files` Values (Grands Prix vs Official Tests)

On Grand Prix sessions, `session_files` values are objects (`{"url": "...", "menu_position": 1}`). On official test sessions (e.g., Valencia Test), the same field emits bare URL strings (`"https://.../Classification.pdf"`) or `null`.

---

## 14. Internal Race Status Codes & Speed Metrics

- Race classifications emit internal codes: `"INSTND"` (classified), `"OUTSTND"` / `"NOTFINISHFIRST"` (`DNF`).
- Race/Sprint rows emit `average_speed` (mean race speed in km/h), while Practice/Qualifying rows emit `top_speed` (speed trap in km/h) and `best_lap`.
- Test classifications (`test=true`) emit `"fastest_lap": "01:29.834"` (empty string `""` for `NC` riders) instead of `best_lap.time`.
