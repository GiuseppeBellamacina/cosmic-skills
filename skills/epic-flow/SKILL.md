---
name: epic-flow
description: Runs a piece of work on a project as an epic on GitHub - plan, one epic issue with a sub-issue per macro-step, an epic branch, one short branch per sub-issue merged back into the epic branch one at a time - then stops and asks before merging the epic into the main branch. Use when the user asks to work, build, fix or refactor "with the epic flow", "come al solito", "a epica", "with epic and sub-issues", or asks to plan a project/feature and track it with issues and branches. Not for a one-line fix.
---

# Epic flow

The user's usual way of working on a project. Follow it in order and do not skip the stops.

## Rules that hold the whole time

- **Subagents**: at most **two at once**. Use one only when it saves real work (a wide search, an independent piece of code); otherwise do the step yourself. Pick the cheapest model that does the job as well as a dearer one: `sonnet` for almost everything, `haiku` when the task is plainly simple (a rename, a mechanical edit, a lookup). Both are the latest version of their family; never reach for opus unless the user asks.
- **No co-author, no attribution**: never add `Co-Authored-By`, "Generated with Claude" or similar to commits, PRs or issues, unless the user explicitly says to.
- **Assignee**: every issue you create (epic and sub-issues) and every PR you open is assigned to the user: `--assignee @me`.
- **Language**: write issues, commit messages and PRs in the language the user is writing in, matching the repo's habit if it has one.
- **Do not do outward-facing things the flow does not name.** The flow creates issues, branches, pushes its own branches and merges sub-branches into the epic branch. Merging the epic into the main branch, force pushes and deleting anything but the finished sub-branches always wait for the user.
- If `mcp__omniboard__plan` exists, mirror the macro-steps in it (start/done as you go) and close it at the end.

## 0. Preflight

Run, and fix or ask about anything that fails:

```bash
git status --short            # a dirty tree: ask before starting
gh auth status
gh repo view --json nameWithOwner,defaultBranchRef,hasIssuesEnabled
```

The **base branch** is the one the user names; otherwise the repo's default branch (`main`/`master`, or the main development branch if the repo clearly uses one such as `develop`). Say which one you will use in one line.

## 1. Plan

If the user already gave or approved a plan in this conversation, use it. Otherwise make one now: the macro-steps in order, each one a piece that can be built, checked and merged on its own (not a task list of single edits). Show it briefly and go on; ask only if a choice would change the scope.

## 2. The epic and its sub-issues

1. Create the **epic issue**, label `epic` (create the label if missing): the goal, the plan in a line each, the base branch, and the epic branch name.

```bash
gh label create epic --color 5319E7 --description "Epic" 2>/dev/null || true
gh issue create --title "Epic: <goal>" --label epic --assignee @me --body-file <file>
```

2. Create one **sub-issue per macro-step** (title, what is done when it is done, how to check it) and link it to the epic as a real GitHub sub-issue:

```bash
gh issue create --title "<step>" --assignee @me --body-file <file>       # prints the URL: note the number N
ID=$(gh api repos/{owner}/{repo}/issues/N --jq .id)           # the numeric id, not the number
gh api -X POST repos/{owner}/{repo}/issues/EPIC/sub_issues -F sub_issue_id=$ID
```

If the sub-issues call is refused (not enabled for the repo), put a task list in the epic body instead (`- [ ] #N step`) and edit it as steps close.

3. Create the **epic branch** from the base branch and push it:

```bash
git switch <base> && git pull --ff-only
git switch -c epic/<EPIC>-<slug>
git push -u origin epic/<EPIC>-<slug>
```

## 3. One sub-issue at a time

For each sub-issue, in order, never two branches open at once:

1. `git switch epic/<EPIC>-<slug>` then `git switch -c <feat|fix>/<N>-<slug>` (from the **epic branch**, not from the base).
2. Implement it, calling subagents (rules above) when it helps. Run the project's tests/checks that cover the change. Commit with a message that says what and why and ends with `Refs #N`.
3. When it is done and checked: merge into the epic branch, push it, delete the finished branch, and close the sub-issue with a short comment saying what was done.

```bash
git switch epic/<EPIC>-<slug>
git merge --no-ff <feat|fix>/<N>-<slug> -m "Merge #N: <step>"
git push
git branch -d <feat|fix>/<N>-<slug>
gh issue close N --comment "Done in <short sha>: <one line>"
```

   A merge into a non-default branch does not close issues by itself: the explicit `gh issue close` is what closes it.
4. If tests fail or the merge conflicts and you cannot settle it cleanly, stop and tell the user; do not merge a broken step.

If the work shows the plan was wrong (a missing step, a step that is not needed), add or close a sub-issue and say so; do not drift silently.

## 4. All sub-issues closed: stop and report

Tell the user, briefly: the epic number and branch, the sub-issues closed with one line each, anything left over or worth a look. Then **ask which of two things to do** and wait:

- **Another round on the same epic**: new macro-steps become new sub-issues of the same epic and go through step 3 again.
- **Close the epic**: merge the epic branch into the base branch (or the one the user names) and close the epic issue in the same move.

## 5. Closing the epic (only after the user says so)

Merge with a closing keyword in the merge commit so the epic closes when it reaches the default branch:

```bash
git switch <target> && git pull --ff-only
git merge --no-ff epic/<EPIC>-<slug> -m "Merge epic: <goal>" -m "Fixes #<EPIC>"
git push
```

If the target is not the repo's default branch, the keyword does nothing: close the epic by hand (`gh issue close <EPIC> --comment "Merged into <target>"`). If the repo requires pull requests for that branch, open one instead (`gh pr create --base <target> --head epic/... --assignee @me --body "Fixes #<EPIC>"`) and tell the user it is waiting for review rather than merging it yourself. Afterwards, delete the epic branch (local and remote) only if the user says so.
