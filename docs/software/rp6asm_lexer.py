"""Pygments lexer for rp6asm, the assembler of the Picocomputer.

A line is Python or assembly by how it starts, whatever its indentation, and
only strings and brackets carry over to the next line. A TextMate grammar can
express that too: a state here is a begin/end rule there, and no pattern looks
past the end of its line."""

import re

from pygments.lexer import RegexLexer, bygroups, include, words
from pygments.token import (Comment, Keyword, Name, Number, Operator,
                            Punctuation, String, Text, Whitespace)

# custom.css colors these by their classes, such as k-Opcode.
Opcode, Directive, Python = Keyword.Opcode, Keyword.Directive, Keyword.Python
Macro, Local = Name.Macro, Name.Label.Local
Class = Directive

OPCODES = '''adc and asl bcc bcs beq bit bmi bne bpl bra brk bvc bvs clc cld
cli clv cmp cpx cpy dec dex dey eor inc inx iny jmp jsr lda ldx ldy lsr nop ora
pha php phx phy pla plp plx ply rol ror rti rts sbc sec sed sei sta stp stx sty
stz tax tay trb tsb tsx txa txs tya wai
jeq jne jcc jcs jmi jpl jvc jvs'''.split() + [
    f'{op}{bit}' for op in ('bbr', 'bbs', 'rmb', 'smb') for bit in range(8)]

# Python words that can start a line. "and" is not one: there it is an opcode.
STARTERS = '''assert async await break class continue def del elif else except
finally for from global if import nonlocal pass raise return try while with
yield'''.split()
PYWORDS = STARTERS + 'and as in is lambda not or True False None'.split()
BUILTINS = '''abs bytes chr dict enumerate float hex int len list max min ord
print range round set sizeof sorted str sum tuple val zip'''.split()

START = rf"(?:{'|'.join(STARTERS)})\b"
PYWORD = rf"(?:{'|'.join(PYWORDS)})\b"
OPCODE = rf"(?i:{'|'.join(OPCODES)})\b(?!\.)"
NAME = r'(?:\w|\{[^}\n]*\})+'       # {op} puts a macro's argument in a name
LABEL = rf'(?:@?{NAME})?:(?!=)'
DOTTED = rf'{NAME}(?:\.{NAME})*'     # a macro in a namespace is name.macro
# Two words in a row are Python only if one of them is a Python word.
MACRO = (rf'''{DOTTED}(?=[ \t]*(?:;|$)|[ \t]+(?!{PYWORD})'''
         r'''(?:[\w"'@$#{(]|[-<>^%:*]@?\w|\*[(\[]))''')
# A class begins a line of data. The name of a structure looks like one.
KNOWN_CLASS = r'\b(?:u?int\d+|Struct|Union)\b'
DATA = (r'(?:u?int\d+|[A-Z]\w*[a-z]\w*|\w+_t)\b'
        r'(?=[ \t]*(?:[(*;]|$)|[ \t]+#)')
ASSEMBLY = (rf'(?:;|{DATA}|\.\w|\*[ \t]*=|{LABEL}|{OPCODE}(?![ \t]*=)'
            rf'|@?{NAME}[ \t]*=(?!=)|{MACRO}|$)')


