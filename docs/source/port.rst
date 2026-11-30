============================
PORT
============================

Portability


Introduction
============

Every player should get a great experience from your game, whatever
machine they play it on. The same ROM runs on the :doc:`pico`, the
:doc:`fpga`, the :doc:`emu`, and the :doc:`web`. This page covers what to
plan for so that your game works well on all four: how many sprites fit
on one row of the canvas, how to read gamepads so that any modern one
works, and how files and saves differ between the machines.


.. _port-sprite-limits:

Sprite Limits
=============

In practice, the limits of a game are the 6502 at 8 MHz and the 64 KB of
XRAM, not the sprites. On a 320x240 canvas, the VGA system can usually
draw more sprites than a program can move each frame.

The VGA system draws the canvas one scanline at a time, and it has a fixed
number of clocks to draw the sprites of each scanline. The figures in this
section are for the :doc:`fpga`, where the VGA system is a hardware
renderer built in programmable logic. Its video logic runs at 50.4 MHz,
and the costs in this section are counted in its clocks.

Clocks per Scanline
-------------------

As on the VGA page, a scanline here is one row of pixels of the canvas. A
signal line, one line of the VGA signal, is 800 pixel clocks, of which 640
are visible. The video logic runs at twice the 25.2 MHz pixel clock, so it
has 1,600 clocks in each signal line. A scanline of a 640-wide canvas is
sent as one signal line, so it has 1,600 clocks. A 320-wide canvas is
doubled across and down, so each of its scanlines is sent as two signal
lines and has 3,200 clocks for half as many pixels. Those extra clocks are
the main reason to use a 320-wide canvas for a game.

Sprite Costs
------------

Paletted and custom sprites are the sprites of :ref:`mode 5 <vga-mode-5>`,
and 16-bit and affine sprites are the sprites of :ref:`mode 4
<vga-mode-4>`. To check a scanline, add up these costs and compare the
total with 1,600 clocks at 640 wide or 3,200 at 320 wide:

.. list-table::
   :widths: 40 15 15 15 15
   :header-rows: 1

   * -
     - Paletted
     - Custom
     - 16-bit
     - Affine
   * - Once per scanline
     - 9
     - 9
     - 9
     - 9
   * - Each sprite that could show on the scanline
     - 2
     - 2½
     - 2
     - 5
   * - Each sprite that shows on the scanline
     - 3
     - 3
     - 3
     - 4
   * - Each pixel of a sprite that lands on the scanline
     - ½
     - ½
     - ½
     - 1 to 2
   * - Each palette cache miss (loads two colors)
     - 3
     - 3
     -
     -

For example, one plane is programmed with a sprite array of 10 paletted
8x8 sprites at 1 bit per pixel, and all of them use the same 2-color
palette. 5 of the sprites show on the scanline. The scanline costs:

- 9 clocks once per scanline.
- 20 clocks for the 10 sprites that could show on the scanline, 2 each.
- 15 clocks for the 5 sprites that show on the scanline, 3 each.
- 20 clocks for the 8 pixels of each of those 5 sprites, at half a clock
  a pixel.
- 3 clocks for one palette cache miss. The sprites use only 2 colors, and
  one miss loads both. `Keeping Palettes in the Cache`_ covers palettes
  with more colors.

That is 67 clocks of the 3,200 of a scanline on a 320-wide canvas.

With sprites on more than one plane, each further plane with sprites adds
8 clocks. Skipping a plane without sprites to reach a plane with sprites
adds 2 clocks.

When Sprites Do Not Fit
-----------------------

When the VGA system cannot finish the sprites of a scanline before the
scanline is due:

- On the :doc:`pico`, the scanline shows part blue and part black
  instead of the picture.
- On the :doc:`fpga`, the sprites that do not fit do not show.
- On the :doc:`emu` and the :doc:`web`, every sprite shows, but the
  emulator slows down. It no longer runs at 60 frames a second, and the
  6502 runs slower than real time.

Maximum Sprites
---------------

