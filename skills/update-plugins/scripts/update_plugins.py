#!/usr/bin/env python3
"""Updates Claude Code marketplaces and the plugins installed from them, with the `claude plugin` CLI.

    update_plugins.py                 every marketplace, then every installed plugin that comes from one
    update_plugins.py <marketplace>   that marketplace, then only the plugins installed from it
    update_plugins.py <plugin>        the plugin's marketplace (its catalog is refreshed), then that plugin;
                                      `name` or `name@marketplace`
    add --json for one machine-readable report instead of the table.
    add --no-clean to keep the old versions (see below).

It runs `claude plugin marketplace update`, `claude plugin update` and the two `list` commands: nothing is
installed, removed or disabled, and a command a marketplace declares for an install is never accepted on the
user's behalf (the plugin is reported as needing confirmation, with the command).

After the updates it clears the plugin cache of the versions they replaced. Claude Code keeps each replaced version in
`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/` and marks it with a `.orphaned_at` file, but does not remove
it for a long while (a running session may still load it). A version is removed only if it is marked orphaned, is not
the installed one, and no session that is still alive holds it (`.in_use/<pid>`). The clean-up stays inside the scope
of the update: one plugin, one marketplace, or everything.

Exit status: 0 done (even if a plugin failed: it says so), 2 the name is ambiguous or unknown, 1 the CLI is missing.
"""
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

CLAUDE = shutil.which('claude')


def run(*args, timeout=180):
    """One CLI call, never interactive. Returns (exit code, stdout, stderr)."""
    try:
        p = subprocess.run([CLAUDE or 'claude', *args], capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL, encoding='utf-8', errors='replace')
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, '', f'timed out after {timeout} s'


def last_json(text):
    for line in reversed(text.strip().splitlines()):
        line = line.strip()
        if line.startswith('{'):
            try:
                return json.loads(line)
            except ValueError:
                pass
    return None


def listing(*args):
    code, out, err = run(*args, '--json')
    if code != 0:
        sys.exit(f'claude {" ".join(args)} failed: {err.strip() or out.strip()}')
    return json.loads(out)


def resolve(target, marketplaces, plugins):
    """What the name means: ('all',), ('marketplace', name), ('plugin', id), or ('error', why)."""
    if not target:
        return ('all',)
    low = target.lower()
    as_market = [m for m in marketplaces if m.lower() == low]
    as_plugin = [p['id'] for p in plugins if p['id'].lower() == low or p['id'].split('@')[0].lower() == low]
    if as_market and as_plugin:
        return ('error', f'"{target}" is a marketplace and also a plugin ({", ".join(as_plugin)}): say which one')
    if as_market:
        return ('marketplace', as_market[0])
    if len(as_plugin) == 1:
        return ('plugin', as_plugin[0])
    if len(as_plugin) > 1:
        return ('error', f'"{target}" is installed from several marketplaces ({", ".join(as_plugin)}): give name@marketplace')
    return ('error', f'no marketplace or installed plugin called "{target}". Marketplaces: {", ".join(marketplaces) or "none"}. Plugins: {", ".join(p["id"] for p in plugins) or "none"}')


def update_marketplace(name=None):
    code, out, err = run('plugin', 'marketplace', 'update', *([name, '--json'] if name else []))
    result = last_json(out) or {}
    lines = (out + err).strip().splitlines()
    text = result.get('message') or (lines[-1] if lines else '')
    if code != 0:
        text = err.strip() or out.strip()
    text = (str(text).strip().splitlines() or [''])[-1]
    return {'name': name or 'all', 'ok': code == 0, 'message': str(text)[:200]}


def update_plugin(plugin):
    code, out, err = run('plugin', 'update', plugin['id'], '--json', '-s', plugin.get('scope', 'user'))
    r = last_json(out) or {}
    outcome = r.get('updateOutcome') or r.get('outcome') or ('error' if code else 'unknown')
    shown = r.get('shownCommand')
    if shown:
        outcome = 'needs_confirmation'
    return {
        'id': plugin['id'], 'scope': plugin.get('scope'), 'outcome': outcome,
        'old': r.get('oldVersion') or plugin.get('version'), 'new': r.get('newVersion'),
        'message': r.get('message') or err.strip() or out.strip()[-200:],
        **({'command': shown} if shown else {}),
    }


def pid_alive(pid):
    if os.name == 'nt':
        out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout
        return str(pid) in out.split()
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def cache_root(plugins):
    """The plugin cache, found from where an installed plugin lives (so a moved config folder still works)."""
    # A bundled plugin (cc-plugin-*@builtin) is listed with no installPath: only the ones that have a folder count.
    for p in (p for p in plugins if p.get('installPath')):
        parts = Path(p['installPath']).parts
        if 'cache' in parts:
            return Path(*parts[:parts.index('cache') + 1])
    return Path.home() / '.claude' / 'plugins' / 'cache'


