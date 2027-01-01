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
     - Print the options and the help of the script language, then exit.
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
   * - ``--fullscreen``
     - \-
     - Open the window fullscreen.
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
Console shows the error.

You can set a breakpoint in an :ref:`overlay <rp6asm-overlays>` before the
program loads it. In the memory view and the watches of VS Code, the addresses
of XRAM begin at $10000, so XRAM $1000 is $11000. In the Debug Console, that
byte is ``uint8(xram($1000))``.

What the debugger knows depends on the language:

- For llvm-mos, variables have their C types, so arrays, structs, and pointers
  expand. An optimized program can keep a variable in a register, and the
  debugger shows its value from there. In a function that waits for a call to
  return, that variable shows ``<in a register that the called function may
  use>``. A variable that the compiler left out shows ``<optimized out>``. A
  ``Debug`` build keeps more of them in memory.
- For cc65, the debugger knows the size of a variable and not its type, so a
  struct does not expand. cc65 does not record calls either, so the debugger
  works out the call stack from what is on the stack, and it can be wrong.
- For RP6ASM, structs expand, and the call stack is exact. It ends early at a
  routine that changes the stack in a way that the assembler can't follow.

.. _emu-debug-console:

The Debug Console
-----------------

The Debug Console of VS Code shows what the program writes to ``stdout`` and
``stderr``. At its prompt, you can type a line of the `script language
<Scripting_>`_ to look at the machine or to change it, and the answer appears
below the line. This works while the program runs, so you can change a game as
you play it.

.. list-table::
   :widths: 38 62
   :header-rows: 1

   * - Line
     - What it does
   * - ``help``
     - Introduces the language. ``help commands`` and ``help expressions``
       list what you can type, and ``help`` with a word from those lists, such
       as ``help run``, explains that word.
   * - ``uint8(lives)``
     - Shows the byte at ``lives``, a variable of the program.
   * - ``uint8(lives) = 99``
     - Changes it.
   * - ``uint16(score)``
     - Shows a variable of two bytes. The number in the name is the bits.
   * - ``status``
     - Shows the registers of the 6502, and more. ``status.a`` is A alone.
   * - ``pause``, ``continue``
     - Pause the program and continue it, as the buttons of VS Code do.
   * - ``run 60``
     - Runs the program for 60 frames, which is a second, and pauses it.
   * - ``run to draw_score``
     - Runs the program until the 6502 gets to ``draw_score``, and pauses it
       there.
   * - ``wait uint8(lives) == 0``
     - Runs the program until the last life is lost, and pauses it.
   * - ``call double 21``
     - Runs the routine ``double`` with 21 in A, and pauses the program.
       ``status.a`` then shows what the routine left in A.
   * - ``screenshot "level2.png"``
     - Saves the picture.

`Commands`_ and `Expressions`_ describe these lines and all the others.

``run``, ``run to``, ``wait``, ``call``, and ``wav`` run the program to a
certain point. They pause it there, so that you can look at the registers and
the variables before it goes on. ``input`` only types, so a program that was
running stays running.

A name has two meanings in VS Code. In a watch, a hover, or the condition of a
breakpoint, ``lives`` is the value of the variable. In the Debug Console,
``lives`` is the address of the variable, as in ``lives + 1``, and
``uint8(lives)`` is its value.

The output of the program shows a line at a time, once the line is complete,
and without its escape sequences. ``stdout`` at the prompt shows all of it,
also a line that is not complete yet, such as a question that waits for an
answer.

.. _emu-overlay:

The on-screen debugger
----------------------

``--debug`` opens the machine debugger over the emulated screen. Some of its
windows show the program: the source, the instructions, the call stack, the
variables, the execution history, the breakpoints, the profile, the memory
and the segments. Timing shows the time that the emulator takes. The others
show the machine: the CPU, the VIA and the RIA with their pins and their
registers, the waveforms of the sound, a stopwatch and a memory heatmap. A
debug session of VS Code has the on-screen debugger too.

The Disassembler shows memory the way a listing of RP6ASM shows a program:
the address, the bytes, the cycles and the source. A line of assembly that
made one instruction is shown as you wrote it. A line of C, or a line of
assembly that made several instructions, is shown above its instructions,
and those are written with the symbols of the program. The source and the
symbols come from the ELF file. Without it, the Disassembler shows the
instructions with their addresses, and an instruction is bright once it has
run.

An arrow marks the instruction that runs next, and the line above the table
says where that is. The buttons pause, continue and step the program. A click
in the first column sets or removes a breakpoint. To see another place, type a
symbol or an address in hexadecimal. F5 continues, F6 pauses, F11 steps into,
F10 steps over, and F9 sets or removes a breakpoint on the instruction that
is chosen, while the Disassembler has the focus. At other times those keys
are the program's.

Source shows a source file of the program, with the same arrow and the same
breakpoints. A click before the number of a line sets or removes the
breakpoint of the line. A click on the number shows the instructions of the
line in the Disassembler. The window scrolls sideways when a line is longer
than it is wide, and the numbers of the lines stay in place.

While the program is paused, Call Stack lists the function it is in and the
functions that called it. A click on one shows it in the Disassembler, and
Variables then shows its local variables above the global ones. Variables
shows each value by its type, and a struct, an array or a pointer opens to
its parts. A value that changes is yellow for a moment. These windows show
what VS Code shows in a debug session.

