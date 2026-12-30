# Token Budget & Context Hygiene

Great orchestration optimizes **verified result per token**, not raw agent count.

## 1. Context Compression Rules
- **Summarize at boundaries:** every worker returns ≤ 10 bullets with file paths & line numbers — never full file dumps or raw 500-line logs.
- **Reference, don't duplicate:** write shared plans or large test outputs to a scratch file and pass the path instead of pasting text into 4 briefs.
- **Exclude noise:** always ignore `node_modules/`, `target/`, `dist/`, lockfiles, and generated assets unless explicitly relevant.

## 2. Budget Allocation Heuristic
Rough target share of tokens for a multi-step feature:

| Phase | Target Share | Typical Tier |
| :--- | :---: | :---: |
| Scout / Research | 15–20% | `T1 (low)` |
| Plan & Ownership | 5–10% | Lead (`T2/T3`) |
| Build (parallel/pipelined) | 45–55% | `T2 (medium)` |
| Verify & Audit | 15–20% | `T1/T2` (+ `T3` if high risk) |
| Final Report | ≤ 5% | Lead |

If **Scout** exceeds 30% of your budget, stop exploring and start building with a targeted test.

## 3. Loop Breakers
Trigger immediately when any of these happen:
- Same error repeats twice verbatim → **do not retry blindly**; change hypothesis or escalate one tier.
- Worker edits files outside its `Owns` list → stop, revert out-of-scope edits, tighten brief.
- Two workers touch the same file → serialize immediately; never ask two agents to merge mentally.
- Total retries + escalations for one subtask hits 3 → halt and escalate to the human with options.

## 4. Standard Return Envelope (Optional JSON)
For automated runners or benchmarks, require workers to end with:
```json
{
  "role": "builder",
  "tier": "T2",
  "status": "pass",
  "files_changed": ["src/auth.rs"],
  "gate_command": "cargo test auth",
  "gate_exit": 0,
  "blockers": []
}
```
