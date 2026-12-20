============================
BASIC G
============================

BASIC's graphics, the keyboard, the gamepads, the tablet, and the VGA's frame
counter are part of both dialects. This page lists what they do, feature by
feature, and what each feature costs in memory. It is the staging area for
these features; they move to the BASIC page when they are settled.

Each graphics mode has its own drawing code, written for that one size and
depth. The drawing code for each dialect's modes is in BASIC's ROM, as the
assets ``dialect-4a`` to ``dialect-4l`` and ``dialect-5a`` to ``dialect-5l``,
one letter for each mode: ``a`` for mode 1, ``b`` for mode 2, and so on.
``SCREEN`` with a mode reads that mode's code into the first frames of the
page cache, and runs it there. A frame is one 256-byte page of the cache that
holds the program, its variables, and its strings in 6502 RAM, so every frame
the drawing code takes is one less for the program. ``SCREEN`` alone,
``RUN``, ``NEW``, and ``LOAD`` give the frames back.

Costs
=====

Resident bytes are in 6502 RAM all the time, in every program. Drawing code
bytes are in the page cache only while a graphics mode is on, and only for
the mode that is on. Both columns are dialect 5. Dialect 4's resident bytes
are the same. Dialect 4's drawing code is 3 bytes smaller for ``LINE`` and 59
smaller for ``DRAW``, in every mode. Where the modes differ, the drawing code column gives the
smallest and the largest, and `Frames`_ lists each mode's total.

.. list-table::
   :widths: 40 20 40
   :header-rows: 1

   * - Feature
     - Resident
     - Drawing code
   * - `Screen`_: ``SCREEN``, frames, prompt, and ``CONT``
     - 438
     - 310 to 373
   * - `Pages`_: ``PCOPY``
     - 10
     - 20 to 59
   * - `Color`_: ``PALETTE``
     - 12
     - 64 to 92
   * - `Color`_: ``COLOR``
     - 28
     - 23
   * - `CLS`_
     - 10
     - 88
   * - `PSET, PRESET, and POINT`_: ``PSET``, ``PRESET``
     - 19
     - 25
   * - `PSET, PRESET, and POINT`_: ``POINT``
     - 10
     - 95
   * - `LINE`_
     - 10
     - 807 to 817
   * - `CIRCLE`_
     - 11
     - 1,064
   * - `PAINT`_
     - 10
     - 1,045
   * - `VIEW, WINDOW, and PMAP`_: ``VIEW``
     - 9
     - 375
   * - `VIEW, WINDOW, and PMAP`_: ``WINDOW``
     - 11
     - 204
   * - `VIEW, WINDOW, and PMAP`_: their corner reader
     - --
     - 74
   * - `VIEW, WINDOW, and PMAP`_: ``PMAP``
     - 9
     - 82
   * - `DRAW`_
     - 9
     - 1,118
   * - `GET and PUT`_
     - 17
     - 701 to 735
   * - Shared: reading points and colors
     - --
     - 326
   * - Shared: pixels and filled boxes
     - --
     - 483 to 505
   * - Shared: floating point
     - --
     - 105
   * - `Keyboard`_: ``KEYBOARD(n)``
     - 52
     - --
   * - `Gamepads`_: ``GAMEPAD(p, o)``
     - 79
     - --
   * - `Tablet`_: ``TABLET``, the cursor, and the status
     - 301
     - --
   * - `VSYNC`_
     - 138
     - --
   * - `The Interrupt`_ and Ctrl-C
     - 61
     - --
   * - `The Interrupt`_: portal 1, for page flips and the devices
     - 54
     - --
   * - `The Interrupt`_: the event table, with ``TIMER``, ``VSYNC``, and
       ``PLAY``
     - 138
     - --
   * - `The Interrupt`_: the traps of the keyboard, the gamepads, and the
       tablet
     - 330
     - --
   * - `The Interrupt`_: the devices mapped at start and unmapped at a
       switch of dialect
     - 27
     - --
   * - Total
     - 1,793
     - 7,054 to 7,174

The resident bytes include 96 bytes of variables. The keywords are 120 of the
resident bytes: 88 for the names and 32 for the vectors, which the table counts
under each feature. Most drawing statements have only their keyword and 2 or 3
resident bytes, which jump into the drawing code. The drawing code reads the
statement's arguments and runs it.

Frames
------

.. list-table::
   :widths: 40 30 30
   :header-rows: 1

   * -
     - Dialect 4
     - Dialect 5
   * - Resident image, bytes
     - 34,223
     - 35,492
   * - Frames, for a program that never draws or plays
     - 115
     - 110
   * - Frames, while drawing
     - 86
     - 81
   * - Frames, while playing sound
     - 93
     - 88
   * - Frames, while drawing and playing sound
     - 64
     - 59

While drawing, the drawing code takes 29 frames, in every mode. While sound
is in use, the sound code takes 22. The drawing code runs with
237 bytes of variables in the same frames:

.. list-table::
   :widths: 20 20 20 20 20
   :header-rows: 1

   * - Mode
     - Dialect 5 code
     - Dialect 5 with variables
     - Dialect 4 code
     - Dialect 4 with variables
   * - 1
     - 7,064
     - 7,301
     - 7,002
     - 7,239
   * - 2
     - 7,093
     - 7,330
     - 7,031
     - 7,268
   * - 3
     - 7,066
     - 7,303
     - 7,004
     - 7,241
   * - 4
     - 7,103
     - 7,340
     - 7,041
     - 7,278
   * - 5
     - 7,132
     - 7,369
     - 7,070
     - 7,307
   * - 6
     - 7,105
     - 7,342
     - 7,043
     - 7,280
   * - 7
     - 7,115
     - 7,352
     - 7,053
     - 7,290
   * - 8
     - 7,142
     - 7,379
     - 7,080
     - 7,317
   * - 9
     - 7,115
     - 7,352
     - 7,053
     - 7,290
   * - 10
     - 7,022
     - 7,259
     - 6,960
     - 7,197
   * - 11
     - 7,061
     - 7,298
     - 6,999
     - 7,236
   * - 12
     - 7,071
     - 7,308
     - 7,009
     - 7,246

These cuts give one frame back:

- For every program: 202 resident bytes in dialect 4, 194 in dialect 5.
- While drawing: a mode's code and variables cut to 28 frames, 7,168 bytes.
  That is 29 bytes in mode 10 up to 149 in mode 8 in dialect 4, and 91 up to 211
  in dialect 5. The 29th frame has 107 to 227 bytes unused in dialect 4, and 45 to 165 in
  dialect 5.

Start-up code grows by 6 bytes, and its pages go to the cache after start-up.
The ROM file also carries the drawing code of each dialect's 12 modes, 84,345
bytes for dialect 4 and 85,089 for dialect 5.

Screen
======

**Purpose:** To set the specifications for the display screen.

**Syntax:**

.. code-block:: text

   SCREEN [mode] [,[console]][,[apage]][,[vpage]]

**Comments:**

mode is the size and the depth of the picture, from 1 to 12:

.. list-table::
   :widths: 10 20 20 15 35
   :header-rows: 1

   * - Mode
     - Size
     - Bits a pixel
     - Pages
     - Text under the picture (console 2)
   * - 1
     - 320x240
     - 1
     - 4
     - Not allowed
   * - 2
     - 320x240
     - 2
     - 2
     - Not allowed
   * - 3
     - 320x240
     - 4
     - 1
     - Not allowed
   * - 4
     - 320x200
     - 1
     - 4
     - 5 rows
   * - 5
     - 320x200
     - 2
     - 2
     - 5 rows
   * - 6
     - 320x200
     - 4
     - 1
     - 5 rows
   * - 7
     - 320x180
     - 1
     - 5
     - 7 rows
   * - 8
     - 320x180
     - 2
     - 2
     - 7 rows
   * - 9
     - 320x180
     - 4
     - 1
     - 7 rows
   * - 10
     - 640x480
     - 1
     - 1
     - Not allowed
   * - 11
     - 640x400
     - 1
     - 1
     - 5 rows
   * - 12
     - 640x360
     - 1
     - 1
     - 7 rows

A 1-bit mode has 2 colors, a 2-bit mode 4, and a 4-bit mode 16. When mode is
left out, the mode that is on is kept. ``SCREEN`` alone goes back to the
console.

console is where the text goes:

- 0: no text. The text is kept, and shows when the program stops.
- 1: the text over the picture.
- 2: the text on the rows under the picture. A mode that is 240 or 480 tall
  fills the screen, so it has no rows under the picture.

When console is left out, it is 0 with a new mode, and is kept otherwise.

With console 0 or 1, the VGA's canvas is the mode's own size, so the picture
fills the screen at the right shape. With console 2, the canvas is 320x240 or
640x480, and the picture and the text under it sit together in the middle of
the screen, with no gap between them. When the two don't fill the canvas
exactly, the rows left over are split above and below them, so a few
scanlines at the top and bottom stay blank. The text rows over the picture,
with console 1, line up with the picture's pixel rows.

apage is the active page, the page that graphics statements draw on. When
apage is left out, it is 0 with a new mode, and is kept otherwise.

vpage is the visual page, the page that is displayed on the screen. When
vpage is left out, it is apage when apage is given, 0 with a new mode, and is
kept otherwise.

Pages are numbered from 0, and a mode has as many pages as fit in 38,400
bytes of XRAM, as the table shows. The text is 40 columns on a 320-wide mode
and 80 on a 640-wide one. BASIC reads the terminal's size again after every
change, and moves ``CSRLIN``'s row up when the screen gets shorter.

A new mode reads the mode's drawing code from BASIC's ROM, sets the palette's
defaults, makes the drawing color the last slot and the background slot 0,
makes the whole screen the view with no window, puts the last point at the
center, sets ``DRAW``'s scale and angle back, and clears every page. A change
of console or pages alone keeps all of that, and the last point.

Animation can be achieved by alternating the display of graphics pages: the
program draws on the active page while the visual page shows a finished
picture, and then swaps them. When only the pages change, the new visual page
is shown between frames, so the picture does not tear, and ``SCREEN`` waits
for that frame.

``SCREEN`` with the mode that is on doesn't read its drawing code again.
The code stays loaded while the program runs, and while it is stopped and can
go on with ``CONT``: after ``STOP``, Ctrl-C, or an error. ``CHAIN`` keeps it
too. ``SCREEN`` alone goes back to the console, and so does anything after
which the program can't go on with ``CONT``, such as ``RUN``, ``NEW``,
``LOAD``, or changing a line. Then the drawing code's frames go back to the
page cache. At the prompt,
with console 0, or with console 2 in a mode whose 5 rows can't hold a whole
line, the console's canvas shows instead of the picture. ``CONT`` shows the
picture again.

These give an error, and nothing is changed:

- A mode outside 1 to 12: ``Illegal function call``.
- A console other than 0 to 2, or console 2 in mode 1, 2, 3, or 10:
  ``Illegal function call``.
- A page the mode doesn't have: ``Illegal function call``.
- ``SCREEN`` with arguments but no mode, while no mode is on, as in ``SCREEN
  ,1``: ``Illegal function call``.
- A number outside -32768 to 32767: ``Overflow``.
- A string for an argument: ``Type mismatch``.
- A fifth argument: ``Syntax error``.
- The mode's drawing code can't be read from BASIC's ROM: the error the file
  system gives, such as ``File not found``. The program stops, so it can still
  be saved, and BASIC goes on, back on the console.

Before ``SCREEN`` takes the frames for a new mode, it writes out the pages in
them, so the program's data is safe.

On the console, with no mode on, every statement and function on this page
gives ``Illegal function call``, except ``SCREEN``, ``COLOR``, ``CLS``, the
keys, and ``VSYNC``.

**Examples:**

.. code-block:: text

   SCREEN 2

Starts 320x240 at 2 bits a pixel, with no text, drawing on page 0 and
showing it.

.. code-block:: text

   SCREEN 8,2

Starts 320x180 at 2 bits a pixel, with 7 rows of text under the picture.

.. code-block:: text

   SCREEN 5,,1,0
   CIRCLE (160,100),50
   SCREEN ,,0,1

Draws a circle on page 1 while page 0 is shown, then shows page 1 and draws
on page 0.

Built this way:

- ``SCREEN`` with the mode already on is a new mode: it clears the pages and
  resets the palette, view, window, colors, and ``DRAW``'s scale and angle.
  GW-BASIC keeps them.
- With no VGA, a page change waits until Ctrl-C.
- After a change between 40 and 80 columns, ``POS`` is not read again.

Cost: 422 resident bytes, and 310 to 373 bytes in the drawing code.

VIEW PRINT
==========

**Purpose:** To set the boundaries of the screen text window.

**Syntax:**

.. code-block:: text

   VIEW PRINT [topline TO bottomline]
   VIEW PRINT (leftcolumn,topline)-(rightcolumn,bottomline)

**Comments:**

In the first form, topline and bottomline are the first and last lines of the
text window, counted from 1 at the top of the text area, and the window is
the full width. The second form gives the window as two opposite corners, as
``VIEW`` gives its box: leftcolumn and rightcolumn are its first and last
columns, counted from 1 at the left. The corners may be given in either
order.

Text scrolls only inside the window, and ``PRINT`` and ``CLS`` work within
it. What is outside it stays as it is. ``LOCATE`` and ``CSRLIN`` count lines
and columns from the top left of the screen, as in GW-BASIC, and ``LOCATE``
to a place outside the window is an ``Illegal function call``. ``POS``,
``TAB``, and the commas of ``PRINT`` count columns from the window's left
column, which is column 1 to them. The
text area is whatever the terminal shows: the whole screen on the console, or
the lines over or under the picture that the graphics mode gives it.