Execution History lists the instructions that ran last, the newest first,
each with the cycles it took. An instruction that ran again and again with
nothing between, as a branch to itself does while it waits, is on one row
with the cycles of all its times.

Breakpoints lists the breakpoints and makes new ones. Choose a kind, type a
symbol or an address, and click Add.

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Kind
     - Stops the program when
   * - Run at
     - The 6502 gets to the instruction there.
   * - Byte at, Word at
     - The byte or the word there becomes equal to a value. In place of
       ``==``, the comparison can be ``!=``, ``>``, ``<``, ``>=`` or ``<=``.
       The value is decimal, or hexadecimal with ``$`` in front.
   * - Written at, Read at
     - The program writes there, or reads there.
   * - IRQ, NMI
     - The interrupt arrives.

A row of the table says what stops the program, where, and how many times it
has. On switches a breakpoint off and on, and Remove removes it. When a
breakpoint stops the program, its row is yellow, and the line above the table
of the Disassembler says so, as in ``Paused at $022B again+3  tree.asm:44
(breakpoint)``. For a kind other than Run at, the brackets have the
breakpoint, as in ``(turns: byte == $05)``.

A place is typed as in a :ref:`script <emu-scripting>`. A symbol needs nothing
in front, whether it is in RAM, in XRAM, or in an overlay. A number is an
address in the memory of the 6502, and ``xram(<number>)`` is that address in
XRAM, as in ``xram($C400)``. A number can be added to a place, as in
``scores + 2``. A place in XRAM takes every kind but Run at. Written at and
Read at stop the program there when it writes or reads the byte through RW0
or RW1. Written at also stops the program when an API call reads a file into
the byte, while the program waits for the call. What a keyboard, mouse,
gamepad or tablet keeps in XRAM does not stop it. Byte at and Word at see
every change.

A breakpoint in an :ref:`overlay <rp6asm-overlays>` stops the program only
while that overlay is loaded. A symbol of an overlay, such as ``castle.run``,
can be typed before the program loads the overlay. While the overlay is not
loaded, the row says so, as in ``$4000  overlay 'castle' is not loaded``, and
other code at that address runs without a stop.

A symbol that several overlays have, such as a routine in each of two
overlays that take turns, makes one breakpoint that is in each of them. Its
row shows the place in the overlay that is loaded.

In a debug session, the on-screen debugger and the editor share breakpoints.
The column Whose says ``editor`` for a breakpoint that the editor shows too,
and ``emulator`` for one that only the on-screen debugger has:

- A breakpoint that you make here on an instruction with a line of source
  appears in the editor on that line, and is the editor's from then on,
  unless the editor has a breakpoint on that line already.
- Remove on a breakpoint of the editor removes it in the editor too. The On
  switch of a breakpoint of the editor is gray.
- An instruction breakpoint of the editor, such as one set in the Disassembly
  view of VS Code, has no Remove, and its dot in the Disassembler and in
  Source is blue. Only the editor removes it.
- A breakpoint at an address that has no line of source is the emulator's,
  and so is every Byte at, Word at, Written at, Read at, IRQ and NMI. Without
  an editor, every breakpoint is the emulator's.

``load`` in `The Debug Console`_ loads another build of the program, as
`load, start, and stop`_ describes. A breakpoint of the emulator that was
typed as a symbol moves to where the symbol is in that build, and one that
was typed as an address stays at the address. When the build does not have
the symbol, the breakpoint is off, and its row says so, as in ``turns is not
in this program``.

Profiler counts the instructions that run, as the script command
:ref:`profile <emu-scripting>` does, and shows the counts while it counts.
Start clears the counts. Each function has the times it was called, the
instructions it ran, their cycles, and its share of all the cycles. A click on
a column sorts by it. A function opens to its instructions, and a branch has
the times it was taken where a function has its calls.

Memory shows RAM, XRAM or the XSTACK as bytes and as text. The last column
has the symbols that begin in the row. Point at a byte to see its symbol, its
segment, its overlay and its source line. Click a byte and type hex digits to
change it; a byte of an instruction chooses the whole instruction. A byte that
changes is yellow for a moment.

Memory Segments shows the memory map of the program as a tree. RAM and XRAM
are at the top, each with what the program has in that memory. A row under
them is a segment, a region or an :ref:`overlay <rp6asm-overlays>`, with its
first address and its size in bytes. The column End, with its last address,
starts hidden, and a right-click on a heading shows it. An overlay opens to the
segments, the regions and the overlays that are written in it. A region opens
to what is in it: its segments, the overlays that take turns there, and the
regions that are in that region. A program without regions and overlays, such
as a C program, has only the rows of its segments, under RAM.

The bars ``RAM`` and ``XRAM`` above the tree are each memory from $0000 to
$FFFF, with the segments that are in memory now. A region of XRAM is a frame
in its bar. The columns after the size have the names of the keys of
``.overlay``, and a row has in them what the program wrote:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Column
     - What it shows
   * - Loaded
     - ``yes`` for an overlay that is in memory now, and ``no`` for one that
       is not. A row that is not in memory is gray, with the rows in it.
   * - loaded=
     - The label of the sentinel of the overlay, the byte that says whether
       the overlay is in memory.
   * - is=
     - The value that the sentinel has while the overlay is loaded. Without
       ``is=``, the overlay is loaded while the sentinel is not 0.
   * - now
     - The value of the sentinel now, in decimal.
   * - with=
     - The segment or the region that the overlay is loaded with.
   * - asset
     - Where the bytes of the overlay or the region are until the program
       loads them, when the assembler knows: the name of an asset, as in
       ``dialect-5``, a place in XRAM, as in ``XRAM $CB12``, or a segment of
       the program, as in ``startup.INITPARTS``.
   * - Where
     - A bar from $0000 to $FFFF with the segments of the row. A segment that
       is not in memory now is an outline.

