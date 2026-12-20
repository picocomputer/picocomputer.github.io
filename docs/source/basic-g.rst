============================
BASIC G
============================

This page shows you how to draw pictures, play music and sound effects, and
read the keyboard, gamepads, and tablet from your program. It all works the
same in both dialects, except where it says otherwise.


Graphics
========

A graphics mode turns the screen into a picture made of pixels, the small
dots that your program colors in. ``PSET`` colors one pixel, ``LINE`` and
``CIRCLE`` draw shapes, and ``PAINT`` fills them in.

Graphics Modes
--------------

``SCREEN`` turns on a graphics mode, and ``SCREEN`` alone goes back to the
text screen. This draws a circle in the middle of the screen, waits for a
key, and goes back to the text screen:

.. code-block:: text

   10 SCREEN 2
   20 CIRCLE (160,120),50
   30 IF INKEY$="" THEN 30
   40 SCREEN

The mode sets the size of the picture, in pixels, and how many colors it can
show:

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

A page is a whole picture, and a mode with more than one page can hold more
than one picture at a time. `Pages and Animation`_ shows what they're for.
When the picture is shorter than the screen, a few rows of text fit under it,
and the last column says how many. `Text With the Picture`_ shows how to put
your text there.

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
     - Where the text goes: 0 for no text, 1 over the picture, or 2 in the
       rows under it.
   * - apage
     - The active page, the one your drawing goes on.
   * - vpage
     - The visual page, the one on the screen.

Leave out a number to keep it as it is, but keep the commas before the
numbers you give, so that BASIC can tell which is which:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Statement
     - What it does
   * - ``SCREEN 2``
     - Turns on mode 2, with no text, drawing on page 0 and showing it.
   * - ``SCREEN 8,2``
     - Turns on mode 8, with 7 rows of text under the picture.
   * - ``SCREEN 5,,1,0``
     - Turns on mode 5, drawing on page 1 while page 0 shows.
   * - ``SCREEN ,,0,1``
     - Keeps the mode, and draws on page 0 while page 1 shows.
   * - ``SCREEN ,,1``
     - Keeps the mode, and draws on page 1 and shows it.
   * - ``SCREEN ,1``
     - Keeps the mode and the pages, and puts the text over the picture.
   * - ``SCREEN``
     - Goes back to the text screen.

``SCREEN`` with a mode always starts fresh: it clears every page and starts
every graphics setting over, even when that mode is already on. To change only
the console or the pages, leave the mode out, as in ``SCREEN ,,0,1``. Console
2 needs a mode with rows of text under the picture.

Coordinates
-----------

A place on the screen is given by two coordinates, x and y, counted in pixels
from 0, 0 at the top left corner. x goes across to the right, and y goes
down. In mode 2, the bottom right corner is 319, 239. This sets the pixel in
each corner:

.. code-block:: text

   10 SCREEN 2
   20 PSET (0,0):PSET (319,0)
   30 PSET (0,239):PSET (319,239)

A coordinate can be off the screen, from -32768 to 32767. The part of a
drawing that's off the screen isn't drawn, so a circle can hang over the
edge. Where a coordinate has a fraction, dialect 4 rounds it down, and
dialect 5 rounds it to the nearest whole number.

Each drawing statement remembers where it drew last: the end of a line, or
the center of a circle. This is the last point. ``STEP`` before a pair of
coordinates counts them from the last point, instead of from the top left
corner, so ``PSET STEP (2,0)`` sets the pixel 2 to the right of the last
one. A new mode puts the last point in the middle of the screen, and
``POINT``, under `Points`_, tells you where it is.

Colors
------

The palette is the list of colors that a mode can show. A pixel holds a
palette index, the number of a color in the palette: 0 and 1 in a mode with 2
colors, 0 to 3 with 4 colors, or 0 to 15 with 16 colors. So the highest
palette index is 1, 3, or 15. ``COLOR`` and the drawing statements take a
palette index, and ``PALETTE`` sets the color that a palette index shows.
Change that color, and everything already drawn with that palette index
changes with it.

A color for ``PALETTE`` mixes red, green, and blue, each 0 to 31, like this:

.. code-block:: text

   color = red + 32 + 64*green + 2048*blue

Always add the 32. It makes the color solid. Without it, the color is
see-through. :doc:`vga` explains the colors in full under Colors and
Palettes.

.. code-block:: text

   COLOR drawing,background
   PALETTE index,color

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``COLOR 2``
     - Draws in palette index 2 when a drawing statement leaves out its
       color.
   * - ``COLOR ,1``
     - Makes palette index 1 the background, which ``CLS`` clears to and
       ``PRESET`` draws in.
   * - ``COLOR``
     - Puts the colors back as they start: drawing in the highest palette
       index, on a background of 0.
   * - ``PALETTE 0,32+2048*31``
     - Makes palette index 0 show bright blue.
   * - ``PALETTE``
     - Resets the palette to the colors that every mode starts with.

A new mode draws in the highest palette index, on a background of 0. Its
palette starts with the first colors of the text: black and white with 2
colors; black, red, green, and yellow with 4; and the 16 text colors with 16.
``PALETTE``'s index must be a palette index of the mode.