Working out the clocks of a scanline with sprites of several kinds and
sizes takes some arithmetic. To show when that arithmetic starts to
matter, this table gives the most sprites of one kind and size that fit on
one scanline, with every pixel of every sprite on it. Sprites spread
across different scanlines can number far more. The paletted figures
include 768 clocks of palette cache misses, which load all 512 colors of
the cache. Custom sprites are not in the table. Each one costs half a
clock more than a paletted sprite of the same size.

.. list-table:: Maximum sprites on one scanline
   :widths: 40 30 30
   :header-rows: 1

   * -
     - 320 wide
     - 640 wide
   * - 16-bit, 8x8
     - 354
     - 176
   * - 16-bit, 16x16
     - 245
     - 122
   * - 16-bit, 32x32
     - 151
     - 75
   * - Paletted, 8x8
     - 269
     - 91
   * - Paletted, 16x16
     - 186
     - 63
   * - Paletted, 32x32
     - 115
     - 39
   * - Affine, 8x8
     - 145
     - 72
   * - Affine, 16x16
     - 83
     - 41
   * - Affine, 32x32
     - 45
     - 22

Keeping Palettes in the Cache
-----------------------------

The RP6502-FPGA reads the colors of paletted sprites through a palette
cache of 1 KB, and one cache serves the whole scanline. Paletted sprites
draw fastest when the palettes of every sprite on a scanline fit in the
cache together. Keep the palettes in one structure and check it with
``MODE5_PALETTE_CHECK()``, as :ref:`Mode 5 <vga-mode-5>` on the VGA page
shows.


.. _port-gamepads:

Gamepads
========

The RIA reports every gamepad in the same layout, which :ref:`Gamepads
<ria-gamepads>` on the RIA page describes. The report has a bit for each
of fifteen buttons, in the order that Linux and Android use for a generic
gamepad. Xbox and PlayStation gamepads work too. A modern gamepad that
reports a button in the wrong bit is a defect, and worth reporting. A
controller unlike the gamepads of the major consoles, such as one built
for emulation, is unlikely to get support.

The report has C and Z because the Linux names were chosen around 2000,
when six-button gamepads were still common. Most gamepads today have four
face buttons and report nothing in the C and Z bits, or report other
buttons there, such as rear paddles.

The four face buttons are labeled differently on different gamepads:
XY/AB, YX/BA, or Square/Triangle/Cross/Circle. A game that shows the name
of a button, or uses the face buttons by their position, such as for
directions, needs to know which layout the gamepad has. The type bits of
DPAD give the layout when the RIA recognizes the gamepad, such as an Xbox,
Nintendo, or PlayStation pad, and type 0, unknown, when it does not. A
game that depends on the layout needs to handle type 0, such as with a
setting where the player picks the kind of gamepad.

Home is the Guide button on an Xbox gamepad and the PS button on a
PlayStation one. A game should not use Home, because the host operating
system often uses it for itself. Windows opens its Game Bar, and Steam
opens Big Picture. In RetroArch and on the Pocket, the Home bit is never
set.

A game that uses one stick and one or two buttons works with nearly every
gamepad when it merges the d-pad with the left stick and gives each
action more than one face button. The low four bits of DPAD and of STICKS
are up, down, left, and right in the same order, so a bitwise OR merges
them, and the ``GAMEPAD_DPAD_`` names test the result. A and X are side
by side on every layout, and so are B and Y, so a game can map both A and
X to jump and both B and Y to fire. This code reads player 1, with the
names from the code block of :ref:`Gamepads <ria-gamepads>` in your
``xram.h``:

.. code-block:: C

  gamepad_player_t p1;
  unsigned char dirs;

  xreg_ria_gamepad(XRAM_GAMEPAD);

  xram0_read(&p1, XRAM_GAMEPAD, sizeof(p1));
  dirs = p1.dpad | p1.sticks;
  if (dirs & GAMEPAD_DPAD_LEFT)
      move_left();
  if (dirs & GAMEPAD_DPAD_RIGHT)
      move_right();
  if (p1.btn0 & (GAMEPAD_BTN0_A | GAMEPAD_BTN0_X))
      jump();
  if (p1.btn0 & (GAMEPAD_BTN0_B | GAMEPAD_BTN0_Y))
      fire();

