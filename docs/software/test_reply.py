"""Tests of the scripts that answer pull requests. See test_software.py."""

import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive  # noqa: E402
import reply  # noqa: E402

BEFORE = '''# Instructions.

a:
  title: A
  rom: a.rp6502

# About b.
b:
  title: B
'''


class ReplyTest(unittest.TestCase):
    def kinds(self, after, files=(reply.FILE,)):
        return reply.kinds(set(files), BEFORE, after)

    def test_labels(self):
        new = BEFORE + '\nc:\n  title: C\n'
        self.assertEqual(self.kinds(new), {'new entry'})
        self.assertEqual(self.kinds(BEFORE.replace('title: B', 'title: Z')),
                         {'changed entry'})
        self.assertEqual(self.kinds(BEFORE.split('# About')[0]),
                         {'changed entry'})
        self.assertEqual(self.kinds(new.replace('title: A', 'title: Z')),
                         {'new entry', 'changed entry'})
        self.assertEqual(self.kinds(new, [reply.FILE, 'README.md']),
                         {'new entry', 'docs update'})
        self.assertEqual(self.kinds('', ['README.md']), {'docs update'})
        self.assertEqual(self.kinds(BEFORE.replace('Instr', 'instr')),
                         {'docs update'})
        self.assertEqual(self.kinds(''), {'changed entry', 'docs update'})

    def test_a_new_entry_in_the_middle(self):
        after = BEFORE.replace('# About b.', 'aa:\n  title: AA\n\n# About b.')
        self.assertEqual(self.kinds(after), {'new entry'})

    def test_comments(self):
        for text, again, question in (
                ('check again', True, False),
                ('Please CHECK  again, thanks!', True, False),
                ('Check again, thank you', True, False),
                ('Check again. Why did my ROM fail?', True, True),
                ('Why did my ROM fail?', False, True),
                ('> write `check again` here\n\nhow?', False, True),
                ('> write `check again` here', False, False),
                ('check against that', False, True)):
            with self.subTest(text):
                self.assertEqual(reply.read_comment(text), (again, question))

    def test_good(self):
        text = reply.compose({'problems': [], 'added': ['Space Cadet'],
                              'edited': ['Sonar'], 'removed': ['Snake']},
                             'L', 'P')
        for part in ('Everything checks out', '- Adds **Space Cadet**',
                     '- Edits **Sonar**', '- Removes **Snake**', '](P)',
                     'final look'):
            self.assertIn(part, text)

    def test_problems(self):
        text = reply.compose({'problems': [{'line': 4, 'text': 'Bad.'}],
                              'added': ['X']}, 'https://x/f')
        self.assertIn('One thing needs fixing', text)
        self.assertIn('- [Line 4](https://x/f#L4): Bad.', text)
        self.assertIn('check again', text)
        self.assertNotIn('final look', text)

    def test_a_result_is_only_text(self):
        text = reply.compose({'added': ['@everyone <!-- [a](http://b)**'],
                              'problems': 'no', 'edited': [{'a': 1}, None],
                              'notes': [{'line': 'x', 'text': '<img> @you'}]},
                             'L')
        for bad in ('@everyone', '<!--', '<img', '@you', '[a](http'):
            self.assertNotIn(bad, text)

    def run_checked(self, conclusion='success', result=None, sha='s',
                    files=(reply.FILE,), action='completed'):
        done = []
        pull = {'number': 7, 'head': {'sha': 's', 'ref': 'main', 'repo': {
            'owner': {'login': 'someone'}}}}

        def gh(*args, **_):
            body = io.BytesIO()
            with zipfile.ZipFile(body, 'w') as folder:
                folder.writestr('result.json', json.dumps(
                    result if '/1/' in args[1] else {'added': ['Old']}))
            return body.getvalue()

        def api(path, *_):
            return pull if path == 'pulls/7' else {'artifacts': listed}

        def look(_):
            return set(files), BEFORE, BEFORE + '\nc:\n  title: C\n'

        listed = [] if result is None else [
            {'name': 'result', 'size_in_bytes': 9, 'id': 1,
             'created_at': '2026-01-02T01'},
            {'name': 'preview.html', 'size_in_bytes': 9, 'id': 5,
             'created_at': '2026-01-02T01'}]
        # What the attempt before this one left.
        listed.append({'name': 'result', 'size_in_bytes': 9, 'id': 2,
                       'created_at': '2026-01-01T01'})
        with mock.patch.multiple(
                reply, gh=gh, api=api, look=look, pages=lambda _: [pull],
                find_comment=lambda *_: None,
                say=lambda *args: done.append(args[2]),
                label=lambda number, add=(), remove=(): done.append(add)):
            reply.checked({'action': action, 'workflow_run': {
                'id': 3, 'event': 'pull_request', 'head_sha': sha,
                'head_branch': 'main', 'conclusion': conclusion,
                'run_started_at': '2026-01-02T00',
                'head_repository': {'owner': {'login': 'someone'}}}})
        return done

    def test_started(self):
        self.assertEqual(self.run_checked(None, action='requested'),
                         [(), {'new entry'}, reply.CHECKING])
        self.assertEqual(
            self.run_checked(None, action='requested', files=['README.md']),
            [(), {'docs update'}])

    def test_checked(self):
        good = {'problems': [], 'added': ['X']}
        text, labels = self.run_checked(result=good)
        self.assertIn('/runs/3/artifacts/5', text)
        self.assertEqual(labels, {'ready', 'new entry'})
        bad = {'problems': [{'line': 1, 'text': 'x'}]}
        for conclusion in ('success', 'failure'):
            self.assertIn('needs work', self.run_checked(conclusion, bad)[1])
        # A result that says it is fine, from a run that failed.
        self.assertNotIn('ready', self.run_checked('failure', good)[1])
        for conclusion in ('failure', 'cancelled'):
            text, labels = self.run_checked(conclusion)
            self.assertEqual(text, reply.BROKEN)
            self.assertIn('needs work', labels)
        self.assertEqual(self.run_checked(result=good, sha='old'), [])
        self.assertEqual(self.run_checked('action_required'),
                         [reply.WAITING, {'question'}])
        self.assertEqual(self.run_checked(
            result=good, files=(reply.FILE, '.github/workflows/check.yml')),
            [reply.OWN_CHECK])
        # The YAML knows better than the text.
        self.assertEqual(self.run_checked(result={'removed': ['X']})[1],
                         {'ready', 'new entry', 'changed entry'})

    def test_who_can_ask(self):
        def run(user, association, body):
            done = []
            with mock.patch.multiple(
                    reply, check_again=lambda *_: done.append('again'),
                    label=lambda _, add=(), remove=(): done.append(
                        (set(add), set(remove)))):
                reply.commented({
                    'issue': {'number': 1, 'state': 'open', 'pull_request': 1,
                              'user': {'login': 'author'}},
                    'comment': {'id': 2, 'body': body,
                                'author_association': association,
                                'user': {'login': user, 'type': 'User'}}})
            return done
        self.assertEqual(run('author', 'NONE', 'check again'), ['again'])
        self.assertEqual(run('author', 'NONE', 'what does this mean?'),
                         [({'question'}, set())])
        self.assertEqual(run('stranger', 'NONE', 'check again'), [])
        self.assertEqual(run('boss', 'OWNER', 'It means this.'),
                         [(set(), {'question'})])


