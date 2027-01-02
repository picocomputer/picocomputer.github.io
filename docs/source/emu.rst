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

When a program does something that you don't expect, stop it on a line of its
source, look at its variables, and run it from there a line at a time. This
works in VS Code for C and :doc:`rp6asm` programs, and the project template of
the :doc:`sdk` has it set up already. Other editors can do it too when they
support the Debug Adapter Protocol (DAP).

- A **breakpoint** stops the program at a line, a function, or an instruction.
  Click beside the number of the line to set one.
- A **watchpoint** stops the program when a variable is read or written. It
  finds the code that changes a variable when it shouldn't. Right-click the
  variable in the Variables view, and choose "Break on Value Change".
- A **logpoint** prints a message in the Debug Console at a line, and the
  program runs on.

While the program is stopped, you can see the call stack and the registers,
change a variable, and look at memory and at the instructions of the 6502.
Point at a name in the source to see what is there.

A breakpoint can have a condition, such as ``val(lives) == 3``, and then stops
the program only when that is true. It can also have a hit count, such as
``==5`` for the fifth time, ``5`` for the fifth time and every one after it, or
``%3`` for every third time. A breakpoint whose condition has an error stops
the program, and the Debug Console shows the error.

You write conditions, watches, and the ``{ }`` of a logpoint in the language of
your program:

- For RP6ASM, that is the `script language <Scripting_>`_, the same one as in
  the Debug Console. A name is an address, as in your source, so ``lives == 3``
  asks about the address. ``val(lives) == 3`` asks about the number there, and
  ``status.a == 3`` about the register A. A name alone, a field such as
  ``boss.health``, or an element such as ``scores[1]`` shows its value in a
  watch and in ``{ }``.
- For C, it is C. ``lives == 3`` asks about the value of the variable, ``$A``
  is the register A, and hex is ``0xFF``.

You can set a breakpoint in an :ref:`overlay <rp6asm-overlays>` before the
program loads it.

In the memory view of VS Code, and in the watches of a C program, the addresses
of XRAM begin at $10000, so XRAM $1000 is $11000. In the script language, that
address is ``XRAM+$1000``.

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
- For RP6ASM, arrays and structures expand, and the call stack is exact. It
  ends early at a routine that changes the stack in a way that the assembler
  can't follow.

.. _emu-debug-console:

The Debug Console
-----------------

The Debug Console of VS Code shows what the program writes to ``stdout`` and
``stderr``. At its prompt, you can type a line of the `script language
<Scripting_>`_ to look at the machine or to change it, and the answer appears
below the line. This works while the program runs, so you can change a game as
you play it. As you type, VS Code offers the commands, the names of your
program, and after a dot, the fields of a structure.

.. list-table::
   :widths: 38 62
   :header-rows: 1

   * - Line
     - What it does
   * - ``help commands``
     - Lists the commands. ``help expressions`` lists what an expression can
       have, and ``help`` with a word from those lists, such as ``help run``,
       explains that word.
   * - ``score``
     - Shows what ``score``, a variable of the program, is and where.
   * - ``val(score)``
     - Shows its value.
   * - ``val(score) = 9999``
     - Changes it.
   * - ``run to draw_score``
     - Runs the program until the 6502 gets to ``draw_score``, and pauses it
       there.
   * - ``wait val(lives) == 0``
     - Runs the program until the last life is lost, and pauses it.
   * - ``val(table, uint8 * 8)``
     - Shows eight bytes from ``table`` on, as a list.
   * - ``21 in val(table, uint8 * 8)``
     - Says whether one of them is 21.

The language can also type into the program, hold keys and gamepad buttons
down, call a routine, and save the picture and the sound. A file of such lines
can test a program. `Scripting`_ describes all of it.

``run``, ``run to``, ``wait``, ``call``, and ``wav`` run the program to a
certain point. They pause it there, so that you can look at the registers and
the variables before it goes on. ``wait``, ``run to``, and ``call`` give up
after ten seconds. To give them more time, add a number of frames, as in ``wait
val(lives) == 0 within 3600`` for a minute. ``input`` only types, so a
program that was running stays running.