An overlay that has neither ``loaded=`` nor ``with=`` is loaded while memory
has the bytes of the overlay. A click on a row that is in memory chooses its
bytes.

Memory Heatmap is a picture of RAM or of XRAM, a dot for each byte, with
$0000 at the top left and 256 bytes in a row. A dot has the color of what the
program did there since the last Clear: ran an instruction, read, or wrote.
In XRAM, a dot is a byte that the program read or wrote through RW0 or RW1.
Point at a dot to see its address, its symbol, its segment, and how many
times each thing happened. Click a dot to choose the byte, which Memory then
shows.

Audio draws the sound as waveforms, all to the same scale: the left and the
right of the PCM, the left and the right of the PSG, the OPL2, the bell, and
the left and the right of the mix that you hear.

Timing shows what the emulator spends its time on, in milliseconds for each
frame of the machine. Its first line has the frames per second of the machine.
The rows under Engine are the machine and its window: the 6502 and the chips,
the video, the sound, the input, and Present, which is the frame on its way to
the display. The rows under Debug are the on-screen debugger. Each open window
has a row, Draw the overlay is the rest of the drawing, and Overlay check is
the look for the overlays of the program in memory. An overlay that is found by
comparing its bytes has a row under Overlay check, with its name. A row has the
average of the times that it took over the last second, and the low and the
high over the last seconds. The last column draws them on a scale of powers of
ten, from 0.001 to 100 milliseconds: a line from the low to the high, and a
mark at the average.

While the program runs, a window shows its contents as they were at a moment
a few times a second. While the program is paused, every window shows the
machine exactly as it is.

A click in any of these windows chooses a place in memory: an instruction, a
line of source, a variable, a byte, the place of a breakpoint, or a row of
Memory Segments. Every window that has the place marks it and brings it into
view, so a click on a variable shows its bytes in Memory, a click on a line of
source shows its instructions in the Disassembler, and a click on an overlay
shows its code in the Disassembler and in Source. Memory Segments marks the
row of the segment, the overlay or the region that has the place. The mark is
fainter than the yellow row with the arrow, which stays the instruction that
runs. A window
that moves to the place stops following the program until you tick Follow
again.

The Debug and Hardware menus open and close the windows. The windows of the
program open beside and below the emulated screen, which makes room for them.
Drag a window by its title to move it, or to dock it at another side or as a
tab of another window. A right-click on a heading of a table lists the
columns of the table, to hide and to show each.

The File menu opens another ROM with the file dialog of your desktop. On
Linux the dialog is ``zenity`` or ``kdialog``, and the menu item is gray when
neither is installed. The on-screen debugger reads the ELF file beside
the opened ROM, and a breakpoint made from a symbol is placed again by its
name.

The Options menu sets window and UI scale, the theme and the transparency of
the windows, it switches between the window and fullscreen, and it shows the
loaded ROM's own help and the credits. The emulator keeps the scale, the
theme, the transparency and the layout of the windows for the next run. The
themes are RP6 Dark, RP6 Light, Dark, Light and Classic, and a first run has
RP6 Dark.

.. _emu-dap:

The Debug Adapter Protocol
--------------------------

``--dap`` speaks DAP on stdio. There is no port to connect to; the editor
launches the emulator and talks to it over the pipe.

The launch request takes ``program``, ``args``, and optionally ``elf``, the
path of the ELF file with the debug information. Without it, that is the
``.elf`` file beside the program. ``stopOnEntry`` breaks before the first
instruction, which is at ``reset`` in an :doc:`rp6asm` program, and in the
start-up code that runs before ``main`` in a C program. ``stopOnExit`` is on
by default and keeps the session alive after the program ends, so the final
screen remains on display. The program's ``stdout`` and ``stderr`` reach the
Debug Console as output events of those two categories, so VS Code shows
``stderr`` in red.


.. _emu-scripting:

Scripting
=========

.. note::

   Scripting is beta and may change.

The emulator has a language for testing and inspecting a program. A script does
what a person at the machine does: it types, holds keys down, and moves the
mouse. It also reads and changes what a person can't reach, such as memory and
the registers of the 6502. The same lines work in three places:

- In `The Debug Console`_ of VS Code, where you type them while you debug.
- In a file, which tests a program with no one at the keyboard. See `Scripts
  in a File`_.
- From a program, such as a test in Python. See `Scripts from a Program`_.

This script tests a game. The Python test sends the same lines, and checks more
with a loop:

.. tab:: Script

   .. code-block:: text
      :caption: tests/start.txt

      # Enter starts the game, with three lives.
      wait "Press Enter"
      keyboard.enter = 1          # hold the key down
      wait "Level 1"
      keyboard.enter = 0
      expect uint8(lives) == 3

      # Skip to the last life, and wait for the end of the game.
      uint8(lives) = 1
      wait "Game over" within 1200
      wait status.exit == 0

