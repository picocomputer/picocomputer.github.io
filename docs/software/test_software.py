"""Tests of the software scripts: python -m unittest discover docs/software

They use a small web server of their own and nothing on the internet.
"""

import contextlib
import http.server
import io
import re
import struct
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402
import fetch  # noqa: E402

ROM = b'#!RP6502\n' + b'x' * 1000
ROM2 = b'#!RP6502\n' + b'y' * 2000
PDF = b'%PDF-1.4 a manual'
OLD = 'Wed, 05 Jun 2024 10:00:00 GMT'


def png(width=4, height=4, pixel=b'\1\2\3', pixels=None):
    """A picture as the emulator writes it: uncompressed, with an opaque
    transparency channel."""
    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data
                + struct.pack('>I', zlib.crc32(kind + data)))
    pixels = pixels or [pixel] * width * height
    rows = b''.join(b'\0' + b''.join(
        pixel + b'\xff' for pixel in pixels[y * width:(y + 1) * width])
                    for y in range(height))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6,
                                         0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows, 0)) + chunk(b'IEND', b''))


def unpack(data):
    """The red, green and blue of every pixel of a PNG from repack()."""
    at, chunks = 8, {}
    while at < len(data):
        size, kind = struct.unpack('>I4s', data[at:at + 8])
        chunks[kind] = data[at + 8:at + 8 + size]
        at += size + 12
    width, height, bits, color = struct.unpack('>IIBB', chunks[b'IHDR'][:10])
    lines = zlib.decompress(chunks[b'IDAT'])
    stride = (width * bits * (1 if color == 3 else 3) + 7) // 8
    rows, row = [], bytes(stride)
    for y in range(height):
        line = lines[y * (stride + 1):(y + 1) * (stride + 1)]
        row = (bytes((a + b) & 255 for a, b in zip(line[1:], row))
               if line[0] == 2 else line[1:])
        if color == 3:
            table, mask = chunks[b'PLTE'], (1 << bits) - 1
            numbers = [byte >> shift & mask for byte in row
                       for shift in range(8 - bits, -1, -bits)][:width]
            rows.append(b''.join(table[n * 3:n * 3 + 3] for n in numbers))
        else:
            rows.append(row)
    return b''.join(rows)


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.seen.append(self.path)
        page = self.server.pages.get(self.path)
        if not isinstance(page, dict):
            return self.send_error(page or 404)
        body, tag = page['body'], f'"{zlib.crc32(page["body"])}"'
        if self.headers.get('If-None-Match') == tag:
            self.send_response(304)
            return self.end_headers()
        self.send_response(200)
        self.send_header('ETag', tag)
        self.send_header('Last-Modified', OLD)
        self.send_header('Content-Type', page.get('type',
                                                  'application/octet-stream'))
        self.send_header('Content-Length', len(body))
        self.end_headers()
        try:
            self.wfile.write(body[:page.get('cut')])
        except ConnectionError:
            pass        # fetch.py saw enough

    def log_message(self, *args):
        pass


class FakeEmulator:
    def __init__(self):
        self.runs = 0
        self.pixel = b'\1\2\3'
        self.version = '1.0'

    def release(self, pattern):
        name = f'rp6502-{self.version}-web.zip'
        body = io.BytesIO()
        with zipfile.ZipFile(body, 'w') as archive:
            for file in fetch.WEB_FILES:
                archive.writestr(file, file + self.version)
        return (self.version, re.search(r'()(%s)' % pattern, name),
                body.getvalue)

    def screenshot(self, rom, entry):
        self.runs += 1
        return fetch.repack(png(320, 240, self.pixel))


