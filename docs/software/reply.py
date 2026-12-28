#!/usr/bin/env python3
"""Answers pull requests that change software.yml, with labels and comments.

    reply.py check event.json   # check.yml started or ended
    reply.py comment event.json # someone wrote a comment
    reply.py published          # the site was published

This has permission to write, so it never runs or parses anything from a pull
request. What it says about one comes from GitHub, and from the result of
check.py, which is only text here. Needs the gh command and a GH_TOKEN.
"""

import datetime
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

FILE = 'docs/source/software.yml'
SITE = 'https://picocomputer.github.io/'
REPO = os.environ.get('GITHUB_REPOSITORY', 'picocomputer/picocomputer.github.io')
BOT = 'github-actions[bot]'
CHECK = '<!-- software-check -->'
LIVE = '<!-- software-live -->'
TEAM = ('OWNER', 'MEMBER', 'COLLABORATOR')

LABELS = {
    'ready': ('0e8a16', 'The automatic check found nothing to fix'),
    'needs work': ('fbca04', 'The automatic check found something to fix'),
    'question': ('d876e3', 'Someone wrote a comment that may need an answer'),
    'new entry': ('1d76db', 'Adds software'),
    'changed entry': ('5319e7', 'Edits or removes software that is there'),
    'docs update': ('c5def5', 'Changes something other than the list of '
                              'software'),
}
STATUS = {'ready', 'needs work'}
KIND = {'new entry', 'changed entry', 'docs update'}

HELLO = '**Thanks for your submission!** '


# -- What to say, and when ---------------------------------------------------

def blocks(text):
    """Splits software.yml into its instructions and the text of each entry,
    without reading it as YAML."""
    parts = re.split(r'^([^\s#:][^:\n]*):[ \t]*$', text, flags=re.M)

    def tidy(part):
        return '\n'.join(line.rstrip() for line in part.split('\n')
                         if line.strip() and not line.startswith('#'))
    return parts[0].strip(), dict(zip(parts[1::2], map(tidy, parts[2::2])))


def kinds(files, before, after):
    """The labels for what a pull request changes."""
    found = set()
    if any(name != FILE for name in files):
        found.add('docs update')
    if FILE in files:
        (intro, old), (new_intro, new) = blocks(before), blocks(after)
        if new.keys() - old.keys():
            found.add('new entry')
        if any(new.get(name) != text for name, text in old.items()):
            found.add('changed entry')
        # YAML ends a line at these, so an entry can be different from what
        # it looks like.
        if re.search('[\x85\u2028\u2029]', after):
            found.add('changed entry')
        if intro != new_intro or not found:
            found.add('docs update')
    return found


def clean(text, limit=400):
    """Text from a pull request, which can't mention people, make links or
    hide things."""
    text = ' '.join(str(text).split())[:limit]
    text = re.sub(r'`?((?:https?://|www\.)[^\s`]+?)`?(?=[:.,]*(?:\s|$))',
                  r'`\1`', text)
    return (text.replace('&', '&amp;').replace('<', '&lt;')
            .replace('@', '@\u200b').replace('](', ']\u200b('))


def names(result, key):
    items = result.get(key)
    items = items if isinstance(items, list) else []
    # A title can have markdown in it, and this is in bold.
    return [re.sub(r'([\\`*_\[\]~|])', r'\\\1',
                   clean(re.sub('(://|www|#)', '\u200b\\1\u200b',
                                str(item)[:100])))
            for item in items[:30]]


def points(result, key, lines):
    items = result.get(key)
    for item in (items if isinstance(items, list) else [])[:30]:
        if isinstance(item, dict):
            line = item.get('line')
            line = line if isinstance(line, int) and line > 0 else 1
            yield f'- [Line {line}]({lines}#L{line}): {clean(item.get("text"))}'


