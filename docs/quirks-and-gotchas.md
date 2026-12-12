# Quirks, Gotchas & Defensive Parsing Guide

Because `api.pulselive.motogp.com` (and its mirror `api.motogp.pulselive.com`) aggregates multiple upstream Dorna/Pulselive microservices (Results, Broadcast/TOAD, Content, Timing Gateway, Sportsdata), schemas have several subtle quirks that break naive clients. Every item below has been **verified live**.

---

## 1. Distinct Category UUIDs Across APIs & Historical `500cc` `legacy_id = -1` Quirk

The same championship class (`MotoGP`) has **three different UUIDs** depending on which API family you query:

| API Family | MotoGP UUID | Name / Acronym | Stable Numeric Bridge |
| :--- | :--- | :--- | :---: |
| **Results (`v1` & `v2`)** | `e8c110ad-64aa-4e8e-8a86-f2f152f6a942` | `"MotoGP™"` | `legacy_id = 3` |
| **Broadcast `/v1/teams`, `/v1/categories`, `/v1/content/riders/photos`** | `737ab122-76e1-4081-bedb-334caaa18c70` | `"MotoGP"` | `legacy_id = 3` |
| **Broadcast `/v1/events` (`event_categories`)** | `93888447-8746-4161-882c-e08a1d48447e` | `"MGP"` | `category_timing_id = 3` |

### Complete Verified Category Registry (1949–Present, Live-Verified)

| Class | Era | Results API UUID | Results `legacy_id` | Broadcast `/v1/categories` & `/v1/teams` UUID | Broadcast `legacy_id` |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **MotoGP™** | 2002–present | `e8c110ad-64aa-4e8e-8a86-f2f152f6a942` | `3` | `737ab122-76e1-4081-bedb-334caaa18c70` | `3` |
| **500cc** | 1949–2001 | `e8c110ad-64aa-4e8e-8a86-f2f152f6a942` *(shared with MotoGP™)* | `3` | `5a2a0bae-2060-475e-867d-3b6a34dbe370` *(distinct UUID)* | **`-1`** |
| **Moto2™** | 2010–present | `549640b8-fd9c-4245-acfd-60e4bc38b25c` | `2` | `ea854a67-73a4-4a28-ac77-d67b3b2a530a` | `2` |
| **Moto3™** | 2012–present | `954f7e65-2ef2-4423-b949-4961cc603e45` | `1` | `1ab203aa-e292-4842-8bed-971911357af1` | `1` |
| **MotoE™** | 2019–2025 | `3bda82ba-0445-440c-9375-cd48d777bd95` | `19` | `cf196668-f900-4116-af79-810b91828a37` | `19` |
| **250cc** | 1949–2009 | `008a50a7-e302-44ba-b468-7e9999324c64` | `5` | `f4c00279-2ae2-42fa-8bce-01c5eaedf392` | `5` |
| **125cc** | 1949–2011 | `2391edcb-13be-4389-8627-5a5c3f967e85` | `10` | `578be24b-3cd6-498f-9ed8-f0817be88467` | `10` |
| **350cc** | 1949–1982 | `211afccf-202f-4643-beb2-471646cfd0d3` | `9` | `4efdd330-2aff-4c2a-b09d-a8e69bad2eac` | `9` |
| **80cc** | 1984–1989 | `9169fbb9-6ca5-402a-8388-788a9288c560` | `7` | `82fc5f34-6977-4401-9be2-b8082347ea3b` | `7` |
| **50cc** | 1962–1983 | `7f223edb-86d6-462d-a3fa-8efbf0f2fc51` | `8` | `03544c0c-1764-4156-9106-3969ee7b56b2` | `8` |

