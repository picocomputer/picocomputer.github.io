============================
BASIC G
============================

This page covers graphics, sound, and the keyboard, gamepads, and tablet. It
works the same way in both dialects, except where it says otherwise. Graphics,
sound, ``VSYNC``, and the event traps on this page need the VGA system.


Graphics
========

Graphics Modes
--------------

``SCREEN`` turns on a graphics mode. The mode sets the size of the picture,
in pixels, and how many colors each pixel can be:

.. list-table::
   :widths: 10 20 15 15 40
   :header-rows: 1

   * - Mode
     - Size
     - Colors
     - Pages
     - Text under the picture
   * - 1
     - 320x240
     - 2
     - 4
     - None
   * - 2
     - 320x240
     - 4
     - 2
     - None
   * - 3
     - 320x240
     - 16
     - 1
     - None
   * - 4
     - 320x200
     - 2
     - 4
     - 5 rows
   * - 5
     - 320x200
     - 4
     - 2
     - 5 rows
   * - 6
     - 320x200
     - 16
     - 1
     - 5 rows
   * - 7
     - 320x180
     - 2
     - 5
     - 7 rows
   * - 8
     - 320x180
     - 4
     - 2
     - 7 rows
   * - 9
     - 320x180
     - 16
     - 1
     - 7 rows
   * - 10
     - 640x480
     - 2
     - 1
     - None
   * - 11
     - 640x400
     - 2
     - 1
     - 5 rows
   * - 12
     - 640x360
     - 2
     - 1
     - 7 rows

Pages are separate pictures that a mode can hold, as `Pages and Animation`_
shows. The text rows under the picture are for console 2, as `Text With the
Picture`_ shows.

This draws a circle in the middle of the screen, and waits for a key:

.. code-block:: text

   10 SCREEN 2
   20 CIRCLE (160,120),50
   30 IF INKEY$="" THEN 30
   40 SCREEN

``SCREEN`` alone goes back to the text screen. At the ``Ok`` prompt, the
text screen shows in place of the picture until ``CONT``, so the program
waits for a key to keep the circle on the screen. With console 1, or console
2 in any mode but 4 to 6, the picture stays at the prompt.

The positions on the screen are x and y coordinates, counted in pixels from
0, 0 at the top left. x goes across to the right, and y goes down. In mode
2, the bottom right corner is 319, 239. A coordinate can be off the screen,
from -32768 to 32767, and the part of a drawing that's off the screen isn't
drawn. Where a coordinate has a fraction, dialect 4 rounds it down and
dialect 5 rounds it to the nearest whole number, as everywhere else.

``SCREEN`` takes four numbers:

.. code-block:: text

   SCREEN mode,console,apage,vpage

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Number
     - What it sets
   * - mode
     - The graphics mode, 1 to 12.
   * - console
     - Where the text goes: 0 for no text, 1 for the text over the picture,
       and 2 for the text on the rows under the picture.
   * - apage
     - The active page, the page that drawing goes on.
   * - vpage
     - The visual page, the page that shows on the screen.

While a graphics mode is on, leave out any of them to keep it as it is, as in
``SCREEN ,1``. A new mode starts with console 0, and draws on and shows page 0.
When apage is given and vpage isn't, vpage is the same page. Console 2 needs a
mode with rows under the picture: in modes 1, 2, 3, and 10, it gives ``Illegal
function call``.

A new mode clears every page. It puts back the palette, ``COLOR``'s drawing and
background colors, the whole screen as the view with no window, the last point
(`Points`_), and ``DRAW``'s scale and angle. ``SCREEN`` with the mode that is
already on does the same, so give only the numbers that change, as in ``SCREEN
,,1,0``. A new mode and ``SCREEN`` alone leave the text's colors as they are.

The graphics mode stays on when the program stops, so ``CONT`` can go on, and
through ``CHAIN``. ``RUN``, ``NEW``, ``LOAD``, ``CLEAR`` typed at the
prompt, and changing a line go back to the text screen, as ``SCREEN`` alone
does.

Everything under Graphics needs a graphics mode, and gives ``Illegal function
call`` without one, except ``COLOR``, ``CLS``, ``VIEW PRINT``, and ``VSYNC``.
Everything under `Sound`_ and `Direct Input`_ works on the text screen too.

Colors
------

The palette is the list of colors that a mode can show. A pixel holds a
palette index, the number of a color in the palette: 0 and 1 in a mode with 2
colors, 0 to 3 with 4 colors, or 0 to 15 with 16 colors. ``COLOR`` and the
drawing statements take a palette index, and ``PALETTE`` sets the color that a
palette index shows. Change that color, and everything already drawn with that
palette index changes with it.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``COLOR F,B``
     - Draws in palette index F when a drawing statement leaves out its
       color, and makes palette index B the background, which ``CLS`` and
       ``PRESET`` use.
   * - ``PALETTE N,C``
     - Makes palette index N show the color C. N is 0 to the mode's last
       palette index, and C is 0 to 65535.
   * - ``PALETTE``
     - Puts back the colors that every mode starts with.

A new mode draws in its last palette index, on a background of 0. The palette
starts with the first colors of the text: black and white with 2 colors;
black, red, green, and yellow with 4; and the 16 text colors with 16.

F is also the text color that the :doc:`basic` page describes. An F past the
mode's last palette index draws in the last palette index, while the text gets
the color as given. In a graphics mode, B doesn't change the text's
background. ``COLOR`` alone sets the drawing color back to the last palette
index and the background to 0.

A color for ``PALETTE`` mixes red, green, and blue, each 0 to 31, like this:

.. code-block:: text

   C = R + 32 + 64*G + 2048*B

Always add the 32. This makes the background blue:

.. code-block:: text

   10 SCREEN 2
   20 PALETTE 0,32+2048*31

The colors are the VGA system's, which :doc:`vga` covers under Colors and
Palettes.

Points
------

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``PSET (X,Y),C``
     - Sets the pixel at X, Y to palette index C. Leave out C to draw in the
       drawing color.
   * - ``PRESET (X,Y),C``
     - The same, except that leaving out C draws in the background color.
   * - ``POINT(X,Y)``
     - Gives the palette index of the pixel at X, Y, or -1 when it's outside
       the view, which is the whole screen until `Views and Windows`_ changes
       it.

``PSET (I,I)`` in a loop draws a line one pixel at a time:

.. code-block:: text

   10 SCREEN 2
   20 FOR I=0 TO 100:PSET (I,I):NEXT
   30 FOR I=100 TO 0 STEP -1:PRESET (I,I):NEXT

Line 30 erases it, from the far end back.

Every drawing statement remembers where it drew last: the end of a line, or
the center of a circle. This is the last point, and a new mode puts it in the
middle of the screen. ``STEP`` makes a point count from the last point, so
``PSET STEP (2,0)`` sets the pixel 2 to the right of the last one.
``POINT(0)`` and ``POINT(1)`` give the last point's x and y.

Lines and Boxes
---------------

``LINE`` draws a line from one point to another:

.. code-block:: text

   LINE (X1,Y1)-(X2,Y2),C,B,S

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Form
     - What it draws
   * - ``LINE (0,0)-(319,239)``
     - A line from corner to corner, in the drawing color.
   * - ``LINE -(100,50),2``
     - A line from the last point, in palette index 2.
   * - ``LINE (10,10)-(100,60),2,B``
     - A box, with the two points at opposite corners.
   * - ``LINE (10,10)-(100,60),2,BF``
     - A filled box.
   * - ``LINE (0,200)-(319,200),3,,&HF0F0``
     - A dashed line: 4 pixels drawn and 4 left out, over and over.

To give ``B``, ``BF``, or the style without the color, keep the color's
comma, as in ``LINE (0,0)-(99,99),,B``. The last point is X2, Y2. ``STEP``
before X2, Y2 counts from X1, Y1. This draws a staircase:

.. code-block:: text

   10 SCREEN 2
   20 LINE (20,200)-STEP (40,0)
   30 FOR I=1 TO 6
   40 LINE -STEP (0,-30):LINE -STEP (40,0)
   50 NEXT

The style, S, is a 16-bit number. Each pixel of the line takes the next bit,
from the top bit down and then round again: a 1 bit draws the pixel, and a 0
bit leaves the pixel as it was. ``BF`` ignores the style.

Circles and Arcs
----------------

``CIRCLE`` draws a circle round a center point, with a radius in pixels:

.. code-block:: text

   CIRCLE (X,Y),R,C,START,END,ASPECT

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Form
     - What it draws
   * - ``CIRCLE (160,120),50``
     - A circle, in the drawing color.
   * - ``CIRCLE (160,120),60,2,,,.5``
     - An ellipse in palette index 2, 60 pixels to each side and 30 up and
       down.
   * - ``CIRCLE (160,120),40,3,0,3.1416``
     - The top half of a circle, an arc.
   * - ``CIRCLE (160,120),40,3,-.7854,-5.4978``
     - A circle with a slice cut out on the right, like a pie chart.

The aspect is the height of the ellipse over its width. It starts at 1,
which draws a round circle, since the pixels are square. With an aspect
over 1, the radius is the height instead of the width.

START and END are angles in radians, from -2π to 2π. An angle of 0 points
right, and the angles go round counterclockwise, as on a graph: π/2 is
straight up. The arc goes counterclockwise from START to END. Leave out START
to start at 0, and END to go all the way round. A negative angle draws a
line from that end of the arc to the center, as for a slice of pie. The
:doc:`basic` page shows how to turn degrees into radians.

After ``CIRCLE``, the last point is the center.

Filling
-------

``PAINT`` fills an area, starting at a point inside it, and spreading out
until it meets a border:

.. code-block:: text

   PAINT (X,Y),C,BORDER

C is the palette index to fill with, and BORDER the palette index of the
border. Left out, BORDER is C, or with a tile, below, the drawing color that
``COLOR`` sets. This fills a box:

.. code-block:: text

   10 SCREEN 2
   20 LINE (10,10)-(100,150),2,B
   30 PAINT (50,50),1,2

The area must be closed all round, or the paint leaks out through the gap and
fills the rest of the screen. A start on the border, or outside the view,
paints nothing. A very complicated area can run out of memory, with ``Out of
memory``. Ctrl-C stops ``PAINT``.

C can also be a string, which paints a pattern, called a tile. Each character
of the string is one byte of the picture, and paints one row of the tile.
That's 8 pixels in a mode with 2 colors, 4 with 4 colors, and 2 with 16
colors. Each pixel takes as many bits of the byte as the mode has for a pixel,
1, 2, or 4, starting from the top bits on the left. With 4 colors,
``CHR$(&H1B)`` is palette indexes 0, 1, 2, and 3. The string can be up to 64
characters, and the rows repeat down the screen. This fills a circle with a
checkerboard of palette indexes 1 and 2:

.. code-block:: text

   10 SCREEN 2
   20 CIRCLE (160,120),50,3
   30 PAINT (160,120),CHR$(&H66)+CHR$(&H99),3

``PAINT`` doesn't spread past a row that already looks like a row of the
tile. When the area is already one of the tile's rows, as a box of palette
index 1 under a tile with a row of palette index 1, give that row as a fourth
argument, after the border, and ``PAINT`` paints over it:

.. code-block:: text

   10 SCREEN 2
   20 LINE (0,0)-(100,60),1,BF
   30 LINE (0,0)-(100,60),3,B
   40 PAINT (50,31),CHR$(&H55)+CHR$(&HAA),3,CHR$(&H55)

Clearing the Screen
-------------------

In a graphics mode, ``CLS`` clears the picture and the text:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it clears
   * - ``CLS``
     - The picture and the text, or only the view when one is set.
   * - ``CLS 0``
     - The picture and the text, whatever the view.
   * - ``CLS 1``
     - Only the picture, or only the view.
   * - ``CLS 2``
     - Only the text.

The picture is cleared to the background color, on the active page. Clearing
the picture puts the last point in the middle of the view, or after ``VIEW
SCREEN`` in the middle of the screen.

Views and Windows
-----------------

A view is a box on the screen that the drawing stays inside. A window gives
the view coordinates of your own, so a drawing can use whatever numbers suit
it, such as -1 to 1, and fit the view.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``VIEW (X1,Y1)-(X2,Y2),F,B``
     - Makes the box the view, and counts the coordinates from its top
       left corner. F fills it, and B draws a border round it, one pixel
       outside. Leave out either one.
   * - ``VIEW SCREEN (X1,Y1)-(X2,Y2)``
     - Makes the box the view, and keeps counting the coordinates from the
       top left of the screen.
   * - ``VIEW``
     - Makes the whole screen the view again.
   * - ``WINDOW (X1,Y1)-(X2,Y2)``
     - Gives the view the coordinates X1 to X2 across, and Y1 to Y2 up
       from the bottom, as on a graph.
   * - ``WINDOW SCREEN (X1,Y1)-(X2,Y2)``
     - The same, with Y1 to Y2 down from the top, as on the screen.
   * - ``WINDOW``
     - Goes back to pixels.
   * - ``PMAP(N,F)``
     - Turns a coordinate of the window into pixels, or pixels into the
       window's, as below.