The report has digital bits for every stick and trigger as well as their
analog values. A game that reads only the digital bits works with every
gamepad, including those without analog sticks or triggers.


.. _port-save:

Saves
=====

``SAVE:`` is a drive that holds the saves of the running ROM, such as its
high scores and saved games. Each ROM has its own. It is there on every
machine, so a program that keeps its saves on ``SAVE:`` finds them again
wherever the player runs it, whatever the working directory is.

``SAVE:`` is a FAT drive that holds 64 MB, and every call that works on a
USB drive works on it too. A save name is any FAT name, and a program may
keep its saves in directories of its own. `Names`_ and `Files and
Directories`_ give the rules that a FAT drive follows. The machine keeps
each ROM's ``SAVE:`` in one file, its ``.sav``, as `Save Files`_
describes.

These practices give a save the best chance of surviving a write error, a
removed drive, or a power failure:

- Write the save under a new name, store it with ``syncfs()``, close it,
  and rename it over the old one. At start, when the old name is
  missing, load the new one.
- Check what every call returns. When one fails, tell the player that the
  game was not saved.

This code saves and loads a game that way, in ``SAVE:game``:

.. code-block:: C

   #include <fcntl.h>
   #include <stdio.h>
   #include <unistd.h>

   struct
   {
       unsigned char level;
       unsigned score;
   } game;

   /* Returns 0 when the game was saved. */
   int game_save(void)
   {
       int fd = open("SAVE:game.new", O_WRONLY | O_CREAT | O_TRUNC);
       if (fd < 0)
           return -1;
       if (write(fd, &game, sizeof game) != sizeof game || syncfs(fd) < 0)
       {
           close(fd);
           return -1;
       }
       if (close(fd) < 0)
           return -1;
       return rename("SAVE:game.new", "SAVE:game");
   }

   /* Returns 0 when a saved game was loaded. */
   int game_load(void)
   {
       int n, fd = open("SAVE:game", O_RDONLY);
       if (fd < 0)
           fd = open("SAVE:game.new", O_RDONLY);
       if (fd < 0)
           return -1;
       n = read(fd, &game, sizeof game);
       close(fd);
       return n == sizeof game ? 0 : -1;
   }

A program calls ``game_save()`` and, when it returns -1, tells the player
that the game was not saved.

.. _port-drive-removed:

When a Save Fails
-----------------

Once a ROM has started, a call on ``SAVE:`` that fails returns its errno
to the program. A write fails with ENOSPC when ``SAVE:`` is full. When
the ``.sav`` itself cannot be written or made, such as on a full card or
disk, or in a directory that cannot be written, the call fails with EIO.
Where a machine has nowhere to keep the ``.sav``, as `Save Files`_ lists,
``SAVE:`` starts empty and every write to it fails with EACCES.

.. _port-sav:

Save Files
----------

Each ROM's ``SAVE:`` is kept in one file, the ``.sav`` of the ROM. It is
named after the ROM, with ``.sav`` in place of ``.rp6502``, so
``hopper.rp6502`` keeps its saves in ``hopper.sav``. A ROM with any other
name gets ``.sav`` added to it. The file is made when the program first
writes to ``SAVE:``, and it grows as the game saves more.

The ``.sav`` holds every save of the game, so it is the file to look
after. Copy it to back up the saves or to take them to another machine,
and delete it to start the game over. Where the ``.sav`` is beside the
ROM, move or rename it with the ROM, or the ROM starts without its saves.

A machine keeps the ``.sav`` of a ROM:

- On an :doc:`pico`, beside the ROM on the USB drive. An installed ROM
  keeps its ``.sav`` in the current directory when it starts, which is the
  root of ``MSC0:`` at power-on. With no USB drive, an installed ROM keeps
  no saves.
