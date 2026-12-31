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
     - Print the options and the lines of a script, then exit.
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

In the Debug Console, type the lines of a `script <Scripting_>`_. They work
while the program runs, so you can change a game as you play it:

.. code-block:: text

  lives                     # its address, type, and value
  uint8(lives) = 99
  screenshot "level2.png"

``help`` is an introduction, ``help commands`` lists the commands, and
``help run`` explains one of them.

``pause`` pauses the program, and ``continue`` resumes it. The commands that run
the program to a certain point, which are ``run``, ``run to``, ``wait``,
``call``, and ``wav``, pause it there, so you can look at the registers and the
variables. After ``input``, a program that was running goes on.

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
memory. The map has a row for each region, and the row ``(anonymous)`` has the
segments that are in no region. In a region of overlays, the overlay that is
loaded is bright. The Options menu sets window and UI scale and the theme, and
it shows the loaded ROM's own help.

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
categories, so VS Code shows ``stderr`` in red. A line appears there once it is
complete, without its escape sequences.


.. _emu-scripting:

Scripting
=========

.. note::

   Scripting is beta and may change.

A script drives a program with no one at the keyboard, and checks what the
program does. This one tests a game, as a script and as a Python program that
sends the lines of a script:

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

A line of a script is one of these:

- A command, such as ``wait "Level 1"``.
- An assignment, such as ``uint8(lives) = 1``.
- An expression, such as ``uint8(lives) + 1``. The script prints its value
  as JSON, and ``emu()`` returns it.

