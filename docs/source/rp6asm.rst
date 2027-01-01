============================
RP6ASM
============================

An assembler for the Picocomputer


Introduction
============

.. warning::

   RP6ASM is beta, and this page is a draft. Anything here can change.

An assembler turns 6502 instructions, written as text, into the opcodes that
the 6502 runs. RP6ASM reads the assembly source of a program, a file that ends
in ``.asm``, and writes the ROM. There is no linker to run and no linker
configuration to write. RP6ASM assembles every instruction of the 65C02, the
version of the 6502 in a Picocomputer.

RP6ASM is made for the Picocomputer. It has names for the registers of the
:doc:`ria` and a macro for every :doc:`API call <api>`, and it puts data in
extended RAM, assets in the ROM, and code in overlays. Its expressions are
those of Python, and a source can use Python to make its data. The tests of a
program can be at the end of its source, and the :doc:`emu` debugs the program
by the lines of that source.

RP6ASM is part of the :doc:`sdk`, as ``tools/rp6asm.py`` in a project. To add
it to an older project, :ref:`update the tools <sdk-updating-tools>`.

This page starts with the language and goes on to the Picocomputer, larger
programs, Python, and testing. `Options`_ lists the options of the command
line, and the `Index`_ at the end lists every directive with its section.


Hello, World
============

This program prints a line of text on the console:

.. code-block:: rp6asm
   :caption: hello.asm

   ; Hello world for the Picocomputer 6502

   .include "rp6asm.inc"

   reset:  write_xstack "Hello, world!\r\n", #STDOUT
           ria_exit #0

A project made from the :doc:`SDK <sdk>` template has this program already.
Press F5 in VS Code to assemble it and debug it in the :doc:`emu`, as `CMake
Projects`_ describes.

To try the examples of this page, it is quicker to use the command line. Save
the program as ``hello.asm`` in the directory of a project, assemble it, and
run it:

.. code-block:: text

   python3 tools/rp6asm.py hello.asm
   rp6502-emu hello.rp6502

The first command writes two files. ``hello.rp6502`` is the ROM. ``hello.elf``
has the symbols and the source lines of the program, for the :ref:`debugger
<emu-debugging>` and for :ref:`emulator scripts <emu-scripting>`. The second
command is the emulator, which the :doc:`emu` page shows how to install. A
project that was built has a copy of it beside the ROM, in
``build/rp6asm/hello``.

The program starts at the label ``reset``. ``.include`` brings in
``rp6asm.inc``, which has the names of the Picocomputer and a **macro** for
every :doc:`API call <api>`. A macro is a line that stands for several
instructions. ``write_xstack`` is the API call that writes to a file, and
``STDOUT`` is the standard output of the program, which goes to the console.
The macro puts the text on the :ref:`XSTACK <api-call>`, where API calls take
their data, and the RIA writes it from there. ``\r\n`` ends the line on the
console. ``ria_exit`` is the API call that ends the program, with the exit
code 0. `API Calls`_ has more about these macros.

When the source has a mistake, RP6ASM writes no ROM. It prints the file, the
line, and the column of each mistake:

.. code-block:: text

   hello.asm:5:44: error: symbol 'STDOT' is not defined
   hello.asm:6:9: error: unknown instruction 'ria_exti'

On this page, an example with a file name above it is a whole program. The
others are parts of a program, and use labels that the rest of it would
define.


Lines and Labels
================

A line can hold a label, an instruction with its operand, and a comment, which
starts with a semicolon. Indentation is up to you. A line that is only a
comment can also start with ``#``, as in Python.

.. code-block:: rp6asm

   # The counter of the main loop
   count:  inx                     ; a label, an instruction, a comment

A **label** names an address, the place in memory of what follows it. A label
is written with a colon. A **constant** names a value, and is written with an
equals sign. Labels and constants are the **symbols** of the program. They can
be used before the line that defines them.

.. code-block:: rp6asm

   COLUMNS = 40

           ldx #COLUMNS

Capitals matter in the name of a symbol, so ``Count`` and ``count`` are
different. They don't matter in an instruction: ``LDA`` is the same as ``lda``.

A name means only one thing in a program. The keywords and built-in functions
of Python, such as ``class`` and ``print``, are taken already.
`Reserved Names`_ lists them.

The names ``loop`` and ``done`` are useful more than once in a program. A label
that starts with ``@`` is a **local label**. It lasts until the next label
whose name doesn't start with ``@``, and then its name can be used again:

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

A colon alone is an **anonymous label**, a label without a name. ``:-`` is the
nearest one before the instruction, and ``:+`` is the nearest one after it.
``:--`` and ``:++`` are the second nearest. An anonymous label doesn't end the
local labels before it.

.. code-block:: rp6asm

           ldx #40
   :       stz buffer-1,x          ; clears 40 bytes
           dex
           bne :-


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

``65``, ``$41``, ``%01000001``, and ``'A'`` are the same number. So are
``0x41`` and ``0b01000001``, the way Python writes them.

An **expression** calculates a value from numbers and symbols, as in
``COLUMNS * 2 + 1``. The operators are those of Python: ``+``, ``-``, ``*``,
``//`` to divide whole numbers, ``%`` for the remainder, ``&``, ``|``, ``^``,
and ``~`` for the bits, and ``<<`` and ``>>`` to shift them. Functions of
Python such as ``len()``, ``min()``, and ``max()`` work too. ``/`` makes a
fraction, which is an error where the program needs a whole number.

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

An **addressing mode** is the way an instruction finds the value it works on.
The operand shows which one it is:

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

Self-Modifying Code
-------------------

A program can change its own instructions while it runs, which is
**self-modifying code**. A label inside an operand names the place in memory
where the operand is stored. Here, that is the address in the ``sta``
instruction. ``to`` is its low byte, and ``to+1`` is its high byte:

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
error. Write ``jeq`` in place of ``beq`` there.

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

A word that starts with a dot is a **directive**, an instruction to the
assembler instead of to the 6502. These directives put data in the program:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Directive
     - What it adds
   * - ``.byte``
     - A byte for each value. Text in double quotes is a byte for each
       character.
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
   jumps:  .word fill, clear       ; the addresses of two labels
   buffer: .res 256
   blanks: .res 40, ' '            ; 40 spaces
   blanks_end:

``size()`` gives the number of bytes from one label up to another. The number
stays right when the data changes:

.. code-block:: rp6asm

           ldx #size(blanks, blanks_end)


Text
----

Text is ASCII, and RP6ASM adds no 0 to its end. For a character that isn't
ASCII, write the number that it has in the code page of the machine, as in
``.byte "caf", $82``.

A backslash in text starts an **escape sequence**, which stands for one
character. The escape sequences are those of Python: ``\n`` is a line feed,
``\"`` is a double quote, and ``\\`` is a backslash. They work between single
quotes too, so ``'\n'`` is 10.

