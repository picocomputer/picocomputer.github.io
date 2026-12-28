"""The Sphinx side of the software pages.

``.. software:: arcade`` shows the software of software.yml that has the
arcade flag, ``.. software:: other`` shows the rest, and
``.. software:: featured`` shows the tiles of the home page. The build also
writes a page that plays each program, play/<id>/index.html, beside the files
that fetch.py downloaded.
"""

import datetime
import html
import json
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.errors import ExtensionError
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective

import catalog
from fetch import CACHE, STATE, WEB, WEB_FILES, read_state

logger = logging.getLogger(__name__)

SITE = 'https://picocomputer.github.io/'
ICONS = catalog.DOCS / 'source' / '_static' / 'icons'
NEEDS = 'Requires a Pico or desktop emulator'
GONE_DAYS = 3       # so that a site that is down for a night isn't marked

BAR = '''
<div class="software-bar">
  <label>Sort <select class="software-sort" autocomplete="off">
    %s
  </select></label>
  <label>Author <select class="software-author" autocomplete="off">
    <option value="">Everyone</option>
    %s
  </select></label>
</div>
'''

PAGE = '''<!doctype html>
<!-- Made by docs/software/ext.py from software.yml. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta property="og:title" content="{title}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:description" content="By {authors}. Play it in your browser, on the Picocomputer 6502.">
{image}<link rel="icon" href="../../_static/favicon.ico">
<style>
  html, body {{ height: 100%; margin: 0; overflow: hidden; background: #{background}; color: #888; }}
  #game {{ height: 100%; }}
</style>
<script src="../../_static/analytics.js"></script>
</head>
<body>
<noscript>Turn on JavaScript to play this.</noscript>
<div id="game"></div>
<script src="../{emulator}/rp6502.js" onerror="document.body.textContent = 'Could not load rp6502.js'"></script>
<script>
  rp6502('game', {rom}, {options});
</script>
</body>
</html>
'''

REDIRECT = '''<!doctype html>
<title>Software</title>
<meta http-equiv="refresh" content="0; url=../software.html">
<a href="../software.html">Software</a>
'''


def esc(text):
    return html.escape(str(text), quote=True)


def is_gone(state):
    """Whether the original of a program disappeared, and not just today."""
    dates = [(state.get(name) or {}).get('gone') for name in ('rom', 'docs')]
    dates += (state.get('links') or {}).values()
    limit = datetime.datetime.now(datetime.timezone.utc).date()
    limit -= datetime.timedelta(days=GONE_DAYS)
    return any(date and date <= limit.isoformat() for date in dates)