def compose(result, lines, preview=None):
    """The comment for a result of check.py."""
    problems = list(points(result, 'problems', lines))
    notes = list(points(result, 'notes', lines))
    changes = [f'- {verb} **{title}**' for verb, key in (
        ('Adds', 'added'), ('Edits', 'edited'), ('Removes', 'removed'))
        for title in names(result, key)]
    if problems:
        count = ('One thing needs' if len(problems) == 1
                 else f'{len(problems)} things need')
        text = [f'{HELLO}{count} fixing first:', '', *problems]
    else:
        text = [HELLO + 'Everything checks out.']
    if changes:
        text += ['', *(['This pull request:', ''] if problems else []),
                 *changes]
    if notes:
        text += ['', 'Worth a look, but not a problem:', '', *notes]
    if preview:
        text += ['', f'[Here\'s how it will look]({preview}).']
    if problems:
        text += ['', 'Edit the file in this pull request, and it\'s checked '
                 'again right away. If the fix is somewhere else, such as in '
                 'your release, write `check again` here. Stuck? Ask here, '
                 'and a person will help.']
    else:
        text += ['', 'There\'s nothing more for you to do. It goes live after '
                 'a final look from Rumbledethumps.']
    return '\n'.join(text)


CHECKING = (HELLO + 'It\'s being checked now, and the answer will be here in '
            'a few minutes.')
CONFLICT = (HELLO + 'Someone else changed the same part of the list, so '
            'GitHub can\'t combine the two. If there\'s a **Resolve '
            'conflicts** button below, it lets you keep both. Otherwise '
            'leave it, and a person will sort it out.')
WAITING = (HELLO + 'GitHub holds back the check for someone who is new to '
           'GitHub, until a person starts it. The answer will be here after '
           'that.')
OWN_CHECK = (HELLO + 'This changes the check itself, so a person has to look '
             'at it.')
BROKEN = (HELLO + 'The check itself didn\'t work, which probably isn\'t your '
          'fault. Write `check again` here to try it once more.')


def read_comment(body):
    """Returns whether a comment asks to check again, and whether it may have
    a question. Two words more than that are only "please" and "thanks"."""
    said = '\n'.join(line for line in body.split('\n')
                     if not line.lstrip().startswith('>'))
    rest, asked = re.subn(r'\bcheck\s+again\b', ' ', said, flags=re.I)
    words = re.findall(r"[^\W_][\w'’-]*", rest)
    return bool(asked), len(words) > 2 if asked else bool(said.strip())


# -- GitHub ------------------------------------------------------------------

def gh(*args, data=None, raw=False):
    command = ['gh', *args]
    if data is not None:
        command += ['--input', '-']
        data = json.dumps(data)
    done = subprocess.run(command, input=data and data.encode(),
                          capture_output=True)
    if done.returncode:
        error = done.stderr.decode('utf-8', 'replace')
        print(error, file=sys.stderr)
        raise subprocess.CalledProcessError(done.returncode, command,
                                            stderr=error)
    return done.stdout if raw else done.stdout.decode('utf-8', 'replace')


def api(path, method='GET', data=None):
    text = gh('api', '--method', method, f'repos/{REPO}/{path}', data=data)
    return json.loads(text) if text.strip() else None


def pages(path):
    mark = '&' if '?' in path else '?'
    found = []
    for page in range(1, 31):
        part = api(f'{path}{mark}per_page=100&page={page}')
        found += part
        if len(part) < 100:
            break
    return found


def software_at(commit):
    try:
        return gh('api', '-H', 'Accept: application/vnd.github.raw',
                  f'repos/{REPO}/contents/{FILE}?ref={commit}')
    except subprocess.CalledProcessError as error:
        if 'HTTP 404' in error.stderr:
            return ''
        raise


def look(pull):
    """Returns the changed files, and software.yml before and after."""
    files = {name for file in pages(f'pulls/{pull["number"]}/files')
             for name in (file['filename'], file.get('previous_filename'))
             if name}
    if FILE not in files:
        return files, '', ''
    head = pull['head']['sha']
    base = api(f'compare/{pull["base"]["sha"]}...{head}')['merge_base_commit']
    return files, software_at(base['sha']), software_at(head)


