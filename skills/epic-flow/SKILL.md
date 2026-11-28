---
name: epic-flow
description: Runs a piece of work on a project as an epic on GitHub - plan, one epic issue with a sub-issue per macro-step, an epic branch, one short branch per sub-issue, each merged back into the epic branch through its own pull request, one at a time - then stops and asks before merging the epic into the main branch. Use when the user asks to work, build, fix or refactor "with the epic flow", "come al solito", "a epica", "with epic and sub-issues", or asks to plan a project/feature and track it with issues and branches. Not for a one-line fix.
---

# Epic flow

The user's usual way of working on a project. Follow it in order and do not skip the stops.

## Rules that hold the whole time

- **Subagents**: at most **two at once**. Use one only when it saves real work (a wide search, an independent piece of code); otherwise do the step yourself. Pick the cheapest model that does the job as well as a dearer one: `sonnet` for almost everything, `haiku` when the task is plainly simple (a rename, a mechanical edit, a lookup). Both are the latest version of their family; never reach for opus unless the user asks.
- **No co-author, no attribution**: never add `Co-Authored-By`, "Generated with Claude" or similar to commits, PRs or issues, unless the user explicitly says to.
- **Assignee**: every issue you create (epic and sub-issues) and every PR you open is assigned to the user: `--assignee @me`.
- **Language**: write issues, commit messages and PRs in the language the user is writing in, matching the repo's habit if it has one.
- **Do not do outward-facing things the flow does not name.** The flow creates issues, branches, pushes its own branches, opens a pull request from each sub-branch into the epic branch and merges it. Merging the epic into the main branch, force pushes and deleting anything but the finished sub-branches always wait for the user.
- If `mcp__omniboard__plan` exists, keep the whole flow in it as described in **The plan in omniboard** below.

## The plan in omniboard

Only when the tool `mcp__omniboard__plan` exists. The user watches the epic on the board, so the plan is the epic: one top-level step per piece of work, and under each sub-issue its own nested micro-steps (the board shows these indented, the way it shows any micro-step). Make it right after step 1 (the plan), before anything is created.

- `set` with the title `Epic: <goal>` and these top-level steps, in order: `Epic issue, sub-issues and epic branch`, then **one step per macro-step** (a sub-issue each), then `Report and decision`.
- Under the first step, `add` its micro-steps: `Create the epic issue`, `Create the sub-issues and link them`, `Create and push the epic branch`. Mark each done as you do it. Once the issues exist, `edit` each macro-step's text to start with its number (`#12 <step>`) so the board shows which issue it is.
- Under each macro-step, when you start it (`start` on the step, then one `add` per micro-step, all before you begin, so the board shows the whole sub-plan at once): `Branch <feat|fix>/<N>-<slug> from the epic branch`, `Implement <what, in a few words>` (one micro-step per real part of the work, from the issue's own list; no more than about four), `Run the checks`, `Push and open the PR into the epic branch`, `Merge the PR and close #N`. `start` and `done` each micro-step as you do it; `done` the macro-step only after its last micro-step. A step the user added or changed is theirs: do it, or ask.
- A micro-step cannot be added to a step that is already done, so add them when you start the step, not after.
- If the work shows the plan was wrong, change the board with the same change as the issues: `insert` a new macro-step after the one it follows (and give it micro-steps when you start it), `skip` one that is no longer needed. Say so in the epic as well.
- `Report and decision` is `start`ed when step 4 begins and **stays open while you wait for the user**: that is the one case where the plan is left open when you answer. Under it `add` `Report the epic` and `Wait for the user's choice`. On "another round", `insert` the new macro-steps before it, with their issues. On "close the epic", `add` `Merge the epic into <target>` and `Close the epic issue` and `done` the step at the end of step 5; then every step is done and the plan is closed.
- If the user stops the flow, `stop` the plan.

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
3. When it is done and checked: push the branch and **open a pull request from it into the epic branch**, never a local merge. The PR is what closes the sub-issue: it says `Closes #N`, and once it is merged the sub-issue is closed with a comment that points to the PR.

```bash
git push -u origin <feat|fix>/<N>-<slug>
gh pr create --base epic/<EPIC>-<slug> --head <feat|fix>/<N>-<slug> --assignee @me \
  --title "<step>" --body-file <file>        # what was done, how it was checked, and a last line: Closes #N
gh pr merge <PR> --merge --delete-branch     # a merge commit: the sub-issue stays one unit in the epic branch
git switch epic/<EPIC>-<slug> && git pull --ff-only
gh issue view N --json state --jq .state     # still OPEN? then close it by hand, below
gh issue close N --comment "Done in PR #<PR>: <one line>"
```

   `Closes #N` only closes an issue when the PR reaches the repo's default branch. The epic branch is not that, so the explicit `gh issue close` after the merge is what closes the sub-issue; skip it only if the issue already shows CLOSED.
4. If the checks fail, the PR conflicts, or the epic branch asks for a review or a check you cannot satisfy, stop and tell the user. Do not merge a broken step, and never force it (`--admin`, bypassing protection).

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
