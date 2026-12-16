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

Your browser keeps your saved programs between visits, but remember to save
before you close this page. ``SAVE "MYPROG"`` saves your program, ``LOAD
"MYPROG"`` brings it back, and ``FILES`` lists what you have saved.

You can |basic-download|. Unpack ``basic.sav`` as described in :ref:`Opening a
.sav <port-open-sav>`. Programs are saved as plain text, not tokens.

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
library and nearly 64 KB for your programs. It started from Microsoft's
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
clear the program in memory, so save it first. The prompt tells you where you
are: dialect 4 says ``OK``, and dialect 5 says ``Ok``.

Saved programs remember their dialect, and ``LOAD`` switches to it for you. A
program from somewhere else loads in the dialect you are in. To have it always
load in dialect 4, make this the first line of the file, with no line number:

.. code-block:: text

   REM DIALECT 4

To move a program to the other dialect, list it to a file and load that:

.. code-block:: text

   LIST ,"MYPROG2"
   NEW DIALECT 5
   LOAD "MYPROG2"

BASIC can start in either dialect. `Starting With a Dialect or a Program`_
shows how.

How They Differ
---------------

Most of BASIC is the same in both dialects. These are the differences, starting
with the ones you'll run into first:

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
     - Everything you type turns into capitals, even strings, file names, and
       answers to ``INPUT``.
     - Strings, file names, and answers stay the way you typed them.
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
   * - Division by zero and overflow
     - The program stops with an error.
     - BASIC prints the message and goes on with the largest number it has.
   * - Messages
     - ``?SYNTAX ERROR IN 10``, ``BREAK IN 20``
     - ``Syntax error in 10``, ``Break in 20``

The rest of this manual shows messages the way dialect 5 prints them.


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
just the number, and that line is deleted. Line numbers can be from 0 to 65529.

``NEW`` erases the program in memory, so that you can start another.

Statements, Remarks, and Spaces
-------------------------------

To put several statements on a line, separate them with colons:

.. code-block:: text

   10 X=5:Y=7:PRINT X*Y

``REM`` starts a remark, a note to anyone who reads the program. An apostrophe
does the same. BASIC skips the rest of the line, colons and all:

.. code-block:: text

   10 REM MOON LANDING
   20 G=1.62 ' GRAVITY, IN METERS PER SECOND SQUARED

A few more things to know:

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

``STOP`` in a program does what Ctrl-C does, at a place that you choose.
``END`` ends the program without a message and closes its files. Use ``END`` to
stop before the last line. If your subroutines are at the bottom, put ``END``
above them.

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
go on, or Q to stop.

Changing a Line
---------------

Type a line number and press Tab. The line appears, ready to edit with these
keys:

- Left, Right, Home, and End move along the line. Ctrl-Left and Ctrl-Right move
  by words.
- Backspace and Delete remove characters.
- Enter puts the changed line into the program.
- Ctrl-C leaves the program as it was.

Change the line number, and you get a copy of the line at the new number. The
original stays where it was.

More keys are listed under :ref:`Line Editor <term-line-editor>` on the TERM
page.

Changing a line clears the variables and closes any open files.

A line can be 254 characters long. Anything that you type or paste past that is
dropped without a message, so split up long lines before you paste them. If a
line gets too long when its ``?`` turns into ``PRINT``, BASIC says
``Line buffer overflow`` and gives the line back to you to shorten.

Copy and Paste
--------------

Drag with the mouse to select text on the screen. Ctrl-Shift-C copies it, and
Ctrl-Shift-V pastes. On a Mac, Cmd-C and Cmd-V work too.

In the emulator and the web player, you can paste a whole program from a web
page or a text editor. It goes in just as if you had typed it. Type ``NEW``
first, or the pasted lines mix with the program you already have. If the
program has no spaces around its keywords, switch to dialect 4 before you paste
it.

If you paste ``RUN``, put it last. Lines after it become answers to the
program's ``INPUT``, and any left over are thrown away when the program ends.

Over USB serial or telnet, copy and paste the way you normally do in your
terminal program. With a keyboard and a monitor on an RP6502-PICO, you can
paste what you copied from its screen. To bring in a program from your
computer, put the file on a USB drive and load it.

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
save and when you load. On Linux, capitals matter in file names, so ``myprog``
and ``MYPROG`` are different files.

Programs are saved as plain text, not tokens, so you can write and change them
in any text editor. To bring over a program from GW-BASIC, save it there as
text first, with ``SAVE "GAME.BAS",A``.

In a web player, your browser keeps your saved programs between visits. On the
other machines, they go in the current directory, which is on your USB drive,
your memory card, or your computer. `Files and Directories`_ shows how to
change directories and delete files.

Numbering Lines
---------------

``AUTO`` types the line numbers for you, starting at 10 and counting by tens.
``AUTO 100,5`` starts at 100 and counts by fives. If the number has a ``*``
after it, you already have that line. Type to replace it, or press Enter to
keep it. Ctrl-C ends ``AUTO``.