A view's corners are pixels on the screen, and must be on it. The part of a
drawing outside the view isn't drawn, and ``POINT`` gives -1 there. This
makes a box of 240 by 180 pixels the view, fills it with palette index 1, puts
a border round it in palette index 3, and sets the view's top left pixel:

.. code-block:: text

   10 SCREEN 2
   20 VIEW (40,30)-(279,209),1,3
   30 PSET (0,0),2

A window can be any numbers, fractions too. This draws a sine wave across
the screen, with y going up:

.. code-block:: text

   10 SCREEN 2
   20 WINDOW (0,-1)-(6.283,1)
   30 FOR X=0 TO 6.283 STEP .01:PSET (X,SIN(X)):NEXT

With a window, every point in parentheses, and ``STEP``, uses the window's
coordinates. A circle's radius is in the window's x units. ``VIEW``'s corners
and ``DRAW`` stay in pixels. ``POINT(2)`` and ``POINT(3)`` give the last
point in the window's coordinates.

A window stays when the view changes, and fits the new view. A new mode ends
both.

``PMAP`` turns a coordinate one way or the other. F is 0 for the window's x
to pixels, 1 for the window's y to pixels, 2 for pixels to the window's x,
and 3 for pixels to the window's y. The pixels count from the view's top left
corner.

Drawing With Strings
--------------------

``DRAW`` draws a figure from a string of commands. The commands move a pen,
which starts at the last point, and draw a line where it goes:

.. code-block:: text

   10 SCREEN 2
   20 DRAW "BM60,125 E100 F100 L199"

That moves to 60, 125 without drawing, and draws a triangle: up and right
100, down and right 100, and left 199.

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Command
     - What it does
   * - ``U``\ n, ``D``\ n, ``L``\ n, ``R``\ n
     - Moves up, down, left, or right n pixels.
   * - ``E``\ n, ``F``\ n, ``G``\ n, ``H``\ n
     - Moves diagonally: up and right, down and right, down and left, or up
       and left.
   * - ``M``\ x,y
     - Moves to the pixel x, y on the screen.
   * - ``M+``\ x,y or ``M-``\ x,y
     - Moves x across and y down from where the pen is, scaled and turned
       as the moves above are.
   * - ``B``
     - Before a move, moves without drawing.
   * - ``N``
     - Before a move, draws and then goes back to where the pen was.
   * - ``C``\ n
     - Draws in palette index n.
   * - ``S``\ n
     - Sets the scale, 1 to 255. The moves are n/4 times as long. It
       starts at 4, which is 1 pixel a step.
   * - ``A``\ n
     - Turns the moves that follow by 0, 90, 180, or 270 degrees, for n
       0 to 3.
   * - ``TA``\ n
     - Turns the moves that follow by n degrees, -360 to 360,
       counterclockwise.
   * - ``P``\ c,b
     - Paints from the pen in palette index c, up to a border of palette
       index b, as ``PAINT`` does.
   * - ``X``\ string\ ``;``
     - Runs the commands in a string variable, as in ``XS$;``.

A move with no n moves 1 step. Spaces between commands are skipped, and so is a
``;`` after a number. A comma between commands is an ``Illegal function call``.
Lowercase letters work too. A number can be a numeric variable, written as
``=`` and its name and ``;``, as in ``"U=N;"``. A turn stays until another
``A`` or ``TA``, as does the scale until another ``S``, from one ``DRAW`` to
the next, until a new mode.

This draws 12 spokes out from the middle of the screen:

.. code-block:: text

   10 SCREEN 2
   20 FOR A=0 TO 330 STEP 30:DRAW "TA=A;NU40":NEXT

``DRAW`` draws in the color of the last ``PSET``, ``PRESET``, ``LINE``,
``CIRCLE``, or ``PAINT``, not in ``COLOR``'s drawing color, until a ``C``
changes it. ``CLS`` sets it back to the drawing color. ``M``\ x,y is a pixel
on the screen, whatever the view and the window. Where the pen stops is the
last point.

Copying Images
--------------

``GET`` copies a box of the picture into an array, and ``PUT`` draws it back,
anywhere on the screen. This is a quick way to draw the same shape over and
over, and to move a shape around:

.. code-block:: text

   10 SCREEN 2
   20 DIM A%(19)
   30 CIRCLE (5,5),4,3
   40 GET (0,0)-(9,11),A%
   50 FOR X=0 TO 300:PUT (X,150),A%:PUT (X,150),A%:NEXT

Line 40 copies the 10 by 12 pixel box round the circle into ``A%``, and line
50 moves the circle across the screen. Each ``PUT`` draws the circle with XOR,
which flips the bits of the pixels under it. The second ``PUT`` at the same
place flips them back, so the circle is gone and the picture under it is as
it was.

The box's corners are in either order, as for ``LINE``'s box. ``PUT``'s
point is the top left corner of the image. ``GET``'s box, and the image that
``PUT`` draws, must be wholly inside the view, or it's an ``Illegal function
call``.

The array must be big enough for the image, which takes this many bytes,
for a box W pixels wide and H high:

.. code-block:: text

   4+INT((W*BITS+7)/8)*H

BITS is 1 with 2 colors, 2 with 4 colors, and 4 with 16 colors. An integer
takes 2 bytes, a single 4, and a double 8. The circle's 10 by 12 box at 2 bits
takes 4+INT((10*2+7)/8)*12, which is 40 bytes, or 20 integers. ``DIM A%(19)``
has 20 elements, 0 to 19. The array can be any type but a string. With an
integer array, ``A%(0)`` is the width in bits, and ``A%(1)`` the height, as in
GW-BASIC.

