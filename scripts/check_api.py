#!/usr/bin/env python3
"""Polite, zero-dependency live drift-check & v1 deprecation detector for MotoGP Pulselive API.

Usage:
    python3 scripts/check_api.py          # Human-readable table output
    python3 scripts/check_api.py --json   # Machine-readable JSON report

Exit codes:
    0  All active endpoints match expected status codes (and deprecated routes stay 410).
    1  One or more endpoints drifted (unexpected status, new 410 deprecation, or error).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass

BASE = "https://api.motogp.pulselive.com"
UA = "motogp-api-docs-check/1.0"
DELAY_SEC = 0.25

# Known stable 2026 reference IDs (completed season)
SEASON_2026 = "e88b4e43-2209-47aa-8e83-0e0b1cedde6e"
CAT_MOTOGP_RESULTS = "e8c110ad-64aa-4e8e-8a86-f2f152f6a942"
CAT_MOTOGP_BROADCAST = "737ab122-76e1-4081-bedb-334caaa18c70"
EVENT_VAL_2026 = "723031d1-27bd-4467-b59c-4cb8f7e081ab"
SESSION_VAL_RAC_2026 = "64959be5-20eb-4477-8a6d-ae6cad3463f8"
CIRCUIT_VAL = "664c40ff-8deb-4613-91cd-62c945f95e1e"
RIDER_MM93_UUID = "23e50438-a657-4fb0-a190-3262b5472f29"
RIDER_MM93_LEGACY = "7444"


@dataclass
class CheckResult:
    name: str
    version: str
    path: str
    expected_status: int
    actual_status: int
    ok: bool
    latency_ms: int
    note: str | None = None


CHECKS: list[tuple[str, str, str, int]] = [
    # v2 endpoints
    ("v2 world-standings (rider)", "v2", f"/motogp/v2/results/world-standings?category={CAT_MOTOGP_RESULTS}&season={SEASON_2026}&type=rider", 200),
    ("v2 world-standings (constructor)", "v2", f"/motogp/v2/results/world-standings?category={CAT_MOTOGP_RESULTS}&season={SEASON_2026}&type=constructor", 200),
    ("v2 world-standings (team)", "v2", f"/motogp/v2/results/world-standings?category={CAT_MOTOGP_RESULTS}&season={SEASON_2026}&type=team", 200),
    ("v2 classifications", "v2", f"/motogp/v2/results/classifications?session={SESSION_VAL_RAC_2026}&seasonYear=2026&test=false", 200),
    ("v2 bmw-award", "v2", "/motogp/v2/results/bmw-award?season_year=2026", 200),
    ("v2 entries", "v2", f"/motogp/v2/results/entries?categoryId={CAT_MOTOGP_RESULTS}&eventId={EVENT_VAL_2026}", 200),
    # v1 endpoints (active + known deprecated)
    ("v1 results/seasons", "v1", "/motogp/v1/results/seasons", 200),
    ("v1 results/categories", "v1", f"/motogp/v1/results/categories?seasonUuid={SEASON_2026}", 200),
    ("v1 results/events", "v1", f"/motogp/v1/results/events?seasonUuid={SEASON_2026}", 200),
    ("v1 results/sessions", "v1", f"/motogp/v1/results/sessions?eventUuid={EVENT_VAL_2026}&categoryUuid={CAT_MOTOGP_RESULTS}", 200),
    ("v1 results/sessions/{id}", "v1", f"/motogp/v1/results/sessions/{SESSION_VAL_RAC_2026}", 200),
    ("v1 results/standings (deprecated)", "v1", f"/motogp/v1/results/standings?seasonUuid={SEASON_2026}&categoryUuid={CAT_MOTOGP_RESULTS}", 410),
    ("v1 results/standings/files", "v1", f"/motogp/v1/results/standings/files?seasonUuid={SEASON_2026}&categoryUuid={CAT_MOTOGP_RESULTS}", 200),
    ("v1 results/circuit records", "v1", f"/motogp/v1/results/circuit/{CIRCUIT_VAL}/records", 200),
    ("v1 broadcast/categories", "v1", "/motogp/v1/categories?seasonYear=2026", 200),
    ("v1 broadcast/events", "v1", "/motogp/v1/events?seasonYear=2026", 200),
    ("v1 broadcast/teams", "v1", f"/motogp/v1/teams?categoryUuid={CAT_MOTOGP_BROADCAST}&seasonYear=2026", 200),
    ("v1 rider statistics", "v1", f"/motogp/v1/riders/{RIDER_MM93_LEGACY}/statistics", 200),
    ("v1 timing/livetiming-lite", "v1", "/motogp/v1/timing-gateway/livetiming-lite", 200),
    ("v1 timing/live-standing", "v1", "/motogp/v1/timing-gateway/live-standing", 200),
    ("v1 sportsdata/rider-stats", "v1", f"/motogp/v1/sportsdata-gateway/riders/pulse/statistics?rider_id={RIDER_MM93_UUID}&show_career=true", 200),
    ("v1 sportsdata/event-timeline", "v1", "/motogp/v1/sportsdata-gateway/events/pulse/event-timeline?season=2026&shortname=VAL&category=MotoGP", 200),
]


def probe(name: str, version: str, path: str, expected: int) -> CheckResult:
    url = BASE + path
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    t0 = time.monotonic()
    note: str | None = None
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            resp.read(256)
    except urllib.error.HTTPError as err:
        status = err.code
        snippet = err.read(256).decode("utf-8", errors="replace").strip() if err.fp else ""
        if status == 410 or status != expected:
            note = snippet[:140]
    except Exception as err:
        status = -1
        note = str(err)[:140]
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    return CheckResult(
        name=name,
        version=version,
        path=path,
        expected_status=expected,
        actual_status=status,
        ok=(status == expected),
        latency_ms=elapsed_ms,
        note=note,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Polite live drift-check for MotoGP Pulselive API.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report to stdout")
    args = parser.parse_args()

    results: list[CheckResult] = []
    for idx, (name, version, path, expected) in enumerate(CHECKS):
        if idx > 0:
            time.sleep(DELAY_SEC)
        res = probe(name, version, path, expected)
        results.append(res)
        if res.actual_status == 429:
            break

    all_ok = all(r.ok for r in results) and len(results) == len(CHECKS)

    if args.json:
        print(json.dumps({"ok": all_ok, "results": [asdict(r) for r in results]}, indent=2))
    else:
        for r in results:
            badge = "PASS" if r.ok else "FAIL"
            extra = f"  ({r.note})" if r.note else ""
            print(f"[{badge}] {r.version:<2} {r.actual_status:>3}/{r.expected_status:<3} {r.latency_ms:>4}ms  {r.name}{extra}")
        passed = sum(1 for r in results if r.ok)
        print(f"\nSummary: {passed}/{len(CHECKS)} checks matched expected status.")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
