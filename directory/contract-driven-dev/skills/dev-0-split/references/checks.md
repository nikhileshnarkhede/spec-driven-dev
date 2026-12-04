# Checks the commands run

The full edition of this plugin runs these checks as scripts. This edition ships no scripts, so you carry them out yourself, exactly as written here, and report the result in the same form. Run every command from the repository root. Short names used in the commands: `CC` is section A, `FID` is section B, `CS` is section C, `IS` is section D.

## A. Contract check (`CC`)

Called as `CC --stage split|start|test`, optionally for one unit (`--unit NN`). Read `spec/INDEX.md`, `spec/CONVENTIONS.md`, `spec/HANDOFFS.md` and, for each unit checked, its `sub-spec.md` and `contract.md`. Without `--unit`, check every row whose status is not `done` or `pre-existing`. Write one line per problem, `ERROR <unit> <message>` or `WARN <unit> <message>`, then a one-line summary per unit. The check passes only when there is no ERROR.

Project files (every stage):
- `spec/INDEX.md` exists; every `Depends on` entry is a unit in the index with a lower number (units are numbered in dependency order).
- `spec/CONVENTIONS.md` exists and has `- C<n> …` entries; its `- HZ<n> …` entries are the hazard register.
- `spec/HANDOFFS.md` exists; every row's status starts with `open`, `done` or `dropped`.

Each unit, stage `split`:
- `contract.md` exists in the unit's folder, with all eight sections: `## Scope`, `## Ownership`, `## Decisions`, `## Interfaces`, `## Acceptance checks`, `## Risks`, `## Incoming handoffs`, `## Late decisions`.
- Scope lists something. A line `- Estimated size: ~N source lines` is present (WARN if missing) and N is at most 700 (ERROR above: split the unit). Every `- Extends: \`fn\` (NN)` line names a unit in the index.
- Ownership has at least one row (`- none` counts).
- Each decision has the form `- D<n> [decided|open|deferred] …`, ids are unique, none is `open`, a `deferred` one carries `default:` and `owner:`, and none was deferred to this same unit.
- Every open question `Q<n>` in the sub-spec header is answered by a decision that cites `(Q<n>)`.
- Each acceptance check has the form `- AC<n> [source] …`, ids are unique, and each source tag is `§…`, a decision in this contract, a `C<n>` or `HZ<n>` in `CONVENTIONS.md`, or an `HO-<n>` in `HANDOFFS.md`. At least one check; more than 16 is an ERROR (split the unit), more than 12 a WARN.
- Each risk has the form `- R<n> [HZ<n>] …` and cites a hazard in `CONVENTIONS.md`.

Stage `start` adds: every `open` row in `HANDOFFS.md` addressed to the unit is listed under `## Incoming handoffs`.

Stage `test` adds: `## Interfaces` no longer says `TO BE FIXED AT START` and holds at least one signature in backticks, such as `pkg.mod.fn(x: int) -> float`.

## B. Fidelity check (`FID`)

Called with the master spec's path. For every `spec/*/sub-spec.md`, take each excerpt (the text under a `<!-- source: … -->` marker, up to the next marker or the end) and confirm it occurs word for word in the master spec, ignoring only differences in line endings and trailing spaces. Use Grep on a distinctive line of each excerpt, then compare the whole block with Read. Report every excerpt that does not match, with its sub-spec and the first differing line. Then list the master spec's sections that no sub-spec quotes, so the user can see what was left out on purpose.

## C. Change set and fingerprint (`CS`)

The change set is everything this branch changed since it left the main branch, committed or not, new untracked files included, with `spec/` left out so report edits never count as code changes. The fingerprint names the exact state of that code.

Base, merge base and the changed files:

```bash
base=main; git rev-parse --verify --quiet main >/dev/null || base=master
mb=$(git merge-base "$base" HEAD)
git diff --name-only "$mb" -- . ':(exclude)spec'
git ls-files --others --exclude-standard -- . ':(exclude)spec'
```

The full diff of the change set: tracked changes since the merge base, then each new untracked file as an addition. Its git object id, the first 12 characters, is the fingerprint. Nothing is committed, staged or stashed.

```bash
gd=$(git rev-parse --git-dir)
git diff "$mb" -- . ':(exclude)spec' > "$gd/cdd-change.diff"
git ls-files --others --exclude-standard -z -- . ':(exclude)spec' | xargs -0 -r -n1 git diff --no-index -- /dev/null >> "$gd/cdd-change.diff"
git hash-object "$gd/cdd-change.diff"
```

Print `base: <base> (merge-base <first 12 of mb>)`, `fingerprint: <first 12 of the object id>`, then the changed tracked files and the new untracked files.

Options, as the commands use them:
- `--write NAME`: copy `cdd-change.diff` to `<git-dir>/NAME`: that is the diff the reviewers read. With `--since`, save the delta instead (below).
- `--snapshot NAME`: record the state of every file in the change set so a later re-review can see what changed since. For each changed tracked file and new untracked file, store its content in git's object store with `git hash-object -w -- <path>` and write one line `<object id> <path>` to `<git-dir>/NAME`; for a deleted file write `deleted <path>`.
- `--since NAME`: read the lines in `<git-dir>/NAME` before any `--snapshot` overwrites them. For each path in the recorded list or in the current change set, compare the recorded id with `git hash-object -w -- <path>` now (`deleted` if the file is gone). A path whose id differs, or that appears in only one list, is in the delta. The delta diff is `git diff <recorded id> <current id>` for each such path (against `/dev/null` with `git diff --no-index` when one side is missing). Report the delta's files and its share of changed lines: the delta's `git diff --numstat` totals against those of the full change set.

## D. Interface surface (`IS`)

Called with a list of source files. For Python files, Grep each for lines that start a definition (`def`, `async def`, `class`) and for module-level constant names (an upper-case name followed by `=`). For each definition, write its full signature, continuation lines included, up to the closing `:`, with no body and no docstring; for each constant, write the name only, never its value. Keep the files' order and group the lines under each file's path. For other languages, collect the declaration lines the same way. This is what the test writer sees of the code: names, parameters, defaults and return annotations, nothing that shows how it works.
