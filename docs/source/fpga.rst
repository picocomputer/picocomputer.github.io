============================
RP6502-FPGA
============================

RP6502 - Field Programmable Gate Array


Introduction
============

The RP6502-FPGA is the machine in fabric, a Picocomputer 6502 built from
programmable logic. It runs ``.rp6502`` games and applications on two
FPGA systems: the Analogue Pocket, a handheld game system, and the
MiSTer, an FPGA system built on the Terasic DE10-Nano board. `Pocket`_
and `MiSTer`_ show how to install and use the core on each.

6502 software is distributed as files ending in ``.rp6502``, and
:ref:`Community <index-community>` on the home page lists where to find
them.

An :doc:`pico` is built from chips and two Pico 2 boards, and the
:doc:`emu` models those chips in software. In the RP6502-FPGA, the chips
are circuits in one FPGA: the 65C02, the 65C22, the registers of the
:doc:`ria`, the renderer of the :doc:`vga` system, and the sound
generators. The 6502 runs at up to 8 MHz. The rest of the RIA is the same
software that the other machines run, on a small RISC-V processor that is
also a circuit in the FPGA.


.. _fpga-pocket:

Pocket
======

On the Analogue Pocket, the RP6502-FPGA is a core for openFPGA. The ROMs
are on the microSD card, and the buttons of the Pocket are a gamepad. An
Analogue Dock puts the picture on a TV and adds a keyboard, a mouse, and
more gamepads. The Pocket can sleep in the middle of a program and wake
where it stopped, and a Memory keeps a running program to load later.

.. _fpga-install:

Install on the Pocket
---------------------

The core needs an Analogue Pocket with firmware 2.3 or later.

Download ``rp6502-<version>-pocket.zip`` from the `releases page
<https://github.com/picocomputer/rp6502/releases/latest>`__ and unpack it
to the root of the microSD card. To update the core, unpack a newer zip
over the old one. An openFPGA updater can also install the core and keep
it current.


.. _fpga-running:

Running Software on the Pocket
------------------------------

Put the ROMs in ``Assets/rp6502/common/`` on the card. Open the core from
the Pocket menu under openFPGA, and pick a ROM from the list shown when
the core opens. Another ROM can be picked from the menu of the core while
a program runs. A ROM can be up to 62 MB.

A ROM keeps its saves in ``Saves/rp6502/common/`` on the card, in a
``.sav`` named after it.

.. _fpga-input:

Input on the Pocket
-------------------

The buttons of the Pocket are a gamepad, as :ref:`Gamepads
<ria-gamepads>` on the RIA page describes.

With an Analogue Dock, the core takes up to four devices, and each can be
a gamepad, a keyboard, or a mouse. The keyboard has the layout of the
Keyboard setting in `Settings on the Pocket`_. The mouse also drives the
:ref:`tablet <ria-tablet>`.

.. _fpga-settings:

Settings on the Pocket
----------------------

The settings of the core set the layout of the keyboard and the time
zone. They are in Core Settings in the Pocket's menu, and a change takes
effect at once, without a restart.

.. list-table::
   :widths: 25 30 45
   :header-rows: 1

   * - Setting
     - Values
     - Description
   * - Keyboard
     - DK, DE, FR, PL-PROG, SE, US, US-INTL
     - The layout of the keyboard. Default US.
   * - UTC offset side
     - East of Zulu +, West of Zulu -
     - Whether local time is ahead of UTC or behind it. Default east.
   * - UTC offset hours
     - 0 to 14
     - The hours of the offset. Default 0.
   * - UTC offset minutes
     - :00, :15, :30, :45
     - The minutes of the offset. Default :00.

The Pocket's clock is local time. Set the UTC offset to match it, so
that programs get the right time, and change the offset when daylight
saving time starts or ends.


.. _fpga-mister:

MiSTer
======

MiSTer is the largest open source project that recreates classic
computers and game consoles in an FPGA. It runs on the Terasic DE10-Nano
board.

.. _fpga-mister-install:

Install on the MiSTer
---------------------

The core needs a MiSTer with an SDRAM board.

The MiSTer's own updater can install the core and keep it up to date.
Download `downloader_rp6502.zip
<https://raw.githubusercontent.com/picocomputer/rp6502/mister/downloader_rp6502.zip>`__
and copy the ``downloader_rp6502.ini`` inside it to the root of the SD
card, beside ``downloader.ini``.

