#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

fail() { echo "FAIL: $1" >&2; exit 1; }

echo "==> Checking required files"
for f in \
  SKILL.md \
  README.md \
  CHANGELOG.md \
  LICENSE \
  docs/benchmark.md \
  references/EFFORT-ROUTING.md \
  references/TEAM-TOPOLOGIES.md \
  references/BRIEF-TEMPLATES.md \
  references/TOKEN-BUDGET.md \
  references/EXAMPLES.md \
  scripts/route.py; do
  [[ -s "$f" ]] || fail "Missing or empty: $f"
done

echo "==> Checking SKILL.md YAML frontmatter"
head -n 1 SKILL.md | grep -q '^---$' || fail "SKILL.md missing opening frontmatter ---"
grep -q '^name: relay-team$' SKILL.md || fail "SKILL.md missing name: relay-team"
grep -q '^description: ' SKILL.md || fail "SKILL.md missing description"

echo "==> Checking referenced paths in SKILL.md"
while IFS= read -r ref; do
  [[ -e "$ref" ]] || fail "Broken reference in SKILL.md: $ref"
done < <(grep -oE '(references|scripts|docs)/[A-Za-z0-9._-]+' SKILL.md | sort -u)

echo "==> Running route.py self-tests"
python3 scripts/route.py --self-test

echo "==> Smoke testing route.py CLI output"
ROUTE_JSON="$(python3 scripts/route.py --category feature --risk medium --files 3 --quota 60 --json)"
python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); assert d["topology"]=="disjoint-fan-out"; assert d["parallel_cap"]==3' <<< "$ROUTE_JSON" \
  || fail "Unexpected route.py JSON output"

echo "PASS: relay-team validation succeeded"
