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

The Picocomputer has a BASIC built just for it, and it's all new: a new code
base, a new floating point library, and nearly 64 KB to fill with your
programs. Microsoft released the source code of its original 6502 BASIC and
of GW-BASIC, and this BASIC was built by studying them both. It stays
compatible wherever that makes sense, so the BASIC you remember is the BASIC
you get. It's running right here. Click the screen and start typing.

``RUN`` starts your program, and Ctrl-C stops it. Your browser keeps your saved
programs between visits, but remember to save before you close this page.
``SAVE "MYPROG"`` saves your program, ``LOAD "MYPROG"`` brings it back, and
``FILES`` lists what you have saved.

You can also |basic-download|. The download is ``basic.sav``, and
:ref:`Opening a .sav <port-open-sav>` shows how to get your programs out of it
with 7-Zip. Programs are saved as plain text, so they open in any text editor.

Looking something up? Jump to the `Index of Keywords`_ or `Error Messages`_.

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
   Every statement, function, and operator is explained once, in the section
   where it is used, and the index at the end links to it. Where the dialects
   differ, the section says so. Nothing on the page says how BASIC works
   inside.


Two Dialects
============

.. This is a new BASIC, with new math, that speaks two older ones. Dialect 5
   is like GW-BASIC on a PC. Dialect 4 is like the BASIC in the ROM of an 8-bit
   home computer. Why there are two: so that a program from an old magazine or
   book runs in the dialect it was written for.
   It starts in dialect 5. Either way, a program and its variables share
   nearly 64 KB.

Choosing a Dialect
------------------

.. Dialect 5 for new programs, dialect 4 for old listings.
   NEW DIALECT 4 and NEW DIALECT 5, typed at the prompt. It clears the
   program, so save first. The prompt says which one you are in: OK in 4, Ok
   in 5.
   A saved program comes back in its own dialect. A listing from somewhere
   else loads in the dialect you are in, or put REM DIALECT 4 at the top of
   the file, with no line number.

The Main Differences
--------------------

.. A short table, only what you meet in the first hour, with examples:
   - Spaces: FORI=1TO9 works in 4. In 5, put spaces around keywords.
   - Names: 2 characters count in 4, 40 in 5. In 4 a name can't have a keyword
     inside it, so TOTAL and SCORE don't work.
   - Capitals: 4 turns everything you type into capitals, strings too. 5 keeps
     strings as you typed them.
   - Counting columns: TAB and POS count from 0 in 4, from 1 in 5.
   Link to Dialect 4 and Dialect 5 Compared for the rest.


Writing a Program
=================

.. What you can do at the prompt, for someone who last used BASIC long ago.

Entering and Running
--------------------

.. A number and text adds or replaces a line, and a number alone deletes it.
   Line numbers 0 to 65529. RUN, RUN at a line, NEW.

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

.. Drag with the mouse to select, Ctrl-Shift-C, Ctrl-Shift-V. Cmd on a Mac.
   To paste a whole program, type NEW first, and put RUN only at the end.
   Link to Copy and Paste on the TERM page.

Saving and Loading
------------------

.. SAVE, LOAD, RUN a file, MERGE, ,R and ,A.
   SAVE replaces a file of the same name without asking. LOAD and NEW remove
   the program in memory. The name is used as you type it, and no .BAS is
   added.
   Programs are plain text. A GW-BASIC program has to be saved there with ,A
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


Program Lines
=============

.. Several statements with ``:``, REM and ``'``, LET, spaces, ? for PRINT,
   lower case.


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

Swapping Values
---------------

.. SWAP.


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

Building a Database
-------------------

.. An address book, built up step by step: add, find, and change a record.
   OPEN "R", FIELD, LSET, RSET, PUT, GET. Numbers in records: MKI$ MKS$ MKD$,
   CVI CVS CVD. A record is up to 255 characters. Change a field only with
   LSET and RSET.


Programs That Run Programs
==========================

.. RUN a file, CHAIN, COMMON, CHAIN MERGE. A menu, and a program too big for
   memory.


Graphics, Sound, and Memory
===========================

.. There are no drawing or sound statements. PEEK and POKE reach the hardware
   that draws and plays. DEF SEG and DEF SEG="X", WAIT, BLOAD, BSAVE, FRE.
   A complete example that shows something. Links to the RIA and VGA pages.


Old Programs
============

.. How to get a listing from a magazine or a PC running.

Dialect 4 and Dialect 5 Compared
--------------------------------

.. The full table. After the four rows at the top of the page:
   - Fractions where a whole number is wanted: down in 4, rounded in 5.
   - FOR whose start is past its end, and which NEXT closes a FOR.
   - TAB to a column already passed.
   - DATA abc: ABC in 4, abc in 5.
   - Division by zero and Overflow: stop the program in 4, a message and the
     largest number in 5.
   - How a message looks: ?SYNTAX ERROR IN 10 and Syntax error in 10.

What to Change
--------------

.. A table: the word in the listing, and what to write here. INKEY$, CLS,
   LOCATE, COLOR, CLEAR with numbers, EDIT, LPRINT, SYSTEM, SOUND, PLAY, BEEP,
   PSET, LINE, CIRCLE, USR, CALL, INP, OUT, TI.
   INKEY$ and the other missing functions give no message, because they look
   like variables.
   STRING$(255) is one too many. POKE addresses belong to another computer.


Starting and Leaving BASIC
==========================

.. On an RP6502-PICO and on the emulator: starting it, starting with a program,
   starting in dialect 4. It needs a USB drive. There is no SYSTEM: Ctrl-Alt-Del
   on an RP6502-PICO, and save first.
   Making a ROM of your own program: link to BASIC Programs on the SDK page.
   That section still shows a CAPS statement, which this BASIC does not have.


Error Messages
==============

.. A table: number, message, what it usually means, and what to do. Then the
   messages with no number: Break, ?Redo from start.


Index of Keywords
=================

.. Every statement, function, and operator in alphabetical order, with
   syntax and a link. The words that are not here too, with a link to what to
   use.
