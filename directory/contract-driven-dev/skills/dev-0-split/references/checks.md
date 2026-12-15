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

The base is the branch `main`, or `master` where there is no `main`. Get the merge base with `git merge-base main HEAD`, and put the full id it prints wherever `MERGE_BASE` stands below. The changed files:

```bash
git diff --name-only MERGE_BASE -- . ':(exclude)spec'
git ls-files --others --exclude-standard -- . ':(exclude)spec'
```

The full diff of the change set: tracked changes since the merge base, then each new untracked file as an addition. Its git object id, the first 12 characters, is the fingerprint. Nothing is committed, staged or stashed, and nothing is written inside `.git` (Claude Code may refuse writes there): the workflow's files go to `spec/.cdd/`, a folder that ignores itself.

```bash
change() {
  git diff MERGE_BASE -- . ':(exclude)spec'
  git ls-files --others --exclude-standard -z -- . ':(exclude)spec' | xargs -0 -r -n1 git diff --no-index -- /dev/null
}
change | git hash-object --stdin
```

Print `base: <base> (merge-base <first 12 of the merge base>)`, `fingerprint: <first 12 of the object id>`, then the changed tracked files and the new untracked files.

Options, as the commands use them:
Files go to `spec/.cdd/`: create it first (`mkdir -p spec/.cdd`, and `echo '*' > spec/.cdd/.gitignore` if that file is missing). If the shell can't write there (it sees the project read-only), stop: that is this procedure's exit code 3, and the `--print` route below applies.

- `--write NAME`: save the output of `change` as `spec/.cdd/NAME`: that is the diff the reviewers read. With `--since`, save the delta instead (below).
- `--snapshot NAME`: record the state of every file in the change set so a later re-review can see what changed since. Remove any earlier `spec/.cdd/NAME` and `spec/.cdd/NAME.files/`. For each changed tracked file and new untracked file that exists, copy it to `spec/.cdd/NAME.files/<path>` and write the line `kept <path>` to `spec/.cdd/NAME`; for a deleted file write `deleted <path>`.
- `--since NAME`: read `spec/.cdd/NAME` and its copies before any `--snapshot` replaces them. For each path in the recorded list or in the current change set, the old side is the copy in `NAME.files/` (`kept`), nothing (`deleted`), or, for a path not in the list, the merge-base version (`git show "MERGE_BASE:<path>"`, nothing if that fails). The new side is the working file if the path is in the current change set (nothing if it is gone), else the merge-base version. A path whose two sides differ is in the delta; its diff is `git diff --no-index` of the two sides (against `/dev/null` when one is missing), with the merge-base version written to a file under `spec/.cdd/` first when it is needed. Report the delta's files and its share of changed lines: the delta's `git diff --numstat` totals against those of the full change set.
- `--print`: after the summary, print the line `----- diff -----` and then the diff (the delta with `--since`), so it can be saved with the Write tool when the shell can't write.

## D. Interface surface (`IS`)

Called with a list of source files. For Python files, Grep each for lines that start a definition (`def`, `async def`, `class`) and for module-level constant names (an upper-case name followed by `=`). For each definition, write its full signature, continuation lines included, up to the closing `:`, with no body and no docstring; for each constant, write the name only, never its value. Keep the files' order and group the lines under each file's path. For other languages, collect the declaration lines the same way. This is what the test writer sees of the code: names, parameters, defaults and return annotations, nothing that shows how it works.