This draws a disc once, and then makes it flash red and blue by changing the
color of palette index 1:

.. code-block:: text

   10 SCREEN 2
   20 CIRCLE (160,120),50,1:PAINT (160,120),1
   30 PALETTE 1,32+31:GOSUB 100
   40 PALETTE 1,32+2048*31:GOSUB 100
   50 GOTO 30
   100 T#=TIMER(.001):WHILE TIMER(.001)-T#<300:WEND:RETURN

``COLOR`` sets the color of your text too, as the :doc:`basic` page shows. A
drawing color past the highest palette index draws in the highest one, but
the text still gets the color you gave. In a 4-color mode, ``COLOR 12``
draws in palette index 3, and prints text in color 12. In a graphics mode,
``COLOR``'s background doesn't change the background of the text.

Points
------

``PSET`` colors one pixel, ``PRESET`` erases one, and ``POINT`` tells you
the color of a pixel, or where the last point is:

.. code-block:: text

   PSET (x,y),color
   PRESET (x,y),color
   POINT(x,y)
   POINT(n)

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``PSET (10,20)``
     - Sets the pixel at 10, 20 to the drawing color.
   * - ``PSET (10,20),1``
     - Sets it to palette index 1.
   * - ``PRESET (10,20)``
     - Sets it to the background color, which erases it.
   * - ``POINT(10,20)``
     - Gives the palette index of the pixel at 10, 20, or -1 when it's off
       the screen, or outside the view that `Views and Windows`_ sets.
   * - ``POINT(0)``, ``POINT(1)``
     - Give the last point's x and y, in pixels.
   * - ``POINT(2)``, ``POINT(3)``
     - Give the last point's x and y in the window's coordinates, which
       `Views and Windows`_ explains.

``PSET`` in a loop draws a line one pixel at a time, and ``PRESET`` rubs it
out again, from the far end back:

.. code-block:: text

   10 SCREEN 2
   20 FOR I=0 TO 100:PSET (I,I):NEXT
   30 FOR I=100 TO 0 STEP -1:PRESET (I,I):NEXT

Lines and Boxes
---------------

``LINE`` draws a line from one point to another, or a box:

.. code-block:: text

   LINE (x1,y1)-(x2,y2),color,B,style

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it draws
   * - ``LINE (0,0)-(319,239)``
     - A line from corner to corner, in the drawing color.
   * - ``LINE -(100,50),2``
     - A line from the last point, in palette index 2.
   * - ``LINE (10,10)-(100,60),2,B``
     - A box, with the two points at opposite corners.
   * - ``LINE (10,10)-(100,60),2,BF``
     - A filled box.
   * - ``LINE (0,0)-(99,99),,B``
     - A box in the drawing color. Leave out the color, but keep its comma.
   * - ``LINE (0,200)-(319,200),3,,&HF0F0``
     - A dashed line: 4 pixels drawn and 4 left out, over and over.

After ``LINE``, the last point is x2, y2. ``STEP`` before the second point
counts it from the first. This draws a staircase:

.. code-block:: text

   10 SCREEN 2
   20 LINE (20,200)-STEP (40,0)
   30 FOR I=1 TO 6
   40 LINE -STEP (0,-30):LINE -STEP (40,0)
   50 NEXT

The style is a pattern of 16 pixels, given as a 16-bit number, which is
easiest to write in hexadecimal. Reading from the top bit down, each 1 draws
a pixel and each 0 skips one, and the pattern repeats all along the line.
``&HF0F0`` is 4 pixels drawn and 4 skipped, and ``&HAAAA`` is a dotted line.
``BF`` ignores the style.

Circles and Arcs
----------------

``CIRCLE`` draws a circle round a center point, with a radius in pixels:

.. code-block:: text

   CIRCLE (x,y),radius,color,start,end,aspect

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it draws
   * - ``CIRCLE (160,120),50``
     - A circle, in the drawing color.
   * - ``CIRCLE (160,120),60,2,,,.5``
     - An ellipse in palette index 2, 60 pixels to each side and 30 up and
       down.
   * - ``CIRCLE (160,120),40,3,0,3.1416``
     - The top half of a circle, an arc from 0 to 180 degrees.
   * - ``CIRCLE (160,120),40,3,-.7854,-5.4978``
     - A circle with a slice cut out on the right, like a pie chart: the
       arc goes from 45 to 315 degrees, with a line to the center at each
       end.

The aspect is the height of the ellipse over its width. Leave it out, and
it's 1, a round circle, since the pixels are square. With an aspect over 1,
the radius is the height instead of the width. This draws 10 ellipses inside
one another, from wide and flat to tall and thin:

.. code-block:: text

   10 SCREEN 2
   20 FOR I=1 TO 10
   30 CIRCLE (160,120),100,,,,I/5
   40 NEXT

