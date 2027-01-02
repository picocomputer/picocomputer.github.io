"""``.. asm::`` describes an API call as RP6ASM source has it:

.. asm:: open_file path: string, oflag: uint8 -> return: int8

It goes under the ``c:function`` of the call, and has the text for both.
"""

from docutils.parsers.rst import directives
from sphinx import addnodes
from sphinx.directives import ObjectDescription
from sphinx.domains.c import CFunctionObject


class AsmCall(ObjectDescription):
    option_spec = {**ObjectDescription.option_spec, 'no-link': directives.flag}
    doc_field_types = CFunctionObject.doc_field_types

    def handle_signature(self, sig, signode):
        name, _, values = sig.partition(' ')
        signode += addnodes.desc_name(name, name)
        if values:
            values = ' ' + values.strip().replace('->', '\u2192')
            signode += addnodes.desc_addname(values, values)
        return name

    def add_target_and_index(self, name, sig, signode):
        if 'no-link' in self.options:
            return
        signode['ids'].append(f'asm.{name}')
        self.state.document.note_explicit_target(signode)
        self.indexnode['entries'].append(('single', f'{name} (ASM)', f'asm.{name}', '', None))


def setup(app):
    app.add_directive('asm', AsmCall)
    return {'parallel_read_safe': True, 'parallel_write_safe': True}