def assembly(prefix, end, comment):
    """The states of a line of assembly. An opcode or a word takes the space
    after it, so any space that 'expression' meets comes after a value or an
    operator."""
    # An operand can carry a label, as in "lda fd: #0".
    operand_label = (rf'({NAME})(:)(?=[ \t])',
                     bygroups(Name.Label, Punctuation))
    return {
        prefix + 'line': [
            (rf'(?={end})', Text, '#pop'),
            (r'[ \t]+', Whitespace),
            (comment, Comment.Single),
            (r'(@\w+)(:)(?!=)', bygroups(Local, Punctuation)),
            (rf'({NAME})?(:)(?!=)', bygroups(Name.Label, Punctuation)),
            (rf'(@?{NAME}|\*)([ \t]*)(=)(?!=)',
             bygroups(Name.Constant, Whitespace, Operator),
             prefix + 'assigned'),
            (r'(\.macro)([ \t]+)(\w+)',
             bygroups(Directive, Whitespace, Macro), prefix + 'value'),
            (r'(\.\w+)([ \t]*)', bygroups(Directive, Whitespace),
             prefix + 'value'),
            (rf'({OPCODE})([ \t]*)', bygroups(Opcode, Whitespace),
             prefix + 'operand'),
            (DATA, Class, prefix + 'data'),
            (rf'({DOTTED})([ \t]*)', bygroups(Macro, Whitespace),
             prefix + 'arguments'),
            (r'.', Text),
        ],
        prefix + 'operand': [
            (rf'(?={end}|;)', Text, '#pop'),
            (r'(,)([ \t]*)([xyXY])\b',
             bygroups(Punctuation, Whitespace, Name.Register)),
            (r'(?<=[ \t])[aA](?=[ \t]*(?:;|$))', Name.Register),
            (r'(@\w+)(:)(?=[ \t])', bygroups(Local, Punctuation)),
            operand_label,
            (r'#', Operator),
            include('expression'),
        ],
        # After any word but an opcode, brackets can span lines.
        prefix + 'arguments': [
            (rf'(?={end}|;)', Text, '#pop'),
            (r'[rRbBfF]{0,2}"""', String, 'triple-string'),
            operand_label,
            (r'[(\[{]', Punctuation, 'bracket'),
            include(prefix + 'operand'),
        ],
        prefix + 'value': [
            (rf'(?={end}|;)', Text, '#pop'),
            (r'[rRbBfF]{0,2}"""', String, 'triple-string'),
            (r'[(\[{]', Punctuation, 'bracket'),
            include('expression'),
        ],
        # In a class, this is a line of Python.
        prefix + 'data': [
            (r'#(?:(?!""").)*', Comment.Single),
            include(prefix + 'value'),
        ],
        # In a def, this is a line of Python.
        prefix + 'assigned': [
            (rf'(?={end}|;)', Text, '#pop'),
            (r'#.*', Comment.Single),
            include(prefix + 'value'),
        ],
    }


class Rp6AsmLexer(RegexLexer):
    name = 'rp6asm'
    aliases = ['rp6asm']
    filenames = ['*.asm']
    flags = re.MULTILINE

    tokens = {
        'root': [
            (r'\n', Whitespace),
            (rf'^(?=[ \t]*{START})', Text, 'python'),
            (rf'^(?=[ \t]*{ASSEMBLY})', Text, 'line'),
            (r'^', Text, 'python'),
        ],

        **assembly('', r'\n', r';.*'),
        # In asm(""" """) a line also ends where the text does.
        **assembly('asm-', r'\n|"""', r';(?:(?!""").)*'),

        'python': [
            (r'(?=\n)', Text, '#pop'),
            (r'(def)([ \t]+)(\w+)',
             bygroups(Python, Whitespace, Name.Function.Definition)),
            (r'@\w+', Name.Decorator),
            include('python-part'),
        ],
        'python-part': [
            (r'\\\n', Text),
            (r'#.*', Comment.Single),
            (r'\b(asm)(\()([rR]?""")',
             bygroups(Name.Function, Punctuation, String.Delimiter),
             ('bracket', 'asm-string')),
            (r'[rRbBfF]{0,2}"""', String.Doc, 'triple-string'),
            (r'[(\[{]', Punctuation, 'bracket'),
            include('expression'),
        ],
        'bracket': [
            (r'[)\]}]', Punctuation, '#pop'),
            (r'\n', Whitespace),
            (r';.*', Comment.Single),
            include('python-part'),
        ],
        'triple-string': [
            (r'"""', String.Doc, '#pop'),
            (r'(?:(?!""").)+|\n', String.Doc),
        ],
        # The text of asm(""" """) is assembly again.
        'asm-string': [
            (r'"""', String.Delimiter, '#pop'),
            (r'\n', Whitespace),
            (r'', Text, 'asm-line'),
        ],

        'expression': [
            # After a value, % is the remainder. Elsewhere it starts a number.
            (r'''(?<=[\w)\]}"'])([ \t]*)(%)''',
             bygroups(Whitespace, Operator)),
            (r'[ \t]+', Whitespace),
            (r'[rRbBfF]{0,2}"(?:\\.|[^"\\\n])*"', String),
            (r"[rRbBfF]{0,2}'(?:\\.|[^'\\\n])*'", String),
            (r'\$[0-9A-Fa-f_]+|0[xX][0-9A-Fa-f_]+|%[01_]+\b'
             r'|\d[\d_]*(?:\.\d+)?', Number),
            (r'@\w+', Local),
            # The in= of a .segment or an .overlay is a name, not Python.
            (rf'(?<!\.)\b({PYWORD})(?![ \t]*=(?!=))([ \t]*)',
             bygroups(Python, Whitespace)),
            (KNOWN_CLASS, Class),
            (words(BUILTINS, prefix=r'\b', suffix=r'\b(?=\()'), Name.Builtin),
            (r'\w+(?=\()', Name.Function),
            (r'\w+', Name),
            (r'%|[-+*/&|^~<>=!]+', Operator),
            (r'[()\[\]{},.:]', Punctuation),
            (r'.', Text),
        ],
    }