``INPUT`` and ``LINE INPUT`` take the reply inside the window. A reply can be
as long as the window holds from where it starts; the lines above it scroll
away to make room.

``VIEW PRINT`` without anything after it makes the whole text area the text
window again. Neither form clears anything; ``CLS`` clears the window.

At the prompt, a typed line can always be 254 characters long, so a line
that Tab brings back from the program is never cut short. When a
254-character line does not fit in the text window, BASIC uses the whole
text area at the prompt. This is so when the
program stops, by ``STOP``, Ctrl-C, ``END``, or an error, and after a
``VIEW PRINT`` typed at the prompt. ``CONT`` sets the program's text window
again, as if its ``VIEW PRINT`` ran again. A new program starts with the
whole text area.

These give ``Illegal function call``:

- topline more than bottomline in the first form, or any line or column
  outside the text area.
- A window one line high or one column wide. The terminal's scroll region and
  margins can't be smaller than two, as on a VT100.

**Examples:**

.. code-block:: text

   10 CLS:LOCATE 1,1:PRINT "SCORE: 0"
   20 VIEW PRINT 2 TO 24
   30 PRINT "Messages scroll here, under the score."

Keeps the score on the top line while the lines under it scroll.

.. code-block:: text

   10 SCREEN 2,1
   20 LINE (7,135)-(312,200),3,B
   30 VIEW PRINT (2,18)-(39,25)

Draws a box at the bottom of the picture and keeps the text inside it, as a
message log.

.. note::

   Built with the terminal's scroll region (DECSTBM) and side margins
   (DECLRMM and DECSLRM), on the TERM page. The RIA's line editor keeps a
   reply inside them on its own, at most 10 lines. The terminal still reports
   the whole screen, so BASIC keeps the window's edges itself.

Pages
=====

**Purpose:** To copy one screen page to another.

**Syntax:**

.. code-block:: text

   PCOPY sourcepage,destinationpage

**Comments:**

sourcepage is the page to copy, from 0 to the mode's last page, as `Screen`_
lists.

destinationpage is the page copied over. It has the same range as sourcepage.
A page may be copied over itself.

``PCOPY`` copies the whole page, whatever the view. It leaves the last point
and the pages drawn on and shown as they were.

These give an error, and nothing is copied:

- ``PCOPY`` with no graphics mode on: ``Illegal function call``.
- A page the mode doesn't have: ``Illegal function call``.
- A missing destinationpage, as in ``PCOPY 0``: ``Syntax error``.
- A string for a page: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 5
   CIRCLE (160,100),50
   PCOPY 0,1

Draws a circle on page 0, and copies it to page 1.

.. code-block:: text

   SCREEN 1,,1,0
   LINE (0,0)-(319,239),1,B
   PCOPY 1,2
   PCOPY 1,3

Draws a border on page 1 while page 0 is shown, and copies it to pages 2 and
3.

Cost: 10 resident bytes. 59 bytes in the drawing code of a mode with more than
one page, and 20 in a mode with one page.

Color
=====

**PALETTE**

**Purpose:** To change one or more of the colors in the palette.

**Syntax:**

.. code-block:: text

   PALETTE [attribute,color]

**Comments:**

A palette contains a set of colors, with each color specified by an
attribute. Here an attribute is a palette slot. The mode's depth has 2, 4, or
16 slots: 0 and 1 at 1 bit, 0 to 3 at 2 bits, and 0 to 15 at 4 bits. A pixel
holds a slot, not a color, and the VGA shows it in the slot's color. When
graphics statements use color arguments, they are referring to slots and not
actual colors. ``PALETTE`` pairs slots with actual colors.

attribute is the slot to change, from 0 to the last slot of the mode's depth.

color is the color the slot gets: a 16-bit color of the VGA, 0 to 65535, as
Colors and Palettes on the :doc:`vga` page describes. Bits 0 to 4 are red,
bit 5 is the alpha bit, which makes the color opaque, bits 6 to 10 are green,
and bits 11 to 15 are blue. A negative color counts back from 65536, so -1 is
65535. A fraction is rounded the way the dialect rounds a whole number: down
in dialect 4, and to the nearest in dialect 5. The change shows at once on
everything already drawn in that slot.

``PALETTE`` with no arguments sets the palette to the depth's defaults, the
ANSI colors of the terminal's text: black and white (ANSI 7) at 1 bit, ANSI 0
to 3 (black, red, green, and yellow) at 2 bits, and ANSI 0 to 15 at 4 bits. A
new mode puts the defaults back too. A change of console or pages keeps the
palette.

``PALETTE`` changes the colors of the picture, not of the text. BASIC keeps
the palette in XRAM at &H96AC, two bytes a slot, low byte first.
``PALETTE USING`` is not built.

These give an error, and the palette is not changed:

- ``PALETTE`` with no graphics mode on: ``Illegal function call``.
- attribute past the last slot, or below 0: ``Illegal function call``, or
  ``Overflow`` outside -32768 to 32767.
- color outside -32768 to 65535: ``Overflow``.
- attribute with no color, as in ``PALETTE 1``: ``Syntax error``.
- A string for either: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 5
   PALETTE 0,63520

Makes slot 0 opaque blue: blue 31 times 2048, plus 32 for the alpha bit. A new
mode clears the picture to slot 0, so the whole picture turns blue.

.. code-block:: text

   PALETTE

Puts the 2-bit defaults back: black, red, green, and yellow.

**COLOR**

**Purpose:** To select display colors.

**Syntax:**

.. code-block:: text

   COLOR [foreground][,[background]]

**Comments:**

foreground is the color of the text, from 0 to 255. The colors are the
terminal's 256-color palette: 0 to 7 are black, red, green, yellow, blue,
magenta, cyan, and white, and 8 to 15 are the bright ones. GW-BASIC numbers
its colors differently, so a ported program may need its colors changed.

background is the color behind the text, from 0 to 255, in the same palette.

An argument left out is kept, as in ``COLOR ,4``. ``COLOR`` with no arguments
goes back to the normal text colors, and turns off bright text and
underlining too.

In a graphics mode, the foreground color argument is also the default line
drawing color: the slot that ``PSET``, ``LINE``, ``CIRCLE``, and ``PAINT``
draw in when their color is left out. The graphics background is given by the
background color number: it becomes the background slot, which ``PRESET`` and
``CLS`` use. It is not sent to the terminal, so the text's background stays
as it was. A color past the last slot of the mode's depth is the last slot,
for drawing only: the text gets the color as given. ``COLOR`` with no
arguments also makes the drawing color the last slot and the background slot
0, and a new mode does the same. Neither a new mode nor ``SCREEN`` alone
changes the text colors. ``COLOR`` does not change the color that ``DRAW``
draws in, as `DRAW`_ describes.

These give an error:

- A color outside 0 to 255: ``Illegal function call``, or ``Overflow``
  outside -32768 to 32767. The foreground is set before the background is
  read, so ``COLOR 1,256`` changes the foreground.
- A third argument, GW-BASIC's border: ``Syntax error``, after the first two
  are set.
- A string: ``Type mismatch``.

``COLOR`` works on the console, with no graphics mode on, as the BASIC page
describes.

**Examples:**

.. code-block:: text

   SCREEN 5
   COLOR 2
   LINE (0,0)-(319,199)

Makes the text green, and draws a line in slot 2, which is green until
``PALETTE`` changes it.

.. code-block:: text

   COLOR ,1
   CLS

Makes slot 1 the background slot, and clears the text and the picture, the
picture to slot 1, which is red by default.

Built this way:

- ``COLOR`` clamps a color past the last slot. GW-BASIC gives Illegal
  function call, which would stop text colors 4 to 255 in a graphics mode.
- The background is not sent to the terminal, because a background other than
  ANSI 0 paints opaque cells over the picture.

Cost: ``PALETTE`` is 12 resident bytes, and 64, 68, and 92 bytes in the
drawing code at 1, 2, and 4 bits a pixel. ``COLOR`` is 28 resident bytes, and
23 bytes in the drawing code.

CLS
===

**Purpose:** To clear the screen.

**Syntax:**

.. code-block:: text

   CLS [n]

**Comments:**

In a graphics mode, n is one of the following values:

- 0 clears the text and the whole page drawn on, inside the view or not.
- 1 clears only the view.
- 2 clears only the text.

If a ``VIEW`` or ``VIEW SCREEN`` is set, ``CLS`` without argument clears only
the view. If not, ``CLS`` clears the view, which is the whole screen, and the
text.

The picture is cleared to the background slot, which is 0 unless ``COLOR``
set it. The text is cleared in the terminal's background color, and the
cursor returns to the upper-left corner of the screen.

When ``CLS`` clears the picture, it sets the last point referenced to the
center of the view, or with ``VIEW SCREEN`` to the center of the screen. It
also puts ``DRAW``'s color back to the drawing color. ``CLS 2`` leaves the
last point where it is.

On the console, with no graphics mode on, ``CLS`` is as the BASIC page has it:
it clears the screen in the background color and returns the cursor to the
upper-left corner. It takes no n there, and ``CLS 1`` clears the screen and
then gives ``Syntax error``.

In a graphics mode, these give an error, and nothing is cleared:

- n other than 0, 1, or 2: ``Illegal function call``, or ``Overflow`` outside
  -32768 to 32767.
- A string for n: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 5
   CLS 2

Clears the text and leaves the picture.

.. code-block:: text

   VIEW (20,20)-(119,79)
   CLS

Clears the view to the background slot, and leaves the text and the rest of
the picture, since a ``VIEW`` is set.

Built this way:

- The fill is the background slot. GW-BASIC clears to attribute 0.
- ``CLS 1`` leaves the text and the cursor alone, and ``CLS 2`` leaves the
  picture alone. In GW-BASIC the text is part of the picture.

Cost: 10 resident bytes, 88 bytes in the drawing code.

PSET, PRESET, and POINT
=======================

**PSET and PRESET**

**Purpose:** To display a point at a specified place on the screen.

**Syntax:**

.. code-block:: text

   PSET [STEP] (x,y)[,color]
   PRESET [STEP] (x,y)[,color]

**Comments:**

(x,y) represents the coordinates of the point. They are whole numbers from
-32768 to 32767, counted in pixels from the upper-left corner of the screen.
After ``VIEW``, they count from the view's upper-left corner instead, and
after ``VIEW SCREEN`` they stay on the screen's. With ``WINDOW``, they are in
the window's units. A fraction is rounded the way the dialect rounds a whole
number: down in dialect 4, and to the nearest in dialect 5. Coordinate values
can be beyond the edge of the screen. A point off the view is not drawn.

``STEP (x offset, y offset)`` is a point relative to the last point
referenced. Without ``WINDOW``, the sum wraps round at 16 bits, so 32767 plus
1 is -32768.

color is the palette slot to draw in, as `Color`_ describes, from 0 to 255. A
slot past the last one of the mode's depth draws in the last slot. When color
is left out, ``PSET`` draws in the drawing color that ``COLOR`` sets, and
``PRESET`` in the background slot. That is the only difference between them.

The point becomes the last point referenced before color is read, so a
``POINT(0)`` in color reads the new point. A point off the view also becomes
the last point.

These give an error, and nothing is drawn:

- ``PSET`` or ``PRESET`` with no graphics mode on: ``Illegal function call``.
- Without ``WINDOW``, a coordinate outside -32768 to 32767: ``Overflow``.
  The last point stays where it was.
- color outside 0 to 255: ``Illegal function call``, or ``Overflow`` outside
  -32768 to 32767. The point has already become the last point.
- A point without its parentheses, as in ``PSET 1,1``: ``Syntax error``.
- A string for a coordinate or for color: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 2
   FOR I=0 TO 100:PSET (I,I):NEXT

Draws a diagonal line from (0,0) to (100,100), in the drawing color.

.. code-block:: text

   FOR I=100 TO 0 STEP -1:PRESET (I,I):NEXT

Clears out the line by setting each pixel to the background slot.

.. code-block:: text

   PSET (160,120),1:PSET STEP (2,0),2

Sets the pixel at the center to slot 1, and the pixel two to its right to
slot 2.

**POINT**

**Purpose:** To read the color or attribute value of a pixel from the screen.

**Syntax:**

.. code-block:: text

   POINT(x,y)
   POINT(function)

**Comments:**

In the first syntax, x and y are the coordinates of the point to be examined,
as with ``PSET``. ``POINT`` takes no ``STEP``. It returns the pixel's palette
slot, from 0 to the last slot of the mode's depth. If the point is off the
view, the value -1 is returned.

``POINT`` with one argument allows you to retrieve the last point referenced.
``POINT(function)`` returns its x or y as follows:

- 0: its x, counted as a coordinate is: from the view's upper-left corner
  after ``VIEW``.
- 1: its y.
- 2: its x in the window's units if ``WINDOW`` is active; otherwise, the same
  as 0.
- 3: its y in the window's units if ``WINDOW`` is active; otherwise, the same
  as 1.

``POINT`` does not move the last point.

These give an error:

- ``POINT`` with no graphics mode on: ``Illegal function call``.
- function outside 0 to 3: ``Illegal function call``, or ``Overflow`` outside
  -32768 to 32767.
- Without ``WINDOW``, a coordinate outside -32768 to 32767: ``Overflow``.

**Examples:**

.. code-block:: text

   SCREEN 5
   PSET (10,10),3-POINT(10,10)

Inverts a point: slot 0 becomes 3, 1 becomes 2, and so on.

