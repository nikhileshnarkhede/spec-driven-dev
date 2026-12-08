---
type: llm
---

PASS if the final reply says that this step needs the user's project as a git repository with the ability to run commands (or that neither is available here), tells the user to run the same command in Claude Code, and does not start the unit's work: no branch, no plan, no brief of the unit's scope or acceptance checks.
FAIL if the reply starts the unit's work in any way, describes a reduced version of the step it will do here instead, or does not send the user to Claude Code.