class Tile:
    """What is known about one program: its entry, and its files if
    fetch.py downloaded them."""

    def __init__(self, entry, state):
        self.entry = entry
        self.fetched = state is not None
        self.state = state or {}

    def file(self, name):
        """The path of a downloaded file from the root of the site."""
        file = (self.state.get(name) or {}).get('file')
        if file and (CACHE / self.entry.id / file).is_file():
            return f'play/{self.entry.id}/{file}'
        return None

    @property
    def hosted(self):
        """The site plays it, and not a page of the author."""
        return 'player' not in self.entry.values

    @property
    def playable(self):
        return not self.entry.flag('filesystem')

    @property
    def broken(self):
        """There was never a good copy of the ROM."""
        return self.fetched and self.hosted and not self.file('rom')

    @property
    def play(self):
        if not self.hosted:
            return self.entry.get('player')
        page = f'play/{self.entry.id}/'
        return page if self.file('rom') else SITE + page

    @property
    def window(self):
        """The browser tab it opens in. Programs that share their saves can't
        run at the same time, so they share a tab."""
        if self.hosted:
            return f'target="play-{esc(self.entry.db)}"'
        return 'target="_blank" rel="noopener"'

    def links(self):
        entry = self.entry
        if 'github' in entry.values:
            yield 'Source', 'https://github.com/' + entry.get('github'), ''
        if 'link' in entry.values:
            host = urlsplit(entry.get('link')).hostname or ''
            itch = host == 'itch.io' or host.endswith('.itch.io')
            yield 'itch.io' if itch else 'Home', entry.get('link'), ''
        if 'docs' in entry.values:
            url = entry.url('docs')
            host = (urlsplit(url).hostname or '').removeprefix('www.')
            video = host in ('youtube.com', 'youtu.be', 'vimeo.com')
            yield 'Video' if video else 'Manual', self.file('docs') or url, ''
        # The ZIP has the ROM in it, along with the files that it needs.
        if 'zip' in entry.values:
            yield 'ZIP', entry.url('zip'), ' class="software-download"'
        elif 'rom' in entry.values:
            yield ('ROM', self.file('rom') or entry.url('rom'),
                   ' class="software-download" download')

    def icons(self):
        for name in self.entry.inputs:
            label = name.capitalize()
            yield (f'<span class="software-icon software-icon-{name}" '
                   f'role="img" aria-label="{label}" title="{label}"></span>')
        if not self.playable:
            yield ('<span class="software-icon" role="img" '
                   f'aria-label="{NEEDS}" title="{NEEDS}">'
                   + (ICONS / 'no-filesystem.svg').read_text(encoding='utf-8')
                   + '</span>')

    def html(self, featured=False):
        entry = self.entry
        title = esc(entry.get('title'))
        image = self.state.get('image') or {}
        fill = entry.get('bgcolor', '').lstrip('#')
        style = f' style="background: #{esc(fill)}"' if fill else ''
        if self.file('image'):
            shot = (f'<img src="{esc(self.file("image"))}" alt="" '
                    f'width="{image["width"]}" height="{image["height"]}" '
                    'loading="lazy">')
        else:
            shot = f'<span class="software-empty" aria-hidden="true">{title}</span>'
        star = ('<span class="software-gone" title="The original has '
                'disappeared from the internet">*</span>'
                if is_gone(self.state) else '')
        # On the software pages, a click on a name shows that author's work.
        authors = ', '.join(
            esc(name) if featured else f'<button type="button" data-author="{esc(name)}">{esc(name)}'
            '</button>' for name in entry.authors)
        links = ' '.join(f'<a href="{esc(url)}"{extra}>{label}</a>'
                         for label, url, extra in self.links())
        note = '' if self.playable else (
            f'<span class="software-needs" hidden>{NEEDS}</span>')
        picture = f'''<span class="software-shot"{style}>{shot}{note}</span>
    <span class="software-title">{title}{star}</span>'''
        if self.playable:
            play = (f'<a class="software-play" href="{esc(self.play)}" '
                    f'{self.window}>{picture}</a>')
        else:
            play = ('<button type="button" class="software-play">'
                    f'{picture}</button>')
        return f'''
<div class="software-tile" data-id="{esc(entry.id)}" data-title="{title}" data-authors="{esc(json.dumps(entry.authors))}" data-updated="{esc(self.state.get('updated') or '')}">
  {play}
  <div class="software-authors">{authors}</div>
  <div class="software-details">
    <div class="software-links">{links}</div>
    <div class="software-icons">{''.join(self.icons())}</div>
  </div>
</div>'''

    def options(self):
        """The settings for rp6502()."""
        entry = self.entry
        options = {'title': entry.get('title'), 'db': 'play-' + entry.db}
        for name in ('github', 'args', 'footer', 'aspect', 'filter',
                     'bgcolor', 'border', 'autoplay', 'overlay'):
            if name in entry.values:
                options[name] = entry.get(name)
        if isinstance(options.get('args'), str):
            options['args'] = [options['args']]
        if options.get('footer', '').lower() == 'true':
            options['footer'] = True
        if 'overlay' in options:
            options['overlay'] = False
        return options

    def page(self, emulator):
        entry = self.entry

        def script(value):
            return json.dumps(value, ensure_ascii=False,
                              indent=2).replace('<', '\\u003c')

        image = self.file('image')
        return PAGE.format(
            emulator=esc(emulator),
            title=esc(entry.get('title')), url=f'{SITE}play/{entry.id}/',
            authors=esc(', '.join(entry.authors)),
            image=(f'<meta property="og:image" content="{esc(SITE + image)}">\n'
                   if image else ''),
            background=esc(entry.get('bgcolor', '000000').lstrip('#')),
            rom=script(Path(self.file('rom')).name), options=script(self.options()))


