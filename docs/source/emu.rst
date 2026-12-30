============================
RP6502-EMU
============================

RP6502 - Emulator

Introduction
============

The RP6502-EMU is the machine on the device you use every day, a
Picocomputer 6502 hosted on a desktop or laptop running Windows, macOS,
or Linux. It plays ``.rp6502`` games and applications in a window, with
the keyboard, mouse, and gamepads of that computer. The same emulator is
a RetroArch core, which reaches Android phones, tablets, and TVs, and
iPhone, iPad, and Apple TV, and adds savestates, rewind, and netplay.

The emulator is also the development machine. A project made from the
:doc:`sdk` template runs in it from VS Code, with breakpoints, stepping,
and variables in the C or assembly source. ``--debug`` opens a debugger
for the whole machine over the emulated screen. A script works the
keyboard, gamepads, and pointer and checks the results, and a headless
run puts a 6502 program in a shell pipeline.

The debug adapter, a script read from ``-``, and a headless run all use
standard input and output. With the SDK, they give an AI assistant a full
path down to the 6502: the assistant can build a program, run it, stop it
at a breakpoint, read its memory, and check the screen.


Install
=======

Pre-built emulators are on the `releases page
<https://github.com/picocomputer/rp6502/releases/latest>`__. A project made
from the :doc:`sdk` template will fetch the right one into ``tools/``, so you
may have it already.

- **Windows** — ``rp6502-emu.exe`` is the program itself, not an installer.
  Take the ``windows-x64`` download for an x64 PC and ``windows-arm64``
  for Windows on Arm. Requires a GPU with Direct3D 11. It isn't code signed,
  so SmartScreen warns on first launch; choose "More info" then "Run
  anyway".
- **macOS** — drag ``rp6502-emu.app`` to Applications.
  It isn't signed or notarized, so Gatekeeper blocks the first launch.
  Allow it under System Settings > Privacy & Security >
  "Open Anyway", or ``xattr -dr com.apple.quarantine rp6502-emu.app``.
- **Linux** — built on Ubuntu 22.04, so it needs glibc 2.35 or
  later plus the EGL, OpenGL ES, and X11 runtime libraries. It supports
  both PipeWire and PulseAudio.
- **RetroArch** — see `RetroArch`_.


Running Software
================

6502 software is distributed as files ending in ``.rp6502``, and
:ref:`Community <index-community>` on the home page lists where to find
them. Start the emulator with a ROM, or drag one onto the window.

.. code-block:: text

  rp6502-emu game.rp6502

A ROM keeps its saves in a ``.sav`` beside it, so ``game.rp6502`` keeps
them in ``game.sav``.


.. _emu-retroarch:

RetroArch
=========

The RP6502-EMU is also a core for RetroArch, which brings the
Picocomputer to devices where a separate emulator would be awkward:
Android phones, tablets, and TVs; iPhone, iPad, and Apple TV; and Linux on
ARM boards. Install it from Online Updater > Core Downloader, under
"Picocomputer 6502", then open a ``.rp6502`` ROM with Load Content.

A ROM keeps its saves in a ``.sav`` in RetroArch's save directory, or
beside the ROM when that setting is empty. Savestates, rewind, run-ahead,
and netplay work.

RetroArch stands between the Picocomputer and the input devices, and
each kind of input works its own way there:

- **Gamepads** — Each of RetroArch's four ports is a gamepad with two
  analog sticks. A program sees a gamepad on
  every port up to Settings > Input > Maximum Users, whether or not a
  controller is plugged in.
- **Keyboard** — RetroArch binds many keys to its gamepad and its
  hotkeys, such as the arrow keys, Enter, and Space. With Game Focus off,
  those keys don't reach the program. With Game Focus on, every key
  reaches the program, and RetroArch's hotkeys stop working, except the
  one that turns Game Focus off: Scroll Lock by default. The first time a
  program reads the console or the keyboard, the core shows "Enable Game
  Focus for the keyboard." To turn Game Focus on each time a ROM starts or
  the menu closes, set Settings > Input > Auto Enable 'Game Focus' Mode
  to Detect.
- **Tablet** — The mouse, touchscreens and lightguns all drive the
  :ref:`tablet <ria-tablet>`, and the :ref:`mouse <ria-mouse>` reports
  nothing. On a lightgun, the trigger, Aux A and Aux B are the left,
  right and middle buttons.


.. _emu-toolchain:

In a Toolchain
==============

With ``--headless``, a ROM runs as a command-line program on the host, so
a 6502 program can be one step of a build, a script or a test. The
program reads the host's stdin and writes the host's stdout and stderr,
and its exit code becomes the exit code of the emulator. Errors from the
host's filesystem are mapped to the ``errno`` values of the program's C
library, cc65 or llvm-mos, so the program's error handling needs no
change. ``--phi2 0`` removes the speed limit.

