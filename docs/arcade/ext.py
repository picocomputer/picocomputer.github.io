"""The Sphinx side of the arcade.

``.. arcade::`` is the whole arcade, from arcade.yaml, and
``.. arcade-featured::`` is the tiles of the home page, from featured.yaml.
The build also writes the play page of each program, arcade/<id>/index.html,
beside the files that fetch.py downloaded.
"""

import datetime
import html
import json
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from docutils import nodes
from sphinx.errors import ExtensionError
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective

import catalog
from fetch import CACHE, STATE, read_state

logger = logging.getLogger(__name__)

SITE = 'https://picocomputer.github.io/'
GONE_DAYS = 3       # so that a site that is down for a night isn't marked

BAR = '''
<div class="arcade-bar">
  <label>Sort <select class="arcade-sort" autocomplete="off">
    <option value="shuffle">Shuffle</option>
    <option value="updated">Recently updated</option>
    <option value="title">Title</option>
  </select></label>
  <label>Author <select class="arcade-author" autocomplete="off">
    <option value="">Everyone</option>
    %s
  </select></label>
</div>
'''

PAGE = '''<!doctype html>
<!-- Made by docs/arcade/ext.py from arcade.yaml. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta property="og:title" content="{title}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:description" content="By {authors}. Play it in your browser, in the Picocomputer 6502 arcade.">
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
<script src="../../_static/emu/rp6502.js" onerror="document.body.textContent = 'Could not load rp6502.js'"></script>
<script>
  rp6502('game', {rom}, {options});
</script>
</body>
</html>
'''

REDIRECT = '''<!doctype html>
<title>Arcade</title>
<meta http-equiv="refresh" content="0; url=../arcade.html">
<a href="../arcade.html">Arcade</a>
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
    """What the arcade knows about one program: its entry, and its files if
    fetch.py downloaded them."""

    def __init__(self, entry, state):
        self.entry = entry
        self.fetched = state is not None
        self.state = state or {}

    def file(self, name):
        """The path of a downloaded file from the root of the site."""
        file = (self.state.get(name) or {}).get('file')
        if file and (CACHE / self.entry.id / file).is_file():
            return f'arcade/{self.entry.id}/{file}'
        return None

    @property
    def hosted(self):
        """The arcade plays it, and not a page of the author."""
        return 'player' not in self.entry.values

    @property
    def broken(self):
        """There was never a good copy of the ROM."""
        return self.fetched and self.hosted and not self.file('rom')

    @property
    def play(self):
        if not self.hosted:
            return self.entry.get('player')
        page = f'arcade/{self.entry.id}/'
        return page if self.file('rom') else SITE + page

    @property
    def window(self):
        """The browser tab it opens in. Programs that share their saves can't
        run at the same time, so they share a tab."""
        if self.hosted:
            return f'target="arcade-{esc(self.entry.db)}"'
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
        if 'rom' in entry.values:
            yield ('ROM', self.file('rom') or entry.url('rom'),
                   ' class="arcade-rom" download')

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
            shot = f'<span class="arcade-empty" aria-hidden="true">{title}</span>'
        star = ('<span class="arcade-gone" title="The original has '
                'disappeared from the internet">*</span>'
                if is_gone(self.state) else '')
        # In the arcade, a click on a name shows the programs of that author.
        authors = ', '.join(
            esc(name) if featured else f'<button type="button" data-author="{esc(name)}">{esc(name)}'
            '</button>' for name in entry.authors)
        links = ' '.join(f'<a href="{esc(url)}"{extra}>{label}</a>'
                         for label, url, extra in self.links())
        return f'''
<div class="arcade-tile" data-id="{esc(entry.id)}" data-title="{title}" data-authors="{esc(json.dumps(entry.authors))}" data-updated="{esc(self.state.get('updated') or '')}">
  <a class="arcade-play" href="{esc(self.play)}" {self.window}>
    <span class="arcade-shot"{style}>{shot}</span>
    <span class="arcade-title">{title}{star}</span>
  </a>
  <div class="arcade-authors">{authors}</div>
  <div class="arcade-links">{links}</div>
