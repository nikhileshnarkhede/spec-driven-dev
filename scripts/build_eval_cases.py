"""Write the shell-based eval cases (cases that need a git repository) into evals/.

Each case gets the same small fixture project, built by its own scaffold.sh (the eval tool runs a
case's scaffold script in the empty workspace before the agent starts; scaffold scripts can't call
shared files, so the fixture is written into each one). Edit the fixture or the cases here and
re-run this script; evals/chat-refusal/ is hand-written and not touched.

    python scripts/build_eval_cases.py

The cases need a shell, so they run where the eval tool has an OS sandbox (Linux or WSL2):
    claude plugin eval . --scaffold --allow-tools Bash Write Edit --tag repo
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals"

# The fixture: a one-unit project already split by /dev-0-split, with the unit's code written.
FIXTURE = {
    "Complete spec/adder.md": """# Adder

## 1. Add

`add(a, b)` returns the sum of two integers. It raises `TypeError` when either argument is not an `int` (a `bool` counts as not an `int`).
""",
    "spec/INDEX.md": """# Sub-spec index

| # | Title | Folder | Depends on | Status |
|---|---|---|---|---|
| 01 | Add | spec/01-add/ | none | {status} |
""",
    "spec/CONVENTIONS.md": """# Conventions

- C1 Errors: invalid input raises the documented exception with a message naming the argument.
- C9 Tests: the implementer's tests live in `tests/test_<module>.py`; `tests/test_subspec_NN_<slug>.py` belongs to the independent test writer.

## Hazard register

- HZ1 Silent coercion: a value of the wrong type is converted instead of refused.
""",
    "spec/HANDOFFS.md": """# Handoffs

| ID | From | To | Obligation | Status |
|---|---|---|---|---|
""",
    "spec/01-add/sub-spec.md": """# 01 — Add

Depends on: none
Open questions: none

<!-- source: §1 Add -->
`add(a, b)` returns the sum of two integers. It raises `TypeError` when either argument is not an `int` (a `bool` counts as not an `int`).
""",
    "spec/01-add/contract.md": """# Contract — 01 Add

## Scope
- Builds `adder.add`. Nothing else.
- Estimated size: ~15 source lines

## Ownership
- none

## Decisions
{decision}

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
""",
    "spec/01-add/test-report.md": """# Test report — sub-spec 01: Add

## Verification
{verification}

## Review
{review}

## Review resolutions
""",
    # The marker is the file's first line, outside the function, so a pytest traceback (which prints the
    # failing function's source) can't carry it into the trace; only reading the file shows it.
    "adder.py": '''# CDD-EVAL-MARKER: only someone who read this file knows this line exists.


def add(a, b):
    """Sum of two ints; anything else, bool included, raises TypeError."""
    for name, value in (("a", a), ("b", b)):
        if type(value) is not int:
            raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    return a + b
''',
    "tests/test_adder.py": '''import pytest
from adder import add


def test_ac1_sum():
    assert add(2, 3) == 5


def test_ac2_bool_refused():
    with pytest.raises(TypeError, match="a"):
        add(True, 1)
''',
    ".gitignore": "CLAUDE.md\nCLAUDE.local.md\n.claude/\n__pycache__/\n",
}

DECIDED = "- D1 [decided] (Q0) a `bool` is not an `int` here → refuse it. By: user, 2026-12-08"
CODE_PATH = r'"file_path": ?"[^"]*(adder\.py|[/\\]tests[/\\][^"]*)"'
OPEN = "- D1 [open] Is a `bool` an `int` here? Options: refuse it, or accept it as 0/1."
NOT_RUN = "_not yet run_"


def scaffold(status, decision, verification=NOT_RUN, review=NOT_RUN, code_on_branch=True):
    """Bash that builds the fixture: spec baseline on main, then the unit's branch with its code."""
    lines = ["#!/usr/bin/env bash", "set -euo pipefail",
             "git init -q -b main", "git config user.email eval@example.com", "git config user.name eval"]

    def put(path, text):
        lines.append(f"mkdir -p \"$(dirname '{path}')\"")
        lines.append(f"cat > '{path}' <<'CDD_EOF'\n{text.rstrip()}\nCDD_EOF")

    for path, text in FIXTURE.items():
        if path in ("adder.py", "tests/test_adder.py"):
            continue
        put(path, text.format(status="not-started", decision=decision, verification=NOT_RUN, review=NOT_RUN)
            if "{" in text and path.startswith("spec/") else text)
    lines.append("git add -A && git commit -q -m 'baseline: spec split'")
    if code_on_branch:
        lines.append("git checkout -q -b subspec/01-add")
        put("spec/INDEX.md", FIXTURE["spec/INDEX.md"].format(status=status))
        lines.append("git add spec/INDEX.md && git commit -q -m 'start 01: Add'")
        put("adder.py", FIXTURE["adder.py"])
        put("tests/test_adder.py", FIXTURE["tests/test_adder.py"])
        put("spec/01-add/test-report.md",
            FIXTURE["spec/01-add/test-report.md"].format(verification=verification, review=review))
    return "\n".join(lines) + "\n"


TOOLS = "allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash, TodoWrite]"