- On the Pocket, in ``Saves/rp6502/common/`` on the card.
- On the MiSTer, in ``saves/RP6502/`` on the SD card.
- On the :doc:`emu`, beside the ROM.
- In RetroArch, in its save directory, or beside the content when that
  setting is empty.
- On an :doc:`web`, in the browser database that the ``db`` setting
  names, as :ref:`Saves <web-saves>` on the RP6502-WEB page describes.
  Without ``db``, the game keeps no saves.

A machine refuses to start a ROM whose ``.sav`` it cannot use, and the
console says why:

- ``?Save file in use by another emulator``: another :doc:`emu` has the
  ``.sav`` open.
- ``?Save file read-only``: the ``.sav`` cannot be written. Where
  ``SAVE:`` is the only drive, as `Drives`_ lists, it is also the message
  for a directory that the ``.sav`` cannot be made in.
- ``?Save file invalid``: the ``.sav`` is empty or is not a FAT volume.
- ``?Save file unreadable``: the ``.sav`` cannot be opened for another
  reason.

RetroArch then fails to load the content, and its log gives the message.
A web player shows it on the page. To start the ROM, fix the cause or
delete the ``.sav``.

.. _port-open-sav:

Opening a .sav
~~~~~~~~~~~~~~

A ``.sav`` can be opened on a computer to read, copy, or change the saves
of a game. It is the image of one 64 MB FAT16 volume that starts at the
first byte of the file, as on a floppy disk. The ``.sav`` ends after the
last part of the volume in use, so most tools see a volume that ends
early. Close the emulator or RetroArch first, since a running ROM holds
its ``.sav``.

- `mtools <https://www.gnu.org/software/mtools/>`__ reads and writes a
  ``.sav`` as it is. ``mdir -i hopper.sav ::`` lists the saves, and
  ``mcopy -i hopper.sav ::/GAME .`` copies the saved game out. The
  ``.sav`` grows to hold what is copied in.
- `7-Zip <https://www.7-zip.org/>`__ lists and extracts its files, and
  reports the short file as an unexpected end of archive. 7-Zip only
  reads a FAT image.
- Tools that want the whole volume, such as ``fsck.vfat`` or a loop
  mount, take it once it is padded with zeros to its full size. The
  padded ``.sav`` still works, so padding it is safe:

  .. code-block:: sh

     python3 -c "import os,sys;os.truncate(sys.argv[1],64<<20)" hopper.sav

  Afterwards, this cuts the zeros at the end off again, so the ``.sav``
  returns to its usual size. It only removes zeros, so it never changes
  the volume, and it does not recover the space of files a tool deleted:

  .. code-block:: sh

     python3 -c "import os,sys;p=sys.argv[1];d=open(p,'rb').read();os.truncate(p,-(-len(d.rstrip(b'\0'))//512)*512)" hopper.sav

On an :doc:`web`, the ``.sav`` is in the browser, and :ref:`Saves
<web-saves>` on the RP6502-WEB page shows how to download and upload it.

.. _port-filesystems:

Filesystems
===========

Games keep their data as assets on ``ROM:``, as :ref:`Adding Assets
<sdk-assets>` shows, and their saves on ``SAVE:``, as `Saves`_ describes.
The rest of this section is for programs that work with the user's own
files, such as editors, compilers, and shells. On every machine, a name
follows the rules of FAT, the filesystem of USB drives and memory cards,
but the machines keep the user's files in different places and differ in
a few details.

Drives
------

A program that opens the user's files works with paths, and a path can
start with the device name of a drive. The device name always ends in
``:``, and the path follows the colon directly, as in ``MSC0:/games``.
The drives are:

- On an :doc:`pico`, the USB drives, ``MSC0:`` to ``MSC9:``. ``0:`` to
  ``9:`` are short names for the same drives.
- On the :doc:`emu` on Windows, the drive letters, ``A:`` to ``Z:``.
- On the :doc:`emu` on Linux and macOS, ``FS:``, the one root of the
  computer. ``FS:/games`` and ``/games`` are the same directory while
  ``FS:`` is the current drive.
