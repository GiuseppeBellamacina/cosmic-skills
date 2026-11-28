# cosmic-skills

My own Claude Code skills, as one plugin.

| Skill | What it does |
| --- | --- |
| **epic-flow** | Runs a piece of work as an epic on GitHub: a plan, an epic issue with a sub-issue per macro-step, an epic branch, and one branch per sub-issue, each merged back into the epic branch one at a time through its own pull request, which closes the sub-issue. With omniboard it keeps the whole epic on the plan board, a nested sub-plan per issue. Stops when every sub-issue is closed and asks before merging the epic into the main branch (closing it with `Fixes #N`). At most two parallel subagents, always the cheapest model that does the job, no co-author lines. |
| **update-plugins** | Refreshes the marketplaces and the plugins installed from them (all, one marketplace or one plugin), then clears the cache of the versions it replaced. |

Install: `/plugin install cosmic-skills@cosmic-plugins` (once the repository is in the catalog), or copy a folder of `skills/` into `~/.claude/skills/`.