``--frames`` sets a time limit, so a program that locks up or waits for
input that never comes cannot hang a test. If the program is still running
after that many frames, the emulator stops it, prints an error on
``stderr``, and exits with code 124. There are 60 frames in a second of
the machine's time.

.. code-block:: text

  rp6502-emu --headless --phi2 0 tool.rp6502 < input.txt > output.txt
  rp6502-emu --headless adventure.rp6502
  rp6502-emu --headless --frames 500 test.rp6502 < input.txt
  rp6502-emu --stdin game.rp6502           # a window, and the terminal too

With a window, ``stdout`` and ``stderr`` go to the host's streams and
also show on the VGA terminal, so an error is on the screen even when the
streams are redirected. ``--stdin`` makes the host's stdin the console
input while the window stays open. Once the input is gone, a read of
``stdin`` returns 0 bytes.


.. _emu-arguments:

Arguments
=========

.. note::

   Arguments are beta and may change.

There are no short options. Both ``--opt value`` and ``--opt=value``
work.

.. list-table::
   :widths: 20 25 55
   :header-rows: 1

   * - Option
     - Value
     - Description
   * - ``--help``
     - \-
     - Print the options and the script commands, then exit.
   * - ``--list-options``
     - \-
     - Print each option on a line, as ``--name``, or ``--name=`` when it
       takes a value, then exit. The Python tests of the
       :doc:`sdk` read it to tell the options of the emulator from the
       options of a test.
   * - ``--screenshot``
     - ``file.png``
     - Run headlessly, render the frames to PNG, and exit.
   * - ``--crc``
     - \-
     - Run headlessly, render the frames, print the canvas as a CRC-32
       on stdout, and exit.
   * - ``--frames``
     - number
     - Frames to run before the screenshot or the CRC. Default 120. With
       ``--headless``, the most frames to run, with no limit by default. See
       `In a Toolchain`_.
   * - ``--scale``
     - number
     - Window scale, fractional allowed. Default 1.5.
   * - ``--filter``
     - ``nearest``,
       ``linear``,
       ``sharp``
     - How pixels are scaled to the window. Default ``sharp``, which
       prescales by an integer and then interpolates.
   * - ``--aspect``
     - ``4:3``,
       ``16:9``,
       ``16:10``
     - A fixed shape for the window. The console canvas has the same
       shape, at 640x480, 640x360, or 640x400, and the VGA terminal on it
       has 30, 22, or 25 rows. A canvas of another shape is letterboxed or
       pillarboxed. Without it, the console canvas is 640x480, and the
       window takes the shape of each canvas.
   * - ``--script``
     - ``file``, or
       ``-``
     - See `Scripting`_.
   * - ``--headless``
     - \-
     - Run as a command-line program, without a window. The program reads
       and writes the host's stdin, stdout, and stderr, and its exit code
       becomes the emulator's.
       Implies ``--stdin``.
   * - ``--stdin``
     - \-
     - The host's stdin becomes the machine's console input. A terminal
       there attaches to the console. Implied by ``--headless``. See
       `In a Toolchain`_.
   * - ``--save-file``
     - ``file``
     - The ``.sav`` that holds ``SAVE:`` for every ROM the emulator
       starts. Without it, each ROM uses its own ``.sav``. A relative path
       is from the directory the emulator starts in. A test uses it to
       start from a known save or an empty one.
   * - ``--bgcolor``
     - ``RRGGBB``
     - Letterbox and pillarbox fill, with or without ``#``. Default
       ``000000``.
   * - ``--phi2``
     - kHz
     - 6502 clock, 100 to 8000. Default 8000. ``0`` is for
       ``--headless``, and runs the 6502 with no speed limit.
   * - ``--cp``
     - number
     - OEM code page. 437, 720, 737, 771, 775, 850, 852, 855, 857,
       860-866, or 869. Default 437.
   * - ``--seed``
     - number
     - The seed of the random numbers that the program draws, 0 to
       4294967295. By default, the seed is new on every run.
   * - ``--memseed``
     - number
     - The seed of the random fill of RAM and XRAM, 0 to 4294967295.
       By default, the seed is new on every run.
   * - ``--memfill``
     - byte
     - Fill RAM and XRAM with one byte, such as ``$00`` or ``0``, in place
       of the random fill. The emulator takes ``--memseed`` or
       ``--memfill``, not both.
   * - ``--mute``
     - \-
     - Run silent, without opening an audio device. The sound generators
       still run, so a program behaves as it does with sound.
   * - ``--debug``
     - \-
     - The on-screen machine debugger. It also holds the window open
       after the program exits, so you can examine where it stopped.
   * - ``--dap``
     - \-
     - Act as a DAP debug adapter on stdio. Implies ``--debug``.
   * - ``--ini``
     - ``file``
     - Where the debugger keeps its window layout.
   * - ``--credits``
     - \-
     - Print third-party credits and licenses, then exit.
   * - ``--version``
     - \-
     - Print the version and exit.
   * - ``--``
     - words
     - Pass everything after this to the ROM as ``argv[1..]``.


