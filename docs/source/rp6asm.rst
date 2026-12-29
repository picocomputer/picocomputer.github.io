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
at $0200, after zero page and the stack. The 6502 starts running at the label
``start``. If there is no ``start``, it begins at the first instruction in the
file.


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

``file()`` reads a file, such as a font or a picture, and ``.byte`` puts its
bytes in the program:

.. code-block:: rp6asm

   font:   .byte file("font.bin")

RP6ASM looks for the file in the directory of the source.


Variables
=========

The best place for variables is zero page, where instructions are shorter and
faster. A pointer for ``lda (pointer),y`` must be there. This program has two
variables in zero page:

.. code-block:: rp6asm

   .region zeropage, at=$00

   .segment zeropage
   pointer: .res 2
   lives:   .byte 3

   .segment CODE
   start:  dec lives

A **region** is a place in memory. ``.region`` gives it a name and an address.
A **segment** is a part of the program that has a name. The lines after
``.segment zeropage`` go to the region ``zeropage``, one after the other. The
lines after ``.segment CODE`` go to the rest of the program, which starts at
$0200. ``CODE`` is also where lines go before the first ``.segment``.

The bytes of ``zeropage`` are in the ROM and are loaded before the program
starts. So ``lives`` starts as 3, and ``pointer`` starts as 0. When there are
more variables than fit in zero page, RP6ASM reports an error.

``.in`` sends only the lines up to its ``.end`` to a segment. A subroutine can
keep its variables next to its instructions this way:

.. code-block:: rp6asm

   .in zeropage
   seed:   .byte 1
   .end

   random: lda seed                ; the next of 255 numbers, in A
           asl a
           bcc @done
           eor #$1D
   @done:  sta seed
           rts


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


Interrupts
==========

An interrupt makes the 6502 leave what it is doing, run an interrupt handler,
and go back. This program counts seconds that way, whatever else it does:

.. code-block:: rp6asm
   :caption: seconds.asm

   .include "rp6502.inc"

   .region zeropage, at=$00

   .in zeropage
   seconds: .byte 0
   frames:  .byte 60
   .end

   .vector irq=tick

   start:  lda #RIA_IRQ_VSYNC      ; an interrupt 60 times a second
           sta RIA_IRQ
           cli                     ; let interrupts in
   wait:   lda seconds
           cmp #10
           bne wait
           stz RIA_A               ; exit after 10 seconds
           stz RIA_X
           lda #RIA_OP_EXIT
           sta RIA_OP

   tick:   bit RIA_IRQ             ; reading it ends the request
           dec frames
           bne done
           inc seconds
           pha
           lda #60
           sta frames
           pla
   done:   rti

A **vector** is a place where the 6502 finds an address to go to. ``.vector``
fills it in. ``irq=`` is the handler for interrupts and for the instruction
``brk``. ``nmi=`` is the handler for the NMI, the interrupt that ``sei``
doesn't stop. ``reset=`` is where the program starts, in place of the label
``start``. A line can set several, with commas between them.

:ref:`IRQ <api-irq>` lists the events that can interrupt the 6502.


Extended RAM
============

Pictures, sprites, and sounds go in the 64 KB of extended RAM, outside the
address space of the 6502. ``space=xram`` puts a region there. This program
shows a picture:

.. code-block:: rp6asm
   :caption: picture.asm

   .include "rp6502.inc"

   .region graphics, at=$0000, space=xram

   .segment graphics
   picture:
           .byte file("picture.bin")   ; 320 by 240 pixels, 16 colors
   config: .byte 0, 0                  ; doesn't repeat across or down
           .word 0, 0                  ; its place on the canvas
           .word 320, 240              ; its size
           .word picture, $FFFF        ; its pixels, the built-in palette

   .segment CODE
   start:  xreg 1, 0, 0, 1                 ; the 320x240 canvas
           xreg 1, 0, 1, 3, 2, config, 0   ; mode 3 with 16 colors, plane 0
   wait:   bra wait

The region ``graphics`` is in the ROM, and is loaded into extended RAM before
the program starts. ``picture`` and ``config`` are addresses in extended RAM.
:ref:`Mode 3 <vga-mode-3>` describes the values after ``config``.

Instructions such as ``lda`` can't reach extended RAM. A program goes through
registers of the RIA. Write an address to RIA_ADDR0, and RIA_RW0 is the byte at
that address. RIA_STEP0 is added to the address after each byte. This moves the
picture 20 pixels to the right:

