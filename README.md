<div align="center">

# relay-team

**An open-source Agent Skill that teaches AI coding agents how to run subagent teams, route model/effort tiers, enforce test-gated stages, and cut token waste.**

Vendor-neutral · Test-gated · Token-aware · Zero dependencies

<p>
  <img alt="Version" src="https://img.shields.io/badge/version-0.1.1-0a0a0a?style=flat-square" />
  <img alt="Skill" src="https://img.shields.io/badge/Agent%20Skill-SKILL.md-0a0a0a?style=flat-square" />
  <img alt="Python" src="https://img.shields.io/badge/CLI-Python%203.10%2B-0a0a0a?style=flat-square" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-0a0a0a?style=flat-square" />
</p>

<img src="assets/demo.gif" alt="relay-team workflow animation" width="760" />

</div>

---

## Why `relay-team`?

Most multi-agent prompts fail in one of two ways:
1. They spawn expensive **`high`-effort** models to do mechanical file searches and boilerplate edits.
2. They let parallel subagents edit overlapping files without a verification gate, causing merge conflicts and retry loops.

`relay-team` gives any lead agent a crisp, battle-tested protocol:

```
TRIAGE → ROUTE → BRIEF → EXECUTE → GATE (verify) → INTEGRATE → REPORT
```

- **Start Low, Escalate on Evidence** — Route searches/verification to `T1 (low)`, scoped edits to `T2 (medium)`, and reserve `T3 (high)` strictly for architecture, flaky debugging, and high-risk audits.
- **Disjoint Ownership** — Every brief names exact owned files and forbidden paths so parallel builders never collide.
- **Test-Gated Stages** — A worker is never "done" until an exact command or verification check passes.
- **Quota-Aware Throttling** — Integrates cleanly with live quota tools like [CapWatch](https://github.com/v1rango/capwatch) (auto-throttling fan-out when 5-hour quota dips below 45% / 20%).

---

## Estimated Cost Efficiency

Based on the tier weights in `scripts/route.py` (`T1 = 1×`, `T2 = 4×`, `T3 = 12×`) across a typical `20 / 8 / 52 / 20` token split (Scout / Plan / Build / Verify):

| Strategy | Weighted Cost Index | Relative Cost |
| :--- | :---: | :---: |
| Single `T3 (high)` agent | `1200` | **1.00×** |
| Single `T2 (medium)` agent | `400` | **0.33×** |
| **`relay-team` (high-risk escalation)** | `344` | **0.29×** |
| **`relay-team` (standard routed team)** | `280` | **0.23×** |

See [docs/benchmark.md](docs/benchmark.md) for the full breakdown.

---

## Quick Start

### 1. Use as an Agent Skill
Copy or symlink the `relay-team/` folder into your agent's skills directory (for example, `~/.gemini/config/skills/relay-team` or `~/.claude/skills/relay-team`).

### 2. Run the Deterministic Router CLI
```bash
python3 scripts/route.py --category feature --risk medium --files 3 --quota 60
```

Example output:
```text
Tier:         T2 (Balanced, effort=medium)
Cost weight:  ~4x
Topology:     disjoint-fan-out (parallel_cap=4)
Roles:        builder, tester, docs
```

Simulate a flaky bug after 2 failed gate attempts:
```bash
python3 scripts/route.py --category debug --risk medium --flaky --failures 2 --json
```

### 3. Validate the Skill
```bash
bash scripts/validate.sh
```

---

## Structure

```text
relay-team/
├── SKILL.md                      # Core orchestration protocol (agent-facing)
├── references/
│   ├── EFFORT-ROUTING.md         # Task × risk matrix, escalation ladder, quota throttling
│   ├── TEAM-TOPOLOGIES.md        # Solo, Scout→Build, Pipeline, Fan-out, Sharded, War Room
│   ├── BRIEF-TEMPLATES.md        # Compact copy-paste briefs for every role
│   ├── TOKEN-BUDGET.md           # Budget shares, compression rules, loop breakers
│   └── EXAMPLES.md               # Worked end-to-end orchestration traces
├── scripts/
│   ├── route.py                  # Dependency-free CLI router + self-tests
│   └── validate.sh               # Integrity & CLI test runner
├── docs/
│   └── benchmark.md              # Tier cost-model comparison
├── assets/
│   ├── overview.png
│   └── demo.gif
├── CHANGELOG.md
└── LICENSE
```

---

## Related Projects by `v1rango`

- **[CapWatch](https://github.com/v1rango/capwatch)** — Minimal corner bar displaying live 5-hour & weekly quotas of your coding agents.
- **baton-skill** — Session handoff & continuity skill for AI coding agents.

---

## License

[MIT](LICENSE)
