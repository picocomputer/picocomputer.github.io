============================
BASIC
============================

.. raw:: html

   <div class="showcase">
     <iframe id="basic-player" src="_static/basic/index.html"
             title="Picocomputer BASIC"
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
goes into your program. Type it without a number, and BASIC does it right away.
This is called direct mode:

.. code-block:: text

   PRINT 2+2
    4

What you enter in direct mode is kept in the command history. Press Up to bring
it back, change it if you like, and press Enter to run it again. Numbered lines
aren't kept there. `Changing a Line`_ shows how to bring those back.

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

The variables still have their values. ``PRINT`` a few in direct mode to see
what your program was up to, and then type ``CONT`` to go on from where it
stopped.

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


Colors and Palettes
===================

The terminal prints text from a palette of 256 colors, and a graphics mode
draws a picture from a palette of 2, 4, or 16 colors. `Printing`_ and
`Graphics`_ explain how to print and draw in those colors.

A palette is a list of colors, numbered from 0. A palette entry is a place in
that list, and its number is the palette index. You pick a color by its
palette index. A program can change a palette entry to any of 32,768 possible
colors, and everything already on the screen with that palette index changes
color too.

The text and the picture have their own palettes and their own current colors.
The current color is the palette index that the next text is printed in, or
that the next shape is drawn in.

.. list-table::
   :widths: 40 30 30
   :header-rows: 1

   * - To
     - Text
     - Picture
   * - Pick the current color
     - ``PRINT COLOR(1)``
     - ``COLOR 1``
   * - Change a palette entry
     - ``PRINT PALETTE(1,C)``
     - ``PALETTE 1,C``

The first number is a palette index. C is a color, which `Making a Color`_
explains.

The Built-In Colors
-------------------

The palettes start with built-in colors, which the VGA page shows in a chart
under :ref:`Colors and Palettes <vga-colors>`:

- Colors 0 to 7 are black, red, green, yellow, blue, magenta, cyan, and white.
- Colors 8 to 15 are the same eight colors, brighter.
- Colors 16 to 231 are a color cube, with six levels each of red, green, and
  blue.
- Colors 232 to 255 are grays, from dark to light.

A 16-color graphics mode starts with colors 0 to 15 in its palette, and a
4-color mode with colors 0 to 3. A 2-color mode starts with black and white.

Making a Color
--------------

``PALETTE N,C`` and ``PRINT PALETTE(N,C)`` change palette entry N to the
color C. A color is made from red, green, and blue, each 0 to 31. Put this
function in your program to make colors:

.. code-block:: text

   10 DEF FNRGB(R,G,B)=32+R+64*G+2048*B

``FNRGB(31,0,0)`` is bright red, and ``FNRGB(31,31,31)`` is bright white.

The 32 in the function is the alpha bit, which makes the color solid. Without
it, as in ``FNRGB(31,0,0)-32``, the color is see-through, and shows what is
behind it. That is useful for text over a picture, which `Text With the
Picture`_ explains.

Coloring Text
-------------

``COLOR(N)`` in a ``PRINT`` picks the color of the text after it, and
``COLOR()`` goes back to normal text. This prints in bright blue:

.. code-block:: text

   PRINT COLOR(12);"HELLO WORLD";COLOR()

Put these functions in your program to pick colors from the color cube and
the grays. ``FNCUBE`` takes red, green, and blue, each 0 to 5. ``FNGRAY``
takes 0 to 23, from dark to light. Both give a palette index. Line 30 prints
in orange, and line 40 in gray:

.. code-block:: text

   10 DEF FNCUBE(R,G,B)=16+36*R+6*G+B
   20 DEF FNGRAY(K)=232+K
   30 PRINT COLOR(FNCUBE(5,2,0));"HELLO WORLD"
   40 PRINT COLOR(FNGRAY(12));"HELLO WORLD";COLOR()

The functions pick from the built-in colors. If a program changes those
palette entries with ``PRINT PALETTE(N,C)``, they pick its colors instead.

`Clearing the Screen, Text Colors, and the Cursor`_ explains ``PRINT
COLOR(N)`` and ``PRINT PALETTE(N,C)`` in full.

Coloring a Picture
------------------

This changes palette entry 1 to orange, makes it the current color, and draws
a circle:

.. code-block:: text

   10 DEF FNRGB(R,G,B)=32+R+64*G+2048*B
   20 SCREEN 2
   30 PALETTE 1,FNRGB(31,16,0)
   40 COLOR 1
   50 CIRCLE (160,120),50