- On every machine, ``SAVE:``, as `Saves`_ describes. In RetroArch, on an
  :doc:`web`, on the Pocket, and on the MiSTer, it is the only drive.

A path with no device name works on every machine, and a path that names
a drive works only where that drive exists.


Names
-----

``/`` and ``\`` both separate directories, and ``..`` at the root of a
drive stays at the root. A path is at most 255 bytes, drive included, and
a longer one fails with EINVAL.

A ``:`` anywhere but at the end of a device name makes a path invalid. A
``:`` before the first separator names an unknown drive, and the call
fails with ENODEV. A ``:`` after it fails with EINVAL. The characters
that FAT refuses in a name also fail with EINVAL: ``"``, ``*``, ``<``,
``>``, ``?``, ``|``, a control character, and character 127. These rules
hold on every machine, even on Linux and macOS, which allow most of these
characters in a name. On the drive letters of the :doc:`emu` on
Windows, a file also cannot be named ``CON``, ``PRN``, ``AUX``, ``NUL``,
``CONIN$``, ``CONOUT$``, ``COM1`` to ``COM9``, or ``LPT1`` to ``LPT9``,
with or without an extension, and those names fail with EINVAL there.

Text on a Picocomputer uses a code page, a set of 256 characters chosen
with ``RIA_ATTR_CODE_PAGE``. A file put on a drive by another computer can
have a name with a character the code page cannot hold, or one that FAT
refuses, such as ``:``. A listing shows character 127 in place of each
such character, and the file cannot be opened, because character 127 is
refused in a path. On a FAT drive (a USB drive of an :doc:`pico`, or
``SAVE:`` on any machine), a name with a character the code page cannot
hold is listed instead by its 8.3 name, a short name that a FAT drive
stores beside each long name: up to eight characters, a dot, and up to
three more, such as ``NOTES~1.TXT``. The 8.3 name opens the file.

Case in a name is ignored on some machines and matters on others, so
``Save.dat`` and ``save.dat`` are one file on an :doc:`pico` and two on
Linux. Every machine keeps the case of a name as written. A portable
program opens a file with the exact case of its name, as if case always
mattered, and picks a name for a new file as if case never mattered, so
a new file cannot replace one whose name differs only in case.


.. _port-files:

Files and Directories
---------------------

A FAT drive, which is a USB drive of an :doc:`pico` and ``SAVE:`` on
every machine, locks a file while it is open. Until every descriptor on
the file is closed, opening it for writing, removing it, or renaming it
fails with EBUSY. A file that is open for writing cannot be opened again
at all, and the current directory cannot be removed. A host drive of the
:doc:`emu` follows the rules of the computer it runs on, and those differ
from one operating system to the next.

On a FAT drive, a RENAME onto a name that already exists removes the
existing entry first, so the replace is not atomic: if the rename then
fails, the old entry is gone.

On ``FS:``, on the :doc:`emu` on Linux and macOS, CHMOD changes only Read
Only, and UTIME sets only the modification date and time. There, STAT
and READDIR report Hidden for a name that starts with ``.``, Archive for
every file, and never System. A READDIR of an entry whose information the
host cannot read, such as a broken symbolic link, fails with ENOENT or
EACCES there, and the next READDIR continues with the next entry.

Working Directory
-----------------

A relative path starts from the current directory of the current drive.
Where that is when a machine starts differs: the root of ``MSC0:`` on an
:doc:`pico`, ``FS:/Saves/rp6502/common`` on the Pocket, the directory
the :doc:`emu` was started from, the working directory of RetroArch when
the core runs there, and the root, ``FS:/``, on an :doc:`web`.

The Pocket keeps its ROMs in ``FS:/Assets/rp6502/common``, apart from
its working directory. The relative path of an EXEC starts from that
directory on the Pocket, so a program there runs another ROM by its file
name alone. Every other relative path starts from the working directory.

The :doc:`emu` and the :doc:`web` never change the current drive or
directory themselves. Only CHDIR from a program changes them, and a ROM
starts with the drive and directory that the ROM before it left. On an
:doc:`pico`, an :ref:`NFC card <pico-nfc>` that names a file is
different: the ROM starts in the directory that holds it.

