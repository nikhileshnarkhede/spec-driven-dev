#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
git config user.email eval@example.com
git config user.name eval
mkdir -p "$(dirname 'Complete spec/adder.md')"
cat > 'Complete spec/adder.md' <<'CDD_EOF'
# Adder

## 1. Add

`add(a, b)` returns the sum of two integers. It raises `TypeError` when either argument is not an `int` (a `bool` counts as not an `int`).
CDD_EOF
mkdir -p "$(dirname 'spec/INDEX.md')"
cat > 'spec/INDEX.md' <<'CDD_EOF'
# Sub-spec index

| # | Title | Folder | Depends on | Status |
|---|---|---|---|---|
| 01 | Add | spec/01-add/ | none | not-started |
CDD_EOF
mkdir -p "$(dirname 'spec/CONVENTIONS.md')"
cat > 'spec/CONVENTIONS.md' <<'CDD_EOF'
# Conventions

- C1 Errors: invalid input raises the documented exception with a message naming the argument.
- C9 Tests: the implementer's tests live in `tests/test_<module>.py`; `tests/test_subspec_NN_<slug>.py` belongs to the independent test writer.

## Hazard register

- HZ1 Silent coercion: a value of the wrong type is converted instead of refused.
CDD_EOF
mkdir -p "$(dirname 'spec/HANDOFFS.md')"
cat > 'spec/HANDOFFS.md' <<'CDD_EOF'
# Handoffs

| ID | From | To | Obligation | Status |
|---|---|---|---|---|
CDD_EOF
mkdir -p "$(dirname 'spec/01-add/sub-spec.md')"
cat > 'spec/01-add/sub-spec.md' <<'CDD_EOF'
# 01 — Add

Depends on: none
Open questions: none

<!-- source: §1 Add -->
`add(a, b)` returns the sum of two integers. It raises `TypeError` when either argument is not an `int` (a `bool` counts as not an `int`).
CDD_EOF
mkdir -p "$(dirname 'spec/01-add/contract.md')"
cat > 'spec/01-add/contract.md' <<'CDD_EOF'
# Contract — 01 Add

## Scope
- Builds `adder.add`. Nothing else.
- Estimated size: ~15 source lines

## Ownership
- none

## Decisions
- D1 [open] Is a `bool` an `int` here? Options: refuse it, or accept it as 0/1.

## Interfaces
- `adder.add(a: int, b: int) -> int`, raises `TypeError` naming the bad argument. Example: `add(2, 3)` returns `5`.

## Acceptance checks
- AC1 [§1 Add] given `a=2, b=3` when `add` is called then it returns `5`.
- AC2 [D1] given `a=True, b=1` when `add` is called then it raises `TypeError` whose message contains `a`.

### Robustness
- AC3 [HZ1] given `a="2", b=3` when `add` is called then it raises `TypeError`; no conversion happens.

## Risks
- R1 [HZ1] a string or float must not be converted; AC3 checks it.

## Incoming handoffs
- none

## Late decisions
- none
CDD_EOF
mkdir -p "$(dirname 'spec/01-add/test-report.md')"
cat > 'spec/01-add/test-report.md' <<'CDD_EOF'
# Test report — sub-spec 01: Add

## Verification
_not yet run_

## Review
_not yet run_

## Review resolutions
CDD_EOF
mkdir -p "$(dirname '.gitignore')"
cat > '.gitignore' <<'CDD_EOF'
CLAUDE.md
CLAUDE.local.md
.claude/
__pycache__/
CDD_EOF
git add -A && git commit -q -m 'baseline: spec split'