The start and end are angles in radians, from -2π to 2π. To turn degrees
into radians, multiply them by 3.1416 and divide by 180. An angle of 0 points
right, and the angles go round counterclockwise, as on a graph, so 90
degrees, or 1.5708, is straight up. The arc goes counterclockwise from the
start to the end. Leave out the start to start at 0, and the end to go all
the way round. A negative angle draws a line from that end of the arc to the
center, as for a slice of pie.

After ``CIRCLE``, the last point is the center.

Filling
-------

``PAINT`` fills an area with color. It starts at a point inside the area and
spreads out until it meets a border:

.. code-block:: text

   PAINT (x,y),color,border

This draws a box with a border in palette index 2, and fills it with palette
index 1:

.. code-block:: text

   10 SCREEN 2
   20 LINE (10,10)-(100,150),2,B
   30 PAINT (50,50),1,2

Leave out the border, and ``PAINT`` stops at the fill color. Leave out both,
and it fills with the drawing color. The area must be closed all round, or
the paint leaks out through the gap and fills the rest of the screen.
Starting on the border, or outside the view, paints nothing. A very
complicated area can stop with ``Out of memory``. Ctrl-C stops ``PAINT``.

Patterns
~~~~~~~~

The color can also be a string, which paints a pattern, called a tile. Each
character of the string is a row of the tile, and the rows repeat down the
screen. A row is one byte of the picture: 8 pixels in a mode with 2 colors,
4 with 4 colors, or 2 with 16 colors. A tile can be up to 64 rows. With a
tile, leave out the border, and ``PAINT`` stops at the drawing color.

With 2 colors, each bit of a row is a pixel, from the top bit on the left. A 1
bit is palette index 1, and a 0 bit is palette index 0. This fills a circle
with a pattern of X's:

.. code-block:: text

   10 SCREEN 1
   20 CIRCLE (160,120),100
   30 T$=CHR$(&H81)+CHR$(&H42)+CHR$(&H24)+CHR$(&H18)
   40 T$=T$+CHR$(&H18)+CHR$(&H24)+CHR$(&H42)+CHR$(&H81)
   50 PAINT (160,120),T$,1

.. code-block:: text

   Row      Bits       Pixels
   &H81     10000001   X......X
   &H42     01000010   .X....X.
   &H24     00100100   ..X..X..
   &H18     00011000   ...XX...
   &H18     00011000   ...XX...
   &H24     00100100   ..X..X..
   &H42     01000010   .X....X.
   &H81     10000001   X......X

With 4 colors, each pixel takes 2 bits, so ``CHR$(&H1B)``, which is 00 01 10
11 in bits, is palette indexes 0, 1, 2, and 3. With 16 colors, each pixel
takes 4 bits. This fills a circle with a checkerboard of palette indexes 1
and 2:

.. code-block:: text

   10 SCREEN 2
   20 CIRCLE (160,120),50,3
   30 PAINT (160,120),CHR$(&H66)+CHR$(&H99),3

If the area is already filled with the same color as one row of your tile,
``PAINT`` stops at once and paints nothing. To paint over it, give that row
as a fourth argument, after the border. This paints a tile with a row of
palette index 1 over a box of palette index 1:

.. code-block:: text

   10 SCREEN 2
   20 LINE (0,0)-(100,60),1,BF
   30 LINE (0,0)-(100,60),3,B
   40 PAINT (50,31),CHR$(&H55)+CHR$(&HAA),3,CHR$(&H55)

The fourth argument is a string of one character. The tile can't have more
than two rows in a row that are the same as it.

Views and Windows
-----------------

A view is a box on the screen that your drawing stays inside. A window gives
the view coordinates of your own, so a drawing can use whatever numbers suit
it, such as -1 to 1, and still fit the view.

Views
~~~~~

.. code-block:: text

   VIEW (x1,y1)-(x2,y2),fill,border
   VIEW SCREEN (x1,y1)-(x2,y2),fill,border

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Statement
     - What it does
   * - ``VIEW (40,30)-(279,209)``
     - Makes the box the view, and counts the coordinates from its top
       left corner.
   * - ``VIEW (40,30)-(279,209),1,3``
     - The same, and fills the view with palette index 1, and draws a
       border round it, one pixel outside, in palette index 3.
   * - ``VIEW SCREEN (40,30)-(279,209)``
     - Makes the box the view, and keeps counting the coordinates from the
       top left of the screen.
   * - ``VIEW``
     - Makes the whole screen the view again.

After ``VIEW (40,30)-(279,209)``, ``PSET (0,0)`` sets the pixel at 40, 30 on
the screen. After ``VIEW SCREEN (40,30)-(279,209)``, ``PSET (0,0)`` is outside
the view and isn't drawn, and ``PSET (40,30)`` sets that pixel. Either way, the
part of a drawing outside the view isn't drawn.

A view's corners are pixels on the screen, and must be on it, and not on the
same row or column. The fill and the border are palette indexes of the mode. This
makes a box of 240 by 180 pixels the view, fills it, puts a border round it,
and sets the view's top left pixel:

.. code-block:: text

   10 SCREEN 2
   20 VIEW (40,30)-(279,209),1,3
   30 PSET (0,0),2

Windows
~~~~~~~