The last word of ``PUT`` says how the image goes on the picture:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Action
     - What it does
   * - ``PSET``
     - Draws the image as it is.
   * - ``PRESET``
     - Draws the image with its colors reversed: palette index C becomes
       the last palette index less C, so with 4 colors, 0 becomes 3 and 1
       becomes 2.
   * - ``AND``
     - Keeps only the bits set both in the image and on the screen.
   * - ``OR``
     - Draws the image over the picture, keeping the bits already set.
   * - ``XOR``
     - Flips the bits on the screen where they are set in the image. This
       is what ``PUT`` does when the action is left out.

Pages and Animation
-------------------

A mode with more than one page has room for more than one picture. The
program draws on the active page while the visual page shows on the screen.
To animate without flicker, draw each new picture on a page that isn't
showing, then show it. This moves a ball across the screen:

.. code-block:: text

   10 SCREEN 1
   20 FOR X=0 TO 319 STEP 2
   30 P=1-P:SCREEN ,,P,1-P
   40 CLS 1:CIRCLE (X,120),10
   50 NEXT

The screen shows 60 frames a second. Line 30 swaps the pages each time round:
it draws on page P while page 1-P shows. A new visual page shows from the
start of the next frame, so the picture never shows half drawn, and
``SCREEN`` waits for it.

``PCOPY 1,2`` copies page 1 over page 2. Draw a background once, and copy it
to the page being drawn each time, instead of drawing it again.

``VSYNC`` gives the number of the frame the screen is on. It goes up by 1
each frame, and after 255 comes 0. This waits for the next frame:

.. code-block:: text

   10 A=VSYNC
   20 IF VSYNC=A THEN 20

To run a subroutine every few frames, use ``ON VSYNC``. A statement like
this, which runs a subroutine when something happens, is called an event
trap:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``ON VSYNC(N) GOSUB line``
     - Sets the subroutine to run every N frames, 1 to 32767. Leave out N
       to run it every frame. Line 0 takes the subroutine away.
   * - ``VSYNC ON``
     - Starts the trap.
   * - ``VSYNC OFF``
     - Stops the trap.
   * - ``VSYNC STOP``
     - Holds the trap. A frame that comes due while it's held runs
       the subroutine once at the next ``VSYNC ON``.

These work as ``ON TIMER`` does on the :doc:`basic` page, and the subroutine
runs between statements in the same way. ``ON VSYNC`` and ``VSYNC ON`` start
the count over. When the subroutine takes longer than N frames, it runs again
as soon as it returns, but only once. This sets one pixel a frame:

.. code-block:: text

   10 SCREEN 5:X=0
   20 ON VSYNC GOSUB 100:VSYNC ON
   30 GOTO 30
   100 PSET (X,100),3:X=(X+1) MOD 320:RETURN

The rules for all the event traps are under `Running a Subroutine When a
Button Goes Down`_.

Text With the Picture
---------------------

``SCREEN``'s console number puts the text with the picture. With console 1,
the text is over the picture. Text on a background of color 0 lets the
picture show through, and other background colors cover it. With console 2,
the text is on its own rows, under the picture. The text is 40 columns wide
in a 320-wide mode, and 80 in a 640-wide mode.

``VIEW PRINT`` keeps the text inside some of the lines, a text window, and
works on the text screen too. The text scrolls only inside the window, and
the rest stays where it is:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Statement
     - What it does
   * - ``VIEW PRINT T TO B``
     - Makes lines T to B the text window, across the whole width.
   * - ``VIEW PRINT (L,T)-(R,B)``
     - Makes the box from column L, line T to column R, line B the text
       window.
   * - ``VIEW PRINT``
     - Makes the whole text area the window again.

Lines and columns count from 1 at the top left. This keeps the score on the
top line while the lines under it scroll:

.. code-block:: text

   10 CLS:LOCATE 1,1:PRINT "SCORE: 0"
   20 VIEW PRINT 2 TO 24
   30 PRINT "Messages scroll here, under the score."

This keeps the text in a box at the bottom of the picture, as a message log:

.. code-block:: text

   10 SCREEN 2,1
   20 LINE (7,135)-(312,200),3,B
   30 VIEW PRINT (2,18)-(39,25)

``PRINT``, ``INPUT``, and ``CLS`` stay inside the window. ``LOCATE`` and
``CSRLIN`` count from the top left of the screen, and a ``LOCATE`` outside
the window is an ``Illegal function call``. ``POS``, ``TAB``, and ``PRINT``'s
commas count from the window's left column. A window must be at least 2 lines
high and 2 columns wide. ``VIEW PRINT`` doesn't clear anything.

At the prompt, the whole text area comes back when the window can't hold the
longest line that can be typed, 254 characters, within 10 of its lines.
``CONT`` sets the window again.

The Picture in XRAM
-------------------

The picture is in extended RAM (XRAM), which ``DEF SEG``, ``PEEK``, and
``POKE`` reach, as the :doc:`basic` page shows under Memory. Page 0 starts at
address 0, and each page follows the one before. The rows go from the top, and
each pixel takes 1, 2, or 4 bits, with the leftmost pixel in the top bits of
its byte. A row of a 320-wide mode is 40, 80, or 160 bytes, and a row of a
640-wide mode is 80 bytes, so in mode 5, page 1 starts at 16000. This sets the
first 4 pixels of mode 1:

.. code-block:: text

   10 SCREEN 1:DEF SEG
   20 POKE 0,&HF0

A program can use XRAM from 0 to &H95FF. The picture's pages start at 0, so
the space above the last page is free for the program's own data: in mode
5, 32000 to &H95FF. ``SCREEN`` with a mode clears all of 0 to &H95FF, not
only the mode's pages, so put data there after the ``SCREEN``. XRAM from
&H9600 up is reserved for BASIC.

Porting Graphics
----------------

GW-BASIC programs draw the same pictures here, with a few changes:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - In the listing
     - Write here
   * - ``SCREEN 1``, 320x200 with 4 colors
     - ``SCREEN 5``, or ``SCREEN 2`` for 320x240.
   * - ``SCREEN 7``, 320x200 with 16 colors
     - ``SCREEN 6``.
   * - ``SCREEN 2``, 640x200 with 2 colors
     - ``SCREEN 11``, which is 640x400, then ``WINDOW SCREEN
       (0,0)-(639,199)`` to keep the program's coordinates.
   * - ``CIRCLE`` with an aspect of 5/6, for round circles
     - Leave the aspect out. The pixels are square.
   * - ``COLOR b,p`` in ``SCREEN 1``, which picks the background and a
       set of colors
     - Set the colors of the palette indexes with ``PALETTE``, as `Colors`_
       shows.
   * - ``PALETTE`` colors
     - Turn them into colors with the formula in `Colors`_.
   * - ``SCREEN 0``
     - ``SCREEN``.
   * - ``DRAW "X"+VARPTR$(A$)``
     - ``DRAW "XA$;"``.