Text between ``"""`` can take several lines, as in Python. The line breaks and
the spaces at the start of a line are part of the text. `Values from Python`_
shows a use for it.

After ``.word``, text in double quotes is an address. RP6ASM stores the text
after the rest of the program, and the two bytes are the address of the text:

.. code-block:: rp6asm

   messages: .word "Ready\0", "Game over\0"


Lists
-----

A list is values in brackets with commas between them, as in Python, and a
constant can name a list. A value after ``.byte``, ``.word``, or ``.dword``
can be a list. Lists are **flattened**: their values go in the program one
after the other, even from a list inside a list.

.. code-block:: rp6asm

   suits = ["CLUBS", "DIAMONDS", "HEARTS", "SPADES"]

   lengths: .byte [len(suit) for suit in suits]
   names:  .word [suit + "\0" for suit in suits]

The brackets with ``for`` in them are a list comprehension of Python, which
makes a list from another list. ``lengths`` is the four bytes 5, 8, 6, and 6.
``names`` is a table of four addresses, and each text ends with a 0.


Files
-----

``file()`` reads a file, such as a font or a picture, and ``.byte`` puts its
bytes in the program:

.. code-block:: rp6asm

   font:   .byte file("font.bin")

A file after ``.word`` is stored after the rest of the program, as text is, and
``.word`` adds its address. This is a table of two pictures:

.. code-block:: rp6asm

   sprites: .word file("ship.bin"), file("rock.bin")

RP6ASM reads the file while it assembles, and looks for it in the directory of
the source. A file that the program opens while it runs is an asset, as
`Assets`_ and `API Calls`_ describe.


Segments
========

A **segment** is a part of a program whose bytes follow one another in memory.
Segments keep different things apart, such as the instructions and the data
they work on. ``.segment`` begins a segment, and the lines that follow go in
it:

.. code-block:: rp6asm
   :caption: squares.asm

   .segment CODE
   reset:  ldx #5
           lda squares,x
           sta screen
   wait:   bra wait

   .segment TABLES
   squares: .byte 0, 1, 4, 9, 16, 25

   .segment SCREEN, type=bss
   screen: .bss 1200

You choose the names. ``type=bss`` and ``.bss`` are for variables, as `Room for
Variables`_ describes. A name that was used before goes back to its segment,
and the lines that follow are added to its end. This way, a table can be next
to the subroutine that uses it, and still go in ``TABLES``.

The segments go in memory one after the other, from $0200 on, in the order in
which they first appear. With the option ``-m``, RP6ASM prints where
everything went:

.. code-block:: text

   RAM           bytes    left
   $0000-$00FF     256          (free)
   $0100-$01FF     256          (the stack)
   $0200-$0209      10          CODE
   $020A-$020F       6          TABLES
   $0210-$06BF    1200          SCREEN, bss
   $06C0-$FEFF   63552          (free)

This program only stores a number in memory, so there is nothing to see when
it runs. The examples of this section are about where the bytes go.

A program with no ``.segment`` is one segment at $0200. Below that are zero
page, which is $0000 to $00FF, and the stack, where ``jsr`` and ``pha`` store
bytes, from $0100 to $01FF. RAM ends just before $FF00, as the :ref:`memory map
<sdk-memory-map>` shows.


Room for Variables
------------------

A segment with ``type=bss`` is for variables, and ``.bss`` makes room for them:
1200 bytes for ``screen``. The segment isn't in the ROM, so its bytes have
unknown values when the program starts, and the program stores the first values
itself. ``.byte`` and ``.res`` put bytes in the ROM, so they go in the other
segments. The name is from early assemblers, where it stood for "block started
by symbol".

A large buffer is best in a segment with ``type=bss``, because the ROM stays
small. Segments with ``type=bss`` that have no address and no region go in
memory after all the others.


Zero Page
---------

Instructions are shorter and faster for variables in zero page, and a pointer
for ``lda (pointer),y`` must be there. ``at=$00`` puts a segment at the start
of zero page:

.. code-block:: rp6asm

   .segment ZEROPAGE, at=$00, type=bss
   pointer: .bss 2
   lives:  .bss 1

   .segment CODE
   reset:  lda #3
           sta lives

``at=`` gives the address of a segment. It goes on the first line of the
segment, and not on the ones that go back to it. The name ``ZEROPAGE`` has no
meaning of its own. The address is what puts the segment in zero page.


Lines for Another Segment
-------------------------

A subroutine is easier to read when its variables are next to it in the source,
even when they belong in zero page. ``.in`` puts the lines up to its ``.end``
in another segment, here the ``ZEROPAGE`` of the example before. The lines
after the ``.end`` go where they went before the ``.in``:

.. code-block:: rp6asm

   .in ZEROPAGE
   seed:   .bss 1                  ; set it to any number but 0 first
   .end

   random: lda seed                ; the next of 255 numbers, in A
           asl a
           bcc @done
           eor #$1D
   @done:  sta seed
           rts

The segment must have a ``.segment`` line, which can be anywhere in the
program. An ``.in`` can be inside another ``.in``. A ``.segment`` between
``.in`` and its ``.end`` is an error.

Several files can add to the same segment, such as a table of commands to which
every file of a game adds its own. The label of the table has to come before
all the commands, and the mark of its end after them. ``order=first`` puts
lines before all the others in the segment, wherever they are in the source,
and ``order=last`` puts them after all the others:

.. code-block:: rp6asm

   .segment COMMANDS

   .in COMMANDS, order=first
   commands:
   .end

   .in COMMANDS, order=last
           .word 0                 ; marks the end of the table
   .end

   .in COMMANDS
           .word look
   .end

   .in COMMANDS
           .word open_door
   .end

A segment can have one ``order=first`` and one ``order=last``.


Fixed Addresses
---------------

A segment with ``at=`` stays at its address. The segments without an address
go together in the first free space that is large enough for all of them.
Segments that overlap are an error.

When a segment needs no name, ``.org`` begins one with only its address:

.. code-block:: rp6asm

           .org $0200

RP6ASM names the segment after its address, ``org_0200``. That name shows in
error messages, in the memory table of ``-m``, and in the debugger. ``.org``
between ``.in`` and its ``.end`` is an error.

``* = $0200`` does the same as ``.org $0200``. Programs written for other
assemblers have such lines, and RP6ASM assembles them as they are. A new
program should use ``.org``.


Placing a Segment
-----------------

More options say where a segment goes and how large it can get. They go after
its name, with commas between them:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it does
   * - ``at=$8000``
     - The segment begins at this address.
   * - ``after=CODE``
     - The segment begins where ``CODE`` ends.
   * - ``end=$FF00``
     - The segment ends just before this address. RP6ASM works out where it
       begins.
   * - ``in=main``
     - The segment is part of the region ``main``. See `Regions`_.
   * - ``type=bss``
     - The segment is for variables that ``.bss`` makes room for, and isn't in
       the ROM.
   * - ``type=rom``
     - The segment is in memory when the program starts. A segment with bytes
       that is in no overlay is loaded that way already. See `Overlays in
       Memory at the Start`_.
   * - ``min=``
     - The lowest address where the segment can begin. It is for a segment
       with ``end=``, which begins at a lower address when it gets longer.
   * - ``max=``
     - The address that the segment must end before.
   * - ``size=``
     - The most bytes that the segment can have.
   * - ``public=``
     - The labels that other segments can use, as `Private Names`_ describes.
       Without it, they can use all of them.

A segment that begins in zero page also has to end there, unless ``max=`` or
``size=`` allows more. When a segment goes past its limit, the error says by
how many bytes.

``ZEROPAGE.start`` is the first address of the segment ``ZEROPAGE``,
``ZEROPAGE.end`` is the address after its last byte, and ``ZEROPAGE.size`` is
how many bytes it has. The program can use them as numbers, as in
``ldx #ZEROPAGE.size``.

``end=`` can put a table at the end of RAM, however long it gets:

.. code-block:: rp6asm

   .segment TABLES, end=$FF00
   squares: .byte 0, 1, 4, 9, 16, 25


Alignment
---------

Data is **aligned** when its address is a multiple of some number. ``.align``
moves ahead to the next such address, and the bytes that it skips are 0:

.. code-block:: rp6asm

           .align 256
   sine:   .byte file("sine.bin")  ; 256 bytes

``lda sine,x`` takes one more cycle when adding X carries the address past a
multiple of 256. This table begins at one, so that never happens.


Where a Program Starts
======================

A program starts at the label ``reset``. The label can be anywhere in the
source, so the subroutines can come first:

.. code-block:: rp6asm

   greet:  write_xstack "Hello\r\n", #STDOUT
           rts

   reset:  jsr greet               ; the program starts here
           ria_exit #0

A program has only one ``reset``, even where `Namespaces`_ and `Overlays`_ let
other names be used again.

Without a ``reset``, the ROM has no reset vector and can't start. RP6ASM
writes the ROM and prints a warning:

.. code-block:: text

   hello.asm:1:1: warning: ROM cannot start: symbol 'reset' is not defined

Such a program can still be part of another ROM, as `Building from Python`_
shows.


Interrupts and Vectors
----------------------

An **interrupt** makes the 6502 leave what it is doing, run a subroutine called
an **interrupt handler**, and go back to where it was. The 6502 finds the
handler through a **vector**, a place in memory that holds the address to go
to. The 6502 has three vectors, at the end of its memory, of two bytes each.
``rp6asm.inc`` has names for them:

.. list-table::
   :widths: 25 17 58
   :header-rows: 1

   * - Name
     - Address
     - The address that it holds
   * - ``NMI_VECTOR``
     - $FFFA
     - The handler for the NMI, an interrupt that ``sei`` doesn't turn off.
   * - ``RESET_VECTOR``
     - $FFFC
     - The place where the program starts.
   * - ``IRQ_VECTOR``
     - $FFFE
     - The handler for all other interrupts, and for the instruction ``brk``.

RP6ASM puts the address of ``reset`` in the reset vector. A program sets the
other two itself, with a segment at the address of the vector and a ``.word``
with the label of the handler. This program counts seconds with an interrupt,
whatever else it does:

.. code-block:: rp6asm
   :caption: seconds.asm

   .include "rp6asm.inc"

   .segment ZEROPAGE, at=$00
   seconds: .byte 0
   frames:  .byte 60

   .segment VECTORS, at=IRQ_VECTOR
           .word tick

   .segment CODE
   reset:  lda #RIA_IRQ_VSYNC      ; an interrupt 60 times a second
           sta RIA_IRQ
           cli                     ; let interrupts in
   wait:   lda seconds
           cmp #10
           bne wait
           ria_exit #0             ; after 10 seconds

   tick:   bit RIA_IRQ             ; reading it ends the request
           dec frames
           bne done
           inc seconds
           pha
           lda #60
           sta frames
           pla
   done:   rti

``tick`` is the handler. Its address is in the ROM and is loaded with the rest
of the program. A handler ends with ``rti``, and leaves A, X, and Y as they
were. :ref:`IRQ <api-irq>` lists the events that can interrupt the 6502.

A program written for another assembler may set the reset vector with a
segment too. Such a program has no ``reset``, because having both is an error.


Structs
=======

A **struct** describes a group of variables that belong together, such as all
that a game knows about a ball. The variables in it are its **fields**:

.. code-block:: rp6asm

   .struct Ball
   x:      .res 2
   y:      .res 1
   speed:  .res 1
   .end

   .segment ZEROPAGE, at=$00, type=bss
   ball:   .bss Ball

   .segment CODE
   move:   clc                     ; x = x + speed
           lda ball.x
           adc ball.speed
           sta ball.x
           bcc @done
           inc ball.x+1
   @done:  rts

``.struct`` only describes a ball and adds nothing to the program. A field is
written with ``.res`` and its size, whichever kind of segment the struct is
used in. ``.bss Ball`` makes room for a ball, and then ``ball.speed`` is the
address of its speed.

``Ball.speed`` is the offset of the field, the number of bytes from the start
of the struct, which is 3. ``Ball.size`` is the size of all the fields, 4
bytes. ``.bss Ball * 8`` makes room for 8 balls, one after the other, and X can
say which one to use:

.. code-block:: rp6asm

   .in ZEROPAGE
   balls:  .bss Ball * 8
   .end

   faster: ldx #7 * Ball.size      ; the last of the 8 balls
   @loop:  inc balls+Ball.speed,x
           txa
           sec
           sbc #Ball.size          ; the ball before it
           tax
           bpl @loop
           rts

A field can be a struct too. The fields between ``.union`` and its ``.end`` all
begin at the same place, which gives the same bytes more than one name. A
``.struct`` without a name inside it groups fields that follow one another
again, so ``score_low`` and ``score_high`` are the two bytes of ``score``:

.. code-block:: rp6asm

   .struct Player
   ball:   .res Ball
   .union
   score:  .res 2
   .struct
   score_low:  .res 1
   score_high: .res 1
   .end
   .end
   .end

   .in ZEROPAGE
   player: .bss Player
   .end

           lda player.ball.speed
           lda player.score_high   ; the same byte as player.score+1


Conditions
==========

``.if`` assembles the lines up to its ``.end`` only when a condition is true.
``.elif`` tries another condition when the one before it is false, and the
lines after ``.else`` are assembled when none of them is true:

.. code-block:: rp6asm

   .if PLAYERS == 2
           jsr draw_both_scores
   .elif PLAYERS == 1
           jsr draw_score
   .else
           jsr draw_title
   .end

The program gets only the lines that were chosen. The option ``-D PLAYERS=2``
defines ``PLAYERS``, so the same source can make a game for one player or for
two. `Defaults`_ shows how to give ``PLAYERS`` a value for when the option is
left out.

Conditions compare with ``==``, ``!=``, ``<``, ``<=``, ``>``, and ``>=``, and
combine with ``and``, ``or``, and ``not``.

A Condition on a Later Label
----------------------------

A condition can use a label that comes later in the source, such as the end of
a table. Such a condition can contradict itself. This one adds 16 bytes to a
table that is shorter than 16:

.. code-block:: rp6asm

   table:  .byte 1, 2, 3
   .if size(table, table_end) < 16
           .res 16
   .end
   table_end:

The table is 3 bytes, so the condition is true, and 16 bytes are added. Now the
table is 19 bytes, so the condition is false, and the bytes are left out again.
RP6ASM stops with this error:

.. code-block:: text

   table.asm:2:1: error: condition contradicts itself: taken as true it is false, and as false it is true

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


The Words after .end
--------------------

When loops and other directives are inside one another, it is hard to see
which line an ``.end`` closes. An ``.end`` may repeat the beginning of that
line: the directive without its dot, and as many of the words after it as you
like.

.. code-block:: rp6asm

   board:
   .for row in range(30)
   .for column in range(40)
           .byte (row + column) % 2
   .end for column
   .end for row in range(30)

The words must be those of the line that the ``.end`` closes, as they are
written there. Spaces and commas make no difference. With the two ``.end``
lines the other way around, RP6ASM stops with these errors:

.. code-block:: text

   board.asm:5:10: error: '.end for row in range(30)' does not match '.for column in range(40)' on line 3
   board.asm:6:10: error: '.end for column' does not match '.for row in range(30)' on line 2

Every directive that has an ``.end`` can be closed this way, as in ``.end
if``, ``.end macro add``, ``.end in ZEROPAGE``, and ``.end xram``.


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
used many times. This one keeps a variable from going over a limit:

.. code-block:: rp6asm

   .macro limit value, most        ; value = min(value, most)
           lda value
           cmp #most
           bcc done
           lda #most
           sta value
   done:
   .end

           limit speed, 8
           limit lives, 9

A parameter in braces puts what was given for it into the line, as an
instruction or as part of a name:

.. code-block:: rp6asm

   .macro both op, name            ; the same for two bytes
           {op} {name}
           {op} {name}+1
   .end

   .macro variable name, count
   .in ZEROPAGE
   {name}: .bss count
   .end
   {name}_size = count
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

Every source that uses these names can now include ``screen.inc``. RP6ASM
assembles the file the first time and skips it after that. ``rp6asm.inc`` has
a ``.once`` too.

A file can have a ``.segment`` of its own. The lines after the ``.include``
go on in the segment that the lines before it were in.


Namespaces
==========

Two labels can't have the same name, even in two segments. A **namespace**
keeps the names in one part of a program apart from the others. Here, the
player and the enemies both have a ``move``:

.. code-block:: rp6asm

   .namespace player
   move:   inc column
           rts
   column: .byte 0
   .end

   .namespace enemies
   move:   dec column
           rts
   column: .byte 39
   .end

           jsr player.move
           jsr enemies.move

Inside the namespace, its names are used as they are. Outside, the name of the
namespace and a dot go before them. A namespace is only about the names of
labels and constants. The ``.segment`` still says where the lines go, and a
segment, a region, or an overlay between ``.namespace`` and its ``.end`` keeps
its name.

A ``.namespace`` with a name that was used before adds to that namespace, so
one namespace can be in several files.


Private Names
-------------

Some names are for the rest of the program to use, and others are only for the
subroutines beside them. ``public=`` lists the ones for the rest of the
program. All the others are **private**, and using one from outside is an
error:

.. code-block:: rp6asm

   .namespace sound, public=(play, stop)
   play:   lda #15
           bra store
   stop:   lda #0
   store:  sta volume
           rts
   volume: .byte 0
   .end

           jsr sound.play

``volume`` is private, so only the lines of ``sound`` can use it. These lines
belong to ``sound`` too, wherever they are in the source:

.. code-block:: rp6asm

   .namespace sound
   mute:   stz volume
           rts
   .end

``mute`` itself is private, because ``public=`` doesn't list it.

Without ``public=``, the rest of the program can use all the names, and with
``public=()`` it can use none. ``unsafe(sound.volume)`` uses a private name
anyway.

``public=`` can also go after the name of a `segment <Segments_>`_ or an
`overlay <Overlays_>`_. The labels that it doesn't list are then private to the
segment or the overlay.


Names of the Picocomputer
=========================

``rp6asm.inc`` has names for what a program finds in a Picocomputer. Include
it at the top of a source:

.. code-block:: rp6asm

   .include "rp6asm.inc"

These are its names:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Names
     - What they are
   * - ``RIA_ADDR0``, ``RIA_RW0``, ...
     - The :ref:`registers of the RIA <ria-registers>`.
   * - ``open_file``, ``read_xram``, ...
     - The :doc:`API calls <api>`, as `API Calls`_ describes.
   * - ``STDIN``, ``STDOUT``, ``STDERR``
     - The file descriptors 0, 1, and 2, which are open when a program starts.
   * - ``ENOENT``, ...
     - The numbers of :ref:`errno <api-errno>`.
   * - ``RIA_ATTR_PHI2_KHZ``, ...
     - The :ref:`attributes of the RIA <api-ria-attributes>`.
   * - ``VIA_PB``, ``VIA_T1CL``, ...
     - The registers of the 6522 VIA.
   * - ``IRQ_VECTOR``, ...
     - The `vectors <Interrupts and Vectors_>`_ of the 6502.
   * - ``xreg``
     - The macro that sets up a device, as `Extended Registers`_ describes.


.. _rp6asm-api-calls:

API Calls
=========

An **API call** is a request that a program makes to the RIA, for everything
outside its own memory: files, the time, other programs. ``rp6asm.inc`` has a
macro for every API call, which is written like an instruction. This program
prints the date and the time, such as "Tuesday, December 29, 2026, 15:07:20":

.. code-block:: rp6asm
   :caption: date.asm

   .include "rp6asm.inc"

   reset:  time
           localtime
           strftime "%A, %B %d, %Y, %H:%M:%S%n"
           write_xstack #STDOUT
           ria_exit #0

Each line after ``reset`` makes an :doc:`API call <api>`. ``time`` returns the
seconds since 1970, ``localtime`` turns them into a date and a time,
``strftime`` turns those into text, and ``write_xstack`` writes the text to the
console. Each call leaves its data on the :ref:`XSTACK <api-call>`, a stack of
512 bytes in the RIA, and the next call takes it from there.

The :doc:`api` page declares each macro on a line marked ``ASM``, with its
arguments and what it returns. For ``open_file``, that is:

.. code-block:: text

   ASM open_file path: string, oflag: uint8 → return: int8

A program writes the arguments after the macro, in that order, with commas
between them. This program reads the last 10 bytes of a file into ``scores``:

.. code-block:: rp6asm
   :caption: scores.asm

   .include "rp6asm.inc"

   .segment VARIABLES, type=bss
   fd:     .bss 1
   scores: .bss 10

   .segment CODE
   reset:  open_file "scores.dat", #O_RDONLY
           bmi failed
           sta fd
           f_lseek #-10, #SEEK_END, fd
           read_xstack #10, fd
           xstack_pop scores
           close_file fd
           ria_exit #0

   failed: ria_exit #1

An argument is written in one of these ways:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Written as
     - What the call gets
   * - ``#10``
     - The number 10.
   * - ``fd``
     - The variable at ``fd``. It has the size that the declaration gives, so
       for ``offset`` of ``f_lseek``, which is an ``int32``, it is 4 bytes.
   * - ``uint8(count)``
     - A variable of another size, here an unsigned byte. The sizes are
       ``int8``, ``int16``, ``int24``, ``int32``, and ``int64``, and the same
       with a ``u`` in front for numbers that are never negative.
   * - ``a``, ``ax``
     - What is in A, or in A and X. Only the last value of a call can be
       written this way.
   * - ``"scores.dat"``
     - This string.
   * - ``name``
     - For a ``string``: the text at ``name``, which ends with a 0.
   * - ``(pointer)``
     - For a ``string``: the text at the address stored at ``pointer``.

A string has at most 255 characters. ``ria_exec`` takes the path of a ROM, and
then the arguments for it: ``ria_exec "basic.rp6502", "-d4", "trek.bas"``.

The return value is in A, and in A and X when it has 16 bits. A call that fails
returns -1. X is then $FF, even when the value has 8 bits, and ``bmi`` right
after the call branches. A call that returns an ``int32`` has its high
half in RIA_SREG, so there write ``bit RIA_SREG+1`` before the ``bmi``.

Constants such as ``O_RDONLY`` and ``SEEK_END`` belong to a call. In the
arguments of that call, they are written as they are. Elsewhere, the name of
the call goes in front, as in ``lda #open_file.O_RDONLY``. ``open_file.op`` is
the operation ID, for a program that makes a call by itself, as :ref:`Making
an API Call <api-call>` describes.


Data on the XSTACK
------------------

Some values travel on the XSTACK: data whose type is ``push``, a structure
such as ``tm``, and a time in seconds, which has 64 bits. Written in the call,
such a value is pushed by the call:

.. list-table::
   :widths: 20 40 40
   :header-rows: 1

   * - Type
     - Written as
     - Example
   * - ``push``
     - A text or a list.
     - ``write_xstack "Game over\r\n", #STDOUT``
   * - ``tm``
     - The label of the structure.
     - ``mktime when``
   * - ``int64``
     - The label of the 8 bytes.
     - ``localtime seconds``

Left out, the value is taken to be on the XSTACK already, where the call
before left it or where ``xstack_push`` put it. Only the first values of a
call can be left out. In ``date.asm``, ``localtime``, ``strftime``, and
``write_xstack`` each leave out their first value and take what the call
before returned.

What a call returns with ``pop`` is on the XSTACK afterward. These move the
data:

.. list-table::
   :widths: 38 62
   :header-rows: 1

   * - Macro
     - What it does
   * - ``xstack_push buffer, #100``
     - Copies 100 bytes from ``buffer`` to the XSTACK. The XSTACK holds 512.
   * - ``xstack_push "Hello"``
     - Puts the bytes of a text on the XSTACK.
   * - ``xstack_pop buffer, #100``
     - Copies 100 bytes from the XSTACK to ``buffer``.
   * - ``xstack_drop``
     - Empties the XSTACK.

Without the number, ``xstack_push`` and ``xstack_pop`` copy as many bytes as A
and X say. That is what ``read_xstack`` returns, so ``xstack_pop scores`` above
copies all that was read.

``rp6asm.inc`` has the structures that calls return: ``f_stat_t``, which is a
:ref:`directory entry <api-directory-entries>`, and ``tm``, which is a date and
a time. This gets the size of a file:

.. code-block:: rp6asm

           f_stat "scores.dat"
           bmi failed
           xstack_pop entry, #f_stat_t.size
           lda entry.fsize

   .segment BUFFERS, type=bss
   entry:  .bss f_stat_t


The RP6ASM Segment
------------------

The API calls add a segment named ``RP6ASM`` to the program, which shows in
the table of ``-m``. It holds the strings of the calls, the text and the files
that ``.word`` stores, and the routines that the macros use, about 200 bytes
when a program uses all of them. It goes in memory after the other segments.
`The RP6ASM Segment and Overlays`_ shows how a program puts it elsewhere.


Why a Call Failed
-----------------

After a call that failed, RIA_ERRNO holds the errno, a number that says why. A
program that reads it does this first, once:

.. code-block:: rp6asm

           ria_attr_set #2, #RIA_ATTR_ERRNO_OPT

The 2 selects the numbers that ``rp6asm.inc`` has names for, such as
``ENOENT``. Until then, RIA_ERRNO is $FFFF after every call that fails.
:ref:`Errno Translations <api-errno>` lists the names and what they mean.

.. code-block:: rp6asm

           open_file "scores.dat", #O_RDONLY
           bpl opened
           lda RIA_ERRNO
           cmp #ENOENT             ; there is no such file
           beq new_game


Extended RAM
============

Extended RAM (XRAM) is 64 KB of memory outside the address space of the 6502.
The VGA system reads pictures and sprites from it, and the RIA writes the state
of the keyboard to it. The lines between ``.xram`` and its ``.end`` go in
extended RAM. This program shows a picture:

.. code-block:: rp6asm
   :caption: picture.asm

   .include "rp6asm.inc"

   .xram
   picture:
           .byte file("picture.bin")   ; 320 by 240 pixels, 16 colors
           .align 2
   config: .byte 0, 0                  ; doesn't repeat across or down
   left:   .word 0                     ; its place on the canvas
   top:    .word 0
           .word 320, 240              ; its size
           .word picture, $FFFF        ; its pixels, the built-in palette
   .end

   reset:  xreg 1, 0, 0, 1                 ; the 320x240 canvas
           xreg 1, 0, 1, 3, 2, config, 0   ; mode 3 with 16 colors, plane 0
   wait:   bra wait

The bytes are in the ROM, and are loaded into extended RAM before the program
starts. ``picture`` and ``config`` are addresses in extended RAM. The first
``.xram`` of a program begins at $0000, so that is the address of ``picture``.
:ref:`Mode 3 <vga-mode-3>` describes the values after ``config``. The first of
them must be at an even address, so ``.align 2`` comes before it.
``picture.bin`` is 38,400 bytes, half a byte for each pixel, with no header.

Instructions such as ``lda`` can't reach extended RAM, so ``lda left`` is an
error. A program goes through the :ref:`XRAM portals <ria-xram-portals>`,
which are registers of the RIA. Write an address to RIA_ADDR0, and RIA_RW0 is
the byte at that address. RIA_STEP0 is added to the address after each byte.
This moves the picture 20 pixels to the right:

.. code-block:: rp6asm

           lda #<left
           sta RIA_ADDR0
           lda #>left
           sta RIA_ADDR0+1
           lda #1
           sta RIA_STEP0
           lda #<20
           sta RIA_RW0
           lda #>20
           sta RIA_RW0


Segments in Extended RAM
------------------------

Between ``.xram`` and its ``.end``, the language is the same as outside. A
``.segment`` or a ``.region`` that is defined there is in extended RAM, and
takes the same options as one in RAM. The lines of ``picture.asm`` have no
``.segment``, so they are in a segment without a name at $0000, which RP6ASM
names ``org_0000``.

The keyboard needs 32 bytes, one bit for each key, and the RIA fills them in.
Nothing is loaded there, so they go in a segment with ``type=bss``:

.. code-block:: rp6asm

   .struct keyboard_t
   keys:   .res 32
   .end

   .xram
   .segment KEYBOARD, type=bss
   keyboard: .bss keyboard_t
   .end

           xreg 0, 0, 0, keyboard

A segment that isn't ``type=bss`` is in the ROM, and is loaded before the
program starts. ``at=`` gives a segment its address. A segment without an
address goes in the first free space of extended RAM, from $0000 on:

.. code-block:: rp6asm

   .xram
   .segment SPRITES, at=$8000, type=bss
   sprites: .bss 2048
   .end

Only the line that defines a segment has to be inside ``.xram``. Afterward,
its name is enough anywhere in the program. Here, the tiles are next to the
code that draws them, and they go in extended RAM:

.. code-block:: rp6asm

   .xram
   .segment TILES
   .end

   draw:   rts
   .in TILES
   tiles:  .byte file("tiles.bin")
   .end

An instruction in a segment of extended RAM is an error, because the 6502
can't run it there.

A program can have ``.xram`` many times, in any of its files. The lines
without a ``.segment`` go after those of the ``.xram`` before. ``.org``
between ``.xram`` and its ``.end`` begins a segment without a name at an
address in extended RAM.

In C, the file ``xram.h`` is the :ref:`XRAM memory map <sdk-xram-memory-map>`,
and ``CMakeLists.txt`` lists the files to load. In assembly, ``.xram`` does
both. This is how the parts of a C program are written in RP6ASM:

.. list-table::
   :widths: 50 50
   :header-rows: 1

   * - C and CMake
     - RP6ASM
   * - ``keyboard_t keyboard;`` in ``xram_layout_t``
     - ``keyboard: .bss keyboard_t`` in a segment with ``type=bss``
   * - ``offsetof(xram_layout_t, keyboard)``
     - ``keyboard``
   * - ``rp6502_asset(hello XRAM(XRAM_LOGO) logo.bin)``
     - ``logo: .byte file("logo.bin")``


Extended Registers
------------------

A program sets up a device, such as the keyboard or a video mode, through
extended registers. The macro ``xreg`` sets them. Its first three values say
which register to begin with: the device, the channel, and the index, as in
the C function :ref:`xreg() <api-xreg>`. The values after them go to that
register and to the ones that follow it:

.. code-block:: rp6asm

           xreg 0, 0, 0, keyboard  ; the keyboard, at its label in extended RAM

``xreg`` changes A and X, and keeps Y. Afterward, A and X are 0, or $FF if the
device refused a value.

The :doc:`ria` and :doc:`vga` pages list the registers of each device. The
RP6ASM tab of a code block there has a macro for the device to copy, so that a
program has a name in place of the three numbers. This is the macro for
:ref:`mode 3 <vga-mode-3>`, the bitmap, and the line that ``picture.asm``
would have with it:

.. code-block:: rp6asm

   .macro xreg_vga_mode3 *settings
           xreg 1, 0, 1, 3, *settings
   .end

           xreg_vga_mode3 2, config, 0


Assets
======

An **asset** is a file in the ROM. A program opens it while it runs, so a ROM
can hold more than fits in memory. This adds the help text of the program and a
map for its second level:

.. code-block:: rp6asm

   .asset "help", file("help.txt")
   .asset "level2", file("level2.bin")

The first value is the name of the asset, and the values after it are what is
in it, such as files, numbers, and text. The asset named ``help`` is the
:ref:`help text of the ROM <sdk-assets>`.

A number in an asset is one byte. ``word()`` makes two bytes from a number, low
byte first. Here, they are the width and the height of a map, before its tiles:

.. code-block:: rp6asm

   .asset "level3", word(40), word(30), file("level3.bin")

A program opens the asset ``level2`` as ``ROM:level2``. This program reads the
map, 40 by 30 bytes, into extended RAM. Any file of 1200 bytes will do for
``level2.bin``:

.. code-block:: rp6asm
   :caption: map.asm

   .include "rp6asm.inc"

   .asset "level2", file("level2.bin")

   .segment ZEROPAGE, at=$00, type=bss
   fd:     .bss 1

   TILES = 40 * 30

   .xram
   .segment MAP, type=bss
   tiles:  .bss TILES
   .end

   .segment CODE
   reset:  jsr load
           ria_exit #0

   load:   open_file "ROM:level2", #O_RDONLY
           sta fd                  ; the file descriptor
           read_xram #tiles, #TILES, fd
           close_file fd
           rts


Libraries
=========

A **library** is a file of subroutines that many programs include. A program
rarely uses all of them. ``.optional`` leaves out the ones that it doesn't use:

.. code-block:: rp6asm
   :caption: text.asm

   .once
   .include "rp6asm.inc"

   .optional
   hex_digit:                      ; the digit for the low 4 bits of A
           and #$0F
           tax
           lda digits,x
           rts
   digits: .byte "0123456789ABCDEF"
   .end

   .optional
   print_hex:                      ; prints A as two hexadecimal digits
           pha
   .for i in range(4)
           lsr a
   .end
           jsr hex_digit
           sta pair
           pla
           jsr hex_digit
           sta pair+1
           xstack_push pair, #2
           write_xstack #STDOUT
           rts
   pair:   .res 2
   .end

   .optional
   new_line:                       ; begins a new line
           write_xstack "\r\n", #STDOUT
           rts
   .end

This program uses the library:

.. code-block:: rp6asm
   :caption: hex.asm

   .include "rp6asm.inc"

   reset:  lda #$C0
           jsr print_hex
           ria_exit #0

   .include "text.asm"

The lines from ``.optional`` to its ``.end`` go in the program only when
something in the program uses a name that they define. The program uses
``print_hex``, and ``print_hex`` uses ``hex_digit``, so both go in. Nothing
uses ``new_line``, so it is left out. Give each subroutine an ``.optional`` of
its own. Data that nothing else uses, such as ``digits``, belongs with its
subroutine.

The subroutines go in the segment that the ``.include`` is in. With ``.in``, a
library names the segment for its subroutines, and it doesn't matter where the
program includes it:

.. code-block:: rp6asm

   .optional
   .in TEXT
   new_line:
           write_xstack "\r\n", #STDOUT
           rts
   .end
   .end

A program that includes this library must have a ``.segment`` line for
``TEXT``, which says where the library goes.


Defaults
--------

A **weak** definition is one that the program can replace. In a library, it is
a default:

.. code-block:: rp6asm
   :caption: menu.asm

   .weak
   MENU_COLOR = 14
   .end

``MENU_COLOR`` is 14, unless the program that includes ``menu.asm`` has a line
such as ``MENU_COLOR = 10``. Then it is 10 in the library too. The option
``-D`` replaces it as well. With this in the source of a game, ``-D PLAYERS=2``
makes a game for two:

.. code-block:: rp6asm

   .weak
   PLAYERS = 1
   .end

A constant that is not weak has one value, and giving it another with ``-D`` is
an error.

A subroutine can be weak too. When the program has a label of the same name,
all the lines from ``.weak`` to its ``.end`` are left out.


Regions
=======

A **region** is an area of memory that has a name. ``.region`` says where it is
and which segments go in it, one after the other. At the top of the source, it
is a map of the memory of the program:

.. code-block:: rp6asm
   :caption: regions.asm

   .region main, at=$0200, max=$8000, holds=(CODE, TABLES, BUFFERS)

   .segment ZEROPAGE, at=$00, type=bss
   number: .bss 1

   .segment BUFFERS, type=bss
   screen: .bss 1200

   .segment TABLES
   squares: .byte 0, 1, 4, 9, 16, 25

   .segment CODE
   reset:  lda #5
           sta number
           ldx number
           lda squares,x
           sta screen
   wait:   bra wait

The order in ``holds=`` is the order in memory, wherever the segments are in
the source. ``-m`` shows the result:

.. code-block:: text

   $0200-$06C3    1220   31036  main, a region
   $0200-$020D      14            CODE
   $020E-$0213       6            TABLES
   $0214-$06C3    1200            BUFFERS, bss

The column ``left`` shows that ``main`` can grow by 31036 bytes before it
reaches $8000. The segments need no address of their own, and when one of them
grows, the ones after it move.

``.region`` begins no segment. Instructions that follow it without a
``.segment`` are not in the region.

A segment can also name its region. Without ``holds=``, the segments are in the
order in which they first appear in the source:

.. code-block:: rp6asm

   .region main, at=$0200, max=$8000

   .segment CODE, in=main
   .segment TABLES, in=main
   .segment BUFFERS, in=main, type=bss

These are the options of a region:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it does
   * - ``at=$0200``
     - The region begins at this address.
   * - ``after=CODE``
     - The region begins where ``CODE`` ends.
   * - ``end=$FF00``
     - The region ends just before this address. RP6ASM works out where it
       begins.
   * - ``in=data``
     - The region is inside the region ``data``. See `A Region in a Region`_.
   * - ``align=256``
     - The address where the region begins is rounded up to a multiple of
       this number. With ``end=``, the address where it ends is rounded down.
   * - ``min=``
     - The lowest address where the region can begin. It is for a region with
       ``end=``, which begins at a lower address when its segments get longer.
   * - ``max=``
     - The address that the region must end before.
   * - ``size=``
     - The size of the region, in bytes. It has this size even when its
       segments need less, and it is an error when they need more.
   * - ``holds=``
     - All the segments in the region, in order. For one segment, the
       parentheses can be left out.

A region needs ``at=``, ``after=``, ``end=``, or ``in=``. With both ``at=``
and ``end=``, it reaches from the first address to the second. Otherwise, a
region without ``size=`` is as large as what is in it, rounded up to a
multiple of its ``align=`` when it has one. `Addresses and Sizes`_ lists the
numbers that a program can get from a region, such as ``main.size``.

With ``end=``, the last segment of the region ends just before the address,
and the others are before it. This driver is at the end of RAM, however large
it is:

.. code-block:: rp6asm

   .region driver, end=$FF00, holds=(JUMPS, ROUTINES, STATE)

   .segment JUMPS
           jmp play
   .segment ROUTINES
   play:   inc playing
           rts
   .segment STATE, type=bss
   playing: .bss 1


A Region in a Region
--------------------

``in=`` puts a region inside another region, so that a part of it has a name
and a place of its own:

.. code-block:: rp6asm

   .region data, at=$8000, end=$9000
   .region tables, in=data, holds=(SINE, COLORS)
   .region buffers, in=data, end=data.end, holds=(LINE, SOUND)

``tables`` has no address of its own, so it begins where ``data`` begins.
``buffers`` ends where ``data`` ends. ``at=``, ``after=``, ``end=``, and
``align=`` place an inner region as they place any other. It is an error when
an inner region is not inside the outer one, or when two of them overlap.
``-m`` shows the inner regions below the outer one:

.. code-block:: text

   $8000-$8FFF    4096    3504  data, a region
   $8000-$8103     260    3244    tables, a region
   $8000-$80FF     256              SINE
   $8100-$8103       4              COLORS
   $8DB0-$8FFF     592    3244    buffers, a region
   $8DB0-$8DFF      80              LINE, bss
   $8E00-$8FFF     512              SOUND, bss


.. _rp6asm-overlays:

Overlays
========

The code of a game can be larger than the memory for it. **Overlays** are parts
of a program that use the same memory at different times. A game needs the code
of only one level at a time, so its levels can be overlays:

.. code-block:: rp6asm
   :caption: levels.asm

   .include "rp6asm.inc"

   .region level, at=$4000, size=$0400

   .overlay castle, in=level
   .segment ROOM
   run:    stz doors
           write_xstack "The castle\r\n", #STDOUT
           rts
   .segment THINGS, type=bss
   doors:  .bss 1
   .end

   .overlay cave, in=level
   .segment ROOM
   run:    write_xstack "The cave\r\n", #STDOUT
           rts
   .end

The lines from ``.overlay`` to its ``.end`` are the overlay. Its segments and
its labels are its own, so the castle and the cave both have a segment ``ROOM``
and a label ``run``. The segments of an overlay go in memory in the order in
which they first appear, and those with ``type=bss`` are all first or all last.
Bytes or labels before the first ``.segment`` of an overlay are an error.

``in=`` is the region where the overlay runs. Both overlays begin at the first
address of the region, because only one of them is there at a time. They take
turns. Without ``size=``, the region is as large as its largest overlay.

Inside an overlay, its labels are used as they are. Outside, the name of the
overlay and a dot go before them: ``castle.run`` and ``cave.run``. A name that
the overlay doesn't have is looked for outside it, so an overlay can use the
labels of the rest of the program.

An overlay is not in memory when the program starts. The program copies it to
the region before it uses a label in it. ``castle.run`` and ``cave.run`` are
both $4000, so while the cave is in memory, ``jsr castle.run`` runs the code of
the cave. `Overlays in Memory at the Start`_ describes an overlay that the ROM
loads, before the program starts.

The bytes of an overlay are kept somewhere else until the program copies them,
and the source has to say where. After ``.byte`` or in an ``.asset``, the name
of an overlay stands for its bytes. `Overlays in Extended RAM`_ and `Overlays
in Files`_ show both.

Segments with ``type=bss`` have no bytes to copy. After the castle is loaded,
``doors`` has an unknown value, so ``castle.run`` stores a 0 there first.


Addresses and Sizes
-------------------

These go after the name of a segment, a region, or an overlay, and are numbers
that the program can use:

.. list-table::
   :widths: 15 50 35
   :header-rows: 1

   * - Written as
     - What it is
     - What has it
   * - ``.start``
     - The first address.
     - Segments, regions, overlays
   * - ``.end``
     - The address after the last byte.
     - Segments, regions, overlays
   * - ``.size``
     - How many bytes there are from ``.start`` to ``.end``.
     - Segments, regions, overlays
   * - ``.data``
     - How many bytes the overlay has, without its segments with ``type=bss``.
     - Overlays
   * - ``.bss``
     - How many bytes the segments with ``type=bss`` take.
     - Overlays

The castle has 34 bytes of instructions and text, and one byte for ``doors``.
So ``castle.data`` is 34, ``castle.bss`` is 1, and ``castle.size`` is 35. The
size of an overlay in a region is always the sum of the other two.

The name of the overlay goes before the name of its segment, as in
``castle.ROOM.size``. A label of an overlay can't be named ``start``, ``end``,
``size``, ``data``, or ``bss``.


Overlays in Extended RAM
------------------------

The bytes of both levels can be in extended RAM, which is loaded before the
program starts. This is the rest of ``levels.asm``:

.. code-block:: rp6asm
   :caption: levels.asm, continued

   .xram
   .segment COPIES
   castle_copy: .byte castle
   cave_copy: .byte cave
   .end

   .segment CODE
   reset:  lda #<castle_copy
           ldx #>castle_copy
           ldy #castle.data
           jsr load
           jsr castle.run
           lda #<cave_copy
           ldx #>cave_copy
           ldy #cave.data
           jsr load
           jsr cave.run
           ria_exit #0

   load:   sta RIA_ADDR0           ; A and X: the address in extended RAM
           stx RIA_ADDR0+1
           lda #1
           sta RIA_STEP0
           ldx #0
   @loop:  lda RIA_RW0
           sta level.start,x
           inx
           dey                     ; Y: how many bytes
           bne @loop
           rts

The program prints:

.. code-block:: text

   The castle
   The cave

The labels in an overlay are the addresses that it has in the region, where it
runs. ``castle_copy`` is where its bytes are kept. ``load`` copies as many
bytes as Y says, up to 255, through the :ref:`XRAM portal <ria-xram-portals>`
at RIA_RW0.


Overlays in Files
-----------------

Overlays that are assets stay in the ROM until the program reads them, and
take no room in extended RAM. In ``levels.asm``, these lines take the place of
the ones from ``.xram`` on:

.. code-block:: rp6asm

   .asset "castle", castle
   .asset "cave", cave

   .segment CODE
   reset:  open_file "ROM:castle", #O_RDONLY
           jsr load
           jsr castle.run
           open_file "ROM:cave", #O_RDONLY
           jsr load
           jsr cave.run
           ria_exit #0

   load:   sta fd                  ; the file descriptor
           read_xstack #max(castle.data, cave.data), fd
           xstack_pop level.start
           close_file fd
           rts

   fd:     .res 1

``read_xstack`` reads the asset to the XSTACK, and ``xstack_pop`` copies what
was read to the region. ``max()`` gives the size of the larger level. The
XSTACK holds 512 bytes, so this is for overlays up to that size.


Data Overlays
-------------

Overlays can take turns in extended RAM too, such as the sprites of each level.
A ``.region`` between ``.xram`` and its ``.end`` is a region of extended RAM,
and overlays go in it with ``in=``:

.. code-block:: rp6asm

   .xram
   .region sprites, at=$C000, size=$0400
   .end

   .overlay people, in=sprites
   .segment IMAGES
   king:   .byte file("king.bin")      ; 512 bytes
   guard:  .byte file("guard.bin")     ; 512 bytes
   .end

   .overlay animals, in=sprites
   .segment IMAGES
   bat:    .byte file("bat.bin")       ; 512 bytes
   .end

   .asset "people", people
   .asset "animals", animals

``read_xram`` reads an asset straight into extended RAM. These lines load the
sprites of the castle. ``people.king`` and ``people.guard`` are then the
addresses of the two images:

.. code-block:: rp6asm

           open_file "ROM:people", #O_RDONLY
           sta fd
           read_xram #sprites.start, #sprites.size, fd
           close_file fd

Such an overlay holds data only, because the 6502 can't run instructions in
extended RAM. ``-m`` shows the region in the table of extended RAM:

.. code-block:: text

   XRAM          bytes    left
   $0000-$BFFF   49152          (free)
   $C000-$C3FF    1024       0  sprites, a region
   $C000-$C3FF    1024       0    people, an overlay, data 1024 + bss 0, in the asset "people"
   $C000-$C3FF    1024              IMAGES
   $C000-$C1FF     512     512    animals, an overlay, data 512 + bss 0, in the asset "animals"
   $C000-$C1FF     512              IMAGES
   $C400-$FFFF   15360          (free)


More Lines for an Overlay
-------------------------

An ``.overlay`` with a name that was used before adds to that overlay. This
way, the lines that place the overlays can be together at the top of the
source, and the code of an overlay can be in a file of its own. The options
are on one of the ``.overlay`` lines only. The lines begin with a ``.segment``
every time:

.. code-block:: rp6asm

   .overlay castle
   .segment ROOM
   unlock: inc doors
           inc keys
           rts

   .in ZEROPAGE
   keys:   .bss 1                  ; stays when the cave is loaded
   .end
   .end

An overlay can't have a segment with the name of a segment outside it.
``.in`` reaches the segment outside, here the ``ZEROPAGE`` of the program.
``keys`` is in zero page, which no overlay replaces. Its name still belongs
to the overlay, so it is ``castle.keys`` outside.

Outside the overlay, ``.in castle.ROOM`` adds lines to its segment ``ROOM``.
A label on those lines belongs to where it is written, so this one is
``motto`` and not ``castle.motto``:

.. code-block:: rp6asm

   .in castle.ROOM
   motto:  .byte "Hold the gate", 0
   .end

After the ``.end`` of an overlay, the lines go where they went before the
``.overlay``. An ``.org`` between ``.overlay`` and its ``.end`` is an error.


Placing an Overlay
------------------

These are the options of an overlay:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it does
   * - ``in=level``
     - The region where the overlay runs. `Overlays in an Overlay`_ describes
       an overlay without it.
   * - ``at=$4100``
     - The overlay begins at this address in the region. Without ``at=``,
       ``after=``, and ``end=``, it begins at the first address of the
       region.
   * - ``after=castle``
     - The overlay begins where ``castle`` ends, which is a segment or an
       overlay of the region.
   * - ``end=level.end``
     - The overlay ends just before this address.
   * - ``align=256``
     - The address where the overlay begins is rounded up to a multiple of
       this number. With ``end=``, the address where it ends is rounded down.
   * - ``min=``, ``max=``, ``size=``
     - The limits of the overlay, as for a segment in `Placing a Segment`_.
   * - ``public=``
     - The labels that the rest of the program can use. See `Private Names`_.
   * - ``loaded=``, ``is=``
     - The byte that says whether the overlay is in memory. See `The
       Sentinel`_.
   * - ``type=rom``
     - The overlay is in memory when the program starts. See `Overlays in
       Memory at the Start`_.
   * - ``with=``
     - What the overlay comes with. See `Overlays That Come with Another`_.

Overlays of a region that begin at the same address take turns. So do
overlays with ``end=`` that end at the same address. Overlays that don't
overlap can be in memory at the same time. An overlay that overlaps another
in any other way, or a segment of the region, is an error. With ``at=$4008``
for the cave, that is:

.. code-block:: text

   levels.asm:14:1: error: overlay 'cave' overlaps overlay 'castle' by 27 bytes at $4008

A region can hold segments, overlays, and regions together. With these lines
in ``levels.asm``, the sound effects and one of two songs are in memory with
either level:

.. code-block:: rp6asm

   .region level, at=$4000, size=$0400
   .region songs, in=level, end=level.end, align=256

   .overlay march, in=songs
   .segment NOTES
           .byte file("march.bin")     ; 300 bytes
   .end

   .overlay waltz, in=songs
   .segment NOTES
           .byte file("waltz.bin")     ; 200 bytes
   .end

   .overlay effects, in=level, end=songs.start
   .segment NOTES
           .byte file("effects.bin")   ; 100 bytes
   .end

   .asset "march", march
   .asset "waltz", waltz
   .asset "effects", effects

``songs`` is at the end of ``level``. It has no size, so it is as large as the
longer song, rounded up to a multiple of 256. The effects end where ``songs``
begins, and the castle and the cave still take turns at the first address of
``level``:

.. code-block:: text

   $4000-$43FF    1024     512  level, a region
   $4000-$4022      35     377    castle, an overlay, data 34 + bss 1, in COPIES
   $4000-$4021      34              ROOM
   $4022-$4022       1              THINGS, bss
   $4000-$401E      31     381    cave, an overlay, data 31 + bss 0, in COPIES
   $4000-$401E      31              ROOM
   $419C-$41FF     100     377    effects, an overlay, data 100 + bss 0, in the asset "effects"
   $419C-$41FF     100              NOTES
   $4200-$43FF     512     212    songs, a region
   $4200-$432B     300     212      march, an overlay, data 300 + bss 0, in the asset "march"
   $4200-$432B     300                NOTES
   $4200-$42C7     200     312      waltz, an overlay, data 200 + bss 0, in the asset "waltz"
   $4200-$42C7     200                NOTES

The Sentinel
------------

The debugger shows the labels and the source lines of the overlay that is in
memory. It finds that overlay by comparing the bytes in memory with the bytes
of each overlay. A program can say which overlay is loaded instead, in a byte
that it keeps for this: the **sentinel**. ``loaded=`` names the sentinel of
an overlay:

.. code-block:: rp6asm

   .overlay castle, in=level, loaded=current, is=1

   .overlay cave, in=level, loaded=current, is=2

The castle is in memory while the byte at ``current`` is 1, and the cave while
it is 2. Without ``is=``, an overlay is in memory while its sentinel is not 0.

``loaded=`` adds no code. The program stores the values itself: 0 before it
loads an overlay, and the number of the overlay afterward. The sentinel is a
label in RAM or in extended RAM, outside the overlay. RAM has unknown values
when a program starts, so the program stores a 0 in a sentinel in RAM first.
`A Map of Memory`_ has such a program.


Overlays in Memory at the Start
-------------------------------

``type=rom`` on an overlay puts it in memory before the program starts, at the
place where it runs. The ROM loads it there, as it loads the segments that are
in no overlay. Code that runs only once can be such an overlay, and the first
level that the program loads takes its place:

.. code-block:: rp6asm

   .overlay title, in=level, type=rom
   .segment ROOM
   run:    write_xstack "The title\r\n", #STDOUT
           rts
   .end

   .segment CODE
   reset:  jsr title.run           ; it is there already

Only one of the overlays that take turns at a place can have ``type=rom``. An
overlay inside another can have it only when the outer one is in memory at the
start too. An overlay with ``type=rom`` can also be in an ``.asset``, for a
program that loads it again later.


Overlays in an Overlay
----------------------

A large part of a program can be an overlay with a memory map of its own. An
overlay without ``in=`` is in no region. Each of its segments has an address of
its own, or is in a region of the overlay. It can have regions and overlays
between its ``.overlay`` and its ``.end``. This ROM has a loader that stays in
memory, and a game that the loader reads from an asset:

.. code-block:: rp6asm
   :caption: loader.asm

   .include "rp6asm.inc"

   .segment LOADER, end=$FF00              ; always there

   .overlay game, loaded=playing
   .segment VARIABLES, at=$00, type=bss
   .region  level, at=$4000, size=$0400
   .region  main, end=LOADER.start, holds=(CODE, TABLES)

   .overlay castle, in=level
   .segment ROOM
   run:    inc lives
           rts
   .end

   .overlay cave, in=level
   .segment ROOM
   run:    dec lives
           rts
   .end

   .in VARIABLES
   lives:  .bss 1
   .end

   .segment CODE
   begin:  lda scores
           sta lives
           ria_exit lives

   .segment TABLES
   scores: .byte 3, 2, 1
   .end overlay game

   .asset "game", game
   .asset "castle", game.castle
   .asset "cave", game.cave

   .segment LOADER
   reset:  open_file "ROM:game", #O_RDONLY
           sta fd
           read_xstack #game.size, fd
           xstack_pop game.start
           close_file fd
           inc playing
           jmp game.begin

   fd:     .byte 0
   playing: .byte 0                        ; the sentinel of the game

The regions and the overlays of ``game`` are its own, as its segments and
labels are. Outside it, they are ``game.main``, ``game.castle``, and
``game.castle.run``.

After ``.byte`` or in an ``.asset``, ``game`` stands for the bytes of its own
segments, ``CODE`` and ``TABLES``. They must follow one another in memory.
``game.start`` is the address of the first of them, and ``game.size`` is how
many there are. The castle and the cave are not among them, and have assets
of their own.

The game here only copies a score to ``lives`` and ends, with the exit code
3.


Overlays That Come with Another
-------------------------------

``with=`` names a segment, a region, or an overlay, and the overlay is loaded
whenever that one is. Its bytes are kept with the bytes of what it names, so
the program does nothing more to load it.

In ``loader.asm``, the game can have start-up code that runs once. It comes
with ``main``, and something else can use its memory afterward. These lines go
in the overlay ``game``, and ``begin`` calls ``startup.run``:

.. code-block:: rp6asm

   .region  once, end=main.start, size=$0100
   .overlay startup, in=once, end=main.start, with=main
   .segment SETUP
   run:    lda scores
           sta lives
           rts
   .end

The asset ``game`` now has the bytes of ``startup`` too, and the loader reads
them with the rest. ``startup`` is inside ``game``, so ``game.data`` counts it.
When an overlay comes with one beside it, each ``.data`` counts only its own
bytes, and the asset has the sum. One read fills one run of memory, so the
bytes of ``startup`` have to be next to those of ``main``. Here,
``end=main.start`` puts them just before.


The RP6ASM Segment and Overlays
-------------------------------

`The RP6ASM Segment`_ has the routines of the API calls, which must be in
memory when a call is made. In a program with overlays, a line for the segment
puts it in a region that is always there:

.. code-block:: rp6asm

   .segment RP6ASM, in=main

The ``holds=`` of a region can name ``RP6ASM`` too, as in `A Map of Memory`_.


A Map of Memory
---------------

The first lines of this program are a map: they say what is in memory, where,
and when. The code comes after the map. The game has a forest and a tower,
and one of them is in memory at a time:

.. code-block:: rp6asm
   :caption: adventure.asm

   .include "rp6asm.inc"

   ; ---- always there
   .segment ZEROPAGE, at=$00, type=bss
   .region  main, at=$0200, max=place.start, holds=(CODE, RP6ASM)

   ; ---- the place where the player is
   .region  place, at=$4000, size=$0200
   .overlay forest, in=place, loaded=here, is=1, public=(enter)
   .segment ROOM
   .end overlay forest
   .overlay tower, in=place, loaded=here, is=2, public=(enter)
   .segment ROOM
   .end overlay tower

   .asset "forest", forest
   .asset "tower", tower

   .in ZEROPAGE
   here:   .bss 1                  ; the sentinel
   fd:     .bss 1
   .end

   .segment CODE
   reset:  stz here                ; neither is there yet
           lda #1
           jsr go
           jsr forest.enter
           lda #2
           jsr go
           jsr tower.enter
           ria_exit #0

   go:     pha                     ; A is the number of the place
           stz here                ; neither is there while one loads
           cmp #2
           beq @tower
           open_file "ROM:forest", #O_RDONLY
           bra @read
   @tower: open_file "ROM:tower", #O_RDONLY
   @read:  sta fd
           read_xstack #place.size, fd
           xstack_pop place.start
           close_file fd
           pla
           sta here
           rts

   .overlay forest
   .segment ROOM
   enter:  write_xstack "You are in a forest.\r\n", #STDOUT
           rts
   .end

   .overlay tower
   .segment ROOM
   enter:  write_xstack "You are in a tower.\r\n", #STDOUT
           rts
   .end

``go`` reads the forest or the tower from its asset to the region.
``read_xstack`` reads at most 512 bytes, which is the size of ``place``, and
``xstack_pop`` copies as many as were read. The program prints:

.. code-block:: text

   You are in a forest.
   You are in a tower.

``-m`` shows the map, with the sentinel of each overlay and the asset that
has its bytes:

.. code-block:: text

   RAM           bytes    left
   $0000-$0001       2     254  ZEROPAGE, bss
   $0002-$00FF     254          (free)
   $0100-$01FF     256          (the stack)
   $0200-$0320     289   15583  main, a region
   $0200-$0284     133            CODE
   $0285-$0320     156            RP6ASM
   $0321-$3FFF   15583          (free)
   $4000-$41FF     512     481  place, a region
   $4000-$401E      31     481    forest, an overlay, data 31 + bss 0, there while here = 1, in the asset "forest"
   $4000-$401E      31              ROOM
   $4000-$401E      31     481    tower, an overlay, data 31 + bss 0, there while here = 2, in the asset "tower"
   $4000-$401E      31              ROOM
   $4200-$FEFF   48384          (free)

In an :ref:`emulator script <emu-scripting>`, a label of an overlay is an
error while the sentinel says that the overlay is not loaded. This script
stops in the forest, and its second line fails:

.. code-block:: text

   run to forest.enter
   uint8(tower.enter)

.. code-block:: text

   adventure.txt:2: overlay 'tower' is not loaded


What Is in Memory
=================

The option ``-m`` prints a table of the memory. This is the one for the
``levels.asm`` that keeps its `Overlays`_ in extended RAM:

.. code-block:: text

   RAM           bytes    left
   $0000-$00FF     256          (free)
   $0100-$01FF     256          (the stack)
   $0200-$023A      59          CODE
   $023B-$026C      50          RP6ASM
   $026D-$3FFF   15763          (free)
   $4000-$43FF    1024     989  level, a region
   $4000-$4022      35     989    castle, an overlay, data 34 + bss 1, in COPIES
   $4000-$4021      34              ROOM
   $4022-$4022       1              THINGS, bss
   $4000-$401E      31     993    cave, an overlay, data 31 + bss 0, in COPIES
   $4000-$401E      31              ROOM
   $4400-$FEFF   47872          (free)

   XRAM          bytes    left
   $0000-$0040      65          COPIES
   $0041-$FFFF   65471          (free)

The parts of a region or an overlay are indented below it, and so are the
regions and overlays inside it. The column ``left`` shows how many bytes
something can still grow before it reaches its limit. After the name of an
overlay are its ``.data`` and ``.bss``, and where its bytes are kept. An
overlay with a `sentinel <The Sentinel_>`_ has it there too, as in ``there
while current = 1``. An overlay with ``type=rom`` has ``rom``, and one with
``with=`` has what it comes with, as in ``with CODE``.

A segment named ``org_`` and an address is one that ``.org`` began, as `Fixed
Addresses`_ describes, or all of a program that has no ``.segment``. `The
RP6ASM Segment`_ is the one that the API calls add.

The table of extended RAM has the same form. When the ROM has assets, a third
table shows the size of each one. The option ``-l`` puts the tables at the end
of the listing.


Checks and Warnings
===================

``.assert`` states something that must be true. If it isn't, RP6ASM prints the
message and doesn't write a ROM. Use it for what the code depends on but
doesn't show:

.. code-block:: rp6asm

   colors: .byte 1, 3, 7, 15
   colors_end:

   .assert size(colors, colors_end) == 4, "there must be 4 colors"

In a Python function, which `Values from Python`_ describes,
``error("message")`` does the same, and ``warning("message")`` gives a
warning.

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
carries it past a multiple of 256. The lines of a loop, such as ``.for``, are
there again for each turn.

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

A line is Python when it starts with a word of Python such as ``def``,
``import``, ``from``, ``for``, or ``if``, without a dot. Lines of Python follow
the rules of Python: indentation shows which lines belong to a function, and a
comment starts with ``#``. Define a function before the line that uses it.

Python can use the labels and constants of the program by their names. For this
reason, a variable, a function, or a module of Python can't have the name of a
label, a constant, or a macro. A module can get another name when it is
imported, as in ``import time as clock``, because ``time`` is an API call. The
parameters and variables inside a function are its own, and can have any name.

Text between ``"""`` can take several lines. The line breaks and the spaces
are part of the text, so it is most useful with a function that turns it into
something else. This one makes a byte from each row of a picture:

.. code-block:: rp6asm

   def rows(text):
       """A byte for each row, where # is a 1 and . is a 0."""
       return [int(row.replace("#", "1").replace(".", "0"), 2)
               for row in text.split()]

   ship:   .byte rows("""
               ...##...
               ..####..
               .######.
               ##.##.##
               """)

``.byte``, ``.word``, and ``.dword`` take the arrays of NumPy like lists.
NumPy and Pillow are not part of Python, so install them first. This makes the
same table of a sine wave, and puts a picture in extended RAM, with a byte for
each pixel:

.. code-block:: rp6asm

   import numpy as np
   from PIL import Image

   sine:   .byte np.rint(50 + 50 * np.sin(np.arange(256) * 2 * np.pi / 256)).astype(int)

   .xram
   photo:  .byte np.array(Image.open("photo.png").convert("P"))
   .end

``file()`` works in Python too, and gives the bytes of a file. This function
leaves out the header of a picture, the bytes before its pixels:

.. code-block:: rp6asm

   def pixels(name, header):
       """The bytes of a file after its header."""
       return file(name)[header:]

   logo:   .byte pixels("logo.bin", 16)

Assembling a source runs the Python in it, which can do anything that a program
on your computer can do. Assemble only sources that you trust.

RP6ASM can run the Python in a source more than once. Use Python in a source
to calculate and to read files, and not to write them. ``print()`` prints a
value while RP6ASM assembles, which helps to check a table.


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

   reset:  copy position, old_position, 2
           copy title, screen, 40