def label(number, add=(), remove=()):
    have = {item['name'] for item in api(f'issues/{number}/labels')}
    for name in set(remove) & have - set(add):
        api(f'issues/{number}/labels/{name.replace(" ", "%20")}', 'DELETE')
    add = set(add) - have
    if add:
        there = {item['name'] for item in pages('labels')}
        for name in add - there:
            color, text = LABELS[name]
            try:
                api('labels', 'POST',
                    {'name': name, 'color': color, 'description': text})
            except subprocess.CalledProcessError:
                pass        # another run was faster
        api(f'issues/{number}/labels', 'POST', {'labels': sorted(add)})


def find_comment(number, mark):
    for comment in pages(f'issues/{number}/comments'):
        if comment['user']['login'] == BOT and mark in comment['body']:
            return comment
    return None


def say(number, mark, text):
    """Writes a comment, or changes the one that is there."""
    body = f'{mark}\n{text}'[:60000]
    old = find_comment(number, mark)
    if not old:
        api(f'issues/{number}/comments', 'POST', {'body': body})
    elif old['body'] != body:
        api(f'issues/comments/{old["id"]}', 'PATCH', {'body': body})


def started(pull):
    """A pull request is new, or there was a push to it."""
    number = pull['number']
    # First, so that nothing that goes wrong leaves the labels of what the
    # pull request was before.
    label(number, remove=STATUS | KIND)
    files, before, after = look(pull)
    label(number, kinds(files, before, after))
    if FILE in files and not find_comment(number, CHECK):
        say(number, CHECK, CHECKING)


def checked(event):
    run = event['workflow_run']
    owner = (run.get('head_repository') or {}).get('owner', {}).get('login')
    if run['event'] != 'pull_request' or not owner:
        return
    found = [pull for pull in pages('pulls?state=open')
             if pull['head']['sha'] == run['head_sha']
             and pull['head']['ref'] == run['head_branch']
             and (pull['head']['repo'] or {}).get('owner', {}).get('login')
             == owner]
    if not found:
        return
    pull = found[0]
    if event['action'] == 'requested':
        started(pull)
        return
    number = pull['number']
    files, before, after = look(pull)
    if FILE not in files:
        return
    kind = kinds(files, before, after)
    if any(name.startswith('.github/') for name in files):
        # The check that ran is the one in the pull request.
        say(number, CHECK, OWN_CHECK)
        return
    if run['conclusion'] == 'action_required':
        say(number, CHECK, WAITING)
        label(number, {'question'})
        return
    # A run that takes too long ends as cancelled. One that a newer push
    # cancels isn't for the last commit, and was left out above.
    if run['conclusion'] not in ('success', 'failure', 'timed_out',
                                 'cancelled'):
        return
    artifacts = newest(api(f'actions/runs/{run["id"]}/artifacts?per_page=100')
                       ['artifacts'], run.get('run_started_at') or '')
    result = read_result(artifacts.get('result'))
    if result is None:
        text, status = BROKEN, 'needs work'
    else:
        preview = artifacts.get('preview.html')
        if preview:
            preview = (f'https://github.com/{REPO}/actions/runs/{run["id"]}'
                       f'/artifacts/{preview["id"]}')
        lines = f'https://github.com/{REPO}/blob/{run["head_sha"]}/{FILE}'
        text = compose(result, lines, preview)
        good = run['conclusion'] == 'success' and not result.get('problems')
        status = 'ready' if good else 'needs work'
    if api(f'pulls/{number}')['head']['sha'] != run['head_sha']:
        return      # there was a push in the meantime
    say(number, CHECK, text)
    # This comes from reading the YAML, which kinds() doesn't do.
    if result and (result.get('edited') or result.get('removed')):
        kind.add('changed entry')
    label(number, {status} | kind, STATUS | KIND)


def newest(artifacts, since):
    """The artifacts of the last attempt, by name. A run that was started
    again still has the ones from before."""
    found = {}
    for item in sorted(artifacts, key=lambda item: item['created_at']):
        if item['created_at'] >= since:
            found[item['name']] = item
    return found