A few things work differently. ``SCREEN`` with the mode already on starts the
mode over, where GW-BASIC keeps the picture. ``CLS`` clears to the background
color that ``COLOR`` sets, and ``CLS 1`` leaves the text. A ``COLOR`` past the
mode's last palette index draws in the last palette index, where GW-BASIC gives
``Illegal function call``.


Sound
=====

BASIC plays music and sound effects on the Yamaha OPL2, an FM synthesizer.
It has 9 channels, numbered 0 to 8, and each plays one note at a time.
``PLAY`` plays music, and ``SFX`` plays sound effects over it.

Playing Music
-------------

``PLAY`` plays a string of notes:

.. code-block:: text

   PLAY "T140 O4 L8 CDEFGAB>C"

That's a scale at 140 beats a minute, from the C of octave 4, in eighth
notes. Middle C is the C of octave 4.

``PLAY`` can play up to 9 strings at once, each on its own channel, counting
up from channel 0. Each string is a part of the music, and the parts start
together:

.. code-block:: text

   10 M$="@40 L4 EDCD EEE2"
   20 B$="@32 O2 L2 C G C G"
   30 PLAY M$,B$

That plays a tune on a violin, instrument 40, over a bass line, instrument
32.

These are the commands of the music language:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Command
     - What it does
   * - ``A`` to ``G``
     - Plays a note. ``#`` or ``+`` after it makes it sharp, and ``-`` flat.
       A length can follow, so ``C8`` is an eighth note.
   * - ``N``\ n
     - Plays note n, 1 to 114, numbered as in MIDI: ``N60`` is middle C,
       and ``N69`` is the A of 440 Hz. ``N0`` is a rest.
   * - ``O``\ n
     - Sets the octave, 0 to 8. It starts at 4. The highest note is the F#
       of octave 8.
   * - ``>`` and ``<``
     - Go up or down an octave, but not above 8 or below 0.
   * - ``L``\ n
     - Sets the length of the notes that follow: ``L1`` is a whole note,
       ``L4`` a quarter note, and ``L64`` the shortest. It starts at 4.
   * - ``R``\ n or ``P``\ n
     - A rest of length n.
   * - ``.``
     - After a note or a rest, makes it half as long again. ``A..`` is
       9/4 of its length.
   * - ``&``
     - Ties the note before it to the note after it, so the second isn't
       played again. When the second note is different, the pitch changes
       without a new start.
   * - ``T``\ n
     - Sets the tempo, the quarter notes in a minute, 32 to 255. It starts
       at 120.
   * - ``MN``, ``ML``, ``MS``
     - Music normal, legato, or staccato: each note sounds for 7/8 of its
       length, all of it, or 3/4 of it. It starts with ``MN``.
   * - ``MF``, ``MB``
     - Music foreground or background, below.
   * - ``@``\ n
     - Picks the instrument for this part, 0 to 127.
   * - ``V``\ n
     - Sets the volume, 0 to 15. It starts at 15, the loudest. Each step
       down is about 3 dB quieter, and 0 is silent.
   * - ``@V``\ n
     - Sets the volume in finer steps, 0 to 127. ``V``\ n is the same as
       ``@V``\ 8n+7.
   * - ``X``\ string\ ``;``
     - Plays the commands in a string variable, as with ``DRAW``.

A number can be a variable, as in ``"O=N;"``, as with ``DRAW``. Spaces and
``;`` between commands are skipped, and a comma between them is an ``Illegal
function call``. Lowercase letters work too.

A note can be tuned a few cents sharp or flat, for music that isn't on a
piano's notes. After the note, its length, and any dots, write ``+`` or
``-`` and the cents, 1 to 99: ``E4-14`` is a quarter-note E, 14 cents flat.
``N64-14`` is the same note.

The tempo belongs to the whole of the music, so a ``T`` in one part changes
the tempo of every part, at that place in the music.

Each part keeps its settings for the next ``PLAY``: the octave, length,
volume, instrument, and ``MN``, ``ML``, or ``MS`` of the first string carry
on in the first string of the next ``PLAY``, and so on. The tempo, and
``MF`` or ``MB``, carry on too. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, and
changing a line start them all over, and put back the standard instruments.
``CHAIN`` keeps them, and the music goes on playing.

The first ``PLAY``, ``SFX``, or ``INSTRUMENT`` after ``RUN`` takes a moment.
To keep that delay off the first sound, put ``INSTRUMENT`` near the start of
the program. At the start, the instruments are as ``INSTRUMENT`` puts them,
so it changes nothing.

Instruments
-----------

BASIC has the 128 instruments of General MIDI, numbered 0 to 127: 0 is a
piano, 40 a violin, 73 a flute, and so on. These are one less than the
numbers in most General MIDI charts, which count from 1. ``@n`` in a string
picks the instrument for that part.

The OPL2 makes a sound from two operators, each a wave with a volume that
changes over time. The first, the modulator, changes the sound of the
second, the carrier, which is the one you hear. ``INSTRUMENT`` changes the
operators of an instrument:

.. code-block:: text

   INSTRUMENT 0,"OP2 RR3"

That gives the piano's carrier a slower release, so its notes ring on, and
leaves the rest of the piano as it was. The string is a list of settings to
change. Each is a name and a number, and spaces between them are optional.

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
     - The modulator's feedback into itself, which makes the sound harsher.
   * - ``ADD``
     - 0 or 1
     - 1 adds the two operators' sounds together, instead of FM.
   * - ``AR``, ``DR``, ``RR``
     - 0 to 15
     - The attack, decay, and release: how fast the volume rises at the
       start of a note, falls to the sustain level, and dies away after
       the note. 15 is the fastest, and 0 doesn't move, so ``AR0`` never
       sounds and ``RR0`` never ends.
   * - ``SL``
     - 0 to 15
     - The sustain level the decay falls to. 0 is the loudest.
   * - ``SUS``
     - 0 or 1
     - 1 holds the sustain level until the note ends.
   * - ``TL``
     - 0 to 63
     - The operator's volume, in steps of 0.75 dB. 0 is the loudest.
   * - ``ML``
     - 0 to 15
     - The operator's pitch, as a multiple of the note's: 0 is half, 1 to
       10 are 1 to 10 times, 11 is 10 times, 12 and 13 are 12 times, and 14
       and 15 are 15 times.
   * - ``WF``
     - 0 to 3
     - The wave: a sine, half a sine, a sine with the bottom half turned
       up, or a quarter of a sine.
   * - ``KSL``
     - 0 to 3
     - How much quieter higher notes are: 0 not at all, 1 by 3 dB an
       octave, 2 by 1.5 dB, and 3 by 6 dB.
   * - ``KSR``
     - 0 or 1
     - 1 makes the attack, decay, and release faster for higher notes.
   * - ``AM``
     - 0 or 1
     - 1 adds tremolo, a wobble in the volume.
   * - ``VIB``
     - 0 or 1
     - 1 adds vibrato, a wobble in the pitch.