.. _emu-debugging:

Debugging
=========

The emulator is a DAP debug adapter, so any editor that supports the Debug
Adapter Protocol can do source-level debugging of 6502 code. The
:doc:`sdk` covers the VS Code side, which the project template already
configures.

C and :doc:`rp6asm` programs have breakpoints on a source line, a function, or
an instruction, watchpoints on data, and logpoints. You can step in, over, and
out, see the call stack, the variables and the registers, use watch and hover
expressions, change a variable, read and write memory, and disassemble.

A breakpoint can have a condition, such as ``lives == 3``, and a hit count,
such as ``5``, or ``%3`` for every third time. In a condition or a watch, the
name of a variable is its value, ``$A`` is a register, and hex is ``0xFF``. A
breakpoint whose condition has an error stops the program, and the Debug
Console says what is wrong.

You can set a breakpoint in an :ref:`overlay <rp6asm-overlays>` before the
program loads it. In the debugger, the addresses of XRAM begin at $10000, so
XRAM $1000 is $11000.

What the debugger knows depends on the language:

- For llvm-mos, variables have their C types, so arrays, structs, and pointers
  expand. An optimized program can keep a variable in a register, or not at
  all, and the debugger says so. A ``Debug`` build keeps more of them.
- For cc65, the debugger knows the size of a variable and not its type, so a
  struct does not expand. cc65 does not record calls either, so the debugger
  works out the call stack from what is on the stack, and it can be wrong.
- For RP6ASM, structs expand, and the call stack is exact. It ends early at a
  routine that changes the stack in a way that the assembler can't follow.

.. _emu-overlay:

The on-screen debugger
----------------------

``--debug`` opens the machine debugger over the emulated screen: the CPU
and VIA with their pins, the RIA's registers, an audio scope,
disassembly, execution history, breakpoints, a stopwatch, memory editors
for RAM and XRAM and XSTACK, a memory heatmap, and a map of the program in
memory. The map has a row for each region of overlays, where the overlay that
is loaded is bright. The Options menu sets window and UI scale and the theme,
and it shows the loaded ROM's own help.

.. _emu-dap:

The Debug Adapter Protocol
--------------------------

``--dap`` speaks DAP on stdio. There is no port to connect to; the editor
launches the emulator and talks to it over the pipe.

The launch request takes ``program``, ``args``, and optionally ``elf``, the
path of the ELF file with the debug information. Without it, that is the
``.elf`` file beside the program. ``stopOnEntry`` breaks before the first
instruction. ``stopOnExit`` is on by default and keeps the session alive after
the program ends, so the final screen remains on display. The program's
``stdout`` and ``stderr`` reach the Debug Console as output events of those two
categories, so VS Code shows ``stderr`` in red.


.. _emu-scripting:

Scripting
=========

.. note::

   Scripting is beta and may change.

``--script`` drives the machine with no one at the keyboard. It types,
works the gamepads and the pointer, waits for what the program writes to
stdout and stderr and for everything the console outputs, and checks what
the program produced, which is enough to turn a ROM into a test that passes
or fails.

.. code-block:: text

  rp6502-emu --script adventure.txt adventure.rp6502

Given ``-`` instead of a filename it reads stdin a line at a time, so a
driver written in any language can work the machine. The machine waits
for each line, so the driver sets the pace. See `Driving it from a
program`_.

A script always runs headless, and nothing paces it against the host's
clock. Frames elapse only when the script asks for them, so ``run 600`` is
six hundred frames and six hundred VSYNCs every time.

A command that waits, such as ``wait``, runs frames until what it waits for
happens. Its budget is the largest number of frames that it runs. When the
budget runs out, the line fails, so a script that waits for something that
never happens ends instead of hanging. The default budget is 600 frames, ten
seconds of the machine's time. ``run`` and ``wav`` run the number of frames in
their argument, and ``call`` runs until its routine returns. Every other
command runs no frames, so ``expect``, ``peek``, and the other checks read the
machine as it is at that line.