.. code-block:: text

   WINDOW (x1,y1)-(x2,y2)
   WINDOW SCREEN (x1,y1)-(x2,y2)

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Statement
     - What it does
   * - ``WINDOW (-1,-1)-(1,1)``
     - Gives the view the coordinates -1 to 1 across, and -1 to 1 up from
       the bottom, as on a graph.
   * - ``WINDOW SCREEN (-1,-1)-(1,1)``
     - The same, with y going down from the top, as on the screen.
   * - ``WINDOW``
     - Goes back to pixels.

A window can be any numbers, fractions too. This draws a sine wave across
the screen, with y going up:

.. code-block:: text

   10 SCREEN 2
   20 WINDOW (0,-1)-(6.283,1)
   30 FOR X=0 TO 6.283 STEP .01:PSET (X,SIN(X)):NEXT

Once a window is set, every coordinate you give, with or without ``STEP``,
is in the window's numbers, and a circle's radius is in the window's x units.
Only ``VIEW``'s corners and ``DRAW`` still use pixels.

A window stays when the view changes, and fits the new view. After ``VIEW
SCREEN``, the window covers the whole screen, and the view only keeps the
drawing inside it. A new mode ends both the view and the window.

``PMAP`` turns a coordinate of the window into pixels, or pixels into the
window's coordinates. It's handy when you need both, such as to turn the
tablet's position into the window's numbers:

.. code-block:: text

   PMAP(coordinate,n)

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - n
     - What ``PMAP`` gives
   * - 0
     - The window's x, in pixels.
   * - 1
     - The window's y, in pixels.
   * - 2
     - The pixels' x, in the window's coordinates.
   * - 3
     - The pixels' y, in the window's coordinates.

The pixels count from the view's top left corner. With the sine wave's window,
``PMAP(3.1416,0)`` gives 160, the pixel halfway across.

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
     - Moves to the pixel x, y on the screen, whatever the view.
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
     - Sets the scale, 1 to 255. The moves are n/4 times as long. Before
       any ``S``, it's 4, which is 1 pixel a step.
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

A move with no n moves 1 step. Spaces between commands are skipped, and so
is a ``;`` after a number. Lowercase letters work too. A comma between
commands is an ``Illegal function call``.

To use a variable for a number, write ``=`` before its name and ``;`` after
it: ``"U=N;"`` moves up N. This draws 12 spokes out from the middle of the
screen:

.. code-block:: text

   10 SCREEN 2
   20 FOR A=0 TO 330 STEP 30:DRAW "TA=A;NU40":NEXT

The turn and the scale stay set from one ``DRAW`` to the next, until you
change them or start a new mode. Where the pen stops is the last point.

``DRAW`` keeps the color of the last thing you drew, not ``COLOR``'s drawing
color. A ``C``, or a ``P``, changes it, and so does clearing the picture with
``CLS``. To be sure of the color, start the string with a ``C``, as in
``"C2 U10 R10"``.

Copying Images
--------------

``GET`` copies a box of the picture into an array, and ``PUT`` draws it back,
anywhere on the screen. This is a quick way to draw the same shape over and
over, and to move a shape around:

.. code-block:: text

   GET (x1,y1)-(x2,y2),array
   PUT (x,y),array,action

This moves a circle across the screen:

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
it was. To move a shape this way:

1. ``PUT`` it at its place.
2. Work out its next place.
3. ``PUT`` it again at the old place, which rubs it out.
4. Go back to step 1, at the next place.

The box's corners can be in either order, as for ``LINE``'s box. ``PUT``'s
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

The action at the end of ``PUT`` says how the image mixes with what's already
on the screen:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Action
     - What it does
   * - ``PSET``
     - Draws the image as it is.
   * - ``PRESET``
     - Draws the image in reverse colors: with 4 colors, 0 and 3 swap, and
       so do 1 and 2.
   * - ``AND``
     - Keeps the screen's bits only where the image's bits are set.
   * - ``OR``
     - Lays the image over the picture, and keeps the bits already set.
   * - ``XOR``
     - Flips the bits on the screen where they are set in the image. This
       is what ``PUT`` does when you leave out the action.

On a plain background, one ``PUT`` with ``PSET`` is enough to move a shape:
``GET`` the shape with a margin of background round it, as wide as the shape
moves each time, and the margin rubs out the shape's old place as the new one
is drawn.

Pages and Animation
-------------------

A mode with more than one page has room for more than one picture.
``SCREEN ,,A,V`` keeps the mode, and sets the pages: your program draws on
page A, the active page, while page V, the visual page, shows on the screen.
To animate without flicker, draw each new picture on a page that isn't
showing, then show it. This moves a ball across the screen:

.. code-block:: text

   10 SCREEN 1
   20 FOR X=0 TO 319 STEP 2
   30 P=1-P:SCREEN ,,P,1-P
   40 CLS 1:CIRCLE (X,120),10
   50 NEXT

Line 30 swaps the pages each time round: ``SCREEN ,,P,1-P`` draws on page P
while page 1-P shows. The screen is drawn 60 times a second, and each of
these is called a frame. A new visual page shows from the start of the next
frame, so ``SCREEN`` waits for that frame, and the picture never shows half
drawn.

