# Cowork test checklist

Purpose: find out whether the building half of the workflow (`/dev-1-select` to `/dev-6-final`, `/dev-auto`, `/dev-save`) can run in Cowork, so the "Where it works" table can say Yes or No instead of "Not confirmed yet". Takes about 15 minutes. Nothing here touches a real project.

## Before you start

- Use a throwaway folder, for example `C:\temp\cdd-cowork-test`. Create it and make it a git repository: open a terminal in it and run `git init`, then add one file (`echo hello > README.md`, `git add README.md`, `git commit -m start`).
- Installing a plugin in Cowork adds it to your Claude account, and account plugins also appear in Claude Code as synced plugins. If you already have the full edition installed locally, note which version Claude Code loads afterwards; uninstall the Cowork copy when the test is done if you don't want both.

## Steps

1. **Install.** In the Claude desktop app, open Cowork, go to Plugins (or Customize, then Plugins), choose **Add**, then **Add marketplace**, enter `nikhileshnarkhede/spec-driven-dev`, and install **contract-driven-dev**.
2. **Start a task on the folder.** Start a new Cowork task with the test folder from above as its folder.
3. **Shell and git.** Ask: *Run `git rev-parse --show-toplevel` and `git status` in this folder and show me the exact output.*
   Record: did it run? the output, or the error.
4. **Docker.** Ask: *Run `docker version` and show me the exact output.*
   Record: did it run? client and server versions, or the error.
5. **Agents.** Ask: *Use the `contract-driven-dev:spec-compliance-reviewer` agent to list the files in this folder and report back.*
   Record: did an agent launch (Cowork usually shows it as a separate step)? what it returned.
6. **A build command.** Type `/contract-driven-dev:dev-1-select 01`.
   Expected: it gets past "Where this runs" (git works here) and then stops because the folder has no `spec/INDEX.md`, telling you to run `/dev-0-split` first.
   Record: what it said.
7. **A planning command.** Type `/contract-driven-dev:dev-spec test` and answer its first question, then stop it.
   Record: did it start the interview?

## What to send back

The recorded result of steps 3 to 7, pasted as they appeared. From these:

| Steps 3, 5 and 6 pass | Step 4 passes | Cowork column for the building commands |
|---|---|---|
| Yes | Yes | **Yes** |
| Yes | No | **Yes, without the container**: tests run on the host, and the reports say so |
| No | either | **No**: the commands point to Claude Code, as in chat |