def _make_writable(func, path, _exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def clean_orphans(plugins, market=None, plugin=None):
    """Removes the cached versions an update replaced, that no live session still holds.

    `market` limits it to one marketplace's folder, `plugin` (a (marketplace, name) pair) to one plugin's.
    Returns what it removed, and what it kept because a session is still using it."""
    root = cache_root(plugins).resolve()
    installed = {Path(p['installPath']).resolve() for p in plugins if p.get('installPath')}
    removed, kept, freed = [], [], 0
    if not root.is_dir():
        return {'removed': removed, 'kept_in_use': kept, 'freed_mb': 0.0}
    for m in sorted(root.iterdir()):
        if not m.is_dir() or m.name == 'builtin' or (market and m.name != market):
            continue
        for pl in sorted(m.iterdir()):
            if not pl.is_dir() or (plugin and (m.name, pl.name) != plugin):
                continue
            for ver in sorted(pl.iterdir()):
                real = ver.resolve()
                if not ver.is_dir() or not (ver / '.orphaned_at').exists() or real in installed:
                    continue
                if real.parent.parent.parent != root:
                    continue
                in_use = ver / '.in_use'
                holders = [int(f.name) for f in in_use.iterdir() if f.name.isdigit()] if in_use.is_dir() else []
                if any(pid_alive(h) for h in holders):
                    kept.append(f'{m.name}/{pl.name}/{ver.name}')
                    continue
                size = sum(f.stat().st_size for f in ver.rglob('*') if f.is_file())
                shutil.rmtree(ver, onerror=_make_writable)
                removed.append(f'{m.name}/{pl.name}/{ver.name}')
                freed += size
            if pl.is_dir() and not any(pl.iterdir()):
                pl.rmdir()
    return {'removed': removed, 'kept_in_use': kept, 'freed_mb': round(freed / 1e6, 1)}


def main(argv):
    if not CLAUDE:
        print('error: the `claude` command is not on the PATH', file=sys.stderr)
        return 1
    as_json = '--json' in argv
    names = [a for a in argv if not a.startswith('--')]
    marketplaces = [m['name'] for m in listing('plugin', 'marketplace', 'list')]
    plugins = listing('plugin', 'list')

    kind = resolve(names[0] if names else '', marketplaces, plugins)
    if kind[0] == 'error':
        report = {'status': 'ambiguous_or_unknown', 'message': kind[1]}
        print(json.dumps(report) if as_json else kind[1])
        return 2

    # A plugin that does not come from a marketplace (a folder, a built-in) has nothing to update here.
    def from_marketplace(p):
        return p['id'].split('@')[-1] in marketplaces

    skipped = [p['id'] for p in plugins if not from_marketplace(p)]
    if kind[0] == 'all':
        market_runs = [update_marketplace()]
        chosen = [p for p in plugins if from_marketplace(p)]
    elif kind[0] == 'marketplace':
        market_runs = [update_marketplace(kind[1])]
        chosen = [p for p in plugins if p['id'].split('@')[-1] == kind[1]]
        skipped = []
    else:
        plugin = next(p for p in plugins if p['id'] == kind[1])
        market = plugin['id'].split('@')[-1]
        # The plugin is only as new as its marketplace's catalog says: refresh that one first.
        market_runs = [update_marketplace(market)] if market in marketplaces else []
        chosen = [plugin]
        skipped = []

    results = [update_plugin(p) for p in chosen]

    # The installed versions are what they are now: list again before clearing what they replaced.
    cleaned = None
    if '--no-clean' not in argv:
        now = listing('plugin', 'list')
        if kind[0] == 'all':
            cleaned = clean_orphans(now)
        elif kind[0] == 'marketplace':
            cleaned = clean_orphans(now, market=kind[1])
        else:
            name, _, owner = kind[1].partition('@')
            cleaned = clean_orphans(now, plugin=(owner, name))
    report = {'status': 'done', 'scope': kind[0], 'marketplaces': market_runs, 'plugins': results, 'skipped': skipped, 'cleaned': cleaned}
    if as_json:
        print(json.dumps(report, indent=2))
        return 0

    print('Marketplaces:')
    for m in market_runs:
        print(f'  {"ok" if m["ok"] else "FAILED"}  {m["name"]}  {m["message"] if not m["ok"] else ""}'.rstrip())
    print('Plugins:')
    for r in results:
        change = f'{r["old"]} -> {r["new"]}' if r['new'] and r['new'] != r['old'] else (r['old'] or '')
        print(f'  {r["outcome"]:<20} {r["id"]}  {change}')
        if r['outcome'] not in ('up_to_date', 'updated'):
            print(f'      {r["message"]}')
        if r.get('command'):
            print(f'      the marketplace declares this command: {r["command"]}')
    if skipped:
        print('Not from a marketplace, left alone: ' + ', '.join(skipped))
    if cleaned is not None:
        print(f'Cache: removed {len(cleaned["removed"])} old versions ({cleaned["freed_mb"]} MB)'
              + (f'; kept {len(cleaned["kept_in_use"])} that a running session still uses' if cleaned['kept_in_use'] else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