``PCOPY`` copies one page over another:

.. code-block:: text

   PCOPY from,to

Draw a background once on a spare page, and copy it to the page you draw on
each time, instead of drawing it again. This moves the ball over the ground,
which line 10 draws once on page 2:

.. code-block:: text

   10 SCREEN 1,,2:LINE (0,180)-(319,239),1,BF
   20 FOR X=0 TO 319 STEP 2
   30 P=1-P:SCREEN ,,P,1-P
   40 PCOPY 2,P:CIRCLE (X,120),10
   50 NEXT

``VSYNC`` gives the number of the frame the screen is on. It goes up by 1
each frame, and after 255 comes 0. This waits for the next frame:

.. code-block:: text

   10 A=VSYNC
   20 IF VSYNC=A THEN 20

To run a subroutine every frame, or every few frames, use ``ON VSYNC``,
under `Event Traps`_.

Text With the Picture
---------------------

``SCREEN``'s console number says where the text goes while a graphics mode
is on. With console 0, there is no text. With console 1, the text is over the
picture. Text on a background of color 0 lets the picture show through, and
other background colors cover it. With console 2, the text goes in the rows
under the picture, in a mode that has them. This shows a 320x180 picture
with 7 rows of text under it:

.. code-block:: text

   10 SCREEN 8,2
   20 LINE (0,0)-(319,179),3,B
   30 PRINT "This text is under the box."

The text is 40 columns wide in a 320-wide mode, and 80 in a 640-wide mode.

``VIEW PRINT`` sets a text window, the lines that ``PRINT`` writes in and
scrolls, while the rest of the text stays put. It has nothing to do with
``WINDOW``, and it works on the text screen too:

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

Lines and columns count from 1 at the top left. On the text screen, this
keeps the score on the top line while the lines under it scroll:

.. code-block:: text

   10 CLS:LOCATE 1,1:PRINT "SCORE: 0"
   20 VIEW PRINT 2 TO 30
   30 FOR I=1 TO 50:PRINT "Message";I:NEXT

This keeps the text in a box at the bottom of the picture, as a message log:

.. code-block:: text

   10 SCREEN 2,1
   20 LINE (7,135)-(312,200),3,B
   30 VIEW PRINT (2,18)-(39,25)
   40 FOR I=1 TO 20:PRINT "Message";I:NEXT

``PRINT``, ``INPUT``, and ``CLS`` stay inside the window. ``LOCATE`` and
``CSRLIN`` count from the top left of the screen, and a ``LOCATE`` outside
the window is an ``Illegal function call``. ``POS``, ``TAB``, and ``PRINT``'s
commas count from the window's left column. A window must be at least 2 lines
high and 2 columns wide. ``VIEW PRINT`` doesn't clear anything.

The Picture in XRAM
-------------------

With ``PEEK`` and ``POKE`` you can read and write the picture's bytes
directly, to save a picture in a file with ``BSAVE``, for example, or to keep
data of your own beside it. The picture is in extended RAM (XRAM), which
``DEF SEG`` reaches, as the :doc:`basic` page shows under Memory.

Page 0 starts at address 0, and each page follows the one before. The rows go
from the top, and each pixel takes 1, 2, or 4 bits, with the leftmost pixel
in the top bits of its byte. A row of a 320-wide mode is 40, 80, or 160 bytes,
and a row of a 640-wide mode is 80 bytes, so in mode 5, page 1 starts at
16000. In mode 1, this sets the first 4 pixels of the top row to palette
index 1, and the next 4 to palette index 0:

.. code-block:: text

   10 SCREEN 1:DEF SEG
   20 POKE 0,&HF0

A program can use XRAM from 0 to &H95FF. The picture's pages start at 0, so
the space above the last page is free for your own data: in mode 5, 32000 to
&H95FF. ``SCREEN`` with a mode clears all of 0 to &H95FF, not only the mode's
pages, so put your data there after the ``SCREEN``. XRAM from &H9600 up is
reserved for BASIC.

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
highest palette index draws in the highest palette index, where GW-BASIC gives
``Illegal function call``.


Sound
=====