Values are written as in Python, and ``#`` starts a comment. `Symbols and
expressions`_ has the details.

A script runs headless. Between two lines, no time passes for the program. The
commands that run it count in frames, 60 to a second, so ``run 600`` is ten
seconds for the program, however fast the computer is.

Checks and time
---------------

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Line
     - What it does
   * - ``expect uint8(lives) == 3``
     - Fails unless the expression is true.
   * - ``wait uint8(lives) < 3``,
       ``wait uint8(lives) < 3 within 60``
     - Runs the program until the expression is true. It is checked at once,
       and then after every frame.
   * - ``run 60``
     - Runs the program for 60 frames, which is one second.

``within`` is the most frames that ``wait``, ``run to``, ``call``, or ``input``
may take. Without it, that is 600 frames, or ten seconds. A command that takes
longer fails.

As in Python, ``False``, ``None``, 0, and an empty string or list count as
false, and all other values as true.

Console
-------

.. code-block:: text

  wait "Would you like instructions?"
  input "no\r"
  wait "end of a road"
  input "take lamp" enter
  wait "I see no lamp here"

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Line
     - What it does
   * - ``wait "Ready"``,
       ``expect "Ready"``
     - Looks for the text in ``stdout``. It is short for ``"Ready" in stdout``.
   * - ``expect "Error" not in stderr``
     - Fails if the text is there.
   * - ``stdout``, ``stderr``
     - What the program wrote to that stream.
   * - ``console``
     - Everything the console outputs: ``stdout`` and ``stderr``, with a
       carriage return before each newline, the line editor's echo of what is
       typed, and the messages of the system.
   * - ``stdout = ""``
     - Throws away what the program wrote so far.
   * - ``input "RUN\r"``
     - Types the text. ``\r`` is Enter.
   * - ``input up enter``,
       ``input c+ctrl``
     - Sends what a terminal sends for the keys, with ``+ctrl``, ``+shift``,
       ``+alt``, or ``+cmd``, the Cmd key of a Mac. See `Key names`_.
   * - ``input eof``
     - Ends stdin once the program has read everything typed. Then a read
       returns 0 bytes.

Text is used up as a script finds it. When ``wait`` or ``expect`` finds a text
with ``in``, everything up to the end of that text is gone, and the next line
sees only what came after it. ``stdout`` alone on a line prints all of it and
uses it up, and so do ``stderr`` and ``console``. The three are used up
separately. When 64 KB of a stream is unused, only the last 4 KB is kept.

Text is Unicode, so ``expect "café"`` finds the word in any code page that has
an é.

Memory
------

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Line
     - What it does
   * - ``uint8(lives)``
     - The number at the address of ``lives``.
   * - ``uint16(scores, 8)``
     - A list of 8 numbers.
   * - ``xram.uint8(XRAM_PSG, 32)``
     - A list of 32 bytes in XRAM.
   * - ``castle.uint8($4000)``
     - A number in the :ref:`overlay <rp6asm-overlays>` named ``castle``.
       ``uint8(door)`` is enough for a name in the overlay. It is an error
       while the overlay is not loaded.
   * - ``uint8(lives) = 99``,
       ``uint8(lives) -= 1``
     - Changes the number.
   * - ``uint8(board) = [1, 2, 0]``
     - Changes the first three numbers of ``board``.
   * - ``peek uint8($FFE2)``
     - Reads as the 6502 does.
   * - ``poke uint8($FFE1) 'A'``
     - Writes as the 6502 does. In XRAM, it writes as RW0 and RW1 do.

The types are ``uint8``, ``uint16``, ``uint24``, and so on to ``uint64``, and
``int8`` to ``int64`` for numbers that can be negative. The name says how many
bits a number has. The low byte comes first.

The name of a variable by itself is its address, so ``lives == 3`` asks whether
the variable is at address 3. An address counts bytes, so ``scores[3]`` of a
``uint16_t`` array is ``uint16(scores + 3 * 2)``.

Only ``peek`` and ``poke`` trigger the actions of a register: ``peek
uint8($FFE2)`` takes the byte from RX, and ``poke uint8($FFE1) 'A'`` sends an
``A`` to stdout. The PSG and the OPL2 work the same way:
``poke xram.uint8(XRAM_PSG + 6) 0`` ends a note, and an assignment does not.

Keyboard
--------

``input`` types for a program that reads the console. A program that reads the
:ref:`keyboard <ria-keyboard>` needs to find a key held down:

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
   * - ``keyboard["1"]``,
       ``keyboard[0x2C]``
     - A digit key, and a key by its keycode.
   * - ``keyboard.caps = 1``
     - Turns the lock on. The locks are ``num``, ``caps``, and ``scroll``, and
       they start off.
   * - ``keyboard``
     - All keys that are down and all locks that are on, such as
       ``{"space": true, "num": true}``.

A key stays down until the script releases it. The program reads the key only
while it runs, so put a ``run`` or a ``wait`` in between.

.. _emu-key-names:

Key names
^^^^^^^^^

``input`` and ``keyboard`` take the same names. Letters are ``a`` to ``z``,
digits are ``0`` to ``9``, function keys are ``f1`` to ``f12``, and keypad
digits are ``kp0`` to ``kp9``. The rest are:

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

Keycodes are the usage codes of the USB HID specification, from 4 to 255.

``input`` sends the characters of a US keyboard, whatever layout the machine is
set to, and follows the locks: with ``keyboard.num = 1``, ``input kp8`` is an
8, and otherwise it is the up arrow. ``+alt`` puts ESC in front, and ``+ctrl``
sends the control byte, so ``input leftbracket+ctrl`` is an ESC. A key that
sends nothing, such as ``capslock`` or ``lshift``, is an error in ``input``.
:doc:`term` lists what every key sends.

Gamepads, mouse, and tablet
---------------------------

.. code-block:: text

  pad[0].connected = 1
  pad[0].start = 1
  run 2
  pad[0].start = 0
  pad[0].lx = -128          # the left stick, all the way left

  mouse.x += 10             # move right by 10
  mouse.left = 1

  tablet.x = 160
  tablet.y = 120
  tablet.touch = [[10, 20], [30, 40]]

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Device
     - Fields
   * - ``pad[0]`` to ``pad[3]``
     - ``connected``, and ``type``, which is ``"western"``, ``"eastern"``,
       ``"playstation"``, or ``None``, and ``sticks``, which is true for a
       gamepad with analog sticks.

       The buttons ``a b c x y z l1 r1 l2 r2 l3 r3 select start home``, and
       ``up down left right`` of the D-pad.

       The sticks ``lx ly rx ry``, from -128 to 127, and the triggers
       ``lt rt``, from 0 to 255.
   * - ``mouse``
     - ``x y wheel pan`` count how far each has moved since the start. The
       buttons are ``left right middle back forward``.
   * - ``tablet``
     - ``x y`` is a place on the canvas. ``wheel pan`` and the buttons are
       those of the mouse. ``hover`` is true while there is a pointer, and
       ``touch`` is a list of up to eight fingers, each ``[x, y]``.

A gamepad must be connected first. ``pad[0].connected = 1`` connects one with
nothing pressed. A name alone, such as ``pad[0]``, shows only the fields that
are not 0, false, or empty.

``tablet.x``, ``tablet.y``, or a button puts the pointer of a mouse or a pen
there, and ``tablet.hover = 0`` takes it away. ``tablet.touch = []`` lifts the
fingers. The mouse moves the pointer of the tablet, as it does on a desktop.

Clipboard, picture, and sound
-----------------------------

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Line
     - What it does
   * - ``clipboard``,
       ``clipboard = "LIST"``
     - The clipboard of the script. The computer's own does not change.
   * - ``screenshot "title.png"``
     - Writes the canvas to a file.
   * - ``crc(screenshot)``,
       ``expect crc(screenshot) == 4095608525``
     - The CRC-32 of the canvas, a number that changes when any pixel does. Print
       it once when the picture is right, then check for that number.
   * - ``wav "beep.wav" 60``
     - Runs 60 frames and writes their sound, 16-bit stereo at 48 kHz. With
       ``--mute``, the file is silent.

A test in Python can look into the files. This one reads the picture with
`Pillow <https://pillow.readthedocs.io>`__, which is not part of Python, and
the sound with ``wave``, which is:

.. code-block:: python

  import array
  import wave
  import rp6502
  from PIL import Image

  with rp6502.Emu() as emu:
      emu("""
          run 30
          screenshot "title.png"
          wav "beep.wav" 60
      """)

  with Image.open("title.png") as picture:
      print(picture.size, picture.getpixel((0, 0)))

  with wave.open("beep.wav") as sound:
      samples = array.array("h", sound.readframes(sound.getnframes()))
      print("left", max(samples[0::2]), "right", max(samples[1::2]))