One command per line. ``#`` at the start of a word, outside quotes, starts a
comment. Text is always in double quotes and takes the C escapes, so ``\n`` is
a newline, ``\\`` and ``\"`` are themselves, and ``\x03`` or ``\3`` is a
control byte. Hex takes up to two digits and octal up to three. A program can
write a zero byte, so ``wait`` and ``expect`` take ``\0``, and no other string
can hold one. A number is an expression, such as ``255``, ``$FF``, ``'h'``, or
``XRAM_PSG+5``. Spaces separate a command's arguments, so an expression with
spaces must be in parentheses, as in ``dump uint8(scores) (8 * 2)``. After
``wait``, ``expect``, ``expect-not``, and ``eval`` it needs none. See `Symbols and
expressions`_.

Text is UTF-8, and so is what ``wait`` and ``expect`` search, converted
from the machine's code page as it is written. ``stdout`` and ``stderr``
are the bytes the program wrote, before the console puts a carriage return
in front of each newline, so a line the program prints ends in ``\n``.
``console`` is everything the console outputs: those bytes with the
carriage returns, the line editor's echo of what is typed, and the system's
own messages. An escape from ``\x80`` to ``\xFF`` is a byte of
UTF-8, so ``"caf\xC3\xA9"`` is ``"café"``.

.. code-block:: text

  wait "Colossal Cave Adventure"
  wait "Would you like instructions?"
  type "no\r"
  wait "standing at the end of a road"
  type "take lamp\r"
  wait "I see no lamp here"

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Command
     - Description
   * - ``run [frames]``
     - Let exactly that many frames elapse, one VSYNC each. Default 1.
   * - ``wait [stdout|stderr|console] "text" [frames]``
     - Run until it appears on that stream, stdout if none is named.
   * - ``wait <expression> [frames]``
     - Run until the expression is true, as in ``wait uint8(lives) < 3``.
       It is checked once a frame.
   * - ``wait at <address> [frames]``
     - Run until the 6502 gets to the instruction at that address, and
       stop there. The next command that runs frames continues from it.
   * - ``wait exit [frames]``
     - Run until the program exits.
   * - ``call <address> [a] [x] [y]``
     - Run a routine of the program until it returns. See `Calling a
       Routine`_.
   * - ``type "text" [frames]``
     - Type it. ``\r`` is Enter, ``\t`` is Tab. The text is UTF-8,
       converted to the machine's code page, so a byte that is not UTF-8
       becomes ``?``. The text takes its place among the keys, and
       the command waits only until the keyboard has room for it.
   * - ``clip set "text"``
     - Put the text on the clipboard. A script has a clipboard of its
       own, so the clipboard of the computer does not change.
   * - ``eof [frames]``
     - End the program's stdin, the way a piped ``--stdin`` ends. It
       waits until the program is reading stdin and has taken everything
       typed. That read gets what is left of the line, and every read after
       it returns 0 bytes until the next program starts.
   * - ``key <key>[+ctrl][+shift][+alt]``
     - Send the bytes a terminal sends for that key. See `Key Names`_.
   * - ``press <key>...``,
       ``release <key>...``
     - Set and clear bits in the HID bitmap a program reads. Each key is a
       name or a keycode. See `Key Names`_.
   * - ``lock num|caps|scroll [on|off]``
     - Turn a lock on or off, or toggle it. All three start off.
   * - ``pad <n> connect [western|eastern|playstation] [sticks]``,
       ``pad <n> disconnect``
     - Attach or detach one of four gamepads, optionally saying how its
       buttons are labeled.
   * - ``pad <n> press|release <button>...``
     - ``a b c x y z l1 r1 l2 r2 l3 r3 select start home up down left
       right``
   * - ``pad <n> stick <lx> <ly> <rx> <ry>``
     - Each -128 to 127.
   * - ``pad <n> trigger <lt> <rt>``
     - Each 0 to 255.
   * - ``mouse move <dx> <dy>``,
       ``mouse wheel <n> [pan]``,
       ``mouse buttons <mask>``
     - Work the mouse. The mask is one bit per button, 0 left, 1 right,
       2 middle, 3 back, 4 forward.
   * - ``tablet at <x> <y> [buttons]``,
       ``tablet touch <x>,<y>...``,
       ``tablet wheel <n> [pan]``,
       ``tablet clear``
     - Work the absolute pointer, including multi-touch up to eight
       contacts. The buttons are the same bits as the mouse. A pointer
       placed with ``at`` always reports hover, and a ``touch`` never
       does. A program that reads the block while an ``at`` is applied
       can get the old X with the new Y, unless it reads the block as
       :ref:`Tablet <ria-tablet>` on the RIA page shows.
   * - ``expect [stdout|stderr|console] "text"``,
       ``expect-not [stdout|stderr|console] "text"``
     - Check the stream since its last match, stdout if none is named. A
       match consumes up to and including it. Each stream is checked
       separately. The line editor's echo of typed text is only on the
       console, but a program that echoes its own input writes that echo
       to stdout.
   * - ``expect <expression>``,
       ``expect-not <expression>``
     - Check that the expression is true, or that it is not, as in
       ``expect uint16(score) == 437``.
   * - ``expect exit <code>``,
       ``expect-not exit <code>``
     - Check the exit code of the program. The check fails while the
       program runs, so put ``wait exit`` first.
   * - ``expect lock num|caps|scroll on|off``,
       ``expect-not lock num|caps|scroll on|off``
     - Check a lock.
   * - ``expect clip "text"``,
       ``expect-not clip "text"``
     - Check that the clipboard holds exactly this text.
   * - ``discard [stdout|stderr|console]``
     - Drop what the program printed on that stream after the last match,
       or on all three streams without a stream name. ``load`` keeps the
       captured output, so discard it before you start a program again.
   * - ``eval <expression>``
     - Print the value of the expression.
   * - ``peek <memory> <number>...``
     - Compare memory with the numbers, one after the other, as in
       ``peek uint8(board) 1 2 0``. See `Memory`_.
   * - ``poke <memory> <number>...``
     - Write the numbers to memory, one after the other. The program
       reads what you wrote, so a test can skip ahead to the state it
       needs to exercise.
   * - ``dump <memory> [count]``
     - Print that many numbers, default 1, as bytes in hex, so ``dump
       uint16(score) 2`` prints four bytes.
   * - ``status``
     - Print the status of the machine on one line.
   * - ``profile start``,
       ``profile stop``,
       ``profile dump "file"``
     - Count the instructions that the 6502 runs. See `Profiling`_.
   * - ``crc``
     - Print the screen as a CRC-32.
   * - ``mark``,
       ``expect-same``,
       ``expect-changed``
     - Remember the screen, then check it against what you remembered.
   * - ``shot "file.png"``
     - Write the screen.
   * - ``wav "file.wav" [frames]``
     - Run that many frames, default 1, and record their sound as 16-bit
       stereo at 48 kHz. With ``--mute`` the recording is silent.
   * - ``state save "file"``,
       ``state load "file"``
     - Save the whole machine to a file, and load it back.
   * - ``load "path"``
     - Boot a program. The machine must be stopped, since loading writes
       the memory a running program is using. The names in expressions are
       then those of the new program.
   * - ``seed <n>``
     - Set the seed of the random numbers that the program draws, 0 to
       4294967295. The program gets the new stream at its next draw, and a
       program can draw in its first frame. To give a program the stream from
       its start, set the seed before the first command that runs frames: on
       the first line, or just before or after ``load``. ``--seed`` on the
       command line does the same without a line in the script.
       ``state load`` replaces the stream.
   * - ``sys run|stop|break``
     - Start the machine, stop it, or interrupt it the way a break from
       a terminal would. ``sys stop`` and ``sys break`` close the
       ``.sav``.
   * - ``reply [on|off]``
     - Answer every command on stdout. See `Driving it from a program`_.

