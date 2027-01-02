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
in ``.asm``, and writes the ROM. It assembles every instruction of the 65C02,
the version of the 6502 in a Picocomputer.

RP6ASM is made for the Picocomputer. A line of the source can open a file,
print text, or make any other :doc:`API call <api>`. Pictures and sounds go in
extended RAM or in a file inside the ROM, with a line for each. When a game
gets too large for memory, its levels can take turns there. A few lines of
Python in the source can calculate a table or convert a picture, and the tests
of a program can be at the end of its source. In the :doc:`emu`, you can stop
the program at a line of the source and look at its variables.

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

These are the parts of the program:

- ``.include`` brings in ``rp6asm.inc``, a file that comes with RP6ASM. It has
  names for the parts of the Picocomputer, and a **macro** for every API call.
  You write a macro like an instruction, and it stands for several of them.
- ``reset`` is the label where the program starts.
- ``write_xstack`` writes the text to ``STDOUT``, the standard output of the
  program, which is the console. ``\r\n`` ends the line there.
- ``ria_exit`` ends the program. The exit code 0 says that all went well.

`API Calls`_ shows how to read files, and much more, with lines like these.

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

A line can hold a label, an instruction, and a comment, which starts with a
semicolon. After the name of most instructions comes an **operand**, the value
or the address that the instruction works on. Indentation is up to you. A line
that is only a comment can also start with ``#``, as in Python.

.. code-block:: rp6asm

   # The counter of the main loop
   count:  inx                     ; a label, an instruction, a comment

A **label** names an address, the place in memory of what follows it. A label
is written with a colon. A **constant** names a value, and is written with an
equals sign. Both can be used before the line that defines them.

.. code-block:: rp6asm

   COLUMNS = 40

           ldx #COLUMNS

Capitals matter in a name, so ``Count`` and ``count`` are different. They don't
matter in an instruction: ``LDA`` is the same as ``lda``.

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

You can write a number in the way that suits what it is for:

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
     - The ASCII code of a character.
   * - ``-1``
     - A negative number. As a byte, -1 is $FF.
   * - ``*``
     - The address of the line it is on.

``65``, ``$41``, ``%01000001``, and ``'A'`` are the same number. So are
``0x41`` and ``0b01000001``, the way Python writes them.

An **expression** calculates a value from numbers and names, as in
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

An index register counts up to 255, so ``sta screen,x`` reaches only 256 bytes.
To fill a screen of 1024 bytes, this loop changes the address in its own
``sta`` instruction after every 256. A program that changes its instructions
while it runs is **self-modifying code**:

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

``to:`` is a label inside the operand. It names the place in memory where the
operand is stored, so ``to`` is the low byte of the address, and ``to+1`` is
the high byte. Such a label doesn't end the local labels around it.


Branches
========

A branch such as ``beq`` is two bytes, and it reaches from 128 bytes back to
127 bytes ahead of the next instruction. A label farther away than that is an
error. Write ``jeq`` in place of ``beq`` there.

``jeq`` does the same as ``beq``, and its label can be anywhere. It becomes a
``beq`` when the label is near enough, and otherwise a ``bne`` that skips a
``jmp``, which takes five bytes. The other long branches are ``jne``, ``jcc``,
``jcs``, ``jmi``, ``jpl``, ``jvc``, and ``jvs``. For ``bra``, which always
branches, use ``jmp``.

The 65C02 can also branch on one bit of a byte in zero page. ``bbr0`` branches
when bit 0 is 0, and ``bbs0`` branches when it is 1. The other bits have their
own, up to ``bbr7`` and ``bbs7``. The byte comes first, then the label:

.. code-block:: rp6asm

   idle:   bbr0 flags,idle         ; wait until bit 0 of flags is 1


Data
====

These lines put data in the program, or make room for it: numbers, variables,
text, and files.


.. _rp6asm-types:

Numbers
-------

.. code-block:: rp6asm

   lives:  uint8(3)
   speed:  int16(-5)
   scores: uint16([1000, 500, 250])        ; an array of three numbers
   squares: uint8([
            0, 1, 4, 9,                    ; a list can go over several lines
            16, 25, 36, 49
           ])

``uint8`` is a **class**, which is what Python calls a kind of thing.
``uint8(3)`` is an **object**, a thing of that kind. Here, it is a byte with
the number 3.

The name of a class for numbers has the size in bits. ``uint`` is for numbers
from 0 up, and ``int`` is for signed numbers. They go from ``int8`` and
``uint8`` to ``int64`` and ``uint64``, in steps of 8 bits. In memory, the low
byte comes first.

Two bytes in memory can be 65531 or -5, and nothing in the bytes tells which. A
class does, so the :ref:`debugger <emu-debugging>` shows ``speed`` as -5 and
``scores`` as a list of three numbers. RP6ASM also finds a number that doesn't
fit:

.. code-block:: text

   game.asm:1:9: error: uint8 must be in range(0, 256), not 300

A list in the parentheses makes an **array**. ``scores[1]`` is the address of
its second number, and ``len(scores)`` is how many it has. ``uint16([5])`` is
an array with one number, and ``uint16(5)`` is only a number.


Variables
---------

A variable needs a place in memory, and often gets its first value while the
program runs. A class without parentheses makes room for it:

.. code-block:: rp6asm

   score:  uint16
   timers: uint8 * 4               ; room for an array of four
   buffer: uint8 * 100             ; room for 100 bytes

**A class holds the place, and an object fills it.** ``score: uint16`` is two
bytes of memory, and the ROM has nothing for them. ``score: uint16(0)`` is two
bytes too, and they are 0 when the program starts.

Memory that is only held, or **reserved**, has unknown values when the program
starts, so the program stores the first values itself. They are never zeros
that you can count on. For 100 zeros, write ``buffer: uint8([0] * 100)``.

A variable can be next to the subroutine that uses it:

.. code-block:: rp6asm

   count:  inc visits
           rts
   visits: uint8


Symbols and Values
------------------

A label makes a **symbol**: an address that knows what is there. A **value** is
what can be in memory, such as a number. In ``score: uint16(500)``, ``score``
is a symbol, and ``uint16(500)`` is a value.

A symbol has the class that its line gives it. That is how RP6ASM finds the
second number of an array, and how the debugger knows what to show. A symbol
also knows which part of the program it is in, as `Segments`_ describes. These
are made from symbols and values:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Written as
     - What it is
   * - ``score``
     - A symbol: the address of a ``uint16``.
   * - ``scores[1]``
     - A symbol: the address of the second number of ``scores``.
   * - ``score+1``
     - A symbol: the address after ``score``. It has no class, because nothing
       says what is there.
   * - ``timers - score``
     - A value: how many bytes ``timers`` is after ``score``.
   * - ``uint16(500)``
     - A value, two bytes long.
   * - ``500``
     - A value. The line that it is on says how many bytes it gets.

Nothing is in memory yet while a program is assembled, so a symbol gives the
address, as in ``lda #<score``. The 6502 gets what is there when the program
runs, as in ``lda score``.

With an equals sign, a symbol can have another name. ``best`` is the address of
a ``uint16`` too:

.. code-block:: rp6asm

   best = scores[0]


Bytes and Addresses
-------------------

Text, files, and addresses go in the program with a **directive**, a word that
starts with a dot. A directive is an instruction to the assembler instead of to
the 6502:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Directive
     - What it is for
   * - ``.byte``
     - Text, files, and plain bytes. Text in double quotes is a byte for each
       character.
   * - ``.word``
     - Addresses. Two bytes for each, low byte first, the way the 6502 stores
       them.

.. code-block:: rp6asm

   title:  .byte "SCORE", 0        ; text, with a 0 to mark its end
   blanks: .byte [' '] * 40        ; 40 spaces
   jumps:  .word fill, clear       ; the addresses of two labels

These labels have a class too. ``title`` is an array of ``uint8``, and
``jumps`` is an array of ``uint16``. So ``title[1]`` is the address of the C,
and ``len(jumps)`` is 2.

An object in a ``.byte`` is as many bytes as its class has. ``.byte "GOLD",
uint16(500)`` is six bytes.


Text
----

Text is ASCII, and RP6ASM adds no 0 to its end. A character that isn't ASCII
has a different number in every :ref:`code page <api-ria-attributes>`. Python
turns text into the bytes of a code page with ``encode()``:

.. code-block:: rp6asm

   cafe:   .byte "café".encode("cp437"), 0

A backslash in text starts an **escape sequence**, which stands for one
character. The escape sequences are those of Python: ``\n`` is a line feed,
``\0`` is the byte 0, ``\"`` is a double quote, and ``\\`` is a backslash. They
work between single quotes too, so ``'\n'`` is 10.

