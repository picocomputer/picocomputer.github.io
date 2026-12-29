============================
RP6ASM
============================

An assembler for the Picocomputer

.. warning::

   RP6ASM is in development, and this page is a draft. The assembler is not
   part of the SDK yet, and anything here can change. To write assembly for the
   Picocomputer today, use one of the compilers of the :doc:`sdk`.


Introduction
============

An assembler turns 6502 instructions, written as text, into the opcodes that
the 6502 runs. RP6ASM reads the assembly source of a program, a file that ends
in ``.asm``, and writes the ROM. It assembles every instruction of the 65C02,
the version of the 6502 in a Picocomputer.

RP6ASM is a Python script, ``rp6asm.py``. It requires Python 3.9 or later. Keep
two more files in the same directory: ``rp6502.py``, which RP6ASM uses to write
the ROM, and ``rp6502.inc``, which has names for the registers of the
Picocomputer.


Hello, World
============

Save this as ``hello.asm``:

.. code-block:: rp6asm
   :caption: hello.asm

   ; Hello world for the Picocomputer 6502

   .include "rp6502.inc"

           * = $0200

   start:  ldx #0
   loop:   lda message,x
           beq done
   wait:   bit RIA_READY       ; bit 7 set: ready to send
           bpl wait
           sta RIA_TX
           inx
           bne loop
   done:   stz RIA_A           ; exit code 0
           stz RIA_X
           lda #RIA_OP_EXIT
           sta RIA_OP

   message:
           .byte "Hello, world!", $0D, $0A, 0

Build it, then run it in the :doc:`emu`:

.. code-block:: text

   python3 tools/rp6asm.py hello.asm
   rp6502-emu hello.rp6502

The first command writes two files: ``hello.rp6502``, which is the ROM, and
``hello.sym``, which gives the names in the program to the emulator, where a
:ref:`script <emu-symbols>` can use them. When the source has mistakes, RP6ASM
prints where they are, by line and column, and doesn't write a ROM.

The program sends its message to the console a character at a time through
RIA_TX, one of the registers of the :doc:`ria`. Then it makes the ``exit()``
:doc:`API call <api>`. The names that start with ``RIA_`` come from
``rp6502.inc``, which RP6ASM finds in its own directory.


Lines and Labels
================

A line can hold a label, an instruction with its operand, and a comment, which
starts with a semicolon. Indentation is up to you.

.. code-block:: rp6asm

   next:   inx                     ; a label, an instruction, a comment

A **label** names an address, the place in memory of what follows it. A label
is written with a colon. A **constant** names a value, and is written with an
equals sign. Labels and constants are the symbols of the program. They can be
used before the line that defines them.

.. code-block:: rp6asm

   COLUMNS = 40

           ldx #COLUMNS

Capitals matter in the name of a symbol, so ``Count`` and ``count`` are
different. They don't matter in an instruction: ``LDA`` is the same as ``lda``.

The names ``loop`` and ``done`` are useful more than once in a program. A label
that starts with ``@`` is local. It lasts until the next label whose name
doesn't start with ``@``, and then its own name can be used again:

.. code-block:: rp6asm

   clear:  ldx #0
   @loop:  stz buffer,x
           inx
           bne @loop
           rts

   fill:   ldx #0
   @loop:  sta buffer,x
           inx
           bne @loop
           rts

A colon alone is a label without a name. ``:-`` is the nearest one before the
instruction, and ``:+`` is the nearest one after it. ``:--`` and ``:++`` are
the second nearest. An ``@`` label lasts past a colon alone.

.. code-block:: rp6asm

   :       bit RIA_READY
           bpl :-

``* =`` sets the address of the lines that follow. A program without it begins
at $0200. The 6502 starts running at the label ``start``. If there is no
``start``, it begins at the first instruction in the file.


Numbers and Expressions
=======================

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Written as
     - What it is
   * - ``65``
     - A decimal number.
   * - ``$41``
     - A hexadecimal number.
   * - ``%01000001``
     - A binary number.
   * - ``'A'``
     - The number of a character.
   * - ``*``
     - The address of the line it is on.

``65``, ``$41``, ``%01000001``, and ``'A'`` are the same number.

A value can be calculated. The operators are those of Python: ``+``, ``-``,
``*``, ``//`` to divide whole numbers, ``%`` for the remainder, ``&``, ``|``,
and ``~`` for the bits, ``<<`` and ``>>`` to shift them. Functions of Python
such as ``len()``, ``min()``, and ``max()`` work too.