``status`` prints these fields in this order, each as ``NAME=value``, with
a space between fields. ``status`` leaves out a field that does not apply,
so check for a field before you read it.

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Field
     - Value
   * - ``PC A X Y SP P``
     - The 6502's registers. A frame can end partway through an
       instruction, so PC may be past its first byte.
   * - ``OP``, ``BUSY``
     - The RIA's OP and BUSY registers.
   * - ``RESB``
     - 1 while the 6502 runs, and 0 while the RIA holds it in reset.
   * - ``EXIT``
     - The exit code of the program. It appears after the program exits,
       but not after ``sys stop`` or ``sys break``.
   * - ``SEED``
     - The seed of the random numbers that the program draws, from the
       last ``seed``, from ``--seed``, or the seed that the emulator chose
       at startup.
   * - ``MEMSEED``, ``MEMFILL``
     - ``MEMSEED`` is the seed of the random fill of RAM and XRAM.
       ``MEMFILL`` is the byte of ``--memfill``, and appears in place of
       ``MEMSEED``.
   * - ``ROM``
     - The path of the ROM that runs, or that ran last. It is always the
       last field, and its value runs to the end of the line, so a path
       with spaces needs no quotes.

When a check fails, the emulator prints two lines on stderr: the script, the
line, and the reason, then the fields of ``status``. To repeat the failed run,
run the script again with ``--memseed`` and the ``MEMSEED`` value, or with
``--memfill`` and the ``MEMFILL`` value. If the script sets no seed, add
``--seed`` and the ``SEED`` value. If it runs frames before its first
``seed``, give it a ``--seed`` from the start, because ``SEED`` shows only the
last one. After those two lines, the emulator prints to stdout what the
program printed after the last match, in UTF-8, and exits 1. Once that output
reaches 64 KB, the emulator keeps only the newest part, so it can start partway
through a line. The program's stderr goes to stderr as the program writes it,
all through the run.

