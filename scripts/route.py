#!/usr/bin/env python3
"""Deterministic task -> model/effort tier router for relay-team.

Usage:
  python3 scripts/route.py --category feature --risk medium --files 3 --quota 60
  python3 scripts/route.py --category debug --risk medium --flaky --json
  python3 scripts/route.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys

TIER_META = {
    "T1": {"name": "Fast", "effort": "low", "weight": 1},
    "T2": {"name": "Balanced", "effort": "medium", "weight": 4},
    "T3": {"name": "Deep", "effort": "high", "weight": 12},
}

CATEGORY_ROLES = {
    "search": ["scout"],
    "summarize": ["summarizer"],
    "docs": ["docs"],
    "boilerplate": ["builder"],
    "tests": ["tester", "verifier"],
    "feature": ["builder", "tester"],
    "debug": ["debugger", "tester"],
    "architecture": ["architect", "reviewer"],
    "review": ["reviewer"],
    "integrate": ["builder", "verifier"],
}

MATRIX = {
    "search": {"low": "T1", "medium": "T1", "high": "T2"},
    "summarize": {"low": "T1", "medium": "T1", "high": "T1"},
    "docs": {"low": "T1", "medium": "T2", "high": "T2"},
    "boilerplate": {"low": "T1", "medium": "T2", "high": "T2"},
    "tests": {"low": "T1", "medium": "T2", "high": "T2"},
    "feature": {"low": "T2", "medium": "T2", "high": "T3"},
    "debug": {"low": "T2", "medium": "T2", "high": "T3"},
    "architecture": {"low": "T2", "medium": "T3", "high": "T3"},
    "review": {"low": "T2", "medium": "T3", "high": "T3"},
    "integrate": {"low": "T2", "medium": "T2", "high": "T3"},
}

TIERS = ["T1", "T2", "T3"]


def recommend(
    category: str,
    risk: str = "medium",
    files: int = 1,
    disjoint: bool = True,
    flaky: bool = False,
    quota: int | None = None,
    failures: int = 0,
) -> dict:
    if category not in MATRIX:
        raise ValueError(f"Unknown category: {category}. Choose from: {', '.join(MATRIX)}")
    if risk not in ("low", "medium", "high"):
        raise ValueError("risk must be low, medium, or high")
    if isinstance(files, bool) or not isinstance(files, int) or files < 1:
        raise ValueError("files must be an integer >= 1")
    if isinstance(failures, bool) or not isinstance(failures, int) or failures < 0:
        raise ValueError("failures must be an integer >= 0")
    if quota is not None and (isinstance(quota, bool) or not isinstance(quota, int) or not (0 <= quota <= 100)):
        raise ValueError("quota must be an integer between 0 and 100")

    tier = MATRIX[category][risk]
    notes: list[str] = []
    action = "run"

    # Only non-deterministic debugging escalates on --flaky (matches EFFORT-ROUTING.md)
    if flaky and category == "debug" and risk in ("medium", "high") and tier == "T2":
        tier = "T3"
        notes.append("Routed to T3 because debug issue is flaky/non-deterministic.")

    low_quota_throttle = quota is not None and quota < 20 and risk != "high"

    # Unified escalation policy: 1 same-tier retry, max 1 tier escalation (3 total attempts -> hard stop).
    if failures >= 3:
        action = "hard-stop"
        notes.append("Reached 3 attempts (initial + 1 retry + 1 escalation): hard stop and ask the user.")
    elif failures == 2:
        if low_quota_throttle and tier == "T2":
            action = "pause-for-quota"
            notes.append("Quota < 20% blocks automatic T2 -> T3 escalation on non-high-risk work; ask user or wait for reset.")
        else:
            idx = min(len(TIERS) - 1, TIERS.index(tier) + 1)
            if TIERS[idx] != tier:
                notes.append(f"Escalated {tier} -> {TIERS[idx]} after 2 failed gate attempts (final automatic attempt).")
                tier = TIERS[idx]
            else:
                action = "hard-stop"
                notes.append("Already at T3 after 2 failed gate attempts: hard stop and ask the user.")
    elif failures == 1:
        notes.append(f"Retry once at {tier} with exact failing output before escalating.")

    # Quota throttling before topology/parallel_cap selection
    if quota is not None and quota < 20 and tier == "T3" and risk != "high" and failures < 2:
        tier = "T2"
        notes.append("Quota < 20%: kept at T2 for non-high-risk task.")

    if files <= 1:
        topology = "solo" if category in ("search", "summarize", "docs", "boilerplate") else "pipeline"
        parallel_cap = 1
    elif quota is not None and quota < 20:
        topology = "pipeline"
        parallel_cap = 1
        notes.append("Quota < 20%: switched to sequential pipeline (parallel_cap=1).")
    elif files <= 5 and disjoint:
        topology = "disjoint-fan-out"
        parallel_cap = min(files, 4)
    elif files > 5 and disjoint and category in ("docs", "boilerplate", "tests"):
        topology = "sharded-batch"
        parallel_cap = 4
    else:
        topology = "pipeline"
        parallel_cap = 1
        if files > 5 and disjoint:
            notes.append("More than 5 non-batch files: serialized into staged pipeline.")

    if quota is not None and 20 <= quota < 45:
        parallel_cap = min(parallel_cap, 2)
        notes.append("Quota 20-44%: capped parallel workers at 2; reserve T3 for blockers.")

    meta = TIER_META[tier]
    return {
        "category": category,
        "risk": risk,
        "action": action,
        "tier": tier,
        "tier_name": meta["name"],
        "effort": meta["effort"],
        "tier_cost_weight": meta["weight"],
        "topology": topology,
        "parallel_cap": parallel_cap,
        "suggested_roles": CATEGORY_ROLES[category],
        "max_same_tier_retries": 1,
        "max_escalations": 1,
        "notes": notes,
    }


def self_test() -> int:
    assert recommend("search", "low", files=1)["tier"] == "T1"
    assert recommend("search", "low", files=1)["topology"] == "solo"
    r_feat = recommend("feature", "medium", files=3, disjoint=True)
    assert r_feat["topology"] == "disjoint-fan-out" and r_feat["parallel_cap"] == 3
    assert recommend("debug", "medium", flaky=True)["tier"] == "T3"
    assert recommend("docs", "low", flaky=True)["tier"] == "T1"
    assert recommend("feature", "medium", failures=2)["tier"] == "T3"
    assert recommend("feature", "medium", failures=3)["action"] == "hard-stop"
    r_low_q_esc = recommend("feature", "medium", failures=2, quota=10)
    assert r_low_q_esc["action"] == "pause-for-quota" and r_low_q_esc["tier"] == "T2"
    r_low_q = recommend("feature", "medium", files=4, disjoint=True, quota=15)
    assert r_low_q["topology"] == "pipeline" and r_low_q["parallel_cap"] == 1
    r_mid_q = recommend("boilerplate", "low", files=8, disjoint=True, quota=30)
    assert r_mid_q["topology"] == "sharded-batch" and r_mid_q["parallel_cap"] == 2
    assert "builder" in recommend("feature", "high")["suggested_roles"]
    for kwargs in ({"quota": 150}, {"quota": -1}, {"files": 0}, {"failures": -2}):
        try:
            recommend("feature", **kwargs)
            raise AssertionError(f"Expected ValueError for {kwargs}")
        except ValueError:
            pass
    print("route.py self-test: 12/12 assertions passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="relay-team task -> model/effort router")
    parser.add_argument("--category", choices=sorted(MATRIX.keys()), help="Task category")
    parser.add_argument("--risk", default="medium", choices=["low", "medium", "high"], help="Risk level")
    parser.add_argument("--files", type=int, default=1, help="Number of files touched (>= 1)")
    parser.add_argument("--shared", action="store_true", help="Files overlap / are not disjoint")
    parser.add_argument("--flaky", action="store_true", help="Issue is non-deterministic / flaky")
    parser.add_argument("--quota", type=int, default=None, help="Remaining 5-hour quota percentage (0-100)")
    parser.add_argument("--failures", type=int, default=0, help="Prior failed gate attempts (>= 0)")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    parser.add_argument("--self-test", action="store_true", help="Run built-in assertions")
    args = parser.parse_args()

    if args.self_test:
        return self_test()
    if not args.category:
        parser.error("--category is required unless --self-test is used")

    result = recommend(
        category=args.category,
        risk=args.risk,
        files=args.files,
        disjoint=not args.shared,
        flaky=args.flaky,
        quota=args.quota,
        failures=args.failures,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Action:       {result['action']}")
        print(f"Tier:         {result['tier']} ({result['tier_name']}, effort={result['effort']})")
        print(f"Cost weight:  ~{result['tier_cost_weight']}x")
        print(f"Topology:     {result['topology']} (parallel_cap={result['parallel_cap']})")
        print(f"Roles:        {', '.join(result['suggested_roles'])}")
        for n in result["notes"]:
            print(f"Note:         {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