BASIC plays music and sound effects on a Yamaha OPL2, the sound chip of early
PC sound cards such as the AdLib. It has 9 channels, numbered 0 to 8, and
each plays one note at a time. ``PLAY`` plays music, and ``SFX`` plays sound
effects over it.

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
       There's no C flat, B sharp, E sharp, or F flat: write B, C, F, or E.
       A length can follow, so ``C8`` is an eighth note.
   * - ``N``\ n
     - Plays note n, 1 to 114, numbered as in MIDI: ``N60`` is middle C,
       and ``N69`` is the A of 440 Hz. ``N0`` is a rest.
   * - ``O``\ n
     - Sets the octave, 0 to 8. Before any ``O``, it's 4. The highest note
       is the F# of octave 8.
   * - ``>`` and ``<``
     - Go up or down an octave, but not above 8 or below 0.
   * - ``L``\ n
     - Sets the length of the notes that follow: ``L1`` is a whole note,
       ``L4`` a quarter note, and ``L64`` the shortest. Before any ``L``,
       it's 4.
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
     - Sets the tempo, the quarter notes in a minute, 32 to 255. Before any
       ``T``, it's 120.
   * - ``MN``, ``ML``, ``MS``
     - Music normal, legato, or staccato: each note sounds for 7/8 of its
       length, all of it, or 3/4 of it. Before any of these, it's ``MN``.
   * - ``MF``, ``MB``
     - Music foreground or background, under `Music in the Background`_.
   * - ``@``\ n
     - Picks the instrument for this part, 0 to 127.
   * - ``V``\ n
     - Sets the volume, 0 to 15. Before any ``V``, it's 15, the loudest.
       Each step down is about 3 dB quieter, and 0 is silent.
   * - ``@V``\ n
     - Sets the volume in finer steps, 0 to 127. ``V``\ n is the same as
       ``@V``\ 8n+7.
   * - ``X``\ string\ ``;``
     - Plays the commands in a string variable, as with ``DRAW``.

Spaces, lowercase letters, and variables work as in ``DRAW``: ``"O=N;"`` sets
the octave to N. A comma between commands is an ``Illegal function call``.

A note can be tuned a few cents sharp or flat, for music that isn't on a
piano's notes. A cent is a hundredth of a semitone, so 50 cents is halfway to
the next note. After the note, its length, and any dots, write ``+`` or
``-`` and the cents, 1 to 99: ``E4-14`` is a quarter-note E, 14 cents flat.
``N64-14`` is the same note.

The tempo belongs to the whole of the music, so a ``T`` in one part changes
the tempo of every part, at that place in the music.

Each part remembers its octave, length, volume, instrument, and ``MN``,
``ML``, or ``MS``. The first string of the next ``PLAY`` picks up where the
first string of this one left off, the second picks up the second, and so
on. The tempo, and ``MF`` or ``MB``, carry on too. ``RUN``, ``NEW``,
``CLEAR``, ``LOAD``, and changing a line start them all over, and reset the
instruments. ``CHAIN`` keeps them, and the music goes on playing.

The first ``PLAY``, ``SFX``, or ``INSTRUMENT`` after ``RUN`` takes a moment.
To keep that delay off the first sound, put ``INSTRUMENT`` near the start of
your program.

Instruments
-----------

BASIC has the 128 instruments of General MIDI, numbered 0 to 127: 0 is a
piano, 40 a violin, 73 a flute, and so on. These are one less than the
numbers in most General MIDI charts, which count from 1. ``@n`` in a string
picks the instrument for that part.

The OPL2 is an FM synthesizer: it makes each sound from two waves, called
operators. The first, the modulator, bends the second, the carrier, which is
the one you hear. Each has a volume that changes over time. ``INSTRUMENT`` changes the operators of an
instrument:

.. code-block:: text

   INSTRUMENT 0,"OP2 RR3"

That gives the piano's carrier a slower release, so its notes ring on, and
leaves the rest of the piano as it was. The string is a list of settings to
change. Each is a name and a number, and spaces between them are optional.
``OP`` picks the operator that the settings after it change, so an
operator's settings must come after an ``OP``: ``INSTRUMENT 0,"AR15"`` alone
is an ``Illegal function call``. ``FB`` and ``ADD`` can go anywhere.

.. list-table::
   :widths: 20 20 60
   :header-rows: 1

   * - Setting
     - Range
     - What it does
   * - ``OP``
     - 1 or 2
     - Picks the operator: 1 the modulator, 2 the carrier.
   * - ``FB``
     - 0 to 7
     - The modulator's feedback into itself, which makes the sound harsher.
   * - ``ADD``
     - 0 or 1
     - 1 adds the two operators' sounds together, instead of the first
       bending the second.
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

This makes instrument 80 a buzzy lead, and plays a scale on it:

.. code-block:: text

   10 INSTRUMENT 80,"FB5 OP1 AR15 DR4 SL3 RR6 TL20 ML1 WF1"
   20 INSTRUMENT 80,"OP2 AR15 DR2 SL2 RR5 TL0 ML1"
   30 PLAY "@80 O5 L8 CDEFGAB>C"

A change is heard from the next note that the instrument plays. A note that's
already sounding keeps the old sound.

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

These put things back as they were:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it resets
   * - ``INSTRUMENT 80``
     - Instrument 80.
   * - ``INSTRUMENT "B"``
     - The bass drum, and so on for the other drums, below.
   * - ``INSTRUMENT "OPL"``
     - ``RM``, ``VI``, and ``TR``.
   * - ``INSTRUMENT``
     - Every instrument and drum, and ``RM``, ``VI``, and ``TR``.

Drums
-----

