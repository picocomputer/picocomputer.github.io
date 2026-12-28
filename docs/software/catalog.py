"""Reads software.yml, and finds the mistakes in it.

fetch.py, ext.py and the pull request check all load the file from here, so an
entry means the same thing to each of them.
"""

import difflib
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import yaml

DOCS = Path(__file__).resolve().parent.parent
SOFTWARE = DOCS / 'source' / 'software.yml'

DEFAULT_DELAY = 5
MAX_DELAY = 900

OURS = ('title', 'author', 'github', 'link', 'rom', 'player', 'docs',
        'image', 'delay', 'zip', 'input', 'arcade', 'featured', 'filesystem')
PLAYER = ('args', 'db', 'footer', 'aspect', 'filter', 'bgcolor', 'border',
          'autoplay', 'overlay')
FIELDS = OURS + PLAYER
CHOICES = {
    'aspect': ('4:3', '16:9', '16:10'),
    'filter': ('nearest', 'linear', 'sharp'),
    'autoplay': ('on', 'auto', 'off', 'muted'),
    'overlay': ('false',),
    'arcade': ('true', 'false'),
    'featured': ('true', 'false'),
    'filesystem': ('true', 'false'),
}
LISTS = ('author', 'args', 'input')
INPUTS = ('keyboard', 'mouse', 'gamepad', 'phone')
FILES = ('rom', 'zip', 'docs', 'image')

QUOTES = ('Put quotes around text that has punctuation in it, such as a `:` or '
          'a `#`.')

ID = re.compile(r'[a-z0-9]+(-[a-z0-9]+)*')
GITHUB = re.compile(r'[A-Za-z0-9-]+/[A-Za-z0-9._-]+')
DB = re.compile(r'[A-Za-z0-9._-]+')
LENGTH = re.compile(r'\d+(\.\d+)?(px|em|rem|%|vw|vh)?')


@dataclass
class Problem:
    line: int
    text: str


@dataclass
class Entry:
    id: str
    line: int
    values: dict
    lines: dict = field(default_factory=dict)

    def get(self, name, default=None):
        return self.values.get(name, default)

    @property
    def authors(self):
        author = self.values['author']
        return author if isinstance(author, list) else [author]

    @property
    def inputs(self):
        """The input devices, in the order that they are always shown."""
        value = self.values.get('input', [])
        value = value if isinstance(value, list) else [value]
        return [name for name in INPUTS if name in value]

    def flag(self, name):
        return self.values.get(name) == 'true'

    @property
    def delay(self):
        return float(self.values.get('delay', DEFAULT_DELAY))

    @property
    def db(self):
        return self.values.get('db', self.id)

    def url(self, name):
        """The full link of rom, zip, docs or image. A file name is a file in the
        latest release of the repository."""
        value = self.values.get(name)
        if not value or value.startswith(('https://', 'http://')):
            return value
        return (f'https://github.com/{self.values["github"]}'
                f'/releases/latest/download/{value}')


def _is_link(value):
    try:
        parts = urlsplit(value)
        parts.port      # raises ValueError when it is not a number
    except ValueError:
        return False
    return bool(parts.hostname) and re.fullmatch(
        r'https?://[^\s"<>\\]+', value) is not None


def _value(node, name, problem):
    """The text of a YAML value. It is the text as written, because YAML has
    other ideas about 16:9, off and 000000."""
    def text(item):
        if re.search('[\0-\x08\x0b-\x1f\x7f\ud800-\udfff]', item.value):
            problem(item, f'`{name}` has a character that can\'t be used. '
                    'Type an emoji itself, not its \\u code.')
            return ''
        if name in ('title', 'author'):
            return ' '.join(item.value.split())
        return item.value.strip()

    if isinstance(node, yaml.ScalarNode):
        # An open quote takes the lines after it, and the next entries.
        if (node.style in ('"', "'")
                and node.start_mark.line != node.end_mark.line):
            problem(node, f'`{name}` has a quote that doesn\'t close on the '
                    'same line.')
            return None
        return text(node)
    if isinstance(node, yaml.SequenceNode) and name in LISTS:
        if all(isinstance(item, yaml.ScalarNode) for item in node.value):
            return [text(item) for item in node.value]
    problem(node, f'`{name}` should be '
            + ('text or a list, such as `[one, two]`.' if name in LISTS
               else f'text. {QUOTES}'))
    return None