**Rules**:
- Never assume category UUID equality across families.
- For all modern and historical classes **except `500cc`**, bridge via numeric `legacy_id` (`1` = Moto3, `2` = Moto2, `3` = MotoGP, `5` = 250cc, `7` = 80cc, `8` = 50cc, `9` = 350cc, `10` = 125cc, `19` = MotoE).
- **`500cc` special case (1949–2001)**: On the Results API, `500cc` shares both the UUID and `legacy_id = 3` with MotoGP™. On the Broadcast API (`/v1/categories`, `/v1/teams`, and `career[].category` inside `/v1/riders/{uuid}`), `500cc` uses its own UUID (`5a2a0bae-2060-475e-867d-3b6a34dbe370`) and emits **`legacy_id = -1`**. Clients bridging pre-2002 seasons must special-case `500cc` by season year (`<= 2001`) or category name instead of matching `legacy_id == 3` blindly.

---

## 2. Cross-API Event & Rider UUID Bridges (Bidirectional)

- **Event (Results → Broadcast)**: Use `results_event.toad_api_uuid` → `GET /v1/events/{toad_api_uuid}`.
- **Event & Circuit (Broadcast → Results)**: `GET /v1/events/{eventUuid}` exposes hyphenated reverse-bridge keys **`results-api-event-uuid`** and **`results-api-circuit-uuid`**!
- **Rider (Results → Broadcast / Sportsdata / Content)**: Use `results_rider.riders_api_uuid` (or `riders_id`) → `GET /v1/riders/{uuid}`, `GET /v1/sportsdata-gateway/riders/pulse/rider/{uuid}`, or lookup in `GET /v1/content/riders/photos`.
- **Rider Legacy Stats**: `GET /v1/riders/{legacyId}/stats` and `/statistics` take the integer `legacy_id` (e.g., `7444`), **not** a UUID.

---

## 3. Singular `rider_api_uuid` & Integer `replacement` in `v2/results/entries`

- In `v1/results/*`, `v2/results/world-standings`, `v2/results/classifications`, and `v2/results/bmw-award`, the Broadcast rider UUID field is named **`riders_api_uuid`** (plural).
- In **`v2/results/entries`**, it is named **`rider_api_uuid`** (singular)! Always accept both field names (e.g., `serde(alias = "rider_api_uuid")`).
- In **`v2/results/entries`**, `replaced` is a `boolean`, while **`replacement` is an `integer | null`** holding the replaced rider's racing number (e.g. `63`, `12`, `7`), **not** a boolean or string.

---

## 4. `HTTP 410 Gone` on `/v1/results/standings` & `HTTP 424` on Legacy Entry Route

- `GET /motogp/v1/results/standings` returns **`HTTP 410 Gone`** for all seasons (historical and current):
  ```json
  {"error":"deprecated","message":"Use /motogp/v2/results/world-standings"}
  ```
- `GET /motogp/v1/results/event/{id}/entry?categoryUuid={c}` returns **`HTTP 424 Failed Dependency`** (`WAF block detected.`). Use `GET /motogp/v2/results/entries` instead.

---

## 5. `HTTP 400` Instead of `HTTP 404` on Non-Existent Routes

Spring Boot's static resource handler returns **`HTTP 400 Bad Request`** (not `404`) for unknown API paths:

```json
{"details":"No static resource motogp/v2/results/seasons."}
```

Conversely, valid endpoints whose data doesn't exist yet (e.g. `2027` world standings, `2027` BMW M Award, `2027` standings files, or off-season `/v1/sessions/next?live=true`) return structured **`HTTP 404`** JSON with `error_type` and `message`.

---

## 6. Fractional Championship Points (`f64`)

Points in `v2/results/world-standings` can be half-points (e.g., `302.5` in 2026 Moto2 after red-flagged half-distance races). Never deserialize `points` as an integer!

---

## 7. Mislabeled `+00:00` Offset on `/v1/results/sessions` `date`

`GET /v1/results/sessions` emits `date` with a `+00:00` suffix (e.g., `"2026-11-27T10:45:00+00:00"`), even though the wall-clock time is actually **local circuit time**, not UTC!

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

## 9. Upstream Spelling Typo: `lenght` / `lenght_units` & Corner Type Drift