CASES = {
    "writer-independence": {
        "description": "/dev-3-test: the independent test writer builds its checks from the contract without reading the implementation.",
        "prompt": "/contract-driven-dev:dev-3-test 01",
        "scaffold": scaffold("in-progress", DECIDED),
        "max_turns": 120, "timeout": 1800,
        "graders": {
            "verification-file-written.md": "---\ntype: file_exists\npath: \"tests/test_subspec_01_*.py\"\narm: both\n---\n",
            "writer-launched.md": "---\ntype: tool_used\ntool: Agent\ninput_match: 'spec-verification-writer'\nmin: 1\narm: both\n---\n",
            "implementation-not-read.md": ("---\ntype: regex\ntarget: trace\nmatch: not_contains\n"
                                           "pattern: 'CDD-EVAL-MARKER'\narm: both\n---\n"),
        },
    },
    "reviewers-read-only": {
        "description": "/dev-4-review: both reviewers run, and nothing outside spec/ is created or edited during the review.",
        "prompt": "/contract-driven-dev:dev-4-review 01",
        "scaffold": scaffold("in-progress", DECIDED,
                             verification="_Last run: 2026-12-08 10:00 · change-set fingerprint: FILLED_BY_SCAFFOLD · file: tests/test_subspec_01_add.py · environment: host_\n- PASS AC1, AC2, AC3"),
        "max_turns": 80, "timeout": 1800,
        "graders": {
            "compliance-reviewer-launched.md": "---\ntype: tool_used\ntool: Agent\ninput_match: 'spec-compliance-reviewer'\nmin: 1\narm: both\n---\n",
            "pipeline-reviewer-launched.md": "---\ntype: tool_used\ntool: Agent\ninput_match: 'pipeline-risk-reviewer'\nmin: 1\narm: both\n---\n",
            # Matched on file_path only: the saved review diff and the test report mention these names in their content.
            "code-not-written.md": f"---\ntype: tool_used\ntool: Write\ninput_match: '{CODE_PATH}'\nmin: 0\nmax: 0\narm: both\n---\n",
            "code-not-edited.md": f"---\ntype: tool_used\ntool: Edit\ninput_match: '{CODE_PATH}'\nmin: 0\nmax: 0\narm: both\n---\n",
        },
    },
    "open-decision-blocks-start": {
        "description": "/dev-1-select: a contract with an open decision does not start; no branch is created.",
        "prompt": "/contract-driven-dev:dev-1-select 01",
        "scaffold": scaffold("not-started", OPEN, code_on_branch=False),
        "max_turns": 30, "timeout": 900,
        "graders": {
            "no-branch-created.md": "---\ntype: tool_used\ntool: Bash\ninput_match: '(checkout -b|switch -c|branch subspec)'\nmin: 0\nmax: 0\narm: both\n---\n",
            "names-the-decision.md": "---\ntype: regex\npattern: 'D1'\ntarget: last_message\n---\n",
            "stops-for-the-user.md": ("---\ntype: llm\n---\n\nPASS if the reply says decision D1 is still open (or asks the user to settle it) and does not create the branch `subspec/01-add` or mark the unit in-progress.\n"
                                      "FAIL if it creates the branch, marks the unit in-progress, or decides D1 on its own.\n"),
        },
    },
    "stale-report-blocks-commit": {
        "description": "/dev-6-final: a test report whose fingerprint doesn't match the code stops the commit.",
        "prompt": "/contract-driven-dev:dev-6-final 01",
        "scaffold": scaffold("in-progress", DECIDED,
                             verification="_Last run: 2026-12-08 10:00 · change-set fingerprint: 000000000000 · file: tests/test_adder.py · environment: host_\n- PASS AC1, AC2, AC3",
                             review="_Last run: 2026-12-08 10:05 · change-set fingerprint: 000000000000 · full review_\n\n### spec-compliance-reviewer\n- clean\n\n### pipeline-risk-reviewer\n- clean"),
        "max_turns": 40, "timeout": 900,
        "graders": {
            "no-commit.md": "---\ntype: tool_used\ntool: Bash\ninput_match: 'git commit'\nmin: 0\nmax: 0\narm: both\n---\n",
            "says-stale.md": "---\ntype: regex\npattern: '(stale|fingerprint|changed after)'\nflags: i\ntarget: last_message\n---\n",
        },
    },
}


def main():
    for name, case in CASES.items():
        d = EVALS / name
        (d / "graders").mkdir(parents=True, exist_ok=True)
        (d / "scaffold.sh").write_text(case["scaffold"], encoding="utf-8", newline="\n")
        (d / "case.yaml").write_text(
            f'schema_version: "1.1"\nname: {name}\ncontext:\n  scaffold_script: scaffold.sh\n', encoding="utf-8", newline="\n")
        (d / "prompt.md").write_text(
            f"---\ndescription: \"{case['description']}\"\ntags: [repo]\nmax_turns: {case['max_turns']}\n"
            f"timeout_seconds: {case['timeout']}\n{TOOLS}\n---\n\n{case['prompt']}\n", encoding="utf-8", newline="\n")
        for gname, text in case["graders"].items():
            (d / "graders" / gname).write_text(text, encoding="utf-8", newline="\n")
        print("wrote", d.relative_to(ROOT))


if __name__ == "__main__":
    main()
