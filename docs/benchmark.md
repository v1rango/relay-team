# Benchmark: Single Heavy Agent vs `relay-team`

> **Note:** Illustrative **cost-model calculation** (not a live measured trace) based on the tier weights in `scripts/route.py` (`T1 = 1×`, `T2 = 4×`, `T3 = 12×`) and zero coordination overhead. Replace with measured runs as you benchmark across runtimes.

## Scenario A: Multi-Language Feature Across 3 Files
- **Single `T3 / high` agent:**
  - Exploration + planning + edits + test fixes + summary all run at `12×`.
  - Estimated relative cost: `~100` cost units (baseline).
- **`relay-team` (`T1` Scout + 2× `T2` parallel Builders + `T1` Verifier):**
  - Normalized across 100 token units split by phase (`20 / 8 / 52 / 20`):

| Strategy | Scout (20%) | Plan (8%) | Build (52%) | Verify (20%) | Weighted Cost Index | Relative Cost |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Single `T3 (high)` | `T3` (12×) | `T3` (12×) | `T3` (12×) | `T3` (12×) | `1200` | **1.00×** |
| Single `T2 (medium)` | `T2` (4×) | `T2` (4×) | `T2` (4×) | `T2` (4×) | `400` | **0.33×** |
| **`relay-team` (normal)** | `T1` (1×) | `T2` (4×) | `T2` (4×) | `T1` (1×) | `280` | **0.23×** |
| **`relay-team` (high-risk escalation)** | `T1` (1×) | `T3` (12×) | `T2` (4×) | `T1` (1×) | `344` | **0.29×** |

## Key Takeaways
- Even in the **high-risk escalated** case, keeping scouting and verification on `T1` and bounded building on `T2` delivers **~71% lower relative compute cost** than running every step at `T3 / high`.
- Disjoint parallel fan-out also cuts wall-clock duration when editing 2–5 independent files.
- Tier weights (`1 / 4 / 12`) are inspectable via `scripts/route.py --category <cat> --risk <risk> --files <n> --json`; phase split (`20/8/52/20`) is illustrative only.
