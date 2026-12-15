# Contract-Driven Dev

Build a large project from one complete spec with Claude Code, one piece at a time. No piece reaches `main` without independent evidence that it does what the spec says.

This is the **directory edition**: everything is Markdown instructions that Claude follows. It contains no scripts and no pre-approved commands. The [full edition](https://github.com/nikhileshnarkhede/spec-driven-dev) adds guards that enforce the test writer's independence, scripts for the checks, and a usage ledger that measures every unit's cost by role, model and effort. The two editions run the same workflow; the difference is how much of it is enforced rather than instructed.

## The workflow

| Step | Command | What it does |
|---|---|---|
| spec | `/dev-spec` | Turns a brainstorm into an API protocol and a complete spec whose sections are the future units, in dependency order. |
| 0 | `/dev-0-split` | Splits the spec into small sub-specs, each a word-for-word excerpt, and writes a build contract per unit: ownership, settled decisions, exact interfaces, numbered acceptance checks, risks. |
| 1 | `/dev-1-select NN` | Checks the unit's contract is complete, creates its branch, brings the contract up to date with the code that exists. |
| 2 | `/dev-2-write NN` | Proposes interfaces and a plan, writes code only after you approve. |
| 3 | `/dev-3-test NN` | A writer agent derives tests from the contract alone; a runner agent runs them and classes every failure. |
| 4 | `/dev-4-review NN` | Two read-only reviewers in parallel: spec compliance and ML/data-pipeline risk. |
| 5 | `/dev-5-fix-review NN` | You decide fix, accept or reject for each finding; every answer is recorded. |
| 6 | `/dev-6-final NN` | Proves the reports match the current code, then commits, pushes and merges, asking before each step. |
| auto | `/dev-auto NN` | Steps 1 to 5 unattended, in up to three rounds; stops before step 6. |
| any | `/dev-save` | Writes a handoff note to `spec/PROGRESS.md` whenever you stop. |
| retro | `/dev-retro` | Reads the finished units' test reports and proposes changes to the workflow; you approve each. |

Each command ends by printing the next one to run.

## What this edition does differently

- **Checks are procedures, not scripts.** The contract check, the excerpt fidelity check, the change-set fingerprint and the interface surface are written out in `skills/dev-0-split/references/checks.md`, and Claude carries them out with its own tools and plain `git` commands.
- **Independence is instructed, not enforced.** The test writer is told never to open the implementation, the reviewers to use only read tools, the implementers never to edit the verification file. Nothing technical stops them.
- **The log is a plain file.** `/dev-save` and `/dev-6-final` write to `spec/PROGRESS.md`. Claude Code doesn't load it at the start of a session; the commands read it when they need it.
- **No usage ledger.** `/dev-retro` works from the test reports and the model usage the agents report, not from measured cost per role and model.
- **Every git command asks.** No command is pre-approved.

## Data handling

The plugin makes no network calls, reads nothing private from your machine and has no MCP servers. Its commands run `git` in your repository and your project's tests (in a Docker container when the project ships one), and push or open a pull request only when you confirm it in `/dev-6-final`. It writes `Complete spec/` (with your approval), `spec/` (sub-specs, contracts, test reports, the handoff ledger, and the log `spec/PROGRESS.md`, which you can keep out of git) and the code and tests you approve. `/dev-retro` appends the workflow changes you approve to `spec/WORKFLOW-CHANGES.md` in your project.

## Getting it

This edition comes from Claude's plugin directory. The [full edition](https://github.com/nikhileshnarkhede/spec-driven-dev) comes from its own repository, whose README explains how to add it.

Use one edition or the other, not both: they share their command names.

## Where it works

This edition can be added on claude.ai, in Cowork and in Claude Code. The planning half of the workflow works everywhere; the building half needs your project as a git repository with a shell and the plugin's agents, which claude.ai chat doesn't provide:

| Commands | claude.ai chat | Cowork | Claude Code |
|---|---|---|---|
| `/dev-spec`, `/dev-0-split`, `/dev-retro` (planning) | Yes: upload your notes, spec or test reports, and get the result back as files | Yes | Yes |
| `/dev-1-select` to `/dev-6-final`, `/dev-auto`, `/dev-save` (building) | No: the command says so and sends you to Claude Code | Not confirmed yet | Yes |

In chat, a build command checks first and stops with a pointer to Claude Code rather than run a weaker version of itself.

## Requirements

For the building half: Claude Code with access to Opus and Sonnet, git, and your project's test framework. The workflow assumes the project's tests run in a container the project ships; `/dev-0-split` makes it the first unit when there is none.

## License

MIT. Author: Nikhilesh Narkhede.