</div>'''

    def page(self):
        entry = self.entry
        options = {'title': entry.get('title'), 'db': 'arcade-' + entry.db}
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

        def script(value):
            return json.dumps(value, ensure_ascii=False,
                              indent=2).replace('<', '\\u003c')

        image = self.file('image')
        return PAGE.format(
            title=esc(entry.get('title')), url=f'{SITE}arcade/{entry.id}/',
            authors=esc(', '.join(entry.authors)),
            image=(f'<meta property="og:image" content="{esc(SITE + image)}">\n'
                   if image else ''),
            background=esc(entry.get('bgcolor', '000000').lstrip('#')),
            rom=script(Path(self.file('rom')).name), options=script(options))


def load_tiles():
    """Returns the tiles by ID, and the problems with arcade.yaml."""
    entries, problems = catalog.load()
    if problems and not entries:
        # Better to keep the site as it is than to publish an empty arcade.
        raise ExtensionError(f'arcade.yaml:{problems[0].line}: '
                             + problems[0].text)
    state, _ = read_state(CACHE)
    return {name: Tile(entry, state.get(name))
            for name, entry in entries.items()}, problems


class ArcadeBase(SphinxDirective):
    source = catalog.ARCADE

    def run(self):
        for path in (catalog.ARCADE, self.source, CACHE / STATE):
            self.env.note_dependency(str(path))
        tiles, _ = load_tiles()
        # Sorted here for a browser with no JavaScript.
        shown = sorted((tile for tile in self.choose(tiles)
                        if not tile.broken),
                       key=lambda tile: tile.entry.get('title').casefold())
        return [nodes.raw('', self.build(shown), format='html')]


class Arcade(ArcadeBase):
    def choose(self, tiles):
        return tiles.values()

    def build(self, tiles):
        names = sorted({name for tile in tiles for name in tile.entry.authors},
                       key=str.casefold)
        note = ''
        if any(is_gone(tile.state) for tile in tiles):
            note = ('<p class="arcade-note">* The original has disappeared '
                    'from the internet. The arcade kept its copy.</p>')
        return ('<div class="arcade">'
                + BAR % '\n    '.join(f'<option>{esc(name)}</option>'
                                      for name in names)
                + '<div class="arcade-grid">'
                + ''.join(tile.html() for tile in tiles)
                + f'</div>{note}</div>\n'
                '<script src="_static/arcade.js"></script>\n')


class Featured(ArcadeBase):
    source = catalog.FEATURED

    def choose(self, tiles):
        entries = {name: tile.entry for name, tile in tiles.items()}
        names, problems = catalog.load_featured(entries)
        for problem in problems:
            logger.warning('featured.yaml: %s', problem.text)
        return [tiles[name] for name in names]

    def build(self, tiles):
        return ('<div class="arcade-featured">'
                + ''.join(tile.html(featured=True) for tile in tiles)
                + '</div>\n'
                '<script src="_static/arcade.js"></script>\n')


def write_pages(app, exception):
    if exception or app.builder.name != 'html':
        return
    out = Path(app.outdir) / 'arcade'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    (out / 'index.html').write_text(REDIRECT, encoding='utf-8')
    tiles, problems = load_tiles()
    for problem in problems:
        logger.warning(problem.text, location=(str(catalog.ARCADE),
                                               problem.line))
    for name, tile in tiles.items():
        if tile.broken:
            logger.warning('%s is left out of the arcade, because its ROM '
                           'can\'t be downloaded', name)
            continue
        files = [tile.file(kind) for kind in ('rom', 'image', 'docs')]
        if any(files):
            (out / name).mkdir()
        for file in filter(None, files):
            shutil.copy(CACHE / name / Path(file).name, out / name)
        if tile.hosted and tile.file('rom'):
            (out / name / 'index.html').write_text(tile.page(),
                                                   encoding='utf-8')
    missing = sum(not tile.fetched for tile in tiles.values())
    if missing:
        logger.info('%d programs of the arcade have a placeholder. For their '
                    'pictures and ROMs, run: python docs/arcade/fetch.py',
                    missing)


def setup(app):
    app.add_directive('arcade', Arcade)
    app.add_directive('arcade-featured', Featured)
    app.add_css_file('arcade.css')
    app.connect('build-finished', write_pages)
    return {'parallel_read_safe': True, 'parallel_write_safe': True}
