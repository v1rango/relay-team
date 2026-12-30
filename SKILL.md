---
name: relay-team
description: Orchestrate subagent teams with model/effort routing, test-gated stages, compact briefs, and strict token budgets. Use when delegating multi-part work, planning parallel or pipelined subagents, managing retries/escalations, or keeping an agent team fast and token-efficient.
---

# relay-team

An orchestration protocol for AI coding agents acting as a **team lead**. It teaches a lead agent how to split work, spawn the right subagents at the right **model & effort tier**, enforce **test-gated stages**, and prevent token waste and retry loops.

Works with any multi-agent runtime (Antigravity, Claude Code, Codex, OpenCode, or custom runners) because it defines **roles and effort tiers**, not vendor lock-in names.

## Core Loop

```
TRIAGE → ROUTE → BRIEF → EXECUTE → GATE (verify) → INTEGRATE → REPORT
```

Never skip `GATE`. A subagent claiming "done" without verifiable evidence (test output, exit code, diff check, or concrete citation) is **not done**.

## 1. Triage: Should You Delegate?

Do **not** spawn a subagent for work you can finish cleanly in 1–2 tool calls.

| Signal | Action |
| :--- | :--- |
| Single file edit, quick lookup, trivial question | Do it directly (no subagent) |
| 2–5 independent searches or reads that clutter context | Spawn parallel `scout` workers (`low`) |
| Independent edits across disjoint files/modules | Spawn parallel `builder` workers (`medium`) with explicit file ownership |
| Risky architecture, security, or cross-cutting bug | Start with a `scout` (`low`), plan yourself (`high`), then delegate bounded `builder` + `verifier` |

See `references/TEAM-TOPOLOGIES.md` for standard team shapes.

## 2. Effort Routing (Start Low, Escalate on Evidence)

Assign every subtask to the **lowest tier** that can reliably pass its verification gate:

| Tier | Effort | Use For | Typical Roles |
| :--- | :--- | :--- | :--- |
| **T1 — Fast** | `low` | File search, log scanning, summarizing, formatting, simple boilerplate, running read-only checks | `scout`, `summarizer` |
| **T2 — Balanced** | `medium` | Implementing a scoped feature, writing unit tests, localized bug fix, refactors inside known boundaries | `builder`, `tester`, `docs` |
| **T3 — Deep** | `high` | Architecture design, ambiguous debugging, concurrency/security review, conflict resolution, final audit | `architect`, `debugger`, `reviewer` |

Use `python3 scripts/route.py` when scoring ambiguous tasks. See `references/EFFORT-ROUTING.md` for the full matrix.

### Escalation Ladder

1. Run subtask at its routed tier (e.g., `T1` or `T2`).
2. Check the **Gate** (tests, linter, build, or acceptance criteria).
3. **If failed once** with a clear local error → send the exact error back to the *same* worker (1 retry, same tier).
4. **If failed twice** on the same subtask → **escalate one tier** (max **1 tier escalation** per subtask: initial → 1 retry → 1 escalated attempt) with a **compact failure digest**. If quota < 20% on a non-high-risk task, pause and ask the user instead of silently escalating to `T3`.
5. **Hard stop after 3 total attempts** → pause and ask the user with the concrete blocker, attempted fixes, and options.

## 3. Compact Brief Contract

Every subagent brief must answer 5 items in under ~15 lines:

1. **Goal**: one sentence describing the outcome.
2. **Owns**: exact files/directories the worker may read or edit (disjoint across parallel writers!).
3. **Do NOT touch**: boundaries to prevent merge conflicts and scope creep.
4. **Done gate**: exact command or evidence required before reporting back.
5. **Return format**: short structured summary (files changed, gate result, blockers, ≤ 10 bullets).

Copy-paste templates live in `references/BRIEF-TEMPLATES.md`.

## 4. Test-Gated Stages

Advance a team only when the current stage's gate is green:

| Stage | Exit Gate |
| :--- | :--- |
| **1. Scout / Plan** | File map, constraints, and disjoint ownership list agreed |
| **2. Build** | Each builder's targeted check/test passes and diff stays inside owned paths |
| **3. Verify** | Independent `verifier` runs full test suite / build / smoke check without editing source |
| **4. Integrate** | Lead merges/reviews diffs, checks no temp files or stale debug hooks remain |
| **5. Report** | Concise final summary citing actual outputs and verified checks |

## 5. Token Budget Rules

- **Never forward raw logs or full files** between agents; pass paths + line ranges + concise findings.
- **Reuse an idle worker** for follow-ups on the same context instead of spawning a fresh worker.
- **Cap parallel fan-out** at 3–5 workers unless sharding uniform independent items.
- **Reserve `T3 / high`** for planning, hard debugging, and final verification — never for bulk reading or mechanical edits.
- **Respect live quotas** (for example via [CapWatch](https://github.com/v1rango/capwatch)): cap parallel workers at 2 when remaining quota is 20–44%, and switch to sequential mode (avoiding automatic `T3` escalations on non-high-risk tasks) below 20%.

Full budget policies and return schemas live in `references/TOKEN-BUDGET.md`.

## Reference Map

- `references/EFFORT-ROUTING.md` — task × risk × ambiguity matrix and escalation ladder
- `references/TEAM-TOPOLOGIES.md` — proven multi-agent patterns
- `references/BRIEF-TEMPLATES.md` — copy-paste briefs for each role
- `references/TOKEN-BUDGET.md` — budget guardrails, context hygiene, loop breakers
- `references/EXAMPLES.md` — worked end-to-end orchestration traces
- `scripts/route.py` — deterministic task-to-tier CLI helper
- `scripts/validate.sh` — skill integrity & CLI test suite