.. code-block:: rp6asm

           lda #<(config+2)        ; the first .word of config
           sta RIA_ADDR0
           lda #>(config+2)
           sta RIA_ADDR0+1
           lda #1
           sta RIA_STEP0
           lda #<20
           sta RIA_RW0
           lda #>20
           sta RIA_RW0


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

   .segment zeropage
   ball:   .res Ball

   .segment CODE
   move:   clc                     ; x = x + speed
           lda ball.x
           adc ball.speed
           sta ball.x
           bcc @done
           inc ball.x+1
   @done:  rts

``.struct`` only describes a ball and adds nothing to the program. ``.res
Ball`` makes room for a ball, and then ``ball.speed`` is the address of its
speed.

After the name of the struct, a field is its distance from the beginning, so
``Ball.speed`` is 3. ``Ball.size`` is the size of all the fields, 4 bytes. With
these, a program can have many balls, and X can say which one:

.. code-block:: rp6asm

   balls:  .res 8 * Ball.size

   faster: ldx #7 * Ball.size      ; the last of the 8 balls
   @loop:  inc balls+Ball.speed,x
           txa
           sec
           sbc #Ball.size          ; the ball before it
           tax
           bpl @loop
           rts

A field can be a struct too. The fields between ``.union`` and its ``.end`` all
begin at the same place, which gives the same bytes more than one name:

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

   player: .res Player

           lda player.ball.speed
           lda player.score_high   ; the same byte as player.score+1


Regions
=======

A buffer doesn't have to be in the ROM, because the program fills it. This
program has a buffer of 8 KB after its code:

.. code-block:: rp6asm

   .region CODE, at=$0200, holds=(CODE, bss(buffers))

   .segment buffers
   buffer: .res 8192

   .segment CODE
   start:  stz buffer

A region holds the segment that has its name. ``holds=`` lists other segments
for it instead, in the order that they have in memory. A segment in ``bss()``
is room for variables. It isn't in the ROM, so its bytes have unknown values
when the program starts.

A program can have as many regions as it needs. This one keeps its tables at
the end of RAM:

.. code-block:: rp6asm

   .region tables, end=$FF00

   .segment tables
   squares:
   .for i in range(256)
           .word i * i
   .end

Regions that overlap are an error. So is a region that goes past a limit that
it was given, and the message says by how many bytes. These go after the name
of the region:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Option
     - What it does
   * - ``at=$8000``
     - The region begins at this address.
   * - ``end=$FF00``
     - The region ends just before this address. RP6ASM works out where it
       begins.
   * - ``min=``, ``max=``
     - Limits. The region can't begin before ``min=``, and it must end before
       ``max=``.
   * - ``size=``
     - The most bytes that the region can have.
   * - ``space=xram``
     - The region is in extended RAM.
   * - ``holds=``
     - The segments in the region.
   * - ``public=``
     - The labels that the rest of the program can use, as in a scope. Without
       it, all of them.

After the name of a region, ``.start`` is its first address, ``.end`` is the
address after its last byte, and ``.size`` is how many bytes it has. The
program can use them as numbers. So can another region:

.. code-block:: rp6asm

   .region music, at=$4000
   .region effects, at=music.end   ; right after the music

Several files can add to the same segment. Here, each file of a game adds its
commands to a table. ``order=1`` puts the lines after all the others in the
segment, wherever they are in the source, and ``order=-1`` puts them before:

.. code-block:: rp6asm

   .region commands, at=$3000

   .in commands, order=1
           .word 0                 ; marks the end of the table
   .end

   .in commands
           .word look
   .end

   .in commands
           .word open_door
   .end


Assets
======

An **asset** is a file in the ROM. A program opens it while it runs, so a ROM
can hold more than fits in memory. This adds the help text of the program and a
map for its second level:

.. code-block:: rp6asm

   .asset "help", file("help.txt")
   .asset "level2", file("level2.bin")

The first value is the name of the asset, and the values after it are what is
in it. They can be anything that ``.byte`` takes. The asset named ``help`` is
the :ref:`help text of the ROM <sdk-assets>`.

A program opens the second asset as ``ROM:level2``. This program reads the map,
40 by 30 bytes, into extended RAM:

.. code-block:: rp6asm
   :caption: map.asm

   .include "rp6502.inc"

   .region zeropage, at=$00
   .region map, at=$0000, space=xram, holds=bss(map)

   .asset "level2", file("level2.bin")

   .in zeropage
   fd:     .res 1
   .end

   .in map
   tiles:  .res 40 * 30
   .end

   start:  jsr load
           stz RIA_A
           stz RIA_X
           lda #RIA_OP_EXIT
           sta RIA_OP

   load:   ldx #size(name, name_end)
   @push:  lda name-1,x            ; the name, last character first
           sta RIA_XSTACK
           dex
           bne @push
           lda #1                  ; O_RDONLY
           sta RIA_A
           stz RIA_X
           lda #RIA_OP_OPEN
           sta RIA_OP
           jsr RIA_SPIN
           sta fd                  ; the file descriptor

   .for value in [>tiles, <tiles, >map.size, <map.size]
           lda #value              ; where to, and how many bytes
           sta RIA_XSTACK
   .end
           lda fd
           sta RIA_A
           lda #RIA_OP_READ_XRAM
           sta RIA_OP
           jsr RIA_SPIN

           lda fd
           sta RIA_A
           lda #RIA_OP_CLOSE
           sta RIA_OP
           jmp RIA_SPIN

   name:   .byte "ROM:level2"
   name_end:

