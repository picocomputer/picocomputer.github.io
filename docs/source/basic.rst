============================
BASIC
============================

.. raw:: html

   <div class="showcase">
     <iframe id="basic-player" src="_static/basic/index.html"
             title="Picocomputer 6502 BASIC"
             allow="fullscreen"
             allowfullscreen></iframe>
   </div>

Click the screen, type in a program, and try it out:

.. code-block:: text

   10 PRINT "HELLO, WORLD"
   20 GOTO 10

``RUN`` starts your program, and Ctrl-C stops it. You can paste in a program
from anywhere on the web, too. Ctrl-Shift-V pastes, and Ctrl-Shift-C copies
what you select with the mouse.

To run the original IBM PC BASIC samples and the Breakoff game, type
``RUN "ROM:SAMPLES.BAS"``.

Your browser keeps your saved programs between visits, but remember to save
before you close this page. ``SAVE "MYPROG"`` saves your program, ``LOAD
"MYPROG"`` brings it back, and ``FILES`` lists what you have saved.

You can |basic-download|. Unpack ``basic.sav`` as described in
:ref:`Opening a .sav <port-open-sav>`. Programs are saved as plain text, not
tokens.

This manual is organized by what you want to do. The `Index of Keywords`_ at
the end lists every statement and function by name.

.. |basic-download| raw:: html

   <a href="#" id="basic-download">download your saved programs</a>

.. raw:: html

   <p id="basic-download-error" role="status" hidden></p>
   <script>
     document.getElementById('basic-download').addEventListener('click', async (event) => {
       event.preventDefault();
       const error = document.getElementById('basic-download-error');
       error.hidden = true;
       try {
         await document.getElementById('basic-player').contentWindow.player.downloadSave();
       } catch (e) {
         error.textContent = e.message;
         error.hidden = false;
       }
     });
   </script>


.. OUTLINE. Each comment below is a note between the owner and the writer. It
   says what its section holds, and it goes away when the section is written.
   Every statement, function, and operator is explained in the section where
   it is used, and the index at the end links to it. Where the dialects
   differ, the section says so. Nothing on the page says how BASIC works
   inside.
   The introduction is for trying things out, and people will skip it. All of
   it is repeated in the sections, in full: RUN and Ctrl-C, copy and paste,
   SAVE, LOAD, FILES, plain text. Only the download is not, because it is only
   for the web player.
   The page does not recommend a dialect for new programs.


Two Dialects
============

The Picocomputer has a BASIC built just for it, with a brand new floating point
library, a new garbage collector without the long pauses of the old BASICs, and
nearly 64 KB for your programs. It started from Microsoft's
original 6502 BASIC and learned the rest from GW-BASIC, now that Microsoft has
released the source code of both. Today, only 8% of its code is left from the
original.

It speaks two dialects, so it can run programs from two eras. Dialect 4 is the
BASIC of the first home computers. It's the language of *Creative Computing*
magazine and of David Ahl's *BASIC Computer Games*, so you can type in those
listings and play them. Dialect 5 is the more modern BASIC of the PC, based on
GW-BASIC.

Choosing a Dialect
------------------

``NEW DIALECT 4`` and ``NEW DIALECT 5`` switch dialects. Like ``NEW``, they
clear the program in memory, so save it first.

Saved programs remember their dialect, and ``LOAD`` switches to it for you. A
program from somewhere else loads in the dialect you are in. To have it always
load in dialect 4, make this the first line of the file, with no line number:

.. code-block:: text

   REM DIALECT 4

BASIC can start in either dialect. `Booting to BASIC`_ shows how.

How They Differ
---------------

Most of BASIC is the same in both dialects. These are the differences:

.. list-table::
   :widths: 20 40 40
   :header-rows: 1

   * -
     - Dialect 4
     - Dialect 5
   * - Spaces
     - ``FORI=1TO3`` works. Keywords don't need spaces around them.
     - ``FOR I=1 TO 3`` needs its spaces.
   * - Variable names
     - The first two characters count, so ``COUNT`` and ``COUNTER`` are the
       same variable. A name can't have a keyword in it. ``TOTAL`` has ``TO``,
       and ``SCORE`` has ``OR``.
     - A name can be 40 characters long, and all of them count. ``TOTAL`` and
       ``SCORE`` are fine.
   * - Capitals
     - Everything you type is in capitals, including strings, file names, and
       ``INPUT``.
     - Strings, file names, and ``INPUT`` can be in upper and lower case.
   * - Columns
     - ``TAB`` and ``POS`` count from 0. A ``TAB`` to a column already passed
       does nothing.
     - ``TAB`` and ``POS`` count from 1. A ``TAB`` to a column already passed
       goes to that column on the next line.
   * - Fractions, where a whole number is needed
     - Rounded down. ``A%=2.7`` is 2, and ``A%=-2.2`` is -3.
     - Rounded to the nearest. ``A%=2.7`` is 3, and ``A%=-2.2`` is -2.
   * - ``FOR I=5 TO 1``
     - Runs once.
     - Doesn't run at all.
   * - ``NEXT``
     - A loop can have a second ``NEXT``, in an ``IF`` for example.
     - A loop has a single ``NEXT``, below its ``FOR``.
   * - ``DATA abc``, with no quotes
     - Reads as ``ABC``.
     - Reads as ``abc``.
   * - Division by zero, and overflow of a single or a double
     - The program stops with an error.
     - BASIC prints the message and goes on with the largest number of that
       type. With ``ON ERROR``, it goes to the handler.
   * - Messages
     - ``?SYNTAX ERROR IN 10``, ``BREAK IN 20``
     - ``Syntax error in 10``, ``Break in 20``

The rest of this manual shows messages the way dialect 5 prints them.


The Swap File
=============

BASIC uses a swap file to give you nearly 64 KB for your programs. It's inside
BASIC's :ref:`save file <port-sav>`.

.. warning::

   Don't remove the drive with the save file while you're using BASIC. BASIC
   will stop, and you'll lose everything you haven't saved.

On an RP6502-PICO, the save file is on the USB drive, beside ``basic.rp6502``.
If you installed BASIC, the save file goes in the directory you start BASIC
from. Either way, BASIC needs a USB drive.


Writing a Program
=================

A program is made of numbered lines. Type a line with a number in front, and it
goes into your program. Type it without a number, and BASIC does it right away:

.. code-block:: text

   PRINT 2+2
    4

Entering and Running
--------------------

Enter these lines, and then type ``RUN``:

.. code-block:: text

   10 INPUT "WHAT'S YOUR NAME";N$
   20 PRINT "HELLO, ";N$

``RUN`` clears the variables and starts the program at its first line. ``RUN
20`` starts at line 20.

You can enter lines in any order, and BASIC keeps them sorted by number. It's
common to count by tens, which leaves room to add lines in between. Enter a
line with a number you've already used, and it replaces the old line. Enter
just the number, and that line is deleted. Line numbers can be from 0 to 65534.

``NEW`` erases the program in memory, so that you can start another.

Changing a Line
---------------

Type a line number and press Tab. The line appears, ready to edit with these
keys:

- Left, Right, Home, and End move along the line. Ctrl-Left and Ctrl-Right move
  by words.
- Backspace and Delete remove characters.
- Enter puts the changed line into the program.
- Ctrl-C cancels the edit, and your program doesn't change.

Change the line number, and you get a copy of the line at the new number.

More keys are listed under :ref:`Line Editor <term-line-editor>` on the TERM
page.

Changing a line clears the variables and closes any open files. A line can be
254 characters long.

Statements, Remarks, and Spaces
-------------------------------

To put several statements on a line, separate them with colons:

.. code-block:: text

   10 X=5:Y=7:PRINT X*Y

``REM`` starts a remark, a note to anyone who reads the program. An apostrophe
does the same. BASIC skips the rest of the line:

.. code-block:: text

   10 REM MOON LANDING
   20 G=1.62 ' GRAVITY, IN METERS PER SECOND SQUARED

- ``?`` is short for ``PRINT``. It lists as ``PRINT``.
- ``LET`` is optional. ``LET X=5`` is the same as ``X=5``.
- Keywords and variable names can be typed in lower case. They list in
  capitals.
- Extra spaces are kept, so you can indent the inside of a loop.

Stopping a Program
------------------

Ctrl-C stops a running program, and BASIC tells you where it was:

.. code-block:: text

   Break in 20

The variables still have their values. ``PRINT`` a few to see what your program
was up to, and then type ``CONT`` to go on from where it stopped.

``STOP`` in a program stops it just like Ctrl-C does.
``END`` ends the program and closes its files.

Once you change a line of the program, ``CONT`` says ``Can't continue``. Use
``RUN`` instead.

Listing
-------

``LIST`` shows your program, or the part you ask for:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it lists
   * - ``LIST``
     - The whole program.
   * - ``LIST 100``
     - Line 100.
   * - ``LIST 100-200``
     - Lines 100 to 200.
   * - ``LIST -200``
     - The start of the program to line 200.
   * - ``LIST 100-``
     - Line 100 to the end of the program.
   * - ``LIST .``
     - The line you last entered or listed. After an error, it's the line with
       the error.
   * - ``LIST 100-200,"PART"``
     - Lines 100 to 200, saved to a file named ``PART``.

A long listing pauses at ``--MORE--`` when the screen is full. Press any key to
go on, or stop the listing with Q or Ctrl-C.

Copy and Paste
--------------

Drag with the mouse to select text on the screen. Ctrl-Shift-C copies it, and
Ctrl-Shift-V pastes. On a Mac, Cmd-C and Cmd-V work too.

In the emulator and the web player, you can paste a whole program from a web
page or a text editor. It goes in just as if you had typed it. Type ``NEW``
first, or the pasted lines mix with the program you already have. If the
program has no spaces around its keywords, switch to dialect 4 before you paste
it.

Saving and Loading
------------------

The program in memory is lost when you turn off the machine or close the page,
so save it first:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``SAVE "MYPROG"``
     - Saves the program. It replaces any file that already has that name.
   * - ``LOAD "MYPROG"``
     - Loads the program, in place of the one in memory.
   * - ``RUN "MYPROG"``
     - Loads the program and runs it.
   * - ``MERGE "MYPROG"``
     - Adds the lines of the file to the program in memory. Where both have a
       line with the same number, the line from the file replaces yours. A
       program saved in the other dialect can't be merged.
   * - ``FILES``
     - Lists your files.

BASIC doesn't add ``.BAS`` to the name, so if you want it, type it when you
save and when you load.

Programs are saved as plain text, not tokens, so you can write and change them
in any text editor. A program from GW-BASIC has to be saved as text before it
will load here. In GW-BASIC, type ``SAVE "GAME.BAS",A``.

When a file has a bad line in it, the message tells you where to look. ``Syntax
error after 100`` means that the trouble is in the line that follows line 100.

Where your programs are kept depends on the machine:

- The RP6502-PICO saves to a USB drive. The emulator saves on your computer, in
  the directory you started it from. To bring in a program, put the file there
  and load it. Capitals can matter in a file name, depending on the file
  system, so ``myprog`` and ``MYPROG`` may be different files.
- RetroArch, the Analogue Pocket, the MiSTer, and the web player keep your
  programs in BASIC's save file. :ref:`Save Files <port-sav>` shows where that
  file is, and :ref:`Opening a .sav <port-open-sav>` shows how to copy programs
  in and out of it. In a web player, the browser keeps the save file between
  visits.

`Files and Directories`_ shows how to change directories and delete files.

Numbering Lines
---------------

``AUTO`` types the line numbers for you, starting at 10 and counting by tens.
``AUTO 100,5`` starts at 100 and counts by fives. When it gets to a line that
you already have, the line appears for you to edit. Ctrl-C ends ``AUTO``.

``RENUM`` renumbers the program, starting at 10 and counting by tens. Use it to
make room when you need a line between 5 and 6. The line numbers after
``GOTO``, ``GOSUB``, and the like change to match:

.. code-block:: text

   5 INPUT A
   6 IF A<1 THEN 5
   7 PRINT SQR(A)
   RENUM
   Ok
   LIST
   10 INPUT A
   20 IF A<1 THEN 10
   30 PRINT SQR(A)

``RENUM 100`` starts the new numbers at 100. ``RENUM 100,50,5`` starts with
your line 50, renumbers it as 100, and counts by fives from there. The lines
before 50 keep their numbers.

``DELETE 100-200`` deletes lines 100 to 200. The other ranges from ``LIST``
work too: ``DELETE 100``, ``DELETE -200``, and ``DELETE 100-``.