A program must treat RAM and XRAM as uninitialized, because they hold unknown
values until the program writes them. To help find a program that reads memory
before writing it, the emulator fills RAM and XRAM from a new random seed on
every run, so a program that gets lucky with an uninitialized value on one run
is not lucky on the next. For a test, ``--memseed`` repeats the fill, and
``--memfill`` fills memory with a known byte, such as ``--memfill 00``.
``--seed`` repeats the random numbers that the program draws. No seed controls
the clock, the files on ``SAVE:``, or a program that seeds its own random
numbers.

.. _emu-memory:

Memory
------

A number in memory is written as its type, with its address in parentheses:

.. code-block:: text

  expect uint8(lives) == 3
  wait uint16(score) > 1000 60
  poke uint8(lives) 99

The types are ``uint8``, ``uint16`` and ``uint32``, and ``int8``, ``int16``
and ``int32`` for numbers that can be negative. The name says how many bits
the number has. The low byte comes first. The name of a variable by itself is
its address, so ``lives == 3`` asks whether the variable is at address 3. An
address counts bytes, so ``scores[3]`` of a ``uint16_t`` array is
``uint16(scores + 3 * 2)``.

An address is in the address space of the 6502: RAM at $0000-$FEFF, the VIA at
$FFD0-$FFDF and the RIA at $FFE0-$FFFF. Other places have a word in front:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Memory
     - Where
   * - ``xram.uint8(XRAM_PSG)``
     - XRAM.
   * - ``castle.uint8($4000)``
     - The :ref:`overlay <rp6asm-overlays>` named ``castle``. It is an error
       while ``castle`` is not loaded. A name in the overlay is enough by
       itself, as in ``uint8(door)``.
   * - ``bus.uint8($FFE1)``
     - For ``poke`` only. It stores the byte the way the program does, so
       ``poke bus.uint8($FFE1) 'A'`` sends an ``A`` to stdout.
   * - ``xbus.uint8(XRAM_PSG)``
     - For ``poke`` only. It writes XRAM the way RW0 and RW1 write it, so
       the PSG or OPL hears the byte.

Reading a register shows what the program would read, and nothing else
happens: RX keeps its byte, XSTACK keeps its top, and IRQ keeps its flags.
``poke`` without ``bus`` sets what the program reads next.

Calling a Routine
-----------------

``call`` runs one routine of the program, as ``jsr`` does, with the numbers
that you give in A, X and Y. When the routine returns, ``cpu.a``, ``cpu.x``,
``cpu.y`` and ``cpu.p`` are what it left in the registers. This calls a routine
that doubles A:

.. code-block:: text

  wait at main
  call double 21
  expect cpu.a == 42

``wait at main`` lets the program set itself up first. After the call, the
program goes on from where it stood, with the registers that it had. What the
routine wrote to memory stays.

Profiling
---------

``profile start`` counts every instruction that the 6502 runs from then on.
``profile stop`` ends the count, and ``profile dump`` writes it to a file:

.. code-block:: text

  profile start
  type "RUN\r"
  wait "DONE"
  profile stop
  profile dump "profile.txt"

.. code-block:: text

  0219 1 - 6 - load /home/user/game/src/game.asm:39
  4002 100 - 200 castle door /home/user/game/src/game.asm:14
  4003 100 99 299 castle door /home/user/game/src/game.asm:15

There is a line for each instruction that ran: its address in hex, how many
times it ran, how many times it branched, the cycles that it took in all, the
overlay, the function, and the line of the source. A ``-`` marks what an
instruction does not have.


Key Names
---------

A ``<key>`` is one name out of one list, whichever command reads it.
Letters are ``a`` to ``z``, digits are ``0`` to ``9``, function keys are
``f1`` to ``f12``, and keypad digits are ``kp0`` to ``kp9``. The rest have
a name of their own, because only letters and digits are written as
themselves. Case does not matter.

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Group
     - Names
   * - Typing
     - ``enter`` ``escape`` ``backspace`` ``tab`` ``space``
   * - Navigation
     - ``insert`` ``delete`` ``home`` ``end`` ``pageup`` ``pagedown``
       ``up`` ``down`` ``left`` ``right``
   * - Punctuation
     - ``minus`` ``equal`` ``leftbracket`` ``rightbracket`` ``backslash``
       ``semicolon`` ``apostrophe`` ``grave`` ``comma`` ``period``
       ``slash``
   * - Locks and system
     - ``capslock`` ``numlock`` ``scrolllock`` ``printscreen`` ``pause``
       ``menu``
   * - Keypad
     - ``kpenter`` ``kpdivide`` ``kpmultiply`` ``kpsubtract`` ``kpadd``
       ``kpdecimal`` ``kpequal``
   * - Modifiers
     - ``lctrl`` ``lshift`` ``lalt`` ``lsuper`` ``rctrl`` ``rshift``
       ``ralt`` ``rsuper``