class FetchTest(unittest.TestCase):
    def setUp(self):
        waits = unittest.mock.patch.object(fetch, 'WAITS', (0, 0))
        waits.start()
        self.addCleanup(waits.stop)
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0),
                                                      Handler)
        self.server.pages = {'/': {'body': b'home'},
                             '/a.rp6502': {'body': ROM}}
        self.server.seen = []
        self.site = f'http://127.0.0.1:{self.server.server_port}/'
        threading.Thread(target=self.server.serve_forever,
                         daemon=True).start()
        self.folder = tempfile.TemporaryDirectory()
        self.cache = Path(self.folder.name) / 'cache'
        self.emulator = FakeEmulator()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.folder.cleanup()

    def run_fetch(self, only=None, name='a', **values):
        values = {'title': 'A', 'author': 'B', 'link': self.site,
                  'rom': self.site + 'a.rp6502', **values}
        values = {k: v for k, v in values.items() if v is not None}
        self.said = []
        self.changed = fetch.update(
            {name: catalog.Entry(name, 1, values)}, self.cache, only,
            self.emulator, report=lambda *args: self.said.append(args[1:]))
        self.state = fetch.read_state(self.cache)['programs'][name]
        return self.state

    def data(self, kind):
        return (self.cache / 'a' / self.state[kind]['file']).read_bytes()

    def test_nothing_changes_twice(self):
        self.run_fetch()
        self.assertEqual(self.data('rom'), ROM)
        self.assertEqual(self.state['updated'], '2024-06-05')
        self.run_fetch()
        self.assertFalse(self.changed)
        self.assertEqual(self.emulator.runs, 1)

    def test_new_version(self):
        self.run_fetch()
        self.server.pages['/a.rp6502'] = {'body': ROM2}
        self.run_fetch()
        self.assertEqual(self.data('rom'), ROM2)
        self.assertEqual(self.state['updated'], fetch.today())
        self.assertEqual(self.emulator.runs, 2)

    def test_last_good_copy_is_kept(self):
        self.run_fetch()
        for page in (404, 503, {'body': b'<html>parked'},
                     {'body': ROM2, 'cut': 50},
                     {'body': ROM + b'z' * fetch.LIMIT}):
            self.server.pages['/a.rp6502'] = page
            self.run_fetch()
            self.assertEqual(self.data('rom'), ROM)
            self.assertEqual(self.state['updated'], '2024-06-05')
            self.assertTrue(self.said)

    def test_gone_and_back(self):
        self.run_fetch()
        self.server.pages['/a.rp6502'] = 503
        self.assertNotIn('gone', self.run_fetch()['rom'])
        self.server.pages['/a.rp6502'] = 404
        self.assertEqual(self.run_fetch()['rom']['gone'], fetch.today())
        self.server.pages['/a.rp6502'] = {'body': ROM}
        self.assertNotIn('gone', self.run_fetch()['rom'])

    def test_first_run_that_fails_gets_the_date_later(self):
        for page in (404, 503):
            with self.subTest(page):
                self.cache = Path(self.folder.name) / str(page)
                self.server.pages['/a.rp6502'] = page
                self.run_fetch()
                self.server.pages['/a.rp6502'] = {'body': ROM}
                self.run_fetch()
                self.assertEqual(self.state['updated'], '2024-06-05')

    def test_partial_first_run_is_not_the_first(self):
        self.run_fetch(only={'a'})
        self.assertFalse(fetch.read_state(self.cache)['complete'])
        self.assertEqual(self.state['updated'], '2024-06-05')

    def test_player_does_not_keep_the_rom_until_it_is_served(self):
        self.run_fetch(player=self.site)
        self.assertNotIn('file', self.state['rom'])
        self.assertEqual(self.emulator.runs, 1)
        self.run_fetch(player=self.site)
        self.assertEqual(self.emulator.runs, 1)
        self.run_fetch(player=self.site, delay='9')
        self.assertEqual(self.emulator.runs, 2)
        self.run_fetch()
        self.assertEqual(self.data('rom'), ROM)

    def test_images(self):
        self.server.pages['/i.png'] = {'body': png(30, 20)}
        self.run_fetch(image=self.site + 'i.png')
        self.assertEqual((self.state['image']['width'],
                          self.state['image']['height']), (30, 20))
        self.assertEqual(self.emulator.runs, 0)
        # A picture that can't be read, and then none: the ROM still counts.
        self.cache = self.cache.with_name('other')
        self.server.pages['/bad.png'] = {'body': b'\x89PNG\r\n\x1a\n1234'}
        self.run_fetch(name='b', image=self.site + 'bad.png')
        self.assertEqual(self.state['image']['file'], 'screenshot.png')
        self.assertIn('rom', self.state)

    def test_screenshot_beside_the_player(self):
        self.server.pages['/screenshot.png'] = {'body': png(30, 20)}
        self.run_fetch(rom=None, player=self.site,
                       image=self.site + 'missing.png')
        self.assertEqual(self.state['image']['width'], 30)

    def test_docs(self):
        self.server.pages.update({
            '/m.pdf': {'body': PDF},
            '/M.TXT': {'body': b'keys', 'type': 'text/plain'},
            '/page': {'body': b'<html>', 'type': 'text/html'}, '/no': 403})
        self.run_fetch(docs=self.site + 'M.TXT')
        self.assertEqual(self.state['docs']['file'], 'M.txt')
        self.run_fetch(docs=self.site + 'page')
        self.assertNotIn('file', self.state['docs'])
        self.run_fetch(docs=self.site + 'm.pdf')
        self.assertEqual(self.data('docs'), PDF)
        # The site is parked, which isn't a new manual.
        self.server.pages['/m.pdf'] = self.server.pages['/page']
        self.run_fetch(docs=self.site + 'm.pdf')
        self.assertEqual(self.data('docs'), PDF)
        # A new link that refuses this script still replaces the old one.
        self.run_fetch(docs=self.site + 'no')
        self.assertEqual(self.state['docs'], {'url': self.site + 'no'})

    def test_new_emulator(self):
        def version():
            text = (self.cache / fetch.WEB / 'rp6502.js').read_text()
            self.assertEqual(text, 'rp6502.js' + fetch.read_state(
                self.cache)['emulator']['version'])
            return text.removeprefix('rp6502.js')

        self.run_fetch(name='flappycoo')
        self.assertEqual(version(), '1.0')
        self.emulator.version = '1.1'
        self.run_fetch(name='flappycoo')
        self.assertEqual(version(), '1.1')
        self.emulator.version, self.emulator.pixel = '1.2', b'\1\2\4'
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.run_fetch(name='flappycoo')
        self.assertIn('flappycoo looks different', said.getvalue())
        self.assertEqual(version(), '1.1')

    def test_new_emulator_and_a_new_test_program(self):
        shots = []

        def screenshot(rom, entry):
            data = Path(rom).read_bytes()
            shots.append(data)
            return fetch.repack(png(320, 240, bytes([len(data) % 251, 1, 2])))

        self.emulator.screenshot = screenshot
        self.run_fetch(name='flappycoo')
        # The ROM and the emulator are both new. The old ROM is the test.
        self.server.pages['/a.rp6502'] = {'body': ROM2}
        self.emulator.version = '1.1'
        self.run_fetch(name='flappycoo')
        self.assertEqual(shots, [ROM, ROM, ROM2])
        # So is a delay, which leaves nothing to compare with.
        self.emulator.version = '1.2'
        self.run_fetch(name='flappycoo', delay='9')
        self.assertEqual(shots, [ROM, ROM, ROM2, ROM2])
        state = fetch.read_state(self.cache)
        self.assertEqual(state['emulator']['version'], '1.2')

    def test_busy_site(self):
        self.run_fetch()
        self.server.pages['/a.rp6502'] = 429
        self.server.seen.clear()
        self.assertNotIn('gone', self.run_fetch()['rom'])
        self.assertEqual(self.server.seen.count('/a.rp6502'), 3)
        self.assertEqual(self.data('rom'), ROM)

    def test_linked_page_that_always_differs(self):
        for body in (b'<html>1', b'<html>2'):
            self.server.pages['/page'] = {'body': body, 'type': 'text/html'}
            self.run_fetch(docs=self.site + 'page')
        self.assertFalse(self.changed)

    def test_removed_entry(self):
        self.server.pages['/b.rp6502'] = {'body': ROM2}
        self.run_fetch()
        self.run_fetch(name='b', rom=self.site + 'b.rp6502')
        self.assertFalse((self.cache / 'a').exists())

    def test_another_id_keeps_the_files(self):
        self.run_fetch()
        self.server.pages['/a.rp6502'] = 404
        self.run_fetch(name='b')
        self.assertFalse((self.cache / 'a').exists())
        self.assertEqual((self.cache / 'b' / 'a.rp6502').read_bytes(), ROM)
        self.assertEqual(self.state['updated'], '2024-06-05')

    def test_slow_site(self):
        with (unittest.mock.patch.object(fetch, 'DEADLINE', 0.2),
              unittest.mock.patch.object(fetch, 'ask',
                                         lambda *_: time.sleep(5)),
              self.assertRaisesRegex(fetch.Trouble, 'slow')):
            fetch.request(self.site)

    def test_a_crash_leaves_the_program_out(self):
        self.emulator.screenshot = lambda *_: 1 / 0
        self.run_fetch()
        self.assertNotIn('rom', self.state)
        self.assertTrue(self.said)

    def test_repack(self):
        data, width, height, blank = fetch.repack(png(320, 200))
        self.assertEqual((width, height, blank), (640, 400, True))
        self.assertEqual(fetch.image_size(data), (640, 400))

    def test_repack_loses_nothing(self):
        for size, colors in ((8, 2), (8, 3), (24, 16), (24, 200), (640, 300)):
            pixels = [(x * 7 + y * 5) % colors for y in range(20)
                      for x in range(size)]
            plain = png(size, 20, pixels=[struct.pack('>I', p * 999)[1:]
                                          for p in pixels])
            data, width, height, blank = fetch.repack(plain)
            self.assertFalse(blank)
            got, scale = unpack(data), width // size
            starts = [(y * width + x) * scale * 3 for y in range(20)
                      for x in range(size)]
            self.assertEqual([got[at:at + 3] for at in starts],
                             [struct.pack('>I', p * 999)[1:] for p in pixels])

    def test_a_picture_has_its_own_limit(self):
        self.server.pages['/i.gif'] = {
            'body': b'GIF89a\4\0\4\0' + bytes(fetch.IMAGE_LIMIT)}
        self.run_fetch(image=self.site + 'i.gif')
        self.assertEqual(self.state['image']['file'], 'screenshot.png')
        self.assertIn('2 MB', self.said[0][1])