Program
-------

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Line
     - What it does
   * - ``stop``
     - Stops the program. If a :ref:`launcher <api-launcher>` started it, the
       launcher runs again.
   * - ``start``
     - Starts the stopped program from its beginning, with memory as it is.
   * - ``load "game.rp6502"``
     - Loads a program and starts it. The machine must be stopped. The names in
       the script are then those of that program.
   * - ``state save "file"``,
       ``state load "file"``
     - Saves the whole machine, and brings it back. The picture is the old one
       until the next frame. A state can't be saved while the program has a file
       open for writing.
   * - ``status``
     - The fields below. Each is also a value, as in ``status.pc``.

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Field of ``status``
     - Value
   * - ``pc a x y sp p``
     - The registers of the 6502. ``status.a = 5`` sets one.
   * - ``op busy``
     - The registers OP and BUSY of the RIA.
   * - ``running``
     - Whether the 6502 runs.
   * - ``exit``
     - The exit code. It is ``None`` until the program exits, and stays
       ``None`` when ``stop`` ends it.
   * - ``seed``
     - The seed of the random numbers that the program draws.
       ``status.seed = 7`` sets it. To give a program the same numbers from its
       start, do that on the first line of the script.
   * - ``memseed``, ``memfill``
     - The seed of the random fill of RAM and XRAM, or the byte of
       ``--memfill``. The other is ``None``.
   * - ``rom``
     - The path of the ROM.

RAM and XRAM hold unknown values until a program writes them. To find a program
that reads memory too early, the emulator fills both from a new seed on every
run. To repeat a failed run, give the emulator ``--memseed`` and ``--seed``
with the numbers that the failure printed. The clock and the files on ``SAVE:``
are not repeated.

Debugging tools
---------------

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Line
     - What it does
   * - ``lives``
     - A name alone prints everything that is known about it, such as
       ``{"address": 1253, "type": "uint8", "value": 3}``. For a cc65 program,
       that is the address and the size.
   * - ``run to main``
     - Runs until the 6502 gets to the instruction at that address, and stops
       there. It also takes ``within``.
   * - ``call double 21``
     - Calls a routine of the program, as ``jsr`` does, until it returns. Up to
       three numbers after the address go into A, X, and Y. It also takes
       ``within``.
   * - ``profile start``,
       ``profile stop "profile.json"``
     - Counts the instructions that the 6502 runs in between.

After a call, ``status`` has what the routine left in the registers. The
program then goes on with its own registers, from where it stood. This checks
a routine that doubles A:

.. code-block:: text

  run to main
  call double 21
  expect status.a == 42

``run to main`` lets the program set itself up first.

The file of a profile is a JSON list with an entry for each instruction that
ran. This prints the ten instructions that took the most time:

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

``runs`` is how many times the instruction ran, ``cycles`` is what it took in
all, and ``taken`` is how many times it branched. ``address``, ``overlay``,
``function``, and ``line`` say where it is. A value that does not apply is
``None``, such as ``taken`` for an instruction that is not a branch.

Scripts from a file or a program
--------------------------------

With ``--script game.txt``, the first line that fails ends the script, and the
exit code of the emulator is 1. The reason and the status of the machine are on
stderr. After them, what the program wrote and the script did not use is on
stdout.

.. code-block:: text

  game.txt:5: expected uint8(lives) == 2, got 3 == 2
  PC=$034A A=$03 X=$02 Y=$01 SP=$F9 P=$07 OP=$18 BUSY=$00 RESB=1 SEED=3086780169 MEMSEED=1727826350 ROM=FS:/home/user/game/build/game.rp6502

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

.. _emu-symbols:

Symbols and expressions
-----------------------

A script can use the names of the program: its variables, functions, and
labels, which are addresses, and the numbers of its ``#define`` lines or
assembly constants. The emulator reads them from the ELF file beside the ROM,
such as ``hello.elf`` for ``hello.rp6502``. Every build of a project made with
the :doc:`sdk` writes one.

``player.x`` is the address of the member ``x`` of the struct ``player``.
``player_t.x`` is how far ``x`` is from the start of any ``player_t``, and
``player_t.size`` is the size of one. A cc65 program has no names for the
members of a struct. A compiler that optimizes can leave a variable out, or
keep it in another form, and then a line that uses it fails and says so.

``address(name)``, ``define(name)``, ``sizeof(name)``, and ``countof(name)``
each look up one value of a name. :ref:`sdk-sizes-and-paths` describes them,
and what to do when two source files use the same name. The words of the script
language, such as ``mouse``, come before a variable of that name, which is
``address(mouse)``. A function named ``run`` is ``(run)`` at the start of a
line.

Expressions are Python's, for whole numbers, strings, lists, ``True``,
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
- ``crc(value)`` is the CRC-32 of a string or of numbers in memory, as in
  ``crc(xram.uint8(0, 4096))``.