The output of the program shows a line at a time, once the line is complete,
and without its escape sequences. ``stdout`` at the prompt shows all of it,
even a line that is not complete yet, such as a question that waits for an
answer.

.. _emu-overlay:

The on-screen debugger
----------------------

``--debug`` opens a debugger over the emulated screen, and a debug session of
VS Code has it too. Its windows are in the Debug and Hardware menus. Most
need no explanation, so open them and look around. Here are some things to
try.

Step through the program in the Disassembler, with its buttons or with the
keys: F5 continues, F6 pauses, F11 steps into, F10 steps over, and F9 sets or
removes a breakpoint. The keys are the debugger's while the Disassembler has
the focus, and the program's at other times. Open Source beside it. While
Follow is ticked in both, they stay on the instruction that runs.

Click on something: an instruction, a line of source, a variable, a byte in
Memory, a breakpoint. The other windows go to the same place, so a click on a
variable shows its bytes in Memory, and a click on a line of source shows its
instructions in the Disassembler. A window that went somewhere stops
following the program until you tick Follow again.

Where a window takes an address, it takes an expression of the `script
language <Scripting_>`_: a name, a number such as ``$0200``, arithmetic such as
``sprites + 6 * 4``, and ``XRAM+$C400`` for a place in XRAM. `Expressions`_
has the rest. The boxes that say ``address expression`` take one. A
right-click on a byte in Memory makes a breakpoint there, or copies its
address as such an expression.

Overlays are one of the hard parts of programming a computer with 64 KB of
memory: code and data take turns at the same addresses, and a program must
never use what is not there at the moment. :ref:`RP6ASM
<rp6asm-overlays>` does much of that work, and Memory Segments shows what it
made. It is the memory map of the program as a tree, with every segment,
region and overlay at its address, and which overlays are in memory at this
moment. Run a program that has overlays and watch them come and go. It is a
good way to learn how overlays work.

Drag a window by its title to move it, or to dock it at another side or as a
tab of another window. A right-click on a heading of a table hides and shows
its columns. The Options menu has the scale, the theme and the transparency
of the windows. The emulator keeps them, and the layout of the windows, for
the next run.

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

This script tests a game: it starts the game, skips to the last life, and waits
for the end. The Python test loses all three lives instead, and checks them in
a loop:

.. tab:: Script

   .. code-block:: text
      :caption: tests/start.txt

      # Enter starts the game, with three lives.
      wait "Press Enter"
      keyboard.enter = 1          # hold the key down
      wait "Level 1"
      keyboard.enter = 0
      expect val(lives) == 3

      # Skip to the last life, and wait for the end of the game.
      val(lives) = 1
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
          assert emu("val(lives)") == 3

          # Each lost life prints "Hit".
          for left in 2, 1, 0:
              emu('wait "Hit"')
              assert emu("val(lives)") == left
          emu("wait status.exit == 0")

:ref:`Testing <sdk-testing>` on the SDK page shows how to run both as tests of
a project. This command runs the script:

.. code-block:: text

  rp6502-emu --script tests/start.txt game.rp6502

Lines
-----

Each line is a command or an expression. `Commands`_ do things: they run the
program, type into it, and check what it did. `Expressions`_ show things:
memory, registers, and what the program printed. With ``=``, a line changes a
value in memory, a register, or a device.

.. code-block:: text

  wait "Level 1"            # a command
  val(lives)                # an expression, which shows 3
  val(lives) = 1            # the game now has one life left

``#`` starts a comment. A line that begins with the word of a command is that
command. Anything in parentheses is an expression, so for a program with a
routine named ``run``, write ``(run)``.

The value of an expression is shown the way Python writes it, such as ``3``,
``"Ready"``, ``[1, 2, 3]``, or ``True``. A script in a file prints it, the
Debug Console shows it as the answer, and ``emu()`` in Python returns it.

A line fails when it has a mistake, when the machine can't do it, or when a
check such as ``expect`` is false. A script in a file ends at its first line
that fails. The Debug Console shows the reason and takes the next line.

Frames
------

Commands that run the program count time in frames. There are 60 frames in a
second, so ``run 600`` runs the program for ten seconds of its own time,
however fast the computer is.

