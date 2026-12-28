#!/usr/bin/env python3
"""Downloads the programs of software.yml, and takes their screenshots.

    python docs/software/fetch.py              # update everything
    python docs/software/fetch.py quarry te    # only these

The files go in docs/software/cache, which git ignores, and the next
"make html" puts them on the site. Without them the docs still build, with
a placeholder for each program.

Only what changed is downloaded again. A file that can't be downloaded keeps
its last good copy, so a program stays on the site when its author's site
is down or gone. That makes the cache worth keeping: the site's workflow
stores it in the "Software cache" release between runs.

The emulator that plays the programs is downloaded too, from its latest
release. A new one is only used if two programs still look right on it.
"""

import argparse
import datetime
import hashlib
import http.client
import io
import json
import os
import platform
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402

CACHE = Path(__file__).resolve().parent / 'cache'
STATE = 'state.json'
WEB = '_emulator'       # its folder in the cache, which can't be an ID
WEB_FILES = ('rp6502.js', 'rp6502.wasm')
MB = 1000 * 1000
LIMIT = 10 * MB         # for a ROM or a manual that the site serves
IMAGE_LIMIT = 2 * MB    # for a picture, which loads without a click
ROM_LIMIT = 100 * MB    # for a ROM that is only used for the screenshot
DEADLINE = 180          # seconds, for one download from start to end
WAITS = (20, 60)        # seconds, before asking a busy site again
AGENT = 'Mozilla/5.0 (compatible; picocomputer-docs)'
RELEASES = 'https://github.com/picocomputer/rp6502/releases/latest/download/'

# A new emulator has to show these exactly like the last one did: one in text,
# and one in graphics.
SMOKE_TEST = ('adventure', 'flappycoo')

# A program that behaves the same on every run gives the same screenshot.
SEEDS = ('--seed', '1', '--memseed', '1')

IMAGES = {b'\x89PNG\r\n\x1a\n': '.png', b'\xff\xd8\xff': '.jpg',
          b'GIF87a': '.gif', b'GIF89a': '.gif'}


class Trouble(Exception):
    """A file that can't be used. gone is True when it isn't there anymore,
    rather than a site that is busy or refuses."""

    def __init__(self, text, gone=False, big=False):
        super().__init__(text)
        self.gone = gone
        self.big = big


class Busy(Trouble):
    """The site says to ask again later."""


def today():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def request(url, headers=None, limit=LIMIT):
    """As ask(), but waits for a site that says it is busy or that there were
    too many requests."""
    for wait in WAITS:
        try:
            return hurry(url, headers, limit)
        except Busy:
            time.sleep(wait)
    return hurry(url, headers, limit)


def hurry(*args):
    """Runs ask(), but not longer than DEADLINE. A timeout of the connection
    isn't enough, because a site can send one byte a minute forever."""
    answer = []

    def work():
        try:
            answer.append(ask(*args))
        except Exception as error:
            answer.append(error)

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(DEADLINE)
    if not answer:
        raise Trouble('the site is too slow')
    if isinstance(answer[0], Exception):
        raise answer[0]
    return answer[0]