.. code-block:: text

   SCREEN 5
   PRINT POINT(0);POINT(1)

Prints 160 and 100: a new mode puts the last point at the center of the
screen.

Cost: ``PSET`` and ``PRESET`` are 19 resident bytes, 25 bytes in the drawing
code. ``POINT`` is 10 resident bytes, 95 bytes in the drawing code.

LINE
====

**Purpose:** To draw lines and boxes on the screen.

**Syntax:**

.. code-block:: text

   LINE [[STEP] (x1,y1)]-[STEP] (x2,y2) [,[attribute][,[B[F]][,style]]]

**Comments:**

x1,y1 and x2,y2 specify the end points of a line. They are whole numbers from
-32768 to 32767, counted in pixels from the upper-left corner of the screen.
After ``VIEW``, they count from the view's upper-left corner instead, and
after ``VIEW SCREEN`` they stay on the screen's. With ``WINDOW``, they are in
the window's units. A fraction is rounded the way the dialect rounds a
whole number: down in dialect 4, and to the nearest in dialect 5. A point off
the screen is allowed.

``STEP (x offset, y offset)`` is a point relative to the last point
referenced. ``STEP`` before x1,y1 counts from the last point, and ``STEP``
before x2,y2 counts from x1,y1. When x1,y1 is left out, as in ``LINE
-(x2,y2)``, the line starts at the last point referenced. After a ``LINE``
statement, the last referenced point is x2,y2.

attribute is the palette slot to draw in, as `Color`_ describes, from 0 to
255. A slot past the last one of the mode's depth draws in the last slot. A
negative attribute is ``Illegal function call``. When attribute is left out,
``LINE`` draws in the drawing color that ``COLOR`` sets.

``B`` (box) draws a box with the points x1,y1 and x2,y2 at opposite corners.

``BF`` (filled box) draws a box (as ``,B``) and fills in the interior.

If attribute is left out, two commas must be used before ``B`` or ``BF``.

style is a 16-bit mask used when putting down pixels on the screen. This is
called line-styling. Each time ``LINE`` puts down a point, it uses the current
bit of style. If that bit is 0, the point is not drawn. If the bit is 1, the
point is drawn. After each point, the next bit is used, from bit 15 down to
bit 0 and round again. The first bit goes to the end the line is drawn from,
which is the end nearer the top of the screen, or the second point for a level
line. The bits start over with each statement, and run on round a box: the
bottom, the top, the right side, and then the left. style is -32768 to 65535,
and a negative number gives the same 16 bits as that number plus 65536.
Outside that range it is ``Overflow``. When style is left out, the line is
solid. ``BF`` ignores style.

Since a 0 bit in style does not clear out the old contents, you may wish to
draw a background line before a styled line, in order to force a known
background.

When out-of-range values are given in the ``LINE`` statement, the parts of the
line off the view are not drawn. This is called line-clipping.

These give an error, and nothing is drawn:

- ``LINE`` with no graphics mode on: ``Illegal function call``.
- ``LINE (x1,y1)`` with no second point: ``Syntax error``.
- A comma after the last argument, as in ``LINE (0,0)-(5,5),,B,``: ``Missing
  operand``.
- A string for attribute: ``Type mismatch``.

``LINE`` followed by ``INPUT`` is ``LINE INPUT``, which is unchanged. With no
graphics mode on, ``LINE A$`` and ``LINE`` alone give ``Illegal function
call``.

**Examples:**

.. code-block:: text

   SCREEN 2
   LINE (0,120)-(319,120)

Draws a level line across the middle of the 320x240 screen, in the drawing
color.

.. code-block:: text

   LINE (10,10)-(100,60),2,B
   LINE (10,70)-(100,120),2,BF

Draws a box in slot 2, and the same box filled.

.. code-block:: text

   LINE (0,200)-(319,200),3,,&HF0F0

Draws a dashed line: 4 pixels drawn, 4 left out, and so on.

Built this way:

- The rounding where a line is cut was fitted to GW-BASIC 3.23 by
  measurement. Some very long lines that overflow in GW-BASIC are drawn here.

Cost: 10 resident bytes, 807 to 817 bytes in the drawing code: 186 for the
statement and boxes, 344 to 354 for the line (344 at 1 bit a pixel, 354 at 2,
and 348 at 4), and 277 for cutting it to the view. In dialect 4 the statement
and boxes are 183, so ``LINE`` is 804 to 814. The line code also draws
``CIRCLE``'s radius lines, ``DRAW``'s lines, and ``VIEW``'s border.

CIRCLE
======

**Purpose:** To draw a circle, ellipse, or arc on the screen.

**Syntax:**

.. code-block:: text

   CIRCLE [STEP] (xcenter,ycenter),radius [,[color][,[start][,[end][,aspect]]]]

**Comments:**

xcenter and ycenter are the x- and y-coordinates of the center of the
ellipse. They are whole numbers from -32768 to 32767, counted in pixels from
the upper-left corner of the screen. After ``VIEW``, they count from the
view's upper-left corner instead, and after ``VIEW SCREEN`` they stay on the
screen's. With ``WINDOW``, they are in the window's units. A fraction is
rounded the way the dialect rounds a whole number: down in dialect 4, and to
the nearest in dialect 5. A center off the screen is allowed.

``STEP (x offset, y offset)`` makes the center relative to the last point
referenced. After a ``CIRCLE`` statement, the last referenced point is the
center.

radius is the radius of the ellipse, measured along the major axis: the x
radius when aspect is 1 or less, and the y radius when aspect is more than 1.
It is in pixels, or with ``WINDOW`` in the window's x units, and a fraction of
a pixel is rounded as the coordinates are. It is 0 to 32767 pixels. A
negative radius is ``Illegal function call``, and one past 32767 is
``Overflow``. A radius of 0 draws one point, at the center.

color is the palette slot to draw in, as `Color`_ describes, from 0 to 255. A
slot past the last one of the mode's depth draws in the last slot. A negative
color, or one of 256 or more, is ``Illegal function call``. When color is left
out, ``CIRCLE`` draws in the drawing color that ``COLOR`` sets.

start and end are angles in radians, between -2π and 2π, that specify where
the drawing of the ellipse is to begin and end. An angle is measured from the
right of the center, counterclockwise. The ellipse is drawn counterclockwise
from start to end, so when start is more than end, the arc passes through
angle 0. When start is left out, it is 0. When end is left out, the drawing
goes all the way round to 2π. An angle past 2π either way is ``Illegal
function call``.

If start or end is negative, the ellipse is connected to the center point with
a line, and the angles are treated as if they are positive (note that this is
different from adding 2π). The line is drawn in the ellipse's color.

aspect is the ratio of the y radius to the x radius: the height of the ellipse
over its width. When aspect is left out, it is 1, which draws a round circle,
since the pixels are square. ``WINDOW`` does not change aspect. An aspect of 0
or less is accepted, and draws what GW-BASIC 3.23 draws. One far below 0, such
as -1E30, is ``Overflow``.

The parts of the ellipse and its lines that are off the view are not drawn.
The circles and arcs draw the same pixels as in GW-BASIC 3.23, given the same
aspect.

These give an error, and nothing is drawn:

- ``CIRCLE`` with no graphics mode on: ``Illegal function call``.
- No radius, as in ``CIRCLE (50,50)``: ``Syntax error``.
- A comma after the last argument, as in ``CIRCLE (50,50),5,3,``: ``Missing
  operand``.
- A string for a number, as in ``CIRCLE (50,50),5,"A"``: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 2
   CIRCLE (160,120),50

Draws a circle of radius 50 at the middle of the 320x240 screen, in the
drawing color.

.. code-block:: text

   CIRCLE (160,120),60,2,,,.5

Draws an ellipse in slot 2, with an x radius of 60 and a y radius of 30.

.. code-block:: text

   CIRCLE (160,120),40,3,-.7854,-5.4978

Draws the arc from 45 degrees round to 315 degrees in slot 3, with a line from
each end to the center: a circle with a slice cut out on the right.

Built this way:

- The way an angle picks where an arc starts and ends was fitted to GW-BASIC
  3.23 by measurement, since GW-BASIC's source does not match it.
- At a negative angle the line to the center is drawn once, and no point of
  the arc is drawn there.

Cost: 11 resident bytes, 1,064 bytes in the drawing code: 427 for the
statement, 211 for the angles, 277 for the eight-way plot, 88 for the arc
test, 57 for the aspect, and 4 for the constant SQR(2)/2.

PAINT
=====

**Purpose:** To fill in a graphics figure with the selected attribute.

**Syntax:**

.. code-block:: text

   PAINT [STEP] (x start,y start) [,[paint attribute][,[border attribute][,bckgrnd attribute]]]

**Comments:**

``PAINT`` fills in an arbitrary graphics figure of the specified border
attribute with the specified paint attribute.

x start,y start is the point to start from, inside the figure. They are
whole numbers from -32768 to 32767, counted in pixels from the upper-left
corner of the screen. After ``VIEW``, they count from the view's upper-left
corner instead, and after ``VIEW SCREEN`` they stay on the screen's. With
``WINDOW``, they are in the window's units. A fraction is rounded the way the
dialect rounds a whole number: down in dialect 4, and to the nearest in
dialect 5.

``STEP (x offset, y offset)`` is a point relative to the last point
referenced. After a ``PAINT`` statement, the last referenced point is x
start,y start, even when nothing is painted.

``PAINT`` must start on a non-border point inside the view; otherwise,
``PAINT`` has no effect, and no error occurs. The paint stays inside the view.

paint attribute is the palette slot to paint in, as `Color`_ describes, from 0
to 255. A slot past the last one of the mode's depth paints in the last slot.
When paint attribute is left out, ``PAINT`` paints in the drawing color that
``COLOR`` sets. When paint attribute is a string, it is a tile, as described
below.

border attribute is the palette slot of the figure's border, from 0 to 255.
The paint goes out until it meets pixels of this slot. A slot past the last
one is the last slot. When border attribute is left out, it is the paint
attribute, or with a tile, the drawing color.

bckgrnd attribute is a string. Its first byte is the background byte, which
tiling uses as described below. When bckgrnd attribute is left out, or is
``""``, the background byte is ``CHR$(0)``. With a numeric paint attribute,
bckgrnd attribute has no effect.

To leave out paint attribute or border attribute and give a later argument,
keep its comma, as in ``PAINT (50,50),,2``.

``PAINT`` tiling is similar to ``LINE`` styling. When paint attribute is a
string, it is a tile from 1 to 64 bytes long. Each byte of the tile is one
byte of screen memory: 8 pixels at 1 bit a pixel, 4 pixels at 2 bits, and 2
pixels at 4 bits. The leftmost pixel is in the top bits of the byte, and each
pixel's bits are its palette slot. At 2 bits, for example, ``CHR$(&H55)`` is 4
pixels of slot 1, and ``CHR$(&H1B)`` is slots 0, 1, 2, and 3 from left to
right.

Each byte of the tile is aligned along the y axis, such that row y is painted
with byte y MOD tile_length of the tile, where the first byte is byte 0. y is
the row on the screen, counted from the top of the screen even after
``VIEW``, and the tile's bytes line up with the bytes of screen memory. This
is done so that the tile pattern is replicated uniformly over the entire
screen (as if a ``PAINT (0,0)`` were used).

``PAINT`` stops going up or down at a row that it would not change, where the
pixels already are what the paint makes them. bckgrnd attribute specifies the
background tile byte to skip when checking for this: a row whose tile byte is
the background byte is painted through, though it already matches. For
example, at 2 bits, the tile ``CHR$(&H55)+CHR$(&HAA)``, rows of slot 1 and
slot 2, can't be painted over an area of slot 1 without bckgrnd attribute,
because the rows of slot 1 already match and ``PAINT`` stops at them. With
``CHR$(&H55)`` as bckgrnd attribute, the rows of slot 1 are painted through.
When bckgrnd attribute is given, no more than two bytes in a row of the tile
may be the background byte.

``PAINT`` keeps a list of the runs of pixels still to paint, 8 bytes a run, in
BASIC's free memory. Painting jagged edges or very complex figures may result
in an ``Out of memory`` error, and what was painted before it stays. The
memory is free again after ``PAINT``. Ctrl-C stops ``PAINT``.

These give an error, and nothing is painted:

- ``PAINT`` with no graphics mode on: ``Illegal function call``.
- A paint attribute or border attribute less than 0 or more than 255:
  ``Illegal function call``, or ``Overflow`` outside -32768 to 32767.
- A tile of no bytes, or of more than 64: ``Illegal function call``.
- A string for border attribute: ``Type mismatch``.
- A number for bckgrnd attribute: ``Illegal function call``.
- Three or more bytes in a row of the tile that are the background byte given
  in bckgrnd attribute: ``Illegal function call``.
- A comma at the end, as in ``PAINT (5,5),1,,``: ``Missing operand``.
- A comma in place of bckgrnd attribute, as in ``PAINT (5,5),1,2,,``:
  ``Syntax error``.

**Examples:**

.. code-block:: text

   SCREEN 2
   LINE (0,0)-(100,150),2,B
   PAINT (50,50),1,2

Fills in the box drawn in slot 2 with slot 1.

.. code-block:: text

   SCREEN 2
   CIRCLE (160,120),50,3
   PAINT (160,120),CHR$(&H66)+CHR$(&H99),3

Fills in the circle with a checkerboard of single pixels of slots 1 and 2.

