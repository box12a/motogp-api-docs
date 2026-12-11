#!/usr/bin/env python3
"""Polite, zero-dependency live drift-check, schema verifier & v1 deprecation detector
for the MotoGP Pulselive API.

Usage:
    python3 scripts/check_api.py          # Human-readable table output
    python3 scripts/check_api.py --json   # Machine-readable JSON report
    python3 scripts/check_api.py --base https://api.motogp.pulselive.com

Exit codes:
    0  All endpoints match expected HTTP status codes and lightweight root schema assertions.
    1  One or more endpoints drifted (unexpected status, schema mismatch, new 410 deprecation, or error).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any

DEFAULT_BASE = "https://api.pulselive.motogp.com"
UA = "motogp-api-docs-check/1.1"
DELAY_SEC = 0.25

# Known stable 2026/2027 reference IDs
SEASON_2026 = "e88b4e43-2209-47aa-8e83-0e0b1cedde6e"
CAT_MOTOGP_RESULTS = "e8c110ad-64aa-4e8e-8a86-f2f152f6a942"
CAT_MOTOGP_BROADCAST = "737ab122-76e1-4081-bedb-334caaa18c70"
EVENT_VAL_2026 = "723031d1-27bd-4467-b59c-4cb8f7e081ab"
SESSION_VAL_RAC_2026 = "64959be5-20eb-4477-8a6d-ae6cad3463f8"
SESSION_VAL_Q2_2026 = "eb07f3f3-979e-4dbd-b04b-3a679744f981"
SESSION_TEST_2026 = "39581e18-3cc9-44f9-b412-3abe0338a456"
CIRCUIT_VAL = "664c40ff-8deb-4613-91cd-62c945f95e1e"
RIDER_MM93_UUID = "23e50438-a657-4fb0-a190-3262b5472f29"
RIDER_MM93_LEGACY = "7444"


@dataclass(frozen=True)
class CheckSpec:
    name: str
    version: str
    path: str
    expected_status: int
    expected_root: str | None = None  # "dict" or "list"
    required_keys: tuple[str, ...] = ()  # keys expected on root dict or first item of non-empty list


@dataclass
class CheckResult:
    name: str
    version: str
    path: str
    expected_status: int
    actual_status: int
    schema_ok: bool
    ok: bool
    latency_ms: int
    note: str | None = None


CHECKS: list[CheckSpec] = [
    # --- v2 endpoints ---
    CheckSpec(
        "v2 world-standings (rider)", "v2",
        f"/motogp/v2/results/world-standings?category={CAT_MOTOGP_RESULTS}&season={SEASON_2026}&type=rider",
        200, "dict", ("classification", "files", "official"),
    ),
    CheckSpec(
        "v2 world-standings (constructor)", "v2",
        f"/motogp/v2/results/world-standings?category={CAT_MOTOGP_RESULTS}&season={SEASON_2026}&type=constructor",
        200, "dict", ("classification", "files", "official"),
    ),
    CheckSpec(
        "v2 world-standings (team)", "v2",
        f"/motogp/v2/results/world-standings?category={CAT_MOTOGP_RESULTS}&season={SEASON_2026}&type=team",
        200, "dict", ("classification", "files", "official"),
    ),
    CheckSpec(
        "v2 classifications (RAC)", "v2",
        f"/motogp/v2/results/classifications?session={SESSION_VAL_RAC_2026}&test=false",
        200, "dict", ("classification", "official", "files", "session", "records"),
    ),
    CheckSpec(
        "v2 classifications (Q2)", "v2",
        f"/motogp/v2/results/classifications?session={SESSION_VAL_Q2_2026}&test=false",
        200, "dict", ("classification", "official", "files", "session", "records"),
    ),
    CheckSpec(
        "v2 classifications (TEST)", "v2",
        f"/motogp/v2/results/classifications?session={SESSION_TEST_2026}&test=true",
        200, "dict", ("classification", "official", "files", "session"),
    ),
    CheckSpec(
        "v2 bmw-award", "v2",
        "/motogp/v2/results/bmw-award?season_year=2026",
        200, "dict", ("classification", "file"),
    ),
    CheckSpec(
        "v2 entries", "v2",
        f"/motogp/v2/results/entries?categoryId={CAT_MOTOGP_RESULTS}&eventId={EVENT_VAL_2026}",
        200, "dict", ("entry", "file"),
    ),
    # --- v1 Results ---
    CheckSpec("v1 results/seasons", "v1", "/motogp/v1/results/seasons", 200, "list", ("id", "year", "current")),
    CheckSpec(
        "v1 results/categories", "v1",
        f"/motogp/v1/results/categories?seasonUuid={SEASON_2026}",
        200, "list", ("id", "name", "legacy_id"),
    ),
    CheckSpec(
        "v1 results/events", "v1",
        f"/motogp/v1/results/events?seasonUuid={SEASON_2026}",
        200, "list", ("id", "short_name", "toad_api_uuid"),
    ),
    CheckSpec(
        "v1 results/sessions", "v1",
        f"/motogp/v1/results/sessions?eventUuid={EVENT_VAL_2026}&categoryUuid={CAT_MOTOGP_RESULTS}",
        200, "list", ("id", "type", "session_files"),
    ),
    CheckSpec(
        "v1 results/sessions/{id}", "v1",
        f"/motogp/v1/results/sessions/{SESSION_VAL_RAC_2026}",
        200, "dict", ("id", "type", "condition", "session_files", "event"),
    ),
    CheckSpec(
        "v1 results/standings (deprecated)", "v1",
        f"/motogp/v1/results/standings?seasonUuid={SEASON_2026}&categoryUuid={CAT_MOTOGP_RESULTS}",
        410,
    ),
    CheckSpec(
        "v1 results/standings/files", "v1",
        f"/motogp/v1/results/standings/files?seasonUuid={SEASON_2026}&categoryUuid={CAT_MOTOGP_RESULTS}",
        200, "dict", ("riders_results", "riders_championship"),
    ),
    CheckSpec(
        "v1 results/circuit records", "v1",
        f"/motogp/v1/results/circuit/{CIRCUIT_VAL}/records",
        200, "dict", ("circuit", "records"),
    ),
    CheckSpec(
        "v1 results/riders-placement", "v1",
        f"/motogp/v1/results/riders-placement?circuitUuid={CIRCUIT_VAL}&categoryName=motogp",
        200, "dict", ("data", "pagination"),
    ),
    CheckSpec(
        "v1 results/riders-poles", "v1",
        f"/motogp/v1/results/riders-poles?circuitUuid={CIRCUIT_VAL}&categoryName=motogp",
        200, "dict", ("data", "pagination"),
    ),
    # --- v1 Broadcast & Content ---
    CheckSpec(
        "v1 broadcast/categories", "v1",
        "/motogp/v1/categories?seasonYear=2026",
        200, "list", ("id", "name", "legacy_id"),
    ),
    CheckSpec(
        "v1 broadcast/events (GP)", "v1",
        "/motogp/v1/events?seasonYear=2026&kind=GP",
        200, "list", ("id", "kind", "circuit", "broadcasts"),
    ),
    CheckSpec(
        "v1 broadcast/riders", "v1",
        "/motogp/v1/riders",
        200, "list", ("id", "name", "surname", "legacy_id"),
    ),
    CheckSpec(
        "v1 broadcast/teams", "v1",
        f"/motogp/v1/teams?categoryUuid={CAT_MOTOGP_BROADCAST}&seasonYear=2026",
        200, "list", ("id", "name", "color", "riders"),
    ),
    CheckSpec(
        "v1 rider statistics", "v1",
        f"/motogp/v1/riders/{RIDER_MM93_LEGACY}/statistics",
        200, "list", ("season", "category", "starts", "points"),
    ),
    CheckSpec(
        "v1 sessions/last (filtered)", "v1",
        "/motogp/v1/sessions/last?event-type=sport&broadcast-type=session&category=3",
        200, "dict", ("id", "kind", "type", "event"),
    ),
    CheckSpec(
        "v1 content/riders/photos", "v1",
        f"/motogp/v1/content/riders/photos?tag=sport-data-image:rider:main&motogp_category={CAT_MOTOGP_BROADCAST}",
        200, "dict", (),
    ),
    # --- v1 Timing Gateway ---
    CheckSpec(
        "v1 timing/livetiming-lite", "v1",
        "/motogp/v1/timing-gateway/livetiming-lite",
        200, "dict", ("head", "rider", "event"),
    ),
    CheckSpec(
        "v1 timing/live-standing", "v1",
        "/motogp/v1/timing-gateway/live-standing",
        200, "dict", ("head", "rider"),
    ),
    # --- v1 Sportsdata Gateway ---
    CheckSpec(
        "v1 sportsdata/rider-stats", "v1",
        f"/motogp/v1/sportsdata-gateway/riders/pulse/statistics?rider_id={RIDER_MM93_UUID}&show_career=true",
        200, "dict", ("season", "career"),
    ),
    CheckSpec(
        "v1 sportsdata/gp-wins", "v1",
        "/motogp/v1/sportsdata-gateway/riders/pulse/statistics/gp-wins?season=2026&category=MotoGP&limit=3",
        200, "list", ("times", "position", "rider"),
    ),
    CheckSpec(
        "v1 sportsdata/podiums", "v1",
        "/motogp/v1/sportsdata-gateway/riders/pulse/podiums?season=2026&category=MotoGP&limit=3",
        200, "list", ("times", "rider"),
    ),
    CheckSpec(
        "v1 sportsdata/poles", "v1",
        "/motogp/v1/sportsdata-gateway/riders/pulse/poles?season=2026&category=MotoGP&limit=3",
        200, "list", ("times", "rider"),
    ),
    CheckSpec(
        "v1 sportsdata/fastest-laps", "v1",
        "/motogp/v1/sportsdata-gateway/riders/pulse/fastest-laps?season=2026&category=MotoGP&limit=3",
        200, "list", ("times", "rider"),
    ),
    CheckSpec(
        "v1 sportsdata/sprint-wins", "v1",
        "/motogp/v1/sportsdata-gateway/riders/pulse/sprint-wins?season=2026&category=MotoGP&limit=3",
        200, "list", ("full_name", "position", "quantity", "rider"),
    ),
    CheckSpec(
        "v1 sportsdata/grid", "v1",
        "/motogp/v1/sportsdata-gateway/events/pulse/grid?season=2026&shortname=VAL&category=MotoGP",
        200, "dict", ("grid", "penalty"),
    ),
    CheckSpec(
        "v1 sportsdata/event-timeline", "v1",
        "/motogp/v1/sportsdata-gateway/events/pulse/event-timeline?season=2026&shortname=VAL&category=MotoGP",
        200, "list", ("session", "status", "category", "rider"),
    ),
]


def verify_schema(payload: Any, spec: CheckSpec) -> tuple[bool, str | None]:
    if spec.expected_root is None:
        return True, None
    if spec.expected_root == "dict":
        if not isinstance(payload, dict):
            return False, f"expected dict root, got {type(payload).__name__}"
        missing = [k for k in spec.required_keys if k not in payload]
        if missing:
            return False, f"missing keys: {', '.join(missing)}"
        return True, None
    if spec.expected_root == "list":
        if not isinstance(payload, list):
            return False, f"expected list root, got {type(payload).__name__}"
        if payload and spec.required_keys:
            if not isinstance(payload[0], dict):
                return False, f"expected dict list item, got {type(payload[0]).__name__}"
            missing = [k for k in spec.required_keys if k not in payload[0]]
            if missing:
                return False, f"missing item keys: {', '.join(missing)}"
        return True, None
    return True, None


def probe(base: str, spec: CheckSpec) -> CheckResult:
    url = base.rstrip("/") + spec.path
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    t0 = time.monotonic()
    note: str | None = None
    schema_ok = True
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            raw = resp.read().decode("utf-8", errors="replace")
            if status == spec.expected_status and spec.expected_root is not None:
                try:
                    payload = json.loads(raw)
                    schema_ok, note = verify_schema(payload, spec)
                except json.JSONDecodeError as err:
                    schema_ok = False
                    note = f"invalid JSON: {err}"
    except urllib.error.HTTPError as err:
        status = err.code
        snippet = err.read(256).decode("utf-8", errors="replace").strip() if err.fp else ""
        if status == 410 or status != spec.expected_status:
            note = snippet[:140]
        if status != spec.expected_status:
            schema_ok = False
    except Exception as err:
        status = -1
        schema_ok = False
        note = str(err)[:140]
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    ok = (status == spec.expected_status) and schema_ok
    return CheckResult(
        name=spec.name,
        version=spec.version,
        path=spec.path,
        expected_status=spec.expected_status,
        actual_status=status,
        schema_ok=schema_ok,
        ok=ok,
        latency_ms=elapsed_ms,
        note=note,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Polite live drift-check & schema verifier for MotoGP Pulselive API.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report to stdout")
    parser.add_argument("--base", default=DEFAULT_BASE, help=f"API base URL (default: {DEFAULT_BASE})")
    args = parser.parse_args()

    results: list[CheckResult] = []
    for idx, spec in enumerate(CHECKS):
        if idx > 0:
            time.sleep(DELAY_SEC)
        res = probe(args.base, spec)
        results.append(res)
        if res.actual_status == 429:
            break

    all_ok = all(r.ok for r in results) and len(results) == len(CHECKS)

    if args.json:
        print(json.dumps({"ok": all_ok, "base": args.base, "results": [asdict(r) for r in results]}, indent=2))
    else:
        for r in results:
            badge = "PASS" if r.ok else "FAIL"
            extra = f"  ({r.note})" if r.note else ""
            print(f"[{badge}] {r.version:<2} {r.actual_status:>3}/{r.expected_status:<3} {r.latency_ms:>4}ms  {r.name}{extra}")
        passed = sum(1 for r in results if r.ok)
        print(f"\nSummary: {passed}/{len(CHECKS)} checks passed status + schema assertions ({args.base}).")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