def ask(url, headers=None, limit=LIMIT):
    """Returns (headers, body), or (headers, None) when it hasn't changed."""
    # github.com sends the files of a repository on to this address, and is
    # often too busy to do even that for a computer of its own workflows.
    url = re.sub(r'^https://github\.com/([^/]+/[^/]+)/raw/',
                 r'https://raw.githubusercontent.com/\1/', url)
    req = urllib.request.Request(url,
                                 headers={'User-Agent': AGENT,
                                          **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            size = response.headers.get('Content-Length')
            if size and int(size) > limit:
                raise Trouble(f'it is {int(size) / MB:.1f} MB, and the limit '
                              f'is {limit // MB} MB', big=True)
            body = bytearray()
            while part := response.read1(1 << 16):
                body += part
                if len(body) > limit:
                    raise Trouble(f'it is over the limit of {limit // MB} MB',
                                  big=True)
            body = bytes(body)
            if size and len(body) != int(size):
                raise Trouble('the download was cut short')
            return response.headers, body
    except urllib.error.HTTPError as error:
        error.close()
        if error.code == 304:
            return error.headers, None
        kind = Busy if error.code in (429, 503) else Trouble
        # Not the words of the site, which can be anything.
        words = http.client.responses.get(error.code, '')
        raise kind(f'the site answered {error.code} {words}'.strip(),
                   gone=error.code in (404, 410)) from None
    except urllib.error.URLError as error:
        raise Trouble(f'the site can\'t be reached ({error.reason})',
                      gone=True) from None
    except (OSError, ValueError, http.client.HTTPException) as error:
        raise Trouble(f'the download failed ({error})') from None


def file_name(url, suffix=None):
    """A safe name for a downloaded file, from the end of its link."""
    name = urllib.parse.unquote(urllib.parse.urlsplit(url).path)
    name = re.sub(r'[^A-Za-z0-9._-]+', '_', name.rsplit('/', 1)[-1])
    name = name.strip('._') or 'file'
    if suffix and name.lower().endswith(suffix):
        name = name[:-len(suffix)]
    return name[:80] + (suffix or '')


def published(url, headers):
    """The day that a file was last changed, if anything says so."""
    # The raw files of GitHub have no Last-Modified, but the commits do.
    match = re.fullmatch(
        r'https://github\.com/([^/]+/[^/]+)/raw/HEAD/(.+)', url)
    if match:
        query = urllib.parse.urlencode(
            {'path': urllib.parse.unquote(match[2]), 'per_page': 1})
        token = os.environ.get('GITHUB_TOKEN')
        try:
            _, body = request(
                f'https://api.github.com/repos/{match[1]}/commits?{query}',
                {'Authorization': f'Bearer {token}'} if token else {})
            return json.loads(body)[0]['commit']['committer']['date'][:10]
        except (Trouble, ValueError, LookupError):
            return None
    try:
        when = datetime.datetime.strptime(headers.get('Last-Modified', ''),
                                          '%a, %d %b %Y %H:%M:%S GMT')
        return when.date().isoformat()
    except ValueError:
        return None


# -- Screenshots -------------------------------------------------------------

class Emulator:
    """The emulator, from its latest release unless a path is given."""

    def __init__(self, path=None, sandbox=False):
        self.path = path and str(Path(path).resolve())
        self.sandbox = sandbox
        self.lock = threading.Lock()
        self.folder = None
        self.sums = None

    def get(self):
        with self.lock:
            if not self.path:
                self.path = self.download()
            return self.path

    def release(self, pattern):
        """Downloads a file of the latest release, unless it is one that the
        caller has. Returns its checksum, the match, and a function that
        gets it."""
        if self.sums is None:
            self.sums = request(RELEASES + 'SHA256SUMS')[1].decode()
        match = re.search(r'([0-9a-f]{64})\s+\*?(%s)\s' % pattern,
                          self.sums + '\n')
        if not match:
            raise Trouble('the latest release of the emulator has no '
                          + pattern.replace('\\', ''))

        def get():
            _, body = request(RELEASES + match[2], limit=ROM_LIMIT)
            if hashlib.sha256(body).hexdigest() != match[1]:
                raise Trouble(f'{match[2]} does not match its checksum')
            return body
        return match[1], match, get

    def download(self):
        machine = {'x86_64': 'x86_64', 'amd64': 'x86_64',
                   'aarch64': 'aarch64', 'arm64': 'aarch64'}.get(
                       platform.machine().lower())
        if platform.system() != 'Linux' or not machine:
            raise Trouble('there is no emulator to take it with. Give the '
                          'path of rp6502-emu with --emulator')
        _, _, get = self.release(r'\S+-linux-%s\.tar\.gz' % machine)
        self.folder = tempfile.TemporaryDirectory()
        with tarfile.open(fileobj=io.BytesIO(get())) as tar:
            tar.extractall(self.folder.name, filter='data')
        return str(next(Path(self.folder.name).rglob('rp6502-emu')))

    def screenshot(self, rom, entry):
        """Returns what repack() does.

        A program can reach every file that the emulator can. In the sandbox,
        which the workflows use, that is only its own folder, which is in
        memory and can't fill the disk. There is no network and no other
        process to see."""
        emulator = self.get()
        with tempfile.TemporaryDirectory() as folder:
            shutil.copy(rom, Path(folder) / 'program.rp6502')
            shot = Path(folder) / 'screenshot.png'
            shot.touch()
            command = [emulator, 'program.rp6502',
                       '--screenshot', 'screenshot.png',
                       '--frames', str(max(1, round(entry.delay * 60))),
                       '--save-file', 'program.sav',
                       *SEEDS]
            if 'aspect' in entry.values:
                command += ['--aspect', entry.get('aspect')]
            args = entry.get('args', [])
            if args:
                command += ['--', *(args if isinstance(args, list)
                                    else [args])]
            if self.sandbox:
                bwrap = shutil.which('bwrap')
                if not bwrap:
                    raise Trouble('--sandbox needs bwrap')
                command = [bwrap, '--unshare-all', '--die-with-parent',
                           '--new-session', '--ro-bind', '/usr', '/usr',
                           '--symlink', 'usr/lib', '/lib',
                           '--symlink', 'usr/lib64', '/lib64',
                           '--symlink', 'usr/bin', '/bin',
                           '--ro-bind', '/etc/ld.so.cache',
                           '/etc/ld.so.cache', '--proc', '/proc',
                           '--dev', '/dev', '--ro-bind', emulator, emulator,
                           '--size', str(200 * MB), '--tmpfs', '/work',
                           '--ro-bind', f'{folder}/program.rp6502',
                           '/work/program.rp6502', '--bind', str(shot),
                           '/work/screenshot.png', '--chdir', '/work',
                           *command]
            try:
                done = subprocess.run(
                    command, cwd=folder, stdin=subprocess.DEVNULL,
                    capture_output=True, timeout=600, preexec_fn=limits,
                    env={'HOME': folder, 'PATH': '/usr/bin:/bin'})
            except subprocess.TimeoutExpired:
                raise Trouble('the emulator took too long') from None
            if done.returncode or not shot.stat().st_size:
                error = done.stderr.decode('utf-8', 'replace').strip()
                raise Trouble('the emulator failed: '
                              + (error.splitlines() or ['no message'])[-1])
            return repack(shot.read_bytes())


def pack(rows, bits):
    """Joins the pixels of a row, one byte each, at fewer bits each."""
    count = 8 // bits
    for row in rows:
        row += bytes(-len(row) % count)
        out = row[::count]
        for at in range(1, count):
            out = bytes(a << bits | b for a, b in zip(out, row[at::count]))
        yield out


def squeeze(rows):
    """Compresses the rows of a PNG in every way that suits pictures of flat
    color, and returns the smallest. Filter 2 stores the difference from the
    row above, which is nothing in the doubled rows of a small canvas."""
    above, up = bytes(len(rows[0])), []
    for row in rows:
        up.append(b'\2' + bytes((a - b) & 255 for a, b in zip(row, above)))
        above = row
    # A row that repeats is smaller with filter 2, whatever the others use.
    mixed = [diff if not any(diff[1:]) else b'\0' + row
             for row, diff in zip(rows, up)]
    best = None
    for lines in ([b'\0' + row for row in rows], up, mixed):
        for strategy in (zlib.Z_DEFAULT_STRATEGY, zlib.Z_FILTERED, zlib.Z_RLE):
            packer = zlib.compressobj(9, zlib.DEFLATED, 15, 9, strategy)
            data = packer.compress(b''.join(lines)) + packer.flush()
            if best is None or len(data) < len(best):
                best = data
    return best


def limits():
    """No file that a program writes can be bigger than this."""
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_FSIZE, (100 * MB, 100 * MB))
    except (ImportError, ValueError, OSError):
        pass        # not on Windows


def shot_key(rom, entry):
    """Changes when the screenshot has to be taken again."""
    return ' '.join(('3', rom.get('sha256', ''), str(entry.delay),
                     str(entry.get('args', '')), entry.get('aspect', '')))


def repack(png):
    """The emulator writes a PNG with no compression. This makes it as small
    as it gets without losing anything, and doubles a small canvas so that it
    stays sharp when a page enlarges it.
    Returns (png, width, height, blank)."""
    chunks, at = [], 8
    while at < len(png):
        size, kind = struct.unpack('>I4s', png[at:at + 8])
        chunks.append((kind, png[at + 8:at + 8 + size]))
        at += size + 12
    width, height, depth, color = struct.unpack('>IIBB', chunks[0][1][:10])
    pixels = zlib.decompress(b''.join(d for k, d in chunks if k == b'IDAT'))
    size = {2: 3, 6: 4}.get(color, 0)       # RGB, or RGB and transparency
    stride = width * size + 1
    rows = [pixels[y * stride + 1:(y + 1) * stride] for y in range(height)]
    if (depth != 8 or not size or any(pixels[::stride]) or size == 4
            and any(row[3::4] != b'\xff' * width for row in rows)):
        raise Trouble('the emulator wrote a kind of PNG that is new here')
    if size == 4:
        color = 2
        for y, row in enumerate(rows):
            solid = bytearray(width * 3)
            for at in range(3):
                solid[at::3] = row[at::4]
            rows[y] = bytes(solid)
    double = 2 if width <= 320 else 1
    # Every color of the picture, if there are few enough to number them.
    number = {}
    for row in dict.fromkeys(rows):
        for at in range(0, len(row), 3):
            number.setdefault(row[at:at + 3], len(number))
        if len(number) > 256:
            break
    extra = b''
    if len(number) <= 256:
        color = 3
        depth = next(bits for bits in (1, 2, 4, 8)
                     if len(number) <= 1 << bits)
        rows = [bytes(number[row[at:at + 3]] for at in range(0, len(row), 3)
                      for _ in range(double)) for row in rows]
        if depth < 8:
            rows = list(pack(rows, depth))
        extra = b''.join(number)
    elif double > 1:
        rows = [b''.join(row[at:at + 3] * double
                         for at in range(0, len(row), 3)) for row in rows]
    rows = [row for row in rows for _ in range(double)]
    width, height = width * double, height * double

    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data
                + struct.pack('>I', zlib.crc32(kind + data)))

    header = struct.pack('>IIBBBBB', width, height, depth, color, 0, 0, 0)
    return (png[:8] + chunk(b'IHDR', header)
            + (chunk(b'PLTE', extra) if extra else b'')
            + chunk(b'IDAT', squeeze(rows)) + chunk(b'IEND', b''),
            width, height, len(number) == 1)