The OPL2 has five drums: a bass drum, a snare drum, a tom-tom, a cymbal, and
a hi-hat. To use them, turn on rhythm mode with ``INSTRUMENT "OPL","RM1"``.
The drums then take channels 6, 7, and 8, and leave 0 to 5 for the music.
``"RM0"`` turns rhythm mode off. Turn it on or off only while nothing plays on
channels 6, 7, and 8, or it's an ``Illegal function call``: stop the sound
first with ``PLAY 0`` and ``SFX 0``.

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
     - Sets the volume of the drums that aren't accented, 0 to 15. Before
       any ``V``, it's 15.
   * - ``@A``\ n
     - Sets the volume of the accented drums, 0 to 15. Before any ``@A``,
       it's 15.
   * - ``@BD``\ n
     - Tunes the bass drum to note n, numbered as for ``N``.
   * - ``@SH``\ n
     - Tunes the snare drum and the hi-hat, which share a pitch.
   * - ``@MC``\ n
     - Tunes the tom-tom and the cymbal, which share a pitch.

``T``, ``R``, ``.``, ``X``, and variables work in a drum part as in the other
parts. ``L``, ``O``, ``N``, and ``@``\ n don't. Since ``M`` and ``B`` are
drums, ``MF`` and ``MB`` can't go in a drum part either: put them in another
part of the same ``PLAY``. The drums start tuned with ``@BD35 @SH52 @MC42``.
Some drums share parts of the synthesizer, so a change to one drum can change
the sound of another.

``INSTRUMENT`` changes a drum as it does an instrument, with ``"B"``,
``"S"``, ``"M"``, ``"C"``, or ``"H"`` for the drum's name. The bass drum has
two operators, as an instrument has, and needs an ``OP`` in the same way. The
other four have one each, so they take no ``OP``, ``FB``, or ``ADD``.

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
important part of your music last in its ``PLAY``. An effect can have several
strings, which start together, to play a chord. An effect that starts with
``@D`` plays the drums, in place of the music's drums.

Each effect starts from the standard settings: octave 4, length 4, tempo 120,
volume 15, instrument 0, and ``MN``. A ``T`` in an effect doesn't change the
music's tempo. A string of an effect can be up to 32 notes, rests, and ``T``
commands long. A longer one is an ``Illegal function call``, and nothing
plays. When there aren't enough channels free for an effect, it isn't
played.

``SFX`` starts with ``MB``, so your program goes on while the effect plays.
An ``MF`` in an effect makes ``SFX`` wait for the effect to end, and for a
channel when none is free. ``MF`` and ``MB`` carry on from one ``SFX`` to the
next.

Music in the Background
-----------------------

``PLAY`` starts with ``MF``, music foreground: your program waits until the
music ends. With ``MB``, music background, your program goes on while the
music plays, and each ``PLAY`` lines up behind the music already waiting to
play. Each channel holds 32 notes and rests, and ``PLAY`` waits while there
isn't room for more.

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
       second. It gives 0 for music played with ``MF``, and doesn't count
       sound effects.

To play more music before the music in the background runs out, use ``ON
PLAY``, under `Event Traps`_.

Music keeps playing after ``END``, ``STOP``, or an error. Ctrl-C stops it, and
so do ``PLAY 0`` and ``SFX 0``.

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
   * - ``C-``, ``B#``, ``E#``, ``F-``
     - ``B``, ``C``, ``F``, ``E``, an octave lower or higher as needed.
   * - ``SOUND``
     - An ``SFX`` string.

GW-BASIC's ``PLAY(0)`` counts notes, and here it counts 60ths of a second.
An MSX drum string needs ``@D`` at its start, and rhythm mode on. MSX's
``@n`` numbers are a different set of instruments.


Direct Input
============

``INKEY$`` and ``INPUT$``, on the :doc:`basic` page, read the characters that
keys type. The functions here read the keyboard, the gamepads, and the
tablet as they are at that moment, and never wait. Your game can tell which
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

``GAMEPAD(P,N)`` reads gamepad P, 1 to 4. N picks what to read. Several of
them hold a bit for each button, and ``AND`` tests a bit: ``GAMEPAD(1,2) AND
1`` is not 0 while the first gamepad's A button is down.

.. list-table::
   :widths: 10 90
   :header-rows: 1

   * - N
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

On a PlayStation gamepad, A is Cross, B is Circle, X is Square, and Y is
Triangle. The RIA page has more about the buttons under :ref:`Gamepads
<ria-gamepads>`.

This prints how far the first gamepad's left stick is pushed, from -128 at
the left to 127 at the right. Left or right on the d-pad gives -128 or 127:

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
     - The buttons of contact C: 1 left, 2 right, 4 middle, 8 back, and 16
       forward. 128 is set while a pen hovers, and always for a mouse, so
       test the buttons with ``AND``. The tip of a pen, and a finger on a
       touchscreen, are the left button.
   * - ``TABLET(C,1)``
     - Where contact C is across, in pixels on the screen.
   * - ``TABLET(C,2)``
     - Where contact C is down, in pixels on the screen.
   * - ``TABLET(-1)=N``
     - Sets the pointer's shape: 0 hides the pointer, so that your program
       can draw its own, and 1 is the arrow. The RIA page lists the other
       shapes under :ref:`Tablet <ria-tablet>`.
   * - ``TABLET(-1)``
     - Gives the pointer's shape.
   * - ``TABLET(-2)=N``
     - 1 lets the mouse select and paste the text on the screen, and 0
       stops it.
   * - ``TABLET(-3)``
     - How far the scroll wheel has turned since you last read
       ``TABLET(-3)``, -128 to 127.
   * - ``TABLET(-4)``
     - The same, for scrolling sideways.