`Drawing Colors`_ explains ``COLOR`` and ``PALETTE`` in full.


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

In a ``PRINT USING``, ``COLOR(N)`` goes before ``USING``, as in ``PRINT
COLOR(10);USING "###.##";X``. It can't go after ``USING``.

WRITE
-----

``WRITE`` prints its items with commas between them and quotation marks around
the strings, and no extra spaces:

.. code-block:: text

   WRITE "APPLE",1.25,-3
   "APPLE",1.25,-3

That's the form ``INPUT #`` reads back, so ``WRITE #`` is the way to save data
in a file. `Files`_ shows how.

Clearing the Screen, Text Colors, and the Cursor
------------------------------------------------

These handle the screen:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement or function
     - What it does
   * - ``CLS``
     - Clears the screen in the background color and puts the cursor at
       the top left.
   * - ``PRINT COLOR(F,B);``
     - Prints in color F on a background of color B, both 0 to 255. Leave
       either out to keep it as it is, as in ``PRINT COLOR(,4);``.
       ``PRINT COLOR();`` goes back to normal text, and turns off bright
       text and underlining too.
   * - ``PRINT PALETTE(N,C);``
     - Changes what color N looks like, 0 to 255, to the color C. ``PRINT
       PALETTE();`` puts all 256 back to normal.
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

   10 PRINT COLOR(15,4);:CLS
   20 LOCATE 10,30:PRINT "HELLO"

That clears the screen to blue, and prints HELLO in bright white.

``COLOR(F,B)`` and ``PALETTE(N,C)`` go in a ``PRINT``, between the things to
print, and color the text after them:

.. code-block:: text

   10 PRINT COLOR(9);"ERROR: ";COLOR();"DISK FULL"