Text between ``"""`` can take several lines, as in Python. The line breaks and
the spaces at the start of a line are part of the text. `Values from Python`_
shows a use for it.


Lists
-----

A list is values in brackets with commas between them, as in Python, and a
constant can name a list. A value after ``.byte`` or ``.word`` can be a list,
and so can the value in the parentheses of a class. Lists are **flattened**:
their values go in the program one after the other, even from a list inside a
list.

.. code-block:: rp6asm

   suits = ["CLUBS", "DIAMONDS", "HEARTS", "SPADES"]

   lengths: .byte [len(suit) for suit in suits]

The brackets with ``for`` in them are a list comprehension of Python, which
makes a list from another list. ``lengths`` is the four bytes 5, 8, 6, and 6.

``<`` and ``>`` work there too. These two tables hold the low bytes and the
high bytes of the addresses of three subroutines:

.. code-block:: rp6asm

   routines = [draw, move, shoot]

   routines_low:  .byte [<routine for routine in routines]
   routines_high: .byte [>routine for routine in routines]


Files
-----

``file()`` reads a file, such as a font or a picture, and ``.byte`` puts its
bytes in the program:

.. code-block:: rp6asm

   font:   .byte file("font.bin")

RP6ASM reads the file while it assembles, and looks for it in the directory of
the source. A file that the program opens while it runs is an asset, as
`Assets`_ and `API Calls`_ describe.


The Size of Data
----------------

``sizeof()`` gives the number of bytes of something, so a program doesn't have
to count them. Here, ``sizeof(title)`` is 6, and ``sizeof(bonus)`` is also 6:

.. code-block:: rp6asm

   title:  .byte "SCORE"
           .byte 0
   bonus:  uint16([100, 200, 500])
           uint16(1000)            ; not a part of bonus

           ldx #sizeof(title)

What belongs to a label depends on the line after it.

**When the line begins with a class, it is that line and nothing else.**
``bonus`` is the array of three numbers.

**After any other line, it is everything up to where something else begins.**
That is the next label, another ``.segment``, or the end of the file, whichever
comes first. Both of the ``.byte`` lines belong to ``title``. A local label,
such as ``@loop``, doesn't end it, and neither does an anonymous label, which
is only a ``:``.

A `loop <Loops_>`_ under a label shows the difference. It repeats its lines up
to the ``.end``, and when they begin with a class, only the first belongs to
the label:

.. code-block:: rp6asm

   rows:
   .for row in range(30)
           uint16(40 * row)        ; only the first number is rows
   .end

   table:  uint16([40 * row for row in range(30)])     ; table is all 30

``sizeof(draw)`` is the size of the subroutine ``draw``, up to the next label.
The labels in a `macro <Macros_>`_ or a loop that it uses don't end it, because
nothing outside can use them. For the distance between any two labels, subtract
them, as in ``bonus - title``.

``sizeof()`` takes a class or a value too: ``sizeof(uint16)`` is 2.


Segments
========

The parts of a program belong in different places in memory. Variables are
fastest in the first 256 bytes, the 6502 looks for the address of an interrupt
handler near the end of memory, and the rest can go wherever there is room. A
**segment** is a part of the program with a place of its own. ``.segment``
begins one, and the lines that follow go in it:

.. code-block:: rp6asm
   :caption: squares.asm

   .segment CODE
   reset:  ldx #5
           lda squares,x
           sta screen
   wait:   bra wait

   .segment TABLES
   squares: uint8([0, 1, 4, 9, 16, 25])

   .segment SCREEN
   screen: uint8 * 1200

You choose the names. To go back to a segment, write its ``.segment`` line
again, and the lines that follow are added to its end. This way, a table can be
next to the subroutine that uses it in the source, and still go in ``TABLES``.

The segments go in memory one after the other, from $0200 on, in the order of
their ``.segment`` lines. Those that only reserve memory come last. With the
option ``-m``, RP6ASM prints where everything went:

.. code-block:: text

   RAM           bytes    room    left
   $0000-$00FF                     256  (free)
   $0100-$01FF                          (the stack)
   $0200-$0209      10                  CODE, rom
   $020A-$020F       6                  TABLES, rom
   $0210-$06BF            1200          SCREEN, none
   $06C0-$FEFF                   63552  (free)

This program only stores a number in memory, so there is nothing to see when
it runs. The examples of this section are about where the bytes go.

A program with no ``.segment`` is one segment at $0200. Below that are zero
page, which is $0000 to $00FF, and the stack, where ``jsr`` and ``pha`` store
bytes, from $0100 to $01FF. RAM ends just before $FF00, as the :ref:`memory map
<sdk-memory-map>` shows.


Zero Page
---------

Zero page is the best place for the variables that a program uses most, and a
pointer for ``lda (pointer),y`` must be there. All 256 bytes are yours: the API
calls and the macros of RP6ASM use none of them. ``at=$00`` puts a segment at
the start of zero page:

.. code-block:: rp6asm

   .segment ZEROPAGE, at=$00
   pointer: uint16
   lives:  uint8

   .segment CODE
   reset:  lda #3
           sta lives

``at=`` gives the address of a segment. The lines that go back to the segment
need only its name. The name ``ZEROPAGE`` has no meaning of its own. The
address is what puts the segment in zero page.


Lines for Another Segment
-------------------------

A subroutine is easier to read when its variables are next to it in the source,
even when they belong in zero page. ``.in`` puts the lines up to its ``.end``
in another segment, here the ``ZEROPAGE`` of the example before. The lines
after the ``.end`` go where they went before the ``.in``:

.. code-block:: rp6asm

   .in ZEROPAGE
   seed:   uint8                   ; set it to any number but 0 first
   .end

   random: lda seed                ; the next of 255 numbers, in A
           asl a
           bcc @done
           eor #$1D
   @done:  sta seed
           rts

The segment must have a ``.segment`` line, which can be anywhere in the
program.

Several files can add to the same segment, such as a table of commands to which
every file of a game adds its own. The name of a segment is the address where
it begins, so it can be the name of the table. A segment right after it can
mark the end:

.. code-block:: rp6asm

   .segment COMMANDS
   .segment COMMANDS_END
           .word 0

   .in COMMANDS
           .word look
   .end

   .in COMMANDS
           .word open_door
   .end

           lda COMMANDS,x


Fixed Addresses
---------------

Some things need an address that never changes, such as a vector of the 6502,
or a routine that another program calls. A segment with ``at=`` stays at its
address. The segments without an address go together in the first free space
that is large enough for all of them. Segments that overlap are an error.

When a segment needs no name, ``.org`` begins one with only its address:

.. code-block:: rp6asm

           .org $0200

RP6ASM names the segment after its address, ``org_0200``. That name shows in
error messages, in the memory table of ``-m``, and in the debugger.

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
     - The segment begins at this address. ``at=MAP+sizeof(MAP)`` puts it right
       behind the segment ``MAP``.
   * - ``end=$FF00``
     - The segment ends just before this address. RP6ASM works out where it
       begins, unless ``at=`` says that.
   * - ``in=main``
     - The segment is part of the region ``main``. See `Regions`_. ``in=XRAM``
       puts it in `extended RAM <Extended RAM_>`_.
   * - ``init=``
     - ``rom``, ``bytes``, or ``none``. See `What a Segment Holds`_.
   * - ``align=256``
     - The segment begins at a multiple of this number. With ``end=``, it
       ends as little before that address as this asks for.
   * - ``size=``
     - How many bytes the segment has. It has this size even when less is in
       it, and it is an error when more is.
   * - ``max=``
     - The address that the segment must end before.
   * - ``min=``
     - The lowest address where the segment can begin. It is for a segment
       with ``end=``, which begins at a lower address when it gets longer.

A segment that begins in zero page also has to end there, unless ``max=`` or
``size=`` allows more. When a segment goes past its limit, the error says by
how many bytes.

The name of a segment is a symbol, as the name of a label is. It is the first
address of the segment, and ``sizeof(ZEROPAGE)`` is how many bytes the segment
has. ``ZEROPAGE+sizeof(ZEROPAGE)`` is the address after its last byte.

``end=`` can put a table at the end of RAM, however long it gets:

.. code-block:: rp6asm

   .segment TABLES, end=$FF00
   squares: uint8([0, 1, 4, 9, 16, 25])


What a Segment Holds
--------------------

Some segments are in memory when the program starts, and others get there
later. ``init=`` is a promise about it:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it promises
   * - ``init=rom``
     - The values of the segment are there when the program starts. The ROM
       loads them.
   * - ``init=bytes``
     - The program brings the values itself. The source gets them with
       ``bytes()``.
   * - ``init=none``
     - There are no values, only reserved memory.

Most of the time you can leave it out. Values are ``rom``, and in an `overlay
<Overlays_>`_ they are ``bytes``. Write it where that isn't what you want, or to
say it to whoever reads the source. RP6ASM keeps the promise, and stops with an
error where it can't. The promise is only about values, so a segment with
``init=rom`` can reserve memory too.

Write ``init=bytes`` for a part that is not in an overlay and not in memory at
the start, such as a second font. The program reads it from an `asset
<Assets_>`_ when it needs it, to the address of the segment. ``bytes(FANCY)``
is the bytes of the segment:

.. code-block:: rp6asm

   .segment FANCY, at=$8000, init=bytes
   fancy:  .byte file("fancy.bin")

   .asset "fancy"
           .byte bytes(FANCY)
   .end


Alignment
---------

``lda sine,x`` takes one more cycle when adding X carries the address past a
multiple of 256. In a fast loop, a table of 256 bytes should begin at such a
multiple, so that never happens. Data at a multiple of a number is **aligned**
to it. ``.align`` moves ahead to the next multiple, and the bytes that it skips
are 0:

.. code-block:: rp6asm

           .align 256
   sine:   .byte file("sine.bin")  ; 256 bytes


Where a Program Starts
======================

A program starts at the label ``reset``. The label can be anywhere in the
source, so the subroutines can come first:

.. code-block:: rp6asm

   greet:  write_xstack "Hello\r\n", #STDOUT
           rts

   reset:  jsr greet               ; the program starts here
           ria_exit #0

A ``reset`` in a `namespace <Namespaces_>`_ or an `overlay <Overlays_>`_ is
another name, such as ``player.reset``. To start there, write ``reset =
player.reset``.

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
     - The handler for the non-maskable interrupt (NMI). The instruction
       ``sei`` turns off all interrupts but this one.
   * - ``RESET_VECTOR``
     - $FFFC
     - The place where the program starts.
   * - ``IRQ_VECTOR``
     - $FFFE
     - The handler for an interrupt request (IRQ), which is every other
       interrupt, and for the instruction ``brk``.

RP6ASM puts the address of ``reset`` in the reset vector. A program sets the
other two itself, with a segment at the address of the vector and a ``.word``
with the label of the handler. This program counts seconds with an interrupt,
whatever else it does:

.. code-block:: rp6asm
   :caption: seconds.asm

   .include "rp6asm.inc"

   .segment ZEROPAGE, at=$00
   seconds: uint8(0)
   frames:  uint8(60)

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

``tick`` is the handler. A handler ends with ``rti``, and leaves A, X, and Y as
they were. :ref:`IRQ <api-irq>` lists the events that can interrupt the 6502.

A program can also fill in the reset vector itself, such as with a table of all
three vectors. It then starts at the address that it puts there:

.. code-block:: rp6asm

   .segment VECTORS, at=NMI_VECTOR
           .word on_nmi, reset, tick


Structures
==========

A **structure** is a group of variables that belong together, such as the place
and the speed of a ball in a game. The variables in it are its **fields**. A
structure is a class of your own, and you write it the way Python does:

.. code-block:: rp6asm

   class Ball(Struct):
       x: uint16
       y: uint8
       speed: uint8

   .segment ZEROPAGE, at=$00
   ball:   Ball

   .segment CODE
   move:   clc                     ; x = x + speed
           lda ball.x
           adc ball.speed
           sta ball.x
           bcc @done
           inc ball.x+1
   @done:  rts

The lines from ``class`` on only describe a ball and add nothing to the
program. Every field is on a line of its own, with its class. The fields are
indented, which is how Python knows that they belong to ``Ball``. A comment
between them starts with ``#``.

``ball: Ball`` makes room for a ball, and ``ball.speed`` is the address of its
speed. An object of the class fills the place. The values of its fields are in
parentheses, in order, or by their names:

.. code-block:: rp6asm

   .segment LEVEL
   first:  Ball(160, 90, 2)
   second: Ball(x=300, y=90, speed=1)
   others: Ball([(20, 40, 1), (300, 10, 3)])   ; an array of two

``Ball * 8`` makes room for 8 balls, one after the other. ``balls.speed`` is
then the speed of the first. ``sizeof(Ball)`` is the size of a ball, 4 bytes,
so X goes up by 4 from one ball to the next:

.. code-block:: rp6asm

   .in ZEROPAGE
   balls:  Ball * 8
   .end

   faster: ldx #7 * sizeof(Ball)   ; the last of the 8 balls
   @loop:  inc balls.speed,x
           txa
           sec
           sbc #sizeof(Ball)       ; the ball before it
           tax
           bpl @loop
           rts

``balls[2].speed`` is the speed of the third ball. The first is ``balls[0]``,
and ``balls[-1]`` is the last one. ``len(balls)`` is the number of balls, 8.
The number in the brackets must be known when the program is assembled. To pick
an element while it runs, use X, as above.

With the name of the structure, ``Ball.speed`` is the **offset** of the field,
the number of bytes from the start of a ball, which is 3.

A field can have any class: a structure, as the ball of this player, or an
array. The player also has a score of two bytes, and the program sometimes
needs only one of them. In a **union**, all the fields begin at the same place,
so the same bytes can have several names:

.. code-block:: rp6asm

   class Score(Union):
       number: uint16
       byte: uint8 * 2

   class Player(Struct):
       ball: Ball
       score: Score

   .in ZEROPAGE
   player: Player
   .end

           lda player.ball.speed
           lda player.score.byte[1]        ; the same byte as player.score.number+1

The values of a structure inside another one are in parentheses of their own. A
union takes the value of its first field: ``Player((160, 90, 2), 500)``.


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
two. A name in a condition must be defined. To be able to leave the option out,
give ``PLAYERS`` a default, as `Defaults`_ shows.

Conditions compare with ``==``, ``!=``, ``<``, ``<=``, ``>``, and ``>=``, and
combine with ``and``, ``or``, and ``not``.

A Condition on a Later Label
----------------------------

A condition can use a label that comes later in the source, such as the end of
a table. Such a condition can contradict itself. This one adds 16 bytes to a
table that is shorter than 16:

.. code-block:: rp6asm

   table:  .byte 1, 2, 3
   .if table_end - table < 16
           .byte [0] * 16
   .end
   table_end:

The table is 3 bytes, so the condition is true, and 16 bytes are added. Now the
table is 19 bytes, so the condition is false, and the bytes are left out again.
RP6ASM stops with this error:

.. code-block:: text

   table.asm:2:1: error: condition contradicts itself: taken as true it is false, and as false it is true

The 16 bytes are part of what the condition measures, so adding them changes
the answer. To fix this, move ``table_end`` above the ``.if``:

.. code-block:: rp6asm

   table:  .byte 1, 2, 3
   table_end:
   .if sizeof(table) < 16
           .byte [0] * (16 - sizeof(table))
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

   .for name in ["north", "south"]
           cmp #'{name[0]}'        ; its first letter
           beq {name}
   .end

The first loop adds four ``lsr`` instructions to the program, and the second
adds two comparisons, with ``'n'`` and ``'s'``. Braces put the value of the
name in the line, as in `Macros`_. A label inside a loop is private to each
pass of the loop. For a table, a list is shorter than a loop, as `The Size of
Data`_ shows.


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
if``, ``.end macro add``, and ``.end in ZEROPAGE``.


Macros
======

A **macro** gives a name to a group of lines that you need again and again. To
use it, write its name like an instruction, and its lines are assembled there.
``.macro`` defines it. A macro can have **parameters**, names that stand for
the values that you write after the name of the macro, its **arguments**:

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

An argument is a value, such as a number, a label, or ``table+1``. It has no
``#``: the lines of the macro say where the value goes. ``amount=1`` is a
default, for when the argument is left out. An argument can also have the name
of its parameter, as in ``add score, amount=500``. Define a macro before the
line that uses it.

A label inside a macro is private to each use, so a macro with labels can be
used many times. This one keeps a variable from going over a limit:

.. code-block:: rp6asm

   .macro limit value, most        ; value = min(value, most)
           lda value
           cmp #most
           bcc @done
           lda #most
           sta value
   @done:
   .end

           limit speed, 8
           limit lives, 9

Every other name in a macro means what it means where the macro is written.
What the macro needs from the place where it is used, such as a label in a
`namespace <Namespaces_>`_, has to be an argument.

An argument can also be an instruction, a class, or a name that the macro
defines. In braces, the parameter is replaced by the text of its argument:

.. code-block:: rp6asm

   .macro both op, name            ; the same for two bytes
           {op} {name}
           {op} {name}+1
   .end

   .macro variable name, kind      ; room in zero page
   .in ZEROPAGE
   {name}: kind
   .end
   .end

           both stz, score
           variable lives, uint8
           variable line, uint8 * 40

Braces can be in the middle of a name too, as in ``old_{name}``.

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

A macro can also put lines in `another segment <Lines for Another Segment_>`_.
Messages have different lengths, so a program finds them through a table of
their addresses. This macro makes the table, and puts the texts themselves in
the segment ``TEXTS``:

.. code-block:: rp6asm

   .macro texts *values
   .for value in values
           .word text
   .in TEXTS
   text:   .byte value, 0
   .end
   .end
   .end

   .segment TEXTS

   .segment CODE
   messages: texts "Ready", "Game over"

A macro can hand its arguments on to another one. A ``*`` before a list gives
the macro the values in the list, as if they were written with commas between
them. In a macro with the parameter ``*values``, ``push 1, *values`` pushes 1
and then all the values.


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
   column: uint8(0)
   .end

   .namespace enemies
   move:   dec column
           rts
   column: uint8(39)
   .end

           jsr player.move
           jsr enemies.move

Inside the namespace, its names are used as they are. Outside, the name of the
namespace and a dot go before them. Labels and constants belong to a namespace.
The names of segments, regions, and overlays are the same inside it as outside.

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
   volume: uint8(0)
   .end

           jsr sound.play

``volume`` is private, so only the lines of ``sound`` can use it. These lines
belong to ``sound`` too, wherever they are in the source:

.. code-block:: rp6asm

   .namespace sound
   mute:   stz volume
           rts
   .end

``mute`` itself is private, because ``public=`` doesn't list it. These lines
could add it to the list with a ``public=(mute)`` of their own.

Without ``public=``, the rest of the program can use all the names, and with
``public=()`` it can use none. ``unsafe(sound.volume)`` uses a private name
from outside.

An `overlay <Overlays_>`_ can have a ``public=`` too. It works in the same way,
for the names in the overlay.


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

Every line from ``reset`` on makes an :doc:`API call <api>`. ``time`` returns
the seconds since 1970, ``localtime`` turns them into a date and a time,
``strftime`` turns those into text, and ``write_xstack`` writes the text to the
console. Each call leaves its data on the :ref:`XSTACK <api-call>`, a stack of
512 bytes in the RIA, and the next call takes it from there.

The :doc:`api` page declares each macro on a line marked ``ASM``, with its
arguments and what it returns. For ``open_file``, that is:

.. code-block:: text

   ASM open_file path: string, oflag: uint8 → return: int8

You write the arguments after the macro, in that order, with commas between
them. This program reads the last 10 bytes of a file into ``scores``:

.. code-block:: rp6asm
   :caption: scores.asm

   .include "rp6asm.inc"

   .segment VARIABLES
   fd:     uint8
   scores: uint8 * 10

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

``open_file`` returns a **file descriptor**, the number by which the other
calls know the file. ``bmi`` right after a call branches when the call failed.
The file is in the current directory, which in the emulator is the one where
you started it.

An argument is written as the operand of an instruction is, with a ``#`` before
a number:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Written as
     - What the call gets
   * - ``#10``
     - The number 10.
   * - ``fd``
     - The variable at ``fd``, as large as its class says. One without a class
       is as large as the argument in the declaration.
   * - ``val(buffer+2, uint8)``
     - The value at an address that has no class, or that has another one. Any
       of the `classes for numbers <Numbers_>`_ that is not larger than the
       argument can go there.
   * - ``a``, ``ax``
     - What is in A, or in A and X. Only the last argument can be written this
       way.
   * - ``"scores.dat"``
     - This string.
   * - ``name``
     - For a ``string``: the text at ``name``, which ends with a 0.
   * - ``(pointer)``
     - For a ``string``: the text at the address stored at ``pointer``.

A string has at most 255 characters. ``ria_exec`` takes the path of a ROM, and
then the arguments for it: ``ria_exec "basic.rp6502", "-d4", "trek.bas"``.

The return value is in A, and in A and X when it has 16 bits. A call that
returns an ``int32`` has the high half in RIA_SREG, so to find out if it
failed, write ``bit RIA_SREG+1`` before the ``bmi``. A call can change A, X,
and Y, and so can the macros of the next section. Keep in a variable what you
need afterward.

:ref:`argv <api-argv>` gets the arguments that the program was started with.

Constants such as ``O_RDONLY`` and ``SEEK_END`` belong to a call. In the
arguments of that call, they are written as they are. Elsewhere, the name of
the call goes in front, as in ``lda #open_file.O_RDONLY``. ``open_file.op`` is
the operation ID, for a program that makes a call by itself, as :ref:`Making
an API Call <api-call>` describes.


Data on the XSTACK
------------------

The bytes of a file don't fit in the registers, so they go through the
:ref:`XSTACK <api-call>`. ``read_xstack`` reads from a file to the XSTACK, and
``write_xstack`` writes what is on the XSTACK to a file. These macros move data
between the XSTACK and memory:

.. list-table::
   :widths: 42 58
   :header-rows: 1

   * - Macro
     - What it does
   * - ``xstack_push buffer, #100``
     - Copies 100 bytes from ``buffer`` to the XSTACK.
   * - ``xstack_push buffer, count``
     - Copies as many bytes as the variable ``count`` says.
   * - ``xstack_push buffer``
     - Copies all the bytes of ``buffer``, as many as ``sizeof(buffer)`` says.
   * - ``xstack_push "Hello"``
     - Puts the bytes of a text on the XSTACK.
   * - ``xstack_pop buffer, #100``
     - Copies 100 bytes from the XSTACK to ``buffer``. ``count`` works here too.
   * - ``xstack_pop buffer``
     - Copies as many bytes as A and X say, such as all that ``read_xstack``
       just read.
   * - ``xstack_drop``
     - Empties the XSTACK, to throw away what a call returned.

The XSTACK holds 512 bytes, so a program reads a large file in parts. This one
prints a text file in capital letters. ``read_xstack`` returns how many bytes
it read, and returns 0 at the end of the file:

.. code-block:: rp6asm
   :caption: capitals.asm

   .include "rp6asm.inc"

   .segment VARIABLES
   fd:     uint8
   count:  uint8
   buffer: uint8 * 128

   .segment CODE
   reset:  open_file "story.txt", #O_RDONLY
           jmi failed
           sta fd

   more:   read_xstack #128, fd
           bmi failed
           sta count
           cmp #0
           beq done                ; nothing is left
           xstack_pop buffer, count
           ldx count
   @loop:  lda buffer-1,x
           cmp #'a'
           bcc @keep
           cmp #'z'+1
           bcs @keep
           and #$DF                ; the capital of the letter
           sta buffer-1,x
   @keep:  dex
           bne @loop
           xstack_push buffer, count
           write_xstack #STDOUT
           bra more

   done:   close_file fd
           ria_exit #0

   failed: ria_exit #1

``read_xstack #80, #STDIN`` reads from the keyboard: it waits for the user to
type a line and press Enter.

A longer text is easier to read in the source with a label. The label stands
for all of it:

.. code-block:: rp6asm

           write_xstack keys, #STDOUT
           rts

   keys:   .byte "Arrow keys move the ship.\r\n"
           .byte "Space fires.\r\n"


Data in a Call
--------------

Some arguments are too large for the registers. In the declarations of the
:doc:`api` page, their types are ``push`` for data of any length, ``tm`` for a
date and a time, and ``int64`` for a time in seconds. The macro puts them on
the XSTACK:

.. list-table::
   :widths: 20 40 40
   :header-rows: 1

   * - Type
     - Written as
     - Example
   * - ``push``
     - A text, a list, or the label of the data.
     - ``write_xstack "Game over\r\n", #STDOUT``
   * - ``tm``
     - The label of the structure.
     - ``mktime when``
   * - ``int64``
     - The label of the 8 bytes.
     - ``localtime seconds``

Leave these out when the data is on the XSTACK already. In ``date.asm``,
``time`` puts the seconds there, so ``localtime`` needs no argument, and its
result goes on to ``strftime`` in the same way.

In a declaration, ``pop`` is what the call leaves on the XSTACK. Pop it, use it
in the next call, or throw it away with ``xstack_drop``. Left there, it gets in
the way of a later call, which then fails. ``rp6asm.inc`` has the structures
for it: ``f_stat_t``, which is a :ref:`directory entry
<api-directory-entries>`, and ``tm``, which is a date and a time. In a ``tm``,
January is month 0, the years count from 1900, and Sunday is day 0. These lines
get the size of a file:

.. code-block:: rp6asm

           f_stat "scores.dat"
           bmi failed
           xstack_pop entry, #sizeof(entry)
           lda entry.fsize

   .segment BUFFERS
   entry:  f_stat_t


The RP6ASM Segment
------------------

In the table of ``-m``, you will often see a segment named ``RP6ASM`` that is
not in your source. It holds the texts that are written in calls and the
routines that the macros use, about 200 bytes when a program uses all of them.
It goes in memory after your segments, and before those that only reserve
memory. `The RP6ASM Segment and Overlays`_ shows how to put it elsewhere.


Why a Call Failed
-----------------

After a call that failed, RIA_ERRNO holds the errno, a number that says why. To
use it, put this line at the start of the program:

.. code-block:: rp6asm

           ria_attr_set #2, #RIA_ATTR_ERRNO_OPT

The 2 selects the numbers that ``rp6asm.inc`` has names for, such as
``ENOENT``. Until then, RIA_ERRNO is $FFFF after every call that fails.
:ref:`Errno Translations <api-errno>` lists the names and their numbers, and
the :doc:`api` page lists which of them each call can set.

.. code-block:: rp6asm

           open_file "scores.dat", #O_RDONLY
           bpl opened
           lda RIA_ERRNO
           cmp #ENOENT             ; there is no such file
           beq new_game


.. _rp6asm-extended-ram:

Extended RAM
============

Extended RAM (XRAM) is 64 KB of memory outside the address space of the 6502.
The VGA system reads pictures and sprites from it, and the RIA writes the state
of the keyboard to it. ``in=XRAM`` puts a segment in extended RAM. This program
shows a picture:

.. code-block:: rp6asm
   :caption: picture.asm

   .include "rp6asm.inc"

   class mode3_config_t(Struct):
       x_wrap: uint8
       y_wrap: uint8
       x_pos_px: int16
       y_pos_px: int16
       width_px: int16
       height_px: int16
       xram_data_ptr: uint16
       xram_palette_ptr: uint16

   .segment VIDEO, in=XRAM
   config: mode3_config_t(0, 0, 0, 0, 320, 240, picture, $FFFF)
   picture:
           .byte file("picture.bin")       ; 320 by 240 pixels, 16 colors

   .segment CODE
   reset:  xreg 1, 0, 0, 1                 ; the 320x240 canvas
           xreg 1, 0, 1, 3, 2, config, 0   ; mode 3 with 16 colors, plane 0
   wait:   bra wait

``xreg`` sets up the VGA system, as `Extended Registers`_ describes. The
segment ``VIDEO`` is in the ROM, and is loaded into extended RAM before the
program starts. ``picture`` and ``config`` are addresses in extended RAM.
Nothing else is there, so ``config`` is at $0000.

The VGA system reads the structure at ``config``. It is the one of :ref:`mode 3
<vga-mode-3>`, and the class is copied from the code block there. This picture
doesn't repeat across or down, it begins in the corner of the canvas, and $FFFF
selects the built-in palette. The structure must be at an even address, so it
comes first in the segment. ``picture.bin`` is 38,400 bytes, half a byte for
each pixel, with no header.

Instructions such as ``lda`` can't reach extended RAM, so ``lda
config.x_pos_px`` is an error. A program goes through the :ref:`XRAM portals
<ria-xram-portals>`, which are registers of the RIA. Write an address to
RIA_ADDR0, and RIA_RW0 is the byte at that address. RIA_STEP0 is added to the
address after each byte. This moves the picture 20 pixels to the right:

.. code-block:: rp6asm

           lda #<config.x_pos_px
           sta RIA_ADDR0
           lda #>config.x_pos_px
           sta RIA_ADDR0+1
           lda #1
           sta RIA_STEP0
           lda #<20
           sta RIA_RW0
           lda #>20
           sta RIA_RW0

To copy more, set the address and the step once, and write to RIA_RW0 in a
loop. This loop copies 256 bytes from RAM:

.. code-block:: rp6asm

           ldx #0
   @loop:  lda new_tiles,x
           sta RIA_RW0
           inx
           bne @loop


Segments in Extended RAM
------------------------

``RAM`` and ``XRAM`` are the names of the two memories. A segment is in RAM
unless it has ``in=XRAM``, and one in extended RAM takes the same options. Only
the line that defines a segment needs them. Afterward, its name is enough
anywhere in the program. The 6502 can't run instructions in extended RAM, so
only data can go there.

The keyboard needs 32 bytes, one bit for each key, and the RIA fills them in.
Nothing is loaded there, so a class makes room for it:

.. code-block:: rp6asm

   class keyboard_t(Struct):
       keys: uint8 * 32

   .segment KEYBOARD, in=XRAM
   keyboard: keyboard_t

   .segment CODE
           xreg 0, 0, 0, keyboard

``at=`` gives a segment its address, as in RAM. The segments without an address
go together in the first free space of extended RAM that is large enough for
all of them:

.. code-block:: rp6asm

   .segment SPRITES, in=XRAM, at=$8000
   sprites: uint8 * 2048

With ``.in``, a picture can be next to the subroutine that shows it in the
source, and go in extended RAM:

.. code-block:: rp6asm

   .segment PICTURES, in=XRAM

   .segment CODE
   show_map:
           xreg 1, 0, 1, 3, 2, map_config, 0
           rts
   .in PICTURES
   map_picture:
           .byte file("map.bin")
   .end

``XRAM+$1000`` is the address $1000 in extended RAM, for a place that has no
label.

In C, the file ``xram.h`` is the :ref:`XRAM memory map <sdk-xram-memory-map>`,
and ``CMakeLists.txt`` lists the files to load. In assembly, the lines of a
segment do both. This is how the parts of a C program are written in RP6ASM:

.. list-table::
   :widths: 50 50
   :header-rows: 1

   * - C and CMake
     - RP6ASM
   * - ``keyboard_t keyboard;`` in ``xram_layout_t``
     - ``keyboard: keyboard_t`` in a segment of its own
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

   .asset "help"
           .byte file("help.txt")
   .end

   .asset "level2"
           .byte file("level2.bin")
   .end

After ``.asset`` comes the name of the asset, and the lines up to the ``.end``
are what is in it. The asset named ``help`` is the :ref:`help text of the ROM
<sdk-assets>`.

Any line of data can be in an asset. Here, the width and the height of a map
come before its tiles:

.. code-block:: rp6asm

   .asset "level3"
           uint16([40, 30])
           .byte file("level3.bin")
   .end

A program opens the asset ``level2`` as ``ROM:level2``. This program reads the
map, 40 by 30 bytes, into extended RAM. Any file of 1200 bytes will do for
``level2.bin``:

.. code-block:: rp6asm
   :caption: map.asm

   .include "rp6asm.inc"

   .asset "level2"
           .byte file("level2.bin")
   .end

   .segment ZEROPAGE, at=$00
   fd:     uint8

   .segment MAP, in=XRAM
   tiles:  uint8 * (40 * 30)

   .segment CODE
   reset:  jsr load
           ria_exit #0

   load:   open_file "ROM:level2", #O_RDONLY
           sta fd                  ; the file descriptor
           read_xram #tiles, #sizeof(tiles), fd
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
   pair:   .byte 0, 0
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

Only constants can be weak. To give a subroutine a default, make the weak
constant another name for it:

.. code-block:: rp6asm

   .weak
   on_select = beep
   .end

   .optional
   beep:   write_xstack "\a", #STDOUT
           rts
   .end

The library calls ``on_select``. A program that has a subroutine of that name
gets its own, and nothing uses ``beep`` then, so it is left out.


Regions
=======

As a program grows, it gets harder to know what is where in memory, and how
much room is left. A **region** is an area of memory that has a name.
``.region`` says where it is and which segments go in it, one after the other.
At the top of the source, it is a map of the memory of the program:

.. code-block:: rp6asm
   :caption: regions.asm

   .region main, at=$0200, max=$8000, holds=(CODE, TABLES, BUFFERS)

   .segment ZEROPAGE, at=$00
   number: uint8

   .segment BUFFERS
   screen: uint8 * 1200

   .segment TABLES
   squares: uint8([0, 1, 4, 9, 16, 25])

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

   $0200-$06C3                   31036  main, a region
   $0200-$020D      14                    CODE, rom
   $020E-$0213       6                    TABLES, rom
   $0214-$06C3            1200            BUFFERS, none

The column ``left`` shows that ``main`` can grow by 31036 bytes before it
reaches $8000. The segments need no address of their own, and when one of them
grows, the ones after it move.

A segment can also name its region. Use this where the order doesn't matter.
The segments are in the order in which they first appear in the source, and
those that only reserve memory come last:

.. code-block:: rp6asm

   .region main, at=$0200, max=$8000

   .segment CODE, in=main
   .segment TABLES, in=main
   .segment BUFFERS, in=main

A region takes the same options as a segment, which `Placing a Segment`_ lists,
and one more:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it does
   * - ``holds=``
     - All that is in the region, in order: segments, overlays, and other
       regions. For one of them, the parentheses can be left out.

Without a ``size=``, a region is as large as what is in it. With a ``size=``,
it has that size even when its segments need less. Without an address, a region
goes in free memory, as a segment does. `Addresses, Sizes, and Bytes`_ lists
what a program can find out about a region.

With ``end=``, a region grows toward lower addresses. A music player can sit at
the end of RAM this way, however large it gets, and the rest of memory stays in
one piece:

.. code-block:: rp6asm

   .region music, end=$FF00, holds=(JUMPS, ROUTINES, STATE)

   .segment JUMPS
           jmp play
   .segment ROUTINES
   play:   inc playing
           rts
   .segment STATE
   playing: uint8


A Region in a Region
--------------------

A region can be divided with ``in=``. Here, 4096 bytes are for data. The tables
grow up from the start and the buffers grow down from the end, so the room
between them is there for both:

.. code-block:: rp6asm

   .region data, at=$8000, end=$9000
   .region tables, in=data, holds=(SINE, COLORS)
   .region buffers, in=data, end=data+sizeof(data), holds=(LINE, SOUND)

``tables`` has no address of its own, so it begins where ``data`` begins.
``buffers`` ends where ``data`` ends. ``-m`` shows the inner regions below the
outer one:

.. code-block:: text

   $8000-$8FFF                    3244  data, a region
   $8000-$8103                    3244    tables, a region
   $8000-$80FF     256                      SINE, rom
   $8100-$8103       4                      COLORS, rom
   $8DB0-$8FFF                    3244    buffers, a region
   $8DB0-$8DFF              80              LINE, none
   $8E00-$8FFF             512              SOUND, none


.. _rp6asm-overlays:

Overlays
========

A game can have more levels than fit in memory. It needs the code and the data
of only one level at a time, so when the player goes on to the next level, that
level can take the place of the one before. Parts of a program that use the
same memory at different times are **overlays**. This game has two levels:

.. code-block:: rp6asm
   :caption: levels.asm

   .include "rp6asm.inc"

   .region level, at=$4000, size=$0400

   .overlay castle, in=level
   run:    stz doors
           write_xstack "The castle\r\n", #STDOUT
           rts
   doors:  uint8
   .end

   .overlay cave, in=level
   run:    write_xstack "The cave\r\n", #STDOUT
           rts
   .end

The lines from ``.overlay`` to its ``.end`` are the overlay. Its labels are its
own, so the castle and the cave both have a ``run``. It can have segments too,
and those are also its own.

``in=`` is the region where the overlay runs. Both overlays begin at the first
address of the region and take turns in it. Without ``size=``, the region is as
large as its largest overlay.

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
and the source has to say where. ``bytes(castle)`` is the bytes of the castle.
Put them in extended RAM with ``.byte``, or in a file with ``.asset``.
`Overlays in Extended RAM`_ and `Overlays in Files`_ show both.

Reserved memory has no bytes to copy. After the castle is loaded, ``doors`` has
an unknown value, so ``castle.run`` stores a 0 there first.


Addresses, Sizes, and Bytes
---------------------------

The name of a segment, a region, or an overlay is a symbol, and it is the first
address. In ``levels.asm``, ``castle`` is $4000. These tell more:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Written as
     - What it is
   * - ``sizeof(castle)``
     - How many bytes it has in memory. These are 35: 34 bytes of
       instructions, and one that is reserved for ``doors``.
   * - ``castle+sizeof(castle)``
     - The address after the last byte.
   * - ``castle.doors``
     - A label in it. With a segment, ``CODE.reset`` is the same label as
       ``reset``.
   * - ``bytes(castle)``
     - The bytes that have to be loaded. ``len(bytes(castle))`` is 34.

The text that the castle prints is not among its bytes. `The RP6ASM Segment and
Overlays`_ shows how to put it there.

Copy ``len(bytes(castle))`` bytes to ``castle``, and the castle is there. That
is what ``bytes()`` promises, so RP6ASM gives an error where it isn't true,
such as when there is reserved memory between the bytes. Put the variables
last, as ``doors`` is.

The bytes of a region don't include those of the overlays in it. The name of an
overlay goes before the name of its segment, as in ``sizeof(game.CODE)``.

``bytes()`` takes a label with data too, such as ``bytes(title)``.


Overlays in Extended RAM
------------------------

The bytes of both levels can be in extended RAM, which is loaded before the
program starts. This is the rest of ``levels.asm``:

.. code-block:: rp6asm
   :caption: levels.asm, continued

   .segment COPIES, in=XRAM
   castle_copy: .byte bytes(castle)
   cave_copy: .byte bytes(cave)

   .segment CODE
   reset:  lda #<castle_copy
           ldx #>castle_copy
           ldy #len(bytes(castle))
           jsr load
           jsr castle.run
           lda #<cave_copy
           ldx #>cave_copy
           ldy #len(bytes(cave))
           jsr load
           jsr cave.run
           ria_exit #0

   load:   sta RIA_ADDR0           ; A and X: the address in extended RAM
           stx RIA_ADDR0+1
           lda #1
           sta RIA_STEP0
           ldx #0
   @loop:  lda RIA_RW0
           sta level,x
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
the ones from ``.segment COPIES`` on:

.. code-block:: rp6asm

   .asset "castle"
           .byte bytes(castle)
   .end

   .asset "cave"
           .byte bytes(cave)
   .end

   .segment CODE
   reset:  open_file "ROM:castle", #O_RDONLY
           jsr load
           jsr castle.run
           open_file "ROM:cave", #O_RDONLY
           jsr load
           jsr cave.run
           ria_exit #0

   load:   sta fd                  ; the file descriptor
           read_xstack #max(len(bytes(castle)), len(bytes(cave))), fd
           xstack_pop level
           close_file fd
           rts

   fd:     uint8

``read_xstack`` reads the asset to the XSTACK, and ``xstack_pop`` copies what
was read to the region. ``max()`` gives the size of the larger level. The
XSTACK holds 512 bytes. For a larger overlay, call ``read_xstack`` again for
the next part, and copy that with ``xstack_pop level+512``.


Data Overlays
-------------

Overlays can take turns in extended RAM too, such as the sprites of each level.
``in=XRAM`` puts a region there, and the overlays in it are in extended RAM
with it:

.. code-block:: rp6asm

   .region sprites, in=XRAM, at=$C000, size=$0400

   .overlay people, in=sprites
   king:   .byte file("king.bin")      ; 512 bytes
   guard:  .byte file("guard.bin")     ; 512 bytes
   .end

   .overlay animals, in=sprites
   bat:    .byte file("bat.bin")       ; 512 bytes
   .end

   .asset "people"
           .byte bytes(people)
   .end

   .asset "animals"
           .byte bytes(animals)
   .end

``read_xram`` reads an asset straight into extended RAM. These lines load the
sprites of the castle. ``people.king`` and ``people.guard`` are then the
addresses of the two images:

.. code-block:: rp6asm

           open_file "ROM:people", #O_RDONLY
           sta fd
           read_xram #sprites, #sizeof(sprites), fd
           close_file fd

Such an overlay holds data only, because the 6502 can't run instructions in
extended RAM. ``-m`` shows the region in the table of extended RAM:

.. code-block:: text

   XRAM          bytes    room    left
   $0000-$BFFF                   49152  (free)
   $C000-$C3FF                       0  sprites, a region
   $C000-$C3FF    1024               0    people, an overlay, init=bytes, in the asset "people"
   $C000-$C3FF    1024                      org_C000, bytes
   $C000-$C1FF     512             512    animals, an overlay, init=bytes, in the asset "animals"
   $C000-$C1FF     512                      org_C000, bytes
   $C400-$FFFF                   15360  (free)


More Lines for an Overlay
-------------------------

The code of a level is easier to work on in a file of its own, while the lines
that place the levels stay together at the top of the source. An ``.overlay``
with a name that was used before adds to that overlay. Its options are on the
first line:

.. code-block:: rp6asm

   .overlay castle
   unlock: inc doors
           inc keys
           rts

   .in ZEROPAGE
   keys:   uint8                   ; stays when the cave is loaded
   .end
   .end

The player keeps the keys after leaving the castle, so ``keys`` can't be in the
overlay. ``.in ZEROPAGE`` puts it in zero page with the other variables of the
program. Its name still belongs to the overlay, so it is ``castle.keys``
outside.

These lines go on where the ones before ended, which is after ``doors``. The
reserved byte would then be between the bytes of the castle. In an overlay that
is written in several places, give the variables a segment of their own,
such as with a ``.segment THINGS`` before ``doors``. RP6ASM puts a segment that
only reserves memory after the others.


Placing an Overlay
------------------

Most overlays need only ``in=``. An overlay takes the same options as a
segment, which `Placing a Segment`_ lists. They are for a region where several
things are in memory at once, such as a level and its music, and for an overlay
without a region. These are its own options:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it does
   * - ``public=``
     - The names that the rest of the program can use. See `Private Names`_.
   * - ``sentinel=``, ``is=``
     - The byte that says whether the overlay is in memory. See `The
       Sentinel`_.

Overlays that begin at the same address take turns, and so do overlays that
end at the same address with ``end=``. All others can be in memory at the same
time, so they must not overlap. If the cave had ``at=$4008``, it would reach
into the castle, and RP6ASM would stop with this error:

.. code-block:: text

   levels.asm:12:1: error: overlay 'cave' overlaps overlay 'castle' by 27 bytes at $4008

These lines in ``levels.asm`` add sound effects and two songs. The effects and
one of the songs are then in memory with either level:

.. code-block:: rp6asm

   .region level, at=$4000, size=$0400
   .region songs, in=level, end=level+sizeof(level), align=256

   .overlay march, in=songs
           .byte file("march.bin")     ; 300 bytes
   .end

   .overlay waltz, in=songs
           .byte file("waltz.bin")     ; 200 bytes
   .end

   .overlay effects, in=level, end=songs
           .byte file("effects.bin")   ; 100 bytes
   .end

   .asset "march"
           .byte bytes(march)
   .end

   .asset "waltz"
           .byte bytes(waltz)
   .end

   .asset "effects"
           .byte bytes(effects)
   .end

``songs`` is at the end of ``level``, and begins at a multiple of 256. It has
no size, so it is as large as the longer song. The effects end where ``songs``
begins, and the castle and the cave still take turns at the first address of
``level``:

.. code-block:: text

   $4000-$43FF                     589  level, a region
   $4000-$4022      34       1     377    castle, an overlay, init=bytes, in COPIES
   $4000-$4022      34       1              org_4000, bytes
   $4000-$401E      31             381    cave, an overlay, init=bytes, in COPIES
   $4000-$401E      31                      org_4000, bytes
   $419C-$41FF     100             377    effects, an overlay, init=bytes, in the asset "effects"
   $419C-$41FF     100                      org_419C, bytes
   $4200-$432B                     212    songs, a region
   $4200-$432B     300             212      march, an overlay, init=bytes, in the asset "march"
   $4200-$432B     300                        org_4200, bytes
   $4200-$42C7     200             312      waltz, an overlay, init=bytes, in the asset "waltz"
   $4200-$42C7     200                        org_4200, bytes


The Sentinel
------------

The castle and the cave have the same addresses, so when a program stops at
$4010, the debugger has to find out which of them is there before it can show
the right source line. It compares memory with the bytes of each overlay. That
is a guess when two overlays are much alike, or when a program changes most of
the bytes of one. A program can say which overlay is loaded, in a byte that it
keeps for this, the **sentinel**:

.. code-block:: rp6asm

   .overlay castle, in=level, sentinel=current, is=1

   .overlay cave, in=level, sentinel=current, is=2

The castle is in memory while the byte at ``current`` is 1, and the cave while
it is 2. Without ``is=``, an overlay is in memory while its sentinel is not 0.

``sentinel=`` adds no code. The program stores the values itself: 0 before it
loads an overlay, and the number of the overlay afterward. The sentinel is a
label in RAM or in extended RAM, outside the overlay. RAM has unknown values
when a program starts, so the program stores a 0 in a sentinel in RAM first.
`A Map of Memory`_ has such a program.


Overlays in Memory at the Start
-------------------------------

Some code runs only once, when the program starts, such as the title screen of
a game. It can use the memory where the first level goes later. ``init=rom``
promises that the values of an overlay are there when the program starts, so
the ROM loads them to the place where the overlay runs:

.. code-block:: rp6asm

   .overlay title, in=level, init=rom
   run:    stz blinks
           write_xstack "The title\r\n", #STDOUT
           rts
   blinks: uint8
   .end

   .segment CODE
   reset:  jsr title.run           ; it is there already

The promise is about every value in the overlay. Reserved memory has none, so
an overlay with variables can promise it too. When the ROM loads only a part of
an overlay, and the program brings the rest, write ``init=rom`` after the
segments that are there at the start, and not after the overlay.

Only one of the overlays that take turns at a place can be there at the start.
To load the title again later, put ``bytes(title)`` in an asset as well.


Overlays in an Overlay
----------------------

A ROM can have a small loader that stays in memory, and several games that the
loader reads from assets. Each game fills most of memory, and has levels that
take turns. Such a game is an overlay without ``in=``. It has segments with
addresses of their own, and regions and overlays inside it. Here is a loader
with a game:

.. code-block:: rp6asm
   :caption: loader.asm

   .include "rp6asm.inc"

   .segment LOADER, end=$FF00              ; always there

   .overlay game, sentinel=playing
   .segment VARIABLES, at=$00
   .region  level, at=$4000, size=$0400
   .region  main, end=LOADER, holds=(CODE, TABLES)

   .overlay castle, in=level
   run:    inc lives
           rts
   .end

   .overlay cave, in=level
   run:    dec lives
           rts
   .end

   .in VARIABLES
   lives:  uint8
   .end

   .segment CODE
   begin:  lda scores
           sta lives
           ria_exit lives

   .segment TABLES
   scores: uint8([3, 2, 1])
   .end overlay game

   .asset "game"
           .byte bytes(game)
   .end

   .asset "castle"
           .byte bytes(game.castle)
   .end

   .asset "cave"
           .byte bytes(game.cave)
   .end

   .segment LOADER
   reset:  open_file "ROM:game", #O_RDONLY
           sta fd
           read_xstack #len(bytes(game)), fd
           xstack_pop game
           close_file fd
           inc playing
           jmp game.begin

   fd:     uint8(0)
   playing: uint8(0)                       ; the sentinel of the game

The regions and the overlays of ``game`` are its own, as its segments and
labels are. Outside it, they are ``game.main``, ``game.castle``, and
``game.castle.run``.

``bytes(game)`` is the bytes of the segments of ``game``, ``CODE`` and
``TABLES``, which follow one another in memory. ``game`` is the address of the
first of them. The castle and the cave are not among its bytes, and have assets
of their own.

The game here only copies a number to ``lives`` and ends, with the exit code 3.


Several Overlays in One File
----------------------------

A game often begins with code that sets up its variables and is never needed
again. As an overlay, that code can give its memory to something else
afterward. These lines in the overlay ``game`` of ``loader.asm`` put it just in
front of the rest, and ``begin`` calls ``startup.run``:

.. code-block:: rp6asm

   .overlay startup, end=main
   run:    lda scores
           sta lives
           rts
   .end

An asset can have the bytes of both, one after the other. The loader then reads
them in one go, to the address of the first:

.. code-block:: rp6asm

   .asset "game"
           .byte bytes(game.startup), bytes(game)
   .end

           read_xstack #len(bytes(game.startup)) + len(bytes(game)), fd
           xstack_pop game.startup

With two addresses in front, a loader can read from the file where the rest of
it goes and where the game begins. It then works for every game:

.. code-block:: rp6asm

   .asset "game"
           .word game.startup, game.begin
           .byte bytes(game.startup), bytes(game)
   .end


Packed Overlays
---------------

A `function of Python <Values from Python_>`_ can take the bytes of the castle
and give back other bytes. This one packs the castle. It replaces equal bytes
that follow one another by their number and the byte. That suits maps and
pictures. Code rarely has equal bytes in a row, and needs a better method:

.. code-block:: rp6asm

   def pack(data):
       """Pairs of a number and a byte, and a 0 at the end."""
       pairs = []
       for byte in data:
           if pairs and pairs[-1][1] == byte and pairs[-1][0] < 255:
               pairs[-1][0] += 1
           else:
               pairs.append([1, byte])
       return pairs, 0

   .asset "castle"
           .byte pack(bytes(castle))
   .end

The packed bytes can also stay in memory. Give them a segment at the end of
RAM, where it can grow without moving anything else:

.. code-block:: rp6asm

   .segment PACKED, end=$FF00
   castle_packed: .byte pack(bytes(castle))

``unpack`` puts the castle in the region. ``source`` and ``target`` are
pointers in zero page. Store the address of ``castle_packed`` in ``source`` and
that of ``castle`` in ``target`` before the call:

.. code-block:: rp6asm

   unpack: lda (source)            ; the number
           beq @done
           tax
           ldy #1
           lda (source),y          ; the byte
   @fill:  sta (target)
           inc target
           bne @same
           inc target+1
   @same:  dex
           bne @fill
           lda source              ; the next pair
           clc
           adc #2
           sta source
           bcc unpack
           inc source+1
           bra unpack
   @done:  rts

In front of the code, they would move it. The castle has the addresses of the
subroutines that it calls in its bytes, so those would change, and then the
packed bytes again. RP6ASM works them out a few times, and stops with an error
if they still change.


The RP6ASM Segment and Overlays
-------------------------------

Every part of a program can make API calls, so the routines in `The RP6ASM
Segment`_ have to stay in memory. RP6ASM puts them in free memory outside your
regions. To choose the place yourself, name the segment in the map of your
program:

.. code-block:: rp6asm

   .segment RP6ASM, in=main

The ``holds=`` of a region can name ``RP6ASM`` too, as in `A Map of Memory`_.

The text in a call such as ``write_xstack "The castle\r\n", #STDOUT`` is in
that segment too, and stays in memory with it. That doesn't matter for a few
words. A level with a long story should have its text in the overlay, where it
makes room for the next level. Give the text a label, and write that:

.. code-block:: rp6asm

   .overlay castle, in=level
   run:    write_xstack story, #STDOUT
           rts
   story:  .byte "The castle\r\n"
   .end


A Map of Memory
---------------

The first lines of this program are a map: they say what is in memory, where,
and when. The code comes after the map. The game has a forest and a tower,
and one of them is in memory at a time:

.. code-block:: rp6asm
   :caption: adventure.asm

   .include "rp6asm.inc"

   ; ---- always there
   .segment ZEROPAGE, at=$00
   .region  main, at=$0200, max=place, holds=(CODE, RP6ASM)

   ; ---- the place where the player is
   .region  place, at=$4000, size=$0200
   .overlay forest, in=place, sentinel=here, is=1, public=(enter)
   .end
   .overlay tower, in=place, sentinel=here, is=2, public=(enter)
   .end

   .asset "forest"
           .byte bytes(forest)
   .end
   .asset "tower"
           .byte bytes(tower)
   .end

   .in ZEROPAGE
   here:   uint8                   ; the sentinel
   fd:     uint8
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
           read_xstack #sizeof(place), fd
           xstack_pop place
           close_file fd
           pla
           sta here
           rts

   .overlay forest
   enter:  write_xstack "You are in a forest.\r\n", #STDOUT
           rts
   .end

   .overlay tower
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

   RAM           bytes    room    left
   $0000-$0001               2     254  ZEROPAGE, none
   $0002-$00FF                     254  (free)
   $0100-$01FF                          (the stack)
   $0200-$0320                   15583  main, a region
   $0200-$0284     133                    CODE, rom
   $0285-$0320     156                    RP6ASM, rom
   $0321-$3FFF                   15583  (free)
   $4000-$41FF                     481  place, a region
   $4000-$401E      31             481    forest, an overlay, there while here = 1, init=bytes, in the asset "forest"
   $4000-$401E      31                      org_4000, bytes
   $4000-$401E      31             481    tower, an overlay, there while here = 2, init=bytes, in the asset "tower"
   $4000-$401E      31                      org_4000, bytes
   $4200-$FEFF                   48384  (free)

In an :ref:`emulator script <emu-scripting>`, to read what is in an overlay is
an error while the sentinel says that the overlay is not loaded. This script
stops in the forest, and its second line fails:

.. code-block:: text

   run to forest.enter
   val(tower.enter, uint8)

.. code-block:: text

   adventure.txt:2: overlay 'tower' is not loaded


What Is in Memory
=================

When a program no longer fits, or you wonder how much room is left, the option
``-m`` prints a table of the memory. This is the one for the ``levels.asm``
that keeps its `Overlays`_ in extended RAM:

.. code-block:: text

   RAM           bytes    room    left
   $0000-$00FF                     256  (free)
   $0100-$01FF                          (the stack)
   $0200-$023A      59                  CODE, rom
   $023B-$026C      50                  RP6ASM, rom
   $026D-$3FFF                   15763  (free)
   $4000-$43FF                     989  level, a region
   $4000-$4022      34       1     989    castle, an overlay, init=bytes, in COPIES
   $4000-$4022      34       1              org_4000, bytes
   $4000-$401E      31             993    cave, an overlay, init=bytes, in COPIES
   $4000-$401E      31                      org_4000, bytes
   $4400-$FEFF                   47872  (free)

   XRAM          bytes    room    left
   $0000-$0040      65                  COPIES, rom
   $0041-$FFFF                   65471  (free)

The parts of a region or an overlay are indented below it, and so are the
regions and overlays inside it. ``bytes`` is how many have values, ``room``
is how many are reserved, and ``left`` is how many bytes something can still
grow before it reaches its limit. A part without a number there shares the one
of the region that it is in, or of the free memory after it. After the name of
an overlay is where its bytes are kept. An overlay with a `sentinel <The
Sentinel_>`_ has it there too, as in ``there while current = 1``. When all its
values get there in the same way, ``init=`` says how.

A segment named ``org_`` and an address is one that ``.org`` began, as `Fixed
Addresses`_ describes, or has the lines that come before any ``.segment``. `The
RP6ASM Segment`_ has the texts and the routines that the API calls use.

The table of extended RAM has the same form. When the ROM has assets, a third
table shows the size of each one. The option ``-l`` puts the tables at the end
of the listing.


Checks and Warnings
===================

``.assert`` states something that must be true. If it isn't, RP6ASM prints the
message and doesn't write a ROM. Use it for what the code depends on but
doesn't show:

.. code-block:: rp6asm

   colors: uint8([1, 3, 7, 15])

   .assert len(colors) == 4, "there must be 4 colors"

In a Python function, which `Values from Python`_ describes,
``error("message")`` does the same, and ``warning("message")`` gives a
warning.

A **warning** is about a line that can be assembled but may not do what you
meant. The ROM is still written. You get one for a program without a ``reset``,
and for ``lda 'A'``, which loads the byte at address $41. ``lda #'A'`` loads
the character. To load the byte and get no warning, write ``lda z:'A'``.


Counting Cycles
===============

At 8 MHz, the 6502 has 133,333 clock cycles for each of the 60 frames in a
second. When a game can't keep up, it helps to know how many its loops take.
Every instruction takes a known number of cycles, and the option ``-l`` writes
a **listing** that shows them, after the address and the bytes of the line:

.. code-block:: text

   0200  A0 00        2          copy:   ldy #0
   0202  B1 10        5+         @loop:  lda (source),y
   0204  91 12        6                  sta (target),y
   0206  C8           2                  iny
   0207  D0 F9        2+                 bne @loop
   0209  60           6                  rts

A ``+`` means that the instruction can take longer. A branch takes one more
cycle when it jumps, and another when the jump crosses a multiple of 256. Some
instructions take longer when adding X or Y to an address carries it past a
multiple of 256.

``cycles()`` counts the instructions from one label up to another. ``.min`` is
the fewest cycles that they can take, and ``.max`` is the most:

.. code-block:: rp6asm

   top:    lda (source),y
           sta (target),y
           iny
           bne top
   bottom:

   .assert cycles(top, bottom).max <= 20, "the loop is too slow"

Every instruction counts once, so for a loop this is the time of one pass. In
decimal mode, ``adc`` and ``sbc`` take one more cycle, which isn't counted. To
measure a program while it runs, use the command :ref:`profile <emu-profile>`
of the emulator.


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
comment starts with ``#``, and hexadecimal is ``0xFF``. Define a function
before the line that uses it.

Python can use the labels and constants of the program by their names. For this
reason, a variable, a function, or a module of Python can't have the name of a
label, a constant, or a macro. A module can get another name when it is
imported, as in ``import time as clock``, because ``time`` is an API call. The
parameters and variables inside a function are its own, and can have any name.

A small picture is easy to draw in the source, as text on several lines between
``"""``. This function makes a byte from every row of it:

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