.. tab:: Python

   .. code-block:: python
      :caption: tests/start.py

      import rp6502

      with rp6502.Emu() as emu:
          emu("""
              # Enter starts the game, with three lives.
              wait "Press Enter"
              keyboard.enter = 1
              wait "Level 1"
              keyboard.enter = 0
          """)
          assert emu("uint8(lives)") == 3

          # Each lost life prints "Hit".
          for left in 2, 1, 0:
              emu('wait "Hit"')
              assert emu("uint8(lives)") == left
          emu("wait status.exit == 0")

This runs the script. :ref:`Testing <sdk-testing>` on the SDK page shows how to
run both as tests of a project.

.. code-block:: text

  rp6502-emu --script tests/start.txt game.rp6502

Lines
-----

Each line is a command or an expression. `Commands`_ do things: they run the
program, type into it, and check what it did. `Expressions`_ show things:
memory, registers, and what the program printed. ``=`` after an expression
changes what it shows.

.. code-block:: text

  wait "Level 1"            # a command
  uint8(lives)              # an expression, which shows 3
  uint8(lives) = 1          # the game now has one life left

``#`` starts a comment. A line that begins with the word of a command is that
command. Anything in parentheses is an expression, so for a program with a
routine named ``run``, write ``(run)``.

The value of an expression is shown as JSON. A script in a file prints it, the
Debug Console shows it as the answer, and ``emu()`` in Python returns it. JSON
shows ``True``, ``False``, and ``None`` as ``true``, ``false``, and ``null``.
In a line, write them the way Python does.

A line fails when it has a mistake, when the machine can't do it, or when a
check such as ``expect`` is false. A script in a file ends at its first line
that fails. The Debug Console shows the reason and takes the next line.

Frames
------

Commands that run the program count time in frames. There are 60 frames in a
second, so ``run 600`` runs the program for ten seconds of its own time,
however fast the computer is.

``wait``, ``run to``, and ``call`` run the program until something happens,
and ``input`` runs it until the program has taken what was typed. When that
has not happened after 600 frames, the line fails. ``within``
at the end of the line sets another limit:

.. code-block:: text

  wait "Game over" within 1200

A script in a file or from a program runs without a window, and the program
runs only during a command that runs it. Between two lines, no time passes for
the program. In the Debug Console, the program runs in its window as always,
unless it is paused.

Commands
--------

.. list-table::
   :widths: 50 50
   :header-rows: 1

   * - Command
     - What it does
   * - ``expect <expression>``
     - Fails unless the expression is true.
   * - ``wait <expression> (within <frames>)``
     - Runs the program until the expression is true.
   * - ``run <frames>``
     - Runs the program for that many frames.
   * - ``run to <address> (within <frames>)``
     - Runs the program until the 6502 gets to the address.
   * - ``call <address> (<a>) (<x>) (<y>) (within <frames>)``
     - Runs a routine until it returns.
   * - ``input "<text>"|<key> ... (within <frames>)``
     - Types into the console.
   * - ``peek <memory>``
     - Reads memory the way the 6502 does.
   * - ``poke <memory> <value>``
     - Writes memory the way the 6502 does.
   * - ``load "<rom>"``
     - Loads a ROM and starts it.
   * - ``start``, ``stop``
     - Start the program again, and stop it.
   * - ``state save "<file>"``, ``state load "<file>"``
     - Save the whole machine, and load it.
   * - ``screenshot "<file>"``
     - Saves the picture.
   * - ``wav "<file>" <frames>``
     - Runs the program and records the sound.
   * - ``profile start``, ``profile stop "<file>"``
     - Count the instructions that run in between, and save the counts.
   * - ``pause``, ``continue``
     - Pause the program and continue it, in the Debug Console.
   * - ``help (<word>)``
     - Explains the language, or a word of it.

A word in ``< >`` stands for what you write there. A part in parentheses can be
left out, and the parentheses are not typed. ``|`` separates choices, and
``...`` means that more can follow. The path of a file is in double quotes. A
path that isn't absolute starts at the directory that the emulator started in.

expect
^^^^^^

.. code-block:: text

  expect <expression>

Fails unless the expression is true. As in Python, ``False``, ``None``, 0, and
an empty string or list count as false, and every other value counts as true.
The message of a failure shows the values. With 2 lives left, ``expect
uint8(lives) == 3`` fails with:

.. code-block:: text

  expected uint8(lives) == 3, got 2 == 3

Text by itself is looked for in ``stdout``, after the text that was found
last. `stdout, stderr, and console`_ describes how text is used up.

.. code-block:: text

  expect "Ready"
  expect "error" not in stderr
  expect uint8(board, 3) == [1, 2, 0]

wait
^^^^

.. code-block:: text

  wait <expression> (within <frames>)

Runs the program until the expression is true. The expression is checked at
once, and then after every frame. Text by itself is looked for in ``stdout``,
as with ``expect``. The line fails after 600 frames, or after the frames of
``within``.

.. code-block:: text

  wait "Ready"
  wait "login:" in console
  wait uint8(lives) == 0 within 60

run and run to
^^^^^^^^^^^^^^

.. code-block:: text

  run <frames>
  run to <address> (within <frames>)

``run`` runs the program for a number of frames. ``run to`` runs it until the
6502 gets to the instruction at an address, and stops it before that
instruction runs. The address is a number, or a symbol such as a label or a
function. A label in an :ref:`overlay <rp6asm-overlays>` counts only while its
overlay is loaded. ``run to`` fails after 600 frames, or after the frames of
``within``.

.. code-block:: text

  run 60
  run to main
  run to $0300 within 120

``run to main`` at the start of a script lets the program set itself up first.