The first ``copy`` becomes four instructions, and the second becomes the loop.
Labels in the text are private to each use, as in a macro.

A parameter marked ``raw`` tells how its value was written. ``value.form`` is
``"#"`` for a number, ``"("`` for an address in parentheses, ``"a"`` or
``"ax"`` for the registers, and otherwise empty. ``value.value`` is the number
or the address. This function loads A with a number or from a variable:

.. code-block:: rp6asm
   :caption: load.py

   from rp6asm import asm, raw

   def load(value: raw):
       if value.form == "#":
           asm("lda #value.value")
       else:
           asm("lda value.value")

.. code-block:: rp6asm

   from load import load

   reset:  load #5
           load lives

RP6ASM looks for ``shapes.py`` in the directory of the source that imports it,
then in the directories given with ``-I``.


Building from Python
====================

A Python script can build a ROM itself. This one makes a ROM for each language:

.. code-block:: rp6asm
   :caption: build.py

   from rp6asm import Program

   def build(message, path):
       p = Program()
       p.asm("""
           .include "rp6asm.inc"
           reset:  write_xstack message, #STDOUT
                   ria_exit #0
       """)
       p.write(path)

   build("Good morning\r\n", "english.rp6502")
   build("Guten Morgen\r\n", "german.rp6502")