``.byte``, ``.word``, and the classes take the arrays of NumPy like lists.
NumPy and Pillow are not part of Python, so install them first. This makes the
same table of a sine wave, and puts a picture in extended RAM, with a byte for
each pixel. ``file()`` finds the picture beside the source:

.. code-block:: rp6asm

   from io import BytesIO
   import numpy as np
   from PIL import Image

   sine:   .byte np.rint(50 + 50 * np.sin(np.arange(256) * 2 * np.pi / 256)).astype(int)

   .segment VIDEO, in=XRAM
   photo:  .byte np.array(Image.open(BytesIO(file("photo.png"))).convert("P"))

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

A macro always adds the same lines. A Python function can work out which
instructions are best: this one copies a few bytes without a loop, which is
faster, and more bytes with one. ``asm()`` assembles its text, which can use
the parameters and variables of the function. Such functions go in a ``.py``
file of their own:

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
   wait:   bra wait

   position:     uint16(0)
   old_position: uint16(0)
   title:  .byte "A game of forty characters in the title!"
   screen: .byte [0] * 40

The first ``copy`` becomes four instructions, and the second becomes the loop.
Labels in the text are private to each use, as in a macro. A ``.py`` file can
import ``uint8``, ``Struct``, and the other classes from ``rp6asm`` too.

