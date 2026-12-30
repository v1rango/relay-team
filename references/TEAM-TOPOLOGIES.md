# Team Topologies

Pick the smallest topology that matches the task's dependency graph.

## 1. Solo (No Team)
Use when work touches 1 file, takes 1–2 calls, or has zero parallel benefit.
- Overhead of briefing a subagent > cost of doing it yourself.

## 2. Parallel Scout → Lead Build
Best for: unfamiliar codebase before making a small, surgical edit.
```
Lead
 ├── Scout A (T1) — inspect backend routes
 ├── Scout B (T1) — inspect frontend state
 └── Scout C (T1) — inspect tests
Lead synthesizes map → edits directly → runs tests.
```
**Token win:** keeps 30k+ tokens of raw file reads out of the Lead's context.

## 3. Research → Build → Verify Pipeline
Best for: single well-defined feature with clear risk.
```
Scout (T1) ──map──► Builder (T2) ──diff + tests──► Verifier (T1/T2)
```
The `Verifier` is **read-only** relative to source code: it runs tests, checks edge cases, and reports pass/fail with evidence.

## 4. Disjoint Fan-Out Builders
Best for: 2–5 independent modules or files with zero overlap.
```
Lead (plan + ownership contract)
 ├── Builder A (T2) — owns src/a/*
 ├── Builder B (T2) — owns src/b/*
 └── Builder C (T2) — owns tests/*
Lead integrates → runs full gate.
```
**Rule:** if two workers might touch the same file, put them in sequence or assign one owner.

## 5. Sharded Batch
Best for: identical transformation across N files/items (e.g., migrating 12 configs or translating 6 locales).
```
Lead splits into 3–4 balanced shards
 ├── Worker 1 (T1) — items 1..4
 ├── Worker 2 (T1) — items 5..8
 └── Worker 3 (T1) — items 9..12
```
Use a single shared brief template + per-worker slice list.

## 6. Adversarial Debug (War Room)
Best for: stubborn bugs where the first fix failed.
```
 ├── Debugger A (T2) — test hypothesis 1 (repro-first)
 └── Debugger B (T3) — trace root cause independently
Lead picks the hypothesis backed by a failing-then-passing test.
```
Always kill or dismiss losing experiments and keep only the minimal verified fix.