:ref:`Making an API Call <api-call>` explains these steps.


Overlays
========

The code of a game can be larger than the memory for it. **Overlays** are parts
of a program that take turns in the same place. A game needs the code of only
one level at a time, so its levels can be overlays:

.. code-block:: rp6asm
   :caption: levels.asm

   .include "rp6502.inc"

   .window level, at=$4000, size=$0400
   .region castle, in=level
   .region cave, in=level

   .region storage, at=$0000, space=xram, holds=(store(castle), store(cave))

   .segment castle
           lda #'A'
           jmp putc

   .segment cave
           lda #'B'
           jmp putc

   .segment CODE
   .macro play place               ; copies a level to the window and calls it
           lda #<place.load
           sta RIA_ADDR0
           lda #>place.load
           sta RIA_ADDR0+1
           jsr copy
           jsr place.start
   .end

   start:  play castle
           play cave
           stz RIA_A
           stz RIA_X
           lda #RIA_OP_EXIT
           sta RIA_OP

   copy:   lda #1
           sta RIA_STEP0
           lda #>level.start
           sta to+1
           ldx #>level.size        ; 4 times 256 bytes
           ldy #0
   @loop:  lda RIA_RW0
           sta to: level.start,y
           iny
           bne @loop
           inc to+1
           dex
           bne @loop
           rts

   putc:   bit RIA_READY
           bpl putc
           sta RIA_TX
           rts

A **window** is a place that regions share. ``.window`` gives it an address,
and ``in=`` puts a region in it. The regions of a window can overlap, because
only one of them is there at a time. A window is as big as its largest region,
or as big as ``size=`` says, and then a region that doesn't fit is an error.

``store()`` keeps the bytes of a region in another place until they are needed.
Here, that is extended RAM. The labels in ``castle`` are the addresses that it
has in the window. ``castle.load`` is where its bytes are kept, and
``castle.load_size`` is how many there are.

The levels can be assets instead. Leave out ``storage``, and the program reads
the asset ``ROM:castle`` to the address ``castle.start``:

.. code-block:: rp6asm

   .asset "castle", castle
   .asset "cave", cave

A label in ``castle`` is right only while ``castle`` is in the window. When
``cave`` is there, the same address is in the middle of other code.
``public=()`` makes all the labels of a level private to it. The program can
still call ``castle.start``:

.. code-block:: rp6asm

   .region castle, in=level, public=()
   .region cave, in=level, public=()

Now it is an error to use a label of ``castle`` outside of ``castle``. As with
a scope, ``unsafe(label)`` uses it anyway.


What Is in Memory
=================

The option ``-m`` prints a table of the memory. This is the one for
``levels.asm``:

.. code-block:: text

   RAM           bytes    left
   $0000-$00FF     256          (free)
   $0100-$01FF     256          (the stack)
   $0200-$0251      82          CODE
   $0252-$3FFF   15790          (free)
   $4000-$43FF    1024       0  level, a window
   $4000-$4004       5    1019    castle, kept in storage at $0000
   $4000-$4004       5    1019    cave, kept in storage at $0005
   $4400-$FEFF   47872          (free)

   XRAM          bytes    left
   $0000-$0009      10          storage
   $000A-$FFFF   65526          (free)

The column ``left`` shows how many bytes a region can still grow before it
reaches its limit. The option ``-l`` puts the same table at the end of the
listing.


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

``file()`` works in Python too, and gives the bytes of a file. This function
leaves out the header of a picture, the bytes before its pixels:

.. code-block:: rp6asm

   def pixels(name, header):
       """The bytes of a file after its header."""
       return file(name)[header:]

   logo:   .byte pixels("logo.bin", 16)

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

A ROM can hold several programs. ``first.write("game.rp6502", second)`` adds
the memory and the assets of ``second`` to the ROM of ``first``. The ROM starts
``first``.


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
       bytes, and the cycles of each line, and then a table of the memory.
   * - ``-m``
     - Prints a table of the memory.
   * - ``-h``
     - Lists the options.
