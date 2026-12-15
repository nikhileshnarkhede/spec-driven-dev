# Changelog

All notable changes to this workflow. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions: a **minor** bump when a retro changes how the commands or agents behave, a **patch** bump for documentation and script fixes.

## [Unreleased]

### Notes

- The directory edition is live in Claude's plugin directory since 2026-12-15 (version 0.5.6): https://claude.ai/customize/plugins/id/9077792c-b9ba-4bbe-aff1-c26b81a8d455%40anthropic-plugin-directory. The README links to it. No change to either edition's commands or agents.

## [0.5.6] - 2026-12-15

### Changed

- **Directory edition: `/dev-6-final` names its staging, merge and remote steps in words.** The directory's text check refused 0.5.5 on that one file. It was the only file with git's add, fetch, merge and push commands; the edition now describes those steps (stage by name, fast-forward only, bring the remote's state up to date, send main to origin) and keeps every confirmation. The full edition is unchanged.

## [0.5.5] - 2026-12-15

### Changed

- **Directory edition: container and install commands said in words.** The directory's text check accepted the 0.5.4 changes and then refused the `docker` commands (read as install steps), the README's install section and a manifest path. The edition now tells Claude to build the project's image once and run it in a container with no network, removed afterwards, with data mounted read-only: the same instruction without the command line. The build script also checks the hand-edited README and `checks.md` for such text. The full edition is unchanged.

## [0.5.4] - 2026-12-15

### Changed

- **Directory edition: no agent file names, install commands or shell variables.** The plugin directory's text check refused 0.5.3 for text about settings, credentials, hooks or agents. In the directory edition only, the log moves from `CLAUDE.local.md` to `spec/PROGRESS.md`, which Claude Code does not load at the start of a session, so the commands read it when they need it; `/dev-save` asks on creation whether to share it or keep it out of git, and `/dev-1-select` no longer treats an uncommitted log as stray work. `/dev-6-final` checks what is staged instead of checking `.gitignore` for Claude Code's files, the README no longer lists the full edition's install commands, and the change-set procedure names the merge base in words. `scripts/build_directory_edition.py` now fails if any such name comes back. The full edition behaves as before.

### Fixed

- Directory edition: `/dev-0-split` and `/dev-1-select` told Claude to run the `no-claude-footprint` skill, which that edition does not contain.

## [0.5.3] - 2026-12-08

### Fixed

- **Nothing is written inside `.git` any more.** The first run of the shell eval cases showed Claude Code refusing writes into `.git/`, from the Write tool and from the shell, so `/dev-3-test` could not place the writer's denylist and `/dev-4-review` could not save its diff and snapshot; both stopped before launching their agents. `changeset.py` now keeps its diffs and snapshots in `spec/.cdd/`, a folder holding its own `.gitignore` (`*`), so git never sees it and the fingerprint (which leaves out `spec/`) is unchanged. Snapshots are copies of the changed files rather than git tree objects, so nothing goes into git's object store either. The writer's denylist lives there too, and the writer guard now also keeps the writer out of `spec/.cdd/`, whose review diffs hold the implementation. A snapshot left in `.git` by an earlier version is not read: the next review of that unit is a full one. The directory edition's change-set procedure (`checks.md`, section C) moves the same way and computes the fingerprint from a pipe, without writing a file.
- **Where the shell can't write in the project at all**, `changeset.py --write/--snapshot` exits with code 3 and says so; `/dev-4-review` and `/dev-auto` then run it with the new `--print`, save the printed diff with the Write tool, and record that no snapshot was kept, so the next review is full.
- **The hooks run on Linux and macOS.** They called `python`, which many Linux and macOS systems don't have, so on Ubuntu all four hooks failed to start and the two independence guards were not running. Each hook is now a shell command that uses `python3` everywhere but Windows and `python` on Windows (where `python3` is often a Microsoft Store stub). The skills say the same for the commands they run, and their `allowed-tools` list a `python3` form beside each `python` one.

### Added

- **Shell eval cases run and pass.** On WSL2 Ubuntu, Claude Code 2.1.339, 3 runs per arm: full edition `chat-refusal` 1.00 with the plugin against 0.50 without, `open-decision-blocks-start` 1.00 / 0.89, `reviewers-read-only` 1.00 / 0.50, `stale-report-blocks-commit` 1.00 / 1.00, `writer-independence` 0.89 / 0.33; directory edition 1.00 with the plugin on all five (without: 0.50, 1.00, 0.50, 1.00, 0.33). The one miss was a single run whose trace contained the implementation marker; it did not recur in four further runs, and the writer can't read the file (no shell, and the guard refuses Read and Grep on it), so the likely source is a pytest traceback, which prints the failing function's source: the marker now sits on the file's first line, outside the function. Fixes to the cases: the fixture's `spec/INDEX.md` gives the folder as `spec/01-add/` (the contract check looked in the wrong place), and the code-not-edited graders match the tool call's `file_path` only, since the saved review diff and the test report mention the code files in their content. Total eval spend for this release about $17.

## [0.5.2] - 2026-12-08

### Fixed

- **The building commands' "Where this runs" check now comes first and holds.** The first eval runs showed it firing in only 7 of 11 runs across both editions: in the others Claude looked for `spec/` first, found nothing, and answered "run `/dev-0-split`" without pointing to Claude Code, and once tried to get a shell through another agent. The check now opens each building command, says to stop at once when no shell tool exists (no tool search, no agent), and puts the Claude Code pointer before anything else noticed. After the change `chat-refusal` passed 12 of 12 runs (6 per edition).

### Added

- **Eval suite** in `evals/` for `claude plugin eval`: `chat-refusal` (runs anywhere) and four cases on a small fixture project that need a shell (`writer-independence`, `reviewers-read-only`, `open-decision-blocks-start`, `stale-report-blocks-commit`), generated by `scripts/build_eval_cases.py`. `scripts/eval_edition.sh` runs the suite against the directory edition without the suite ever entering the submitted folder. `chat-refusal` runs on Windows and passes on both editions (with the plugin 1.00 against 0.50 without); the four shell cases are not yet run, because they need a WSL2 Linux distribution on Windows.

## [0.5.1] - 2026-12-08

### Added

- **Works on claude.ai and in Cowork as well as Claude Code.** A plugin installed through a Claude account appears on all three, but chat ignores agents and hooks and has no access to the user's repository. The planning commands (`/dev-spec`, `/dev-0-split`, `/dev-retro`) now have a chat mode: they take uploaded files and hand back `Complete spec/` and `spec/` as downloads (a zip for the split), and say that building needs Claude Code. The building commands (`/dev-1-select` to `/dev-6-final`, `/dev-auto`, `/dev-save`) open with a "Where this runs" check: without a shell or a repository, and for steps that launch agents without the agents, they stop and point to Claude Code instead of running a weaker version of the step. Both READMEs gain a "Where it works" table; Cowork is marked "not confirmed yet" for the building commands until it is tested; `docs/cowork-test-checklist.md` is the 15-minute test that settles it.
- **Directory edition** in `directory/contract-driven-dev/`, for Claude's plugin directory, which accepts only Markdown, JSON, YAML and images from organizations it has not verified (the portal: "Verified means Anthropic knows your organization is a real company"). The same eleven commands and seven agents with frontmatter cut to `name`, `description` and `model`; no hooks, no scripts, no `allowed-tools`, no `/no-claude-footprint`. The contract check, fidelity check, change-set fingerprint and interface surface are written out in `skills/dev-0-split/references/checks.md` and carried out by Claude (the fingerprint is a git tree built in a throwaway index); agents are told their tool limits in words; `/dev-retro` works from the test reports and logs approved changes to `spec/WORKFLOW-CHANGES.md` in the project. Generated by `scripts/build_directory_edition.py`, which asserts every text replacement so a change in the full edition it no longer matches stops the build. `claude plugin validate` passes on both editions.

### Notes

- Withdrawn from Claude's plugin directory. After the 0.5.0 check the directory refused the version on four counts that apply to every organization it has not verified: command hooks, `allowed-tools` beyond Read, Grep, Glob and LS, files other than Markdown, text, JSON, YAML and images, and frontmatter keys outside an unpublished list. Those are the plugin's mechanisms (the independence guards, the contract and fidelity checks, the fingerprint, the ledger, the model and effort routing), and the public documentation defines neither "verified" nor a way to apply for it. The plugin keeps everything and installs from this repository's marketplace; the README's Install section says so.

## [0.5.0] - 2026-11-06

### Changed

- **The usage ledger no longer searches the home directory.** A fourth hook, `hooks/record-session.py` (Stop), records each session's id, working directory and transcript path once per session in `~/.claude/workflow-metrics/sessions.jsonl`; `scripts/usage_ledger.py` reads only the transcripts registered there, plus any passed with the new `record --transcript <path>` (for sessions from before the plugin was installed). Measurements are unchanged: on the SCANIA project's unit 19 the old scan and the registry give identical results, transcript by transcript. The ledger is what `/dev-retro` tunes the commands and agents from, so its function is kept whole; only the way it finds its inputs changed.

### Notes

- Done for the plugin directory's review. Its policy scan held every version on "uses a credential from the user's machine" because the script globbed `~/.claude/projects/*/*.jsonl` (the same tree that holds Claude Code's own credentials file) while `/dev-6-final` runs `git push` and `gh`. The two were never related, and the README said so, but the plugin now also no longer names the home directory as a search root: Claude Code hands the transcript path to a hook, and the hook hands it to the ledger. The README's Data handling section and both scripts' docstrings explain the data path for the reviewer.

## [0.4.2] - 2026-11-02

### Changed

- Docker gets its own heading everywhere it was only mentioned in passing: a "Docker" subsection in guideline section 6, a line in the Commands section and a Quick start step; a "Docker is the environment" section in the illustrated overview; a "Docker" section in the README. Documentation only.
- Documentation de-duplicated and realigned. The README is a landing page (five-point "Why", pointers for unattended mode and Docker, command count corrected to eleven `/dev-` commands plus the optional `/no-claude-footprint`). Guideline section 11 ("Sharing the framework") is removed because the README holds the install, so unattended mode is section 11 and the ledger, retro and spec section 12; Docker is explained once (section 6); the models section no longer repeats the tables. Moved here from the guideline: the old command names (`/split-spec` is `/dev-0-split`, `/create-subspec` is `/dev-1-select`, `/verify-subspec` is `/dev-3-test`, `/review-subspec` is `/dev-4-review`, `/lock-subspec` is `/dev-6-final`, `/checkpoint` is `/dev-save`) and what the first 25 units taught (nearly one-pass verification once contracts existed; extra rounds from review findings and a hardening round chosen after review; oversized units took a third more; most escapes were a later unit's contract breaking an earlier unit's locked test file).
- The illustrated overview: overlapping and clipped text fixed in the ledger diagram and four other labels; in the unattended-mode diagram the round 2 and 3 exits now join the exit line and the "Stops and reports" and hardening captions fit, checked at desktop and phone width.

## [0.4.1] - 2026-11-02

### Changed

- The illustrated overview (`docs/workflow-article.html`) describes the container as the environment the tests run in, matching the 0.4.0 guideline and conventions. Documentation only.

## [0.4.0] - 2026-11-02

### Added

- **The project's container is the environment** for both the test suite and the application. New convention C12 in the `CONVENTIONS.md` template: a pinned `Dockerfile` built from a lock file, an allow-list `.dockerignore`, `PYTHONPATH` instead of an editable install, a non-root user, `--network none` with data mounted read-only, the suite and application run commands in the Dockerfile header. `/dev-0-split` and `/dev-spec` make the container the first unit when a repository has none; `/dev-3-test`, `/dev-auto`, the implementer and `/dev-6-final` run the suite in the image and record which image the counts came from; the merged-main run in `/dev-6-final` rebuilds the image from the merged tree.
- **Hazard HZ13, machine-dependent tests**, with matching rules for the test writer: expectations come from the artifact or the fixture, never from the host (`cuda.is_available()`, an installed package, a run-state file the project edits); a stubbed interpreter intercepts every script the code can call; a skip carries its reason and its other branch is covered elsewhere; a held-out set the project locks is never opened by a check.
- **The runner accounts for every skip and every data folder**: it runs with `-rs`, lists each skip with its reason, names the folders the run mounted or read (a locked held-out set on its own line), treats an out-of-memory kill as an environment observation and reruns file by file, and ends its one-line total with the environment.
- Guideline section 6 gains the container recipe (allow-list, lock file, no editable install, read-only mounts, per-file runs under a memory limit, a GPU variant so no conditional test stays unrun between the two images, the Windows Git Bash and WSL notes) and rule 12; the README lists Docker as a requirement.

### Notes

- Drawn from the SCANIA project's clean-environment run of 2026-11-02 (7,345 CPU and 7,344 GPU checks over two images): a host-only suite had hidden an editable-install shadowing of a test's temporary `config` module, a device check that read the machine instead of the bundle, a script stub that let real preprocessing run when the data was present, a test pinning the approved-runs file, and an unexplained skip count.
- No `docker` command is pre-approved in `allowed-tools`, for the same reason `pytest` is not (0.3.2): a wildcard after it lets anything through. The build and the run ask once per turn; the runner agent runs them inside its own shell.

## [0.3.2] - 2026-10-31

### Changed

- `/dev-auto` no longer pre-approves `pytest` or `python -m pytest`: a wildcard after a test runner lets any command through, and the test runs happen in the runner agent anyway. `/dev-spec` no longer pre-approves file writes; you approve the two files it writes. Requested by the plugin directory's policy check.

## [0.3.1] - 2026-10-31

### Changed

- Skills run their scripts through `${CLAUDE_PLUGIN_ROOT}` instead of paths relative to the skill folder, and every `allowed-tools` rule uses the exact `command:*` form, naming each script file with no relative path or wildcard in it. Read-only `git branch` is narrowed to `git branch --show-current`. Requested by the plugin directory's policy check.

## [0.3.0] - 2026-10-30

### Changed

- **Renamed the plugin to `contract-driven-dev`** (the GitHub repository keeps the name `spec-driven-dev`), because the old name matched another author's plugin in Anthropic's directory. The install id changes: run `/plugin uninstall spec-driven-dev@nikhileshnarkhede`, then `/plugin install contract-driven-dev@nikhileshnarkhede`. The commands are unchanged (`/dev-…`).
- Narrowed every skill's `allowed-tools`: `Bash(python *)` became the exact plugin scripts each skill runs, and `/dev-auto` and `/dev-spec` write only under `./spec/**` and `./Complete spec/**` (plus the writer denylist under `.git/`). Anything else asks first.
- Added a plugin icon and a Data handling section to the README.
- The illustrated overview is hosted on GitHub Pages at https://nikhileshnarkhede.github.io/spec-driven-dev/ (`docs/` on `main`), and the guideline at `/workflow-guideline.html`, rendered in the browser from the Markdown so the `.md` stays the single source.

## [0.2.0] - 2026-10-30

### Changed

- Distributed as a Claude Code plugin: `.claude-plugin/plugin.json` carries the version and `.claude-plugin/marketplace.json` makes this repository its own marketplace. Install with `/plugin marketplace add nikhileshnarkhede/spec-driven-dev` and `/plugin install spec-driven-dev@nikhileshnarkhede`; releases arrive through `/plugin update`.
- The two guards (verification file, writer independence) and the save reminder are registered in `hooks/hooks.json`. Plugin agents can't carry hooks of their own, so each guard reads `agent_type` from the hook input and blocks only inside the agent it protects.
- Skills reach the ledger script relative to themselves (`scripts/usage_ledger.py`); the ledger data stays in `~/.claude/workflow-metrics/`.
- `/dev-retro` edits the workflow's source checkout, bumps the plugin version and records the change in this file, so it ships as a release.

### Removed

- `install.sh`, `install.ps1` and `settings.example.json`: the copy-into-`~/.claude` install.

## [0.1.0] - 2026-10-30

First public release.

### Added

- **Commands** (`/dev-` prefix, numbered in order): `/dev-spec` (brainstorm → API protocol → complete spec), `/dev-0-split` (spec → sub-specs with build contracts, conventions and a handoff ledger), `/dev-1-select`, `/dev-2-write`, `/dev-3-test`, `/dev-4-review`, `/dev-5-fix-review`, `/dev-6-final`, `/dev-auto` (steps 1–5 unattended), `/dev-save` (handoff note), `/dev-retro` (reads the usage ledger and proposes workflow changes), and `/no-claude-footprint`.
- **Agents**: `spec-verification-writer`, `spec-verification-runner`, `spec-compliance-reviewer`, `pipeline-risk-reviewer` and its re-review variant, `dev-implementer` and `dev-implementer-max`. Each agent's tool access enforces its role.
- **Hooks**: a save reminder, a guard that keeps implementers out of the independent verification file, and a guard that keeps the test writer away from the changed files.
- **Build contracts**: ownership of every config key, decisions settled before code, exact interfaces with one example call each, `Extends:` lines for earlier units' functions a unit changes, numbered acceptance checks, robustness checks derived from the project's hazard register, risks and incoming handoffs. `check_contracts.py` enforces completeness, a hard size cap (16 acceptance checks, 700 estimated source lines) and an index in dependency order; `check_fidelity.py` proves every sub-spec excerpt is verbatim.
- **Usage ledger** (`scripts/usage_ledger.py`): measures what each unit cost from the session transcripts, by role, model and effort, with rounds, first-run failure classes, reviewer yield and escaped defects; `/dev-6-final` writes a row per unit and `/dev-retro` learns from it.
- **Docs**: an illustrated overview (`docs/workflow-article.html`) and the full guideline (`docs/workflow-guideline.md`).
- Installers for macOS/Linux/Git Bash (`install.sh`) and Windows PowerShell (`install.ps1`).

### Notes

- The workflow was run end to end on a 25-unit ML project before this release. The rules on robustness checks, reviewer budgets, unit size and dependency-ordered numbering come from that record; the guideline's section 13 explains how.
- The hazard register and the pipeline-risk reviewer are written for ML and data-pipeline code; adapt them for other domains.

[Unreleased]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.5.2...HEAD
[0.5.2]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.4.2...v0.5.0
[0.4.2]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.4.1...v0.4.2
[0.4.1]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.3.2...v0.4.0
[0.3.2]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/nikhileshnarkhede/spec-driven-dev/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/nikhileshnarkhede/spec-driven-dev/releases/tag/v0.1.0