Read ``TABLET(C,0)`` first. ``TABLET(C,1)`` and ``TABLET(C,2)`` then give the
position of that contact at that same moment. This draws while the left
button is down:

.. code-block:: text

   10 SCREEN 5
   20 IF (TABLET(0,0) AND 1)=0 THEN 20
   30 PSET (TABLET(0,1),TABLET(0,2)),3
   40 GOTO 20

With console 0 or 1, the tablet's x and y are the picture's coordinates, so
you can give them straight to ``PSET``. With console 2, the picture is lower
on the screen by 2 pixels in modes 7 to 9, and by 4 in mode 12, so take that
from y. In modes 4 to 6 and 11, it isn't lower.


Event Traps
===========

An event trap runs a subroutine when something happens: a new frame on the
screen, the music running low, or a key or a button going down. Your program
doesn't have to keep checking. ``ON TIMER``, on the :doc:`basic` page, is an
event trap too, and they all work the same way.

Each trap has the same four statements. These are the ones for ``ON
VSYNC``:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``ON VSYNC GOSUB 100``
     - Sets the subroutine at line 100 to run. Line 0 takes the subroutine
       away.
   * - ``VSYNC ON``
     - Starts the trap.
   * - ``VSYNC OFF``
     - Stops the trap.
   * - ``VSYNC STOP``
     - Holds the trap. If the event happens while it's held, the
       subroutine runs once at the next ``VSYNC ON``.

The subroutine runs between statements, and your program goes on where it
was when the subroutine returns. While a subroutine runs, its own trap is
held, so it doesn't run inside itself, but another trap's subroutine can.
Traps wait while an ``ON ERROR`` handler runs, until its ``RESUME``.
``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and changing a line turn
the traps off, and forget their subroutines.

Every Few Frames
----------------

``ON VSYNC(N) GOSUB line`` runs the subroutine every N frames, 1 to 32767.
Leave out N to run it every frame. ``ON VSYNC`` and ``VSYNC ON`` start the
count over. If the subroutine takes longer than N frames, it runs again right
after it returns, and missed frames aren't made up. This sets one pixel a
frame:

.. code-block:: text

   10 SCREEN 5:X=0
   20 ON VSYNC GOSUB 100:VSYNC ON
   30 GOTO 30
   100 PSET (X,100),3:X=(X+1) MOD 320:RETURN

When the Music Runs Low
-----------------------

``ON PLAY(N) GOSUB line`` runs the subroutine when the music in the
background has less than N 60ths of a second left, 1 to 32767. It keeps the
music going, by giving your program the time to play the next part before the
music runs out. ``PLAY ON``, ``PLAY OFF``, and ``PLAY STOP`` work as for the
other traps. This plays a phrase over and over, and plays it again a second
before it ends:

.. code-block:: text

   10 ON PLAY(60) GOSUB 100:PLAY ON
   20 GOSUB 100
   30 GOTO 30
   100 PLAY "MB T120 L8 CDEFGFED":RETURN

The subroutine runs once, even for a phrase shorter than N, and runs again
only after a ``PLAY`` adds more music. Music played with ``MF`` never runs
it.

When a Key or Button Goes Down
------------------------------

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

``KEYBOARD ON``, ``GAMEPAD ON``, and ``TABLET ON`` start the traps, and
``OFF`` and ``STOP`` work as for the other traps.

Several buttons that go down at once run the subroutine only once, so have
it read ``KEYBOARD``, ``GAMEPAD``, or ``TABLET`` to see which are down.
Letting a button go, moving a stick or the pointer, and a button already held
down at ``ON`` don't run it. This prints ``KEY`` each time a key goes down,
and ends at Escape:

.. code-block:: text

   10 ON KEYBOARD GOSUB 100:KEYBOARD ON
   20 GOTO 20
   100 IF KEYBOARD(41) THEN END
   110 PRINT "KEY":RETURN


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
     - `Gamepads`_, `When a Key or Button Goes Down`_
   * - ``GET``
     - `Copying Images`_
   * - ``INSTRUMENT``
     - `Instruments`_, `Drums`_
   * - ``KEYBOARD``
     - `Keyboard`_, `When a Key or Button Goes Down`_
   * - ``LINE``
     - `Lines and Boxes`_
   * - ``PAINT``
     - `Filling`_
   * - ``PALETTE``
     - `Colors`_
   * - ``PCOPY``
     - `Pages and Animation`_
   * - ``PLAY``
     - `Playing Music`_, `Music in the Background`_, `When the Music Runs
       Low`_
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
     - `Tablet`_, `When a Key or Button Goes Down`_
   * - ``VIEW``
     - `Views and Windows`_
   * - ``VIEW PRINT``
     - `Text With the Picture`_
   * - ``VSYNC``
     - `Pages and Animation`_, `Every Few Frames`_
   * - ``WINDOW``
     - `Views and Windows`_