An address is two bytes, and the registers A, X, and Y hold one byte each.
``<`` before a value takes its low byte, and ``>`` takes its high byte:

.. code-block:: rp6asm

           lda #<message
           sta pointer
           lda #>message
           sta pointer+1

``<`` and ``>`` apply before the other operators, so ``<message+1`` adds 1 to
the low byte. Write ``<(message+1)`` for the low byte of the sum.


Addressing Modes
================

An addressing mode is the way an instruction finds the value it works on. The
operand shows which one it is:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Written as
     - What the instruction uses
   * - ``inx``
     - No operand.
   * - ``asl a``
     - The A register. ``asl`` alone is the same.
   * - ``lda #5``
     - The value 5.
   * - ``lda score``
     - The byte at the address ``score``.
   * - ``lda table,x``
     - The byte at ``table`` plus X. Some instructions take ``table,y``.
   * - ``lda (pointer),y``
     - The byte at the address stored at ``pointer``, plus Y.
   * - ``lda (table,x)``
     - The byte at the address stored at ``table`` plus X.
   * - ``lda (pointer)``
     - The byte at the address stored at ``pointer``.
   * - ``jmp label``
     - Jumps to ``label``. Branches, such as ``beq label``, are written the
       same way.
   * - ``jmp (vector)``
     - Jumps to the address stored at ``vector``.
   * - ``jmp (table,x)``
     - Jumps to the address stored at ``table`` plus X.

Without the ``#``, a number is an address. ``lda 5`` loads the byte at address
5.

The first 256 bytes of memory are zero page. Instructions that use an address
there are shorter and faster, and RP6ASM picks them when the address is below
256. An address in parentheses must be in zero page, except in ``jmp``.

``a:`` before an address, as in ``lda a:score``, always uses the longer
instruction, and ``z:`` always uses the zero page one.

A program can change its own instructions while it runs. A label inside an
operand names the place in memory where the operand is stored. Here, that is
the address in the ``sta`` instruction. ``to`` is its low byte, and ``to+1`` is
its high byte:

.. code-block:: rp6asm

   clear:  lda #>screen
           sta to+1
           lda #' '
           ldx #0
           ldy #4                  ; 4 times 256 bytes
   @loop:  sta to: screen,x
           inx
           bne @loop
           inc to+1                ; the next 256 bytes
           dey
           bne @loop
           rts


Branches
========

A branch such as ``beq`` is two bytes, and it reaches from 128 bytes back to
127 bytes ahead of the next instruction. A label farther away than that is an
error, and the message says what to write instead. For ``beq``, that is
``jeq``.

``jeq`` does the same as ``beq`` and reaches everywhere. When the label is
near, it is a ``beq``. When the label is too far, it is a ``bne`` that skips a
``jmp``, five bytes in all. The long branches are ``jeq``, ``jne``, ``jcc``,
``jcs``, ``jmi``, ``jpl``, ``jvc``, and ``jvs``. For ``bra``, which always
branches, use ``jmp``.

The 65C02 can also branch on one bit of a byte in zero page. ``bbr0`` branches
when bit 0 is 0, and ``bbs0`` branches when it is 1. The other bits have their
own, up to ``bbr7`` and ``bbs7``. The byte comes first, then the label:

.. code-block:: rp6asm

   idle:   bbr0 flags,idle         ; wait until bit 0 of flags is 1


Data
====

A word that starts with a dot is an instruction to the assembler, not to the
6502. These put data in the program:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Word
     - What it adds
   * - ``.byte``
     - Bytes. Text in double quotes is a byte for each character.
   * - ``.word``
     - Two bytes for each value, low byte first, the way the 6502 stores an
       address.
   * - ``.dword``
     - Four bytes for each value, low byte first.
   * - ``.res``
     - As many bytes as you ask for. They are 0, or the value after the comma.

.. code-block:: rp6asm

   title:  .byte "SCORE", 0        ; text, with a 0 to mark its end
   powers: .byte 1, 2, 4, 8
   jumps:  .word start, clear      ; the addresses of two labels
   buffer: .res 256
   blanks: .res 40, ' '            ; 40 spaces
   blanks_end:

A backslash in text starts an **escape sequence**, which stands for one
character. ``\n`` is a line feed, ``\"`` is a double quote, and ``\\`` is a
backslash. Escape sequences work between single quotes too, so ``'\n'`` is 10.