``wait``, ``run to``, and ``call`` run the program until something happens, and
``input eof`` runs it until it has read everything typed. When that has not
happened after 600 frames, the line fails. ``within`` at the end of the line
sets another limit:

.. code-block:: text

  wait "Game over" within 1200

A script in a file or from a program runs without a window, and the program
runs only during a command that runs it. Between two lines, no time passes for
the program. In the Debug Console, the program runs in its window as always,
unless it is paused.

Commands
--------

In this table, a word in ``< >`` stands for what you write there. A part in
parentheses can be left out, and the parentheses are not typed. ``|`` separates
choices, and ``...`` means that more can follow.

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
   * - ``peek <address>(, <class>)``
     - Reads memory the way the 6502 does.
   * - ``poke <address> <value>``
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

The path of a file is in double quotes. A path that isn't absolute starts at
the directory that the emulator started in.

expect
^^^^^^

.. code-block:: text

  expect <expression>

``expect`` checks that the program did what it should: the line fails unless
the expression is true. As in Python, ``False``, ``None``, 0, and an empty
string or list count as false, and every other value counts as true. The
message of a failure shows the values. With 2 lives left, ``expect val(lives)
== 3`` fails with:

.. code-block:: text

  expected val(lives) == 3, got 2 == 3

Text by itself is looked for in ``stdout``, after the text that was found last.
`stdout, stderr, and console`_ describes how text is used up. In a longer
expression, say where to look, as in ``expect "Ready" in stdout and val(lives)
== 3``.

.. code-block:: text

  expect "Ready"
  expect "error" not in stderr
  expect val(board, uint8 * 3) == [1, 2, 0]

wait
^^^^

.. code-block:: text

  wait <expression> (within <frames>)

``wait`` runs the program until the expression is true. The expression is
checked at once, and then after every frame. Text by itself is looked for in
``stdout``, as with ``expect``. The line fails after 600 frames, or after the
frames of ``within``.

.. code-block:: text

  wait "Ready"
  wait "login:" in console
  wait val(lives) == 0 within 60

run and run to
^^^^^^^^^^^^^^

.. code-block:: text

  run <frames>
  run to <address> (within <frames>)

``run`` runs the program for a number of frames. ``run to`` runs it until the
6502 gets to the instruction at an address, and stops it before that
instruction runs. The address is a number, or a symbol such as a label or a
function. A label in an :ref:`overlay <rp6asm-overlays>` counts only while its
overlay is loaded. When the 6502 is at the address already, ``run to`` runs the
program until it gets there again. ``run to`` fails after 600 frames, or after
the frames of ``within``.

.. code-block:: text

  run 60
  run to main
  run to $0300 within 120

``run to main`` at the start of a script lets the program set itself up first.

call
^^^^

.. code-block:: text

  call <address> (<a>) (<x>) (<y>) (within <frames>)

``call`` tests a routine by itself. It calls the routine as ``jsr`` does, and
runs it until it returns. The numbers after the address go into A, X, and Y.
Put a calculation in parentheses, as in ``call double (20 + 1)``. A register
without a number has the value that it has in the program at that moment.
Afterward, ``status`` has what the routine left in the registers. This checks a
routine that doubles A:

.. code-block:: text

  run to main
  call double 21
  expect status.a == 42

The program then goes on from where it was, with the registers that it had
before the call. That is so too when the call takes more than 600 frames, or
the frames of ``within``, and the line fails. What the routine wrote to memory
stays.

input
^^^^^

.. code-block:: text

  input "<text>"|<key> ... (within <frames>)

``input`` types into the console. Text is in double quotes. A key is written by
its name, with ``+ctrl``, ``+shift``, ``+alt``, or ``+cmd`` after it. ``+cmd``
is the Cmd key of a Mac. `keyboard`_ lists the names.

.. code-block:: text

  wait "Would you like instructions?"
  input "no" enter
  wait "end of a road"
  input "take lamp\r"
  input up up enter
  input c+ctrl