GOOD = 'a:\n  title: A\n  author: B\n  github: u/r\n  rom: a.rp6502\n'


class CatalogTest(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'software.yml'
            path.write_bytes(text if isinstance(text, bytes)
                             else text.encode())
            return catalog.load(path)

    def test_the_real_files(self):
        entries, problems = catalog.load()
        self.assertEqual(problems, [])
        self.assertGreaterEqual(
            sum(entry.flag('featured') for entry in entries.values()), 2)

    def test_values_are_text(self):
        entries, problems = self.load(
            GOOD + '  aspect: 16:9\n  autoplay: off\n  bgcolor: 000000\n'
            '  args: [1, off]\n')
        self.assertEqual(problems, [])
        self.assertEqual([entries['a'].get(name) for name in
                          ('aspect', 'autoplay', 'bgcolor', 'args')],
                         ['16:9', 'off', '000000', ['1', 'off']])

    def test_inputs_are_in_order(self):
        for text, inputs in (('[phone, keyboard]', ['keyboard', 'phone']),
                             ('mouse', ['mouse'])):
            entries, problems = self.load(GOOD + f'  input: {text}\n')
            self.assertEqual(problems, [])
            self.assertEqual(entries['a'].inputs, inputs)

    def test_quoted_text_is_kept(self):
        for text in ('"Fire: # & go"', "'It is \"on\"'", "Don't, stop - now"):
            entries, problems = self.load(GOOD + f'  footer: {text}\n')
            self.assertEqual(problems, [])
            self.assertIn(entries['a'].get('footer'), text)

    def test_file_name_is_in_the_latest_release(self):
        self.assertEqual(
            self.load(GOOD)[0]['a'].url('rom'),
            'https://github.com/u/r/releases/latest/download/a.rp6502')

    def test_mistakes(self):
        for text, line, words in (
                (GOOD + '  asepct: 4:3\n', 6, 'mean `aspect`'),
                (GOOD + '  filter: sharpe\n', 6, '`nearest`'),
                (GOOD + GOOD, 6, 'already used on line 1'),
                (GOOD + '  title: B\n', 6, 'twice'),
                (GOOD + '  footer:\n', 6, 'blank'),
                (GOOD + '  bgcolor: "#12"\n', 6, 'hex'),
                (GOOD + '  input: [keybord]\n', 6, '`keyboard`'),
                (GOOD + '  arcade: yes\n', 6, '`true`'),
                (GOOD + '  zip: my files.zip\n', 6, 'space'),
                (GOOD + '  delay: soon\n', 6, 'seconds'),
                (GOOD + '  link: https://[foo\n', 6, 'full link'),
                (GOOD + '  link: javascript:alert(1)\n', 6, 'full link'),
                (GOOD + '  docs: my manual.pdf\n', 6, 'space'),
                (GOOD + '  docs: ../m.pdf\n', 6, 'full link'),
                (GOOD + '  player: https://a.b/\n  footer: x\n', 7,
                 'your own player'),
                (GOOD + '  footer: Fire: Space\n', 6, 'quotes'),
                (GOOD + '  footer: Fire # Space\n', 6, 'quotes'),
                (GOOD + '  footer: "Fire" now\n', 6, 'quotes'),
                (GOOD + '  footer: !Fire now\n', 6, 'quotes'),
                (GOOD + '  bgcolor: #202020\n', 6, 'quotes'),
                (GOOD + '  args: ["\\ud83d"]\n', 6, 'character'),
                ('A b: 1\n', 1, 'lowercase'), ('a:\n', 1, 'no settings'),
                ('a:\n  title: A\n', 1, 'required'), ('- a\n', 1, 'list'),
                ('', 1, 'list'), (GOOD.encode() + b'  footer: \xe9\n', 6,
                                  'UTF-8'),
                ('a: "\\UFFFFFFFF"\n', 1, 'read'),
                (GOOD + '  footer: "hi\n\nb:\n  title: B\n"\n', 6, 'close'),
                (GOOD + '# note\u2028  docs: https://x.y/\n', 6, 'hidden')):
            with self.subTest(text):
                _, problems = self.load(text)
                self.assertTrue(problems)
                self.assertTrue(any(p.line == line and words in p.text
                                    for p in problems), problems)


if __name__ == '__main__':
    unittest.main()