``size()`` gives the number of bytes from one label up to another. The number
stays right when the data changes:

.. code-block:: rp6asm

           ldx #size(blanks, blanks_end)


Conditions
==========

``.if`` assembles the lines up to its ``.end`` only when a condition is true.
``.elif`` tries another condition, and ``.else`` takes what is left:

.. code-block:: rp6asm

   .if PLAYERS == 2
           jsr draw_both_scores
   .elif PLAYERS == 1
           jsr draw_score
   .else
           jsr draw_title
   .end

The program gets only the lines that were chosen. With the option
``-D PLAYERS=2``, the same source makes the game for two players.

Conditions compare with ``==``, ``!=``, ``<``, ``<=``, ``>``, and ``>=``, and
combine with ``and``, ``or``, and ``not``.

A condition can use a label further down, whose address isn't known yet. RP6ASM
makes a guess and assembles the program. If the guess turns out to be wrong, it
assembles the program again with the right answer. That takes two passes,
sometimes three.

Some conditions never settle. This one adds 16 bytes to a table that is shorter
than 16:

.. code-block:: rp6asm

   table:  .byte 1, 2, 3
   .if size(table, table_end) < 16
           .res 16
   .end
   table_end:

The table is 3 bytes, so the condition is true, and 16 bytes are added. Now the
table is 19 bytes, so the condition is false, and they are left out. Then the
table is 3 bytes again. RP6ASM stops with an error that says the condition
contradicts itself.

The lines inside the ``.if`` change what the condition measures. Measure
something that they don't change. Here, ``table_end`` moves above the ``.if``:

.. code-block:: rp6asm

   table:  .byte 1, 2, 3
   table_end:
   .if size(table, table_end) < 16
           .res 16 - size(table, table_end)
   .end


Loops
=====

``.for`` assembles the lines up to its ``.end`` once for each value in a range
or a list. The name after ``.for`` stands for the value. ``range(4)`` is the
numbers 0, 1, 2, and 3.

.. code-block:: rp6asm

           lda color
   .for i in range(4)              ; the high 4 bits, moved to the low 4
           lsr a
   .end
           sta high

   rows:                           ; the address of each row of the screen
   .for row in range(30)
           .word screen + 40 * row
   .end

The first loop adds four ``lsr`` instructions to the program, and the second
adds 30 addresses. A label inside a loop is private to each turn of the loop.


Macros
======

A **macro** is a group of lines with a name. ``.macro`` defines it. To use it,
write its name like an instruction, and its lines are assembled there. A macro
can have **parameters**, names that stand for the values given at each use:

.. code-block:: rp6asm

   .macro add number, amount=1     ; number = number + amount, 16 bits
           clc
           lda number
           adc #<amount
           sta number
           lda number+1
           adc #>amount
           sta number+1
   .end

           add score, 500
           add lives_lost          ; adds 1

``amount=1`` is a default, used when no value is given. Define a macro before
the line that uses it.

A label inside a macro is private to each use, so a macro with labels can be
used many times. This one prints text with the subroutine ``putc``, and keeps
the text between its own instructions:

.. code-block:: rp6asm

   .macro say text
           ldx #0
   next:   lda string,x
           beq done
           jsr putc
           inx
           bra next
   string: .byte text, 0
   done:
   .end

           say "GAME OVER"
           say "PRESS START"

A parameter in braces puts what was given for it into the line, as an
instruction or as part of a name:

.. code-block:: rp6asm

   .macro both op, name            ; the same for two bytes
           {op} {name}
           {op} {name}+1
   .end

   .macro variable name, size
   {name}: .res size
   {name}_size = size
   .end

           both stz, score
           variable player, 16
           ldx #player_size

A ``*`` before the last parameter makes it a list of all the values that are
left, however many there are. ``.for`` goes through the list:

.. code-block:: rp6asm

   .macro push *values
   .for value in values
           lda #value
           pha
   .end
   .end

           push 10
           push 3, 5, <message, >message

A ``*`` before a list does the opposite. It gives a macro the values in the
list, as if they were written with commas between them. Inside a macro with the
parameter ``*values``, ``push 1, *values`` pushes 1 and then all the values.


Scopes
======

A **scope** keeps the names of one part of a program apart from the others.
Inside the scope, they are used as they are. Outside, the name of the scope and
a dot go before them:

.. code-block:: rp6asm

   .scope sound, public=(play, stop)
   play:   lda #15
           bra set
   stop:   lda #0
   set:    sta volume
           rts
   volume: .byte 0
   .end

           jsr sound.play

``public=`` lists the names for the rest of the program. The others are
private, and using one from outside is an error. ``unsafe(sound.volume)`` uses
a private name anyway. Without ``public=``, all the names can be used from
outside.


Programs in Several Files
=========================

``.include`` assembles another file at that place:

.. code-block:: rp6asm

   .include "sound.asm"

RP6ASM looks for the file in the directory of the source that includes it, then
in the directories given with the option ``-I``, and last in the directory of
``rp6asm.py``.

A file is assembled every time it is included. For a file that defines names,
the second time is an error, because the names are already defined. Put
``.once`` on a line of its own in such a file:

.. code-block:: rp6asm
   :caption: screen.inc

   .once

   COLUMNS = 40
   ROWS    = 30

Every source that uses these names can now include ``screen.inc``. RP6ASM skips
the file where its names are already defined. ``rp6502.inc`` has a ``.once``
too.


Registers of the Picocomputer
=============================

``rp6502.inc`` has names for what a program finds in a Picocomputer:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Names
     - What they are
   * - ``RIA_TX``, ``RIA_ADDR0``, ...
     - The :ref:`registers of the RIA <ria-registers>`.
   * - ``RIA_OP_OPEN``, ...
     - The operation IDs of the :doc:`API calls <api>`.
   * - ``RIA_ATTR_PHI2_KHZ``, ...
     - The :ref:`attributes of the RIA <api-ria-attributes>`.
   * - ``VIA_PB``, ``VIA_T1CL``, ...
     - The registers of the 6522 VIA.

It also has the macro ``xreg``, which sets extended registers. A program uses
them to set up a device, such as the keyboard, or a video mode. The first three
values say which register to set: the device, the channel, and the index, as in
the C function :ref:`xreg() <api-xreg>`. The values after them go to that
register and the ones that follow it:

.. code-block:: rp6asm

   .include "rp6502.inc"

           xreg 0, 0, 0, $1000     ; the keyboard, at $1000 in extended RAM

The registers of each device are on the :doc:`ria` and :doc:`vga` pages. A
macro can give them a name. This one is for :ref:`mode 3 <vga-mode-3>`, the
bitmap:

.. code-block:: rp6asm

   .macro xreg_vga_mode3 *settings
           xreg 1, 0, 1, 3, *settings
   .end

           xreg_vga_mode3 2, config, 0

``xreg`` changes A and X, and keeps Y. Afterward, A and X are 0, or $FF if the
device refused a value.


Checks and Warnings
===================

``.assert`` states something that must be true. If it isn't, RP6ASM prints the
message and doesn't write a ROM. Use it for what the code depends on but
doesn't show:

.. code-block:: rp6asm

   colors: .byte 1, 3, 7, 15
   colors_end:

   .assert size(colors, colors_end) == 4, "there must be 4 colors"

A **warning** is about a line that can be assembled but may not do what you
meant. The ROM is still written. These lines give a warning:

.. list-table::
   :widths: 25 37 38
   :header-rows: 1

   * - Line
     - Probably meant
     - To keep it without the warning
   * - ``lda 'A'``
     - ``lda #'A'``, the character
     - ``lda z:'A'``, the byte at address $41
   * - ``lda #<table+1``
     - ``lda #<(table+1)``, the low byte of the sum
     - ``lda #(<table)+1``, the low byte plus 1


Counting Cycles
===============

The 6502 takes a known number of clock cycles for each instruction. The option
``-l`` writes a **listing**, which shows them after the address and the bytes
of each line:

.. code-block:: text

   0200  A0 00        2          copy:   ldy #0
   0202  B1 10        5+         @loop:  lda (source),y
   0204  91 12        6                  sta (target),y
   0206  C8           2                  iny
   0207  D0 F9        2+                 bne @loop
   0209  60           6                  rts

A ``+`` means that the instruction can take longer. A branch takes longer when
it jumps, and some instructions take longer when adding X or Y to an address
carries it past a multiple of 256.

``cycles()`` counts the instructions from one label up to another. ``.min`` is
the fewest cycles that they can take, and ``.max`` is the most:

.. code-block:: rp6asm

   top:    lda (source),y
           sta (target),y
           iny
           bne top
   bottom:

   .assert cycles(top, bottom).max <= 20, "the loop is too slow"

Each instruction counts once, so for a loop this is the time of one turn. In
decimal mode, ``adc`` and ``sbc`` take one more cycle, which isn't counted.


Values from Python
==================

Lines of Python can go in the source. A Python function can calculate values
for the program, such as a table that would take a long time to type:

.. code-block:: rp6asm

   from math import pi, sin

   def wave(count, height):
       """One turn of a sine wave, from 0 to height."""
       return [round(height / 2 * (1 + sin(2 * pi * i / count)))
               for i in range(count)]

   sine:   .byte wave(256, 100)

A function can also read a file. This one puts the bytes of a font in the
program:

.. code-block:: rp6asm

   def contents(name):
       with open(name, "rb") as file:
           return file.read()

   font:   .byte contents("font.bin")

Python opens a file from the directory where you run the command.

Assembling a source runs the Python in it, which can do anything that a program
on your computer can do. Assemble only sources that you trust.

RP6ASM can run the Python in a source more than once before the ROM is done. It
does that when Python or an ``.if`` asks about a label further down, whose
address isn't known the first time. Use Python in a source to calculate and to
read files. If it wrote to a file, it could write the same thing twice.

A line is Python when it starts with a word of Python such as ``def``,
``import``, ``from``, ``for``, or ``if``, without a dot. Lines of Python follow
the rules of Python: indentation shows which lines belong to a function, and a
comment starts with ``#``. Define a function before the line that uses it.


Instructions from Python
========================

A Python function can also add instructions to the program. Put functions that
do so in a ``.py`` file of their own. ``asm()`` assembles the text it is given.
The text can use the parameters and variables of the function:

.. code-block:: rp6asm
   :caption: shapes.py

   from rp6asm import asm

   def copy(source, target, count):
       """Copy up to 255 bytes. A few are copied without a loop."""
       if count <= 4:
           for i in range(count):
               asm("""
                   lda source+i
                   sta target+i
               """)
       else:
           asm("""
                   ldx #count
           @loop:  lda source-1,x
                   sta target-1,x
                   dex
                   bne @loop
           """)

The assembly source imports the function and uses it like an instruction:

.. code-block:: rp6asm
   :caption: game.asm

   from shapes import copy

   start:  copy position, old_position, 2
           copy title, screen, 40

The first ``copy`` becomes four instructions, and the second becomes the loop.
Labels in the text are private to each use, as in a macro.

RP6ASM looks for ``shapes.py`` in the directory of the source that imports it,
then in the directories given with ``-I``.


Building from Python
====================

A Python script can build a ROM itself. This one makes a ROM for each language:

.. code-block:: rp6asm
   :caption: build.py

   from rp6asm import Program

   def build(message, path):
       p = Program("src")
       p.asm("""
           .include "console.asm"  ; has putc and exit
           start:  ldx #0
           loop:   lda text,x
                   beq done
                   jsr putc
                   inx
                   bra loop
           done:   jmp exit
           text:   .byte message, 0
       """)
       p.write(path)

   build("Good morning", "english.rp6502")
   build("Guten Morgen", "german.rp6502")

Keep the script in the same directory as ``rp6asm.py``, where Python finds it,
and run it with ``python3 tools/build.py``. ``Program()`` starts an empty
program, and takes the directories where ``.include`` and ``import`` look for
files. ``asm()`` adds to the program and can be called many times. ``write()``
writes the ROM and its ``.sym`` file. If the program has mistakes, ``write()``
raises ``BuildError``, which lists them.


Options
=======

.. code-block:: text

   python3 tools/rp6asm.py [options] hello.asm

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it does
   * - ``-o FILE``
     - Names the ROM. Without it, ``hello.asm`` makes ``hello.rp6502``. The
       other files take the name of the ROM.
   * - ``-D NAME=value``
     - Defines a constant. Without ``=value``, it is 1. In a shell such as bash
       or PowerShell, put single quotes around a value with a ``$``, as in
       ``-D 'SPEED=$41'``. Otherwise the shell changes the value.
   * - ``-I DIRECTORY``
     - Adds a directory where ``.include`` and ``import`` look for files. It
       can be given more than once.
   * - ``-l``
     - Also writes a listing, ``hello.lst``: the source, with the address, the
       bytes, and the cycles of each line.
   * - ``-h``
     - Lists the options.