Enter is the key ``enter``, or ``\r`` in text. ``input eof`` ends ``stdin``
once the program has read everything typed. A read then returns 0 bytes. That
line fails when the program has not read everything after 600 frames, or after
the frames of ``within``.

What is typed waits in the console until the program reads it, and no time
passes for the program. To test that the program asks first, ``wait`` for the
question before you type the answer.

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

  peek <address>(, <class>)
  poke <address> <value>

Some addresses are registers of the RIA or the VIA, where a read or a write
makes something happen: a read of the register IRQ ends the interrupt.
``peek`` and ``poke`` read and write memory as the 6502 does, and make it
happen. The class of the address says how much to read or write, as `Memory`_
describes. An address without a class is a byte. A list is written one number
after the other.

.. code-block:: text

  peek $FFF0                 # reads IRQ, and ends the interrupt
  poke $FFE1 'A'             # sends an A to the console
  poke XRAM+$C006 0          # ends a note of a PSG at $C000 in XRAM

In XRAM, a ``poke`` to a sound generator takes effect too. Nothing else in the
language triggers a register. ``val($FFF0, uint8)`` shows what is in IRQ and
leaves it there.

load, start, and stop
^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

  load "<rom>"
  start
  stop

``stop`` stops the program. If a :ref:`launcher <api-launcher>` started it, the
launcher runs again. ``start`` starts a stopped program from its beginning,
with memory as the program left it, and does nothing while the program runs.
``load`` loads a ROM and starts it. The program must be stopped before
``load``, and afterward the symbols are those of the new ROM.

.. code-block:: text

  stop
  load "adventure.rp6502"

state
^^^^^

.. code-block:: text

  state save "<file>"
  state load "<file>"

``state save`` saves the whole machine to a file, and ``state load`` puts it
back, so a test of the second level doesn't have to play the first one. The
program goes on from where it was when the state was saved. Load a state only
with the ROM that it is from, because a script keeps the names of the ROM that
was loaded last. A state can't be saved while the program has a file open for
writing.

.. code-block:: text

  state save "level2.state"
  state load "level2.state"

screenshot
^^^^^^^^^^

.. code-block:: text

  screenshot "<file>"

``screenshot`` saves the canvas as a PNG file. To check a picture without a
file, use ``crc(screenshot)``, as `crc`_ describes.

.. code-block:: text

  screenshot "title.png"

wav
^^^

.. code-block:: text

  wav "<file>" <frames>

``wav`` runs the program for a number of frames and saves the sound of those
frames as a WAV file, 16-bit stereo at 48 kHz. With ``--mute``, the file is
silent.

.. code-block:: text

  wav "jump.wav" 60

.. _emu-profile:

profile
^^^^^^^

.. code-block:: text

  profile start
  profile stop "<file>"

``profile`` finds the part of a program that takes the most time. It counts the
instructions that the 6502 runs between ``start`` and ``stop``, and saves the
counts in a file, as a list of Python. It has a ``dict`` for each instruction
that ran:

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
     - How many times it branched, or ``None`` for an instruction that is not
       a branch.
   * - ``function``
     - The function or routine that it is in, or ``None`` for the routine in the
       RIA where a program waits for an API call.
   * - ``line``
     - Its source file and line, or ``None``.
   * - ``overlay``
     - Its overlay, or ``None``.

This test in Python prints the ten instructions that took the most time:

.. code-block:: python

  import ast
  import rp6502

  with rp6502.Emu() as emu:
      emu("""
          run to main
          profile start
          run 60
          profile stop "profile.txt"
      """)

  with open("profile.txt") as file:
      profile = ast.literal_eval(file.read())
  profile.sort(key=lambda entry: entry["cycles"], reverse=True)
  for entry in profile[:10]:
      print(entry["cycles"], entry["function"], entry["line"])

pause and continue
^^^^^^^^^^^^^^^^^^

.. code-block:: text

  pause
  continue