That prints ``ERROR:`` in bright red and ``DISK FULL`` in the normal color.
The ``(`` comes right after the word, with no space.

Normal text is color 7 on a background of color 0. `Colors and Palettes`_
lists the colors, and shows how to make the color C for ``PALETTE(N,C)``.

``NEW``, ``LOAD``, and ``SCREEN`` with no number put the text back in its
normal colors, as ``PRINT COLOR();PALETTE();`` does.

The cursor shapes are 0 the normal cursor, 1 and 2 a block, 3 and 4 an
underline, and 5 and 6 a bar, blinking or steady.

Escape Sequences
----------------

The terminal can do much more, such as underlining and drawing boxes, through
escape sequences. These are short strings that start with ``CHR$(27)``, and
:doc:`term` lists them all. Print them along with your text.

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
``KEYBOARD``, under `Keyboard`_, tells which keys are held down.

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


Graphics
========

A graphics mode turns the screen into a picture made of pixels, the small
dots that your program colors in. ``PSET`` colors one pixel, ``LINE`` and
``CIRCLE`` draw shapes, and ``PAINT`` fills them in.

Graphics Modes
--------------

``SCREEN`` turns on a graphics mode, and ``SCREEN`` alone goes back to the
text screen. This draws a circle in the middle of the screen:

.. code-block:: text

   10 SCREEN 2
   20 CIRCLE (160,120),50

The picture stays when your program stops, and ``Ok`` shows over it. You can
keep drawing in direct mode, or change your program and ``RUN`` it again. What
the program printed shows too, even when its mode has no text.

``RUN`` keeps the picture, so start your program with ``CLS`` if you want a
clean one. ``NEW`` and ``LOAD`` go back to the text screen. If you ever can't
read what's on the screen, type ``SCREEN``.

The mode sets the size of the picture, in pixels, and how many colors it can
show:

.. list-table::
   :widths: 10 20 15 15 40
   :header-rows: 1

   * - Mode
     - Size
     - Colors
     - Pages
     - Text below the picture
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
When the picture is shorter than the screen, a few rows of text fit below it,
and the last column says how many. `Text With the Picture`_ shows how to put
your text there.

``SCREEN`` takes four numbers:

.. code-block:: text

   SCREEN mode,text,apage,vpage

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Number
     - What it sets
   * - mode
     - The graphics mode, 1 to 12.
   * - text
     - Where the text goes: 0 for no text, 1 for over the picture, or 2 for
       the rows below it.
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
     - Turns on mode 2, with no text while your program runs, drawing on
       page 0 and showing it.
   * - ``SCREEN 8,2``
     - Turns on mode 8, with 7 rows of text below the picture.
   * - ``SCREEN 5,,1,0``
     - Turns on mode 5, drawing on page 1 while page 0 shows.
   * - ``SCREEN ,,0,1``
     - Keeps the mode, and draws on page 0 while page 1 shows.
   * - ``SCREEN ,,1``
     - Keeps the mode, and draws on page 1 and shows it.
   * - ``SCREEN ,1``
     - Keeps the mode and the pages, and puts the text over the picture.
   * - ``SCREEN 0`` or ``SCREEN``
     - Goes back to the text screen, cleared, in its normal colors.

A new mode clears the text and every page, and resets the drawing colors, the
palette, and the other graphics settings. When the mode is left out, or is the
mode that is already on, ``SCREEN`` only changes where the text goes and which
pages are used.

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

Drawing Colors
--------------

A pixel holds a palette index, the number of a color in the palette of the
mode: 0 and 1 in a mode with 2 colors, 0 to 3 with 4 colors, or 0 to 15 with
16 colors. `Colors and Palettes`_ explains palettes, and ``FNRGB``, which
makes a color.

``COLOR`` sets the palette index that you draw in, and the background.
``PALETTE`` sets the color that a palette index shows:

.. code-block:: text

   COLOR foreground,background
   PALETTE index,color

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``COLOR 2``
     - Makes palette index 2 the drawing color.
   * - ``COLOR ,1``
     - Makes palette index 1 the background, for ``CLS`` and ``PRESET``.
   * - ``COLOR``
     - Goes back to the highest palette index, on a background of 0.
   * - ``PALETTE 0,FNRGB(0,0,31)``
     - Makes palette index 0 show bright blue.
   * - ``PALETTE``
     - Puts the palette back to the colors that the mode starts with.

A new mode draws in the highest palette index, on a background of 0.

This draws a disc once, and then makes it flash red and blue by changing the
color of palette index 1:

.. code-block:: text

   10 DEF FNRGB(R,G,B)=32+R+64*G+2048*B
   20 SCREEN 2
   30 CIRCLE (160,120),50,1:PAINT (160,120),1
   40 PALETTE 1,FNRGB(31,0,0):GOSUB 100
   50 PALETTE 1,FNRGB(0,0,31):GOSUB 100
   60 GOTO 40
   100 T#=TIMER(.001):WHILE TIMER(.001)-T#<300:WEND:RETURN

In a loop that draws in many colors, give the color in the drawing statement,
as in ``PSET (X,Y),C``. It's faster than a ``COLOR`` each time.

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
same row or column. The fill and the border are palette indexes of the mode.
This makes a box of 240 by 180 pixels the view, fills it, puts a border round
it, and sets the view's top left pixel:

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

The picture is cleared to the background of ``COLOR``, on the active page.
The text is cleared to the background color of the text. When that color is
solid, as after ``PRINT COLOR(,4);``, cleared text over the picture covers it.
Clearing the picture puts the last point in the middle of the view, or after
``VIEW SCREEN`` in the middle of the screen.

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
which flips the bits of the pixels it covers. The second ``PUT`` at the same
place flips them back, so the circle is gone and the picture is as it was.
To move a shape this way:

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
under `Every Few Frames`_.

Text With the Picture
---------------------

The second number of ``SCREEN`` says where the text goes while a graphics
mode is on. With 0, there is no text while your program runs. With 1, the text
is over the picture. With 2, the text is in the rows below the picture, in a
mode that has them. This shows a 320x180 picture with 7 rows of text below it:

.. code-block:: text

   10 SCREEN 8,2
   20 LINE (0,0)-(319,179),3,B
   30 PRINT "This text is below the box."

Text over the picture is 40 columns wide in a 320-wide mode, and 80 in a
640-wide mode. Text below the picture is always 80 columns wide.

The background of normal text, color 0, is see-through, so text over the
picture shows the picture behind its letters. For a solid black background,
use color 16, as in ``PRINT COLOR(,16);``.

To make a color of the text see-through, take the 32 out of the color you
give it, as `Making a Color`_ shows. ``PRINT PALETTE(9,FNRGB(31,0,0)-32);``
makes color 9 see-through. Letters printed in color 9 then show the picture
through their background.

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
keeps the score on the top line while the lines below it scroll:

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

Text that scrolls fills its new lines with its background color. If that color
is solid, it covers the picture, but only inside the window.

``PRINT``, ``INPUT``, and ``CLS`` stay inside the window. ``LOCATE`` and
``CSRLIN`` count from the top left of the screen, and a ``LOCATE`` outside
the window is an ``Illegal function call``. ``POS``, ``TAB``, and ``PRINT``'s
commas count from the window's left column. A window must be at least 2 lines
high and 2 columns wide. ``VIEW PRINT`` doesn't clear anything.

The Picture in XRAM
-------------------

Unless you pick another segment with ``DEF SEG``, ``PEEK`` and ``POKE`` work
on extended RAM (XRAM), which is where the picture is. So you can read and
write the picture's bytes directly, to save a picture in a file with
``BSAVE``, for example, or keep data of your own beside it.

Page 0 starts at address 0, and each page follows the one before. The rows go
from the top, and each pixel takes 1, 2, or 4 bits, with the leftmost pixel
in the top bits of its byte. A row of a 320-wide mode is 40, 80, or 160 bytes,
and a row of a 640-wide mode is 80 bytes, so in mode 5, page 1 starts at
16000. In mode 1, this sets the first 4 pixels of the top row to palette
index 1, and the next 4 to palette index 0:

.. code-block:: text

   10 SCREEN 1
   20 POKE 0,&HF0

A program can use XRAM from 0 to &H95FF. The picture's pages start at 0, so
the space above the last page is free for your own data: in mode 5, 32000 to
&H95FF. ``SCREEN`` with a mode clears all of 0 to &H95FF, not only the mode's
pages, so put your data there after the ``SCREEN``. XRAM from &H9600 up is
reserved for BASIC.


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
the one you hear. Each has a volume that changes over time. ``INSTRUMENT``
changes the operators of an instrument:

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
     - Rhythm mode, for the drums below. It starts at 0, and 1 turns it
       on.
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
PLAY``, under `When the Music Runs Low`_.

Music keeps playing after ``END``, ``STOP``, or an error. Ctrl-C stops it, and
so do ``PLAY 0`` and ``SFX 0``.


Direct Input
============

``INKEY$`` and ``INPUT$``, under `Reading Keys in a Game`_, read the characters
that keys type. The functions here read the keyboard, the gamepads, and the
tablet as they are at that moment, and never wait. Your game can tell which
keys are held down, and how far a stick is pushed.

Keyboard
--------

``KEYBOARD(N)`` gives -1 while key N is down, and 0 while it's up. N is the
key's keycode, its number in the USB standard. A keycode is a place on the
keyboard, not a letter, so ``KEYBOARD(4)`` is the key where A is on a US
keyboard, whatever the keyboard's language. The RIA page lists every keycode
under :ref:`Keyboard <ria-keyboard>`, by its name in the USB standard. These
are the ones that games use most:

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

The tablet's x and y are the picture's coordinates, so you can give them
straight to ``PSET``. When the text is below the picture, they count the
640x480 pixels of the whole screen. To get the picture's coordinates then,
take 4 from y in modes 7 to 9 and 12, where the picture starts 4 pixels down,
and halve both x and y in modes 4 to 9.


Event Traps
===========

An event trap runs a subroutine when something happens: a few seconds going
by, a new frame on the screen, the music running low, or a key or a button
going down. Your program doesn't have to keep checking.

Each trap has the same four statements. These are the ones for ``ON TIMER``:

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Statement
     - What it does
   * - ``ON TIMER(1) GOSUB 100``
     - Sets the subroutine at line 100 to run every second. Line 0 takes
       the subroutine away.
   * - ``TIMER ON``
     - Starts the trap.
   * - ``TIMER OFF``
     - Stops the trap.
   * - ``TIMER STOP``
     - Holds the trap. If the event happens while it's held, the
       subroutine runs once at the next ``TIMER ON``.

The subroutine runs between statements, and your program goes on where it
was when the subroutine returns. While a subroutine runs, its own trap is
held, so it doesn't run inside itself, but another trap's subroutine can.
Traps wait while an ``ON ERROR`` handler runs, until its ``RESUME``.
``RUN``, ``NEW``, ``CLEAR``, ``LOAD``, ``CHAIN``, and changing a line turn
the traps off, and forget their subroutines.

Keep a subroutine shorter than the time between its events. One that takes
longer runs again as soon as it returns, and the rest of the program hardly
gets a turn.

Every Few Seconds
-----------------

``ON TIMER(N) GOSUB line`` runs the subroutine every N seconds, from .001 to
86400. ``ON TIMER`` and ``TIMER ON`` start the wait over, so set the timer up
once, before a loop.

This counts down from 10, one number a second, while a clock ticks in the
corner of the screen. The subroutine puts the cursor back where it found it,
so the next number goes after the last one. ``POS(0)`` counts from 0 in
dialect 4, so the dialect 4 version adds 1 for ``LOCATE``:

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

Every Few Frames
----------------

``ON VSYNC(N) GOSUB line`` runs the subroutine every N frames, 1 to 32767.
Leave out N to run it every frame. ``VSYNC ON``, ``VSYNC OFF``, and ``VSYNC
STOP`` work as for the other traps. ``ON VSYNC`` and ``VSYNC ON`` start the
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
     - The line the error was in, or 65535 in direct mode.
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
all of it, as `The Picture in XRAM`_ shows. XRAM from &H9600 up is reserved for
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
statements and machine code for its hardware, and they can be hard to port.
Others, such as the ones in David Ahl's books and Creative Computing, use no
particular hardware, and they often run here with no changes at all. Most are
somewhere in between. `What to Change`_ lists the common things that many
BASICs had, each in its own way. Anything beyond that is yours to work out.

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
     - ``PRINT COLOR();``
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
     - See `Porting Graphics`_ and `Porting Music`_.
   * - ``SYSTEM``, ``BYE``, ``WIDTH``, ``KEY OFF``
     - Leave them out.
   * - ``USR``, ``CALL``, ``SYS``, ``VARPTR``, ``INP``, ``OUT``
     - These run machine code or reach hardware of another computer. Leave
       them out.

Porting Graphics
----------------

GW-BASIC programs draw the same pictures here, with a few changes:

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - In the listing
     - Write here
   * - ``SCREEN 1``, 320x200 with 4 colors
     - ``SCREEN 5,1``, or ``SCREEN 2,1`` for 320x240. The 1 shows the
       program's text over the picture.
   * - ``SCREEN 7``, 320x200 with 16 colors
     - ``SCREEN 6,1``.
   * - ``SCREEN 2``, 640x200 with 2 colors
     - ``SCREEN 11,1``, which is 640x400, then ``WINDOW SCREEN
       (0,0)-(639,199)`` to keep the program's coordinates.
   * - ``CIRCLE`` with an aspect of 5/6, for round circles
     - Leave the aspect out. The pixels are square.
   * - ``COLOR b,p`` in ``SCREEN 1``, which picks the background and a
       set of colors
     - Set the colors of the palette indexes with ``PALETTE``, as `Drawing
       Colors`_ shows.
   * - ``PALETTE`` colors
     - Make the colors with ``FNRGB``, from `Making a Color`_.
   * - ``COLOR f,b`` in ``SCREEN 7``, where b changes what color 0 looks
       like
     - ``COLOR f:PALETTE 0,FNRGB(r,g,b)``. ``FNRGB`` is in `Making a
       Color`_.
   * - ``COLOR f,b`` on the text screen
     - ``PRINT COLOR(f,b);``, with the colors numbered as `The Built-In
       Colors`_ shows.
   * - ``COLOR f`` before a ``PRINT`` in a graphics mode, to color the text
     - ``PRINT COLOR(f);``. Keep the ``COLOR f`` too if the program draws
       after it.
   * - ``COLOR f,b,border``
     - ``COLOR f,b``. There is no border color.
   * - ``SCREEN n`` again, with mode n already on, to get the normal
       colors back
     - ``SCREEN n:PALETTE``. ``SCREEN`` leaves the palette as it is.
   * - ``DRAW "X"+VARPTR$(A$)``
     - ``DRAW "XA$;"``.

A few things work differently. Text is over the picture, not part of it, so
drawing doesn't erase text, and ``GET``, ``POINT``, and ``PAINT`` don't see it.
``CLS 1`` leaves the text. A color past the highest palette index is an
``Illegal function call``, where GW-BASIC draws in the highest one, so a
program whose colors need changing for its new mode tells you where.

GW-BASIC's ``COLOR`` colors the text and the drawing together. Here ``COLOR``
colors the drawing, and ``PRINT COLOR(N)`` colors the text. The picture and
the text have their own colors and their own palettes.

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
     - A statement in direct mode that works only in a program, such as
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
   * - ``CIRCLE``
     - `Circles and Arcs`_
   * - ``CLEAR``
     - `Clearing and Tracing`_
   * - ``CLOSE``
     - `Saving Scores and Other Data`_
   * - ``CLS``
     - `Clearing the Screen, Text Colors, and the Cursor`_, `Clearing the Screen`_
   * - ``COLOR``
     - `Colors and Palettes`_, `Clearing the Screen, Text Colors, and the
       Cursor`_, `Drawing Colors`_
   * - ``COMMON``
     - `Programs That Run Programs`_
   * - ``CONT``
     - `Stopping a Program`_
   * - ``COS``
     - `Math Functions`_
   * - ``CSNG``
     - `Converting Between Types`_
   * - ``CSRLIN``
     - `Clearing the Screen, Text Colors, and the Cursor`_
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
   * - ``DRAW``
     - `Drawing With Strings`_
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
   * - ``GAMEPAD``
     - `Gamepads`_, `When a Key or Button Goes Down`_
   * - ``GET``
     - `Records and Fields`_, `Copying Images`_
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
   * - ``INSTRUMENT``
     - `Instruments`_, `Drums`_
   * - ``INT``
     - `Math Functions`_
   * - ``KEYBOARD``
     - `Keyboard`_, `When a Key or Button Goes Down`_
   * - ``KILL``
     - `Files and Directories`_
   * - ``LEFT$``
     - `String Functions`_
   * - ``LEN``
     - `String Functions`_
   * - ``LET``
     - `Statements, Remarks, and Spaces`_
   * - ``LINE``
     - `Lines and Boxes`_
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
     - `Clearing the Screen, Text Colors, and the Cursor`_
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
     - `Every Few Seconds`_
   * - ``OPEN``
     - `Saving Scores and Other Data`_, `Records and Fields`_
   * - ``OPTION BASE``
     - `Arrays`_
   * - ``OR``
     - `Logic`_, `Working With Bits`_
   * - ``PAINT``
     - `Filling`_
   * - ``PALETTE``
     - `Colors and Palettes`_, `Clearing the Screen, Text Colors, and the
       Cursor`_, `Drawing Colors`_
   * - ``PCOPY``
     - `Pages and Animation`_
   * - ``PEEK``
     - `PEEK, POKE, and DEF SEG`_
   * - ``PLAY``
     - `Playing Music`_, `Music in the Background`_, `When the Music Runs Low`_
   * - ``PMAP``
     - `Views and Windows`_
   * - ``POINT``
     - `Points`_
   * - ``POKE``
     - `PEEK, POKE, and DEF SEG`_
   * - ``POS``
     - `Printing in Columns`_, `Clearing the Screen, Text Colors, and the Cursor`_
   * - ``PRESET``
     - `Points`_
   * - ``PRINT``
     - `PRINT`_
   * - ``PRINT #``
     - `Saving Scores and Other Data`_
   * - ``PRINT USING``
     - `PRINT USING`_
   * - ``PSET``
     - `Points`_
   * - ``PUT``
     - `Records and Fields`_, `Copying Images`_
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
   * - ``SCREEN``
     - `Graphics Modes`_, `Pages and Animation`_
   * - ``SFX``
     - `Sound Effects`_, `Music in the Background`_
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
   * - ``TABLET``
     - `Tablet`_, `When a Key or Button Goes Down`_
   * - ``TAN``
     - `Math Functions`_
   * - ``THEN``
     - `IF, THEN, and ELSE`_
   * - ``TIME$``
     - `Date and Time`_
   * - ``TIMER``
     - `Timing a Program`_
   * - ``TIMER OFF``
     - `Every Few Seconds`_
   * - ``TIMER ON``
     - `Every Few Seconds`_
   * - ``TIMER STOP``
     - `Every Few Seconds`_
   * - ``TROFF``
     - `Clearing and Tracing`_
   * - ``TRON``
     - `Clearing and Tracing`_
   * - ``VAL``
     - `Converting Between Types`_, `String Functions`_
   * - ``VIEW``
     - `Views and Windows`_
   * - ``VIEW PRINT``
     - `Text With the Picture`_
   * - ``VSYNC``
     - `Pages and Animation`_, `Every Few Frames`_
   * - ``WAIT``
     - `PEEK, POKE, and DEF SEG`_
   * - ``WEND``
     - `WHILE and WEND`_
   * - ``WHILE``
     - `WHILE and WEND`_
   * - ``WINDOW``
     - `Views and Windows`_
   * - ``WRITE``
     - `WRITE`_
   * - ``WRITE #``
     - `Saving Scores and Other Data`_
   * - ``XOR``
     - `Logic`_, `Working With Bits`_