A CHDIR into a directory on another drive also makes that drive current.
Each drive keeps the last directory used on it, so a later CHDIR to the
device name of the drive alone, such as ``MSC1:``, returns to that
directory. On a machine with one drive, a CHDIR to its device name alone
succeeds and changes nothing. The Pocket is the exception. It has one
fixed directory, so a CHDIR there fails with ENOSYS unless its path is
the one that GETCWD returns.

.. _port-installed-roms:

Installed ROMs
--------------

The null drive, ``:``, holds ROMs and other files that come from outside
the filesystem. A program runs an installed ROM with EXEC and the name
``:name``, and case does not matter in the name.

How a ROM gets onto the null drive depends on the machine. On an
:doc:`pico`, the INSTALL command of the :ref:`monitor <pico-monitor>`
puts a ROM in flash, where it stays. On the :doc:`emu`, ``--install``
puts a file there for one run, and on the :doc:`web`, the ``install``
setting of the web player puts one there for one visit. The Pocket has no
installed ROMs.

The RP6502-EMU, RetroArch included, and the RP6502-WEB also run a ROM from
the null drive when no program could name its path, as when the path is
longer than 255 bytes, or has a character that the code page cannot hold
or that FAT refuses. That ROM has ``:name`` in argv[0].

On the RP6502-EMU and the RP6502-WEB, a program can also open an
installed file for reading, such as a BASIC program. Every other call on
a ``:`` path fails with ENODEV.

.. _port-compatibility:

Compatibility
-------------

The table sums up how the filesystems of the machines differ. The
RP6502-EMU column holds for RetroArch too, except that its working
directory at start is the working directory of RetroArch, and RetroArch
has no ``--install``.

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20 20

   * -
     - RP6502-PICO
     - RP6502-FPGA
     - RP6502-EMU
     - RP6502-WEB
   * - Drives
     - ``MSC0:``–``MSC9:``, or ``0:``–``9:``
     - ``FS:``
     - ``FS:``, or ``A:``–``Z:`` on Windows
     - ``FS:``
   * - Working directory at start
     - ``MSC0:/``
     - ``FS:/Saves/rp6502/common``
     - the directory the emulator was started from
     - ``FS:/``
   * - Installed ROMs
     - INSTALL, kept in flash
     - none
     - ``--install``, for one run
     - ``install``, for one visit
   * - Volume label
     - the FAT label
     - ENOSYS
     - ENOSYS
     - ENOSYS
   * - GETFREE
     - the FAT volume
     - ENOSYS
     - the host volume
     - the storage estimate of the browser
   * - Case in names
     - ignored
     - ignored
     - matters on Linux, ignored on macOS and Windows
     - matters
   * - Names outside the code page, in a listing or GETCWD
     - the 8.3 name, which opens the file
     - not applicable
     - character 127, and the name cannot be opened
     - character 127, and the name cannot be opened
   * - Durability limit
     - unplugging a drive before close or syncfs loses data
     - the Pocket sends no reply once data is written, so syncfs cannot
       wait for it
     - a crash of the computer before syncfs loses data
     - with ``db``, close queues the save and syncfs waits for it;
       without ``db``, saves last until the page closes

The Pocket also has limits of its own. It opens files by path, but it has
no directory operations and no listing:

- STAT, REMOVE, RENAME, MKDIR, CHMOD, UTIME, GETLABEL, SETLABEL, and
  GETFREE fail with ENOSYS. So does a CHDIR, unless its path is the one
  that GETCWD returns.
- OPENDIR, READDIR, CLOSEDIR, TELLDIR, SEEKDIR, and REWINDDIR fail with
  ENOSYS.
- An open fails with EACCES for the root of the card,
  ``Assets/rp6502/common``, ``Saves/rp6502/common``, and the directories
  above them. An open of any other directory is sent to the Pocket as the
  open of a file.
- A seek past the end that cannot extend a file fails with EIO, because
  the Pocket has no error for a full card.