``pause`` and ``continue`` do what the buttons of VS Code do. Only the Debug
Console has these two commands.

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
     - A name in the program, which is an address.
   * - ``val(lives)``
     - The value of a variable.
   * - ``val(<address>, <class>)``
     - What is in memory at any address.
   * - ``XRAM+<number>``
     - An address in XRAM.
   * - ``stdout``, ``stderr``, ``console``
     - What the program printed.
   * - ``clipboard``
     - The text on the clipboard.
   * - ``status``
     - The registers of the 6502, the exit code, and more.
   * - ``keyboard``
     - The keys that are down.
   * - ``gamepad[0]``
     - A gamepad, from ``gamepad[0]`` to ``gamepad[3]``.
   * - ``mouse``
     - The mouse.
   * - ``tablet``
     - The pointer and touch.
   * - ``crc(<value>)``
     - The CRC-32 of a value.
   * - ``len(<value>)``, ``hex(<number>)``
     - The number of elements, and a number as hexadecimal text.
   * - ``sizeof(<name>)``
     - How many bytes something has.

The `operators <Operators_>`_ are those of Python, as in ``val(lives) * 2 + 1``
and ``"error" in stdout``. ``=`` changes memory, a register, or a device, and
so do ``+=``, ``-=``, ``*=``, ``//=``, ``%=``, ``&=``, ``|=``, ``^=``, ``<<=``,
and ``>>=``.

.. _emu-symbols:

Symbols
^^^^^^^

A script can use the symbols of the program: its variables, functions, and
labels, and the numbers that its ``#define`` lines or its assembly source give
a name. It can't use the local labels of assembly, such as ``@loop``. The
emulator reads them from the ELF file beside the ROM, such as ``hello.elf`` for
``hello.rp6502``. A project made with the :doc:`sdk` writes that file with
every build, and so does :doc:`rp6asm`.

The name of a variable, a function, or a label is a **symbol**. A symbol is an
address that knows what is there. A **value** is what is there, such as a
number, and ``val()`` gets it. So ``lives == 3`` asks whether the variable is
at address 3, and ``val(lives) == 3`` asks whether it holds a 3. The name of a
constant is its number.

A name alone on a line shows what is known about it, the way Python shows an
object. This is a number, an array of two structures, something in XRAM, and a
routine:

.. code-block:: text

  lives
  Symbol(name="lives", address=0x0002, value=uint8(3))
  enemies
  Symbol(name="enemies", address=0x0010, value=Enemy([(160, 20, 16), (40, 0, 8)]))
  tiles
  Symbol(name="tiles", address=XRAM+0x0200, value=uint8([7, 7, 0, 1]))
  draw
  Symbol(name="draw", address=0x0300)

``uint8`` and ``Enemy`` are **classes**. The class of a variable says how many
bytes it has and how to read them. :ref:`Numbers <rp6asm-types>` on the RP6ASM
page describes those for numbers, from ``int8`` and ``uint8`` to ``int64`` and
``uint64``. They are the same for a program in C, where ``unsigned char
lives;`` has the class ``uint8``, and a ``struct`` is a class with its own
name.

A field of a structure and an element of an array are symbols too, so what
takes a name takes them:

.. code-block:: text

  val(boss)                 # a structure: (160, 20, 16)
  val(boss.x)               # a field: 160
  val(scores)               # an array: [1000, 500, 250]
  val(scores[0])            # its first element
  val(scores[-1])           # its last one
  val(enemies[1].y) = 5     # a field of the second enemy
  len(scores)               # the number of elements
  sizeof(scores)            # the number of bytes

With the name of a structure, ``Enemy.x`` is how many bytes ``x`` is from the
start of an ``Enemy``, and ``sizeof(Enemy)`` is the size of one.

``score+1`` is the address after ``score``. It has no class, because nothing
says what is there. The variables of a cc65 program have none either, only a
size, which a name alone shows as ``size=1``. Without a class, give ``val()``
one, as `Memory`_ describes.

The segments, the regions, and the overlays of an RP6ASM program are symbols as
well. A label in one can have its name in front, as in ``castle.doors``:

.. code-block:: text

  castle
  Segment(name="castle", address=0x4000, size=35)
  castle.doors
  Symbol(name="castle.doors", address=0x4010, value=uint8(1), overlay="castle")

While the overlay is not loaded, its variables show their class in place of a
value, as in ``type=uint8``, and ``loaded=False``.