An instruction does different things with ``#5`` and ``5``. A function can do
that too, when its parameter is marked ``raw``. ``value.value`` is then the
number or the address, and ``value.form`` says how it was written: ``"#"`` for
``#5``, ``"("`` for ``(pointer)``, ``"a"`` and ``"ax"`` for the registers, and
``""`` for a plain address. This function loads A with a number or from a
variable:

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

A loader and a game can be two programs in the same ROM. With both as a
``Program``, ``loader.write("game.rp6502", game)`` adds the memory and the
assets of ``game`` to the ROM of ``loader``. The ROM starts ``loader``.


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

The preset sets the CMake variable ``RP6ASM``, which the ``if()`` in
``CMakeLists.txt`` tests. From the command line, these build the project and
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

   score:  uint8(0)

   def test_double(emu):
       emu("""
           run to main
           call double 21
           expect status.a == 42
       """)

   def test_counts(emu):
       emu("run to main")
       assert emu("val(score)") == 0
       emu("run 1")
       assert emu("val(score)") != 0

The lines between the ``"""`` are an :ref:`emulator script <emu-scripting>`.
``call double 21`` runs the subroutine with 21 in A. Two more numbers after it
would go in X and Y. The rest is Python, and :ref:`Testing <sdk-testing>` on
the SDK page lists what ``emu`` can do.

In a `CMake project <CMake Projects_>`_, VS Code and ``ctest`` run the tests.
To run them from the command line, put the path of the emulator in the
environment variable ``RP6502_EMU``. The last command runs only the first test:

.. code-block:: text

   export RP6502_EMU=build/rp6asm/hello/rp6502-emu
   python3 tools/rp6asm.py score.asm --test
   python3 tools/rp6asm.py score.asm --test double

When every test passes, nothing is printed. A test that fails prints the line,
what was expected, what it was, and the state of the machine. With ``== 1`` in
place of ``== 0`` in ``test_counts``, that is:

.. code-block:: text

   score.asm:21: error: expected emu("val(score)") == 1, got 0 == 1
   PC=$0203 A=$00 X=$00 Y=$00 SP=$FD P=$06 OP=$00 BUSY=$00 RESB=1 SEED=...

A test with the parameter ``rom`` gets the path of the ROM in place of an
emulator, and starts the emulator itself with arguments for the program:

.. code-block:: rp6asm

   from rp6502 import Emu

   def test_level2(rom):
       with Emu(rom, "--", "level2") as emu:
           emu('wait "Level 2"')

Every test starts the program again, in a temporary directory that is deleted
afterward. To look at a file that a test wrote, give it a full path.
``file("data.bin")`` in a test reads the file beside the source.


Debugging
=========

In a `CMake project <CMake Projects_>`_, F5 in VS Code assembles the program
and debugs it in the :doc:`emu`. :ref:`Debugging <emu-debugging>` on the
emulator page describes the debugger. For an RP6ASM program:

- A breakpoint goes on a line that has an instruction. The instructions of a
  macro belong to the line that uses the macro, so Step Over runs the whole
  macro. Step Into can enter a routine of ``rp6asm.inc`` that the macro calls.
- Step Into follows a ``jsr`` into its subroutine, and the Call Stack shows
  the way back.
- The Variables view has the registers of the 6502, and under Globals every
  label that has data and is in memory. The data shows as its class says: a
  number, the elements of an array, or the fields of a structure.
- Point at a name in the source to see its address and what is there.
- Watches, and the conditions of breakpoints, are written in the :ref:`script
  language <emu-scripting>` of the emulator. A label is an address there, as it
  is in the source, and ``val(lives) == 0`` asks about the value at it.
- A breakpoint can be set in an `overlay <Overlays_>`_ before the program
  loads it.
- :ref:`The Debug Console <emu-debug-console>` reads and changes the machine
  while the program runs, with lines such as ``val(lives) = 99`` and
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
     - Defines a constant, as the line ``NAME = value`` at the top of the
       source would. It replaces a weak one, as `Defaults`_ describes. A name
       in a namespace or an overlay is written in full, as in
       ``-D player.SPEED=2``. Without ``=value``, it is 1. In a shell such as bash or PowerShell, put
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

These names have a meaning already, so a label, a constant, a macro or its
parameter, a class, a segment, a region, an overlay, or a namespace can't have
them. ``Map`` and ``level_map`` are fine, because only ``map`` is reserved. A
local label such as ``@next`` can have any of them. The field of a structure
can have any but the keywords, and can't begin with two underscores.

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
   delattr dir divmod eval exec format getattr globals hasattr hash
   hex id input isinstance issubclass iter len locals max min next
   oct open ord pow repr round setattr sorted sum vars

The functions of RP6ASM:

.. code-block:: text

   asm cycles error file print raw sizeof unsafe val warning

The classes of RP6ASM, and the names of the two memories:

.. code-block:: text

   int8 int16 int24 int32 int40 int48 int56 int64
   uint8 uint16 uint24 uint32 uint40 uint48 uint56 uint64
   Struct Union Symbol RAM XRAM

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
     - `Numbers and Expressions`_, `Lists`_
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
   * - ``( )`` after a class
     - `Numbers`_, `Structures`_
   * - ``[ ]``, an array, an element, or a list
     - `Numbers`_, `Structures`_, `Lists`_
   * - ``{ }``
     - `Macros`_
   * - ``a:``, ``z:``
     - `Addressing Modes`_
   * - ``.align``
     - `Alignment`_
   * - ``align=``
     - `Placing a Segment`_
   * - API call, ``open_file``, ...
     - `API Calls`_
   * - argument, parameter
     - `Macros`_, `API Calls`_
   * - array
     - `Numbers`_, `Variables`_, `Structures`_
   * - ``asm()``
     - `Instructions from Python`_, `Building from Python`_
   * - ``.assert``
     - `Checks and Warnings`_
   * - ``.asset``, ``ROM:``
     - `Assets`_, `Overlays in Files`_
   * - ``at=``, ``end=``
     - `Placing a Segment`_, `Regions`_
   * - ``bbr0``, ``bbs0``, ...
     - `Branches`_
   * - ``bmi`` after a call
     - `API Calls`_
   * - breakpoint, watch
     - `Debugging`_
   * - ``.byte``
     - `Bytes and Addresses`_, `Text`_, `Lists`_, `Files`_
   * - ``bytes()``, the bytes of a segment or an overlay
     - `Addresses, Sizes, and Bytes`_
   * - class, object
     - `Numbers`_, `Variables`_, `Structures`_
   * - ``cycles()``, ``.min``, ``.max``
     - `Counting Cycles`_
   * - ``-D``
     - `Conditions`_, `Defaults`_, `Options`_
   * - ``def``, ``import``, lines of Python
     - `Values from Python`_, `Instructions from Python`_
   * - ``--depfile``
     - `Options`_
   * - ``.elif``, ``.else``
     - `Conditions`_
   * - ``encode()``, code page
     - `Text`_
   * - ``.end``
     - `Conditions`_, `Loops`_, `Macros`_, and the other directives with lines
       in between
   * - ``.end for``, the words after ``.end``
     - `The Words after .end`_
   * - errno, ``RIA_ERRNO``, ``ENOENT``
     - `Why a Call Failed`_
   * - error messages
     - `Hello, World`_
   * - ``error()``, ``warning()``
     - `Checks and Warnings`_
   * - ``f_stat_t``, ``tm``
     - `Data in a Call`_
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
   * - ``in=XRAM``
     - `Extended RAM`_, `Segments in Extended RAM`_, `Data Overlays`_
   * - ``.include``
     - `Programs in Several Files`_
   * - ``init=``
     - `What a Segment Holds`_, `Overlays in Memory at the Start`_
   * - interrupt, ``rti``
     - `Interrupts and Vectors`_
   * - ``is=``
     - `The Sentinel`_
   * - ``jeq``, ``jne``, ...
     - `Branches`_
   * - keyboard
     - `Segments in Extended RAM`_
   * - ``-l``, listing, ``+`` after the cycles
     - `Counting Cycles`_
   * - ``len()``
     - `Numbers`_, `Structures`_
   * - library
     - `Libraries`_
   * - ``-m``, memory table
     - `What Is in Memory`_, `Segments`_
   * - ``.macro``
     - `Macros`_
   * - ``max=``
     - `Placing a Segment`_
   * - ``min=``
     - `Placing a Segment`_
   * - ``.namespace``
     - `Namespaces`_
   * - NumPy, Pillow
     - `Values from Python`_
   * - ``-o``
     - `Options`_
   * - offset of a field
     - `Structures`_
   * - ``.once``
     - `Programs in Several Files`_
   * - ``.op``, ``O_RDONLY``, the constants of a call
     - `API Calls`_
   * - ``.optional``
     - `Libraries`_
   * - ``.org``
     - `Fixed Addresses`_
   * - ``org_0200``
     - `Fixed Addresses`_, `What Is in Memory`_
   * - ``.overlay``
     - `Overlays`_, `More Lines for an Overlay`_, `Overlays in an Overlay`_
   * - packing, compressing
     - `Packed Overlays`_
   * - ``print()``
     - `Values from Python`_
   * - printing text, ``STDOUT``
     - `Hello, World`_, `Data on the XSTACK`_
   * - ``Program``, ``BuildError``
     - `Building from Python`_
   * - ``public=``
     - `Private Names`_
   * - ``raw``
     - `Instructions from Python`_
   * - reading a file, ``STDIN``
     - `API Calls`_, `Data on the XSTACK`_
   * - ``.region``
     - `Regions`_, `A Region in a Region`_, `Data Overlays`_
   * - registers that a call changes
     - `API Calls`_
   * - reserved names
     - `Reserved Names`_
   * - ``reset``
     - `Where a Program Starts`_
   * - reserved memory, room for a variable
     - `Variables`_, `Structures`_
   * - ``RAM``, ``XRAM``
     - `Segments in Extended RAM`_
   * - ``RESET_VECTOR``, ``IRQ_VECTOR``, ``NMI_VECTOR``, vector
     - `Interrupts and Vectors`_
   * - ``RIA_ADDR0``, ``RIA_RW0``, ``RIA_STEP0``
     - `Extended RAM`_
   * - ``ria_exit``
     - `Hello, World`_
   * - ``rp6502_asm()``, VS Code, F5
     - `CMake Projects`_
   * - ``rp6asm.inc``
     - `Names of the Picocomputer`_, `API Calls`_
   * - ``RP6ASM``, the segment
     - `The RP6ASM Segment`_, `The RP6ASM Segment and Overlays`_
   * - ``.segment``
     - `Segments`_, `Placing a Segment`_
   * - self-modifying code
     - `Self-Modifying Code`_
   * - ``sentinel=``
     - `The Sentinel`_, `A Map of Memory`_
   * - ``size=``
     - `Placing a Segment`_, `Regions`_
   * - ``sizeof()``
     - `The Size of Data`_, `Addresses, Sizes, and Bytes`_
   * - ``Struct``, ``Union``, structure, field
     - `Structures`_
   * - symbol, value
     - `Symbols and Values`_
   * - text in an overlay
     - `The RP6ASM Segment and Overlays`_
   * - tiles, sprites, video modes
     - `Extended Registers`_
   * - table of texts
     - `Macros`_
   * - ``--test``, ``test_...()``, ``emu``, ``rom``, ``RP6502_EMU``
     - `Testing`_
   * - ``uint8``, ``int16``, ...
     - `Numbers`_, `Variables`_
   * - ``unsafe()``
     - `Private Names`_
   * - ``val()``
     - `API Calls`_
   * - ``.weak``
     - `Defaults`_
   * - ``.word``
     - `Bytes and Addresses`_, `Lists`_
   * - ``xreg``
     - `Extended Registers`_
   * - ``xstack_push``, ``xstack_pop``, ``xstack_drop``
     - `Data on the XSTACK`_
   * - zero page
     - `Zero Page`_, `Addressing Modes`_
