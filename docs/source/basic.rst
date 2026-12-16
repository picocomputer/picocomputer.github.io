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
original. It stays compatible wherever that makes sense.

It speaks two dialects, so it can run programs from two eras. Dialect 4 is the
BASIC of the first home computers. It's the language of *Creative Computing*
magazine and of David Ahl's *BASIC Computer Games*, so you can type in those
listings and play them. Dialect 5 is the more modern BASIC of the PC, based on
GW-BASIC. The screen above is running dialect 5.

Choosing a Dialect
------------------

.. NEW DIALECT 4 and NEW DIALECT 5, typed at the prompt. It clears the
   program, so save first. The prompt says where you are: OK in 4, Ok in 5.
   A saved program comes back in its own dialect. A listing from somewhere
   else loads in the dialect you are in, or put REM DIALECT 4 at the top of
   the file, with no line number.
   Some machines can start BASIC in a dialect: link to Booting to BASIC.

How They Differ
---------------

.. The whole comparison is here, in a table, with examples. First what you meet
   right away:
   - Spaces: FORI=1TO9 works in 4. In 5, put spaces around keywords.
   - Names: 2 characters count in 4, 40 in 5. In 4 a name can't have a keyword
     inside it, so TOTAL and SCORE don't work.
   - Upper and lower case: 4 turns everything you type into capitals, strings
     and replies to INPUT too. 5 keeps them as you typed them. Old programs
     that ask for YES want 4.
   - Counting columns: TAB and POS count from 0 in 4, from 1 in 5. TAB to a
     column already passed.
   Then the rest:
   - Fractions where a whole number is wanted: down in 4, rounded in 5.
   - FOR whose start is past its end, and which NEXT closes a FOR.
   - DATA abc: ABC in 4, abc in 5.
   - Division by zero and Overflow: stop the program in 4, a message and the
     largest number in 5.
   - How a message looks: ?SYNTAX ERROR IN 10 and Syntax error in 10.


Writing a Program
=================

.. What you can do at the prompt, for someone who last used BASIC long ago.

Entering and Running
--------------------

.. A number and text adds or replaces a line, and a number alone deletes it.
   Line numbers 0 to 65529. RUN, RUN at a line, NEW.

Statements, Remarks, and Spaces
-------------------------------

.. What goes on a line: several statements with ``:``, REM and ``'``, LET, ?
   for PRINT, where spaces matter.

Stopping a Program
------------------

.. Ctrl-C, because 20 GOTO 10 comes early. STOP and END. CONT goes on from
   there, but not after a line has changed.

Listing
-------

.. LIST and its ranges, ``.`` for the current line, --MORE-- (any key goes on,
   Q or Ctrl-C stops), LIST to a file.

Changing a Line
---------------

.. Type its number and press TAB, edit it, press Enter.
   Left, Right, Home, End, Insert, Delete, Ctrl-Left, Ctrl-Right. Up does not
   bring back the last line. Link to the line editor on the TERM page.
   Changing a line clears the variables and closes the files.
   A line can be 254 characters. A longer one comes back to be shortened, and
   Ctrl-C drops it.

Copy and Paste
--------------

.. Pasting in a program from the web. Drag with the mouse to select, Ctrl-Shift-C, Ctrl-Shift-V. Cmd on a Mac.
   To paste a whole program, type NEW first, and put RUN only at the end.
   Link to Copy and Paste on the TERM page.

Saving and Loading
------------------

.. SAVE, LOAD, RUN a file, MERGE, ,R and ,A.
   SAVE replaces a file of the same name without asking. LOAD and NEW remove
   the program in memory. The name is used as you type it, and no .BAS is
   added.
   FILES lists what is there. Where they are kept: the browser keeps them
   between visits, the other machines keep them on a drive.
   Programs are plain text, not tokens. A GW-BASIC program has to be saved there with ,A
   to load here.
   Bringing a program into the browser: paste it.

Numbering Lines
---------------

.. AUTO, RENUM, DELETE.

Clearing and Tracing
--------------------

.. CLEAR, which takes no numbers. TRON and TROFF.
   A table of what RUN, CLEAR, NEW, LOAD, RENUM, and changing a line keep and
   clear.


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
