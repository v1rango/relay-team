# Changelog

## 0.1.1 — 2026-12-30
- Resolved `failures >= 2` vs `quota < 20%` escalation bounce with explicit `pause-for-quota` action.
- Scoped `--flaky` escalation to `debug` tasks, unified retry/escalation/hard-stop policy and `45%/20%` quota thresholds across docs and CLI.
- Added strict integer range validation, category-aware `suggested_roles`, tightened `parallel_cap`, clarified illustrative benchmark note, and added `.gitignore`.

## 0.1.0 — 2026-12-30
- Initial release of **relay-team** agent orchestration skill.
- Added core protocol in `SKILL.md` (`TRIAGE → ROUTE → BRIEF → EXECUTE → GATE → INTEGRATE → REPORT`).
- Added 5 reference guides: `EFFORT-ROUTING.md`, `TEAM-TOPOLOGIES.md`, `BRIEF-TEMPLATES.md`, `TOKEN-BUDGET.md`, and `EXAMPLES.md`.
- Added deterministic CLI router `scripts/route.py` with quota-aware throttling and built-in self-tests.
- Added `scripts/validate.sh`, `docs/benchmark.md`, workflow preview, and animated `assets/demo.gif`.