A variable of yours can have the name of a part of the machine, such as
``mouse``. ``mouse.left = 1`` is then still the mouse. In the parentheses of
``val()``, ``sizeof()``, and ``len()``, ``mouse`` is your variable. `Lines`_
shows what to write for a name that is also a command.

When two C files have a ``static`` variable or a ``#define`` of the same name,
a line that uses it fails, and the message lists the files. Give one of them
another name.

A cc65 program has no names for the members of a struct. A compiler that
optimizes can leave a variable out, or keep it in another form, and then a
line that uses the variable fails with a message that says so.

Memory
^^^^^^

``val()`` reads and changes memory. The class of a symbol says what is there.
For any other address, or to read the same bytes in another way, write the
class after the address:

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Expression
     - What it is
   * - ``val($0200, uint8)``
     - The byte at $0200.
   * - ``val(speed, int16)``
     - A signed 16-bit number, at the address of ``speed``.
   * - ``val(table, uint16 * 8)``
     - A list of 8 numbers.
   * - ``val($0300, Enemy)``
     - The values of a structure, as a tuple, which is a list that can't
       change: ``(160, 20, 16)``.
   * - ``val(XRAM+$C400, uint8 * 32)``
     - A list of 32 bytes in XRAM.
   * - ``val($0200, uint8) = 99``,
       ``val($0200, uint8) -= 1``
     - Changes the number.
   * - ``val(board, uint8 * 3) = [1, 2, 0]``
     - Changes three numbers, from the address of ``board`` up.
   * - ``val(boss) = (160, 20, 16)``
     - Changes all the fields of a structure.

The class says how to read memory and converts nothing: ``val(lives, uint32)``
of a variable of one byte reads the three bytes after it too. When a value
doesn't fit, or a list has another length than the array, the line fails and
changes nothing.

A name needs nothing in front, whether it is in RAM, in XRAM, or in an
:ref:`overlay <rp6asm-overlays>`. What is in an overlay is an error while the
overlay is not loaded. A number is an address in the memory of the 6502, and
``XRAM+<number>`` is that address in XRAM. For an address in an overlay, count
from a name of the overlay, as in ``val(castle+2, uint8)``. An assignment
changes memory and triggers no register, so it does not change a sound that is
playing. `peek and poke`_ read and write the way the 6502 does.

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
       typed, and the messages of the system. Text gets here a little after
       ``stdout``, as the machine sends it.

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

A stream keeps the text that nothing has used. When that gets larger than 64
KB, all but the last 4 KB is thrown away.

Text is Unicode, so ``expect "café"`` finds the word in any code page that has
an é.

clipboard
^^^^^^^^^

``clipboard`` is the text on the clipboard of the VGA terminal, where
Ctrl-Shift-C copies and Ctrl-Shift-V pastes. This pastes a line into BASIC:

.. code-block:: text

  clipboard = "PRINT 6*7"
  input v+ctrl+shift enter
  wait "42"

A script in a file or from a program has a clipboard of its own, so the
clipboard of the computer does not change. In the Debug Console, an assignment
also puts the text on the clipboard of the computer.

status
^^^^^^

``status`` is the state of the machine: the registers of the 6502, whether the
program runs, and its exit code. ``status`` alone shows all the fields, and
``status.pc`` shows one.

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Field
     - Value
   * - ``pc``, ``a``, ``x``, ``y``, ``sp``, ``p``
     - The registers of the 6502. An assignment sets one, as in
       ``status.a = 5``.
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

  wait status.exit is not None
  expect status.exit == 0

``memseed`` is there because RAM and XRAM hold unknown values until a program
writes them. To find a program that reads memory too early, the emulator fills
both from a new seed on every run. To repeat a failed run, give the emulator
``--memseed`` and ``--seed`` with the numbers that the failure printed. The
clock and the files on ``SAVE:`` are not repeated.

keyboard
^^^^^^^^

``keyboard`` has the keys that are down, for a program that reads the
:ref:`keyboard <ria-keyboard>` to find which keys are held. To type text, use
`input`_.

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
       ``{"space": True, "num": True}``.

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

gamepad
^^^^^^^