call
^^^^

.. code-block:: text

  call <address> (<a>) (<x>) (<y>) (within <frames>)

Calls a routine of the program, as ``jsr`` does, and runs it until it returns.
The numbers after the address go into A, X, and Y, and a register without a
number keeps what it has. Afterward, ``status`` has what the routine left in
the registers. This checks a routine that doubles A:

.. code-block:: text

  run to main
  call double 21
  expect status.a == 42

The program then goes on from where it was, with the registers that it had
before the call. A call that takes more than 600 frames, or the frames of
``within``, is undone, and the line fails.

input
^^^^^

.. code-block:: text

  input "<text>"|<key> ... (within <frames>)

Types into the console. Text is in double quotes. A key is written by its
name, with ``+ctrl``, ``+shift``, ``+alt``, or ``+cmd`` after it. ``+cmd`` is
the Cmd key of a Mac. `keyboard`_ lists the names.

.. code-block:: text

  wait "Would you like instructions?"
  input "no" enter
  wait "end of a road"
  input "take lamp\r"
  input up up enter
  input c+ctrl

Enter is the key ``enter``, or ``\r`` in text. ``input eof`` ends ``stdin``
once the program has read everything typed. A read then returns 0 bytes. The
line fails when the program has not taken what was typed after 600 frames, or
after the frames of ``within``.

A key sends what it sends on a US keyboard, whatever layout the machine is set
to, and :doc:`term` lists what every key sends. ``+ctrl`` sends the control
character, and ``+alt`` puts ESC in front. With ``keyboard.num = 1``, ``input
kp8`` is an 8, and otherwise it is the up arrow. A key that sends nothing, such
as ``capslock`` or ``lshift``, is an error.

``input`` doesn't hold a key down. For a program that reads which keys are
down, as a game does, use `keyboard`_.

peek and poke
^^^^^^^^^^^^^

.. code-block:: text

  peek <memory>
  poke <memory> <value>

Read and write memory the way the 6502 does, so a register of the RIA or the
VIA does what it does for a program. ``<memory>`` is written as in
`Memory`_, and ``<value>`` is a number or a list of numbers.

.. code-block:: text

  peek uint8($FFE2)                 # takes a character from RX
  poke uint8($FFE1) 'A'             # sends an A to the console
  poke uint8(xram(XRAM_PSG + 6)) 0  # ends a note of the PSG

In XRAM, ``poke`` writes as the registers RW0 and RW1 do, so a write to a sound
generator takes effect. Nothing else in the language triggers a register. A
line such as ``uint8($FFE2)`` shows what is in RX and leaves it there.

load, start, and stop
^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

  load "<rom>"
  start
  stop

``stop`` stops the program. If a :ref:`launcher <api-launcher>` started it,
the launcher runs again. ``start`` starts a stopped program from its
beginning, with memory as the program left it, and does nothing while the
program runs. ``load`` loads a ROM and starts
it. The program must be stopped before ``load``, and afterward the symbols are
those of the new ROM.

.. code-block:: text

  stop
  load "adventure.rp6502"

state
^^^^^

.. code-block:: text

  state save "<file>"
  state load "<file>"

Saves the whole machine to a file, and loads it. The program goes on from
where it was when the state was saved. The picture is the old one until the
next frame. A state can't be saved while the program has a file open for
writing.

.. code-block:: text

  state save "level2.state"
  state load "level2.state"

screenshot
^^^^^^^^^^

.. code-block:: text

  screenshot "<file>"

Saves the canvas as a PNG file. To check a picture without a file, use
``crc(screenshot)``, as `crc`_ describes.

.. code-block:: text

  screenshot "title.png"

wav
^^^

.. code-block:: text

  wav "<file>" <frames>

Runs the program for a number of frames and saves the sound of those frames as
a WAV file, 16-bit stereo at 48 kHz. With ``--mute``, the file is silent.

.. code-block:: text

  wav "jump.wav" 60

profile
^^^^^^^

.. code-block:: text

  profile start
  profile stop "<file>"

Counts the instructions that the 6502 runs between ``start`` and ``stop``, and
saves the counts as a JSON file. The file is a list with an entry for each
instruction that ran:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Field
     - Value
   * - ``address``
     - The address of the instruction.
   * - ``runs``
     - How many times it ran.
   * - ``cycles``
     - The cycles that it took in all.
   * - ``taken``
     - How many times it branched, or ``null`` for an instruction that is not
       a branch.
   * - ``function``
     - The function or routine that it is in.
   * - ``line``
     - Its source file and line.
   * - ``overlay``
     - Its overlay, or ``null``.

This test in Python prints the ten instructions that took the most time:

.. code-block:: python

  import json
  import rp6502

  with rp6502.Emu() as emu:
      emu("""
          run to main
          profile start
          run 60
          profile stop "profile.json"
      """)

  with open("profile.json") as file:
      profile = json.load(file)
  profile.sort(key=lambda entry: entry["cycles"], reverse=True)
  for entry in profile[:10]:
      print(entry["cycles"], entry["function"], entry["line"])

pause and continue
^^^^^^^^^^^^^^^^^^

.. code-block:: text

  pause
  continue

Pause the program and continue it, as the buttons of VS Code do. Only the
Debug Console has these two commands. A script in a file does not have them,
because its program runs only during a command.

help
^^^^

.. code-block:: text

  help (<word>)

