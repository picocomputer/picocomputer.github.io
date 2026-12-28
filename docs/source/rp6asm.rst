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
it in the same directory as ``rp6502.py``, which it uses to write the ROM.


Hello, World
============

Save this as ``hello.asm``:

.. code-block:: rp6asm
   :caption: hello.asm

   ; Hello world for the Picocomputer 6502

   RIA_READY = $FFE0
   RIA_TX    = $FFE1
   RIA_OP    = $FFEF
   RIA_A     = $FFF4
   RIA_X     = $FFF6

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
           lda #$FF            ; exit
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
:doc:`API call <api>`.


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

A backslash in text starts an **escape sequence**, which stands for one
character. ``\n`` is a line feed, ``\"`` is a double quote, and ``\\`` is a
backslash. Escape sequences work between single quotes too, so ``'\n'`` is 10.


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
   * - ``-l``
     - Also writes a listing, ``hello.lst``: the source, with the address and
       the bytes of each line.
   * - ``-h``
     - Lists the options.