Clearing and Tracing
--------------------

``CLEAR`` sets every variable to 0 or empty. Other BASICs let you put a number
after ``CLEAR`` to set aside memory. Here you don't need to, and a number there
is a ``Syntax error``.

This is what stays, and what goes:

.. list-table::
   :widths: 40 20 20 20
   :header-rows: 1

   * -
     - Program
     - Variables
     - Open files
   * - Ctrl-C, ``STOP``
     - kept
     - kept
     - kept
   * - ``END``
     - kept
     - kept
     - closed
   * - ``RENUM``
     - renumbered
     - kept
     - kept
   * - ``RUN``, ``CLEAR``
     - kept
     - cleared
     - closed
   * - Changing a line, ``DELETE``, ``MERGE``
     - changed
     - cleared
     - closed
   * - ``LOAD``
     - replaced
     - cleared
     - closed
   * - ``NEW``
     - cleared
     - cleared
     - closed

``TRON`` turns on tracing, which prints the number of every line as it runs.
When a program goes somewhere you didn't expect, this shows you how it got
there. ``TROFF`` turns it off. For a loop that prints a star, tracing looks
like this:

.. code-block:: text

   10 FOR I=1 TO 2
   20 PRINT "*"
   30 NEXT
   TRON
   Ok
   RUN
   [10][20]*
   [30][20]*
   [30]


Numbers and Strings
===================

Types
-----

A variable is a single unless you say otherwise. A single is a number with up
to 7 digits, and it can have a fraction, like 2.5. For another type, put a mark
at the end of the variable's name:

.. list-table::
   :widths: 10 15 45 15 15
   :header-rows: 1

   * - Mark
     - Type
     - What it holds
     - Digits
     - Bytes
   * - ``%``
     - Integer
     - Whole numbers from -32768 to 32767
     - 5
     - 2
   * - ``!``
     - Single
     - Numbers up to 1.7E+38, with fractions
     - 7
     - 4
   * - ``#``
     - Double
     - The same range as a single, with more digits
     - 16
     - 8
   * - ``$``
     - String
     - Text, up to 254 characters
     -
     - 4, plus the text

The mark is part of the name. ``A%``, ``A!``, ``A#``, and ``A$`` are four
different variables, and you can use them all in the same program. ``A`` and
``A!`` are the same variable, because both are singles.

Integers are the fastest, and they make good counters and array subscripts.
Singles are faster than doubles, and doubles are more precise.

All three can hold whole numbers. Integers are 16-bit, singles are 25-bit, and
doubles are 57-bit:

.. list-table::
   :widths: 20 20 60
   :header-rows: 1

   * - Type
     - Whole numbers
     - Range
   * - Integer
     - 16-bit
     - -32768 to 32767
   * - Single
     - 25-bit
     - -16777216 to 16777215
   * - Double
     - 57-bit
     - -72057594037927936 to 72057594037927935

Go past that in a single or a double, and you still get an answer, but the last
digits are rounded off.

A result over 1.7E+38 is an ``Overflow``, and a result that is too small is 0.
If you've used doubles in another language, these are a little more precise,
but they don't go as high, and there is no infinity or NaN. Their exponent is 8
bits instead of 11, which is much faster on an 8-bit processor.

Variables
---------

A variable's name starts with a letter, and the rest can be letters and digits.
Capitals don't matter, so ``hits`` and ``HITS`` are the same variable. The
dialects have different rules for longer names:

.. list-table::
   :widths: 20 40 40
   :header-rows: 1

   * -
     - Dialect 4
     - Dialect 5
   * - Length
     - As long as you like, but only the first two characters count. ``COUNT``
       and ``COUNTER`` are the same variable.
     - Up to 40 characters, and all of them count. ``COUNT`` and ``COUNTER``
       are different variables.
   * - Keywords
     - A name can't have a keyword anywhere in it. ``TOTAL`` has ``TO``, and
       ``SCORE`` has ``OR``.
     - A name can't be a keyword, but it can have one in it. ``TOTAL`` and
       ``SCORE`` are fine.
   * - Periods
     - Not allowed.
     - Allowed, as in ``HIGH.SCORE``.

In both dialects, a name can't start with ``FN``, because that's how you use a
function made with ``DEF FN``.

Until you set it, a number is 0 and a string is empty.

``DEFINT``, ``DEFSNG``, ``DEFDBL``, and ``DEFSTR`` change the type of variables
without a mark, going by the first letter of the name:

.. code-block:: text

   10 DEFINT I-N
   20 DEFSTR S,T

Now ``I``, ``N``, and ``KOUNT`` are integers, and ``S`` and ``TITLE`` are
strings. A mark on the name still wins, so ``K!`` is a single. ``RUN``,
``CLEAR``, ``NEW``, and changing a line set all of the letters back to single.

Typing Numbers
--------------

You can let BASIC pick the type of a number, or put a mark after it:

.. list-table::
   :widths: 25 20 55
   :header-rows: 1

   * - You type
     - Type
     - Why
   * - ``5``
     - Integer
     - A whole number up to 32767
   * - ``5.5``, ``40000``
     - Single
     - Up to 7 digits
   * - ``3.14159265``
     - Double
     - 8 digits or more
   * - ``5!``
     - Single
     - ``!`` makes it a single
   * - ``5#``
     - Double
     - ``#`` makes it a double
   * - ``1.5E6``
     - Single
     - ``E`` means "times ten to the", so this is 1500000
   * - ``1.5D6``
     - Double
     - ``D`` is the same as ``E``, for a double
   * - ``&HFF``
     - Integer
     - ``&H`` is hexadecimal, so this is 255
   * - ``&HFFFF``
     - Integer
     - Four digits fill all 16 bits, so this is -1
   * - ``&H10000``
     - Single
     - More than four digits make a bigger number, so this is 65536
   * - ``&O17``
     - Integer
     - ``&O`` is octal, so this is 15

Put a space between a number and a name if they run together. ``5E3`` is 5000,
but ``5 E3`` is 5 and the variable ``E3``.

Strings go in quotation marks. To get a quotation mark into a string, use
``CHR$(34)``:

.. code-block:: text

   PRINT "SAY ";CHR$(34);"HELLO";CHR$(34)
   SAY "HELLO"

`String Functions`_ shows how to join strings and take them apart.

When a Number Lists Differently
-------------------------------

BASIC stores the numbers in your program in binary. ``LIST`` turns them back
into decimal, so a number can look different than you typed it:

.. code-block:: text

   10 A=1.50:B=40000:C=3.14159265
   LIST
   10 A=1.5:B=40000!:C=3.14159265#

These are still the same numbers. The extra zero is gone from ``1.50``, and the
marks show the types that BASIC picked. ``40000`` is too big for an integer, so
it's a single. ``3.14159265`` has too many digits for a single, so it's a
double.

The value changes only when you type more digits than the type can hold. A
single can't hold ``123456789!``, so it lists as ``123456792!``, the nearest
single. ``123456789#`` is a double, and it keeps every digit.

A number that is too big for its type says ``Overflow``, and BASIC uses the
largest number instead. ``1E39`` lists as ``1.7014117E+38``.

Arrays
------

An array is a list or a table of variables that share a name. ``DIM`` sets the
size:

.. code-block:: text

   10 DIM HITS(10),WHO$(10)
   20 DIM BOARD%(8,8)
   30 HITS(3)=500
   40 WHO$(3)="SAM"
   50 BOARD%(1,8)=2

Subscripts start at 0, so ``HITS`` has 11 variables, ``HITS(0)`` to
``HITS(10)``. To start at 1 instead, put ``OPTION BASE 1`` ahead of anything
that uses an array.

An array that you use without a ``DIM`` goes up to 10. ``HITS`` and ``HITS(3)``
are different variables, so you can use both in a program.

``ERASE HITS`` removes the array, which frees its memory and lets you ``DIM``
it again at another size. Without ``ERASE``, a second ``DIM`` is a ``Duplicate
Definition``.

For the memory that an array takes, multiply the number of variables in it by
the bytes in the `Types`_ table. ``BOARD%`` above is 81 integers, or 162 bytes.

Type Promotion
--------------

You can mix types of numbers in a formula. BASIC picks the type of the answer.
Math here means ``+``, ``-``, ``*``, ``/``, and ``^``:

.. list-table::
   :widths: 40 35 25
   :header-rows: 1

   * - Formula
     - Answer
     - Example
   * - Math with a double and any other type
     - A double
     - ``1/3#`` is .3333333333333333
   * - Math with a single and an integer, or two singles
     - A single
     - ``1.5+1`` is 2.5
   * - Two integers with ``+``, ``-``, or ``*``
     - An integer, or a single if it doesn't fit
     - ``300*300`` is 90000
   * - Two integers with ``/`` or ``^``
     - A single
     - ``7/2`` is 3.5
   * - Any types with ``\``, ``MOD``, or a logic operator
     - The smallest type that holds the answer
     - ``100000\3`` is 33333
   * - Any comparison
     - An integer, -1 or 0
     - ``2.5>1`` is -1

When ``+``, ``-``, or ``*`` works on whole numbers a single holds exactly and
the answer is too big for a single, the answer is a double, so it stays exact.
``32767*32767`` is 1073676289, and ``HI*65536+LO`` keeps every bit. Store an
answer like that in a double variable, such as ``X#``.

This happens one operator at a time, so a double at the end of a formula
doesn't help the part that came before it. In ``1/3+1#``, the ``1/3`` is
already a single, so the answer is only right to 7 digits. Write ``1#/3+1`` to
get all 16.

Converting Between Types
------------------------

Setting a variable converts the number to the type of the variable. An integer
has no room for a fraction, so the number is rounded. Dialect 4 rounds down.
Dialect 5 rounds to the nearest, and a half goes away from zero:

.. list-table::
   :widths: 30 35 35
   :header-rows: 1

   * - Statement
     - Dialect 4
     - Dialect 5
   * - ``A%=2.4``
     - 2
     - 2
   * - ``A%=2.5``
     - 2
     - 3
   * - ``A%=-2.4``
     - -3
     - -2
   * - ``A%=-2.5``
     - -3
     - -3

The same rounding happens anywhere BASIC needs a whole number, such as an array
subscript. A number too big for an integer is an ``Overflow``.

A single variable takes a whole number only if it can hold it exactly.
``A=123456789`` is an ``Overflow``, because a single doesn't have room for all
of those digits, and ``INPUT A`` asks again for that reply. To round a number
on purpose, type it with a ``!``, as in ``123456789!``, or use ``CSNG``.
Fractions are always rounded.

A double doesn't gain any digits when you set it from a single. After
``A#=.1``, ``A#`` is .1000000014901161, because ``.1`` is a single. Use
``A#=.1#``.

These functions convert numbers when you ask:

.. list-table::
   :widths: 25 45 30
   :header-rows: 1

   * - Function
     - What it gives you
     - Example
   * - ``CINT(X)``
     - An integer, rounded like ``A%=X``
     - ``CINT(2.7)`` is 2 in dialect 4, 3 in dialect 5
   * - ``CSNG(X)``
     - A single
     - ``CSNG(1.23456789#)`` is 1.234568
   * - ``CDBL(X)``
     - A double
     - ``CDBL(.1)`` is .1000000014901161

To drop a fraction and keep the type, use ``INT`` or ``FIX``, in `Math
Functions`_.

Strings and numbers don't mix. ``A$=5`` is a ``Type mismatch``. These functions
go from one to the other:

.. list-table::
   :widths: 25 45 30
   :header-rows: 1

   * - Function
     - What it gives you
     - Example
   * - ``STR$(X)``
     - The number as ``PRINT`` shows it, with a space in front if it isn't
       negative
     - ``STR$(5)`` is ``" 5"``
   * - ``VAL(A$)``
     - The number at the start of the string, or 0
     - ``VAL("12 APPLES")`` is 12
   * - ``HEX$(X)``
     - The number in hexadecimal
     - ``HEX$(255)`` is ``"FF"``
   * - ``OCT$(X)``
     - The number in octal
     - ``OCT$(8)`` is ``"10"``

A negative number prints as 4, 8, or 16 hexadecimal digits, whichever it fits
in. ``HEX$(-1)`` is ``"FFFF"``, and ``HEX$(-40000)`` is ``"FFFF63C0"``.

To read a hexadecimal string back, put a 0 in front of it, as in
``VAL("&H0"+HEX$(X))``. Without the 0, four digits read back as an integer, so
``"9C40"`` comes back as -25536 instead of 40000.

SWAP
----

``SWAP A,B`` trades the values of two variables. It works on arrays too, as in
``SWAP A(1),A(2)``. Both have to be the same type.


Operators
=========

Arithmetic
----------

.. list-table::
   :widths: 20 45 35
   :header-rows: 1

   * - Operator
     - What it does
     - Example
   * - ``+``
     - Adds numbers, and joins strings
     - ``2+3`` is 5
   * - ``-``
     - Subtracts, or changes the sign
     - ``2-3`` is -1
   * - ``*``
     - Multiplies
     - ``2*3`` is 6
   * - ``/``
     - Divides
     - ``7/2`` is 3.5
   * - ``\``
     - Divides whole numbers and drops the remainder
     - ``7\2`` is 3
   * - ``MOD``
     - Gives the remainder
     - ``7 MOD 2`` is 1
   * - ``^``
     - Raises to a power
     - ``2^10`` is 1024

``\`` and ``MOD`` round both numbers to whole numbers before they divide.
Dialect 4 rounds down, so ``7.5\2`` is ``7\2``, which is 3. Dialect 5 rounds to
the nearest, so ``7.5\2`` is ``8\2``, which is 4.

With negative numbers, ``\`` drops the fraction, and ``MOD`` takes the sign of
the first number. ``-7\2`` is -3, and ``-7 MOD 2`` is -1.

A negative number can be raised only to a whole power. ``(-8)^(1/3)`` is an
``Illegal function call``.

Dividing by zero stops the program in dialect 4. Dialect 5 prints a message,
such as ``Division by zero in 20``, and goes on. The answer is the largest
number a single can hold, 1.701412E+38.

An answer that is too big for a single or a double is an ``Overflow``. That
stops the program in dialect 4 too, and dialect 5 goes on with the largest
number. A number that is too big for an integer, as in ``A%=40000``, stops the
program in both dialects. `Handling Errors`_ shows how to catch these.

``+`` joins strings. ``"CAT"+"DOG"`` is ``"CATDOG"``. A string can't be longer
than 254 characters, so joining strings past that is a ``String too long``.

Comparing
---------

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Operator
     - True when
   * - ``A=B``
     - A and B are equal
   * - ``A<>B``
     - A and B are different
   * - ``A<B``
     - A is less than B
   * - ``A>B``
     - A is greater than B
   * - ``A<=B``
     - A is less than or equal to B
   * - ``A>=B``
     - A is greater than or equal to B

A comparison gives you a number, -1 for true and 0 for false:

.. code-block:: text

   PRINT 5>3;5<3
   -1  0

Strings compare by character code, starting from the left. Digits come before
capitals, and capitals come before lower case:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - True
     - Why
   * - ``"APPLE"<"BANANA"``
     - A comes before B
   * - ``"CAT"<"CATS"``
     - The shorter one is first when the rest is the same
   * - ``"Zebra"<"apple"``
     - Capitals come first. Dialect 4 types everything in capitals, so there
       it's ``"ZEBRA"<"APPLE"``, which is false.
   * - ``"10"<"9"``
     - 1 comes before 9
   * - ``"CAT"<>"CAT "``
     - Spaces count

A string and a number don't compare. ``"5"=5`` is a ``Type mismatch``.

Be careful with ``=`` and fractions. Most fractions, even .1, aren't exact in
binary. Add .1 ten times, and the answer prints as 1, but it isn't equal to 1.
Check that the numbers are close instead:

.. code-block:: text

   10 FOR I=1 TO 10:X=X+.1:NEXT
   20 IF X=1 THEN PRINT "EQUAL"
   30 IF ABS(X-1)<.0001 THEN PRINT "CLOSE ENOUGH"
   RUN
   CLOSE ENOUGH

A single and a double can have the same problem. ``.1=.1#`` is false.

Logic
-----

Use ``AND``, ``OR``, and ``NOT`` to combine comparisons in an ``IF``:

.. code-block:: text

   10 IF AGE>12 AND AGE<20 THEN PRINT "TEENAGER"
   20 IF A$="Y" OR A$="YES" THEN PRINT "OK"

These are all of the logic operators:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Operator
     - True when
   * - ``NOT A``
     - A is false
   * - ``A AND B``
     - Both are true
   * - ``A OR B``
     - Either one is true, or both
   * - ``A XOR B``
     - One is true, but not both
   * - ``A EQV B``
     - Both are true, or both are false
   * - ``A IMP B``
     - Always, unless A is true and B is false

BASIC works out both sides of ``AND`` and ``OR`` every time. ``IF X<>0 AND
10/X>2`` still divides by zero when X is 0. Put one ``IF`` inside another
instead:

.. code-block:: text

   10 IF X<>0 THEN IF 10/X>2 THEN PRINT "BIG"

Any number except 0 counts as true, so ``IF X`` is the same as ``IF X<>0``. But
the logic operators are only sure to work with comparisons. ``NOT 1`` is -2,
which is true, and ``1 AND 2`` is 0, which is false. Use ``X=0`` instead of
``NOT X``, and ``X<>0 AND Y<>0`` instead of ``X AND Y``.

To see if A is 1 or 2, use ``A=1 OR A=2``. It's tempting to type ``A=1 OR 2``,
but that asks if ``A=1`` is true or ``2`` is true, and 2 by itself is always
true. For a range, use ``AGE>12 AND AGE<20``. ``12<AGE<20`` doesn't work,
because BASIC only compares two things at a time.

Working With Bits
-----------------

The logic operators work on the bits of whole numbers, 16-bit, 25-bit, or
57-bit:

.. list-table::
   :widths: 40 20 40
   :header-rows: 1

   * - Example
     - Answer
     - What it's good for
   * - ``13 AND 1``
     - 1
     - Checking a bit. This one is 1 for odd numbers.
   * - ``&H41 OR &H20``
     - 97
     - Turning on a bit. This turns A into a.
   * - ``&H61 AND &HDF``
     - 65
     - Turning off a bit. This turns a into A.
   * - ``70000 AND 65535``
     - 4464
     - Keeping the low 16 bits
   * - ``5 XOR 1``
     - 4
     - Flipping a bit
   * - ``NOT 5``
     - -6
     - Flipping all of the bits

Fractions are rounded first, down in dialect 4 and to the nearest in dialect 5.
``2.5 AND 3`` is 2 in dialect 4, and 3 in dialect 5.

A number that needs more than 57 bits is an ``Overflow``.

``&HFFFF`` is -1, which has all of its bits on, so ``X AND &HFFFF`` doesn't
change X. Use 65535, or ``&H0FFFF``, to keep the low 16 bits.

To put two 16-bit numbers together, multiply one and add the other, and keep
the answer in a double. To take them apart again, use ``\`` and ``AND``:

.. code-block:: text

   10 HI=&H0DEAD:LO=&H0BEEF
   20 X#=HI*65536+LO
   30 PRINT HEX$(X#);" ";HEX$(X#\65536);" ";HEX$(X# AND 65535)
   RUN
   DEADBEEF DEAD BEEF

Order of Operations
-------------------

BASIC works out a formula in this order. Operators on the same row go from left
to right:

.. list-table::
   :widths: 10 40 50
   :header-rows: 1

   * -
     - Operators
     -
   * - 1
     - ``( )``
     - Parentheses and functions
   * - 2
     - ``^``
     - Powers
   * - 3
     - ``-``
     - Changing the sign
   * - 4
     - ``*`` ``/``
     - Multiplying and dividing
   * - 5
     - ``\``
     - Dividing whole numbers
   * - 6
     - ``MOD``
     - Remainders
   * - 7
     - ``+`` ``-``
     - Adding and subtracting
   * - 8
     - ``=`` ``<>`` ``<`` ``>`` ``<=`` ``>=``
     - Comparing
   * - 9
     - ``NOT``
     -
   * - 10
     - ``AND``
     -
   * - 11
     - ``OR``
     -
   * - 12
     - ``XOR``
     -
   * - 13
     - ``EQV``
     -
   * - 14
     - ``IMP``
     -

These can surprise you:

.. list-table::
   :widths: 30 20 50
   :header-rows: 1

   * - Formula
     - Answer
     - Why
   * - ``-2^2``
     - -4
     - The power is first. ``(-2)^2`` is 4.
   * - ``2^3^2``
     - 64
     - Left to right, so it's ``8^2``
   * - ``7 MOD 2*3``
     - 1
     - ``*`` is first, so it's ``7 MOD 6``
   * - ``1 OR 2 AND 4``
     - 1
     - ``AND`` is first, so it's ``1 OR 0``


Printing
========

PRINT
-----

``PRINT`` shows strings and numbers on the screen. ``?`` is a short way to
type it. What goes between the items decides where the next one goes:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Between items
     - What it does
   * - ``;``
     - The next item goes right after this one.
   * - ``,``
     - The next item goes to the next column. Columns are 14 characters
       wide.
   * - Nothing at the end
     - The next ``PRINT`` starts a new line.
   * - ``;`` or ``,`` at the end
     - The next ``PRINT`` goes on the same line.

.. code-block:: text

   10 PRINT "HELLO";
   20 PRINT " THERE"
   30 PRINT "TOTAL:";42
   40 PRINT
   50 PRINT 3;-3;3.5
   RUN
   HELLO THERE
   TOTAL: 42

    3 -3  3.5

A number always has a space after it, and a space before it in place of a plus
sign. A string has no spaces of its own, so put them in the quotes, as in
``" THERE"``. ``PRINT`` on its own ends the line. If the line is already
ended, that prints an empty line.

If the next string or number doesn't fit on the rest of the line, it starts on
the next line. Only a string too long for a whole line wraps, where the screen
ends. The screen is 80 characters
wide, or 40 in the 320-pixel-wide video modes.

Printing in Columns
-------------------

Commas make quick columns:

.. code-block:: text

   10 PRINT "NAME","PRICE"
   20 PRINT "APPLE",1.25
   30 PRINT "BANANA",.5
   RUN
   NAME          PRICE
   APPLE          1.25
   BANANA         .5

To line up the decimal points, as for money, use `PRINT USING`_. For other
columns, use these:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Function
     - What it does
   * - ``TAB(N)``
     - Moves to column N. If the line is already past it, dialect 4 does
       nothing, and dialect 5 goes to column N of the next line.
   * - ``SPC(N)``
     - Prints N spaces.
   * - ``POS(0)``
     - Gives the column that the next character goes in.

Dialect 4 counts columns from 0, and dialect 5 counts them from 1. So
``TAB(12)`` moves one column further in dialect 4 than in dialect 5. In dialect
5, a number past the width of the screen wraps around, so on an 80-column
screen ``SPC(100)`` prints 20 spaces and ``TAB(100)`` goes to column 20.
Dialect 4 prints all 100 spaces.

.. tab:: Dialect 5

   .. code-block:: text

      10 PRINT "Name";TAB(12);"Price"
      20 PRINT "Apple";TAB(12);1.25
      RUN
      Name       Price
      Apple       1.25

.. tab:: Dialect 4

   .. code-block:: text

      10 PRINT "NAME";TAB(12);"PRICE"
      20 PRINT "APPLE";TAB(12);1.25
      RUN
      NAME        PRICE
      APPLE        1.25

How Numbers Are Printed
-----------------------

A single prints with up to 7 digits, and a double with up to 16. The last digit
is rounded. There is no 0 before the point.

A number prints with an exponent when it needs more digits than that, or when
it is a fraction with too many zeros after the point. ``E+20`` means "times ten
to the 20th", and a double uses ``D`` in place of ``E``. A whole number that
its type holds exactly is the exception: it always prints all of its digits.

.. list-table::
   :widths: 35 40 25
   :header-rows: 1

   * - ``PRINT``
     - You see
     - Why
   * - ``1/3``
     - ``.3333333``
     - 7 digits, no 0 before the point
   * - ``1#/3``
     - ``.3333333333333333``
     - 16 digits for a double
   * - ``2/3*1E10``
     - ``6.666667E+09``
     - Too many digits for a single
   * - ``.000001``
     - ``.000001``
     - It fits in 7 places
   * - ``1E-8``
     - ``1E-08``
     - Too many zeros after the point
   * - ``16777215``
     - ``16777215``
     - A whole number a single holds exactly
   * - ``1E16``
     - ``1E+16``
     - Too big for a single to hold exactly
   * - ``1D16``
     - ``10000000000000000``
     - A whole number a double holds exactly
   * - ``1.5D20``
     - ``1.5D+20``
     - Too big for a double to hold exactly

``STR$`` turns a number into the same text that ``PRINT`` shows, without the
space after it.

PRINT USING
-----------

``PRINT USING`` prints with a format that you give it, which is the way to line
up money and make tables:

.. code-block:: text

   PRINT USING "###.##";3.14159;10;-2.5
     3.14 10.00 -2.50

Each ``#`` is a place for a digit. Numbers line up on the right, and
fractions are rounded to the places after the point. When the format runs out,
it starts over for the next number, as in the example. Anything in the format
that isn't a place prints as it is: ``PRINT USING "TOTAL: ###.##";4.5`` prints
``TOTAL:   4.50``.

These are the places for numbers:

.. list-table::
   :widths: 25 45 30
   :header-rows: 1

   * - Format
     - What it does
     - Example
   * - ``#``
     - A digit
     - ``"###"`` with 42 is `` 42``
   * - ``.``
     - The point
     - ``"#.##"`` with 2.5 is ``2.50``
   * - ``,`` before the point
     - A comma every three digits
     - ``"#,###,###"`` with 1234567 is ``1,234,567``
   * - ``+`` first or last
     - The sign, + or -
     - ``"+##"`` with 5 is `` +5``
   * - ``-`` last
     - A minus sign after the number
     - ``"##.##-"`` with -5 is `` 5.00-``
   * - ``**`` first
     - Fills the space on the left with ``*``
     - ``"**#.##"`` with 1.5 is ``**1.50``
   * - ``$$`` first
     - A ``$`` right before the digits
     - ``"$$##.##"`` with 4.5 is ``  $4.50``
   * - ``**$`` first
     - Both of those
     - ``"**$#.##"`` with 1.5 is ``**$1.50``
   * - ``^^^^`` last
     - An exponent
     - ``"##.##^^^^"`` with 12345 is `` 1.23E+04``

A number too big for its places prints whole, with a ``%`` in front: ``PRINT
USING "##";123`` prints ``%123``. A minus sign always prints, so a negative
number needs a place for it too, or it gets the ``%``. A format shows at most 7
digits of a single, or 16 of a double. Any places past those print as 0.

These are the places for strings:

.. list-table::
   :widths: 25 45 30
   :header-rows: 1

   * - Format
     - What it does
     - Example
   * - ``!``
     - The first character
     - ``"!. !."`` with JOHN and SMITH is ``J. S.``
   * - ``\  \``
     - As many characters as the two ``\`` marks and the spaces between
       them
     - ``"\   \"`` with ABCDEFGH is ``ABCDE``
   * - ``&``
     - The whole string
     - ``"&, &"`` with SMITH and JOHN is ``SMITH, JOHN``

To print one of these characters as it is, put ``_`` before it. ``PRINT USING
"_##";5`` prints ``#5``.

WRITE
-----

``WRITE`` prints its items with commas between them and quotation marks around
the strings, and no extra spaces:

.. code-block:: text

   WRITE "APPLE",1.25,-3
   "APPLE",1.25,-3

That's the form ``INPUT #`` reads back, so ``WRITE #`` is the way to save data
in a file. `Files`_ shows how.

Clearing the Screen, Colors, and the Cursor
-------------------------------------------

These handle the screen:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``CLS``
     - Clears the screen in the background color and puts the cursor at
       the top left.
   * - ``COLOR F,B``
     - Sets the text color to F and the background color to B, each 0 to
       255. Leave one out to keep it, as in ``COLOR ,4``. ``COLOR`` alone
       goes back to the normal colors, and turns off bright text and
       underlining too.
   * - ``LOCATE R,C,V,S``
     - Moves the cursor to row R, column C, counting from 1. V is 1 to
       show the cursor and 0 to hide it. S is its shape, 0 to 6. Leave out
       any of them, as in ``LOCATE ,,0``.
   * - ``CSRLIN``
     - Gives the row the cursor is on, counting from 1.
   * - ``POS(0)``
     - Gives the column the cursor is on. Dialect 5 counts from 1, and
       dialect 4 counts from 0.

.. code-block:: text

   10 COLOR 15,4:CLS
   20 LOCATE 10,30:PRINT "HELLO"

The colors are the terminal's 256-color palette. 0 to 7 are black, red,
green, yellow, blue, magenta, cyan, and white, and 8 to 15 are the bright
ones. GW-BASIC numbers its colors differently, so a ported program may need
its colors changed. The cursor shapes are 0 the normal cursor, 1 and 2 a
block, 3 and 4 an underline, and 5 and 6 a bar, blinking or steady.
At the ``Ok`` prompt the cursor always shows, in the normal shape, so you
can edit. A line you type, and ``CONT``, get back the cursor the program
set with ``LOCATE``. ``RUN``, ``NEW``, ``CLEAR``, and ``LOAD`` go back to
the normal cursor.

Escape Sequences
----------------

The terminal can do much more, such as underlining and drawing boxes, through
escape sequences. These are short strings that start with ``CHR$(27)``, and
:doc:`term` lists them all. Print them along with your text. BASIC knows that
they take no room on the line, so commas, ``TAB``, ``POS``, and the move to a
new line when text doesn't fit all work as you'd expect.

In dialect 4, everything you type is in capitals, but many sequences end in a
lowercase letter. Type that letter with ``CHR$``. This underlines a word in
dialect 4, with ``CHR$(109)`` for each ``m``:

.. code-block:: text

   PRINT CHR$(27);"[4";CHR$(109);"HELLO";CHR$(27);"[0";CHR$(109)


Input
=====

Asking the User
---------------

``INPUT`` waits for the user to type a reply and press Enter, and puts the
reply in a variable. Give it a question to ask, and a ``?`` follows it:

.. code-block:: text

   10 INPUT "What's your name";N$
   20 PRINT "Hello, ";N$
   30 INPUT "Two numbers to add";A,B
   40 PRINT A;"+";B;"=";A+B
   RUN
   What's your name? Ann
   Hello, Ann
   Two numbers to add? 3,4
    3 + 4 = 7

For several variables, the reply has the same number of items, with commas
between them. When a reply doesn't fit, BASIC says ``?Redo from start`` and
asks again: too few items or too many, text where a number belongs, or a
number too big for its variable. Nothing is stored until a reply fits.

Pressing Enter alone gives 0 or an empty string when there is one
variable, and asks again when there are more.

A reply is kept as the user typed it, so a program that asks for Y or N should
check for both: ``IF K$="Y" OR K$="y" THEN 100``.

A string in a reply needs quotation marks only if it has a comma, or
spaces at the start or the end that should be kept.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Form
     - What it does
   * - ``INPUT "Age: ",A``
     - Asks ``Age:``, with no ``?``.
   * - ``INPUT;"Age";A``
     - Keeps the cursor on the same line after Enter, so the next
       ``PRINT`` goes after the reply.

``LINE INPUT`` takes the whole line as it is typed, commas and quotation
marks too, into one string variable. It adds no ``?`` to its question:

.. code-block:: text

   10 LINE INPUT "Say something: ";S$
   20 PRINT "You said: ";S$
   RUN
   Say something: Well, "hi" there
   You said: Well, "hi" there

Reading Keys in a Game
----------------------

These functions read keys as they are typed. The keys don't show on the
screen:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Function
     - What it gives
   * - ``INKEY$``
     - The key the user pressed, or an empty string when no key is waiting.
   * - ``INPUT$(N)``
     - The next N characters typed, waiting for them.

``INKEY$`` never waits, so a game can go on moving things while it watches the
keyboard. This moves a star around the screen with the arrow keys, and Q
quits:

.. tab:: Dialect 5

   .. code-block:: text

      10 X=20:Y=10:CLS
      20 LOCATE Y,X:PRINT "*";
      30 K$=INKEY$:IF K$="" THEN 30
      40 LOCATE Y,X:PRINT " ";
      50 IF K$=CHR$(27)+"[A" AND Y>1 THEN Y=Y-1
      60 IF K$=CHR$(27)+"[B" AND Y<20 THEN Y=Y+1
      70 IF K$=CHR$(27)+"[C" AND X<40 THEN X=X+1
      80 IF K$=CHR$(27)+"[D" AND X>1 THEN X=X-1
      90 IF K$="Q" OR K$="q" THEN END
      100 GOTO 20

.. tab:: Dialect 4

   .. code-block:: text

      10 X=20:Y=10:CLS
      20 LOCATE Y,X:PRINT "*";
      30 K$=INKEY$:IF K$="" THEN 30
      40 LOCATE Y,X:PRINT " ";
      50 IF K$=CHR$(27)+"[A" AND Y>1 THEN Y=Y-1
      60 IF K$=CHR$(27)+"[B" AND Y<20 THEN Y=Y+1
      70 IF K$=CHR$(27)+"[C" AND X<40 THEN X=X+1
      80 IF K$=CHR$(27)+"[D" AND X>1 THEN X=X-1
      90 IF K$="Q" OR K$=CHR$(113) THEN END
      100 GOTO 20

In dialect 4, a ``"q"`` typed in a program line becomes ``"Q"``, so the
dialect 4 version uses ``CHR$(113)`` for a lowercase q.

Keys pressed while the program is busy are kept in order, and each ``INKEY$``
gives the next one. To wait for a key, as in "Press any key", loop until
``INKEY$`` gives one: ``100 IF INKEY$="" THEN 100``.
``KEYBOARD``, on the :doc:`basic-g` page, tells which keys are held down.

The arrow keys and the other special keys send an escape sequence, a string
that starts with ``CHR$(27)``, the Escape character. ``INKEY$`` gives the
whole sequence as one key:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Key
     - ``INKEY$`` gives
   * - Up, Down, Right, Left
     - ``CHR$(27)+"[A"``, ``"[B"``, ``"[C"``, ``"[D"``
   * - Home, End
     - ``CHR$(27)+"[H"``, ``"[F"``
   * - Insert, Delete
     - ``CHR$(27)+"[2~"``, ``"[3~"``
   * - Page Up, Page Down
     - ``CHR$(27)+"[5~"``, ``"[6~"``
   * - F1 to F4
     - ``CHR$(27)+"OP"``, ``"OQ"``, ``"OR"``, ``"OS"``
   * - Escape
     - ``CHR$(27)``
   * - Enter, Tab, Backspace
     - ``CHR$(13)``, ``CHR$(9)``, ``CHR$(127)``

The other function keys, and keys held with Shift, Ctrl, or Alt, are in
:doc:`term`.

Lists of Data in the Program
----------------------------

``DATA`` lines hold a list of numbers and strings. ``READ`` takes the next
ones from the list, in order, into variables. ``RESTORE`` starts the list
over, and ``RESTORE`` with a line number starts it at that line:

.. code-block:: text

   10 FOR I=1 TO 3
   20 READ P$,D
   30 PRINT P$;" is";D;"million km from the Sun"
   40 NEXT
   50 RESTORE 110
   60 READ P$:PRINT "From line 110: ";P$
   100 DATA Mercury,58,Venus,108
   110 DATA "Earth, home",150
   RUN
   Mercury is 58 million km from the Sun
   Venus is 108 million km from the Sun
   Earth, home is 150 million km from the Sun
   From line 110: Earth, home

``DATA`` lines can go anywhere in the program. They don't do anything when
the program gets to them, so they are often put at the end.

Put a string in quotation marks if it has a comma, a colon, or spaces at the
start or the end that should be kept. To put a remark after ``DATA``, start it
with ``:'``, as in ``DATA 31,28,31:' JAN TO MAR``.

A ``READ`` past the end of the list is ``Out of DATA``. A ``READ`` of text into
a number variable is a ``Syntax error``, and the message gives the number of
the ``DATA`` line, so you can find the item to fix.


Decisions, Loops, and Subroutines
=================================

IF, THEN, and ELSE
------------------

``IF`` tests something, and ``THEN`` says what to do when it's true. After
``THEN`` comes a line number to go to, or statements to run:

.. code-block:: text

   10 N=7
   20 INPUT "Guess";G
   30 IF G<N THEN PRINT "Too low":GOTO 20
   40 IF G>N THEN PRINT "Too high":GOTO 20
   50 PRINT "Right!"
   RUN
   Guess? 3
   Too low
   Guess? 9
   Too high
   Guess? 7
   Right!

When the test is false, BASIC skips the rest of the line, every statement
after the ``THEN``, and goes on with the next line.

``ELSE`` says what to do when the test is false. Everything after ``ELSE``, to
the end of the line, belongs to it:

.. code-block:: text

   30 IF G=N THEN PRINT "Right!" ELSE PRINT "Wrong":GOTO 20

In an ``IF`` inside another ``IF``, an ``ELSE`` goes with the nearest ``THEN``
that doesn't have one yet.

GOTO
----

``GOTO 100`` goes on at line 100. To pick a line with a variable, use `ON GOTO
and ON GOSUB`_.

FOR and NEXT
------------

``FOR`` and ``NEXT`` run the lines between them once for each value of a
variable. ``STEP`` sets how much the variable changes each time, and a
negative ``STEP`` counts down. The name after ``NEXT`` can be left off, and
``NEXT J,I`` ends two loops at once.

.. code-block:: text

   10 FOR ROW=1 TO 4
   20   FOR STAR=1 TO ROW
   30     PRINT "*";
   40   NEXT STAR
   50   PRINT
   60 NEXT ROW
   70 FOR N=10 TO 0 STEP -2:PRINT N;:NEXT N
   RUN
   *
   **
   ***
   ****
    10  8  6  4  2  0

After the loop, the variable is one ``STEP`` past the last value it ran with.
To leave a loop early, ``GOTO`` a line past its ``NEXT``. To leave an inner
loop and go on with the outer one, ``GOTO`` the outer ``NEXT``.

An integer loop variable, as in ``FOR I%=1 TO 100``, runs more than twice as
fast. A double can't be a loop variable: ``FOR X#=1 TO 3`` is a ``Type
mismatch``.

An old delay loop, such as ``FOR I=1 TO 1000:NEXT``, is over much sooner here
than on the computers of the time. Use ``TIMER`` for a delay, as `Timing a
Program`_ shows.

In dialect 4, ``FOR`` puts the loop on a stack, and any ``NEXT`` with the
loop's name takes it from there, wherever that ``NEXT`` is. The end is tested
at the ``NEXT``, so a loop always runs at least once.

In dialect 5, ``FOR`` and ``NEXT`` pair up like ``WHILE`` and ``WEND``: the
``FOR`` finds its ``NEXT`` below it, and only that ``NEXT`` runs the loop. A
loop whose start is already past its end, such as ``FOR I=5 TO 1``, goes
straight past its ``NEXT`` without running.

So to skip the rest of the loop for one value, dialect 5 goes to the
``NEXT``, and dialect 4 can also use a second ``NEXT``. Both of these print 1,
2, 4, and 5:

.. tab:: Dialect 5

   .. code-block:: text

      10 FOR I=1 TO 5
      20   IF I=3 THEN 40
      30   PRINT I;
      40 NEXT I

.. tab:: Dialect 4

   .. code-block:: text

      10 FOR I=1 TO 5
      20   IF I=3 THEN NEXT I
      30   PRINT I;
      40 NEXT I

WHILE and WEND
--------------

``WHILE`` runs the lines up to ``WEND`` for as long as its test is true. It
tests first, so when the test starts out false, the lines don't run at all:

.. code-block:: text

   10 N=1
   20 WHILE N<100
   30   PRINT N;
   40   N=N*2
   50 WEND
   RUN
    1  2  4  8  16  32  64

GOSUB and RETURN
----------------

``GOSUB`` runs a subroutine: it goes to a line, and the ``RETURN`` at the end
of the subroutine comes back to the statement after the ``GOSUB``:

.. code-block:: text

   10 FOR I=1 TO 3
   20   GOSUB 100
   30 NEXT I
   40 END
   100 PRINT "Line";I
   110 RETURN
   RUN
   Line 1
   Line 2
   Line 3

The subroutine uses the same variables as the rest of the program. A loop in a
subroutine needs its own variable, or it ends the loop that called it.

``RETURN 200`` comes back to line 200 instead. A subroutine can call another,
or itself, about 25 deep, and fewer when loops are open too. Leaving a
subroutine with ``GOTO`` instead of ``RETURN`` uses up one of those each time,
and ends in ``Out of memory``.

ON GOTO and ON GOSUB
--------------------

``ON N GOTO`` goes to the first line in the list when N is 1, the second when
it's 2, and so on. ``ON N GOSUB`` does the same with subroutines, which makes
a menu:

.. code-block:: text

   10 PRINT "1 Hello  2 Count  3 Quit"
   20 INPUT "Choice";C
   30 ON C GOSUB 100,200,300
   40 GOTO 10
   100 PRINT "Hello there":RETURN
   200 FOR I=1 TO 3:PRINT I;:NEXT I:PRINT:RETURN
   300 PRINT "Goodbye":END
   RUN
   1 Hello  2 Count  3 Quit
   Choice? 1
   Hello there
   1 Hello  2 Count  3 Quit
   Choice? 2
    1  2  3
   1 Hello  2 Count  3 Quit
   Choice? 3
   Goodbye

When N is 0, or more than the lines in the list, BASIC goes on with the next
statement.


Math Functions
==============

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Function
     - What it gives
   * - ``ABS(X)``
     - X without its sign. ``ABS(-3.5)`` is 3.5.
   * - ``SGN(X)``
     - -1 when X is negative, 0 when it's 0, and 1 when it's positive.
   * - ``INT(X)``
     - The whole number at or below X. ``INT(-2.7)`` is -3.
   * - ``FIX(X)``
     - X with its fraction dropped. ``FIX(-2.7)`` is -2.
   * - ``SQR(X)``
     - The square root.
   * - ``SIN(X)``, ``COS(X)``, ``TAN(X)``
     - The sine, cosine, and tangent of an angle in radians.
   * - ``ATN(X)``
     - The angle, in radians, whose tangent is X.
   * - ``LOG(X)``
     - The natural logarithm.
   * - ``EXP(X)``
     - e to the power X.

Give a function a double, and it gives back a double: ``SQR(2#)`` is
1.414213562373095.

There is no ``PI``, but ``ATN(1)*4`` is pi, and ``ATN(1#)*4`` is pi as a
double. To use degrees, multiply them by pi/180:

.. code-block:: text

   PI=ATN(1)*4:PRINT PI;SIN(30*PI/180)
    3.141593  .5

For a logarithm in another base, divide by the logarithm of the base:
``LOG(1000)/LOG(10)`` is 3. For other roots, use a power: ``27^(1/3)`` is 3.
For the cube root of a number that might be negative, use
``SGN(X)*ABS(X)^(1/3)``.

Random Numbers
--------------

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Function or statement
     - What it does
   * - ``RND(1)``
     - Gives the next random number, from 0 up to, but not including, 1.
   * - ``RND``
     - The same as ``RND(1)``.
   * - ``RND(0)``
     - Gives the last number again.
   * - ``RND(-N)``
     - Sets the seed from N, and then gives a number.
   * - ``RANDOMIZE N``
     - Sets the seed to N.
   * - ``RANDOMIZE``
     - Asks the user for the seed.
   * - ``RANDOMIZE TIMER``
     - Sets the seed from the clock.

To roll a die, multiply and take the whole part: ``INT(RND(1)*6)+1`` is 1 to
6.

.. code-block:: text

   10 RANDOMIZE 1984
   20 FOR I=1 TO 10
   30   PRINT INT(RND(1)*6)+1;
   40 NEXT I
   RUN
    2  2  5  1  6  3  1  5  6  4

When BASIC starts, it gets a random seed from the host, so a program that
just wants some randomness for a game never needs to set a seed.

The same seed gives the same numbers every time, which is handy for testing a
game, and is why you'll see the same rolls as above.

Your Own Functions
------------------

``DEF FN`` makes a function out of a formula. The name starts with ``FN``, and
the parameters in parentheses stand for the values the function is given:

.. code-block:: text

   10 DEF FNC(F)=(F-32)*5/9
   20 DEF FNR(X,P)=INT(X*10^P+.5)/10^P
   30 FOR F=32 TO 212 STEP 60
   40   PRINT F;FNR(FNC(F),1)
   50 NEXT F
   RUN
    32  0
    92  33.3
    152  66.7
    212  100

``FNC`` turns Fahrenheit into Celsius, and ``FNR`` rounds X to P places. A
function can have any number of parameters, or none, as in ``DEF
FND=INT(RND(1)*6)+1``. A function whose name ends in ``$`` gives a string.

The parameters belong to the function. Line 30's ``F`` is not changed by
``FNC``, even though they have the same name. Other variables in the
formula are used as they are when the function runs.

The ``DEF FN`` line has to run before the function is used. In dialect 4, as
for variables, only the first two letters after ``FN`` count, so ``FNABC`` and
``FNABD`` are the same function.


String Functions
================

A string can be up to 254 characters long. ``+`` joins strings:
``"Hi"+" "+"there"`` is ``"Hi there"``. These functions take strings apart:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Function
     - What it gives
   * - ``LEN(A$)``
     - The number of characters.
   * - ``LEFT$(A$,N)``
     - The first N characters.
   * - ``RIGHT$(A$,N)``
     - The last N characters.
   * - ``MID$(A$,S,N)``
     - N characters, starting at character S.
   * - ``MID$(A$,S)``
     - The characters from character S to the end.
   * - ``INSTR(A$,B$)``
     - Where ``B$`` first appears in ``A$``, or 0 if it doesn't.
   * - ``INSTR(S,A$,B$)``
     - The same, starting at character S.

.. code-block:: text

   10 A$="Picocomputer"
   20 PRINT LEN(A$);LEFT$(A$,4);" ";RIGHT$(A$,8);" ";MID$(A$,5,3)
   30 PRINT INSTR(A$,"com");INSTR(A$,"xyz")
   RUN
    12 Pico computer com
    5  0

On the left of an ``=``, ``MID$`` puts characters into a string instead of
taking them out: ``A$="Hello":MID$(A$,1)="J"`` makes ``A$`` into
``"Jello"``. It replaces only characters that are already there and never
makes the string longer. To place text in columns, start with spaces:
``L$=SPACE$(20):MID$(L$,1)=N$:MID$(L$,15)=S$``.

These functions make strings out of characters and their codes:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Function
     - What it gives
   * - ``ASC(A$)``
     - The code of the first character. ``ASC("A")`` is 65.
   * - ``CHR$(N)``
     - The character with code N. ``CHR$(97)`` is ``"a"``.
   * - ``SPACE$(N)``
     - N spaces.
   * - ``STRING$(N,A$)``
     - N copies of the first character of ``A$``.
   * - ``STRING$(N,C)``
     - N copies of the character with code C.

In dialect 4, a letter you type becomes a capital, so use ``CHR$`` for a
lowercase letter: ``CHR$(97)`` for a.

These functions turn numbers into strings and back:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Function
     - What it gives
   * - ``STR$(X)``
     - The number as ``PRINT`` shows it, with a space in front if it isn't
       negative. ``STR$(5)`` is ``" 5"``.
   * - ``VAL(A$)``
     - The number at the start of the string, or 0. ``VAL("12 APPLES")`` is
       12.
   * - ``HEX$(X)``
     - The number in hexadecimal. ``HEX$(255)`` is ``"FF"``.
   * - ``OCT$(X)``
     - The number in octal. ``OCT$(8)`` is ``"10"``.


Dates, Times, and Timers
========================

Date and Time
-------------

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Function
     - What it gives
   * - ``DATE$``
     - The date, as ``"12-25-2026"``.
   * - ``TIME$``
     - The time on a 24-hour clock, as ``"14:30:05"``.

Timing a Program
----------------

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Function
     - What it gives
   * - ``TIMER``
     - The seconds since midnight, a whole number.
   * - ``TIMER(.001)``
     - The milliseconds since the program was started with ``RUN``.
   * - ``TIMER(.01)``
     - The hundredths of a second since ``RUN``.
   * - ``TIMER(.1)``
     - The tenths of a second since ``RUN``.
   * - ``TIMER(1)``
     - The seconds since ``RUN``.

The counts since ``RUN`` are 31 bits, more than the 25 bits of a single, so
keep them in a double variable, such as ``T#``. After 2^31-1, which is about
24.9 days of milliseconds, they start again at 0.

This times a loop:

.. code-block:: text

   10 FOR I=1 TO 20000:NEXT I
   20 PRINT "The loop took";TIMER(.001);"milliseconds"

Doing Something Every Few Seconds
---------------------------------

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``ON TIMER(N) GOSUB line``
     - Sets the subroutine to run every N seconds, from .001 to 86400.
       Line 0 takes the subroutine away.
   * - ``TIMER ON``
     - Starts the timer.
   * - ``TIMER OFF``
     - Stops the timer.
   * - ``TIMER STOP``
     - Holds the timer. A time that comes while it's held runs the
       subroutine once at the next ``TIMER ON``.

The subroutine runs between statements, so the program goes on with what it
was doing when the subroutine returns. This counts down from 10, one number a
second, while a clock ticks in the corner of the screen. The subroutine puts
the cursor back where it found it, so the next number goes after the last
one. ``POS(0)`` counts from 0 in dialect 4, so the dialect 4 version adds 1
for ``LOCATE``:

.. tab:: Dialect 5

   .. code-block:: text

      10 CLS:ON TIMER(1) GOSUB 100:TIMER ON
      20 FOR I=10 TO 1 STEP -1:PRINT I;
      30 T#=TIMER(.001):WHILE TIMER(.001)-T#<1000:WEND
      40 NEXT I:PRINT "Liftoff!":END
      100 R=CSRLIN:C=POS(0)
      110 LOCATE 1,72:PRINT TIME$;:LOCATE R,C:RETURN

.. tab:: Dialect 4

   .. code-block:: text

      10 CLS:ON TIMER(1) GOSUB 100:TIMER ON
      20 FOR I=10 TO 1 STEP -1:PRINT I;
      30 T#=TIMER(.001):WHILE TIMER(.001)-T#<1000:WEND
      40 NEXT I:PRINT "LIFTOFF!":END
      100 R=CSRLIN:C=POS(0)+1
      110 LOCATE 1,72:PRINT TIME$;:LOCATE R,C:RETURN

Set the timer up once, before the loop, because each ``ON TIMER`` and ``TIMER
ON`` starts the wait over. Keep the subroutine shorter than the time in
``ON TIMER``: one that takes longer is due to run again as soon as it returns,
and the rest of the program never gets a turn.


Handling Errors
===============

An error usually stops the program. ``ON ERROR GOTO`` sends the program to an
error handler instead. The handler deals with the error and goes back to the
program with ``RESUME``. It can check ``ERR`` to see which error it was.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``ON ERROR GOTO line``
     - Sends the program to the handler at the line when an error happens.
   * - ``ON ERROR GOTO 0``
     - Turns the handler off. In the handler, it stops the program with the
       error's message.
   * - ``RESUME``
     - Runs the statement with the error again.
   * - ``RESUME 0``
     - The same as ``RESUME``.
   * - ``RESUME NEXT``
     - Goes on with the statement after the error.
   * - ``RESUME line``
     - Goes on at the line.
   * - ``ERR``
     - The number of the error. `Error Messages`_ lists them.
   * - ``ERL``
     - The line the error was in, or 65535 for a line typed at the prompt.
   * - ``ERROR N``
     - Makes error N happen. Without a handler, it stops the program.

This program divides two numbers. When the second one is 0, the handler says
so and asks again, instead of the program stopping:

.. code-block:: text

   10 ON ERROR GOTO 100
   20 INPUT "Two numbers";A,B
   30 C=A/B:PRINT A;"divided by";B;"is";C
   40 GOTO 20
   100 IF ERR=11 THEN PRINT "Can't divide by zero":RESUME 20
   110 ON ERROR GOTO 0
   RUN
   Two numbers? 10,4
    10 divided by 4 is 2.5
   Two numbers? 5,0
   Can't divide by zero
   Two numbers?

Error 11 is ``Division by zero``. The handler checks ``ERR`` for it, and
``RESUME 20`` goes back for new numbers. Any other error gets to line 110,
which stops the program with that error's message. Line 30 works out the
answer before it prints, so nothing is printed when the division fails. A
handler ends with ``RESUME``, ``ON ERROR GOTO 0``, or ``END``.

An error inside the handler stops the program. Ctrl-C is not an error, so it
stops the program too. A reply to ``INPUT`` that doesn't fit is not an error
either: BASIC asks again, as `Asking the User`_ shows.

A division by zero, or an overflow of a single or a double, goes to the
handler when there is one. Without one, dialect 4 stops the program, and
dialect 5 prints the message and goes on.


Files
=====

Files and Directories
---------------------

``FILES`` lists the files in the current directory. A directory holds files,
and other directories, so related files can be kept together. This makes a
directory for games and saves a program in it:

.. code-block:: text

   MKDIR "GAMES"
   SAVE "GAMES/HELLO.BAS"
   CHDIR "GAMES"
   FILES
   MSC0:/GAMES
       55 HELLO.BAS

After ``CHDIR "GAMES"``, ``GAMES`` is the current directory, so ``FILES``,
``SAVE``, and ``LOAD`` work there without the ``GAMES/``. ``CHDIR ".."`` goes
back up. ``FILES`` shows the current directory and its drive first, then each
file with its size in bytes.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``FILES``
     - Lists the files and directories in the current directory.
   * - ``FILES "*.BAS"``
     - Lists the ones that match a pattern.
   * - ``KILL "OLD.BAS"``
     - Removes a file. A pattern removes every file that matches.
   * - ``NAME "A.BAS" AS "B.BAS"``
     - Renames a file or a directory, or moves it to another directory on
       the same drive. A file that already has the new name is replaced.
   * - ``CHDIR "GAMES"``
     - Makes a directory the current one. A drive name alone, as in
       ``CHDIR "MSC0:"``, changes drive.
   * - ``MKDIR "GAMES"``
     - Makes a directory.
   * - ``RMDIR "GAMES"``
     - Removes a directory, which must be empty.

In a pattern, ``*`` matches any run of characters and ``?`` matches any one.
A ``.`` is a character like any other, so ``*.*`` matches only names with a
``.`` in them, and ``*`` matches every name. A pattern works only in the last
part of a path. ``FILES`` stops at ``--MORE--`` when the screen is full.

Close a file before you ``KILL`` or ``NAME`` it, or it can give ``File already
open``. The drives, and the characters a name can have, are in
:ref:`port-filesystems`.

Saving Scores and Other Data
----------------------------

This game keeps its high score in a file:

.. code-block:: text

   10 ON ERROR GOTO 200
   20 OPEN "HISCORE.DAT" FOR INPUT AS #1
   30 INPUT #1,HS,PN$
   40 CLOSE 1
   50 ON ERROR GOTO 0
   60 PRINT "High score";HS;"by ";PN$
   70 INPUT "Your score";S
   80 IF S<=HS THEN END
   90 INPUT "Your name";PN$
   100 OPEN "HISCORE.NEW" FOR OUTPUT AS #1
   110 WRITE #1,S,PN$
   120 CLOSE 1
   130 NAME "HISCORE.NEW" AS "HISCORE.DAT"
   140 END
   200 HS=1000:PN$="RDT":CLOSE 1
   210 RESUME 50

The first time it runs there's no ``HISCORE.DAT``, so line 20 has an error,
and the error handler at line 200 sets a high score to beat, as `Handling
Errors`_ explains. ``WRITE #`` puts commas between the items and quotation
marks around the strings, the way ``INPUT #`` reads them back. The new score
goes into ``HISCORE.NEW`` first, and ``NAME`` replaces ``HISCORE.DAT`` with it
only once it's written, so the old score is never lost halfway. A program that
has to be sure can also look for ``HISCORE.NEW`` when ``HISCORE.DAT`` is
missing.

These open and close files, and devices such as a MIDI instrument, which are
read and written like files. A file number is 1 to 15. In ``OPEN`` and
``CLOSE``, the ``#`` in front of a file number can be left out.

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Statement
     - What it does
   * - ``OPEN "NAME" FOR OUTPUT AS #1``
     - Opens a file to write, as file 1. It empties the file first, or
       makes it.
   * - ``OPEN "NAME" FOR INPUT AS #1``
     - Opens a file to read.
   * - ``OPEN "NAME" FOR APPEND AS #1``
     - Opens a file to add to its end, or makes it.
   * - ``CLOSE 1``
     - Closes file 1. ``CLOSE 1,2`` closes both.
   * - ``CLOSE``
     - Closes every file.
   * - ``RESET``
     - The same as ``CLOSE``.

``END``, ``RUN``, ``NEW``, and ``LOAD`` close every file. ``STOP`` and an
error leave them open.

These write to a file and read from it:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``PRINT #1,items``
     - Writes the items as ``PRINT`` shows them.
   * - ``PRINT #1,USING "##.##";items``
     - Writes the items as ``PRINT USING`` shows them.
   * - ``WRITE #1,items``
     - Writes the items with commas between them and quotation marks
       around the strings.
   * - ``INPUT #1,variables``
     - Reads items, as ``INPUT`` reads a reply.
   * - ``LINE INPUT #1,A$``
     - Reads a whole line.
   * - ``INPUT$(N,1)``
     - Reads N characters, line ends included.
   * - ``EOF(1)``
     - -1 when there is nothing more to read, else 0.
   * - ``LOF(1)``
     - The length of the file in bytes.
   * - ``LOC(1)``
     - The position in the file: how many bytes come before the next one
       read or written.

A device reads the same way as a file. This prints the bytes that a MIDI
keyboard sends as keys are played:

.. code-block:: text

   10 OPEN "MIDI0:" FOR INPUT AS #1
   20 PRINT ASC(INPUT$(1,1));
   30 GOTO 20
   RUN
    144  56  109  144  55  61  144  57  66  128  56  109  128  55  61

``INPUT$`` waits for each byte, so the program waits for the keyboard. Press
Ctrl-C to stop it.

In a file, ``TAB`` counts columns as it does on the screen, from 0 in dialect 4
and from 1 in dialect 5.


Database Files
==============

A database file is a file of records, all the same length. A program can
read or write any record by its number, without reading the ones before it.
GW-BASIC calls these random files.

This keeps 10 high scores in the 10 records of a database file:

.. code-block:: text

   10 OPEN "SCORES.DAT" FOR RANDOM AS #1 LEN=14
   20 FIELD 1,10 AS NM$,4 AS SC$
   30 NN$="Ann":NS=500:GOSUB 200
   40 NN$="Bob":NS=900:GOSUB 200
   50 NN$="Cy":NS=700:GOSUB 200
   60 FOR P=1 TO 10:GET 1,P:IF CVS(SC$) THEN PRINT P;NM$;CVS(SC$)
   70 NEXT P:CLOSE 1:END
   200 REM Add score NS by name NN$
   210 GET 1,10:IF CVS(SC$)>=NS THEN RETURN
   220 FOR I=10 TO 2 STEP -1
   230   GET 1,I-1:IF CVS(SC$)>=NS THEN 250
   240   PUT 1,I:NEXT I
   250 LSET NM$=NN$:LSET SC$=MKS$(NS):PUT 1,I:RETURN
   RUN
    1 Bob        900
    2 Cy         700
    3 Ann        500

Line 10 opens the file with records of 14 bytes, and line 20 splits each
record into two fields: 10 bytes of name in ``NM$`` and 4 bytes of score in
``SC$``. A field is always a string, so a number goes into one through a
function that turns it into a string, here ``MKS$``, and comes back out
through ``CVS``. Lines 30 to 50 add three scores, and line 60 prints the
table.

The subroutine at line 200 adds a score. It starts at position 10 and works up,
moving each lower score down a position, until it finds one at least as high.
``GET`` and ``PUT`` use the same fields, so a ``GET`` followed by a ``PUT`` to
the next number moves a record. ``LSET`` puts the new name and score into the
fields, and the last ``PUT`` writes them. A record that was never written
reads as zeros, so a new file needs no setting up, and line 60 skips the
empty positions.

Records and Fields
------------------

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``OPEN "NAME" FOR RANDOM AS #1 LEN=14``
     - Opens a database file as file 1, with records of 14 bytes. A record
       is 1 to 255 bytes, or 128 when ``LEN`` is left out.
   * - ``FIELD 1,10 AS NM$,4 AS SC$``
     - Splits each record into fields, with a string variable for each.
   * - ``LSET NM$=A$``
     - Puts ``A$`` into the field at the left, with spaces after it. A
       longer string is cut to fit.
   * - ``RSET NM$=A$``
     - The same, at the right.
   * - ``PUT 1,N``
     - Writes the fields as record N.
   * - ``PUT 1``
     - Writes the next record.
   * - ``GET 1,N``
     - Reads record N into the fields.
   * - ``GET 1``
     - Reads the next record.
   * - ``LOF(1)``
     - The length of the file in bytes. Divide it by the length of a record
       to get the number of records.
   * - ``LOC(1)``
     - The number of the record last read or written.
   * - ``EOF(1)``
     - -1 after a ``GET`` of a record that isn't all in the file.

Change a field only with ``LSET`` or ``RSET``. ``NM$="Bob"`` or ``INPUT NM$``
makes ``NM$`` an ordinary variable again, no longer part of the record. To
ask for a name, ``INPUT`` it into another variable, then ``LSET`` the field.

Numbers in Records
------------------

A field holds a string, so a number goes into a record through these
functions:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Function
     - What it gives
   * - ``MKI$(N)``
     - An integer as a 2-byte string.
   * - ``MKS$(N)``
     - A single as a 4-byte string.
   * - ``MKD$(N)``
     - A double as an 8-byte string.
   * - ``CVI(A$)``
     - The integer back from a 2-byte string.
   * - ``CVS(A$)``
     - The single back from a 4-byte string.
   * - ``CVD(A$)``
     - The double back from an 8-byte string.

``MKI$`` makes a fraction whole as ``CINT`` does, which is different in each
dialect, as `Converting Between Types`_ shows.


Programs That Run Programs
==========================

A program can run another program from a file. ``RUN`` starts it fresh, and
``CHAIN`` passes it variables:

.. list-table::
   :widths: 45 55
   :header-rows: 1

   * - Statement
     - What it does
   * - ``RUN "GAME.BAS"``
     - Runs the program in the file. Its variables start empty, and open
       files are closed.
   * - ``RUN "GAME.BAS",R``
     - The same, but open files stay open.
   * - ``LOAD "GAME.BAS",R``
     - The same as ``RUN "GAME.BAS",R``.
   * - ``COMMON N$,G,I$()``
     - Names the variables that ``CHAIN`` passes. An array needs ``()``
       after its name.
   * - ``CHAIN "PART2.BAS"``
     - Runs the program in the file, and passes it the variables that
       ``COMMON`` names. Open files stay open.
   * - ``CHAIN "PART2.BAS",100``
     - The same, starting at line 100.
   * - ``CHAIN "PART2.BAS",,ALL``
     - Passes every variable.
   * - ``CHAIN "PART2.BAS",100,ALL``
     - Starts at line 100 and passes every variable.
   * - ``CHAIN MERGE "MORE.BAS",1000``
     - Adds the file's lines to the program instead of replacing it, then
       goes on at line 1000.
   * - ``CHAIN MERGE "MORE.BAS",1000,ALL``
     - The same, passing every variable.
   * - ``CHAIN MERGE "MORE.BAS",1000,DELETE 1000-1990``
     - Deletes lines 1000 to 1990 first.

A menu can run each program, and each program runs the menu again when it's
done:

.. code-block:: text

   10 PRINT "1 Times table  2 Countdown  3 Quit"
   20 INPUT "Choice";C
   30 IF C=1 THEN RUN "TIMES.BAS"
   40 IF C=2 THEN RUN "COUNT.BAS"
   50 IF C=3 THEN END
   60 GOTO 20

``TIMES.BAS`` ends with ``RUN "MENU.BAS"``, and so does ``COUNT.BAS``.

A program too big for memory can be split into parts that ``CHAIN`` to each
other. This game passes the player's name, gold, and things found between a
cave and a castle:

.. code-block:: text

   PART1.BAS
   10 COMMON N$,G,I$()
   20 DIM I$(3)
   30 INPUT "Your name";N$
   100 PRINT "You are in the cave, ";N$;". You have";G;"gold."
   110 IF I$(1)="" THEN I$(1)="lamp":PRINT "You find a lamp."
   120 G=G+10:PRINT "You find 10 gold."
   130 INPUT "Go to the castle (Y/N)";A$
   140 IF A$="Y" OR A$="y" THEN CHAIN "PART2.BAS"
   150 PRINT "Goodbye, ";N$;". You end with";G;"gold."

   PART2.BAS
   10 COMMON N$,G,I$()
   20 PRINT "You are in the castle, ";N$;". You have";G;"gold."
   30 IF I$(2)="" THEN I$(2)="key":PRINT "You find a key."
   40 G=G-5:PRINT "The guard takes 5 gold."
   50 CHAIN "PART1.BAS",100

The ``COMMON`` goes in each program that chains, and only the variables it
names go across. ``PART2.BAS`` goes back to line 100, past the ``DIM``,
because an array that came across already exists: a second ``DIM`` of it is
``Duplicate Definition``.

After a ``CHAIN``, the ``DEF FN`` lines have to run again, ``READ`` starts from
the first ``DATA``, and ``ON ERROR`` is off. Without ``MERGE``, ``DEFINT`` has
to be given again too. ``CHAIN`` works only between programs in the same
dialect.


Memory
======

These are advanced statements and functions that read and change memory
directly.

PEEK, POKE, and DEF SEG
-----------------------

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``PEEK(A)``
     - Gives the byte at address A, 0 to 255.
   * - ``POKE A,B``
     - Puts byte B at address A.
   * - ``WAIT A,B``
     - Waits until the byte at address A has one of the bits of B set.
       Ctrl-C stops the wait.
   * - ``WAIT A,B,C``
     - The same, with the byte first changed by ``XOR C``.
   * - ``DEF SEG``
     - Makes ``PEEK``, ``POKE``, ``WAIT``, ``BLOAD``, and ``BSAVE`` use the
       64 KB of extended RAM (XRAM). This is how a program starts.
   * - ``DEF SEG=0``
     - Makes them use the 64 KB of the 6502 instead.

An address is 0 to 65535. A program can use XRAM from 0 to &H95FF, which is
also where a graphics mode keeps its picture. ``SCREEN`` with a mode clears
all of it, as :doc:`basic-g` shows. XRAM from &H9600 up is reserved for
BASIC. This keeps ten squares in XRAM and reads them back:

.. code-block:: text

   10 FOR I=0 TO 9:POKE I,I*I:NEXT I
   20 FOR I=0 TO 9:PRINT PEEK(I);:NEXT I
   RUN
    0  1  4  9  16  25  36  49  64  81

With ``DEF SEG=0``, ``PEEK`` and ``POKE`` reach the VIA chip, at &HFFD0 to
&HFFDF, as the :ref:`memory map <sdk-memory-map>` shows. The VIA is yours to
play with. How BASIC uses the rest of the 6502's memory, the RIA included, is
deliberately not documented, so a ``POKE`` there will almost certainly have
side effects you don't want.

BLOAD and BSAVE
---------------

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``BSAVE "SQUARES.BIN",0,10``
     - Saves 10 bytes, from address 0 on, in a file.
   * - ``BLOAD "SQUARES.BIN",0,10``
     - Loads 10 bytes of the file to address 0 on.

How Much Is Left
----------------

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Function
     - What it gives
   * - ``FRE(0)``
     - The bytes free for the program, its variables, and its strings.
   * - ``FRE("")``
     - The same, after the strings are packed together.


Porting Programs
================

Programs written for a particular home computer are often full of ``POKE``
statements and machine code for its hardware, and they can be hard to port. Others, such as
the ones in David Ahl's books and Creative Computing, use no particular
hardware, and they often run here with no changes at all. Most are somewhere
in between. `What to Change`_ lists the common things that many BASICs had,
each in its own way. Anything beyond that is yours to work out.

Picking the Dialect
-------------------

Dialect 5 is the BASIC of GW-BASIC, and dialect 4 is for the BASICs that came
before it.

A listing with no spaces between its words, as in ``FORI=1TO10``, needs
dialect 4. A listing with long names, such as ``TOTAL`` or ``PLAYER1``, needs
dialect 5: in dialect 4 only the first two letters count, and a name with a
word like ``TO`` in it is a ``Syntax error``. A listing with lowercase letters
in its strings needs dialect 5.

In dialect 4, a key read with ``INKEY$`` or ``INPUT$`` keeps its case. To check
for a lowercase key, use ``CHR$``, as `Reading Keys in a Game`_ shows.

What to Change
--------------

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - In the listing
     - Write here
   * - ``A[2]``, an array subscript in brackets
     - ``A(2)``
   * - ``HOME``, ``PRINT CHR$(147)``
     - ``CLS``
   * - ``HTAB C``
     - ``LOCATE ,C``
   * - ``VTAB R``
     - ``LOCATE R``
   * - ``INVERSE``, ``FLASH``
     - An escape sequence, as `Escape Sequences`_ shows.
   * - ``NORMAL``
     - ``COLOR``
   * - ``GET A$`` that waits for a key (Apple)
     - ``A$=INPUT$(1)``
   * - ``GET A$`` that doesn't wait (Commodore)
     - ``A$=INKEY$``
   * - ``PEEK(-16384)`` and ``POKE -16368,0`` (Apple keyboard)
     - ``A$=INKEY$``
   * - ``TI$``
     - ``TIME$``
   * - ``TI``
     - ``TIMER(.01)``, which counts hundredths of a second, not sixtieths.
   * - ``RND(-TI)``, ``RANDOMIZE``
     - Leave them out. The numbers are different every run.
   * - ``ONERR GOTO`` (Apple)
     - ``ON ERROR GOTO``
   * - ``OPEN 1,8,2,"FILE"`` (Commodore)
     - ``OPEN "FILE" FOR INPUT AS #1``
   * - ``CLEAR 500``
     - ``CLEAR``
   * - ``LPRINT``, ``LLIST``
     - ``PRINT``, ``LIST``
   * - ``STRING$(255,"*")``
     - ``STRING$(254,"*")``, the longest a string can be.
   * - ``BEEP``
     - ``PRINT CHR$(7);``
   * - ``SOUND``, ``PLAY``, ``PSET``, ``LINE``, ``CIRCLE``, ``DRAW``,
       ``SCREEN``
     - See Porting Graphics and Porting Music on the :doc:`basic-g` page.
   * - ``SYSTEM``, ``BYE``, ``WIDTH``, ``KEY OFF``
     - Leave them out.
   * - ``USR``, ``CALL``, ``SYS``, ``VARPTR``, ``INP``, ``OUT``
     - These run machine code or reach hardware of another computer. Leave
       them out.


Booting to BASIC
================

BASIC comes as ``basic.rp6502``, a ROM that loads like any other on every
machine. On an RP6502-PICO, BASIC needs a USB drive, as `The Swap File`_
explains.

To start BASIC in a dialect, or with a program running, add these after its
name:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Argument
     - What it does
   * - ``-d4``
     - Starts in dialect 4.
   * - ``-d5``
     - Starts in dialect 5, as BASIC does without an argument.
   * - ``GAME.BAS``
     - Loads the program and runs it.

Power On and Go
---------------

An RP6502-PICO can start BASIC as soon as it's turned on. Type these at the
monitor:

.. code-block:: text

   INSTALL basic.rp6502
   SET BOOT BASIC

``INSTALL`` copies BASIC into the RIA's flash, and ``SET BOOT`` makes it start
at power-on. Add an argument to ``SET BOOT`` to start in dialect 4, or to run a
program:

.. code-block:: text

   SET BOOT BASIC -d4
   SET BOOT BASIC MENU.BAS

Starting the Emulator
---------------------

To start BASIC in the emulator, give it BASIC's ROM, then ``--`` and BASIC's
argument:

.. code-block:: text

   rp6502-emu basic.rp6502 -- -d4
   rp6502-emu basic.rp6502 -- GAME.BAS

BASIC finds ``GAME.BAS`` in the directory you start the emulator from.

Making a ROM of Your Program
----------------------------

The SDK can put your program and BASIC together in one ROM. Share that one
file, and anyone can run your program like any other ROM, without getting
BASIC first. :ref:`sdk-basic` shows how.


Error Messages
==============

``ERR`` gives the number of an error, as `Handling Errors`_ shows. Dialect 4
prints the message in capitals, between ``?`` and ``ERROR``, as in
``?OVERFLOW ERROR`` for ``Overflow``.

.. list-table::
   :widths: 8 30 62
   :header-rows: 1

   * - Number
     - Message
     - What it usually means
   * - 1
     - ``NEXT without FOR``
     - A ``NEXT`` with no loop for it.
   * - 2
     - ``Syntax error``
     - A line BASIC can't read, such as a misspelled word.
   * - 3
     - ``RETURN without GOSUB``
     - A ``RETURN`` with no ``GOSUB`` to go back to.
   * - 4
     - ``Out of DATA``
     - A ``READ`` past the last ``DATA`` item.
   * - 5
     - ``Illegal function call``
     - A number a statement or function can't take, such as ``SQR(-1)``.
   * - 6
     - ``Overflow``
     - A number too big for its type.
   * - 7
     - ``Out of memory``
     - The program and its variables don't fit, or subroutines are nested too
       deep.
   * - 8
     - ``Undefined line number``
     - A ``GOTO``, ``GOSUB``, or other statement names a line that isn't there.
   * - 9
     - ``Subscript out of range``
     - An array element past the size of the array.
   * - 10
     - ``Duplicate Definition``
     - A ``DIM`` of an array that already exists.
   * - 11
     - ``Division by zero``
     - A division by 0.
   * - 12
     - ``Illegal direct``
     - A statement typed at the prompt that works only in a program, such as
       ``DEF FN``.
   * - 13
     - ``Type mismatch``
     - A string where a number belongs, or a number where a string belongs.
   * - 14
     - ``Out of string space``
     - No room is left for strings.
   * - 15
     - ``String too long``
     - A string longer than 254 characters.
   * - 16
     - ``String formula too complex``
     - A string formula with too many parts in parentheses.
   * - 17
     - ``Can't continue``
     - A ``CONT`` when the program can't go on, as after it was changed.
   * - 18
     - ``Undefined user function``
     - An ``FN`` used before its ``DEF FN`` ran.
   * - 19
     - ``No RESUME``
     - An error handler ran past the end of the program.
   * - 20
     - ``RESUME without error``
     - A ``RESUME`` outside an error handler.
   * - 21
     - ``Unprintable error``
     - An ``ERROR`` with a number that has no message.
   * - 22
     - ``Missing operand``
     - Something missing after an operator or a word, as in ``A=2+``.
   * - 23
     - ``Line buffer overflow``
     - A line too long to type or to load.
   * - 26
     - ``FOR Without NEXT``
     - In dialect 5, a ``FOR`` with no ``NEXT`` below it.
   * - 29
     - ``WHILE without WEND``
     - A ``WHILE`` with no ``WEND`` below it.
   * - 30
     - ``WEND without WHILE``
     - A ``WEND`` with no ``WHILE`` for it.
   * - 50
     - ``FIELD overflow``
     - A ``FIELD`` longer than the record, or reading or writing past the end
       of a record.
   * - 52
     - ``Bad file number``
     - A file number that isn't open, or isn't 1 to 15.
   * - 53
     - ``File not found``
     - A file or directory that isn't there.
   * - 54
     - ``Bad file mode``
     - A statement that doesn't suit how the file was opened, such as ``GET``
       on a file opened for input.
   * - 55
     - ``File already open``
     - A file number already in use, or a file that is open and can't be used
       that way.
   * - 57
     - ``Device I/O Error``
     - The drive or the device failed.
   * - 58
     - ``File already exists``
     - A name that is already taken, or an ``RMDIR`` of a directory that isn't
       empty.
   * - 61
     - ``Disk full``
     - No room is left on the drive.
   * - 62
     - ``Input past end``
     - A read past the end of a file.
   * - 63
     - ``Bad record number``
     - A record number below 1.
   * - 64
     - ``Bad file name``
     - A name that a drive doesn't allow.
   * - 66
     - ``Direct statement in file``
     - A file being loaded has a line without a line number.
   * - 67
     - ``Too many files``
     - Too many files are open at once.
   * - 68
     - ``Device Unavailable``
     - A drive that isn't there.
   * - 75
     - ``Path/File Access Error``
     - The drive refused, as when writing where a program may not.
   * - 76
     - ``Path not found``
     - An ``RMDIR`` of a file.

These messages have no number:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Message
     - What it means
   * - ``Break``
     - Ctrl-C or ``STOP`` stopped the program. ``CONT`` goes on.
   * - ``?Redo from start``
     - A reply to ``INPUT`` didn't fit, and BASIC asks again.
   * - ``Unable to load dialect``
     - The dialect a file or ``NEW DIALECT`` asked for can't be loaded.


Index of Keywords
=================

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Keyword
     - Section
   * - ``ABS``
     - `Math Functions`_
   * - ``AND``
     - `Logic`_, `Working With Bits`_
   * - ``ASC``
     - `String Functions`_
   * - ``ATN``
     - `Math Functions`_
   * - ``AUTO``
     - `Numbering Lines`_
   * - ``BLOAD``
     - `BLOAD and BSAVE`_
   * - ``BSAVE``
     - `BLOAD and BSAVE`_
   * - ``CDBL``
     - `Converting Between Types`_
   * - ``CHAIN``
     - `Programs That Run Programs`_
   * - ``CHAIN MERGE``
     - `Programs That Run Programs`_
   * - ``CHDIR``
     - `Files and Directories`_
   * - ``CHR$``
     - `String Functions`_
   * - ``CINT``
     - `Converting Between Types`_
   * - ``CLEAR``
     - `Clearing and Tracing`_
   * - ``CLOSE``
     - `Saving Scores and Other Data`_
   * - ``CLS``
     - `Clearing the Screen, Colors, and the Cursor`_
   * - ``COLOR``
     - `Clearing the Screen, Colors, and the Cursor`_
   * - ``COMMON``
     - `Programs That Run Programs`_
   * - ``CONT``
     - `Stopping a Program`_
   * - ``COS``
     - `Math Functions`_
   * - ``CSNG``
     - `Converting Between Types`_
   * - ``CSRLIN``
     - `Clearing the Screen, Colors, and the Cursor`_
   * - ``CVD``
     - `Numbers in Records`_
   * - ``CVI``
     - `Numbers in Records`_
   * - ``CVS``
     - `Numbers in Records`_
   * - ``DATA``
     - `Lists of Data in the Program`_
   * - ``DATE$``
     - `Date and Time`_
   * - ``DEF FN``
     - `Your Own Functions`_
   * - ``DEF SEG``
     - `PEEK, POKE, and DEF SEG`_
   * - ``DEFDBL``
     - `Variables`_
   * - ``DEFINT``
     - `Variables`_
   * - ``DEFSNG``
     - `Variables`_
   * - ``DEFSTR``
     - `Variables`_
   * - ``DELETE``
     - `Numbering Lines`_
   * - ``DIM``
     - `Arrays`_
   * - ``ELSE``
     - `IF, THEN, and ELSE`_
   * - ``END``
     - `Stopping a Program`_
   * - ``EOF``
     - `Saving Scores and Other Data`_, `Records and Fields`_
   * - ``EQV``
     - `Logic`_
   * - ``ERASE``
     - `Arrays`_
   * - ``ERL``
     - `Handling Errors`_
   * - ``ERR``
     - `Handling Errors`_
   * - ``ERROR``
     - `Handling Errors`_
   * - ``EXP``
     - `Math Functions`_
   * - ``FIELD``
     - `Records and Fields`_
   * - ``FILES``
     - `Files and Directories`_
   * - ``FIX``
     - `Math Functions`_
   * - ``FOR``
     - `FOR and NEXT`_
   * - ``FRE``
     - `How Much Is Left`_
   * - ``GET``
     - `Records and Fields`_
   * - ``GOSUB``
     - `GOSUB and RETURN`_
   * - ``GOTO``
     - `GOTO`_
   * - ``HEX$``
     - `Converting Between Types`_, `String Functions`_
   * - ``IF``
     - `IF, THEN, and ELSE`_
   * - ``IMP``
     - `Logic`_
   * - ``INKEY$``
     - `Reading Keys in a Game`_
   * - ``INPUT``
     - `Asking the User`_
   * - ``INPUT #``
     - `Saving Scores and Other Data`_
   * - ``INPUT$``
     - `Reading Keys in a Game`_, `Saving Scores and Other Data`_
   * - ``INSTR``
     - `String Functions`_
   * - ``INT``
     - `Math Functions`_
   * - ``KILL``
     - `Files and Directories`_
   * - ``LEFT$``
     - `String Functions`_
   * - ``LEN``
     - `String Functions`_
   * - ``LET``
     - `Statements, Remarks, and Spaces`_
   * - ``LINE INPUT``
     - `Asking the User`_
   * - ``LINE INPUT #``
     - `Saving Scores and Other Data`_
   * - ``LIST``
     - `Listing`_
   * - ``LOAD``
     - `Saving and Loading`_
   * - ``LOC``
     - `Saving Scores and Other Data`_, `Records and Fields`_
   * - ``LOCATE``
     - `Clearing the Screen, Colors, and the Cursor`_
   * - ``LOF``
     - `Saving Scores and Other Data`_, `Records and Fields`_
   * - ``LOG``
     - `Math Functions`_
   * - ``LSET``
     - `Records and Fields`_
   * - ``MERGE``
     - `Saving and Loading`_
   * - ``MID$``
     - `String Functions`_
   * - ``MKD$``
     - `Numbers in Records`_
   * - ``MKDIR``
     - `Files and Directories`_
   * - ``MKI$``
     - `Numbers in Records`_
   * - ``MKS$``
     - `Numbers in Records`_
   * - ``MOD``
     - `Arithmetic`_
   * - ``NAME``
     - `Files and Directories`_
   * - ``NEW``
     - `Clearing and Tracing`_
   * - ``NEXT``
     - `FOR and NEXT`_
   * - ``NOT``
     - `Logic`_, `Working With Bits`_
   * - ``OCT$``
     - `Converting Between Types`_, `String Functions`_
   * - ``ON ERROR GOTO``
     - `Handling Errors`_
   * - ``ON GOSUB``
     - `ON GOTO and ON GOSUB`_
   * - ``ON GOTO``
     - `ON GOTO and ON GOSUB`_
   * - ``ON TIMER``
     - `Doing Something Every Few Seconds`_
   * - ``OPEN``
     - `Saving Scores and Other Data`_, `Records and Fields`_
   * - ``OPTION BASE``
     - `Arrays`_
   * - ``OR``
     - `Logic`_, `Working With Bits`_
   * - ``PEEK``
     - `PEEK, POKE, and DEF SEG`_
   * - ``POKE``
     - `PEEK, POKE, and DEF SEG`_
   * - ``POS``
     - `Printing in Columns`_, `Clearing the Screen, Colors, and the Cursor`_
   * - ``PRINT``
     - `PRINT`_
   * - ``PRINT #``
     - `Saving Scores and Other Data`_
   * - ``PRINT USING``
     - `PRINT USING`_
   * - ``PUT``
     - `Records and Fields`_
   * - ``RANDOMIZE``
     - `Random Numbers`_
   * - ``READ``
     - `Lists of Data in the Program`_
   * - ``REM``
     - `Statements, Remarks, and Spaces`_
   * - ``RENUM``
     - `Numbering Lines`_
   * - ``RESET``
     - `Saving Scores and Other Data`_
   * - ``RESTORE``
     - `Lists of Data in the Program`_
   * - ``RESUME``
     - `Handling Errors`_
   * - ``RETURN``
     - `GOSUB and RETURN`_
   * - ``RIGHT$``
     - `String Functions`_
   * - ``RMDIR``
     - `Files and Directories`_
   * - ``RND``
     - `Random Numbers`_
   * - ``RSET``
     - `Records and Fields`_
   * - ``RUN``
     - `Entering and Running`_, `Programs That Run Programs`_
   * - ``SAVE``
     - `Saving and Loading`_
   * - ``SGN``
     - `Math Functions`_
   * - ``SIN``
     - `Math Functions`_
   * - ``SPACE$``
     - `String Functions`_
   * - ``SPC``
     - `Printing in Columns`_
   * - ``SQR``
     - `Math Functions`_
   * - ``STOP``
     - `Stopping a Program`_
   * - ``STR$``
     - `Converting Between Types`_, `String Functions`_
   * - ``STRING$``
     - `String Functions`_
   * - ``SWAP``
     - `SWAP`_
   * - ``TAB``
     - `Printing in Columns`_
   * - ``TAN``
     - `Math Functions`_
   * - ``THEN``
     - `IF, THEN, and ELSE`_
   * - ``TIME$``
     - `Date and Time`_
   * - ``TIMER``
     - `Timing a Program`_
   * - ``TIMER OFF``
     - `Doing Something Every Few Seconds`_
   * - ``TIMER ON``
     - `Doing Something Every Few Seconds`_
   * - ``TIMER STOP``
     - `Doing Something Every Few Seconds`_
   * - ``TROFF``
     - `Clearing and Tracing`_
   * - ``TRON``
     - `Clearing and Tracing`_
   * - ``VAL``
     - `Converting Between Types`_, `String Functions`_
   * - ``WAIT``
     - `PEEK, POKE, and DEF SEG`_
   * - ``WEND``
     - `WHILE and WEND`_
   * - ``WHILE``
     - `WHILE and WEND`_
   * - ``WRITE``
     - `WRITE`_
   * - ``WRITE #``
     - `Saving Scores and Other Data`_
   * - ``XOR``
     - `Logic`_, `Working With Bits`_