Keep the script in the same directory as ``rp6asm.py``, where Python finds it,
and run it with ``python3 tools/build.py``. ``Program()`` starts an empty
program, and takes the directories where ``.include`` and ``import`` look for
files. ``asm()`` adds to the program and can be called many times. ``write()``
writes the ROM and its ELF file. If the program has mistakes, ``write()``
raises ``BuildError``, which lists them.

A ROM can hold several programs. ``first.write("game.rp6502", second)`` adds
the memory and the assets of ``second`` to the ROM of ``first``. The ROM starts
``first``.


.. _rp6asm-cmake:

CMake Projects
==============

A project made from the :doc:`SDK <sdk>` template builds with CMake. It has
this page's hello world in ``src/main.asm``. Choose the preset ``rp6asm`` in
the CMake view of the Side Bar of VS Code, and press F5. VS Code assembles the
program and debugs it in the :doc:`emu`.

This listing is the RP6ASM branch of the project's ``CMakeLists.txt``, without
the ``if()``:

.. code-block:: cmake
   :caption: CMakeLists.txt

   cmake_minimum_required(VERSION 3.28)

   include(${CMAKE_CURRENT_LIST_DIR}/tools/rp6502.cmake)

   project(MY-RP6502-PROJECT RP6ASM)
   add_executable(hello)
   rp6502_asm(hello src/main.asm)
   rp6502_asset(hello help src/help.txt)
   rp6502_executable(hello)
   rp6502_test(NAME excitement COMMAND src/main.asm)
   rp6502_web(hello)