def _check(entry, problem):
    values = entry.values

    def at(name, text):
        problem(entry.lines.get(name, entry.line), text)

    for name in ('title', 'author'):
        if not values.get(name):
            at(name, f'`{name}` is required.')
    if isinstance(values.get('author'), list) and not all(values['author']):
        at('author', '`author` has an empty name.')
    if 'github' not in values and 'link' not in values:
        at('', '`github` or `link` is required.')
    if 'rom' not in values and 'player' not in values:
        at('', '`rom` or `player` is required.')

    if 'github' in values and not GITHUB.fullmatch(values['github']):
        at('github', '`github` should be `username/repository`, without the '
           'rest of the link.')
    for name in ('link', 'player'):
        if name in values and not _is_link(values[name]):
            at(name, f'`{name}` should be a full link that starts with '
               '`https://`.')
    for name in FILES:
        value = values.get(name)
        if value is None or _is_link(value):
            continue
        if re.search(r'\s', value):
            at(name, f'`{name}` has a space in it. GitHub puts a dot in '
               'place of a space, so copy the name from the release.')
        elif re.search(r'[/\\:?#%"<>]', value):
            at(name, f'`{name}` should be a full link, or only the name of a '
               'file in the latest release.')
        elif 'github' not in values:
            at(name, f'`{name}` is only a file name, so `github` is required '
               'to find it. A full link works too.')

    if 'player' in values:
        for name in PLAYER:
            if name in values:
                at(name, f'Set `{name}` in your own player, on its page or '
                   'in your CMakeLists.txt, and remove it here.')
        if 'rom' not in values and 'delay' in values:
            at('delay', '`delay` has no effect without `rom`.')

    for name, choices in CHOICES.items():
        if name in values and values[name].lower() not in choices:
            if name == 'overlay':
                at(name, '`overlay` can only be `false`. For an overlay of '
                   'your own, use `player`.')
            else:
                at(name, f'`{name}` should be one of '
                   + ', '.join(f'`{choice}`' for choice in choices) + '.')
        elif name in values:
            values[name] = values[name].lower()
    inputs = values.get('input', [])
    for name in inputs if isinstance(inputs, list) else [inputs]:
        if name not in INPUTS:
            at('input', f'`{name}` isn\'t an input. Use '
               + ', '.join(f'`{choice}`' for choice in INPUTS) + '.')
    if 'delay' in values:
        try:
            good = 0 < float(values['delay']) <= MAX_DELAY
        except ValueError:
            good = False
        if not good:
            at('delay', f'`delay` should be a number of seconds, up to '
               f'{MAX_DELAY}.')
    if 'bgcolor' in values and not re.fullmatch('#?[0-9A-Fa-f]{6}',
                                                values['bgcolor']):
        at('bgcolor', '`bgcolor` should be six hex digits, such as '
           '`202040`, without a `#`.')
    if 'border' in values and not LENGTH.fullmatch(values['border']):
        at('border', '`border` should be a length, such as `8px` or `1em`.')
    if 'db' in values and not DB.fullmatch(values['db']):
        at('db', '`db` should be letters, numbers, dots, dashes and '
           'underscores.')


def load(path=SOFTWARE):
    """Returns the good entries by ID, and the problems with the others."""
    problems = []

    def problem(where, text):
        line = where if isinstance(where, int) else where.start_mark.line + 1
        problems.append(Problem(line, text))

    data = Path(path).read_bytes()
    # YAML ends a line at these, and nothing else shows that it does.
    hidden = re.search('[\x85\u2028\u2029]', data.decode('utf-8', 'replace'))
    if hidden:
        before = hidden.string[:hidden.start()]
        return {}, [Problem(before.count('\n') + 1, 'This line has a hidden '
                            'line break in it. Type the line again.')]
    try:
        root = yaml.compose(data.decode('utf-8'), yaml.SafeLoader)
    except UnicodeDecodeError as error:
        return {}, [Problem(data[:error.start].count(b'\n') + 1,
                            'This line has a character that isn\'t UTF-8. '
                            'Save the file as UTF-8.')]
    except (ValueError, OverflowError, RecursionError) as error:
        return {}, [Problem(1, f'The file can\'t be read: {error}.')]
    except yaml.YAMLError as error:
        mark = getattr(error, 'problem_mark', None)
        what = getattr(error, 'problem', None) or 'it is not valid YAML'
        return {}, [Problem(mark.line + 1 if mark else 1,
                            f'This line can\'t be read: {what}. Check the '
                            f'indentation. {QUOTES}')]
    if not isinstance(root, yaml.MappingNode):
        return {}, [Problem(1, 'The file should be a list of entries, each '
                               'starting with its ID.')]

    lines = data.decode('utf-8').splitlines()
    entries = {}
    for key, node in root.value:
        entry = Entry(str(key.value), key.start_mark.line + 1, {})
        before = len(problems)
        if not ID.fullmatch(entry.id):
            problem(key, f'The ID `{entry.id}` should be lowercase letters, '
                    'numbers and hyphens.')
        if entry.id in entries:
            problem(key, f'The ID `{entry.id}` is already used on line '
                    f'{entries[entry.id].line}. Choose another.')
            continue
        if not isinstance(node, yaml.MappingNode):
            problem(key, f'`{entry.id}` has no settings. Indent the lines '
                    'under it by two spaces.')
            continue
        for name_node, value_node in node.value:
            name = str(name_node.value)
            if name not in FIELDS:
                close = difflib.get_close_matches(name, FIELDS, 1)
                problem(name_node, f'`{name}` isn\'t a setting.' + (
                    f' Did you mean `{close[0]}`?' if close else ''))
                continue
            if name in entry.values:
                problem(name_node, f'`{name}` is in this entry twice.')
                continue
            # YAML drops what follows a #, and a first word that starts with &
            # or !, without an error.
            mark = name_node.end_mark
            if (isinstance(value_node, yaml.ScalarNode)
                    and not value_node.style and not node.flow_style
                    and value_node.end_mark.line == mark.line):
                written = lines[mark.line][mark.column:].lstrip()[1:].strip()
                if written != value_node.value:
                    problem(name_node, f'YAML reads only part of `{name}`: '
                            f'"{value_node.value}". {QUOTES}')
                    continue
            value = _value(value_node, name, problem)
            if value is None:
                continue
            if not value and name not in ('title', 'author'):
                problem(name_node, f'`{name}` is blank. Fill it in, or '
                        'remove the line.')
                continue
            entry.values[name] = value
            entry.lines[name] = name_node.start_mark.line + 1
        if len(problems) == before:
            _check(entry, problem)
        if len(problems) == before:
            entries[entry.id] = entry
    return entries, problems
