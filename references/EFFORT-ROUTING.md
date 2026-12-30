# Effort & Model Routing Matrix

Choose the **lowest tier** that can clear the task's verification gate reliably. Every unnecessary `high` call burns quota and slows down the whole team.

## Tier Definitions (Vendor-Neutral)

| Tier | Effort | Speed | Cost | Model Examples |
| :--- | :--- | :--- | :--- | :--- |
| **T1 — Fast** | `low` | Very fast | 1× | Fast/lite models (`flash`, `haiku`, `mini`) |
| **T2 — Balanced** | `medium` | Balanced | ~3–5× | Standard coding models (`sonnet`, `pro`, `codex-medium`) |
| **T3 — Deep** | `high` | Slower | ~10–20× | Reasoning/flagship models (`opus`, `o3`/`high`, `pro-high`) |

## Task × Risk Routing Table

| Task Category | Low Risk | Medium Risk | High Risk (Auth/DB/Money/Concurrency) |
| :--- | :---: | :---: | :---: |
| Codebase search & file mapping | `T1` | `T1` | `T2` |
| Log / diff summarization | `T1` | `T1` | `T1` |
| Docs, README, translations, comments | `T1` | `T2` | `T2` |
| Boilerplate & repetitive sharded edits | `T1` | `T2` | `T2` |
| Unit tests for existing behavior | `T1` | `T2` | `T2` |
| Scoped feature implementation | `T2` | `T2` | `T3` |
| Bug fix with clear repro & stack trace | `T2` | `T2` | `T3` |
| Bug fix without repro (flaky / race) | `T2` | `T3` | `T3` |
| Architecture / API / schema design | `T2` | `T3` | `T3` |
| Independent code / security review | `T2` | `T3` | `T3` |
| Final integration & merge conflict fix | `T2` | `T2` | `T3` |

## Escalation Ladder (Evidence-Driven)

```
Attempt 1 (routed tier)
   ├─ Gate PASS  → Done.
   └─ Gate FAIL  → Retry once on SAME tier with exact error output.
                      ├─ Gate PASS  → Done.
                      └─ Gate FAIL  → Escalate +1 tier with compact failure digest.
                                         ├─ Gate PASS  → Done.
                                         └─ Gate FAIL  → Hard stop. Report blocker to user.
```

### Compact Failure Digest (passed on escalation)
Never forward the full failed conversation. Send only:
- What was attempted (1–2 lines)
- Exact failing command & error snippet (≤ 20 lines)
- What is already ruled out (bullets)
- Exact gate required to pass

## Quota-Aware Throttling

When live quota telemetry is available (e.g., from CapWatch):
- **≥ 45% remaining**: normal routing (`T1` / `T2` / `T3`).
- **20%–44% remaining**: prefer `T1`/`T2`; reserve `T3` strictly for blockers and high-risk gates.
- **< 20% remaining**: collapse parallel fan-out to sequential, use `T1` for all reading, avoid speculative refactors.