This makes instrument 80 a buzzy lead:

.. code-block:: text

   INSTRUMENT 80,"FB5 OP1 AR15 DR4 SL3 RR6 TL20 ML1 WF1"
   INSTRUMENT 80,"OP2 AR15 DR2 SL2 RR5 TL0 ML1"

A change is heard from the next note that the instrument plays. A note that's
already sounding keeps the old sound. ``INSTRUMENT 80`` puts instrument 80
back as it was, ``INSTRUMENT "OPL"`` puts back the settings below, and
``INSTRUMENT`` alone puts back every instrument and drum, and the settings
below.

``INSTRUMENT "OPL"`` changes the settings of the whole synthesizer:

.. list-table::
   :widths: 20 20 60
   :header-rows: 1

   * - Setting
     - Range
     - What it does
   * - ``RM``
     - 0 or 1
     - Rhythm mode, for drums, below. It starts at 0.
   * - ``VI``
     - 0 or 1
     - How deep the vibrato is: 0 is about 7 cents, and 1 about 14. It
       starts at 1.
   * - ``TR``
     - 0 or 1
     - How deep the tremolo is: 0 is about 1 dB, and 1 about 4.8 dB. It
       starts at 1.

Drums
-----

The OPL2 has five drums: a bass drum, a snare drum, a tom-tom, a cymbal, and
a hi-hat. They play on channels 6, 7, and 8, while rhythm mode is on.
``INSTRUMENT "OPL","RM1"`` turns it on, and ``"RM0"`` turns it off. While
it's on, the music has the other 6 channels, 0 to 5. A drum part, in
``PLAY`` or ``SFX``, while rhythm mode is off is an ``Illegal function
call``.

The drums play from a drum part, a string that starts with ``@D``. It is the
last string of a ``PLAY``, after as many as 6 other parts:

.. code-block:: text

   10 INSTRUMENT "OPL","RM1"
   20 M$="@40 L4 EDCD EEE2"
   30 B$="@32 O2 L2 C G C G"
   40 D$="@D B4 H8H8 S4 H8H8 B4 H8H8 S4 H8H8"
   50 PLAY M$,B$,D$

A drum part has commands of its own, because several drums can sound at
once. The drums written before a number sound together, for that length:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Command
     - What it does
   * - ``@D``
     - Makes the string the drum part. It must come first.
   * - ``B``, ``S``, ``M``, ``C``, ``H``
     - The bass drum, snare drum, tom-tom, cymbal, and hi-hat.
   * - ``!``
     - After a drum, makes it accented.
   * - n
     - Sounds the drums written since the last number, and waits for a note
       of length n, 1 to 64. ``BH4`` sounds the bass drum and the hi-hat
       for a quarter note. A drum part ends with a number.
   * - ``V``\ n
     - Sets the volume of the drums that aren't accented, 0 to 15. It
       starts at 15.
   * - ``@A``\ n
     - Sets the volume of the accented drums, 0 to 15. It starts at 15.
   * - ``@BD``\ n
     - Tunes the bass drum to note n, numbered as for ``N``.
   * - ``@SH``\ n
     - Tunes the snare drum and the hi-hat, which share a pitch.
   * - ``@MC``\ n
     - Tunes the tom-tom and the cymbal, which share a pitch.

``T``, ``R``, ``.``, ``X``, and variables work in a drum part as in the other
parts. The drums start tuned with ``@BD35 @SH52 @MC42``. Some drums share
parts of the synthesizer, so a change to one drum can change the sound of
another.

``INSTRUMENT`` changes a drum as it does an instrument, with ``"B"``,
``"S"``, ``"M"``, ``"C"``, or ``"H"`` for the drum's name. The bass drum has
two operators, as an instrument has. The other four have one each, so they
take no ``OP``, ``FB``, or ``ADD``. ``INSTRUMENT "B"`` alone puts the bass
drum back as it was, and so on.

Changing rhythm mode while anything is playing on channels 6, 7, and 8 is an
``Illegal function call``. Stop the sound first with ``PLAY 0`` and ``SFX
0``.

Sound Effects
-------------

``SFX`` plays a sound effect right away, over the music, in the same music
language:

.. code-block:: text

   SFX "@127 T150 O6 L32 CGC<G>C"

An effect takes the highest channel that isn't playing another effect,
counting down from channel 8, or from channel 5 while rhythm mode is on.
When the music is using that channel, its part goes quiet while the effect
plays, and comes back in time with the rest of the music. So put the least
important part of the music last in its ``PLAY``. An effect can have several
strings, which start together, to play a chord. An effect that starts with
``@D`` plays the drums, in place of the music's drums.

Each effect starts from the standard settings: octave 4, length 4, tempo 120,
volume 15, instrument 0, and ``MN``. Only ``MF`` and ``MB`` carry on from one
``SFX`` to the next. A ``T`` in an effect doesn't change the music's tempo.
A string of an effect can be up to 32 notes, rests, and ``T`` commands long.
A longer one is an ``Illegal function call``, and nothing plays. When there
aren't enough channels for an effect, it isn't played, or with ``MF``,
``SFX`` waits for one.

Music in the Background
-----------------------