``gamepad[0]`` to ``gamepad[3]`` are the four :ref:`gamepads <ria-gamepads>`.
Connect a gamepad before you set anything else. Set ``sticks`` for a gamepad
with analog sticks.

.. code-block:: text

  gamepad[0].connected = 1
  gamepad[0].sticks = 1
  gamepad[0].start = 1
  run 2
  gamepad[0].start = 0
  gamepad[0].lx = -128          # the left stick, all the way left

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

``gamepad[0]`` alone shows only the fields that are not 0, ``False``, or empty,
and so do ``keyboard``, ``mouse``, and ``tablet``.

mouse
^^^^^

``mouse`` moves the :ref:`mouse <ria-mouse>` and presses its buttons. A mouse
reports how far it moved, so a script adds to ``x`` and ``y``.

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

``tablet`` moves the :ref:`tablet <ria-tablet>`, a pointer that has a place on
the canvas, and touches the screen.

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
     - ``True`` while there is a pointer and no finger. 0 takes the pointer away.
   * - ``touch``
     - A list of up to eight fingers, each ``[x, y]``. ``[]`` lifts them.

An assignment to ``x``, to ``y``, or to a button makes a pointer appear, as a
mouse or a pen does. The first finger of ``touch`` moves the pointer to its
place and holds down ``left``. The mouse moves the pointer of the tablet too,
as it does on a desktop.

crc
^^^

``crc(<value>)`` is the CRC-32 of a value, a number that changes when
anything in the value does. The value is a string, memory such as
``val(level, uint8 * 256)``, or a list of bytes. ``crc(screenshot)`` is the
CRC-32 of the canvas, so a test can check a picture without a file. Show the
number once when the picture is right, then check for that number:

.. code-block:: text

  crc(screenshot)
  expect crc(screenshot) == 4095608525
  crc(val(XRAM, uint8 * 4096))

Operators
^^^^^^^^^

Expressions are a part of Python, for whole numbers, text, lists, tuples,
``True``, ``False``, and ``None``. Numbers can also be written as in assembly,
and ``<`` and ``>`` take the bytes of an address. All else gives the same
result as in Python, and this is all of it. The operators at the top of the
table come first. All the comparisons, from ``==`` to ``is not None``, are on
one level:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Operator
     - What it does
   * - ``val(scores)[1]``, ``stdout[-20:]``
     - One of a list or a text, or a part of it. The first is 0, and negative
       numbers count from the end: -1 is the last.
   * - ``2 ** 3``
     - Raises to a power: 8.
   * - ``-x``, ``~x``
     - The negative of a number, and the number with every bit inverted.
   * - ``<x``, ``>x``
     - The low byte and the high byte of a number or an address. ``<score+1``
       is ``(<score)+1``.
   * - ``*``, ``//``, ``%``
     - Multiplies, divides, and gives the remainder, of numbers. ``//`` rounds down, so
       ``7 // 2`` is 3, and ``-7 // 2`` is -4.
   * - ``+``, ``-``
     - Adds and subtracts numbers.
   * - ``<<``, ``>>``
     - Moves the bits to the left or to the right.
   * - ``&``
     - The bits that are 1 in both numbers.
   * - ``^``
     - The bits that are 1 in only one of them.
   * - ``|``
     - The bits that are 1 in either.
   * - ``==``, ``!=``, ``<``, ``<=``, ``>``, ``>=``
     - Compares numbers. ``1 < x < 5`` is true when ``x`` is between the two.
       ``==`` and ``!=`` compare text, lists, and tuples too.
   * - ``in``, ``not in``
     - Looks for a text in a text, or for a value in a list, as in
       ``3 in [1, 3]``.
   * - ``is None``, ``is not None``
     - Whether there is no value, as in ``status.exit is None``.
   * - ``not``
     - True for what is false.
   * - ``and``
     - True when both are true. The result is the last value that was looked
       at, as in Python, so ``1 and 2`` is 2.
   * - ``or``
     - True when at least one is true. ``0 or 3`` is 3.

Parentheses change the order, as in ``(1 + 2) * 3``.