.. code-block:: text

   SCREEN 2
   LINE (0,0)-(100,60),1,BF
   LINE (0,0)-(100,60),3,B
   PAINT (50,31),CHR$(&H55)+CHR$(&HAA),3,CHR$(&H55)

Paints rows of slot 1 and slot 2 over the box of slot 1. Without
``CHR$(&H55)`` as bckgrnd attribute, only the row it starts on would change.

Built this way:

- A background of ``""`` is ``CHR$(0)``.
- Background rows are painted through while fewer than 255 unchanged rows lead
  to them. The cap stops the paint; GW-BASIC's rule is not in its source.
- Within a ``VIEW`` whose left edge is not on a whole byte, the paint reaches
  the border. GW-BASIC leaves gaps there.

Cost: 10 resident bytes, 1,045 bytes in the drawing code. ``DRAW``'s ``P`` uses
it too.

VIEW, WINDOW, and PMAP
======================

**VIEW**

**Purpose:** To make a box on the screen the view: the part of the screen
that graphics are drawn in.

**Syntax:**

.. code-block:: text

   VIEW [[SCREEN] (x1,y1)-(x2,y2) [,[fill][,border]]]

**Comments:**

``VIEW`` with no arguments makes the whole screen the view.

(x1,y1) and (x2,y2) are opposite corners of the view. They are pixels on the
screen, counted from its upper-left corner, whatever ``VIEW`` or ``WINDOW``
came before. A fraction is rounded the way the dialect rounds a whole number:
down in dialect 4, and to the nearest in dialect 5. The corners must be on
the screen: x from 0 to the screen's width less 1, and y from 0 to its height
less 1. The x and y coordinate pairs are sorted, with the smallest values
placed first. x1 cannot equal x2, and y1 cannot equal y2. The view includes
the rows and columns of its corners.

Without ``SCREEN``, points are plotted relative to the view: x1 and y1 are
added to the x and y coordinates before the point is plotted, so ``PSET
(0,0)`` sets the view's upper-left pixel. With ``SCREEN``, points are plotted
on the screen's coordinates. Either way, only points within the view are
plotted, and ``POINT`` gives -1 for a point outside it.

fill is the palette slot to fill the view with, as `Color`_ describes, from 0
to the last slot of the mode's depth. The fill covers the whole view, its
edges included. When fill is left out, the view is not filled.

border is the palette slot of a line drawn round the view, one pixel outside
it, from 0 to the last slot of the mode's depth. The parts of the border off
the screen are not drawn. When border is left out, no border is drawn. If
fill is left out, two commas must be used before border.

After ``VIEW``, the last point referenced is the view's center: half of x2-x1
and half of y2-y1, rounded up, counted from the view's corner. After ``VIEW
SCREEN``, and ``VIEW`` alone, it is the screen's center, such as 160,120 in a
320x240 mode. A window set by ``WINDOW`` stays, and is mapped onto the new
view, or after ``VIEW SCREEN`` and ``VIEW`` alone onto the whole screen.

While a view is set, ``CLS`` clears only the view, and leaves the text. To
clear the whole screen, use ``VIEW`` alone first, or ``CLS 0``. ``SCREEN``
with a mode makes the whole screen the view again.

These give an error, and nothing is drawn or changed:

- ``VIEW`` with no graphics mode on: ``Illegal function call``.
- A corner off the screen, or x1 equal to x2, or y1 equal to y2: ``Illegal
  function call``.
- A fill or border past the last slot, or below 0: ``Illegal function call``.
- A corner outside -32768 to 32767: ``Overflow``.
- A comma after the last argument, as in ``VIEW (0,0)-(9,9),1,``: ``Missing
  operand``.
- A string for any argument: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 2
   VIEW (40,30)-(279,209),1,3
   PSET (0,0),2

Makes a box of 240 by 180 pixels the view, fills it with slot 1, draws a
border round it in slot 3, and sets the view's upper-left pixel, at 40,30 on
the screen, to slot 2.

.. code-block:: text

   VIEW SCREEN (40,30)-(279,209)
   LINE (0,0)-(319,239),2

Draws a line from corner to corner of the screen, of which only the part in
the view is drawn.

**WINDOW**

**Purpose:** To draw lines, graphics, and objects in space not bounded by the
physical limits of the screen.

**Syntax:**

.. code-block:: text

   WINDOW [[SCREEN] (x1,y1)-(x2,y2)]

**Comments:**

(x1,y1) and (x2,y2) are coordinates defined by the program, called the world
coordinates. They may be any single-precision numbers. A double-precision
number is rounded to the nearest single-precision number. They define the
world coordinate space that graphics statements map into the view, as
defined by the ``VIEW`` statement.

The ``WINDOW`` statement sorts the x and y argument pairs into ascending
order, so ``WINDOW (50,50)-(10,10)`` is ``WINDOW (10,10)-(50,50)``. x1 cannot
equal x2, and y1 cannot equal y2.

Without ``SCREEN``, ``WINDOW`` inverts the y coordinate: (x1,y1) is the
lower-left corner of the view and (x2,y2) the upper-right, so y goes up, as
in Cartesian coordinates. With ``SCREEN``, the coordinates are not inverted:
(x1,y1) is the upper-left corner and (x2,y2) the lower-right.

The window's corners land on the view's corner pixels, or after ``VIEW
SCREEN`` on the screen's. A point between them maps in proportion, where w
is the view's width less 1 and h its height less 1. x is (x-x1)*w/(x2-x1)
pixels from the left edge. y is (y2-y)*h/(y2-y1) pixels down from the top
edge, or (y-y1)*h/(y2-y1) with ``SCREEN``. The pixel is rounded the way the
dialect rounds a whole number: down in dialect 4, and to the nearest in
dialect 5.

After ``WINDOW``, the points in parentheses of ``PSET``, ``PRESET``,
``POINT``, ``LINE``, ``CIRCLE``, ``PAINT``, ``GET``, and ``PUT`` are in world
coordinates. ``STEP`` offsets are in world coordinates too, from the last
point referenced. ``VIEW``'s corners and ``DRAW``'s moves stay in pixels. A
point that maps outside -32768 to 32767 pixels gives ``Overflow``.

``WINDOW`` leaves the last point referenced where it is on the screen.
``POINT(2)`` and ``POINT(3)`` give it in the new world coordinates.

``WINDOW`` with no arguments ends the window: coordinates are pixels again,
and the view and the last point stay as they are. ``SCREEN`` with a mode also
ends the window. ``VIEW`` keeps it.

These give an error, and nothing is changed:

- ``WINDOW`` with no graphics mode on: ``Illegal function call``.
- x1 equal to x2, or y1 equal to y2: ``Illegal function call``.
- A string for any argument: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 2
   WINDOW (0,-1)-(6.283,1)
   FOR X=0 TO 6.283 STEP .01:PSET (X,SIN(X)):NEXT

Draws one cycle of a sine wave across the screen, with y going up.

.. code-block:: text

   WINDOW SCREEN (0,0)-(100,100)
   LINE (10,10)-(90,90),3,B

Draws a box whose sides are about a tenth of the way in from the screen's
edges, with coordinates that count from 0 to 100 across and down.

**PMAP**

**Purpose:** To map expressions to world or physical coordinates.

**Syntax:**

.. code-block:: text

   PMAP(exp,function)

**Comments:**

exp is a numeric variable or expression, taken as a single-precision number.

function is 0 to 3:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - function
     - Maps
   * - 0
     - A world x to the physical x, a whole number.
   * - 1
     - A world y to the physical y, a whole number.
   * - 2
     - A physical x to the world x, a single-precision number.
   * - 3
     - A physical y to the world y, a single-precision number.

A physical coordinate is in pixels, counted from the view's upper-left corner,
or after ``VIEW SCREEN`` from the screen's. It is the coordinate a graphics
statement would use with no window. Functions 0 and 1 round the way the
dialect rounds a whole number, as ``WINDOW`` describes.

``PMAP`` is used with ``WINDOW`` and ``VIEW`` to translate coordinates. With
no window, ``PMAP`` gives exp rounded the way the dialect rounds a whole
number, for every function. ``PMAP`` does not move the last point referenced.

These give an error:

- ``PMAP`` with no graphics mode on: ``Illegal function call``.
- A function outside 0 to 3: ``Illegal function call``, or ``Overflow``
  outside -32768 to 32767.
- A result of function 0 or 1, or exp with no window, outside -32768 to
  32767: ``Overflow``.
- A string for either argument: ``Type mismatch``.

**Examples:**

.. code-block:: text

   SCREEN 2
   WINDOW (0,0)-(1,1)
   PRINT PMAP(.5,0);PMAP(0,1)

Prints 160 and 239 in dialect 5, or 159 and 239 in dialect 4: the pixel
column of the window's middle, and the pixel row of its bottom edge.

.. code-block:: text

   PRINT PMAP(319,2)

With the same window, prints 1, the world x of the screen's last column.

Cost: 29 resident bytes: 9 for ``VIEW``, 11 for ``WINDOW``, and 9 for ``PMAP``.
In the drawing code, 375 bytes for ``VIEW``, 204 for ``WINDOW``, 74 for the
corner reader they share, and 82 for ``PMAP``. ``VIEW``'s border is drawn by
``LINE``'s box code. ``WINDOW`` and ``PMAP`` also use 105 bytes of
floating-point code that ``LINE``, ``CIRCLE``, and ``DRAW`` share.

DRAW
====

**Purpose:** To draw a figure.

**Syntax:**

.. code-block:: text

   DRAW string expression

**Comments:**

string expression is a string of commands. The ``DRAW`` statement combines
most of the capabilities of the other graphics statements into an object
definition language called Graphics Macro Language (GML). A GML command is a
letter, or the two letters ``TA``, optionally followed by one or more
arguments. Spaces are skipped, and lower case is the same as upper case. An
empty string draws nothing.

The commands move a pen, the current graphics position. ``DRAW`` starts the
pen at the last point referenced, which a new mode puts at the center of the
screen. The pen's place becomes the last point referenced, so ``POINT(0)`` and
``POINT(1)`` give it after a ``DRAW``.

Lines are drawn solid, in the ``DRAW`` color, and the parts off the view are
not drawn. ``DRAW`` starts in the color that the last ``PSET``, ``PRESET``,
``LINE``, ``CIRCLE``, or ``PAINT`` used (after a ``PAINT`` with a tile, the
drawing color), or the last slot after a new mode. ``C`` and ``P`` change it,
and it lasts after the ``DRAW``. ``COLOR`` does not change it, and ``CLS``
puts it back to the drawing color.

Movement commands:

Each of the following movement commands moves the pen from its place, and
draws a line from there to where it ends. They move for a distance of scale
factor * n, where the default for n is 1; thus, they move one pixel if n is
omitted and the default scale factor is used. n is omitted when the string
ends or a letter follows. A negative n moves the other way. The distance is
cut to whole pixels, toward 0, and then turned by the angle that ``A`` or
``TA`` sets.

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Command
     - Moves
   * - ``Un``
     - up
   * - ``Dn``
     - down
   * - ``Ln``
     - left
   * - ``Rn``
     - right
   * - ``En``
     - diagonally up and right
   * - ``Fn``
     - diagonally down and right
   * - ``Gn``
     - diagonally down and left
   * - ``Hn``
     - diagonally up and left

This command moves as specified by the following argument:

``Mx,y``
   Move absolute or relative. If x is preceded by a + or -, x and y are added
   to the pen's place, and connected to it by a line. These are scaled and
   turned as the other movement commands are. Otherwise, a line is drawn to
   the point x,y from the pen's place. That point is in pixels from the
   upper-left corner of the screen, even after ``VIEW`` or ``WINDOW``, and
   ``S``, ``A``, and ``TA`` do not change it.

The following prefix commands may precede any of the above movement commands:

``B``
   Move, but plot no points.

``N``
   Move, but return to original position when done. The line is drawn.

The following commands are also available:

``An``
   Set angle n. n may range from 0 to 3, where 0 is 0°, 1 is 90°, 2 is 180°,
   and 3 is 270°. It is the same as ``TA0``, ``TA90``, ``TA180``, or
   ``TA270``.

``TAn``
   Turn angle n. n can be any value from -360 to 360. If n is positive, it
   turns the angle counterclockwise. If n is negative, it turns clockwise. The
   angle replaces the one set before, so ``TA0`` takes the turn away.

``Cn``
   Set color n: the palette slot to draw in, as `Color`_ describes. ``C``
   takes the low byte of n, 0 to 255, and a slot past the last one of the
   mode's depth is the last slot.

``Sn``
   Set scale factor. n may range from 1 to 255. n is divided by 4 to derive
   the scale factor. The scale factor is multiplied by the distances given
   with ``U``, ``D``, ``L``, ``R``, ``E``, ``F``, ``G``, ``H``, or relative
   ``M`` commands to get the actual distance traveled. The default for ``S``
   is 4.

``Xstring;``
   Execute substring. This command executes a second substring from a
   string, much like ``GOSUB``. One string executes another, which executes a
   third, and so on. string is the name of a string variable, or of an
   element of a string array, whose value is a string of commands. The
   semicolon must be used. An empty string does nothing.

``Ppaint,boundary``
   Paints from the pen, as ``PAINT`` does. paint is the color to fill with,
   and boundary is the border color (outline). Both are read as ``C`` reads
   its n. You must specify values for both paint and boundary. ``P`` does not
   paint tiles. From a pen off the view or on the border, nothing is painted.
   ``P`` does not move the pen, and paint becomes the ``DRAW`` color.

