# Worked Examples

## Example 1: Feature Across 3 Independent Files
**Task:** Add `ru`, `tr`, `ja`, `zh` translations to a desktop app and update the tray menu + settings UI.

- **Triage:** 3 disjoint surfaces (`src/main.rs` tray labels, `ui/app.js` strings, `src/model.rs` validation) → **Disjoint Fan-Out**.
- **Routing:**
  - `Scout` (`T1 / low`) locates every place language codes are checked.
  - `Builder A` (`T2 / medium`) owns `src/model.rs` + `src/main.rs`.
  - `Builder B` (`T2 / medium`) owns `ui/app.js` + `ui/style.css`.
  - `Verifier` (`T1 / low`) runs `cargo test` and checks `git diff --stat`.
- **Result:** Lead never read full source files into its own context; parallel build cut wall-clock time ~45%; `T3` was never needed.

## Example 2: Stubborn Flaky Test (Escalation Ladder)
**Task:** Fix an intermittent race condition in a background refresh worker.

1. `Scout` (`T1 / low`) finds worker spawn site and test file → returns 5 lines.
2. `Builder` (`T2 / medium`) adds retry guard → `cargo test` passes 1/1, flaky test still fails 2/10.
3. Retry 1 (`T2 / medium`) with exact failure excerpt → still fails.
4. **Escalate to `T3 / high`** with compact failure digest (≤ 20 lines) → spots missing generation counter check (`place_gen`) and adds atomic guard.
5. `Verifier` (`T1 / low`) runs test 20× in a loop → 20/20 PASS.

**Why it saves tokens:** `T3` ran only on the final hard step with a 20-line digest, instead of exploring the repo from scratch.

## Example 3: Sharded Documentation Cleanup
**Task:** Rename an app across 10 files and update README.

- **Triage:** Mechanical, low risk → **Sharded Batch (`T1 / low`)** or **Solo** if < 5 edits.
- **Routing:** 1 grep call (Solo) finds 5 hits → Lead edits all 5 directly in parallel → runs `cargo test`.
- **Lesson:** Not every task deserves a team. Knowing *when not to spawn* is the biggest token saver of all.