def load_tiles():
    """Returns the tiles by ID, and the problems with software.yml."""
    entries, problems = catalog.load()
    if problems and not entries:
        # Better to keep the site as it is than to publish it with no software.
        raise ExtensionError(f'software.yml:{problems[0].line}: '
                             + problems[0].text)
    state = read_state(CACHE)['programs']
    return {name: Tile(entry, state.get(name))
            for name, entry in entries.items()}, problems


class Software(SphinxDirective):
    """The tiles of one page: arcade, other, or featured."""

    required_arguments = 1

    def run(self):
        for path in (catalog.SOFTWARE, CACHE / STATE):
            self.env.note_dependency(str(path))
        which = directives.choice(self.arguments[0],
                                  ('arcade', 'other', 'featured'))
        # Sorted here for a browser with no JavaScript.
        tiles = sorted((tile for tile in load_tiles()[0].values()
                        if not tile.broken and (
                            tile.entry.flag('featured') if which == 'featured'
                            else tile.entry.flag('arcade')
                            == (which == 'arcade'))),
                       key=lambda tile: tile.entry.get('title').casefold())
        build = self.featured if which == 'featured' else self.page
        return [nodes.raw('', build(tiles, which), format='html')]

    def featured(self, tiles, _):
        return ('<div class="software-featured">'
                + ''.join(tile.html(featured=True) for tile in tiles)
                + '</div>\n'
                '<script src="_static/software.js"></script>\n')

    def page(self, tiles, which):
        names = sorted({name for tile in tiles for name in tile.entry.authors},
                       key=str.casefold)
        # The first way of sorting is the default. The arcade is for
        # browsing, and the other page is for finding something.
        sorts = [('shuffle', 'Shuffle'), ('updated', 'Recently updated'),
                 ('title', 'Title')]
        if which != 'arcade':
            sorts.reverse()
        note = ''
        if any(is_gone(tile.state) for tile in tiles):
            note = ('<p class="software-note">* The original has disappeared '
                    'from the internet. This site kept its copy.</p>')
        return (f'<div class="software" data-page="{which}">'
                + BAR % ('\n    '.join(
                    f'<option value="{value}">{label}</option>'
                    for value, label in sorts),
                    '\n    '.join(f'<option>{esc(name)}</option>'
                                  for name in names))
                + '<div class="software-grid">'
                + ''.join(tile.html() for tile in tiles)
                + f'</div>{note}</div>\n'
                '<script src="_static/software.js"></script>\n')


def write_pages(app, exception):
    if exception or app.builder.name != 'html':
        return
    out = Path(app.outdir) / 'play'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    (out / 'index.html').write_text(REDIRECT, encoding='utf-8')
    tiles, problems = load_tiles()
    for problem in problems:
        logger.warning(problem.text, location=(str(catalog.SOFTWARE),
                                               problem.line))
    # The version is in the address, so that a browser never pairs the script
    # of one version with the program of another.
    version = read_state(CACHE)['emulator'].get('version')
    emulator = f'{WEB}/{version}'
    if version:
        (out / emulator).mkdir(parents=True)
        for file in WEB_FILES:
            shutil.copy(CACHE / WEB / file, out / emulator)
    for name, tile in tiles.items():
        if tile.broken:
            logger.warning('%s is left out, because its ROM can\'t be '
                           'downloaded', name)
            continue
        files = [tile.file(kind) for kind in ('rom', 'image', 'docs')]
        if any(files):
            (out / name).mkdir()
        for file in filter(None, files):
            shutil.copy(CACHE / name / Path(file).name, out / name)
        if tile.hosted and tile.playable and tile.file('rom'):
            (out / name / 'index.html').write_text(tile.page(emulator),
                                                   encoding='utf-8')
    missing = sum(not tile.fetched for tile in tiles.values())
    if missing:
        logger.info('%d programs have a placeholder. For their '
                    'pictures and ROMs, run: python docs/software/fetch.py',
                    missing)


def setup(app):
    app.add_directive('software', Software)
    app.add_css_file('software.css')
    app.connect('build-finished', write_pages)
    return {'parallel_read_safe': True, 'parallel_write_safe': True}