- In Broadcast `GET /v1/events`, circuit track objects spell length as **`"lenght"`** and **`"lenght_units"`** instead of `"length"`, and emit `left_corners`/`right_corners` as **strings** (`"9"`, `"5"`).
- In `sportsdata-gateway/events/pulse/event`, `"length"` is spelled correctly (with `kiloMeters` camelCase) and `left_corners`/`right_corners` are **integers** (`9`, `5`).

---

## 10. Empty JSON Maps Emitted as `[]` or `null`

PHP/Symfony-backed endpoints emit empty associative maps (such as `events[].circuit.tracks[].assets`, `classification.files`, or off-season `timing-gateway/live-standing`'s `rider`) as an empty JSON array **`[]`** or explicit **`null`**, instead of `{}`. Always parse maps defensively.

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

## 14. Polymorphic `v2/results/classifications` Rows, `gap` Keys & String `records[].speed`

- **Race/Sprint (`RAC`, `SPR`)**: emit `average_speed`, `time`, `points`, `status` (`INSTND`, `OUTSTND`, `NOTFINISHFIRST`), and `gap: { "first", "lap" }`.
- **Practice/Qualifying (`FP1`, `FP2`, `PR`, `Q1`, `Q2`, `WUP`)**: emit `top_speed`, `best_lap: { "number", "time" }`, `status`, and `gap: { "first", "prev" }`.
- **Official Tests (`TEST`)**: emit `fastest_lap` (empty string `""` for `NC`), **`laps`** (integer lap number of the fastest lap), `total_laps`, and `gap: { "first", "prev" }` — and **omit `status`, `best_lap`, `points`, and `top_speed`**.
- **Top-level envelope**: `v2/results/classifications` returns `{ classification, official, files, session, records }` (no top-level `file` field, unlike `v1`).
- **`records[]`**: uses camelCase (`bestLap`, `isNewRecord`) and emits **`speed` as a string** (`"160.1"`), not a number.

---

## 15. Silently Ignored Parameters & No-Op Enum Values

Because Spring Boot / Symfony ignore unrecognized or unimplemented query parameters with `200 OK`, watch out for these live-verified no-ops:
- **`GET /v1/riders`**: Ignores `seasonYear`, `year`, `categoryUuid`, and `Accept-Language`. Always returns the current season's riders; `/v1/riders/{uuid}` returns all languages together in `biography.text` (`{"en": ..., "es": ..., "fr": ...}`). Use `GET /v1/teams?categoryUuid=...&seasonYear=...` for historical rosters.
- **`GET /v2/results/world-standings`**:
  - The four independent `type` values (`independent-rider`, `best-independent-rider`, `independent-team`, `best-independent-team`) are accepted (`200 OK`) but currently return payloads **byte-identical** to `rider` and `team` respectively.
  - Passing `session={sprintUuid}` currently still returns final Race standings (whereas `event={gpUuid}` actively filters to that Grand Prix).
- **`GET /v1/events`**: `kind=GP|TEST|MEDIA` actively filters, while `test=false` is silently ignored.
- **`GET /v1/results/riders-placement` & `riders-poles`**: Return a `pagination` object (`Pagination-Limit`, `Pagination-Page`, `Pagination-Total`, `Pagination-Total-Results`), but `page` and `pageSize` query parameters are currently ignored.

---

## 16. Split Sportsdata Gateway Leaderboard Paths

Under `/motogp/v1/sportsdata-gateway/riders/pulse/`:
- **`/statistics/gp-wins`** and **`/statistics/world-champions`** live under `/statistics/...`.
- **`/podiums`**, **`/poles`**, **`/fastest-laps`**, and **`/sprint-wins`** live **directly** under `/riders/pulse/...` (prefixing them with `/statistics/` returns `400 No static resource`).
- Each leaderboard also uses slightly different row keys (`times` vs `times + position` vs `full_name + position + quantity` vs `quantity`).