``help`` introduces the language. ``help commands`` and ``help expressions``
list what you can type, and ``help`` with a word from those lists explains
that word. ``?`` is short for ``help``.

.. code-block:: text

  help
  help commands
  help wait

Expressions
-----------

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Expression
     - What it is
   * - ``lives``
     - A symbol of the program.
   * - ``uint8(<address>)``
     - A number in memory, of 8 to 64 bits.
   * - ``uint8(<address>, <count>)``
     - A list of numbers in memory.
   * - ``uint8(xram(<address>))``
     - A number in XRAM.
   * - ``stdout``, ``stderr``, ``console``
     - What the program printed.
   * - ``clipboard``
     - The text on the clipboard.
   * - ``status``
     - The registers of the 6502, the exit code, and more.
   * - ``keyboard``
     - The keys that are down.
   * - ``pad[0]``
     - A gamepad, from ``pad[0]`` to ``pad[3]``.
   * - ``mouse``
     - The mouse.
   * - ``tablet``
     - The pointer and touch.
   * - ``crc(<value>)``
     - The CRC-32 of a value.

The `operators <Operators_>`_ are those of Python, as in ``uint8(lives) * 2 +
1`` and ``"error" in stdout``. ``=`` changes memory, a register, or a device,
and so do ``+=``, ``-=``, ``*=``, ``//=``, ``%=``, ``&=``, ``|=``, ``^=``,
``<<=``, and ``>>=``.

.. _emu-symbols:

Symbols
^^^^^^^

A script can use the symbols of the program: its variables, functions, and
labels, and the constants of its ``#define`` lines or of its assembly source.
The emulator reads them from the ELF file beside the ROM, such as
``hello.elf`` for ``hello.rp6502``. A project made with the :doc:`sdk` writes
that file with every build, and so does :doc:`rp6asm`.

The symbol of a variable, a function, or a label is its address, and a
constant is its number. So ``lives == 3`` asks whether the variable is at
address 3, and ``uint8(lives) == 3`` asks whether it holds a 3.

A symbol alone on a line shows what is known about it. For a C program built
with llvm-mos, that is the address, the type, and the value:

.. code-block:: text

  lives
  {"address": 1253, "type": "uint8", "value": 3}

For cc65 and for assembly, a variable shows its address and its size, as in
``{"address": 1253, "size": 1, "type": null}``. A label of code shows its
address, and a symbol in XRAM or in an overlay also shows where it is.

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Expression
     - What it is
   * - ``player.x``
     - The address of the member ``x`` of the struct ``player``.
   * - ``player_t.x``
     - How many bytes ``x`` is from the start of a ``player_t``.
   * - ``player_t.size``
     - The size of a ``player_t``, in bytes.
   * - ``address(lives)``
     - The address of ``lives``.
   * - ``define(LEVELS)``
     - The number of the constant ``LEVELS``.
   * - ``sizeof(scores)``
     - The size of ``scores``, in bytes.
   * - ``countof(scores)``
     - The number of elements in the array ``scores``.

The words of expressions, such as ``mouse``, come before a symbol of the same
name, so a variable named ``mouse`` is ``address(mouse)``. `Lines`_ shows what
to write for a symbol with the name of a command. When two
source files define the same name, :ref:`sdk-sizes-and-paths` shows how to
pick one.

A cc65 program has no names for the members of a struct. A compiler that
optimizes can leave a variable out, or keep it in another form, and then a
line that uses the variable fails with a message that says so.

Memory
^^^^^^

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Expression
     - What it is
   * - ``uint8(lives)``
     - The byte at the address of ``lives``.
   * - ``int16($0200)``
     - A 16-bit number that can be negative.
   * - ``uint16(scores, 8)``
     - A list of 8 numbers.
   * - ``uint8(xram(XRAM_PSG), 32)``
     - A list of 32 bytes in XRAM.
   * - ``uint8(lives) = 99``,
       ``uint8(lives) -= 1``
     - Changes the number.
   * - ``uint8(board) = [1, 2, 0]``
     - Changes three numbers, from the address of ``board`` up.

The types are ``uint8``, ``uint16``, ``uint24``, and so on to ``uint64``, and
``int8`` to ``int64`` for numbers that can be negative. The name has the
number of bits. In memory, the low byte comes first.

An address counts bytes, so element 3 of a ``uint16_t`` array is
``uint16(scores + 3 * 2)``, or ``uint16(scores, 8)[3]``. To change an element,
assign to its address, as in ``uint16(scores + 3 * 2) = 100``.

A symbol needs nothing in front, whether it is in RAM, in XRAM, or in an
:ref:`overlay <rp6asm-overlays>`, as in ``uint16(scores)``. A symbol of an
overlay is an error while its overlay is not loaded. A number is an address
in the memory of the 6502, as in ``uint8($0200)``. ``xram(<number>)`` is that
address in XRAM, as in ``uint8(xram($C400))``. For an address in an overlay,
count from a symbol of the overlay, as in ``uint8(castle.start + 2)``.

An assignment changes memory and triggers no register, so it does not change
a sound that is playing. `peek and poke`_ read and write the way the 6502 does.

stdout, stderr, and console
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Expression
     - What it is
   * - ``stdout``
     - What the program wrote to ``stdout``.
   * - ``stderr``
     - What the program wrote to ``stderr``.
   * - ``console``
     - Everything the console outputs: ``stdout`` and ``stderr``, with a
       carriage return before each newline, the line editor's echo of what is
       typed, and the messages of the system.