def read_result(artifact):
    if not artifact or artifact['size_in_bytes'] > 1e6:
        return None
    data = gh('api', f'repos/{REPO}/actions/artifacts/{artifact["id"]}/zip',
              raw=True)
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as folder:
            with folder.open('result.json') as file:
                result = json.loads(file.read(1_000_000))
    except (OSError, KeyError, ValueError, zipfile.BadZipFile):
        return None
    return result if isinstance(result, dict) else None


def check_again(number, comment):
    pull = api(f'pulls/{number}')
    runs = api('actions/workflows/check.yml/runs?event=pull_request'
               f'&head_sha={pull["head"]["sha"]}')['workflow_runs']
    reaction = 'eyes'
    try:
        if pull['mergeable'] is False:
            say(number, CHECK, CONFLICT)
        elif not runs or runs[0]['conclusion'] == 'action_required':
            say(number, CHECK, WAITING)
            label(number, {'question'})
        elif runs[0]['status'] == 'completed':
            api(f'actions/runs/{runs[0]["id"]}/rerun', 'POST')
            label(number, remove=STATUS)
    except subprocess.CalledProcessError:
        reaction = 'confused'       # it is over a month old
    api(f'issues/comments/{comment}/reactions', 'POST', {'content': reaction})


def commented(event):
    issue, comment = event['issue'], event['comment']
    if ('pull_request' not in issue or issue['state'] != 'open'
            or comment['user']['type'] == 'Bot'):
        return
    again, question = read_comment(comment['body'] or '')
    team = comment['author_association'] in TEAM
    author = comment['user']['login'] == issue['user']['login']
    if again and (team or author):
        check_again(issue['number'], comment['id'])
    if team:
        label(issue['number'], remove={'question'})
    elif question:
        label(issue['number'], {'question'})


def is_there(url):
    for wait in (0, 10, 20):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(url, timeout=30):
                return True
        except OSError:
            pass
    return False


def live():
    """Tells everyone whose change is on the site now."""
    import catalog
    entries = catalog.load()[0]
    head = os.environ['PUBLISHED']
    since = (datetime.datetime.now(datetime.timezone.utc)
             - datetime.timedelta(days=7)).isoformat()
    recent = api('pulls?state=closed&base=main&sort=updated&direction=desc'
                 '&per_page=50')
    for pull in recent:
        if (pull['merged_at'] or '') < since:
            continue
        done = api(f'compare/{pull["merge_commit_sha"]}...{head}')['status']
        if (done not in ('ahead', 'identical')
                or not find_comment(pull['number'], CHECK)
                or find_comment(pull['number'], LIVE)):
            continue
        _, before, after = look(pull)
        old, new = blocks(before)[1], blocks(after)[1]
        links, ready = [], True
        for name in new:
            if name in entries and old.get(name) != new[name]:
                entry = entries[name]
                page = f'play/{name}/'
                if 'player' in entry.values or entry.flag('filesystem'):
                    page = ('arcade' if entry.flag('arcade')
                            else 'software') + '.html'
                # A program whose ROM couldn't be downloaded isn't there yet.
                ready = ready and is_there(SITE + page)
                links.append(f'[{names({"t": [entry.get("title")]}, "t")[0]}]'
                             f'({SITE}{page})')
        if not ready:
            continue        # the next publish tries again
        text = ('**It\'s live!** ' + ', '.join(links) if links
                else '**Done.** The site is updated.')
        say(pull['number'], LIVE, text)


def conflicts():
    """Tells everyone whose pull request has a conflict now. Merging one is
    what gives another a conflict, and then nothing checks it."""
    for pull in pages('pulls?state=open&base=main'):
        number = pull['number']
        for _ in range(5):      # GitHub works this out after a merge
            pull = api(f'pulls/{number}')
            if pull['mergeable'] is not None:
                break
            time.sleep(5)
        if pull['mergeable'] is False and FILE in look(pull)[0]:
            say(number, CHECK, CONFLICT)
            label(number, {'needs work'}, STATUS)


def main():
    what, *rest = sys.argv[1:]
    if what == 'published':
        live()
        conflicts()
    else:
        event = json.loads(Path(rest[0]).read_text(encoding='utf-8'))
        {'check': checked, 'comment': commented}[what](event)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