def image_size(data):
    """The width and height of a PNG, GIF, JPEG or WebP picture."""
    try:
        width, height = _image_size(data)
    except (struct.error, IndexError):
        width = height = 0
    if not width or not height:
        raise Trouble('the picture can\'t be read')
    return width, height


def _image_size(data):
    if data[:4] == b'\x89PNG':
        return struct.unpack('>II', data[16:24])
    if data[:3] == b'GIF':
        return struct.unpack('<HH', data[6:10])
    if data[:4] == b'RIFF':
        kind = data[12:16]
        if kind == b'VP8X':
            return (int.from_bytes(data[24:27], 'little') + 1,
                    int.from_bytes(data[27:30], 'little') + 1)
        if kind == b'VP8L':
            bits = int.from_bytes(data[21:25], 'little')
            return (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1
        width, height = struct.unpack('<HH', data[26:30])
        return width & 0x3FFF, height & 0x3FFF
    at = 2
    while at + 9 < len(data):
        if data[at] != 0xFF:
            break
        kind = data[at + 1]
        if kind in range(0xC0, 0xD0) and kind not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack('>HH', data[at + 5:at + 9])
            return width, height
        at += 2 + struct.unpack('>H', data[at + 2:at + 4])[0]
    return 0, 0


# -- One program -------------------------------------------------------------

class Program:
    """Brings the folder of one program up to date with its entry."""

    def __init__(self, entry, old, folder, emulator, first):
        self.entry = entry
        self.old = dict(old or {})
        self.known = bool(old)
        self.folder = folder
        self.emulator = emulator
        self.first = first          # the first run ever, with no history
        self.new = {'added': self.old.get('added', today())}
        self.suffix = None
        self.reached = []           # the links that answered
        self.messages = []          # (field, text, is it an error)

    def say(self, name, text, error=True):
        self.messages.append((name, text, error))

    def failed(self, name, url, trouble):
        """Keeps the last good copy, and remembers since when it is gone."""
        self.say(name, f'{url}: {trouble}')
        record = dict(self.old.get(name) or {})
        if trouble.gone:
            record.setdefault('gone', today())
        return record

    def fetch(self, name, limit, inspect, url=None):
        """Downloads a file if it changed. inspect(headers, body) returns its
        suffix, or raises Trouble. Returns (record, body or None)."""
        url = url or self.entry.url(name)
        old = self.old.get(name) or {}
        kept = old.get('url') == url and (
            not old.get('file') or (self.folder / old['file']).exists())
        headers = {}
        if kept and old.get('etag'):
            headers['If-None-Match'] = old['etag']
        elif kept and old.get('modified'):
            headers['If-Modified-Since'] = old['modified']
        answer, body = request(url, headers, limit)
        self.reached.append(url)
        if body is None:
            return {k: v for k, v in old.items() if k != 'gone'}, None
        suffix = inspect(answer, body)
        return {'url': url, 'etag': answer.get('ETag'),
                'modified': answer.get('Last-Modified'),
                'size': len(body),
                'sha256': hashlib.sha256(body).hexdigest(),
                'published': (None if old.get('sha256')
                              else published(url, answer)),
                'file': file_name(url, suffix)}, body

    def store(self, record, body):
        self.folder.mkdir(parents=True, exist_ok=True)
        # The old file is there until the new one is complete.
        part = self.folder / 'part'
        part.write_bytes(body)
        part.replace(self.folder / record['file'])

    def rom(self):
        entry = self.entry
        if 'rom' not in entry.values:
            return None
        served = 'player' not in entry.values
        old = self.old.get('rom') or {}

        def inspect(_, body):
            if not body.startswith(b'#!RP6502'):
                raise Trouble('it is not a .rp6502 ROM')
            return '.rp6502'

        # A ROM that isn't served isn't kept, so it is needed again when the
        # screenshot has to be taken again, and when it is served after all.
        if not old.get('file') and (served or self.shot_key(old) != (
                self.old.get('image') or {}).get('key')):
            self.old['rom'] = {k: v for k, v in old.items()
                               if k not in ('etag', 'modified')}
        try:
            record, body = self.fetch('rom', LIMIT if served else ROM_LIMIT,
                                      inspect)
        except Trouble as trouble:
            if trouble.big and served:
                trouble = Trouble(f'{trouble}. A bigger ROM needs `player`, '
                                  'the link of your own play page')
            self.new['rom'] = self.failed('rom', entry.url('rom'), trouble)
            return None
        if body is not None:
            if served:
                self.store(record, body)
            else:
                record.pop('file')
            if old.get('sha256') not in (None, record['sha256']):
                self.new['updated'] = today()
        self.new['rom'] = record
        return body

    def shot_key(self, rom):
        return shot_key(rom, self.entry)

    def image(self, body):
        """The image link, or a screenshot of the ROM, or the screenshot that
        the project's own workflow put beside its player."""
        entry, old = self.entry, self.old.get('image') or {}

        def inspect(_, data):
            if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
                return '.webp'
            for magic, suffix in IMAGES.items():
                if data.startswith(magic):
                    return suffix
            raise Trouble('it is not a PNG, JPEG, GIF or WebP picture')

        def download(url):
            record, data = self.fetch('image', IMAGE_LIMIT, inspect, url)
            if data is not None:
                record['width'], record['height'] = image_size(data)
                record['file'] = 'image' + Path(record['file']).suffix
                record.pop('published')
                self.store(record, data)
            self.new['image'] = record

        if 'image' in entry.values:
            try:
                return download(entry.url('image'))
            except Trouble as trouble:
                self.say('image', f'{entry.url("image")}: {trouble}')
                if old.get('file'):
                    self.new['image'] = old
                    return None
        rom = self.new.get('rom') or {}
        if rom.get('sha256'):
            key = self.shot_key(rom)
            if (old.get('key') == key
                    and (self.folder / old.get('file', '')).is_file()):
                self.new['image'] = old
                return None
            try:
                if body is not None:
                    with tempfile.NamedTemporaryFile() as file:
                        file.write(body)
                        file.flush()
                        shot = self.emulator.screenshot(file.name, entry)
                elif rom.get('file'):
                    shot = self.emulator.screenshot(
                        self.folder / rom['file'], entry)
                else:
                    raise Trouble('the ROM can\'t be downloaded')
                data, width, height, blank = shot
                self.new['image'] = {'file': 'screenshot.png', 'key': key,
                                     'width': width, 'height': height}
                self.store(self.new['image'], data)
                if blank:
                    self.say('delay', 'The screenshot came out blank. The '
                             'program may still be loading after '
                             f'{entry.delay:g} seconds, so try a longer '
                             '`delay`.', error=False)
                return None
            except (Trouble, OSError, struct.error, zlib.error) as trouble:
                self.say('rom', f'The screenshot failed: {trouble}')
        elif 'player' in entry.values:
            url = urllib.parse.urljoin(entry.get('player'), 'screenshot.png')
            try:
                return download(url)
            except Trouble:
                self.say('player', f'There is no picture at {url}, so '
                         '`image` is needed.')
        if old.get('file'):
            self.new['image'] = old
        return None

    def docs(self):
        """Copies a PDF or a text file. Anything else, or one that is too
        big, stays a link."""
        if 'docs' not in self.entry.values:
            return
        url = self.entry.url('docs')
        old = self.old.get('docs') or {}
        copied = old.get('file') and old.get('url') == url

        def inspect(headers, body):
            kind = headers.get('Content-Type', '').split(';')[0].strip()
            self.suffix = None
            if body.startswith(b'%PDF-'):
                self.suffix = '.pdf'
            if (kind == 'text/plain' and b'\0' not in body
                    and not body.lstrip()[:1] == b'<'):
                self.suffix = '.txt'
            return self.suffix

        try:
            record, body = self.fetch('docs', LIMIT, inspect)
            if body is not None:
                if self.suffix:
                    self.store(record, body)
                elif copied:
                    raise Trouble('it isn\'t a PDF or a text file anymore')
                else:
                    record = {'url': url}
            self.new['docs'] = record
        except Trouble as trouble:
            if trouble.big or not (copied or trouble.gone):
                self.new['docs'] = {'url': url}
                self.say('docs', f'{url}: {trouble}, so it is only a link.',
                         error=False)
            else:
                self.new['docs'] = self.failed('docs', url, trouble)

    def links(self):
        """Notices when something that the site only links to is gone."""
        gone = dict(self.old.get('links') or {})
        self.new['links'] = {}
        for name in ('github', 'link', 'player', 'zip'):
            if name not in self.entry.values:
                continue
            url = self.entry.url(name)
            if name == 'github':
                url = 'https://github.com/' + self.entry.get(name)
                # A file from the repository says enough.
                if any(link.startswith(url + '/') for link in self.reached):
                    continue
            try:
                request(url, limit=ROM_LIMIT)
            except Trouble as trouble:
                if trouble.gone:
                    self.say(name, f'{url}: {trouble}')
                    self.new['links'][url] = gone.get(url, today())

    def run(self):
        self.image(self.rom())
        self.docs()
        self.links()
        if 'updated' not in self.new:
            # The first run dates each program by its file, so they don't all
            # look new. One that is added later is new.
            rom = self.new.get('rom') or {}
            self.new['updated'] = self.old.get('updated') or (
                rom.get('published') if self.first or self.known
                else today())
        keep = {(self.new.get(name) or {}).get('file')
                for name in ('rom', 'image', 'docs')}
        if self.folder.is_dir():
            for path in self.folder.iterdir():
                if path.name not in keep:
                    path.unlink()
        for name in ('rom', 'image', 'docs'):
            if self.new.get(name):
                self.new[name] = {k: v for k, v in self.new[name].items()
                                  if v is not None}
        return self


# -- The emulator of the site ------------------------------------------------

def smoke_test(entries, programs, cache, emulator):
    """Runs two programs on a new emulator, and compares their screenshots
    with the ones that the last emulator took. This is before any ROM is
    updated, so only the emulator can make a difference. A program is skipped
    when its screenshot isn't from the settings that it has now."""
    for name in SMOKE_TEST:
        entry, old = entries.get(name), programs.get(name) or {}
        rom, image = old.get('rom') or {}, old.get('image') or {}
        if not entry or image.get('key') != shot_key(rom, entry):
            continue
        files = [cache / name / file.get('file', '') for file in (rom, image)]
        if all(file.is_file() for file in files) and (
                emulator.screenshot(files[0], entry)[0]
                != files[1].read_bytes()):
            raise Trouble(f'{name} looks different on it')


def update_web(old, entries, programs, cache, emulator, accept=False):
    """Brings the emulator that plays the programs up to date."""
    folder = cache / WEB
    checksum, match, get = emulator.release(r'rp6502-(\S+)-web\.zip')
    if old.get('sha256') == checksum and all((folder / name).is_file()
                                             for name in WEB_FILES):
        return old
    body = get()
    if old and not accept:
        smoke_test(entries, programs, cache, emulator)
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        files = {name: archive.read(name) for name in WEB_FILES}
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (folder / name).write_bytes(data)
    return {'version': re.sub(r'[^A-Za-z0-9.-]', '_', match[3]),
            'sha256': checksum}


# -- All of them -------------------------------------------------------------

def read_state(cache):
    """Returns what is known of each program by ID, whether there was ever a
    run for all of them, and which emulator plays them."""
    state = {'programs': {}, 'complete': False, 'emulator': {}}
    try:
        state.update(json.loads((cache / STATE).read_text(encoding='utf-8')))
    except FileNotFoundError:
        pass
    return state


def rename(entries, state, cache):
    """Moves the files of a program that has another ID now. They may be the
    only copy."""
    links = {(state[name].get('rom') or {}).get('url'): name
             for name in set(state) - set(entries)}
    for name in set(entries) - set(state):
        old = links.pop(entries[name].url('rom') or '', None)
        if old and not (cache / name).exists():
            if (cache / old).exists():
                (cache / old).rename(cache / name)
            state[name] = state.pop(old)


def update(entries, cache=CACHE, only=None, emulator=None, prune=True,
           report=None, accept=False):
    """Updates the cache, and returns whether anything in it changed."""
    cache.mkdir(parents=True, exist_ok=True)
    everything = read_state(cache)
    before = json.dumps(everything, sort_keys=True)
    state, first = everything['programs'], not everything['complete']
    emulator = emulator or Emulator()

    # This is first, while the screenshots are still from the last emulator.
    if not only or accept:
        try:
            everything['emulator'] = update_web(
                everything['emulator'], entries, state, cache, emulator,
                accept)
        except (Trouble, OSError, KeyError, zipfile.BadZipFile) as trouble:
            print(f'error: the new emulator is not used: {trouble}')

    def work(entry):
        program = Program(entry, state.get(entry.id), cache / entry.id,
                          emulator, first)
        try:
            return program.run()
        except Exception as error:      # one program never stops the others
            program.say('', f'{type(error).__name__}: {error}')
            program.new = state.get(entry.id) or {'added': today()}
            return program

    if prune:
        rename(entries, state, cache)
    chosen = [e for e in entries.values() if not only or e.id in only]
    with ThreadPoolExecutor(min(6, (os.cpu_count() or 2) + 2)) as pool:
        for program in pool.map(work, chosen):
            state[program.entry.id] = program.new
            for message in program.messages:
                (report or print_message)(program.entry, *message)
    if prune:
        for name in set(state) - set(entries):
            del state[name]
            shutil.rmtree(cache / name, ignore_errors=True)
    everything['complete'] = not first or not only
    text = json.dumps(everything, indent=1, sort_keys=True) + '\n'
    (cache / STATE).write_text(text, encoding='utf-8')
    return json.dumps(everything, sort_keys=True) != before


def print_message(entry, name, text, error):
    # GitHub's runner obeys a ##[command] anywhere in what is printed.
    text = ' '.join(text.split()).replace('##[', '## [')
    print(f'{"error" if error else "note"}: {entry.id}: {name}: {text}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('id', nargs='*', help='only update these programs')
    parser.add_argument('--cache', type=Path, default=CACHE)
    parser.add_argument('--emulator', help='path of rp6502-emu, in place of '
                        'its latest release')
    parser.add_argument('--sandbox', action='store_true',
                        help='run the programs with bwrap, which keeps them '
                        'from everything else on this computer')
    parser.add_argument('--accept-emulator', action='store_true',
                        help='use the latest emulator even if a program '
                        'looks different on it')
    options = parser.parse_args()
    entries, problems = catalog.load()
    for problem in problems:
        print(f'error: software.yml:{problem.line}: {problem.text}')
    unknown = set(options.id) - set(entries)
    if unknown:
        parser.error('not in software.yml: ' + ', '.join(sorted(unknown)))
    # An entry that can't be read isn't gone, so its files stay.
    changed = update(entries, options.cache, set(options.id),
                     Emulator(options.emulator, options.sandbox),
                     prune=not options.id and not problems,
                     accept=options.accept_emulator)
    print('The cache has changed.' if changed else 'Nothing has changed.')


if __name__ == '__main__':
    main()