What a script types is in ``console`` and not in ``stdout``.

Text is used up as a script finds it. When ``wait`` or ``expect`` finds a text,
by itself or with ``in``, everything up to the end of that text is gone, and
the next line sees only what came after it. A second ``wait "Ready"`` therefore
waits for the program to print "Ready" again. ``not in`` uses nothing up.

.. code-block:: text

  wait "Would you like instructions?"
  input "no" enter
  wait "end of a road"
  expect "error" not in stderr

A stream alone on a line shows all of its text and uses it up. An expression
with more in it, such as ``stdout[-20:]`` for the last 20 characters, uses
nothing up. ``stdout = ""`` throws the text away. The three streams are used
up separately.

A stream keeps the text that nothing has used. When that is more than 64 KB,
only the last 4 KB is kept.

Text is Unicode, so ``expect "café"`` finds the word in any code page that has
an é.

clipboard
^^^^^^^^^

The text on the clipboard of the VGA terminal, where Ctrl-Shift-C copies and
Ctrl-Shift-V pastes. This pastes a line into BASIC:

.. code-block:: text

  clipboard = "PRINT 6*7"
  input v+ctrl+shift enter
  wait "42"

A script in a file or from a program has a clipboard of its own, so the
clipboard of the computer does not change. In the Debug Console, an assignment
also puts the text on the clipboard of the computer.

status
^^^^^^

``status`` alone shows all its fields, and ``status.pc`` shows one.

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Field
     - Value
   * - ``pc``, ``a``, ``x``, ``y``, ``sp``, ``p``
     - The registers of the 6502. An assignment sets one, as in ``status.a =
       5``.
   * - ``op``, ``busy``
     - The registers OP and BUSY of the RIA.
   * - ``running``
     - ``True`` while the 6502 runs.
   * - ``exit``
     - The exit code of the program. It is ``None`` until the program exits,
       and stays ``None`` when ``stop`` ends it.
   * - ``seed``
     - The seed of the random numbers that the program draws. An assignment
       sets it. To give a program the same numbers from its start, set the
       seed on the first line of the script.
   * - ``memseed``, ``memfill``
     - The seed of the random fill of RAM and XRAM, or the byte of
       ``--memfill``. The other is ``None``.
   * - ``rom``
     - The path of the ROM.

.. code-block:: text

  wait status.exit != None
  expect status.exit == 0

``memseed`` is there because RAM and XRAM hold unknown values until a program
writes them. To find a program that reads memory too early, the emulator fills
both from a new seed on every run. To repeat a failed run, give the emulator
``--memseed`` and ``--seed`` with the numbers that the failure printed. The
clock and the files on ``SAVE:`` are not repeated.

keyboard
^^^^^^^^

The keys that are down, for a program that reads the :ref:`keyboard
<ria-keyboard>` to find which keys are held. To type text, use `input`_.

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Line
     - What it does
   * - ``keyboard.space = 1``,
       ``keyboard.space = 0``
     - Holds the key down, and releases it. ``True`` and ``False`` work too.
   * - ``keyboard.lctrl = 1``,
       ``keyboard.c = 1``
     - Holds both keys down.
   * - ``keyboard["1"] = 1``,
       ``keyboard[0x2C] = 1``
     - Holds down a digit key, and a key by its keycode.
   * - ``keyboard.caps = 1``
     - Turns the lock on. The locks are ``num``, ``caps``, and ``scroll``, and
       they start off.
   * - ``keyboard``
     - Shows the keys that are down and the locks that are on, such as
       ``{"space": true, "num": true}``.

A key stays down until the script releases it. The program reads the key only
while it runs, so a script in a file needs a ``run`` or a ``wait`` in between:

.. code-block:: text

  keyboard.space = 1
  run 2
  keyboard.space = 0

``keyboard`` and ``input`` take the same names. Letters are ``a`` to ``z``,
digits are ``0`` to ``9``, function keys are ``f1`` to ``f12``, and keypad
digits are ``kp0`` to ``kp9``. For the keyboard, a digit is written
``keyboard["0"]`` to ``keyboard["9"]``. The rest are:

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

A keycode is the usage code of a key in the USB HID specification, from 4 to
255.

pad
^^^

The four :ref:`gamepads <ria-gamepads>`, ``pad[0]`` to ``pad[3]``. A gamepad
must be connected before anything else is set.

.. code-block:: text

  pad[0].connected = 1
  pad[0].start = 1
  run 2
  pad[0].start = 0
  pad[0].lx = -128          # the left stick, all the way left

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Fields
     - Value
   * - ``connected``
     - 1 connects a gamepad with nothing pressed, and 0 disconnects it.
   * - ``type``
     - ``"western"``, ``"eastern"``, ``"playstation"``, or ``None``.
   * - ``sticks``
     - ``True`` for a gamepad with analog sticks.
   * - ``a b c x y z l1 r1 l2 r2 l3 r3 select start home``
     - The buttons. 1 presses a button, and 0 releases it.
   * - ``up down left right``
     - The D-pad.
   * - ``lx ly rx ry``
     - The sticks, from -128 to 127.
   * - ``lt rt``
     - The triggers, from 0 to 255.

``pad[0]`` alone shows only the fields that are not 0, false, or empty, and so
do ``keyboard``, ``mouse``, and ``tablet``.

mouse
^^^^^

The :ref:`mouse <ria-mouse>`. A mouse reports how far it moved, so a script
adds to ``x`` and ``y``.

