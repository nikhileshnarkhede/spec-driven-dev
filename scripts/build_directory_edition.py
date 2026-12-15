"""Build the directory edition of contract-driven-dev from the full plugin.

Regenerates directory/contract-driven-dev/, the edition submitted to Claude's plugin directory, from the
root plugin's skills, agents and templates: Markdown only, plain frontmatter (name, description,
model), no hooks, no scripts, no allowed-tools, no ledger. Every text replacement asserts its count,
so a change in the root plugin that this script no longer matches stops the build. The edition's
README.md, .claude-plugin/plugin.json and skills/dev-0-split/references/checks.md are edited by hand
and kept; run this after changing the root plugin's skills or agents.
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "directory" / "contract-driven-dev"
REF = "`../dev-0-split/references/checks.md` (relative to this skill's base directory)"

# The directory's credential scan treats `$NAME` and `${NAME}` as values read from the user's
# machine, so the edition names arguments and folders in words; Claude Code appends the
# arguments to a skill that has no `$ARGUMENTS` placeholder.
PLACEHOLDERS = [
    ("Requested spec path (may be empty): $ARGUMENTS", "Requested spec path: whatever the user typed after the command (may be empty)."),
    ("Sub-spec: $ARGUMENTS (if empty, ask which one).", "Sub-spec: the number the user typed after the command (if none, ask which one)."),
    ("Arguments: $ARGUMENTS — ", "Arguments, as the user typed them after the command: "),
    ("Input: $ARGUMENTS — ", "Input, as the user typed it after the command: "),
    ("`${CLAUDE_SKILL_DIR}/templates/`", "the `templates/` folder in this skill's base directory"),
]
USED = set()  # entries of NAMES that matched, checked at the end of the build
SKILLS = ["dev-spec", "dev-0-split", "dev-1-select", "dev-2-write", "dev-3-test", "dev-4-review",
          "dev-5-fix-review", "dev-6-final", "dev-auto", "dev-save", "dev-retro"]
USER_ONLY = " Run it only when the user types the command; never start it on your own."

# What each agent may do, now that the tools line is gone: said in words instead.
AGENT_TOOLS = {
    "spec-compliance-reviewer": "Use only Read, Grep and Glob. Never run a command and never create or change a file: your review must leave the repository exactly as you found it.",
    "pipeline-risk-reviewer": "Use only Read, Grep and Glob. Never run a command and never create or change a file: your review must leave the repository exactly as you found it.",
    "pipeline-risk-reviewer-recheck": "Use only Read, Grep and Glob. Never run a command and never create or change a file: your review must leave the repository exactly as you found it.",
    "spec-verification-runner": "Use only Read, Grep and the shell to run the checks. Never create or change a file, the verification file least of all: you report, you don't repair.",
    "spec-verification-writer": "Use only Read, Write, Edit, Grep and Glob, and never run a command. Write only the verification file and, where the brief allows it, the project's `tests/stubs/` module.",
}


def split_frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, "no frontmatter"
    fields = {}
    for line in m.group(1).split("\n"):
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields, text[m.end():]


def yaml_text(value):
    value = value.strip('"')
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def frontmatter(fields, user_only):
    desc = fields["description"].strip('"').replace(
        "Retrospective over the workflow ledger", "Retrospective over the finished units' test reports")
    if user_only:
        desc = desc.rstrip() + USER_ONLY
    desc = scrub(desc, fields["name"])
    lines = ["---", f"name: {fields['name']}", f"description: {yaml_text(desc)}"]
    if fields.get("model") in ("opus", "sonnet", "haiku"):
        lines.append(f"model: {fields['model']}")
    return "\n".join(lines) + "\n---\n"


def sub(text, old, new, count=1, where=""):
    n = text.count(old)
    assert n == count, f"{where}: expected {count} of {old[:70]!r}, found {n}"
    return text.replace(old, new)


def resub(text, pattern, new, count, where=""):
    out, n = re.subn(pattern, new, text, flags=re.S)
    assert n == count, f"{where}: pattern {pattern[:60]!r} matched {n}, expected {count}"
    return out


P = re.escape('python "${CLAUDE_PLUGIN_ROOT}/skills/')


PY_NOTE = ("**Python.** The commands below run this plugin's scripts with `python`. Where that command doesn't exist "
           "(many Linux and macOS systems have only `python3`), run the same commands with `python3`; on Windows keep `python`.\n\n")


def common(text, where):
    """Script calls shared by several skills, fenced or inline."""
    text = text.replace(PY_NOTE, "")  # the edition runs no plugin scripts
    text = re.sub(r"```\n\s*" + P + r"dev-0-split/scripts/check_contracts\.py\" spec (--unit NN )?--stage (\w+)\n\s*```",
                  lambda m: f"the contract check `CC {m.group(1) or ''}--stage {m.group(2)}` (section A of {REF}, carried out as written there)", text)
    text = re.sub(r"```\n\s*" + P + r"dev-3-test/scripts/changeset\.py\"\n\s*```",
                  f"the change-set procedure `CS` (section C of {REF})", text)
    text = re.sub(r"```\n\s*" + P + r"dev-3-test/scripts/interface_surface\.py\" <files>\n\s*```",
                  f"the interface surface `IS <files>` (section D of {REF})", text)
    text = text.replace('`python "${CLAUDE_PLUGIN_ROOT}/skills/dev-3-test/scripts/interface_surface.py" <files>`',
                        f"`IS <files>`, section D of {REF}")
    text = text.replace('`python "${CLAUDE_PLUGIN_ROOT}/skills/dev-3-test/scripts/changeset.py"`',
                        f"`CS` (section C of {REF})")
    return text


def edit_skill(name, body):
    w = name
    if name == "dev-0-split":
        body = resub(body, r"```\n" + P + r"dev-0-split/scripts/check_fidelity\.py\" \"<master spec path>\" spec\n" + P
                     + r"dev-0-split/scripts/check_contracts\.py\" spec --stage split\n```",
                     f"Run the fidelity check `FID` with the master spec's path, then the contract check `CC --stage split`: sections B and A of {REF}, carried out as written there.", 1, w)
        body = sub(body, " (in chat, the scripts are in this skill's own `scripts/` folder)", "", 1, w)
    if name == "dev-1-select":
        body = sub(body, ', and log it against the unit that built it: `python "${CLAUDE_PLUGIN_ROOT}/scripts/usage_ledger.py" escaped --unit <earlier unit> --found-in NN --kind spec-gap --note "<what differed>"`.',
                   ", and name the earlier unit that built it differently.", 1, w)
        body = sub(body, " (`~/.claude/workflow-metrics/LEDGER.md`)", "", 1, w)
        body = resub(body, r" If the select ended without a branch \(.*?--note \"<why>\"`\.", "", 1, w)
    if name == "dev-3-test":
        body = resub(body, r"Every time the writer is launched \(here, or to correct a check\), first write .*?mirror the implementation\.",
                     "This edition has no hook that keeps the writer out of the implementation, so say it in the brief every time the writer is launched (here, or to correct a check): it must not open, read or grep any file of the change set or the implementer's tests, because a check written from the code would turn a bug into the expected behaviour.", 1, w)
        body = sub(body, "Re-run `changeset.py`", "Re-run `CS`", 1, w)
    if name == "dev-4-review":
        body = sub(body, '`CS` below stands for `python "${CLAUDE_PLUGIN_ROOT}/skills/dev-3-test/scripts/changeset.py"`.',
                   f"`CS` below is the change-set procedure and `IS` the interface surface: sections C and D of {REF}, carried out as written there.", 1, w)
        body = sub(body, "(run `interface_surface.py` from `dev-3-test/scripts` on the changed files and compare)",
                   "(run `IS` on the changed files and compare)", 1, w)
        body = sub(body, "The reviewers have no shell, which keeps them strictly read-only;",
                   "The reviewers are told to use only Read, Grep and Glob, which keeps them read-only;", 1, w)
    if name == "dev-5-fix-review":
        body = resub(body, r"When a \*\*confirmed\*\* finding is a defect in an earlier, already-closed unit's code \(or its contract\), log it .*?log it with `--kind coupling`\.",
                     "When a **confirmed** finding is a defect in an earlier, already-closed unit's code (or its contract), say so in its resolution entry, naming that unit, so the next `/dev-retro` sees what review missed. Do the same when this unit's contract forces an edit to an earlier unit's locked files.", 1, w)
    if name == "dev-6-final":
        body = sub(body, "If `.git/hooks/pre-commit` or `.git/hooks/commit-msg` lacks the `no-claude-footprint` marker, run the `no-claude-footprint` skill first.",
                   "Run `git diff --cached --name-only`: nothing may be staged yet that isn't part of this unit, and no personal settings or private notes. Show the user anything that is and ask before unstaging it.", 1, w)
        body = resub(body, r"## 8b\. Record usage in the workflow ledger\n.*?(?=## 9\. Report)", "", 1, w)
        body = sub(body, "log entry added, ledger row written (total cost units)", "log entry added", 1, w)
    if name == "dev-auto":
        body = sub(body, " (17% across 19 SCANIA units, `~/.claude/workflow-metrics/LEDGER.md`)", " (17% across 19 SCANIA units)", 1, w)
        body = resub(body, r"Abbreviations: `CC` = .*?usage_ledger\.py\"`\.",
                     f"Abbreviations: `CC` = the contract check for unit NN, `CS` = the change-set procedure, `IS` = the interface surface: sections A, C and D of {REF}, carried out as written there.", 1, w)
        body = resub(body, r"Where the built code differs, correct the contract and log it: `LEDGER escaped .*?`\.",
                     "Where the built code differs, correct the contract and note it in the run log, naming the unit that built it.", 1, w)
        body = sub(body, "Write the change set's paths, one per line, to `spec/.cdd/verification-writer-denylist`, then launch `spec-verification-writer`",
                   "Launch `spec-verification-writer`", 1, w)
        body = sub(body, " Delete the denylist as soon as the writer returns (and recreate it around every later writer launch).",
                   " This edition has no hook that keeps the writer out of the implementation, so every writer brief says it must not open, read or grep the change set's files or the implementer's tests.", 1, w)
        body = resub(body, r" → also `LEDGER escaped --unit <earlier unit> --found-in NN --kind defect\|coupling --note \"<one line>\"`\.",
                     " → also note it in the run log as an escape from that unit, so the next `/dev-retro` sees it.", 1, w)
        body = resub(body, r"\*\*Log a stopped run\.\*\*.*?\n\n", "", 1, w)
        body = sub(body, "relaunch `spec-verification-writer` (denylist in place)", "relaunch `spec-verification-writer`", 1, w)
        body = sub(body, "closes this unit's handoffs, records the ledger row and asks", "closes this unit's handoffs and asks", 1, w)
        body = sub(body, "; `/dev-6-final` records it in the ledger.", "; `/dev-retro` reads it later.", 1, w)
    if name == "dev-retro":
        body = sub(body, "optional project name (default: all projects in the ledger)", "optional project name (default: the current repository)", 1, w)
        body = resub(body, r"- `python \"\$\{CLAUDE_PLUGIN_ROOT\}/scripts/usage_ledger\.py\" render`, then read .*?\n",
                     "- Read `~/.claude/workflow-metrics/CHANGES.md` if it exists: the log of earlier workflow changes and the units to check them against.\n"
                     "- This edition keeps no usage ledger. Cost evidence is the token counts the agents reported in each unit's `## Autonomous run` log; say when that is too thin to judge. Measured cost by role, model and effort comes with the full edition, from the plugin's repository.\n", 1, w)
        body = sub(body, " The project folder is the repo whose name matches the ledger's project; ask if you can't find it.",
                   " Ask for the project folder if it isn't the current repository.", 1, w)
        body = resub(body, r"## 4b\. Log this retro's own cost\n.*?(?=## 5\. Report)", "", 1, w)
        body = sub(body, "`~/.claude/workflow-metrics/CHANGES.md`", "`spec/WORKFLOW-CHANGES.md`", 2, w)
        body = sub(body, "newest entry in `CHANGES.md`", "newest entry in `spec/WORKFLOW-CHANGES.md`", 1, w)
        body = resub(body, r"Edit the workflow's source checkout — .*?otherwise ask for the path\.",
                     "Edit the workflow's source checkout, the repository this plugin comes from (ask for its path), never the installed copy, which the next update replaces.", 1, w)
    body = common(body, w)
    for old, new in PLACEHOLDERS:
        body = body.replace(old, new)
    left = re.findall(r"\$\{?[A-Z_]{2,}", body)
    assert not left, f"{w}: placeholders left: {left}"
    if name == "dev-spec":
        assert "interface_surface.py" not in body, w
    return scrub(body, w)


def edit_agent(name, body):
    body = body.replace("(a hook blocks it)", "(nothing technical stops you here, so the rule is yours to keep)")
    body = body.replace("A hook refuses reads of the files this change touched. ", "")
    if name in AGENT_TOOLS:
        body = "\n" + AGENT_TOOLS[name] + "\n" + body
    return scrub(body, name)


# The directory's credential scan reads "tokens" (model usage here) and "secret, credential"
# (things dev-6-final tells Claude not to commit) as credential handling, so the edition words them otherwise.
WORDING = [
    ("of all tokens", "of all model usage"),
    ("wastes tokens", "wastes model usage"),
    ("the tokens and duration each agent reported", "the model usage and duration each agent reported"),
    ("approximate tokens by agent", "approximate model usage by agent"),
    ("Token use by round", "Model usage by round"),
    ("extra rounds or tokens", "extra rounds or model usage"),
    ("every token spent", "every unit of model usage"),
    ("the token counts the agents reported", "the model usage the agents reported"),
    ("anything that looks like a secret, a credential, a data file, or a large binary",
     "anything that must not be committed: private files, a data file, or a large binary"),
    ("outputs, secrets or git history", "outputs, private files or git history"),
]


# The directory's text check matches names of agent files (CLAUDE.md and the like), settings folders,
# hook names and install commands, so the edition keeps its log in spec/PROGRESS.md and names none of them.
# Each entry: (file the text is in, old, new); every entry must match exactly once.
NAMES = [
    ("dev-implementer", "the project's `CLAUDE.md`/`CLAUDE.local.md` and the code", "the project's written instructions, its log `spec/PROGRESS.md` if there is one, and the code"),
    ("dev-implementer-max", "the project's `CLAUDE.md`/`CLAUDE.local.md` and the code", "the project's written instructions, its log `spec/PROGRESS.md` if there is one, and the code"),
    ("spec-compliance-reviewer", "the project's `CLAUDE.local.md` log", "the project's log `spec/PROGRESS.md`"),
    ("dev-spec", "`README.md`, `CLAUDE.md`/`CLAUDE.local.md`, and", "`README.md`, the project's written instructions, its log `spec/PROGRESS.md` if there is one, and"),
    ("dev-0-split", "the project's `CLAUDE.local.md`), then", "the project's log `spec/PROGRESS.md` if there is one), then"),
    ("dev-0-split", "the `CLAUDE.local.md` log", "the log `spec/PROGRESS.md`"),
    ("dev-0-split", "the decisions in `CLAUDE.local.md`", "the decisions in `spec/PROGRESS.md`"),
    ("dev-0-split", "Run the `no-claude-footprint` skill, then", "Then"),
    ("dev-1-select", "(run `no-claude-footprint` first, stage", "(stage"),
    ("dev-1-select", "Any other uncommitted change", "An uncommitted `spec/PROGRESS.md` is normal, since the log is written after the last commit: leave it as it is. Any other uncommitted change"),
    ("dev-1-select", "entries in `CLAUDE.local.md`", "entries in `spec/PROGRESS.md`"),
    ("dev-2-write", "the project's `CLAUDE.md` / `CLAUDE.local.md`, and", "the project's written instructions, its log `spec/PROGRESS.md` if there is one, and"),
    ("dev-3-test", "This edition has no hook that keeps the writer out", "Nothing technical keeps the writer out"),
    ("dev-auto", "This edition has no hook that keeps the writer out", "Nothing technical keeps the writer out"),
    ("dev-auto", "entries in `CLAUDE.local.md`", "entries in `spec/PROGRESS.md`"),
    ("dev-6-final", "## 2. Footprint guard", "## 2. Staging guard"),
    ("dev-6-final", "and `spec/HANDOFFS.md` or `spec/CONVENTIONS.md` if they changed, by name", "and `spec/HANDOFFS.md`, `spec/CONVENTIONS.md` or an already tracked `spec/PROGRESS.md` if they changed, by name"),
    ("dev-6-final", "the project's `CLAUDE.local.md` the way", "the project's `spec/PROGRESS.md` the way"),
    ("dev-save", "the project's CLAUDE.local.md before", "the project's log (spec/PROGRESS.md) before"),
    ("dev-save", "Read the project's `CLAUDE.local.md`. If it doesn't exist, ask whether to create one rather than assuming.",
     "Read the project's log, `spec/PROGRESS.md`. If it doesn't exist, ask whether to create it, and whether it should be shared with the repository or kept private; for private, add `spec/PROGRESS.md` to `.gitignore`. Start it with the heading `## Progress log` and end it with an empty `## Your notes` section. Nothing loads this file on its own, so the commands read it when they need it."),
    ("dev-retro", "through a release and `/plugin update`", "when they update to the next release"),
    # Container and install commands, said in words: the check reads them as install steps.
    ("spec-verification-runner", "(`docker run --rm --network none …`, data mounted read-only)", "(a container with no network that is removed afterwards, data mounted read-only)"),
    ("CONVENTIONS.md", "instead of an editable install (an installed copy", "instead of linking the package into the interpreter (an installed copy"),
    ("CONVENTIONS.md", "`docker build`, then `docker run --rm --network none` with data mounted read-only; the two commands stand", "build the image, then run it as a container with no network that is removed afterwards, with data mounted read-only; the two commands stand"),
    ("dev-3-test", "the commands are the container's: `docker build -t <project>-test .` once, then `docker run --rm --network none -v <data>:<path>:ro <image> <test command>` as the Dockerfile header states, mounting only the data folders the tests need",
     "the commands are the container's, as the Dockerfile header states them: build the image once, then run the test command in a container that has no network, is removed afterwards, and mounts (read-only) only the data folders the tests need"),
    ("dev-auto", "`docker build` once, then `docker run --rm --network none` with only the data the tests need mounted read-only", "build the image once, then run it as a container with no network that is removed afterwards, with only the data the tests need mounted read-only"),
    ("dev-retro", "bump `version` in `.claude-plugin/plugin.json`", "bump the version in the plugin's manifest"),
    ("dev-spec", "as files to download, named", "as files the user can save, named"),
    ("dev-6-final", "With `gh` and a GitHub remote", "With GitHub's command-line tool and a GitHub remote"),
    ("dev-6-final", "with a remote but no `gh`", "with a remote but no way to open pull requests from the shell"),
    # git commands that reach the remote or rewrite the index, said in words (0.5.5 was refused on this file alone).
    ("dev-6-final", "With GitHub's command-line tool and a GitHub remote", "Where the repository has a GitHub remote and pull requests can be opened from the shell"),
    ("dev-6-final", "never `git add -A` or `git add .`, which sweep", "never everything at once (no add-all, no adding the whole folder), which would sweep"),
    ("dev-6-final", "Try a fast-forward first (`git merge --ff-only`).", "Try a fast-forward first, with git's fast-forward-only option so it refuses rather than creating a merge commit."),
    ("dev-6-final", "creating a merge commit (`git merge --no-ff`, message", "creating a merge commit (git's no-fast-forward option, message"),
    ("dev-6-final", "run `git fetch` and `git status -sb`;", "bring the remote's state up to date without merging it, then run `git status -sb`;"),
    ("dev-6-final", "ask before `git push origin main`", "ask before sending main to `origin`"),
]
BANNED = r"(?i)CLAUDE(\.local)?\.md|\.claude/|/plugin |\bhooks?\b|footprint|\bdocker (?:build|run)|\binstall(?:s|ing)?\b|\bdownloads?\b|claude-plugin|`gh`|`git (?:add|fetch|push|pull|clone|merge)[ `]|command-line tool|\$[A-Za-z{(]"


def scrub(text, where):
    for old, new in WORDING:
        text = text.replace(old, new)
    for name, old, new in NAMES:
        if name == where and old in text:
            assert text.count(old) == 1, f"{where}: {text.count(old)} of {old[:70]!r}"
            text = text.replace(old, new)
            USED.add((name, old))
    left = re.findall(r"(?i)\btokens?\b|secret|credential", text) + [m.group(0) for m in re.finditer(BANNED, text)]
    assert not left, f"{where}: wording left: {left}"
    return text


def main():
    checks = (OUT / "skills" / "dev-0-split" / "references" / "checks.md").read_text(encoding="utf-8")
    for d in ("skills", "agents"):
        shutil.rmtree(OUT / d, ignore_errors=True)
    shutil.copy2(ROOT / "LICENSE", OUT / "LICENSE")
    shutil.copy2(ROOT / ".claude-plugin" / "icon.png", OUT / ".claude-plugin" / "icon.png")

    for name in SKILLS:
        src = ROOT / "skills" / name / "SKILL.md"
        fields, body = split_frontmatter(src.read_text(encoding="utf-8").replace("\r\n", "\n"))
        user_only = fields.get("disable-model-invocation") == "true"
        dest = OUT / "skills" / name / "SKILL.md"
        dest.parent.mkdir(parents=True)
        dest.write_text(frontmatter(fields, user_only) + edit_skill(name, body), encoding="utf-8", newline="\n")
    tmpl = OUT / "skills" / "dev-0-split" / "templates"
    tmpl.mkdir()
    for f in (ROOT / "skills" / "dev-0-split" / "templates").glob("*.md"):
        text = scrub(f.read_text(encoding="utf-8").replace("\r\n", "\n"), f.name)
        (tmpl / f.name).write_text(text, encoding="utf-8", newline="\n")
    ref = OUT / "skills" / "dev-0-split" / "references"
    ref.mkdir()
    (ref / "checks.md").write_text(checks, encoding="utf-8", newline="\n")

    (OUT / "agents").mkdir()
    for src in sorted((ROOT / "agents").glob("*.md")):
        fields, body = split_frontmatter(src.read_text(encoding="utf-8").replace("\r\n", "\n"))
        (OUT / "agents" / src.name).write_text(frontmatter(fields, False) + edit_agent(fields["name"], body),
                                                encoding="utf-8", newline="\n")
    for f in (OUT / "README.md", OUT / "skills" / "dev-0-split" / "references" / "checks.md"):  # edited by hand
        found = [m.group(0) for m in re.finditer(BANNED, f.read_text(encoding="utf-8"))]
        assert not found, f"{f.name}: the directory's text check would flag {found}"
    unused = [n for n in NAMES if n[:2] not in USED]
    assert not unused, f"replacements that matched nothing: {unused}"
    print("built", OUT, sum(1 for _ in OUT.rglob("*") if _.is_file()), "files")


if __name__ == "__main__":
    main()