class ArchiveTest(unittest.TestCase):
    def test_dates(self):
        programs = {'wick': {}, 'flood': {}}
        for text in ('wick 2026-10-31 flood 2026-10-30',
                     'wick 2026-10-31\nflood 2026-10-30\n'):
            self.assertEqual(archive.parse_dates(text, programs), {
                'wick': '2026-10-31', 'flood': '2026-10-30'})
        for text in ('', 'wick', 'wik 2026-10-31', 'wick 2026-13-01',
                     'wick 2026-10-31 flood'):
            with self.subTest(text), self.assertRaises(ValueError):
                archive.parse_dates(text, programs)

    def run_archive(self, what, cache, assets):
        calls = []

        def gh(*args, **_):
            calls.append(args)
            if args[1] == 'list':
                return json.dumps([] if assets is None
                                  else [{'tagName': archive.TAG}])
            if args[1] == 'view':
                return json.dumps({'assets': [{'name': n} for n in assets]})
            return ''
        with mock.patch.object(archive, 'gh', gh), mock.patch('builtins.print'):
            what(cache)
        return calls

    def test_save(self):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            with self.assertRaises(SystemExit):
                self.run_archive(archive.save, cache, [])
            (cache / 'state.json').write_text('{"programs": {"a": {}}}')
            old = [f'software-20260101-0000{n:02}.tar' for n in range(30)]
            calls = self.run_archive(archive.save, cache, old + ['other.txt'])
            done = [call[1:] for call in calls if call[1] not in ('list',
                                                                  'view')]
            self.assertEqual(done[0][0], 'upload')
            self.assertEqual(done[1:], [('delete-asset', archive.TAG, old[0],
                                         '--yes')])
            with self.assertRaises(SystemExit):
                self.run_archive(archive.save, cache,
                                 ['software-20990101-000000.tar'])
            calls = self.run_archive(archive.save, cache, None)
            self.assertIn('create', [call[1] for call in calls])

    def test_restore_from_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            self.run_archive(archive.restore, Path(folder), None)
            self.assertEqual(list(Path(folder).iterdir()), [])
            # A release with nothing in it is not the same.
            with self.assertRaises(SystemExit):
                self.run_archive(archive.restore, Path(folder), [])


if __name__ == '__main__':
    unittest.main()
