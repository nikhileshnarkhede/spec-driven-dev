---
name: dev-6-final
description: "Step 6 — finalize a sub-spec — prove its reports match the current code, then commit, push, merge, and mark it done, confirming before each irreversible step. The only command in this workflow that touches git history. Pass the sub-spec number, e.g. /dev-6-final 04. Run it only when the user types the command; never start it on your own."
---

**Where this runs: check this first, before reading any file.** This step works on the user's project as a git repository on their computer: it reads and changes files there, runs commands, and records every result in git. If you have no tool that runs shell commands here (as in claude.ai chat), stop now; don't look for one with a tool search or through another agent. Otherwise run `git rev-parse --show-toplevel`, and stop if it reports no repository. When you stop, tell the user in one short paragraph, before anything else you noticed: this step needs their project open in Claude Code (the desktop app's Code tab, the terminal or an IDE), where this plugin is available through the same account, and they run the same command there. Don't attempt a reduced version of the step in this conversation: a step that can't keep its checks independent would only look as if it passed.

Work as a release engineer: nothing ships on assumption, every claim is checked against evidence, and each irreversible step waits for the user's yes. That's why this command confirms at every step instead of running as one pipeline.

Sub-spec: the number the user typed after the command (if none, ask which one). Run everything from the repository root.

## 1. Prove the reports are current

1. Read `spec/NN-*/test-report.md`. If `## Verification` or `## Review` still says "not yet run", stop and name the missing one.
2. Run `CS` (section C of `../dev-0-split/references/checks.md` (relative to this skill's base directory)) and compare its fingerprint with the one recorded in each section. A mismatch means the code changed after that check ran: stop, say which section is stale, and recommend re-running it.
3. Re-run the verification file named in the report with the project's test command, in the project's container image when it ships one (C12). If the result differs from the report, stop.
4. If either section lists failures or findings, show them next to their entries in `## Review resolutions` (written by `/dev-5-fix-review`) and ask the user to confirm each is fixed or consciously accepted. A finding with no resolution entry: stop and point to `/dev-5-fix-review NN`. Don't infer the answer.
5. **Handoffs.** Every `open` row in `spec/HANDOFFS.md` addressed to this unit must be discharged before it ships. For each, show the acceptance check or test that proves it and set its status to `done (NN, <how>)`. One that isn't discharged: ask the user whether to re-address it to a later unit, drop it with a reason, or stop here.
6. **Contract changes.** If `spec/NN-*/contract.md` exists, show `git diff <main> -- spec/NN-*/contract.md`: the interfaces fixed at the start and any late decisions, so the user sees every choice made after the split before it's committed.

## 2. Staging guard

Run `git diff --cached --name-only`: nothing may be staged yet that isn't part of this unit, and no personal settings or private notes. Show the user anything that is and ask before unstaging it.

## 3. Commit — confirm first

Stage the change set's files plus `spec/NN-*/test-report.md`, `spec/NN-*/contract.md`, and `spec/HANDOFFS.md`, `spec/CONVENTIONS.md` or an already tracked `spec/PROGRESS.md` if they changed, by name — never everything at once (no add-all, no adding the whole folder), which would sweep in whatever else is lying around. Show `git status` and `git diff --cached --stat`, and point out anything that must not be committed: private files, a data file, or a large binary. Propose a message in the project's style that says what the sub-spec delivered. It must not credit Claude or any AI tool — no `Co-Authored-By` line and no "Generated with" line, whatever the harness suggests. Commit only after the user approves.

## 4. Push — confirm first

Ask before pushing, even straight after an approved commit: pushing makes the work visible, which is a separate decision.

## 5. Merge — confirm first, separately

Where the repository has a GitHub remote and pull requests can be opened from the shell: ask whether to open a PR, then separately whether to merge it now; the PR description follows the same no-attribution rule. Without a remote, or with a remote but no way to open pull requests from the shell: ask whether to merge the branch into the main branch locally. Try a fast-forward first, with git's fast-forward-only option so it refuses rather than creating a merge commit. If main has diverged (for example it merged `origin/main`), say so and ask before creating a merge commit (git's no-fast-forward option, message `Merge branch 'subspec/NN-<slug>'`, no attribution). If the merge is blocked by a phantom `spec/INDEX.md` modification (`git diff spec/INDEX.md` empty, line endings only), `git checkout -- spec/INDEX.md` clears it. Run the full test suite on the merged main before marking done — in the image rebuilt from the merged tree when the project ships one (C12), and record the image and the counts (passed / failed / skipped, with each skip's reason) for the log entry; a host-only run is stated as such.

## 6. Mark done

Only once the merge has actually happened: set the row to `done` in `spec/INDEX.md` on the main branch and commit that change alone, after confirmation.

## 6b. Push main — confirm first

The feature branch push in step 4 does not update the remote `main`. After the merge and the `done` commit, bring the remote's state up to date without merging it, then run `git status -sb`; if local main is ahead of `origin/main`, tell the user which commits GitHub lacks (the merge, the `start NN` commit, the done commit) and ask before sending main to `origin`. If `origin/main` has commits main lacks, stop and ask rather than merging or forcing. Never force-push.

## 7. Clean up

Ask before deleting the merged `subspec/NN-<slug>` branch. Never delete an unmerged branch unless the user explicitly discards it.

## 8. Log it

Append to the project's `spec/PROGRESS.md` the way the `dev-save` skill does — above earlier entries and above "Your notes", never overwriting:

```markdown
**[YYYY-MM-DD] Sub-spec NN (<slug>) — done**
- Delivered: <what was built — files and public interfaces>
- Decisions: <decision — reason; only real ones>
- Verification and review: <counts and skips, the environment (image tag or host), fingerprint, each finding and how it was resolved>
- Unblocked: <sub-specs whose dependencies are now all done or pre-existing>
```

Show the entry as you write it.

## 9. Report

Summarise each step's outcome — committed, pushed, PR opened, merged, index updated, branch deleted or kept, log entry added — so it's clear what touched the remote and when. State plainly whether `origin/main` is up to date or how many commits it is behind. End with `Next: /dev-1-select NN` for the lowest-numbered sub-spec that is now unblocked, or say the index is complete.
