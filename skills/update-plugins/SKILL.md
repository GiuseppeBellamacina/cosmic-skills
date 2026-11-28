---
name: update-plugins
description: Updates the user's Claude Code marketplaces and the plugins installed from them: all of them, or just one marketplace (and only its plugins), or just one plugin if given a name. Afterwards it clears the plugin cache of the old versions the update replaced, so the cache does not keep growing. Use whenever the user asks to update, upgrade, refresh or check for new versions of their plugins or marketplaces ("aggiorna i plugin", "aggiorna i marketplace", "update my plugins", "update omniboard", "refresh cosmic-plugins", "are my plugins up to date?"), even if they never say "marketplace" or name a command.
---

# Update plugins and marketplaces

A plugin is only as new as the catalog its marketplace last fetched, so an update is two steps: refresh the marketplace, then update the plugin. This skill does both, for everything or for the one thing the user names, and tells them what actually changed.

## What to run

Run the bundled script with the optional name the user gave (nothing, a marketplace, a plugin, or `plugin@marketplace`):

```bash
python "<this skill's base directory>/scripts/update_plugins.py" [name]
```

The base directory is given when the skill is invoked. Add `--json` if you want to read the result as data. The script takes the CLI as it is (`claude plugin marketplace update`, `claude plugin update`, and the two `list` commands), so nothing is installed, removed or disabled. The one thing it deletes itself is the cache of versions an update replaced (see "Cache clean-up").

| The user says | The script does |
| --- | --- |
| nothing, or "all" | every marketplace, then every installed plugin that comes from one |
| a marketplace name (`cosmic-plugins`) | that marketplace, then **only** the plugins installed from it |
| a plugin name (`omniboard`, `omniboard@cosmic-plugins`) | that plugin's marketplace is refreshed, then that plugin |

If the user gives a name, pass it as written; the script finds out whether it is a marketplace or a plugin. Do not guess which marketplaces or plugins exist, and do not run `claude plugin install`, `remove`, `disable` or `marketplace add/remove`: the user asked for an update.

## When the script stops (exit status 2)

It prints why. Two cases, and both are for the user to settle:

- **Ambiguous**: the name is both a marketplace and a plugin, or a plugin installed from two marketplaces. Ask which one (the message lists the choices) and run it again with `name@marketplace` or the marketplace's name.
- **Unknown**: it lists the marketplaces and plugins that exist. Offer the closest one; do not pick for them.

## Reading the result

For each plugin the script reports an outcome and the versions:

- `up_to_date`: nothing to do. Say so in a few words.
- `updated`, or a new version after the old one: say `name 0.3.0 -> 0.3.1`.
- `needs_confirmation`: the marketplace declares a command to run for this install. Show the user the command it printed and ask; do not accept it for them (`-y`, `--accept-command`) unless they say yes to that exact command.
- anything else (`error`, a message): say which plugin and why, without hiding it among the successes. One failed plugin does not mean the others failed.
- "Not from a marketplace, left alone": plugins loaded from a folder or built in have no marketplace to update from; mention them once.

Keep the answer short: one line saying how many were updated, the list of what changed, then anything that needs the user. A table is fine when several changed.

## Cache clean-up (automatic)

Every update leaves the replaced version in `~/.claude/plugins/cache/` marked as orphaned, and Claude Code removes those only after a long while, so the cache grows with every update. The script clears them as its last step, within the same scope as the update (one plugin, one marketplace, or everything), and prints one line: `Cache: removed N old versions (X MB); kept M that a running session still uses`.

What it removes, and why it is safe: only versions marked orphaned, that are not the one installed, and that no live session holds (each session leaves a file named after its process id in the version's `.in_use` folder, and the script checks the process is still alive). Whatever a running session still uses is kept, which is why the line can say "kept M": those go on their own once the session ends, or at the next update. Do not remove them by hand, and do not delete installed versions to save space: the installed plugins are most of the cache (a single large plugin can be most of it), and removing one means reinstalling it.

Pass `--no-clean` to the script only if the user asks to keep the old versions. Mention the cache line in the answer only when it removed something (say how much space came back) or when the user asked about disk space.

## After an update

An update changes files on disk; a running session keeps the old code until it reloads. Tell the user, once, to run `/reload-plugins` (or restart Claude Code) to use the new versions, and only if something was actually updated. If everything was up to date, say that and nothing more.

If `python` is not available, run the same steps by hand: `claude plugin marketplace update [name]`, then `claude plugin update <name>@<marketplace>` for each plugin (`claude plugin list --json` shows what is installed and from where).