- ``project()`` names the project and its language, ``RP6ASM``.
- ``add_executable(hello)`` creates the program, a CMake target named
  ``hello``.
- ``rp6502_asm()`` assembles ``src/main.asm`` and adds it to the ROM. Values
  after the source replace its weak constants, as `Defaults`_ describes:
  ``rp6502_asm(hello src/main.asm PLAYERS=2)``.
- ``rp6502_asset()`` adds the help text of the ROM.
- ``rp6502_executable()`` packages the program into ``hello.rp6502``.
- ``rp6502_test()`` runs the `tests <Testing_>`_ at the end of ``main.asm``.
- ``rp6502_web()`` packages the ROM into a web player.

The preset sets the CMake variable ``RP6ASM``, which tells the tools that
RP6ASM builds the project, in place of a compiler. It is also what the ``if()``
in ``CMakeLists.txt`` tests. From the command line, these build the project and
run its tests:

.. code-block:: text

   cmake --preset rp6asm
   cmake --build build/rp6asm
   ctest --test-dir build/rp6asm

The ROM is then ``build/rp6asm/hello/hello.rp6502``, and the listing is in
``build/rp6asm/hello/asm``. The :doc:`sdk` page describes the rest of a
project, such as assets, web players, and running on an RP6502-PICO.