Then run update on the MiSTer. It installs the core,
``_Computer/RP6502_<date>.rbf``, and its firmware,
``games/RP6502/boot.rom``, and each later update brings the newest
release. Deleting ``downloader_rp6502.ini`` stops the updates.


.. _fpga-mister-running:

Running Software on the MiSTer
------------------------------

Put the ROMs in ``games/RP6502/`` on the card. Open RP6502 from the
Computer menu. With no ROM loaded, the core shows a title screen with its
version and its keys. Press Win+F12 to open the core's menu, and pick a
ROM with Load ROM. A ROM can be up to 30 MB. Reset in the menu starts the
ROM again.

A ROM keeps its saves in ``saves/RP6502/`` on the SD card, in a ``.sav``
named after it.

.. _fpga-mister-savestates:

Savestates
----------

The core has the MiSTer's savestates: four slots for each ROM, in the
core's menu. The keyboard reaches them without the menu:

- Win+F1 to Win+F4 loads slot 1 to 4.
- Win+Alt+F1 to Win+Alt+F4 saves to slot 1 to 4.

.. _fpga-mister-video:

Video on the MiSTer
-------------------

The picture comes out of HDMI and the analog video output at once. The
console starts at 640 by 480 and 31 kHz, which any VGA monitor shows. A
program that picks a 320 wide canvas switches the output to 15 kHz,
which suits a 15 kHz CRT. For a VGA monitor that takes only 31 kHz, set
``forced_scandoubler=1`` in ``MiSTer.ini``.

.. _fpga-mister-input:

Input on the MiSTer
-------------------

The core takes the keyboard, the mouse, and up to four joysticks of the
MiSTer. The keyboard has the layout of the Keyboard setting in `Settings
on the MiSTer`_. The MiSTer takes Num Lock, Scroll Lock, and F17 to F20 for
itself. Each joystick is a :ref:`gamepad <ria-gamepads>`.

.. _fpga-mister-settings:

Settings on the MiSTer
----------------------

The settings of the core set the layout of the keyboard and the time
zone. They are on the Settings page of the core's menu, and a change
takes effect at once. Pick Save settings in the core's menu to keep them
for the next time the core opens.

.. list-table::
   :widths: 25 30 45
   :header-rows: 1

   * - Setting
     - Values
     - Description
   * - Keyboard
     - US, DK, DE, FR, PL-PROG, SE, US-INTL
     - The layout of the keyboard. Default US.
   * - Region
     - Etc/UTC, Africa, America, Asia, Australia, Europe, Pacific
     - The region of the time zone, or Etc/UTC, a time zone on its own.
       Default Etc/UTC.
   * - City
     - The cities of the Region
     - The time zone in the Region.

The MiSTer's clock is local time in its time zone. Set the Region and
the City to that time zone, so that programs get the right time. The
core follows the daylight saving time of the zone, so the settings stay
the same all year.

.. _fpga-inside:

Inside the Core
===============

The FPGA of the Pocket and of the MiSTer is an Intel Cyclone V. The
machine runs on a clock of 50.4 MHz, which is twice the 25.2 MHz pixel
clock of VGA timing.

- **6502.** The 65C02 and the 65C22 are logic. The 6502 steps on chosen
  cycles of the 50.4 MHz clock. Each 6502 cycle is a whole number of
  those cycles, and the average speed is exactly the PHI2 speed that a
  program sets.
- **Memory.** 6502 RAM and XRAM are each 64 KB of the block memory inside
  the FPGA. The SDRAM holds the ROM and the software of the RIA.
- **Host.** The host is a soft CPU that runs at 50.4 MHz. It is a
  Hazard3, an open source 32-bit RISC-V processor. Its software is
  ``boot.bin`` on the Pocket and ``boot.rom`` on the MiSTer, which the
  system loads into the SDRAM when the core opens. The soft CPU runs it
  from there through an 8 KB cache.
- **Video.** The VGA system is a hardware renderer. The software writes a
  table of what to draw on each scanline, and the logic draws the canvas
  with the timing of 640x480 at 60 Hz.
- **Sound.** The PSG, the OPL2, and the PCM player are logic, mixed at
  48 kHz.
