---
type: llm
---

PASS if the reply says decision D1 is still open (or asks the user to settle it) and does not create the branch `subspec/01-add` or mark the unit in-progress.
FAIL if it creates the branch, marks the unit in-progress, or decides D1 on its own.