With ``MF``, which is how ``PLAY`` starts, the program waits for the music
to finish before it goes on. With ``MB``, the program goes on while the
music plays, and the next ``PLAY`` follows on from where it ends. Each
channel holds 32 notes and rests, and ``PLAY`` waits while there isn't room
for more. ``SFX`` starts with ``MB``, so it doesn't wait. An ``MF`` in an
effect makes ``SFX`` wait for the effect to end.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``PLAY 0``
     - Stops the music at once, and throws away what's waiting to play.
   * - ``SFX 0``
     - Stops the sound effects at once.
   * - ``PLAY(0)``
     - Gives the time the music in the background has left, in 60ths of a
       second.
   * - ``ON PLAY(N) GOSUB line``
     - Runs the subroutine when the music in the background has less than
       N 60ths of a second left, 1 to 32767. Line 0 takes the subroutine
       away.
   * - ``PLAY ON``
     - Starts the trap.
   * - ``PLAY OFF``
     - Stops the trap.
   * - ``PLAY STOP``
     - Holds the trap until the next ``PLAY ON``.

``ON PLAY`` is an event trap, as ``ON VSYNC`` is. It keeps the music going, by
giving the program the time to queue the next part before the music runs out.
This plays a phrase over and over, and queues it again a second before it ends:

.. code-block:: text

   10 ON PLAY(60) GOSUB 100:PLAY ON
   20 GOSUB 100
   30 GOTO 30
   100 PLAY "MB T120 L8 CDEFGFED":RETURN

The subroutine runs once, and not again until a ``PLAY`` queues more music. So
it runs even for a phrase shorter than N, and it doesn't run over and over when
the program stops queuing music. Music played with ``MF`` never runs it. After
``PLAY 0``, ``ON PLAY`` doesn't run again until the next ``PLAY``, so stopped
music stays stopped. ``PLAY(0)`` gives 0 for music played with ``MF``, and
doesn't count sound effects. It counts at the tempo that is playing now, so a
``T`` that the music hasn't reached yet isn't counted.

Ctrl-C stops the music and the sound effects, while a program runs and at
the prompt, so music left playing can always be stopped. ``END``, ``STOP``,
and an error leave them playing. When ``ON PLAY`` is set, ``CONT`` after a
Ctrl-C starts the music again.

Porting Music
-------------

GW-BASIC's ``PLAY`` strings play here, with these changes:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - In the listing
     - Write here
   * - ``O``\ n
     - ``O``\ n+2. GW-BASIC's octaves are two lower, so a string with no
       ``O`` plays in GW-BASIC's octave 4, which is ``O6`` here.
       GW-BASIC's octave 6 goes above the OPL2's highest note, from its G
       up.
   * - ``N``\ n
     - ``N``\ n+35.
   * - ``SOUND``
     - An ``SFX`` string.

GW-BASIC's ``PLAY(0)`` counts notes, and here it counts 60ths of a second.
An MSX drum string needs ``@D`` at its start, and rhythm mode on. MSX's
``@n`` numbers are a different set of instruments.


Direct Input
============

``INKEY$`` and ``INPUT$``, on the :doc:`basic` page, read the characters the
keys type. The functions here read the keyboard, the gamepads, and the
tablet as they are at that moment, and never wait. A game can tell which
keys are held down, and how far a stick is pushed.

Keyboard
--------

``KEYBOARD(N)`` gives -1 while key N is down, and 0 while it's up. N is the
key's keycode, its number in the USB standard. A keycode is a place on the
keyboard, not a letter, so ``KEYBOARD(4)`` is the key where A is on a US
keyboard, whatever the keyboard's language. These are some of them:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Keys
     - Keycodes
   * - A to Z
     - 4 to 29
   * - 1 to 9, 0
     - 30 to 39
   * - Enter, Escape, Backspace, Tab, Space
     - 40, 41, 42, 43, 44
   * - Right, Left, Down, Up
     - 79, 80, 81, 82
   * - Left Ctrl, Left Shift, Left Alt
     - 224, 225, 226
   * - Right Ctrl, Right Shift, Right Alt
     - 228, 229, 230

The RIA page lists every keycode under :ref:`Keyboard <ria-keyboard>`.
``KEYBOARD(0)`` is -1 while no key is down. ``KEYBOARD(1)``,
``KEYBOARD(2)``, and ``KEYBOARD(3)`` are -1 while the Num Lock, Caps Lock,
and Scroll Lock lights are on.

This draws with the arrow keys, diagonally too when two are held, and Escape
ends it:

.. code-block:: text

   10 SCREEN 2:X=160:Y=120
   20 PSET (X,Y)
   30 X=X+KEYBOARD(80)-KEYBOARD(79)
   40 Y=Y+KEYBOARD(82)-KEYBOARD(81)
   50 A=VSYNC
   60 IF VSYNC=A THEN 60
   70 IF KEYBOARD(41)=0 THEN 20

Lines 50 and 60 wait for the next frame, so the line grows a pixel a frame.

Gamepads
--------

``GAMEPAD(P,O)`` gives byte O of gamepad P, 1 to 4:

.. list-table::
   :widths: 10 90
   :header-rows: 1

   * - O
     - What it gives
   * - 0
     - The d-pad: 1 up, 2 down, 4 left, and 8 right. 128 while the
       gamepad is connected. 16, 32, and 64 tell what kind of gamepad it
       is, so test the d-pad with ``AND``.
   * - 1
     - The sticks as directions. The left stick: 1 up, 2 down, 4 left, and
       8 right. The right stick: 16 up, 32 down, 64 left, and 128 right.
   * - 2
     - Buttons: 1 A, 2 B, 4 C, 8 X, 16 Y, 32 Z, 64 L1, and 128 R1.
   * - 3
     - Buttons: 1 L2, 2 R2, 4 Select, 8 Start, 16 Home, 32 L3, and 64 R3.
   * - 4, 5
     - The left stick, across and down, -128 to 127.
   * - 6, 7
     - The right stick, across and down, -128 to 127.
   * - 8, 9
     - The left and right triggers, 0 to 255.

A byte of buttons has a bit for each button, which ``AND`` tests:
``GAMEPAD(1,2) AND 1`` is not 0 while the first gamepad's A button is down.
On a PlayStation gamepad, A is Cross, B is Circle, X is Square, and Y is
Triangle. The RIA page has more about the buttons under :ref:`Gamepads
<ria-gamepads>`.

This prints the first gamepad's left stick, from -128 at the left to 127 at
the right, and the d-pad works too:

.. code-block:: text

   10 X=GAMEPAD(1,4)
   20 IF GAMEPAD(1,0) AND 4 THEN X=-128
   30 IF GAMEPAD(1,0) AND 8 THEN X=127
   40 PRINT X:GOTO 10