A turn can leave the pen between pixels. The pen keeps its exact place, and
each point drawn is the nearest pixel, a half going to the larger number. The
exact place lasts from one ``DRAW`` to the next, until another statement sets
the last point. ``S``, ``A``, and ``TA`` last until a new mode.

Numeric arguments:

Numeric arguments can be constants like ``123`` or ``=variable;``, where
variable is the name of a numeric variable. When you use the second syntax,
``=variable;``, the semicolon must be used. A semicolon after a constant ends
it, and is skipped.

A constant is digits, after any + or - signs, up to 65535. It is a 16-bit
whole number: 32768 to 65535 are the same as -32768 to -1, so ``R65535``
moves one pixel left. variable may be an array element, with
subscripts that are numbers or variable names. Its value is rounded the way
the dialect rounds a whole number: down in dialect 4, and to the nearest in
dialect 5. A sign may come before the ``=``, as in ``U-=N;``.

These give an error. The commands before the error in the string are carried
out:

- ``DRAW`` with no graphics mode on: ``Illegal function call``.
- A constant past 65535: ``Illegal function call``.
- A number for string expression: ``Type mismatch``.
- A letter that is not a command, or a comma between commands, as in
  ``"R2,R1"``: ``Illegal function call``.
- ``A``, ``C``, ``S``, or ``TA`` with no n, ``M`` without both x and y, or
  ``P`` without both numbers: ``Illegal function call``.
- ``S`` outside 1 to 255, ``A`` outside 0 to 3, or ``TA`` outside -360 to
  360: ``Illegal function call``.
- A move that takes the pen past -32768 to 32767: ``Illegal function call``.
  The pen stays where it was.
- ``X`` or ``=`` without a name and a semicolon after it: ``Illegal function
  call``.
- ``X`` with a numeric variable, or ``=`` with a string variable: ``Type
  mismatch``.
- ``=`` with a value outside -32768 to 32767: ``Overflow``.
- An expression after ``=``, as in ``=Q(J+1);``: ``Syntax error``.
- ``X`` nested too deep, as in a string that executes itself: ``Out of
  memory``.
- ``P`` with no page of memory free for its list of runs: ``Out of memory``.

``DRAW`` draws the same pixels as GW-BASIC 3.23, except for moves turned by
other than 0° or 180°, which GW-BASIC corrects for the aspect of its pixels.

**Examples:**

.. code-block:: text

   SCREEN 2
   DRAW "BM60,125E100F100L199"

Draws a triangle in the drawing color.

.. code-block:: text

   SCREEN 2
   FOR A=0 TO 330 STEP 30:DRAW "TA=A;NU40":NEXT

Draws 12 lines out from the pen, like the spokes of a wheel, with the pen back
at the center after each.

.. code-block:: text

   SCREEN 5
   DRAW "BM100,50C3R40D40L40U40BM120,70P1,3"

Draws a square in slot 3, and paints its inside in slot 1.

Built this way:

- ``X`` and ``=`` take a name. GW-BASIC also takes ``VARPTR$``, which this
  BASIC doesn't have.
- Turned moves are not corrected for aspect, since pixels are square.
- 1/16384 is added before rounding a turned move, so that ``TA120 R1`` rounds
  the right way.
- A pen past -32768 to 32767 is Illegal function call. GW-BASIC is not
  consistent there.
- ``P`` never moves strings to make room, since that could move the string
  being drawn, so it gives Out of memory when no page is free.
- Not handled: ``=`` or ``X`` with an array that was never dimensioned, in a
  nearly full memory, could move the string being drawn.

Cost: 9 resident bytes. 1,086 bytes in the drawing code in dialect 5, 1,027 in dialect 4: 656
for the commands, 263 for the string reader, and 167 (dialect 4: 108) for ``X`` and
``=``.

GET and PUT
===========

