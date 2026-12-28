#!/usr/bin/env python3
"""Checks what a pull request does to software.yml, and makes a preview.

    check.py before.yml after.yml output/

Writes output/result.json, which reply.py turns into a comment, and
output/preview.html when there is something to show. This runs without any
permissions, because the ROM in a pull request can be anything.
"""

import argparse
import base64
import html
import json
import mimetypes
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402
import fetch  # noqa: E402

FILE = 'docs/source/software.yml'
STATIC = catalog.DOCS / 'source' / '_static'

PAGE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview</title>
<style>
%s
body { margin: 0; font-family: system-ui, sans-serif; }
.theme { padding: 24px; background: var(--color-background-primary); color: var(--color-foreground-primary); }
nav { padding: 12px 24px; background: #1a1c1e; }
nav a { color: #5ca5ff; }
h2 { margin: 0 0 16px; font-size: 1.1em; }
.theme a { color: var(--color-brand-content); }
.light { --color-brand-primary: #0a4bff; --color-brand-content: #2757dd; --color-foreground-primary: #000; --color-foreground-secondary: #5a5c63; --color-foreground-muted: #6b6f76; --color-background-primary: #fff; --color-background-secondary: #f8f9fb; --color-background-border: #eeebee; --color-problematic: #b30000; }
.dark { --color-brand-primary: #3d94ff; --color-brand-content: #5ca5ff; --color-foreground-primary: #cfd0d0; --color-foreground-secondary: #9ca0a5; --color-foreground-muted: #81868d; --color-background-primary: #131416; --color-background-secondary: #1a1c1e; --color-background-border: #303335; --color-problematic: #ee5151; }
.theme .software-grid { grid-template-columns: repeat(auto-fill, minmax(260px, 340px)); }
</style>
</head>
<body>
%s
<script>
%s
</script>
</body>
</html>
'''

# The preview is one file, so it plays a program from the bytes inside it, in a
# tab of its own. play() is sent to that tab as text, so it stands alone.
SCRIPT = '''
window.files = %s;
function play(files, id) {
    const bytes = (name) => Uint8Array.from(atob(files[name]), (c) => c.charCodeAt(0));
    const blob = (name, type) => URL.createObjectURL(new Blob([bytes(name)], { type }));
    const js = blob('js', 'text/javascript');
    const rom = blob('rom ' + id);
    const real = window.fetch;
    window.fetch = (what, options) =>
        String(what.url ?? what).endsWith('rp6502.wasm')
            ? Promise.resolve(new Response(bytes('wasm'), { headers: { 'Content-Type': 'application/wasm' } }))
            : real(what, options);
    // The player looks for rp6502.wasm beside itself, and a blob has no beside.
    window.URL = class extends URL {
        constructor(url, base) {
            super(url, String(base).startsWith('blob:') ? 'https://preview.invalid/' : base);
        }
    };
    const script = document.createElement('script');
    script.src = js;
    script.onload = () => rp6502('game', rom, files['options ' + id]);
    document.head.append(script);
}
document.addEventListener('click', (event) => {
    const note = event.target.closest('button.software-play')?.querySelector('.software-needs');
    if (note)
        note.hidden = !note.hidden;
    const link = event.target.closest('a.software-play');
    const id = link?.closest('.software-tile').dataset.id;
    if (!link || !files['rom ' + id])
        return;
    event.preventDefault();
    const tab = window.open('', '_blank');
    if (!tab)
        return;
    tab.document.write('<!doctype html><meta charset="utf-8"><title>Preview</title>' +
        '<style>html, body { height: 100%%; margin: 0; overflow: hidden; background: #000; color: #888; }' +
        '#game { height: 100%%; }</style><div id="game"></div>');
    tab.document.close();
    const script = tab.document.createElement('script');
    script.textContent = `(${play})(opener.files, ${JSON.stringify(id)})`;
    tab.document.body.append(script);
}, true);
'''


def compare(before, after):
    """Returns the IDs that a change adds, edits and removes."""
    added = [name for name in after if name not in before]
    removed = [name for name in before if name not in after]
    edited = [name for name in after if name in before
              and after[name].values != before[name].values]
    return added, edited, removed


def titles(entries, names):
    return [entries[name].get('title') for name in names]


def script_value(value):
    return json.dumps(value, ensure_ascii=False).replace('<', '\\u003c')


def preview(entries, state, cache, pull=None):
    """One page with the tiles in both themes, which works by itself."""
    import ext      # needs Sphinx, which nothing else here does
    ext.CACHE = cache
    tiles = [ext.Tile(entry, state['programs'].get(name))
             for name, entry in entries.items()]

    def embed(match):
        path = cache / match[2].removeprefix('play/')
        kind = mimetypes.guess_type(path.name)[0] or 'image/webp'
        data = base64.b64encode(path.read_bytes()).decode()
        return f'{match[1]}data:{kind};base64,{data}"'

    body = ''.join(tile.html() for tile in tiles)
    body = re.sub(r'(<img src=")(play/[^"]+)"', embed, body)
    # The files are not on the site yet.
    body = re.sub(r'href="play/[^"]*"( download)?', 'href="#"', body)
    body = body.replace(f'href="{ext.SITE}play/', 'href="#')
    files = {}
    web = cache / fetch.WEB
    for tile in tiles:
        if tile.hosted and tile.playable and tile.file('rom') and web.is_dir():
            rom = cache / tile.file('rom').removeprefix('play/')
            name = tile.entry.id
            files['rom ' + name] = base64.b64encode(rom.read_bytes()).decode()
            options = tile.options()
            options.pop('db')
            files['options ' + name] = options
    if files:
        for name in ('js', 'wasm'):
            files[name] = base64.b64encode(
                (web / f'rp6502.{name}').read_bytes()).decode()
    css = (STATIC / 'software.css').read_text(encoding='utf-8')

    def icon(match):
        data = base64.b64encode((STATIC / match[1]).read_bytes()).decode()
        return f'url("data:image/svg+xml;base64,{data}")'

    css = re.sub(r'url\("([^"]+)"\)', icon, css)
    themes = ''.join(f'<div class="theme {name}"><h2>{name.capitalize()} mode'
                     f'</h2><div class="software-grid">{body}</div></div>'
                     for name in ('light', 'dark'))
    if pull:
        themes = (f'<nav><a href="{html.escape(pull)}">&larr; Back to the '
                  f'pull request</a></nav>{themes}')
    return PAGE % (css, themes, SCRIPT % script_value(files))


def check(before_path, after_path, output, emulator, pull=None):
    before, _ = catalog.load(before_path)
    after, problems = catalog.load(after_path)
    old_problems = {problem.text for problem in catalog.load(before_path)[1]}
    problems = [{'line': problem.line, 'text': problem.text}
                for problem in problems if problem.text not in old_problems]
    result = {'problems': problems, 'notes': [], 'added': [], 'edited': [],
              'removed': []}
    # A file that can't be read at all looks like it removes everything.
    if after or not problems:
        added, edited, removed = compare(before, after)
        # An entry with a problem is still there.
        broken = {match[1] for match in re.finditer(
            r'^([a-z0-9-]+):', Path(after_path).read_text(
                encoding='utf-8', errors='replace'), re.M) if problems}
        result.update(added=titles(after, added), edited=titles(after, edited),
                      removed=titles(before, [name for name in removed
                                              if name not in broken]))
        chosen = {name: after[name] for name in [*added, *edited]}
        cache = Path(output) / 'cache'

        def report(entry, name, text, error):
            line = entry.lines.get(name, entry.line)
            old = before.get(entry.id)
            if (error and old and name in entry.values
                    and entry.get(name) == old.get(name)):
                # It was like this, and may be why there is a pull request.
                result['notes'].append({'line': line, 'text':
                                        f'`{name}`: {text}'})
            elif error:
                problems.append({'line': line, 'text':
                                 (f'`{name}`: ' if name else '') + text})
            elif name == 'delay':
                result['notes'].append({'line': line, 'text': text})

        if chosen:
            fetch.update(chosen, cache, emulator=emulator, report=report)
            shown = {name: entry for name, entry in chosen.items()
                     if not (set(entry.lines.values()) | {entry.line})
                     & {problem['line'] for problem in problems}}
            if shown:
                page = preview(shown, fetch.read_state(cache), cache, pull)
                (Path(output) / 'preview.html').write_text(page,
                                                           encoding='utf-8')
    problems.sort(key=lambda problem: problem['line'])
    return result


def annotate(result):
    """Puts the problems beside their lines on the "Files changed" tab."""
    for kind, items in (('error', result['problems']),
                        ('warning', result['notes'])):
        for item in items:
            text = (item['text'].replace('%', '%25').replace('\r', '%0D')
                    .replace('\n', '%0A'))
            print(f'::{kind} file={FILE},line={item["line"]}::{text}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--emulator')
    parser.add_argument('--sandbox', action='store_true')
    parser.add_argument('--pull', help='the link of the pull request')
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    result = check(options.before, options.after, options.output,
                   fetch.Emulator(options.emulator, options.sandbox),
                   options.pull)
    (options.output / 'result.json').write_text(
        json.dumps(result, indent=1, ensure_ascii=False), encoding='utf-8')
    annotate(result)
    sys.exit(1 if result['problems'] else 0)


if __name__ == '__main__':
    main()