``press`` and ``release`` take any key, because they set and clear bits
in the HID bitmap. They also take a keycode from 4 to 255 in place of a
name, written as ``0x2C``, ``$2C`` or decimal. These are the keyboard
usage codes from the USB HID specification, not PS/2 scancodes, and bit N
of the bitmap is the key with keycode N. A bare single digit is the digit
key rather than a keycode, so ``press 4`` is the 4 key and ``press $04``
is the a key.

``key`` sends what a terminal sends, so it takes the keys that type a
character and the keys that have an escape sequence. ``+shift`` types the
shifted character, ``+alt`` prefixes ESC, and ``+ctrl`` sends the control
byte, which makes ``key c+ctrl`` Ctrl-C and ``key leftbracket+ctrl`` an
ESC. Ctrl with a digit from 2 to 8, with Space, with / or with ? sends
what xterm sends, so ``key 2+ctrl`` is a zero byte. A ``+ctrl`` on a
character that has no control byte types the character, so ``key 1+ctrl``
is a 1. Those characters are a US keyboard's, whatever layout the machine
is set to, so that a script sends the same bytes under every layout.

``key`` types by the locks. After ``lock num on``, ``key kp8`` is an 8;
with NumLock off, or with ``+shift``, it is the up arrow. After
``lock caps on``, ``key a`` is an A and ``key a+shift`` is an a.
:doc:`term` lists what every key sends.

A key that types nothing is an error, which
covers ``capslock``, ``numlock``, ``scrolllock``, ``printscreen``,
``pause``, ``menu`` and the modifiers.


.. _emu-symbols:

Symbols and expressions
-----------------------

A script can use the names of the program: its variables, functions and
labels, which are addresses, and the numbers of its ``#define`` lines or
assembly constants. The emulator reads them from the ELF file beside the ROM,
such as ``hello.elf`` for ``hello.rp6502``. Every build of a project made with
the :doc:`sdk` writes one.

``player.x`` is the address of the member ``x`` of the struct ``player``.
``player_t.x`` is how far ``x`` is from the start of any ``player_t``, and
``player_t.size`` is the size of one. A cc65 program has no names for the
members of a struct.

``cpu.a``, ``cpu.x``, ``cpu.y``, ``cpu.s``, ``cpu.p`` and ``cpu.pc`` are the
registers of the 6502. ``canvas.width`` and ``canvas.height`` are the size of
the canvas in pixels. For numbers in memory, such as ``uint8(lives)``, see
`Memory`_.

Four lookups each read one value of a name: ``address(name)`` the
address of a variable, a function or a label, ``define(name)`` the value
of a ``#define``, ``sizeof(name)`` the size of a variable in bytes, and
``countof(name)`` the number of elements of an array. A lookup fails
when the name has no such value, as for the address of a ``#define``.

A name that means different things in two source files is ambiguous, and a
script fails when it uses that name. A lookup can take a path that picks the
source file, such as ``sizeof(src/game.c/events)``. Outside a lookup, ``/``
divides, so a path works only inside one. :ref:`sdk-sizes-and-paths` tells how
paths work.

Expressions use whole numbers only. Expressions follow Python 3's rules
for whole numbers, so an expression has the same value as in Python, or
it is an error. The list below shows where these rules differ from C.

- Numbers are written as in Python, or with ``$`` for hex: ``255``,
  ``0xFF``, ``$FF``, ``0b1111_1111`` and ``0o377``. Digits can be
  separated with ``_``. A number can't start with 0 unless it is 0, so
  ``010`` is an error, not octal as in C. Write ``0o10`` for octal. A
  float such as ``1.5`` or ``2e3`` is an error.
- A character in single quotes is its number, so ``'A'`` is 65. It takes the
  escapes of C, such as ``'\n'`` and ``'\x1B'``, with two digits after ``\x``. For a character of the
  code page that is not ASCII, write its number, such as ``'\xB3'``.
- The operators, from lowest to highest precedence, are ``or``, ``and``,
  ``not``, the comparisons ``< <= > >= == !=``, ``|``, ``^``, ``&``,
  ``<< >>``, ``+ -``, ``* // %``, the unary ``- + ~``, and ``**``.
  ``**`` raises to a power, so ``2 ** 8`` is 256, and ``-2 ** 2`` is -4.
  Unlike C, ``| ^ &`` have higher precedence than the comparisons, so
  ``x & 1 == 0`` means ``(x & 1) == 0``.