``GET`` and ``PUT`` each have two forms: the graphics form here, and the file
form on the BASIC page. A ``(`` or ``STEP`` after the keyword makes it the
graphics form. Anything else makes it the file form.

**GET**

**Purpose:** To transfer graphics images from the screen.

**Syntax:**

.. code-block:: text

   GET [STEP] (x1,y1)-[STEP] (x2,y2),array name

**Comments:**

x1,y1 and x2,y2 are opposite corners of a box, in either order. The box is
defined the same way as the box that ``LINE`` draws with ``,B``. The corners
are whole numbers, counted in pixels from the upper-left corner of the screen.
After ``VIEW``, they count from the view's upper-left corner instead, and
after ``VIEW SCREEN`` they stay on the screen's. With ``WINDOW``, they are in
the window's units. A fraction is rounded the way the dialect rounds a whole
number: down in dialect 4, and to the nearest in dialect 5. The whole box must
lie in the view.

``STEP`` before x1,y1 counts from the last point, and ``STEP`` before x2,y2
counts from x1,y1. After a ``GET`` statement, the last point is x2,y2.

array name is the name of the array that the image is stored in, with no
subscript. It is used simply as a place to hold the image, and can be of any
type except string. It must be dimensioned large enough to hold the entire
image. The image is stored from the array's first element.

``GET`` reads the page drawn on, and stores the image in this format:

- 2 bytes: the width in bits, the pixels times the bits a pixel.
- 2 bytes: the height in rows.
- The rows, from the top.

The data for each row of pixels is left-justified on a byte boundary: the
leftmost pixel is in the top bits of the first byte. At 2 and 4 bits a pixel,
the pixels are packed, four or two to a byte. If less than a multiple of eight
bits is stored, the rest of the byte is filled out with zeros. The required
array size in bytes is as follows, with x and y the box's width and height in
pixels:

.. code-block:: text

   4+INT((x*bitsperpixel+7)/8)*y

The bytes-per-element of an array are 2 for integer, 4 for single-precision,
and 8 for double-precision. Every element of the array counts toward its
size.

The contents of the array after a ``GET`` are meaningless when read directly,
unless the array is of type integer. With ``OPTION BASE 0``, the default, an
integer array holds the width in element 0 and the height in element 1. Each
element after them holds two bytes of the rows: the first byte in its low
byte, and the next in its high byte. These are the same numbers as in
GW-BASIC.

These give an error, and nothing is stored:

- ``GET`` with no graphics mode on: ``Illegal function call``.
- A box that is not wholly in the view: ``Illegal function call``.
- An array that was never dimensioned, or one too small for the image:
  ``Illegal function call``.
- A string array: ``Type mismatch``.

These are ``Syntax error``:

- A subscript after the array's name, as in ``GET (0,0)-(4,2),A%(10)``.
- A file number in parentheses, as in ``GET (F),1``, since the ``(`` makes it
  the graphics form. Write the file number without parentheses.

**PUT**

**Purpose:** To transfer graphics images to the screen.

**Syntax:**

.. code-block:: text

   PUT [STEP] (x,y),array[,action verb]

**Comments:**

(x,y) are the coordinates of the top-left corner of the image to be
transferred. They are read as ``GET``'s corners are. ``STEP`` counts from the
last point. After a ``PUT`` statement, the last point is x,y.

array is the name of an array that holds an image in ``GET``'s format, with
no subscript. ``PUT`` takes the image's width and height from the array's
first 4 bytes. The width in bits is divided by the bits a pixel of the mode
that is on, so an image got at one depth can be put at another, though its
pixels are read at the new depth. The image's size is in pixels, even with
``WINDOW``. The whole image must lie in the view, and the array must be large
enough to hold it.

action verb is ``PSET``, ``PRESET``, ``AND``, ``OR``, or ``XOR``. It is used
to interact the transferred image with the image already on the page drawn
on. Each pixel's bits are joined with the bits of the pixel under it:

- ``PSET`` transfers the data onto the screen verbatim.
- ``PRESET`` is the same as ``PSET`` except that an inverse image is
  produced: a pixel of color c is put as the last slot minus c.
- ``AND`` keeps the bits that are set both in the image and on the screen.
- ``OR`` superimposes the image onto the existing image.
- ``XOR`` inverts the bits on the screen where bits are set in the image.

When the action verb is left out, it is ``XOR``. When an image is put with
``XOR`` twice at the same place, the picture under it is back as it was. An
object can be moved around the screen this way without erasing the
background: put it, put it again at the same place to remove it, and put it
at the new place.

``GET`` and ``PUT`` give the same results as GW-BASIC 3.23, at 1 and 2 bits.

These give an error, and nothing is drawn:

- ``PUT`` with no graphics mode on: ``Illegal function call``.
- An image that is not wholly in the view: ``Illegal function call``.
- An array that was never dimensioned, or one too small for the width and
  height in its first 4 bytes: ``Illegal function call``.
- A width or height of 0 in the array: ``Illegal function call``.
- A string array: ``Type mismatch``.
- An action verb other than the five, or a comma after the last argument, as
  in ``PUT (10,10),A%,``: ``Syntax error``.

**Examples:**

.. code-block:: text

   SCREEN 2
   DIM A%(19)
   CIRCLE (5,5),4,3
   GET (0,0)-(9,11),A%
   PUT (100,100),A%,PSET

Draws a circle, stores the 10 by 12 box round it in ``A%``, which needs
4+INT((10*2+7)/8)*12 or 40 bytes, and puts a copy at 100,100.

.. code-block:: text

   PRINT A%(0);A%(1)

Prints 20 and 12: the width in bits, 10 pixels at 2 bits a pixel, and the
height.

.. code-block:: text

   FOR X=0 TO 300:PUT (X,150),A%:PUT (X,150),A%:NEXT

Moves the circle across the screen with ``XOR``. The second ``PUT`` removes
the first, and leaves the picture under it as it was.

Built this way:

- ``PUT`` checks that the array is big enough. GW-BASIC reads past its end.
- ``PUT`` with a comma at the end is a Syntax error. GW-BASIC puts nothing.
- A width in bits that isn't a whole number of pixels puts whole pixels only.

Cost: 17 resident bytes, and 701, 720, and 735 bytes in the drawing code at 1,
2, and 4 bits a pixel.

Keyboard
========

**KEYBOARD(n)**

**Purpose:** To return whether a key is down.

**Syntax:**

.. code-block:: text

   KEYBOARD(n)

**Comments:**

n is the keycode of a key: its USB HID usage number, as the RIA's key map
lists it under :ref:`Keyboard <ria-keyboard>` on the RIA page. A keycode is
a place on the keyboard, not a letter, so ``KEYBOARD(4)`` is the key in the A
position on every layout. n is 0 to 255. A fraction is rounded the way the
dialect rounds a whole number: down in dialect 4, and to the nearest in
dialect 5.

``KEYBOARD(n)`` returns -1 while the key is down, and 0 while it is up. Four
numbers are not keys. ``KEYBOARD(0)`` is -1 while no key is down, so it sees
any key go down, even Shift, Control, or Alt. ``KEYBOARD(1)``,
``KEYBOARD(2)``, and ``KEYBOARD(3)`` are -1 while the Num Lock, Caps Lock,
and Scroll Lock lights are on.

``KEYBOARD(n)`` reads the key map as it is at that moment, and never waits.
It works with no graphics mode on, and with no VGA. ``INKEY$`` reads the
characters that keys make, from the console, where ``KEYBOARD(n)`` reads the
keys themselves.

These give an error:

- n outside 0 to 255: ``Illegal function call``, or ``Overflow`` outside
  -32768 to 32767.
- A string for n: ``Type mismatch``.
- ``KEYBOARD`` with no ``(n)``: ``Syntax error``.

**Examples:**

.. code-block:: text

   10 IF KEYBOARD(44) THEN PRINT "FIRE"
   20 GOTO 10

Prints ``FIRE`` over and over while the space bar, keycode 44, is held down.

.. code-block:: text

   10 IF KEYBOARD(0) THEN 10

Waits until any key goes down.

**ON KEYBOARD GOSUB**

**Purpose:** To create an event trap line number for a key going down.

**Syntax:**

.. code-block:: text

   ON KEYBOARD GOSUB line number

**Comments:**

line number is the first line of the subroutine that runs when a key goes
down. A line number of 0 takes the subroutine away. While ``KEYBOARD`` is on,
a key that goes down with no subroutine is remembered, and its trap runs when
``ON KEYBOARD`` gives a line again.

``ON KEYBOARD`` sets one trap for every key. A key that goes down traps,
even while other keys are held. A key that comes back up does not trap, and
neither does a lock light. Keys that go down before the next statement give
one trap. The subroutine reads ``KEYBOARD(n)`` to see which keys are down.

``ON KEYBOARD`` leaves ``KEYBOARD`` on, off, or stopped as it was. Trapping
starts at ``KEYBOARD ON``, and runs as `The Interrupt`_ describes.

The key map is compared once a frame, in the interrupt, so with no VGA no
key is trapped. A key that goes down while a statement runs, such as an
``INPUT`` that waits for a reply, traps before the next statement.

These give an error, and nothing is changed:

- A line that isn't in the program: ``Undefined line number``.
- ``ON KEYBOARD GOTO``: ``Syntax error``.

With a parenthesis after it, ``KEYBOARD`` is the function, not the trap: ``ON
KEYBOARD(n)+1 GOTO`` is an ordinary ``ON n GOTO``.

**KEYBOARD ON, KEYBOARD OFF, and KEYBOARD STOP**

**Purpose:** To start, end, and hold the trapping of keys.

**Syntax:**

.. code-block:: text

   KEYBOARD ON
   KEYBOARD OFF
   KEYBOARD STOP

**Comments:**

``KEYBOARD ON`` is required to start trapping. While ``KEYBOARD`` is on, a
key that goes down is remembered, and when ``ON KEYBOARD`` has given a line,
BASIC performs a GOSUB to it before the next statement. A key that is
already down when ``KEYBOARD ON`` starts trapping is not trapped.

When ``KEYBOARD OFF`` is executed, no trapping occurs and no keys are
remembered. While ``KEYBOARD`` is off, the interrupt doesn't read the key
map.

When ``KEYBOARD STOP`` is executed, no trapping occurs, but a key that goes
down is remembered, so the trap runs as soon as ``KEYBOARD ON`` is executed.

``KEYBOARD ON``, ``KEYBOARD OFF``, and ``KEYBOARD STOP`` work with no
graphics mode on. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and a
change to the program's lines turn ``KEYBOARD`` off and take its subroutine
away.

These give a ``Syntax error``:

- ``KEYBOARD`` with anything but ``ON``, ``OFF``, or ``STOP`` after it.
- Anything after ``ON``, ``OFF``, or ``STOP``, as in ``KEYBOARD ON 1``.

**Examples:**

.. code-block:: text

   10 ON KEYBOARD GOSUB 100:KEYBOARD ON
   20 GOTO 20
   100 IF KEYBOARD(41) THEN END
   110 PRINT "KEY":RETURN

Prints ``KEY`` each time a key goes down, and ends when the key is Escape,
keycode 41.

.. code-block:: text

   200 KEYBOARD STOP:GOSUB 1000:KEYBOARD ON

Holds the trap while the subroutine at line 1000 runs. A key that goes down
meanwhile traps at ``KEYBOARD ON``.

Cost: 52 resident bytes for ``KEYBOARD(n)``. The traps of the keyboard, the
gamepads, and the tablet share their code, which `The Interrupt`_ counts.

Gamepads
========

**GAMEPAD(p, o)**

**Purpose:** To return a byte of a gamepad's state.

**Syntax:**

.. code-block:: text

   GAMEPAD(p, o)

**Comments:**

p is the player, 1 to 4. o is the offset of a byte in that player's record,
0 to 9, as the table under :ref:`Gamepads <ria-gamepads>` on the RIA page
lists it: the d-pad, the sticks' direction bits, the two button bytes, the
two analog sticks, and the two analog triggers. Fractions are rounded the way
the dialect rounds a whole number.

Offsets 4 to 7, the analog sticks, return -128 to 127. The rest return 0 to
255. Test a bit with ``AND``: ``GAMEPAD(1,2) AND 1`` is the A button of the
first gamepad. ``GAMEPAD(p,0) AND 128`` is not 0 while gamepad p is
connected.

``GAMEPAD(p, o)`` reads the gamepad as it is at that moment, and never
waits.

These give an error:

- p outside 1 to 4, or o outside 0 to 9: ``Illegal function call``.
- A string: ``Type mismatch``.
- ``GAMEPAD`` with no ``(p, o)``, or with one number: ``Syntax error``.

**Example:**

.. code-block:: text

   10 X=GAMEPAD(1,4)
   20 IF GAMEPAD(1,0) AND 4 THEN X=-128
   30 IF GAMEPAD(1,0) AND 8 THEN X=127
   40 PRINT X:GOTO 10

Prints the first gamepad's left stick from -128 at the left to 127 at the
right, with the d-pad's left and right taking over while they are held.

**ON GAMEPAD GOSUB**

**Purpose:** To create an event trap line number for a gamepad button going
down.

**Syntax:**

.. code-block:: text

   ON GAMEPAD GOSUB line number

**Comments:**

``ON GAMEPAD`` sets one trap for all four gamepads. A button or a direction
of the d-pad that goes down on any of them traps, even while others are
held. The buttons of the triggers, L2 and R2, trap too. The sticks never
trap, and neither does a button that comes back up. Buttons that go down
before the next statement give one trap. The subroutine reads
``GAMEPAD(p, o)`` to see which are down.

A line number of 0 takes the subroutine away. ``ON GAMEPAD`` leaves
``GAMEPAD`` on, off, or stopped as it was. Trapping starts at ``GAMEPAD
ON``, and runs as `The Interrupt`_ describes. The gamepads are compared once
a frame, in the interrupt, so with no VGA no button is trapped.

These give an error, and nothing is changed:

- A line that isn't in the program: ``Undefined line number``.
- ``ON GAMEPAD GOTO``: ``Syntax error``.

With a parenthesis after it, ``GAMEPAD`` is the function, not the trap: ``ON
GAMEPAD(p, o)+1 GOTO`` is an ordinary ``ON n GOTO``.

**GAMEPAD ON, GAMEPAD OFF, and GAMEPAD STOP**

**Purpose:** To start, end, and hold the trapping of gamepad buttons.

**Syntax:**

.. code-block:: text

   GAMEPAD ON
   GAMEPAD OFF
   GAMEPAD STOP

**Comments:**

These work as ``KEYBOARD ON``, ``KEYBOARD OFF``, and ``KEYBOARD STOP`` do,
for the buttons of the gamepads. A button that is already down when ``GAMEPAD
ON`` starts trapping is not trapped. While ``GAMEPAD`` is off, the interrupt
doesn't read the gamepads. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``,
``CHAIN``, and a change to the program's lines turn ``GAMEPAD`` off and take
its subroutine away.

**Example:**

.. code-block:: text

   10 ON GAMEPAD GOSUB 100:GAMEPAD ON
   20 GOTO 20
   100 IF GAMEPAD(1,2) AND 1 THEN PRINT "JUMP"
   110 RETURN

Prints ``JUMP`` each time the first gamepad's A button goes down.

Cost: 79 resident bytes for ``GAMEPAD(p, o)``.

Tablet
======

**TABLET(c, o)**

**Purpose:** To return where a contact of the tablet is, and its buttons.

**Syntax:**

.. code-block:: text

   TABLET(c, 0)
   TABLET(c, 1)
   TABLET(c, 2)

**Comments:**

c is the contact, 0 to 7, as :ref:`Tablet <ria-tablet>` on the RIA page
describes them. A mouse or a pen is contact 0, and a touchscreen uses one
contact for each finger.

``TABLET(c, 0)`` returns the contact's flags, 0 to 255: 1 for the left
button, 2 the right, 4 the middle, 8 back, 16 forward, and 128 for hover.
The tip of a pen and a finger on a touchscreen are the left button. Test a
flag with ``AND``.

``TABLET(c, 1)`` and ``TABLET(c, 2)`` return x and y, in pixels on the
canvas, 0 to 4095. The RIA can write a new position while BASIC reads the
old one, so ``TABLET(c, 0)`` reads the contact's flags and position
together, and keeps them. ``TABLET(c, 1)`` and ``TABLET(c, 2)`` return the
position that ``TABLET(c, 0)`` kept. Read ``TABLET(c, 0)`` first, every
time, then x and y. Without it, x and y are whatever was kept last.

These give an error:

- c outside 0 to 7, or o outside 0 to 2: ``Illegal function call``.
- A string: ``Type mismatch``.
- ``TABLET(c)`` with c 0 to 7 and no o: ``Syntax error``.

**Example:**

.. code-block:: text

   10 SCREEN 5
   20 IF (TABLET(0,0) AND 1)=0 THEN 20
   30 PSET (TABLET(0,1),TABLET(0,2)),15
   40 GOTO 20

Draws while the left button is held down.

**TABLET(-1) to TABLET(-4)**

**Purpose:** To return, and set, the pointer's shape, and to return the
scroll wheel.

**Syntax:**

.. code-block:: text

   TABLET(-1)
   TABLET(-2)
   TABLET(-3)
   TABLET(-4)
   TABLET(-1)=n
   TABLET(-2)=n

**Comments:**

``TABLET(-1)`` is the cursor, the shape of the pointer: 0 hides the pointer,
1 is the arrow, and the other values are the ``TABLET_CURSOR_`` shapes of
:ref:`Tablet <ria-tablet>` on the RIA page. ``TABLET(-2)`` is the status. Its
bit 0, SHARED, lets a click or a drag on the text of the VGA terminal select
and paste text. ``TABLET(-1)=n`` and ``TABLET(-2)=n`` set them, n 0 to 255.
``TABLET(-1)=0`` hides the pointer, so the program can draw its own.

The program's cursor and status apply while a line runs, whether it is typed
or in the program, and while ``INPUT`` reads a reply. While BASIC reads a
line at the prompt, the pointer is the arrow and SHARED is on, so the mouse
works for editing. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and a
change to the program's lines set the cursor back to the arrow and the status
to SHARED.

``TABLET(-3)`` returns how far the scroll wheel turned since it was last
read, and ``TABLET(-4)`` how far the sideways scroll moved, each -128 to 127.
Reading one starts its count again from 0. ``RUN``, ``CLEAR``, and the others
above start both counts from 0. A move of more than 127 steps between two
reads wraps around: 128 steps one way reads as -128, and 129 the other way as
127.

These give an error:

- A number in the parentheses outside -4 to 7: ``Illegal function call``,
  or ``Overflow`` outside -32768 to 32767.
- A second number after -1 to -4: ``Syntax error``.
- ``TABLET(-3)=n``, ``TABLET(-4)=n``, and ``TABLET(c)=n`` with c 0 to 7:
  ``Illegal function call``.
- n outside 0 to 255 in ``TABLET(-1)=n`` and ``TABLET(-2)=n``: ``Illegal
  function call``.

**Example:**

.. code-block:: text

   10 TABLET(-1)=0
   20 Y=Y+TABLET(-3):PRINT Y:GOTO 20

Hides the pointer, and counts the scroll wheel up and down.

**ON TABLET GOSUB**

**Purpose:** To create an event trap line number for a tablet button going
down, or the scroll wheel moving.

**Syntax:**

.. code-block:: text

   ON TABLET GOSUB line number

**Comments:**

``ON TABLET`` sets one trap for the whole tablet. A button that goes down on
any contact traps, and so does a finger that touches a touchscreen. The
scroll wheel and the sideways scroll trap when they move. Moving the
pointer never traps, and neither does hover or a button that comes back up.
Buttons and scrolls before the next statement give one trap.
The subroutine reads ``TABLET`` to see what happened.

A line number of 0 takes the subroutine away. ``ON TABLET`` leaves
``TABLET`` on, off, or stopped as it was. Trapping starts at ``TABLET ON``,
and runs as `The Interrupt`_ describes. The tablet is compared once a frame,
in the interrupt, so with no VGA nothing is trapped.

These give an error, and nothing is changed:

- A line that isn't in the program: ``Undefined line number``.
- ``ON TABLET GOTO``: ``Syntax error``.

With a parenthesis after it, ``TABLET`` is the function, not the trap: ``ON
TABLET(n)+1 GOTO`` is an ordinary ``ON n GOTO``.

**TABLET ON, TABLET OFF, and TABLET STOP**

**Purpose:** To start, end, and hold the trapping of the tablet.

**Syntax:**

.. code-block:: text

   TABLET ON
   TABLET OFF
   TABLET STOP

**Comments:**

These work as ``KEYBOARD ON``, ``KEYBOARD OFF``, and ``KEYBOARD STOP`` do,
for the tablet. A button that is already down when ``TABLET ON`` starts
trapping is not trapped. While ``TABLET`` is off, the interrupt doesn't read
the tablet. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and a change
to the program's lines turn ``TABLET`` off and take its subroutine away.

**Example:**

.. code-block:: text

   10 ON TABLET GOSUB 100:TABLET ON
   20 GOTO 20
   100 IF TABLET(0,0) AND 1 THEN PRINT TABLET(0,1);TABLET(0,2)
   110 RETURN

Prints where the left button goes down.

Cost: 301 resident bytes for ``TABLET(c, o)``, ``TABLET(n)``, and the
cursor and status.

VSYNC
=====

**VSYNC**

**Purpose:** To return the VGA's frame counter.

**Syntax:**

.. code-block:: text

   VSYNC

**Comments:**

``VSYNC`` returns the RIA's VSYNC register, a whole number from 0 to 255. It
goes up by 1 every 1/60 second while the VGA system is connected, at the
start of the time between frames, and after 255 comes 0. With no VGA it does
not change. ``VSYNC`` works with no graphics mode on.

**Example:**

.. code-block:: text

   10 A=VSYNC
   20 IF VSYNC=A THEN 20

Waits until the next frame starts.

**ON VSYNC GOSUB**

**Purpose:** To create an event trap line number for every n frames.

**Syntax:**

.. code-block:: text

   ON VSYNC[(n)] GOSUB line number

**Comments:**

n is the number of frames from one trap to the next, from 1 to 32767. A
fraction is rounded the way the dialect rounds a whole number: down in
dialect 4, and to the nearest in dialect 5. When n is left out, it is 1, and
the trap comes every frame.

line number is the first line of the subroutine. A line number of 0 takes
the subroutine away. While ``VSYNC`` is on, a trap that comes with no
subroutine is remembered, and runs when ``ON VSYNC`` gives a line again.

``ON VSYNC`` starts the count again: the first trap comes n frames later,
and the rest n frames apart. It leaves ``VSYNC`` on, off, or stopped as it
was. Trapping starts at ``VSYNC ON``, and runs as `The Interrupt`_
describes.

The count is taken from the VGA's frame counter, so a frame whose interrupt
is missed is still counted, and the traps do not drift. With no VGA, no
frame is trapped. When the subroutine takes longer than n frames, the next
trap comes as soon as it returns, once, however many traps came due.

These give an error, and nothing is changed:

- n from -32768 to 0: ``Illegal function call``.
- n outside -32768 to 32767: ``Overflow``.
- A string for n: ``Type mismatch``.
- A line that isn't in the program: ``Undefined line number``.
- ``ON VSYNC GOTO``: ``Syntax error``.

**VSYNC ON, VSYNC OFF, and VSYNC STOP**

**Purpose:** To start, end, and hold the trapping of frames.

**Syntax:**

.. code-block:: text

   VSYNC ON
   VSYNC OFF
   VSYNC STOP

**Comments:**

``VSYNC ON`` is required to start trapping. It starts the count again, so
the first trap comes n frames after it. While ``VSYNC`` is on and ``ON
VSYNC`` has given a line, BASIC performs a GOSUB to it every n frames,
before the next statement.

When ``VSYNC OFF`` is executed, no trapping occurs and no trap that comes due
is remembered.

When ``VSYNC STOP`` is executed, no trapping occurs, but the count goes on,
and a trap that comes due is remembered, so it runs as soon as ``VSYNC ON``
is executed.

``VSYNC ON``, ``VSYNC OFF``, and ``VSYNC STOP`` work with no graphics mode on.
``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and a change to the
program's lines turn ``VSYNC`` off and take its subroutine away.

Anything after ``ON``, ``OFF``, or ``STOP``, as in ``VSYNC ON 5``, is a
``Syntax error``.

**Examples:**

.. code-block:: text

   10 ON VSYNC(60) GOSUB 100:VSYNC ON
   20 GOTO 20
   100 PRINT TIME$:RETURN

Prints the time once a second, every 60 frames.

.. code-block:: text

   10 SCREEN 5:X=0
   20 ON VSYNC GOSUB 100:VSYNC ON
   30 GOTO 30
   100 PSET (X,100),3:X=(X+1) MOD 320:RETURN

Sets one pixel a frame, along a line across the 320x200 screen.

Built this way:

- ``VSYNC ON``, ``OFF``, and ``STOP`` work as ``TIMER``'s do, and ``VSYNC ON``
  starts the count again.
- ``ON VSYNC`` with no number is every frame.

Cost: 138 resident bytes.

The Interrupt
=============

BASIC turns on the RIA's interrupt for each frame of the VGA, and for Ctrl-C,
and sets the 6502's IRQ vector. The interrupt counts the frames for ``ON
VSYNC``, writes a new shown page for ``SCREEN`` between frames, and compares
the keyboard, the gamepads, and the tablet for their traps. It reads a device
only while its trap is on or stopped. With no device on and no page to show,
it takes about 100 cycles a frame. ``KEYBOARD`` on adds about 700,
``GAMEPAD`` about 550, and ``TABLET`` about 300. A frame is about 133,000
cycles at 8 MHz, and about 1,666 at the slowest clock, 100 kHz. Reading the
RIA's interrupt register clears Ctrl-C too, so the interrupt keeps it for
BASIC's Ctrl-C check.

BASIC maps the keyboard, the gamepads, and the tablet into XRAM when it
starts, and they stay there. Before a switch of dialect, the interrupt and
the devices are turned off, and the new dialect turns them on again. The
interrupt puts portal 1 back as it found it, so a program's own use of portal
1 is safe.

The event table holds ``TIMER``, ``VSYNC``, ``KEYBOARD``, ``GAMEPAD``,
``TABLET``, and ``PLAY``, which share the code that runs and returns from
their subroutines. Their traps work this way:

- When an event is on and has a line, BASIC checks before every statement
  whether the event has happened. If it has, BASIC performs a GOSUB to the
  line, and the statement runs after the subroutine returns.
- When a trap is made for an event, the trap causes a stop on that event, so
  recursive traps never take place. An event that happens meanwhile is
  remembered.
- The ``RETURN`` from the subroutine ends that stop, unless the event was
  turned off inside it. A stop made inside the subroutine, such as ``VSYNC
  STOP``, lasts only until its ``RETURN``. ``RETURN`` with a line number does
  the same.
- A trap of one event may run inside the subroutine of another. When more
  than one event is due before a statement, BASIC makes ``TABLET``'s GOSUB
  first, then ``GAMEPAD``'s, ``KEYBOARD``'s, ``VSYNC``'s, ``TIMER``'s, and
  ``PLAY``'s, each before the first statement of the subroutine before it.
  So ``PLAY``'s subroutine runs first, to keep the music going, and returns
  into ``TIMER``'s, which returns into ``VSYNC``'s, and so on up to
  ``TABLET``'s.
- While an ``ON ERROR`` handler runs, traps wait until its ``RESUME``.
- Trapping never takes place in a line typed at the prompt, and an event that
  happens then is forgotten, except ``PLAY``'s, which waits for its
  ``GOSUB`` to run. A program stopped by the ``STOP`` statement
  keeps its traps, and they run again after ``CONT``.

``RENUM`` leaves the ``GOSUB 0`` of ``ON VSYNC``, ``ON KEYBOARD``, ``ON
GAMEPAD``, ``ON TABLET``, and ``ON PLAY`` alone, as it does ``ON TIMER``'s.

Built this way:

- Ctrl-C is an interrupt too, so it is seen at once, even with no VGA.
- The interrupt keeps A, X, Y, and portal 1's address and step on the stack,
  at most 12 bytes below the stack pointer.

Cost: 610 resident bytes: 61 for the interrupt and Ctrl-C, 54 for portal 1, 138
for the event table with ``TIMER``, ``VSYNC``, and ``PLAY``, 330 for the traps
of the keyboard, the gamepads, and the tablet, and 27 to map the devices. With
the sound code read, the interrupt takes about 210 cycles a frame while nothing
plays, 2,200 to 3,300 while music plays, about 15,000 in a frame where nine
notes start with new instruments, and about 21,800 at the worst measured. So at
the slowest clocks, under about 1.3 MHz, the busiest frames of dense music take
longer than a frame.

Sound
=====

BASIC plays music and sound effects on the FM synthesizer, the Yamaha OPL2
that is mapped into XRAM. It has 9 channels, numbered 0 to 8, and each plays
one note at a time. ``PLAY`` plays music: several strings at once, one
channel each, counting up from channel 0. ``SFX`` plays sound effects,
counting down from channel 8. A string tells a channel what to play in a
music language that is GW-BASIC's, with additions from MSX-AUDIO BASIC.

The sound of a note comes from an instrument. BASIC has 128 of them, the
instruments of General MIDI, numbered 0 to 127: 0 is a piano, 40 a violin,
73 a flute, and so on. These are one less than the numbers in most General
MIDI charts, which count from 1. ``@n`` in a string picks the instrument for
that string's channel. ``INSTRUMENT`` changes an instrument.

The synthesizer tunes a note to within about 3 cents from the G of octave 0
up, and less finely below it.

Sound needs the VGA, which times it. Notes start and end on the frames of
the VGA, sixty a second, so nothing
sounds for less than a frame. Each note's frame is counted from the start of
the music, so the timing never drifts. When more notes fall in a stretch of
music than it has frames, only one starts in each frame, and the rest are
not heard.

The first ``PLAY``, ``SFX``, or ``INSTRUMENT`` reads the sound code and the
128 instruments from BASIC's ROM, as ``SCREEN`` reads a mode's drawing code.
The sound code is the asset ``dialect-4z`` or ``dialect-5z``, and takes
frames from the page cache. The instruments are the same for both dialects:
one asset, ``dialect-gm``, read straight into XRAM. ``RUN``,
``NEW``, ``CLEAR``, ``LOAD``, and a change to the program's lines cut off
every note and give the frames back, so the next program that plays starts
with the standard instruments and settings again. ``CHAIN`` keeps the sound
as it is, the music, the instruments, and the settings, as it keeps a
graphics mode's code. Reading
them makes the first of these statements wait a moment, so a program that
needs its first sound at once can run ``INSTRUMENT`` early.

Ctrl-C stops the music and the effects, as ``PLAY 0`` and ``SFX 0`` do, both
while a program runs and at the prompt, so music left playing can always be
stopped. ``END``, ``STOP``, and an error leave them playing, as in GW-BASIC.

Cost: 257 resident bytes, one frame in each dialect. While sound is in use,
the sound code takes 22 frames in each dialect, and XRAM holds the
instruments twice (the standard set and the working set), the queues, and
``PLAY``'s settings kept for Ctrl-C, 8,849 bytes in all.

.. note::

   Open: the instruments and the queues are placed in XRAM above the 38,400
   bytes of screen memory for now. The final XRAM map comes once everything
   is built.

PLAY
----

**Purpose:** To play music.

**Syntax:**

.. code-block:: text

   PLAY string expression [,string expression]...
   PLAY 0

**Comments:**

Each string expression is a part of the music: the first plays on channel 0,
the second on channel 1, and so on, up to 9 parts, or 6 while rhythm mode
is on. A string that starts with ``@D`` is the drum part instead, as
described below. It is always the last string, and isn't counted among the
6.

Each part keeps its settings for the next ``PLAY``: the first string's
octave, length, volume, instrument, and ``MN``, ``ML``, or ``MS`` carry on in
the next ``PLAY``'s first string, and so on, and the drum part keeps its own.
The tempo and ``MF`` or ``MB`` carry on for the music as a whole. ``RUN``,
``NEW``, ``CLEAR``, ``LOAD``, and a change to the program's lines put them
all back to the defaults, as it does the drum part's settings, the ``"OPL"`` settings, and
``SFX``'s ``MF`` or ``MB``.

``PLAY 0`` stops the music: it empties every channel's waiting notes, drums
included, and cuts off every note at once, whatever its release.

Each channel holds up to 32 notes, rests, and tempo changes waiting to be
played; ``@n`` and ``V`` take no place. ``PLAY``
puts its strings' notes in, waiting while there is no room. With ``MB``,
the program then goes on while the music plays; with ``MF``, the default,
``PLAY`` also waits for the music to finish. Each ``PLAY`` starts where all
the music queued so far ends: every channel, drums included, rests up to
there, so the parts of a ``PLAY`` start together.

The commands of the music language are as follows. n is a number written in
the string, or ``=variable;``, as with ``DRAW``. As in GW-BASIC, spaces and
``;`` between commands are skipped, and lower case is the same as upper
case.

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Command
     - What it does
   * - ``A`` to ``G``
     - Plays a note. ``#`` or ``+`` after it makes it sharp, and ``-``
       flat; ``C-``, ``B#``, ``E#``, and ``F-`` are errors, as in
       GW-BASIC. A length may follow, so ``C8`` is an eighth note, and
       ``C0`` has no length, as if none were written. After the length and
       any dots, ``+`` or ``-`` and a number of cents, 1 to 99, tune that one
       note sharp or flat: ``E4-14`` is a quarter-note E 14 cents flat, and
       ``E4.-14`` a dotted one. The
       cents take the place of a sharp or flat before the length, so
       ``E+4-14`` is the same note.
   * - ``N``\ n
     - Plays note n, 0 to 127, numbered as MIDI numbers its notes: ``N60``
       is middle C, and ``N69`` the A of 440 Hz. ``N0`` is a rest. Cents
       may follow, as after a length: ``N64-14``.
   * - ``O``\ n
     - Sets the octave, 0 to 8. The default is 4. Middle C is the C of
       octave 4. GW-BASIC's octaves are two lower: its middle C is in
       octave 2.
   * - ``>`` and ``<``
     - Go up or down one octave. They stop at octaves 8 and 0, with no
       error.
   * - ``L``\ n
     - Sets the length of the notes that follow: ``L4`` is a quarter note,
       ``L1`` a whole note, ``L64`` the shortest. The default is 4.
   * - ``R``\ n and ``P``\ n
     - A rest of length n. ``P0`` is no rest at all, as in GW-BASIC.
   * - ``.``
     - After a note or a rest, makes it half as long again. Each further
       ``.`` does it again, so ``A..`` is 9/4 of its length, as in GW-BASIC. Too many
       dots for the note is an error.
   * - ``&``
     - Ties the note before it to the note after it. The second note is not
       struck again: when its pitch is different, the pitch changes without
       a new attack.
   * - ``T``\ n
     - Sets the tempo, the quarter notes in a minute, 32 to 255. The default
       is 120. The tempo is shared by every part, so a ``T`` in any part
       changes the tempo of all of them, at the point in the music where it
       comes. The tempo changes need only be written in one part. A note
       that is sounding when the tempo changes plays the rest of its length
       at the new tempo, so the parts stay together.
   * - ``MN``, ``ML``, ``MS``
     - Music normal, legato, and staccato: each note sounds for 7/8 of its
       length, all of it, or 3/4 of it. Every note is struck again, with
       ``ML`` too.
   * - ``MF``, ``MB``
     - Music foreground, the default, and music background.
   * - ``@``\ n
     - Picks instrument n, 0 to 127, for this channel.
   * - ``V``\ n
     - Sets the attenuation of the notes that follow, on top of the
       instrument's own level: 15 is none, and each step down is about
       3 dB more, to 0, the most, which is silent. The default is 15, full
       volume, so the TV's or monitor's volume control sets the level.
   * - ``@V``\ n
     - Sets the attenuation finely, 0 to 127: 127 is none, and 0 is
       silent. ``V``\ n is the same as ``@V`` 8n+7. The synthesizer's own
       steps are 0.75 dB, so pairs of ``@V`` values sound the same.
   * - ``X``\ string\ ``;``
     - Plays the commands in a string variable, as with ``DRAW``.

The drum part plays the synthesizer's five drums. They use channels 6, 7, and
8, which the drums have only while rhythm mode is on: ``INSTRUMENT
"OPL","RM1"`` turns it on and ``"RM0"`` off, and while it is on, the music
has 6 melodic channels, 0 to 5. With rhythm mode off, a drum part in
``PLAY`` or ``SFX`` gives ``Illegal function call``.

The synthesizer builds each drum from an operator's settings, as it does an
instrument, so BASIC has a drum kit: the instruments ``"B"``, ``"S"``,
``"M"``, ``"C"``, and ``"H"`` are the bass drum, snare drum, tom-tom,
cymbal, and hi-hat. They are BASIC's own, voiced like the classic AdLib
drums to go with the standard instruments. ``INSTRUMENT`` changes them as it
does the others: the
bass drum is two operators, as an instrument is, and the other four are one
operator each. The drum part starts with ``@BD35``, ``@SH52``, ``@MC42``,
``V15``, and ``@A15``: accented and plain drums are the same until a
program turns the plain ones down with ``V``.

The drum part's commands are different, because several drums can sound at
once:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Command
     - What it does
   * - ``@D``
     - Makes the string the drum part. It must be the first command in the
       string.
   * - ``B``, ``S``, ``M``, ``C``, ``H``
     - The bass drum, snare drum, tom-tom, cymbal, and hi-hat.
   * - ``!``
     - After a drum, sounds it accented.
   * - n
     - Sounds the drums written since the last number, and waits for a
       note of length n, 1 to 64. At the next number the drums are let go,
       and ring out at their release rate. Drums written after the last
       number give an error.
   * - ``@BD``\ n
     - Sets the pitch of the bass drum to note n, numbered as for ``N`` in
       the other parts.
   * - ``@SH``\ n
     - Sets the pitch of the snare drum and the hi-hat, which share one.
       It also colors the cymbal, and the hi-hat's ``ML`` tunes the snare
       too: the synthesizer makes them from each other's operators.
   * - ``@MC``\ n
     - Sets the pitch of the tom-tom and the cymbal, which share one. It
       also colors the hi-hat.
   * - ``V``\ n
     - Sets the attenuation of the drums that are not accented, 0 to 15,
       as ``V`` does in the other parts.
   * - ``@A``\ n
     - Sets the attenuation of the accented drums, 0 to 15.

``T``, ``R``, ``.``, ``X``, and ``=variable;`` work in the drum part as in the
others.

These give an error as soon as ``PLAY`` reaches them, and the notes before
them still play:

- ``PLAY`` or ``SFX`` with a number other than 0: ``Illegal function call``.
- Cents outside 1 to 99: ``Illegal function call``.
- A note above the highest the synthesizer can play, the F# of octave 8,
  ``N114``, or ``N114`` more than 82 cents sharp: ``Illegal function
  call``.
- More than 9 parts, or more than 6 melodic parts while rhythm mode is on,
  or two drum parts, or a drum part that isn't the last string, or a drum
  part while rhythm mode is off: ``Illegal function call``.
- A comma between commands: ``Illegal function call``, as in GW-BASIC.
- A command that isn't in the table, or a number out of its range:
  ``Illegal function call``.
- The sound code or the instruments can't be read from BASIC's ROM: the
  error the file system gives. The program stops, so it can still be saved.

**Examples:**

.. code-block:: text

   PLAY "T140 O4 L8 CDEFGAB>C"

Plays a scale on channel 0, with the piano.

.. code-block:: text

   5 INSTRUMENT "OPL","RM1"
   10 M$="@40 L4 EDCD EEE2"
   20 B$="@32 O2 L2 C G C G"
   30 D$="@D B4 H8H8 S4 H8H8 B4 H8H8 S4 H8H8"
   40 PLAY M$,B$,D$

Turns on rhythm mode, then plays a tune on a violin over a bass line, with
the drums.

Built this way, for porting:

- GW-BASIC's octaves are two lower: a GW-BASIC string with no ``O`` plays in
  its octave 4, which is ``O6`` here, and GW-BASIC's ``O6`` from G up is above
  the synthesizer here.
- GW-BASIC's ``N``\ n is ``N``\ n+35 here.
- GW-BASIC's ``PLAY(n)`` counts notes; here it counts sixtieths of a second.
- MSX's ``PLAY`` plays in the background by default, and its ``@n`` numbers
  are another set of instruments. An MSX drum string needs ``@D`` here, and
  rhythm mode on first.
- GW-BASIC's ``SOUND`` is a ``Syntax error``. Its effects can be written as
  ``SFX`` strings.

SFX
---

**Purpose:** To play a sound effect at once, over the music.

**Syntax:**

.. code-block:: text

   SFX string expression [,string expression]...
   SFX 0

**Comments:**

The string expressions are one sound effect, in the same music language as
``PLAY``: each string takes a channel, and they start together and share
their tempo, so an effect can be a chord. An effect starts at once: it doesn't wait for the music, and the
music doesn't wait for it. Effects have their own ``MF`` and ``MB``, apart
from the music's, which carry on from one ``SFX`` to the next. With ``MB``, the
default, ``SFX`` doesn't wait. With ``MF``, ``SFX`` waits for a channel when
every one it could take is playing an effect, and then waits for the effect
to finish. ``SFX MB`` never waits, so an effect can't have more than 32
notes, rests, and tempo changes in a string.

An effect takes the highest channel that isn't playing an effect: the first
takes channel 8, the next channel 7, and so on down. An effect started again
before the last one ends takes another channel. When the
music is using that channel, the music's part goes silent while the effect
plays, then comes back in time where the music has got to, at its next
note. So a program puts
its least important part last in its ``PLAY``. While rhythm mode is on,
channels 6, 7, and 8 are the drums, so an effect counts down from
channel 5 instead. An effect that starts with ``@D`` is a drum effect: it
takes over the drums from the music while it plays, and the music's drums
come back when it ends. ``SFX 0`` stops every effect that is playing, and
cuts its notes off at once. When there aren't enough channels for an effect,
it is not played.

``SFX`` gives the same errors as ``PLAY``, and ``Illegal function call``
for a string of more than 32 notes, rests, and tempo changes, before
anything sounds.

Apart from ``MF`` and ``MB``, every effect starts from the defaults: octave
4, length 4, tempo 120, volume 15, instrument 0, and ``MN``. A ``T`` in an effect doesn't change the music's
tempo.

**Example:**

.. code-block:: text

   SFX "@127 T150 O6 L32 CGC<G>C"

Plays a short burst on channel 8.

INSTRUMENT
----------

**Purpose:** To change an instrument, a drum, or the synthesizer's settings.

**Syntax:**

.. code-block:: text

   INSTRUMENT [n [,settings]]
   INSTRUMENT name [,settings]

**Comments:**

n is one of the 128 General MIDI instruments, 0 to 127. name is a string:
``"B"``, ``"S"``, ``"M"``, ``"C"``, or ``"H"`` for a drum of the drum part,
as its letter there, or ``"OPL"`` for the synthesizer's settings, below.
settings is a string of the settings to change, and the rest stays as it
was. ``INSTRUMENT`` with n or a name alone puts that one back as it started,
and ``INSTRUMENT`` alone puts them all back.

An OPL2 instrument is two operators. Operator 1, the modulator, shapes the
sound of operator 2, the carrier, which is the sound you hear. Each setting
is a name followed by a number, so spaces between them are optional. ``OP1``
or ``OP2`` picks the operator that the settings after it change; ``FB`` and
``ADD`` belong to the instrument:

.. list-table::
   :widths: 20 20 60
   :header-rows: 1

   * - Setting
     - Range
     - What it does
   * - ``OP``
     - 1 or 2
     - Picks the operator that the settings after it change.
   * - ``FB``
     - 0 to 7
     - Feedback of the modulator into itself. It makes the sound harsher.
   * - ``ADD``
     - 0 or 1
     - 1 adds the two operators' sounds together, in place of FM.
   * - ``AR``, ``DR``, ``RR``
     - 0 to 15
     - The attack, decay, and release rates of the operator's volume. 15 is
       the fastest. 0 doesn't move, so ``AR0`` never sounds and ``RR0``
       never ends.
   * - ``SL``
     - 0 to 15
     - The sustain level the decay falls to. 0 is the loudest.
   * - ``SUS``
     - 0 or 1
     - 1 holds the sustain level until the note ends.
   * - ``TL``
     - 0 to 63
     - The operator's level, in steps of 0.75 dB. 0 is the loudest.
   * - ``ML``
     - 0 to 15
     - The frequency multiple of the operator: 0 is ×½, 1 to 10 are ×1 to
       ×10, 11 is ×10, 12 and 13 are ×12, and 14 and 15 are ×15, as on the
       chip.
   * - ``WF``
     - 0 to 3
     - The wave: sine, half sine, absolute sine, or quarter sine.
   * - ``KSL``
     - 0 to 3
     - How much the level falls for higher notes: 0 not at all, 1 by 3 dB
       an octave, 2 by 1.5 dB, and 3 by 6 dB, as on the chip.
   * - ``KSR``, ``AM``, ``VIB``
     - 0 or 1
     - Faster envelopes for higher notes; tremolo; vibrato.

A change is heard at the next note struck with the instrument, on every
channel using it, and a drum's at its next strike. A note already sounding
keeps the old sound.

The drums take the same settings as the instruments. The bass drum, ``"B"``,
is two operators, but ``ADD`` doesn't change it. The other four are one
operator each, so their settings have no ``OP``, and ``OP``, ``FB``, or
``ADD`` for them gives an error.

``"OPL"`` holds the settings that belong to the whole synthesizer, not to one
instrument. ``RM`` starts at 0, and ``VI`` and ``TR`` at 1, the depths the
standard instruments were made for. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``,
and a change to the program's lines put them back:

.. list-table::
   :widths: 20 20 60
   :header-rows: 1

   * - Setting
     - Range
     - What it does
   * - ``RM``
     - 0 or 1
     - Rhythm mode: 1 gives channels 6, 7, and 8 to the drums. A change
       while anything is waiting or playing on channels 6, 7, or 8 gives
       ``Illegal function call``: stop it first with ``PLAY 0`` and
       ``SFX 0``.
   * - ``VI``
     - 0 or 1
     - The depth of vibrato, for instruments with ``VIB1``: 0 is about 7
       cents, 1 about 14.
   * - ``TR``
     - 0 or 1
     - The depth of tremolo, for instruments with ``AM1``: 0 is about 1 dB,
       1 about 4.8 dB.

These give ``Illegal function call``, and nothing is changed:

- n outside 0 to 127, or a name that isn't one of these.
- A setting that isn't in the table, or a number outside its range.
- An operator's setting before ``OP1`` or ``OP2``.
- ``OP``, ``FB``, or ``ADD`` for ``"S"``, ``"M"``, ``"C"``, or ``"H"``.
- A change of ``RM`` while there is sound on channels 6, 7, or 8.

**Example:**

.. code-block:: text

   INSTRUMENT 80,"FB5 OP1 AR15 DR4 SL3 RR6 TL20 ML1 WF1 OP2 AR15 DR2 SL2 RR5 TL0 ML1"

Makes instrument 80 a buzzy lead.

.. code-block:: text

   INSTRUMENT 0,"OP2RR3"

Gives the piano a slower release, and leaves the rest of it as it was.

.. code-block:: text

   INSTRUMENT "OPL","RM1 VI1"

Turns on rhythm mode, for a drum part, and deep vibrato.

.. note::

   Open: the XRAM address and byte layout of the instruments, for programs
   that ``POKE`` them. The OPL2 and the instruments get permanent places in
   the XRAM map.

PLAY(n), ON PLAY, and PLAY ON, OFF, and STOP
--------------------------------------------

**Purpose:** To find out how much music is left, and to run a subroutine when
it runs low.

**Syntax:**

.. code-block:: text

   PLAY(n)
   ON PLAY(n) GOSUB line number
   PLAY ON
   PLAY OFF
   PLAY STOP

**Comments:**

``PLAY(n)`` gives the time left in the background music, in sixtieths of a
second, the frames of the VGA, counted to the end of the longest part. n is
a dummy argument. In the foreground, ``PLAY(n)`` gives 0. Sound effects are
not counted.

``ON PLAY(n) GOSUB`` runs the subroutine once the time left in background
music is below n sixtieths of a second, 1 to 32767, so the program can queue
the next phrase before the music stops. Music played with ``MF`` never runs
it, as in GW-BASIC. It runs once, and then not again until the next ``MB``
``PLAY`` queues more music; it starts that way, waiting for the first. So a
phrase shorter than n still runs it, at once, and a program that stops
queuing music doesn't run it over and over. ``PLAY 0`` takes it back to
waiting for the next ``PLAY``, so stopped music stays stopped. Ctrl-C stops
the music but leaves the trap waiting to run, so after ``CONT`` it runs at
once and the program's music starts again. If it
comes due while the program is stopped, it runs after ``CONT``.

``PLAY ON``, ``PLAY OFF``, and ``PLAY STOP`` start, end, and hold the trap,
as ``KEYBOARD`` and ``VSYNC`` do, and the trap works as described under `The
Interrupt`_. ``PLAY OFF`` doesn't forget a trap that is waiting to run, so
``PLAY ON`` runs it at once when the music left is already under n. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and a change to
the program's lines turn ``PLAY`` off and take its subroutine away.

These give an error:

- n outside 1 to 32767: ``Illegal function call``.
- A string for n: ``Type mismatch``.
- A line number that isn't in the program: ``Undefined line number``.

**Example:**

.. code-block:: text

   10 ON PLAY(60) GOSUB 100:PLAY ON
   20 GOSUB 100
   30 GOTO 30
   100 PLAY "MB T120 L8 CDEFGFED":RETURN

Plays the phrase over and over, queuing it again a second before it ends.