.. code-block:: text

  mouse.x += 10             # move right by 10
  mouse.left = 1

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Fields
     - Value
   * - ``x y wheel pan``
     - How far each has moved since the start.
   * - ``left right middle back forward``
     - The buttons.

tablet
^^^^^^

The :ref:`tablet <ria-tablet>`, a pointer that has a place on the canvas, and
touch.

.. code-block:: text

  tablet.x = 160
  tablet.y = 120
  tablet.left = 1
  tablet.touch = [[10, 20], [30, 40]]

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Fields
     - Value
   * - ``x y``
     - The place of the pointer on the canvas.
   * - ``wheel pan``
     - How far each has moved since the start.
   * - ``left right middle back forward``
     - The buttons.
   * - ``hover``
     - ``True`` while there is a pointer. 0 takes the pointer away.
   * - ``touch``
     - A list of up to eight fingers, each ``[x, y]``. ``[]`` lifts them.

An assignment to ``x``, to ``y``, or to a button makes a pointer appear, as a
mouse or a pen does. The first finger of ``touch`` moves the pointer to its
place. The mouse moves the pointer of the tablet too, as it does on a
desktop.

crc
^^^

``crc(<value>)`` is the CRC-32 of a value, a number that changes when
anything in the value does. The value is a string, memory such as
``uint8(level, 256)``, or a list of bytes. ``crc(screenshot)`` is the CRC-32
of the canvas, so a test can check a picture without a file. Show the number
once when the picture is right, then check for that number:

.. code-block:: text

  crc(screenshot)
  expect crc(screenshot) == 4095608525
  crc(uint8(xram(0), 4096))

Operators
^^^^^^^^^

Expressions are those of Python, for whole numbers, strings, lists, ``True``,
``False``, and ``None``. They give the same result as in Python, or an error,
with two exceptions: ``$FF`` is hex, and ``'A'`` is the number 65, as in C, so
a string is always in double quotes. For a C programmer, these are the
differences:

- Hex is also ``0xFF`` and ``0xFF_FF``, binary is ``0b1010``, and octal is
  ``0o17``. ``010`` is an error.
- The escapes are those of C, such as ``\n`` and ``\x1B``, but ``\xE9`` in a
  string is the character é.
- Write ``and``, ``or``, and ``not`` for ``&&``, ``||``, and ``!``. There are
  no casts and no ``?:``.
- ``//`` divides whole numbers. It rounds down, so ``-7 // 2`` is -4 where C
  gives -3, and ``-7 % 2`` is 1 where C gives -1. ``/`` is an error, because it
  makes a float in Python. ``**`` raises to a power.
- ``| ^ &`` come before the comparisons, so ``x & 1 == 0`` means
  ``(x & 1) == 0``.
- ``1 < x < 5`` means ``1 < x and x < 5``.
- ``0 or 3`` is 3, and ``2 and 3`` is 3. In C, both are 1.
- A number that fits neither ``int64`` nor ``uint64`` is an error.
- ``"a" in stdout`` looks for a string in a string, and ``3 in [1, 3]`` for a
  value in a list. ``stdout[-20:]`` is the last 20 characters, and
  ``uint8(board, 9)[0]`` is the first number of a list.

There are no variables. A test that needs them is written in Python, as
`Scripts from a Program`_ shows.

Scripts in a File
-----------------

``--script`` and a file runs the lines of the file, without a window:

.. code-block:: text

  rp6502-emu --script tests/start.txt game.rp6502

The value of each expression is printed on a line of stdout. After the last
line, the emulator exits with code 0. The first line that fails ends the
script, and the exit code is 1. The reason and the status of the machine are
on stderr. After them, what the program wrote and the script did not use is on
stdout.

.. code-block:: text

  tests/start.txt:6: expected uint8(lives) == 3, got 2 == 3
  PC=$034A A=$03 X=$02 Y=$01 SP=$F9 P=$07 OP=$18 BUSY=$00 RESB=1 SEED=3086780169 MEMSEED=1727826350 ROM=FS:/home/user/game/build/game.rp6502

:ref:`Testing <sdk-testing>` on the SDK page shows how to run the scripts of a
project as its tests. An :doc:`rp6asm` program can have :ref:`its tests
<rp6asm-testing>` at the end of its own source.

Scripts from a Program
----------------------

With ``--script -``, the emulator reads the lines from stdin, so a program in
any language can drive it. Every line gets one line of answer on stdout once it
has finished: ``ok`` and the value, or ``fail`` and the reason, both as JSON. A
line without a value answers ``ok null``. After a failure, the script goes on:

.. code-block:: text

  wait "Press Enter"         -> ok null
  uint8(lives)               -> ok 3
  expect uint8(lives) == 2   -> fail "expected uint8(lives) == 2, got 3 == 2"
  stdout                     -> ok "\n"

Comments and empty lines get no answer. The end of stdin ends the emulator.

A test in Python does not need to do this itself. ``rp6502.Emu`` of
``tools/rp6502.py`` starts the emulator, ``emu()`` sends lines and returns the
value of the last one, and a line that fails raises ``ScriptError``:

.. code-block:: python

  import rp6502

  with rp6502.Emu() as emu:
      emu('wait "Level 1"')
      lives = emu("uint8(lives)")
      emu(f"uint8(lives) = {lives + 1}")

:ref:`Testing <sdk-testing>` on the SDK page describes ``rp6502.Emu``.