- ``/`` is not allowed, because in Python it makes a float, even for
  ``6 / 2``. Divide with ``//``, which is integer division. With a
  negative number it differs from C: ``-7 // 2`` is -4 where C gives -3,
  and ``-7 % 2`` is 1 where C gives -1. A negative power such as
  ``2 ** -1`` makes a float, so it is not allowed either.
- A comparison is 1 or 0. ``1 < x < 5`` means ``1 < x and x < 5``, not
  ``(1 < x) < 5`` as in C.
- ``not`` is C's ``!`` with a lower precedence, so ``not x + 1`` means
  ``!(x + 1)``. ``a or b`` is C's ``a ? a : b``, so ``0 or 3`` is 3.
  ``a and b`` is C's ``a ? b : a``, so ``2 and 3`` is 3. In C,
  ``0 || 3`` and ``2 && 3`` are both 1.
- Whole numbers are 64-bit and signed. A result that doesn't fit in 64
  bits is an error. In C, signed overflow is undefined.
- A name is a letter or ``_``, then letters, digits, ``_`` and ``.``, so
  an llvm-mos static such as ``draw.image`` is one name. Names are
  case-sensitive.
- The lookups and the types, such as ``uint8()``, are the only functions.
  There are no casts, ``?:``, ``&&``, ``||`` or
  ``!``. Write ``and`` for ``&&``, ``or`` for ``||``, ``not`` for ``!``,
  and 1 and 0 for true and false.

A name can also fail because of where the program keeps it:

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Failure
     - Why
   * - ``tens is not in the linked program``
     - The compiler or the linker removed it, because the program can do
       without it.
   * - ``speed is not in memory as it is declared``
     - The compiler keeps the variable in another form, such as an ``int``
       in one byte, or a ``struct`` in pieces. The members of a struct in
       pieces can still have an address each.
   * - ``tiles is in XRAM``
     - Write ``xram.`` in front, as in ``xram.uint8(tiles)``.
   * - ``castle is not loaded``
     - The name is in the overlay ``castle``, and something else is in
       that memory now.


Driving it from a program
-------------------------

``reply`` turns on one line of answer per command — ``ok``, ``ok <values>``
for ``eval``, ``dump``, ``crc``, and ``status``, or ``fail <why>``. It is off
until asked, so a driver writes its whole preamble without waiting for
anything and reads the ``ok`` for ``reply`` itself as the moment the
machine starts answering.

In a project made with the :doc:`sdk`, ``rp6502.Emu`` in
``tools/rp6502.py`` is such a driver. See :ref:`Testing <sdk-testing>`.

An answer comes when the command **finishes**, not when it parses. The
``ok`` for ``run 600`` arrives six hundred frames later, and the one for
``wait uint8(lives) == 0`` arrives when no lives are left.

.. code-block:: text

  reply                    -> ok
  run 60                   -> ok            (sixty frames later)
  pad 0 connect            -> ok
  pad 0 press start        -> ok
  run 10                   -> ok
  dump xram.uint8($FF00) 4 -> ok 80 00 00 08
  peek xram.uint8($FF00) 0 -> fail $FF00+0 is 128, expected 0
                              PC=$0307 A=$30 X=$01 Y=$00 SP=$F7 P=$86 OP=$01 BUSY=$00 RESB=1 SEED=513216670 MEMSEED=3088541612 ROM=FS:/home/user/game/build/game.rp6502

A ``fail`` ends the run, so there is no asking ``status`` after one.
Instead, the line after the ``fail`` line is the status line. Everything
after it, up to the end of stdout, is what the program printed after the
last match, in UTF-8. The program's stderr is on stderr.

This driver never answers the question. It writes:

.. code-block:: text

  reply
  wait "Would you like instructions?"
  run 60
  status
  wait "end of a road" 60

and reads:

.. code-block:: text

  ok
  ok
  ok
  ok PC=$FFF1 A=$16 X=$00 Y=$00 SP=$F1 P=$25 OP=$16 BUSY=$FE RESB=1 SEED=1215796064 MEMSEED=2788390211 ROM=FS:/home/user/adventure.rp6502
  fail timed out waiting for "end of a road"
  PC=$FFF3 A=$16 X=$00 Y=$00 SP=$F1 P=$25 OP=$16 BUSY=$FE RESB=1 SEED=1215796064 MEMSEED=2788390211 ROM=FS:/home/user/adventure.rp6502


  >

PC is in the RIA's spin loop, BUSY says an API call is running, and OP
$16 is READ_XSTACK, the call under ``read()``. The last three lines are
the program's stdout after the question: two empty lines and the ``>``
prompt where it waits for the answer.

Arithmetic in a script gives the same answer as Python, so a driver can
do the math either way. Loops, decisions and anything beyond arithmetic
belong in your driver program.