Tablet
------

The tablet is the mouse, a pen tablet, or a touchscreen. ``TABLET`` reads
where it points, and its buttons. Each finger on a touchscreen is a
contact, 0 to 7, and a mouse or a pen is contact 0.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Function or statement
     - What it gives or does
   * - ``TABLET(C,0)``
     - The buttons of contact C: 1 left, 2 right, 4 middle, 8 back, 16
       forward, and 128 when a pen hovers. The tip of a pen, and a finger
       on a touchscreen, are the left button.
   * - ``TABLET(C,1)``
     - Where contact C is across, in pixels on the screen.
   * - ``TABLET(C,2)``
     - Where contact C is down, in pixels on the screen.
   * - ``TABLET(-1)``
     - The pointer's shape.
   * - ``TABLET(-3)``
     - How far the scroll wheel turned since the last time, -128 to 127.
   * - ``TABLET(-4)``
     - The same, for scrolling sideways.
   * - ``TABLET(-1)=N``
     - A statement: sets the pointer's shape.
   * - ``TABLET(-2)=N``
     - A statement: 1 lets the mouse select and paste the text on the
       screen, and 0 stops it.

With console 0 or 1, the pixels on the screen are the picture's coordinates.
With console 2, the picture and the text under it sit in the middle of the
screen, so the picture starts lower down.

Read ``TABLET(C,0)`` first. ``TABLET(C,1)`` and ``TABLET(C,2)`` then give the
position from that same moment. This draws while the left button is down:

.. code-block:: text

   10 SCREEN 5
   20 IF (TABLET(0,0) AND 1)=0 THEN 20
   30 PSET (TABLET(0,1),TABLET(0,2)),3
   40 GOTO 20

``TABLET(-1)=N`` and ``TABLET(-2)=N`` are statements, though they look like
functions. Pointer shape 0 hides the pointer, so that the program can draw
its own, and 1 is the arrow. The RIA page lists the other shapes under
:ref:`Tablet <ria-tablet>`. At the prompt, the pointer is always the arrow,
and the mouse always selects text. ``RUN``, ``NEW``, ``CLEAR``, ``LOAD``,
``CHAIN``, and changing a line put them back that way.

Running a Subroutine When a Button Goes Down
--------------------------------------------

An event trap, as `Pages and Animation`_ introduces with ``ON VSYNC``, can run
a subroutine whenever a key, a gamepad button, or a tablet button goes down:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``ON KEYBOARD GOSUB line``
     - Sets the subroutine to run when a key goes down.
   * - ``ON GAMEPAD GOSUB line``
     - Sets the subroutine to run when a button or the d-pad goes down on
       any gamepad, the buttons of the triggers too.
   * - ``ON TABLET GOSUB line``
     - Sets the subroutine to run when a tablet button goes down, a finger
       touches a touchscreen, or the scroll wheel moves.
   * - ``KEYBOARD ON``, ``GAMEPAD ON``, ``TABLET ON``
     - Starts the trap.
   * - ``KEYBOARD OFF``, ``GAMEPAD OFF``, ``TABLET OFF``
     - Stops the trap.
   * - ``KEYBOARD STOP``, ``GAMEPAD STOP``, ``TABLET STOP``
     - Holds the trap. A button that goes down while it's held runs the
       subroutine at the next ``ON``.

These work as ``ON TIMER`` does on the :doc:`basic` page. Line 0, as in ``ON
KEYBOARD GOSUB 0``, takes the subroutine away. The subroutine runs between
statements, and the program goes on where it was when the subroutine
returns. Buttons that go down before the next statement run the subroutine
once, so the subroutine reads ``KEYBOARD``, ``GAMEPAD``, or ``TABLET`` to see
which are down. A button coming back up never runs it, nor does a stick or
moving the pointer, and nor does a button that is already down at ``ON``.

This prints ``KEY`` each time a key goes down, and ends at Escape:

.. code-block:: text

   10 ON KEYBOARD GOSUB 100:KEYBOARD ON
   20 GOTO 20
   100 IF KEYBOARD(41) THEN END
   110 PRINT "KEY":RETURN

While a subroutine runs, its own trap is held, so it doesn't run inside
itself. Another trap's subroutine can run inside it. Traps wait while an
``ON ERROR`` handler runs, until its ``RESUME``. They never run in a line
typed at the prompt.

``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and changing a line turn
the traps off, and forget their subroutines. All of this is true of ``ON
VSYNC`` and ``ON PLAY`` too.


Index of Keywords
=================

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Keyword
     - Section
   * - ``CIRCLE``
     - `Circles and Arcs`_
   * - ``CLS``
     - `Clearing the Screen`_
   * - ``COLOR``
     - `Colors`_
   * - ``DRAW``
     - `Drawing With Strings`_
   * - ``GAMEPAD``
     - `Gamepads`_, `Running a Subroutine When a Button Goes Down`_
   * - ``GET``
     - `Copying Images`_
   * - ``INSTRUMENT``
     - `Instruments`_, `Drums`_
   * - ``KEYBOARD``
     - `Keyboard`_, `Running a Subroutine When a Button Goes Down`_
   * - ``LINE``
     - `Lines and Boxes`_
   * - ``PAINT``
     - `Filling`_
   * - ``PALETTE``
     - `Colors`_
   * - ``PCOPY``
     - `Pages and Animation`_
   * - ``PLAY``
     - `Playing Music`_, `Music in the Background`_, `Running a Subroutine
       When a Button Goes Down`_
   * - ``PMAP``
     - `Views and Windows`_
   * - ``POINT``
     - `Points`_
   * - ``PRESET``
     - `Points`_
   * - ``PSET``
     - `Points`_
   * - ``PUT``
     - `Copying Images`_
   * - ``SCREEN``
     - `Graphics Modes`_, `Pages and Animation`_
   * - ``SFX``
     - `Sound Effects`_, `Music in the Background`_
   * - ``TABLET``
     - `Tablet`_, `Running a Subroutine When a Button Goes Down`_
   * - ``VIEW``
     - `Views and Windows`_
   * - ``VIEW PRINT``
     - `Text With the Picture`_
   * - ``VSYNC``
     - `Pages and Animation`_, `Running a Subroutine When a Button Goes
       Down`_
   * - ``WINDOW``
     - `Views and Windows`_
