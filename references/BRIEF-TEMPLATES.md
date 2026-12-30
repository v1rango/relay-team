# Subagent Brief Templates

Keep every brief **under 15 lines**. Define ownership, boundaries, the exact verification gate, and the expected return shape.

## Scout (`T1 / low`, read-only)
```text
Role: Scout (<area>)
Goal: Map where <feature/bug> lives and how it is wired.
Scope: Read only inside <paths>. Do NOT edit files.
Questions:
1. Entry points & callers
2. Relevant tests / build commands
3. Gotchas or risks
Return (≤ 10 bullets): file paths with line numbers, exact command to test, and unknowns.
```

## Builder (`T2 / medium`, scoped writer)
```text
Role: Builder (<module>)
Goal: <one-sentence outcome>.
Owns (may edit): <exact file list>
Do NOT touch: <forbidden paths / shared configs>
Constraints: <style, API contract, no new deps unless listed>
Done gate: Run `<exact test/lint/build command>` and verify exit 0.
Return (≤ 10 bullets): files changed, behavior change, exact gate output summary, open risks.
```

## Verifier (`T1` or `T2`, read-only on source)
```text
Role: Verifier
Goal: Independently verify <change summary> against acceptance criteria.
Scope: Do NOT modify source files. Run commands only.
Checks:
1. <test command>
2. <edge case or smoke test>
3. Check `git status` / `git diff --stat` for leftover debug/temp files.
Return: PASS or FAIL + exact failing command/line if FAIL (≤ 12 lines).
```

## Reviewer (`T3 / high`, read-only)
```text
Role: Reviewer (architecture / security / diff audit)
Goal: Find high-impact bugs, regressions, security issues, or missed edge cases in <diff/files>.
Ignore: Formatting nits already handled by linters.
Return (sorted by severity):
- [HIGH|MED|LOW] path:line — issue + concrete fix suggestion (≤ 10 findings total).
```

## Escalation Brief (when retrying at +1 tier)
```text
Role: <role> (Escalated from <prev-tier> after 2 failed attempts)
Goal: <original goal>
Previous attempts: <1-2 lines summarizing what was tried>
Failing gate: `<command>`
Error excerpt: <≤ 20 lines, exact stderr/test failure>
Ruled out: <bullet list>
Done gate: `<command>` exits 0 with minimal diff inside <owned paths>.
```