Values are written this way:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Written as
     - What it is
   * - ``255``, ``$FF``, ``0xFF``
     - The same number, decimal and hexadecimal.
   * - ``%1010``, ``0b1010``
     - The same number in binary.
   * - ``0o17``
     - An octal number.
   * - ``'A'``
     - The number of a character, 65, as in an assembler.
   * - ``"Ready\n"``
     - Text, always in double quotes. ``\n`` is a new line, ``\"`` a quote,
       ``\\`` a backslash, and ``\x1B`` the character with that number.
   * - ``[1, 2, 3]``
     - A list.
   * - ``(1, 2, 3)``
     - A tuple, such as the values of a structure.
   * - ``True``, ``False``, ``None``
     - Yes, no, and no value.

``len()`` is the number of elements of a list or an array, or of characters in
a text. ``hex(255)`` is the text ``"0xff"``.

If you know Python: numbers are whole numbers of up to 64 bits, signed or
unsigned, and there are no others. ``/`` is an error, because it makes a
fraction. So is a result that doesn't fit in 64 bits.

If you know C: ``&``, ``^``, and ``|`` come before the comparisons, so ``x & 1
== 0`` means ``(x & 1) == 0``. The words ``and``, ``or``, and ``not`` take the
place of ``&&``, ``||``, and ``!``. There are no variables. A test that needs
them is written in Python, as `Scripts from a Program`_ shows.

Scripts in a File
-----------------

``--script`` and a file runs the lines of the file, without a window:

.. code-block:: text

  rp6502-emu --script tests/start.txt game.rp6502

The value of each expression is printed on a line of stdout. After the last
line, the emulator exits with code 0. The first line that fails ends the
script, and the exit code is 1. The reason and the status of the machine are
on stderr. After them, what the program wrote and the script did not use is on
stdout. What the program writes to its own ``stderr`` goes to stderr as it
runs.

.. code-block:: text

  tests/start.txt:6: expected val(lives) == 3, got 2 == 3
  PC=$034A A=$03 X=$02 Y=$01 SP=$F9 P=$07 OP=$18 BUSY=$00 RESB=1 SEED=3086780169 MEMSEED=1727826350 ROM=FS:/home/user/game/build/game.rp6502

The status line has the fields of `status`_. ``RESB`` is ``running``: 1 while
the 6502 runs, and 0 once the program has stopped. ``EXIT`` is there once the
program has exited.

:ref:`Testing <sdk-testing>` on the SDK page shows how to run the scripts of a
project as its tests. An :doc:`rp6asm` program can have :ref:`its tests
<rp6asm-testing>` at the end of its own source.

Scripts from a Program
----------------------

With ``--script -``, the emulator reads the lines from stdin, so a program in
any language can drive it. Every line gets one line of answer on stdout once it
has finished: ``ok`` and the value, or ``fail`` and the reason, both the way
Python writes them. A line without a value answers ``ok None``, and a name
alone answers with its number. After a failure, the script goes on:

.. code-block:: text

  wait "Press Enter"         -> ok None
  val(lives)                 -> ok 3
  expect val(lives) == 2     -> fail "expected val(lives) == 2, got 3 == 2"
  stdout                     -> ok "\n"

Comments and empty lines get no answer. The end of stdin ends the emulator.

A test in Python does not need to do this itself. ``rp6502.Emu`` of
``tools/rp6502.py`` starts the emulator, ``emu()`` sends lines and returns the
value of the last one, and a line that fails raises ``ScriptError``:

.. code-block:: python

  import rp6502

  with rp6502.Emu() as emu:
      emu('wait "Level 1"')
      lives = emu("val(lives)")
      emu(f"val(lives) = {lives + 1}")

:ref:`Testing <sdk-testing>` on the SDK page describes ``rp6502.Emu``, and how
a project runs such a test. To run it by hand, put the path of the emulator in
the environment variable ``RP6502_EMU`` and give the test a ROM.
``tools/rp6502.py`` must be where Python finds it:

.. code-block:: text

  export RP6502_EMU=build/rp6asm/hello/rp6502-emu
  PYTHONPATH=tools python3 tests/start.py build/rp6asm/hello/hello.rp6502
