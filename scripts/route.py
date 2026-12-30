#!/usr/bin/env python3
"""Deterministic task -> model/effort tier router for relay-team.

Usage:
  python3 scripts/route.py --category feature --risk medium --files 3 --quota 60
  python3 scripts/route.py --category debug --risk high --flaky --json
  python3 scripts/route.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys

TIER_META = {
    "T1": {"name": "Fast", "effort": "low", "cost_weight": 1, "roles": ["scout", "summarizer", "verifier"]},
    "T2": {"name": "Balanced", "effort": "medium", "cost_weight": 4, "roles": ["builder", "tester", "docs"]},
    "T3": {"name": "Deep", "effort": "high", "cost_weight": 12, "roles": ["architect", "debugger", "reviewer"]},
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

    tier = MATRIX[category][risk]
    notes: list[str] = []

    if flaky and tier == "T2":
        tier = "T3"
        notes.append("Escalated to T3 because the issue is flaky/non-deterministic.")

    # Escalation ladder: 1 retry same tier, escalate after 2 failures.
    if failures >= 2:
        idx = min(len(TIERS) - 1, TIERS.index(tier) + 1)
        if TIERS[idx] != tier:
            notes.append(f"Escalated {tier} -> {TIERS[idx]} after {failures} failed gate attempts.")
            tier = TIERS[idx]
        else:
            notes.append("Already at T3 after repeated failures: hard stop and ask the user.")
    elif failures == 1:
        notes.append(f"Retry once at {tier} with exact failing output before escalating.")

    # Topology selection
    if files <= 1:
        topology = "solo" if category in ("search", "summarize", "docs", "boilerplate") else "pipeline"
    elif files <= 5 and disjoint:
        topology = "disjoint-fan-out"
    elif files > 5 and disjoint and category in ("docs", "boilerplate", "tests"):
        topology = "sharded-batch"
    else:
        topology = "pipeline"

    # Quota-aware throttling (e.g. fed by CapWatch)
    parallel_cap = 4 if topology in ("disjoint-fan-out", "sharded-batch") else 1
    if quota is not None:
        if quota < 20:
            parallel_cap = 1
            if tier == "T3" and risk != "high":
                tier = "T2"
                notes.append("Quota < 20%: throttled T3 -> T2 and switched to sequential mode.")
            else:
                notes.append("Quota < 20%: switched to sequential mode (parallel_cap=1).")
        elif quota < 45:
            parallel_cap = min(parallel_cap, 2)
            notes.append("Quota 20-44%: capped parallel workers at 2; reserve T3 for blockers.")

    meta = TIER_META[tier]
    return {
        "category": category,
        "risk": risk,
        "tier": tier,
        "tier_name": meta["name"],
        "effort": meta["effort"],
        "relative_cost": meta["cost_weight"],
        "topology": topology,
        "parallel_cap": parallel_cap,
        "suggested_roles": meta["roles"],
        "max_same_tier_retries": 1,
        "hard_stop_after_escalations": 2,
        "notes": notes,
    }


def self_test() -> int:
    assert recommend("search", "low", files=1)["tier"] == "T1"
    assert recommend("search", "low", files=1)["topology"] == "solo"
    assert recommend("feature", "medium", files=3, disjoint=True)["topology"] == "disjoint-fan-out"
    assert recommend("debug", "medium", flaky=True)["tier"] == "T3"
    assert recommend("feature", "medium", failures=2)["tier"] == "T3"
    r_low_q = recommend("feature", "medium", files=4, disjoint=True, quota=15)
    assert r_low_q["parallel_cap"] == 1
    r_mid_q = recommend("boilerplate", "low", files=8, disjoint=True, quota=30)
    assert r_mid_q["topology"] == "sharded-batch"
    assert r_mid_q["parallel_cap"] == 2
    assert recommend("architecture", "high")["tier"] == "T3"
    print("route.py self-test: 9/9 assertions passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="relay-team task -> model/effort router")
    parser.add_argument("--category", choices=sorted(MATRIX.keys()), help="Task category")
    parser.add_argument("--risk", default="medium", choices=["low", "medium", "high"], help="Risk level")
    parser.add_argument("--files", type=int, default=1, help="Number of files touched")
    parser.add_argument("--shared", action="store_true", help="Files overlap / are not disjoint")
    parser.add_argument("--flaky", action="store_true", help="Issue is non-deterministic / flaky")
    parser.add_argument("--quota", type=int, default=None, help="Remaining 5-hour quota percentage (0-100)")
    parser.add_argument("--failures", type=int, default=0, help="Prior failed gate attempts")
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
        print(f"Tier:         {result['tier']} ({result['tier_name']}, effort={result['effort']})")
        print(f"Cost weight:  ~{result['relative_cost']}x")
        print(f"Topology:     {result['topology']} (parallel_cap={result['parallel_cap']})")
        print(f"Roles:        {', '.join(result['suggested_roles'])}")
        for n in result["notes"]:
            print(f"Note:         {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
