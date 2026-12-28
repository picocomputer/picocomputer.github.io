#!/usr/bin/env python3
"""Keeps the cache of fetch.py in a GitHub release between runs.

    archive.py restore                  # before fetch.py
    archive.py save [cache.tar name]    # after it
    archive.py dates "wick 2026-10-31"  # sets when something was updated

The release holds the last few archives, so a mistake can be undone by
deleting the newest one. Needs the gh command and a GH_TOKEN.
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import CACHE, STATE, read_state  # noqa: E402

TAG = 'software-cache'
KEEP = 30
NAME = re.compile(r'software-\d{8}-\d{6}\.tar')
NOTES = ('The ROMs, manuals and screenshots of the software on '
         'https://picocomputer.github.io/, kept here between updates of the '
         'site. Nothing here is meant to be downloaded by hand.')


def gh(*args, **options):
    return subprocess.run(['gh', *args], check=True, text=True,
                          stdout=subprocess.PIPE, **options).stdout


def archives():
    """The names in the release, oldest first, or None without a release.
    Any other trouble stops the run: starting over by mistake would lose the
    copies of what is gone from the internet."""
    releases = json.loads(gh('release', 'list', '--limit', '100',
                             '--json', 'tagName'))
    if not any(release['tagName'] == TAG for release in releases):
        return None
    assets = json.loads(gh('release', 'view', TAG, '--json', 'assets'))
    # An upload that failed can leave an asset that is not complete.
    return sorted(asset['name'] for asset in assets['assets']
                  if NAME.fullmatch(asset['name'])
                  and asset.get('state', 'uploaded') == 'uploaded')


def restore(cache=CACHE):
    names = archives()
    if names == []:
        sys.exit(f'The {TAG} release has no archive. To start from nothing, '
                 'delete the release.')
    if names is None:
        print('There is no archive yet, so this starts from nothing.')
        return
    with tempfile.TemporaryDirectory() as folder:
        gh('release', 'download', TAG, '--pattern', names[-1],
           '--dir', folder)
        cache.mkdir(parents=True, exist_ok=True)
        with tarfile.open(Path(folder) / names[-1]) as tar:
            tar.extractall(cache, filter='data')
    if not read_state(cache)['programs']:
        sys.exit(f'{names[-1]} has nothing in it. Delete it from the '
                 f'{TAG} release to use the one before it.')
    print(f'Restored {names[-1]}.')


def new_name():
    now = datetime.datetime.now(datetime.timezone.utc)
    return f'software-{now:%Y%m%d-%H%M%S}.tar'


def save_from(path, name):
    """Saves the cache that another job packed, away from these scripts."""
    if not NAME.fullmatch(name):
        sys.exit(f'"{name}" is not the name of an archive.')
    with tempfile.TemporaryDirectory() as folder:
        with tarfile.open(path) as tar:
            tar.extractall(folder, filter='data')
        save(Path(folder), name)


def save(cache=CACHE, name=None):
    if not read_state(cache)['programs']:
        sys.exit('The cache is empty, which is never right.')
    names = archives()
    if names is None:
        gh('release', 'create', TAG, '--title', 'Software cache',
           '--notes', NOTES, '--latest=false')
        names = []
    name = name or new_name()
    # Running an old job again must not bring back an old cache.
    if names and names[-1] >= name:
        sys.exit(f'{names[-1]} is newer than {name}, so it stays.')
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        with tarfile.open(path, 'w') as tar:
            for item in sorted(cache.iterdir()):
                tar.add(item, item.name)
        # The new one is there before an old one goes.
        gh('release', 'upload', TAG, str(path))
    print(f'Saved {name}.')
    for old in [*names, name][:-KEEP]:
        try:
            gh('release', 'delete-asset', TAG, old, '--yes')
        except subprocess.CalledProcessError:
            print(f'{old} could not be deleted, which can wait.')


def parse_dates(text, programs):
    """Reads "id date id date", on one line or many."""
    words = text.replace(',', ' ').split()
    if not words or len(words) % 2:
        raise ValueError('Give pairs of an ID and a date, such as '
                         '"wick 2026-10-31".')
    dates = {}
    for name, date in zip(words[::2], words[1::2]):
        if name not in programs:
            raise ValueError(f'There is no "{name}".')
        try:
            day = datetime.date.fromisoformat(date)
        except ValueError:
            raise ValueError(f'"{date}" is not a date like '
                             '2026-10-31.') from None
        dates[name] = day.isoformat()
    return dates


def set_dates(text, cache=CACHE):
    state = json.loads((cache / STATE).read_text(encoding='utf-8'))
    try:
        dates = parse_dates(text, state['programs'])
    except ValueError as error:
        sys.exit(f'{error} Nothing was changed.')
    for name, date in dates.items():
        was = state['programs'][name].get('updated') or 'no date'
        state['programs'][name]['updated'] = date
        print(f'{name}: {was} is now {date}')
    (cache / STATE).write_text(json.dumps(state, indent=1, sort_keys=True)
                               + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('what', choices=('restore', 'save', 'dates', 'name'))
    parser.add_argument('rest', nargs='*')
    options = parser.parse_args()
    if options.what == 'dates':
        set_dates(' '.join(options.rest))
    elif options.what == 'name':
        print(new_name())
    elif options.rest:
        save_from(*options.rest)
    else:
        {'restore': restore, 'save': save}[options.what]()


if __name__ == '__main__':
    main()