.. _rp6asm-testing:

Testing
=======

The tests of a program can be at the end of its source. A test is a Python
function whose name starts with ``test_``. It gets ``emu``, an emulator that
runs the program:

.. code-block:: rp6asm
   :caption: score.asm

   .include "rp6asm.inc"

   reset:  stz score
   main:   inc score
           bra main

   double: asl
           rts

   score:  .res 1

   def test_double(emu):
       emu("""
           run to main
           call double 21
           expect status.a == 42
       """)

   def test_counts(emu):
       emu("run to main")
       assert emu("uint8(score)") == 0
       emu("run 1")
       assert emu("uint8(score)") != 0

The lines between the ``"""`` are an :ref:`emulator script <emu-scripting>`.
The rest is Python, and :ref:`Testing <sdk-testing>` on the SDK page lists what
``emu`` can do. This runs both tests, or only the first:

.. code-block:: text

   python3 tools/rp6asm.py score.asm --test
   python3 tools/rp6asm.py score.asm --test double

The environment variable ``RP6502_EMU`` must have the path of the emulator.
`CMake Projects`_ shows how CMake runs the tests, without the variable.

When every test passes, nothing is printed. A test that fails prints the line,
what was expected, what it was, and the state of the machine. With ``== 1`` in
place of ``== 0`` in ``test_counts``, that is:

.. code-block:: text

   score.asm:21: error: expected emu("uint8(score)") == 1, got 0 == 1
   PC=$0203 A=$00 X=$00 Y=$00 SP=$FD P=$06 OP=$00 BUSY=$00 RESB=1 SEED=...

A test with the parameter ``rom`` gets the path of the ROM in place of an
emulator, and starts the emulator itself with arguments for the program:

.. code-block:: rp6asm

   from rp6502 import Emu

   def test_level2(rom):
       with Emu(rom, "--", "level2") as emu:
           emu('wait "Level 2"')

Each test starts the program again. The program runs in a temporary directory,
which is deleted afterward. A file that the program or the test writes is kept
only when it is given a full path. ``file("data.bin")`` in a test still reads
the file beside the source.


Debugging
=========

In a `CMake project <CMake Projects_>`_, F5 in VS Code assembles the program
and starts it in the :doc:`emu`, which debugs it by its source.
:ref:`Debugging <emu-debugging>` on the emulator page describes the debugger.
For an RP6ASM program:

- A breakpoint goes on a line that has an instruction. The instructions of a
  macro belong to the line that uses the macro, so a step runs the whole macro.
- Step Into follows a ``jsr`` into its subroutine, and the Call Stack shows
  the way back.
- The Variables view has the registers of the 6502, and under Globals every
  label that has data. The data shows in the form that the source gives it:
  bytes for ``.byte``, 16-bit numbers for ``.word``, a number for a ``.res``
  or a ``.bss`` of 1, 2, or 4 bytes, and the fields of a struct.
- In a watch and in the condition of a breakpoint, a label is the value at its
  address, as in ``lives == 0``.
- A breakpoint can be set in an `overlay <Overlays_>`_ before the program
  loads it.
- :ref:`The Debug Console <emu-debug-console>` reads and changes the machine
  while the program runs, with lines such as ``uint8(lives) = 99`` and
  ``run to draw_score``.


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
     - Defines a constant, or replaces a weak one, as `Defaults`_ describes.
       Without ``=value``, it is 1. In a shell such as bash or PowerShell, put
       single quotes around a value with a ``$``, as in ``-D 'SPEED=$41'``.
       Otherwise the shell changes the value.
   * - ``-I DIRECTORY``
     - Adds a directory where ``.include`` and ``import`` look for files. It
       can be given more than once.
   * - ``-l``
     - Also writes a listing, ``hello.lst``: the source, with the address, the
       bytes, and the cycles of each line, and then a table of the memory.
       `Counting Cycles`_ shows one.
   * - ``-m``
     - Prints a table of the memory, which `What Is in Memory`_ describes.
   * - ``--depfile FILE``
     - Also writes a list of the files that the program is made from. Make and
       Ninja read it to know when to assemble the program again.
   * - ``--test [NAME]``
     - Runs the tests of the source, or only ``test_NAME``. It writes no ROM.
       :ref:`Options of the emulator <emu-arguments>`, such as ``--memseed 7``,
       can follow. See `Testing`_.
   * - ``-h``
     - Lists the options.


Reserved Names
==============

These names have a meaning already, so a label, a constant, a macro, a segment,
a region, an overlay, or a namespace can't have them. Capitals and longer
names make other names: ``Map`` and ``level_map`` are not ``map``. A local
label such as ``@next`` can have any of them. The field of a struct can have
any but the keywords and ``size``.

The keywords of Python:

.. code-block:: text

   and as assert async await break class continue def del elif else
   except False finally for from global if import in is lambda None
   nonlocal not or pass raise return True try while with yield

``and`` is the 6502 instruction too.

The types of Python:

.. code-block:: text

   bool bytearray bytes classmethod complex dict enumerate filter
   float frozenset int list map memoryview object property range
   reversed set slice staticmethod str super tuple type zip

The functions of Python:

.. code-block:: text

   abs aiter all anext any ascii bin breakpoint callable chr compile
   copyright credits delattr dir divmod eval exec exit format getattr
   globals hasattr hash help hex id input isinstance issubclass iter
   len license locals max min next oct open ord pow quit repr round
   setattr sorted sum vars

The functions of RP6ASM:

.. code-block:: text

   asm cycles error file print raw size unsafe warning word

The exceptions of Python, such as ``KeyError``, and its constants ``Ellipsis``
and ``NotImplemented`` are reserved too.

``a``, ``x``, and ``y`` are the registers of the 6502, and ``ax`` is A and X.
Their names in capitals are reserved too. A macro can't have the name of a
6502 instruction either.

A program that includes ``rp6asm.inc`` can't define its names again: the
registers, the errno names, and the API calls, such as ``time``, ``remove``,
and ``rename``.


Index
=====

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Word
     - Section
   * - ``;``, ``#`` for a comment
     - `Lines and Labels`_
   * - ``#`` for a value
     - `Addressing Modes`_, `API Calls`_
   * - ``=`` for a constant
     - `Lines and Labels`_
   * - ``@``, local label
     - `Lines and Labels`_
   * - ``:``, ``:-``, ``:+``, anonymous label
     - `Lines and Labels`_
   * - ``$``, ``%``, ``'A'``
     - `Numbers and Expressions`_
   * - ``<``, ``>``, low and high byte
     - `Numbers and Expressions`_
   * - ``//``, ``/``
     - `Numbers and Expressions`_
   * - ``*``, the address
     - `Numbers and Expressions`_
   * - ``* =``
     - `Fixed Addresses`_
   * - ``*`` before a parameter or a list
     - `Macros`_
   * - ``( )`` around an address
     - `Addressing Modes`_
   * - ``"""``
     - `Text`_, `Values from Python`_
   * - ``\n``, escape sequence
     - `Text`_
   * - ``{ }``
     - `Macros`_
   * - ``a:``, ``z:``
     - `Addressing Modes`_
   * - ``.align``
     - `Alignment`_
   * - ``align=``
     - `Regions`_, `Placing an Overlay`_
   * - API call, ``open_file``, ``ria_exit``, ...
     - `API Calls`_
   * - ``asm()``
     - `Instructions from Python`_, `Building from Python`_
   * - ``.assert``
     - `Checks and Warnings`_
   * - ``.asset``, ``ROM:``
     - `Assets`_, `Overlays in Files`_
   * - ``at=``, ``after=``, ``end=``
     - `Placing a Segment`_, `Regions`_, `Placing an Overlay`_
   * - ``bbr0``, ``bbs0``, ...
     - `Branches`_
   * - ``.bss``, ``type=bss``
     - `Room for Variables`_, `Segments in Extended RAM`_
   * - ``.byte``
     - `Data`_, `Text`_, `Lists`_, `Files`_
   * - ``cycles()``, ``.min``, ``.max``
     - `Counting Cycles`_
   * - ``-D``
     - `Conditions`_, `Defaults`_, `Options`_
   * - ``.data``, ``.bss`` of an overlay
     - `Addresses and Sizes`_
   * - ``def``, ``import``, lines of Python
     - `Values from Python`_, `Instructions from Python`_
   * - ``.dword``
     - `Data`_
   * - ``.elif``, ``.else``
     - `Conditions`_
   * - ``.end``
     - `Conditions`_, `Loops`_, `Macros`_, and the other directives with lines
       in between
   * - ``.end for``, the words after ``.end``
     - `The Words after .end`_
   * - errno, ``RIA_ERRNO``, ``ENOENT``
     - `Why a Call Failed`_
   * - ``error()``, ``warning()``
     - `Checks and Warnings`_
   * - ``f_stat_t``, ``tm``
     - `Data on the XSTACK`_
   * - ``file()``
     - `Files`_, `Values from Python`_
   * - ``.for``, ``range()``, repeating lines
     - `Loops`_
   * - ``holds=``
     - `Regions`_
   * - ``-I``
     - `Programs in Several Files`_, `Options`_
   * - ``.if``
     - `Conditions`_
   * - ``.in``
     - `Lines for Another Segment`_
   * - ``in=``
     - `Placing a Segment`_, `A Region in a Region`_, `Overlays`_
   * - ``.include``
     - `Programs in Several Files`_
   * - interrupt, ``rti``
     - `Interrupts and Vectors`_
   * - ``jeq``, ``jne``, ...
     - `Branches`_
   * - ``-l``, listing, ``+`` after the cycles
     - `Counting Cycles`_, `Options`_
   * - ``loaded=``, ``is=``, sentinel
     - `The Sentinel`_, `A Map of Memory`_
   * - ``-m``, memory table
     - `What Is in Memory`_, `Segments`_
   * - ``.macro``
     - `Macros`_
   * - ``min=``, ``max=``, ``size=``
     - `Placing a Segment`_, `Regions`_, `Placing an Overlay`_
   * - ``.namespace``
     - `Namespaces`_
   * - ``.once``
     - `Programs in Several Files`_
   * - ``.op``, ``O_RDONLY``, the constants of a call
     - `API Calls`_
   * - ``.optional``
     - `Libraries`_
   * - ``.org``
     - `Fixed Addresses`_, `Segments in Extended RAM`_
   * - ``order=``
     - `Lines for Another Segment`_
   * - ``org_0200``
     - `Fixed Addresses`_, `What Is in Memory`_
   * - ``.overlay``
     - `Overlays`_, `More Lines for an Overlay`_, `Overlays in an Overlay`_
   * - ``print()``
     - `Values from Python`_
   * - ``Program``, ``BuildError``
     - `Building from Python`_
   * - ``public=``
     - `Private Names`_
   * - ``raw``
     - `Instructions from Python`_
   * - ``.region``
     - `Regions`_, `A Region in a Region`_, `Data Overlays`_
   * - reserved names
     - `Reserved Names`_
   * - ``reset``
     - `Where a Program Starts`_
   * - ``.res``
     - `Data`_, `Structs`_
   * - ``RESET_VECTOR``, ``IRQ_VECTOR``, ``NMI_VECTOR``, vector
     - `Interrupts and Vectors`_
   * - ``rp6502_asm()``, VS Code, F5
     - `CMake Projects`_, `Debugging`_
   * - ``rp6asm.inc``
     - `Names of the Picocomputer`_, `API Calls`_
   * - ``RIA_RW0``, reading and writing extended RAM
     - `Extended RAM`_
   * - ``RP6ASM``, the segment
     - `The RP6ASM Segment`_
   * - ``.segment``
     - `Segments`_, `Placing a Segment`_
   * - ``size()``
     - `Data`_
   * - ``.size`` and the offset of a field
     - `Structs`_
   * - ``.start``, ``.end``, ``.size``
     - `Placing a Segment`_, `Addresses and Sizes`_
   * - ``.struct``, ``.union``
     - `Structs`_
   * - ``--test``, ``test_...()``, ``emu``, ``rom``, ``RP6502_EMU``
     - `Testing`_
   * - ``uint8()``, ``int16()``, ...
     - `API Calls`_
   * - ``unsafe()``
     - `Private Names`_
   * - ``.weak``
     - `Defaults`_
   * - ``type=rom``
     - `Overlays in Memory at the Start`_, `Placing a Segment`_
   * - ``with=``
     - `Overlays That Come with Another`_
   * - ``.word``
     - `Data`_, `Text`_
   * - ``word()``
     - `Assets`_
   * - ``.xram``
     - `Extended RAM`_, `Segments in Extended RAM`_
   * - ``xreg``
     - `Extended Registers`_
   * - ``xstack_push``, ``xstack_pop``, ``xstack_drop``
     - `Data on the XSTACK`_
   * - zero page
     - `Zero Page`_, `Addressing Modes`_