When you run out of room between lines, ``RENUM`` renumbers the program,
starting at 10 and counting by tens. It changes the line numbers after
``GOTO``, ``GOSUB``, and the like to match:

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

``DELETE 100-200`` deletes lines 100 to 200. There must be a line 200, or BASIC
says ``Illegal function call`` and deletes nothing. The other ranges from
``LIST`` work too: ``DELETE 100``, ``DELETE -200``, and ``DELETE 100-``.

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

.. A table: integer, single, double, string. Their marks (% ! # $), ranges,
   digits that print, and sizes in memory.
   Integers are the fastest, for counters and subscripts. Singles are faster
   than doubles, and doubles are the most exact.
   For someone who knows doubles from C, Python, or JavaScript: these keep
   slightly more digits, but the largest is about 1.7E+38, not 1.8E+308, and
   there is no infinity or NaN.

Variables
---------

.. Names. A variable with no mark is a single. A and A$ are two variables.
   DEFINT, DEFSNG, DEFDBL, DEFSTR.

Typing Numbers
--------------

.. The marks, E and D, and what a number with none is: 5, 5.5, 12345678.
   &H and &O.
   If a number and a name run together, put a space between them.

When a Number Lists Differently
-------------------------------

.. A table of typed and listed: 1.50 and 1.5, 007 and 7, 1E2 and 100!, 32768
   and 32768!, 12345678 and 12345678#, 9E9 and 9E+09. Same value, with a mark
   when its type would not be clear.
   When the value changes: you asked for more digits than the type holds.
   123456789! lists as 123456792!. Use # in place of !.
   Too big: Overflow, and the largest number is kept.

Arrays
------

.. DIM, subscripts, several dimensions, what an array with no DIM holds,
   OPTION BASE, ERASE. How much memory an array takes.

Converting Between Types
------------------------

.. What happens on its own when types mix. CINT, CSNG, CDBL, INT, FIX. STR$
   and VAL. HEX$ and OCT$.
   Fractions where a whole number is wanted: 4 goes down, 5 rounds.
   Outside -32768 to 32767 is Overflow. A#=.1 is not .1#.

SWAP
----

.. Trading the values of two variables.


Operators
=========

Arithmetic
----------

.. + - * / ^ \ MOD, and the type of the answer. Division by zero and Overflow.

Comparing
---------

.. = <> < > <= >=, for numbers and for strings. True is -1 and false is 0.

Logic
-----

.. NOT AND OR XOR EQV IMP. Conditions, and bits.

Order of Operations
-------------------

.. A table, first to last. Examples that surprise: -2^2, 2^3^2, A=1 OR 2,
   1<X<5.


Printing
========

PRINT
-----

.. With ; and , and nothing. Where a long line wraps.

Printing in Columns
-------------------

.. Commas, TAB, SPC, POS. A table of names and prices as the example.

How Numbers Are Printed
-----------------------

.. In detail: 7 digits or 16, the space before and after, when the exponent
   appears, no 0 before the point. A table of numbers and what prints.

PRINT USING
-----------

.. Complete: every character of a format, in tables for strings and for
   numbers, with examples and what they print. A number that does not
   fit.

WRITE
-----

.. Commas between the items and quotes around the strings.

Clearing the Screen, Colors, and the Cursor
-------------------------------------------

.. There is no CLS, LOCATE, or COLOR. Open with the line that clears the
   screen. Then a table of what you want and the string to print: go to a row
   and column, change color, go back to normal, hide the cursor.
   Join a sequence and its text with + before printing them.
   Link to the TERM page.


Input
=====

Asking the User
---------------

.. INPUT and its forms, what ?Redo from start wants, what Enter alone gives,
   LINE INPUT.

Reading Keys in a Game
----------------------

.. There is no INKEY$. First sentence, and then what to use: a short program
   that reads TTY: and goes on when no key is waiting. INPUT$(1) when it
   should wait. The arrow keys.

Lists of Data in the Program
----------------------------

.. DATA, READ, RESTORE.


Decisions, Loops, and Subroutines
=================================

IF, THEN, and ELSE
------------------

.. With a line number, with statements, nested.

GOTO
----

.. Short.

FOR and NEXT
------------

.. STEP, counting down, NEXT with several names. Integer variables are faster.
   When the start is past the end: runs once in 4, not at all in 5. Which NEXT
   belongs to which FOR.

WHILE and WEND
--------------

.. A loop that asks first.

GOSUB and RETURN
----------------

.. RETURN to a line.

ON GOTO and ON GOSUB
--------------------

.. A menu as the example.


Math Functions
==============

.. ABS SGN SQR, SIN COS TAN ATN in radians, LOG EXP. Degrees, other logarithms,
   other roots.

Random Numbers
--------------

.. RND and RANDOMIZE. Rolling a die. Different every time, or the same again.

Your Own Functions
------------------

.. DEF FN, in a program only.


String Functions
================

.. Joining with +. LEN, LEFT$, RIGHT$, MID$, INSTR, ASC, CHR$, SPACE$,
   STRING$, MID$ as a statement. Links to STR$ and VAL. At most 254 characters.


Dates, Times, and Timers
========================

Date and Time
-------------

.. DATE$ and TIME$, and setting the clock on an RP6502-PICO.

Timing a Program
----------------

.. TIMER, and TIMER(.001). A delay that is the same on every machine.

Doing Something Every Few Seconds
---------------------------------

.. ON TIMER GOSUB, TIMER ON, TIMER OFF, TIMER STOP.


Handling Errors
===============

.. ON ERROR GOTO, RESUME, ERR, ERL, ERROR. The example: a file that is not
   there yet.


Files
=====

Files and Directories
---------------------

.. FILES, KILL, NAME, CHDIR, MKDIR, RMDIR, patterns with * and ?.
   Names and drives: link to the PORT page.

Saving Scores and Other Data
----------------------------

.. First a complete high score program, which also works the first time, when
   there is no file. Then opening and closing (both forms of OPEN, CLOSE,
   RESET), writing (PRINT #, PRINT # USING, WRITE #), reading (INPUT #,
   LINE INPUT #, INPUT$), adding to the end, and knowing when to stop (EOF,
   LOF, LOC).


Database Files
==============

.. GW-BASIC calls these random files. What they are for: finding and changing
   a record without reading the whole file. The sections build up an address
   book, a step at a time.

Planning a Record
-----------------

.. Deciding the fields and how long they are. OPEN "R" or FOR RANDOM, with LEN.
   A record is up to 255 characters. FIELD.

Storing and Reading Records
---------------------------

.. LSET, RSET, PUT, GET. Record numbers. Change a field only with LSET and
   RSET.

Numbers in Records
------------------

.. MKI$ MKS$ MKD$, CVI CVS CVD, and how many characters they take.

Finding and Changing Records
----------------------------

.. How many records there are (LOF), searching, changing, marking a record as
   deleted.

The Address Book
----------------

.. The complete program.


Programs That Run Programs
==========================

.. RUN a file, CHAIN, COMMON, CHAIN MERGE. A menu, and a program too big for
   memory.


Memory
======

.. There are no drawing or sound statements. PEEK and POKE reach the hardware
   that draws and plays.

PEEK, POKE, and DEF SEG
-----------------------

.. PEEK, POKE, WAIT. DEF SEG for 6502 RAM and DEF SEG="X" for XRAM. An example
   that shows something. Links to the RIA and VGA pages.

BLOAD and BSAVE
---------------

.. Loading and saving memory.

How Much Is Left
----------------

.. FRE.


Porting Programs
================

.. Getting a program from a book, a magazine, or another computer running.

Picking the Dialect
-------------------

.. Dialect 4: David Ahl's books, Creative Computing, the Commodore 64, the
   Apple II. Dialect 5: GW-BASIC and the IBM PC.
   How to tell: no spaces between the words, or a program that expects its
   answers in capitals, is almost certainly dialect 4.

What to Change
--------------

.. A table: the word in the listing, and what to write here. INKEY$, GET A$,
   CLS, HOME, LOCATE, HTAB, VTAB, COLOR, CLEAR with numbers, EDIT, LPRINT,
   SYSTEM, SOUND, PLAY, BEEP, PSET, LINE, CIRCLE, USR, CALL, SYS, INP, OUT, TI.
   INKEY$ and the other missing functions give no message, because they look
   like variables.
   STRING$(255) is too long. POKE addresses belong to another computer.


Booting to BASIC
================

.. BASIC is a ROM like any other, and it runs on every machine. Link to the
   machine pages for how to load a ROM.

Power On and Go
---------------

.. The 1980 experience on an RP6502-PICO: turn it on and you are in BASIC.
   INSTALL basic.rp6502, then SET BOOT BASIC. Add to the end of SET BOOT what
   BASIC should start with, such as SET BOOT BASIC -d4 MENU.BAS.

Starting With a Dialect or a Program
------------------------------------

.. basic -d4, basic -d5, basic GAME.BAS. On the RP6502-PICO, the RP6502-EMU,
   and the RP6502-WEB. The MiSTer and the Pocket have no way to give them.

Making a ROM of Your Program
----------------------------

.. Link to BASIC Programs on the SDK page. That section shows a CAPS statement,
   which this BASIC does not have, so it needs a fix.


Error Messages
==============

.. A table: number, message, what it usually means, and what to do. Then the
   messages with no number: Break, ?Redo from start.


Index of Keywords
=================

.. Every statement, function, and operator in alphabetical order, with
   syntax and a link. The words that are not here too, with a link to what to
   use.
