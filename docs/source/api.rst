============================
API
============================

Application Programming Interface


Introduction
============

The API is how a 6502 program uses the host. The host is the modern side
of the machine behind the registers of the :doc:`ria`, such as the Pico
2 of an :doc:`pico` or the computer that runs the :doc:`emu`. A program
calls a function such as ``open()`` or ``time()``, and the C library
passes the call through the RIA registers to the host. The host does the
work and passes the result back, much like a remote procedure call. The
host runs outside the 6502 and uses none of its RAM, so all of RAM
remains available to the program.

The API comes with the compilers. It is part of the C libraries of cc65
and llvm-mos, so a program needs nothing else to use it. This is the
"Hello, world!" program of the :doc:`sdk` template:

.. code-block:: C

  #include <rp6502.h>
  #include <stdio.h>
  #include "xram.h"

  int main(void)
  {
      puts("Hello, world!");
  }

``puts()`` is the standard C function. In both compilers it ends in
`WRITE_XSTACK`_, an API call. The C library pushes the bytes to the
extended stack (XSTACK), a 512-byte stack in the RIA, and the host
writes them to the console. Most of the API is standard C in this way:
``fcntl.h``, ``unistd.h``, and ``stdio.h`` for the console and files,
and ``time.h`` for the clock. ``rp6502.h`` adds what standard C has no
call for: XRAM, the `RIA attributes <RIA Attributes_>`_, the FAT
attributes and dates of files, directories, drives, the line editor, and
the start of another ROM.

The API has no calls for the video, the sound, or the state of the
keyboard, mouse, and gamepads. A program maps each of those devices to
an XRAM address with the device's macro, as :ref:`XRAM Memory Map
<sdk-xram-memory-map>` in the :doc:`sdk` shows. Then the program reads
and writes the XRAM of the device with the XRAM functions of
``rp6502.h``. The :doc:`ria` and :doc:`vga` pages describe each
device.

An assembly program makes the same calls with the macros of :doc:`rp6asm`.
Most sections of this page describe the C function and the macro together.
`Application Binary Interface`_ describes what a call does with the RIA
registers, for a program that makes its calls itself.


Application Programming Interface
=================================

Most calls behave as their POSIX equivalents do. The calls for files and
directories follow FAT, the standard filesystem of USB drives and memory
cards, so ``f_stat()`` and ``f_readdir()`` return the attributes and
dates of FAT. The C libraries build the POSIX ``stat()`` and
``readdir()`` functions on these calls, and ``statvfs()`` on
``f_getfree()``.

Each section below declares a call as C has it, as assembly has it, or both.
These are the declarations of `STAT`_:

.. code-block:: text

   C   int f_stat (const char* path, f_stat_t* dirent)
   ASM f_stat path: string → return: int8, pop: f_stat_t

``C`` marks a function of the C libraries of cc65 and llvm-mos. ``ASM`` marks
a macro of :doc:`rp6asm`. A program writes the values in the order of the
declaration, without the types. ``f_stat`` takes the path of a file, and gives
back an ``f_stat_t``, the directory entry of the file:

.. tab:: C

   .. code-block:: c

      f_stat_t entry;
      int result = f_stat("scores.dat", &entry);

.. tab:: ASM

   .. code-block:: rp6asm

              f_stat "scores.dat"
              bmi failed
              xstack_pop entry, #f_stat_t.size

The program passes what is to the left of the arrow, and the call returns what
is to the right:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Left of the arrow
     - What the program passes
   * - ``int8``, ``uint8``, ``int16``, ..., ``uint32``
     - A number of this many bits. One with a ``u`` is never negative.
   * - ``string``
     - Text that ends with a 0. The macro pushes it on the XSTACK.
   * - ``int64``
     - The label of the 8 bytes. The macro pushes them on the XSTACK.
   * - ``tm``
     - The label of the structure. The macro pushes it on the XSTACK.
   * - ``push``
     - A text or a list. The macro pushes it on the XSTACK.

An ``int64``, a ``tm``, or ``push`` data that is on the XSTACK already is left
out of the call, as `Chaining API Calls`_ shows.

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Right of the arrow
     - What the call returns
   * - ``return``
     - The return value. 8 bits are in A, 16 bits are in A and X, and 32 bits
       are in A, X, and RIA_SREG.
   * - ``pop``
     - Data on the XSTACK, for the program to pop: a number, a structure,
       ``bytes``, or a ``string`` without a 0 at its end. Where there are two,
       the program pops them in this order.

A call that fails returns -1. X is then $FF, even when the return value has 8
bits, so ``bmi`` after the call branches on an error. After a call that returns
an ``int32``, test the top byte, ``RIA_SREG+1``, instead.

:ref:`API Calls <rp6asm-api-calls>` shows how to write the values, and how to
push and pop data.

The fields are:

- ``Operation`` is the operation ID. A program that makes the API call itself,
  without the C library, writes it to the RIA register ``RIA_OP``, as
  :ref:`Making an API Call <api-call>` describes. A section without this field
  makes no API call of its own.
- ``C proto`` is the header that declares the C function.
- ``errno`` lists every errno that the section can set, from the API call
  or from the C library. `Errno Translations`_ gives the number of each.


.. _api-extended-memory:

Extended Memory
---------------

Extended RAM (XRAM) is 64 KB of memory outside the address space of the
6502. A program reads and writes it through the two :ref:`XRAM portals
<ria-xram-portals>` of the RIA. Each portal has its own address and step
registers, so the two portals can point at different places in XRAM. The
functions whose names start with ``xram0_`` use portal 0, and the
functions whose names start with ``xram1_`` use portal 1. Each function
changes the registers of its portal. These functions are for C. An assembly
program uses the registers, as :ref:`Extended RAM <rp6asm-extended-ram>` on
the RP6ASM page shows.

XRAM_READ
~~~~~~~~~

.. c:function:: C void xram0_read (void* dest, unsigned src, unsigned count)
                C void xram1_read (void* dest, unsigned src, unsigned count)

   ``xram0_read()`` and ``xram1_read()`` copy ``count`` bytes from XRAM
   to 6502 RAM, as ``memcpy()`` does.

   :C proto: rp6502.h
   :param dest: Destination in 6502 RAM.
   :param src: Source address in XRAM.
   :param count: Number of bytes to copy.


XRAM_WRITE
~~~~~~~~~~

.. c:function:: C void xram0_write (unsigned dest, const void* src, unsigned count)
                C void xram1_write (unsigned dest, const void* src, unsigned count)

   ``xram0_write()`` and ``xram1_write()`` copy ``count`` bytes from 6502
   RAM to XRAM, as ``memcpy()`` does.

   :C proto: rp6502.h
   :param dest: Destination address in XRAM.
   :param src: Source in 6502 RAM.
   :param count: Number of bytes to copy.


XRAM_SET
~~~~~~~~

.. c:function:: C void xram0_set (unsigned dest, unsigned char val, unsigned count)
                C void xram1_set (unsigned dest, unsigned char val, unsigned count)

   ``xram0_set()`` and ``xram1_set()`` fill ``count`` bytes of XRAM with
   ``val``, as ``memset()`` does.

   :C proto: rp6502.h
   :param dest: Address in XRAM to fill.
   :param val: Byte to write to every address.
   :param count: Number of bytes to fill.


XRAM_MOVE
~~~~~~~~~

.. c:function:: C void xram_move (unsigned dest, unsigned src, unsigned count)

   ``xram_move()`` copies ``count`` bytes from one XRAM address to
   another, as ``memmove()`` does, so the result is correct when the two
   ranges overlap. It uses both portals, so the copy is fast and the data
   does not pass through 6502 RAM.

   :C proto: rp6502.h
   :param dest: Destination address in XRAM.
   :param src: Source address in XRAM.
   :param count: Number of bytes to copy.


XRAM_PEEK
~~~~~~~~~

.. c:function:: C unsigned char xram0_peek8 (unsigned addr)
                C unsigned char xram1_peek8 (unsigned addr)
                C unsigned xram0_peek16 (unsigned addr)
                C unsigned xram1_peek16 (unsigned addr)

   ``xram0_peek8()`` and ``xram1_peek8()`` read one byte from XRAM.
   ``xram0_peek16()`` and ``xram1_peek16()`` read a 16-bit value.

   :C proto: rp6502.h
   :param addr: Address in XRAM to read.
   :returns: The value read.


XRAM_POKE
~~~~~~~~~

.. c:function:: C void xram0_poke8 (unsigned addr, unsigned char val)
                C void xram1_poke8 (unsigned addr, unsigned char val)
                C void xram0_poke16 (unsigned addr, unsigned val)
                C void xram1_poke16 (unsigned addr, unsigned val)

   ``xram0_poke8()`` and ``xram1_poke8()`` write one byte to XRAM.
   ``xram0_poke16()`` and ``xram1_poke16()`` write a 16-bit value.

   :C proto: rp6502.h
   :param addr: Address in XRAM to write.
   :param val: Value to write.


.. _api-xreg:

XREG
~~~~

.. c:function:: C int xreg (char device, char channel, unsigned char index, ...)

.. asm:: xreg device: uint8, channel: uint8, index: uint8, ... -> return: int8

   ``xreg()`` configures the peripherals of the :ref:`Peripheral
   Information Exchange (PIX) <ria-pix>`. A program uses it to map
   devices, such as the keyboard and the video modes, to XRAM. Then the
   program uses each device through its XRAM, with the XRAM functions.
   The section of each device on the :doc:`ria` and :doc:`vga`
   pages gives its registers and its macro.

   You are unlikely to call ``xreg()`` yourself. The code block of each
   device has a macro that makes the call for you, such as
   ``xreg_ria_keyboard()``, and the macro is easier to read. Only someone
   who experiments with a custom device on the PIX bus calls ``xreg()``
   directly.

   The manual writes the address of an extended register (XREG) as
   $device:channel:index. These are the first three arguments of
   ``xreg()``: ``device``, ``channel``, and ``index``. Each value after
   them goes to the next register in sequence, from ``index`` up. This
   call sets $1:0:01 to 3, $1:0:02 to 2, and $1:0:03 to $FF00:

   .. tab:: C

      .. code-block:: c

         xreg(0x1, 0x0, 0x01, 3, 2, 0xFF00);

   .. tab:: ASM

      .. code-block:: rp6asm

                 xreg $1, $0, $01, 3, 2, $FF00

   In assembly, the values are constants and have no ``#``.

   When a program maps a device, the device can refuse a value, and the
   call fails. A refusal usually means that the value is not valid, but
   it can also mean that the machine does not have the feature.

   :Operation: RIA_OP_XREG 0x01
   :C proto: rp6502.h
   :param device: PIX device ID. 0:RIA, 1:VGA, 2-6:unassigned
   :param channel: PIX channel. 0-15
   :param index: Index of the register in the channel. 0-255
   :param ...: 16-bit values to set, from ``index`` up.
   :errno: EACCES, EINVAL, EIO


Process
-------

.. _api-argv:

ARGV
~~~~

.. asm:: argv -> return: int16, pop: bytes

   The C runtime runs this operation before ``main()`` to get ``argc`` and
   ``argv``. The argv data can use up to 512 bytes of RAM, so ``argc`` and
   ``argv`` are opt-in. To get them in ``main()``, define ``__argv_mem()`` in
   any source file of the program, such as ``main.c``:

   .. code-block:: c

      void *__argv_mem(size_t size) { return malloc(size); }

   A program written for another system has no ``__argv_mem()``. It can
   opt in from ``CMakeLists.txt`` instead, with no change to its source:

   .. code-block:: cmake

      rp6502_argv_malloc(hello)

   Either way, the memory for the arguments is the program's choice. A
   program that does neither gets no arguments and loses no memory.

   The C runtime calls ``__argv_mem()`` with the size of the argv data.
   ``__argv_mem()`` returns storage of that size, in static memory or from
   ``malloc()``. A program can free the memory from ``malloc()`` after it
   reads the arguments. ``__argv_mem()`` can return NULL to reject an argv
   that is too large. With no ``__argv_mem()``, or when it returns NULL,
   ``main()`` gets an ``argc`` of 0.

   The call returns the argv data on the XSTACK: a table of 16-bit offsets
   that ends with 0, then the zero-terminated strings. Each offset is the
   position of a string from the start of the data. The data is always valid.
   For example, ["ABC", "DEF"] is:

   .. code-block:: text

      06 00 0A 00 00 00 41 42 43 00 44 45 46 00

   :Operation: RIA_OP_ARGV 0x08
   :returns: Size of the argv data. -1 on error.
   :errno: EINVAL


.. _api-exec:

EXEC
~~~~

.. c:function:: C int ria_execl (const char *path, ...)
                C int ria_execv (const char *path, char * const argv[])

.. asm:: ria_exec path: string, argument: string, ... -> return: int8

   ``ria_execl()`` and ``ria_execv()`` end the running ROM and start
   another, such as the game that a menu ROM picks. ``path`` is the path of
   the ROM. The arguments of the new ROM are the strings after ``path`` in
   ``ria_execl()``, or the array ``argv`` in ``ria_execv()``, and each list
   ends with NULL. Unlike the POSIX ``execl()`` and ``execv()``, the
   arguments do not repeat the path. In assembly there is no NULL at the end.
   This starts BASIC in dialect 4 and runs a program:

   .. tab:: C

      .. code-block:: c

         ria_execl("MSC0:/basic.rp6502", "-d4", "trek.bas", NULL);
         perror("basic");        /* it returns only when it fails */

   .. tab:: ASM

      .. code-block:: rp6asm

                 ria_exec "MSC0:/basic.rp6502", "-d4", "trek.bas"
                 jmp failed      ; it returns only when it fails

   A program can also push the path and the arguments itself, in the layout that
   `ARGV`_ describes, and then use ``ria_exec`` with no values.

   EXEC works on an :doc:`pico` and the :doc:`emu`.

   In the new ROM, ``argv[0]`` is the absolute path of the ROM, with its
   drive, such as ``MSC0:/basic.rp6502``. A ROM on the null drive,
   ``:``, has ``:name`` instead, as :ref:`The Null Drive <port-null-drive>`
   describes. The arguments follow ``argv[0]``, so the first argument of
   the call, ``argv[0]`` of ``ria_execv()``, becomes ``argv[1]`` in the
   new ROM.

   A successful call does not return: the new ROM starts in place of the
   ROM that called. The new ROM gets the file descriptors of that ROM as
   they are, so a ROM can put a file or another console stream on
   ``stdin``, ``stdout``, or ``stderr`` before it starts another. The
   current directory stays the same.

   When a ROM started by EXEC exits, every file closes, and the console is
   on 0, 1, and 2 again as ``CON:0``, ``CON:1``, and ``CON:2``. A ROM that
   registered as the `Launcher`_ then runs again. Otherwise, the machine
   does what `EXIT`_ describes.

   In these cases the call returns -1 and the ROM that called keeps
   running:

   - EACCES: ``path`` is on ``ROM:`` or ``SAVE:``, or ``SAVE:`` is the
     current drive. These two drives belong to the running ROM, and the new
     ROM gets its own :ref:`SAVE: <port-save>`, so start the new ROM from
     another drive.
   - EBUSY: a file on ``ROM:`` or ``SAVE:`` is open. Close these files
     before the call.
   - EINVAL: ``path`` is longer than 255 bytes; ``ria_execl()`` or
     ``ria_execv()`` was given more than 15 arguments, or strings and an
     offset table of more than 512 bytes; or the data of ``ria_exec`` does
     not have the layout that `ARGV`_ describes.
   - ENOSYS: the machine is RetroArch, a web player, the Pocket, or the
     MiSTer.

   The call checks the path and the data, then stops the ROM that called
   and loads the new one. A load error comes after the stop, so the RIA
   prints it on the console. The launcher does not run, and the machine
   does what `EXIT`_ describes for a ROM with no launcher, with an exit
   code of 1. The load fails when the file is missing or is not a valid
   ROM, when its absolute path is longer than 255 bytes, when the absolute
   path and the arguments together take more than 512 bytes, or when its
   ``.sav`` cannot be used, as :ref:`Save Files <port-sav>` describes.

   :Operation: RIA_OP_EXEC 0x09
   :C proto: rp6502.h
   :returns: Does not return on success. -1 on error.
   :errno: EACCES, EBUSY, EINVAL, ENOSYS


EXIT
~~~~

.. c:function:: C void exit (int status)

.. asm:: ria_exit status: int16

   ``exit()`` ends the program and does not return. A return from
   ``main()`` also ends the program, with the return value as the exit
   code. The RIA stops the 6502 before it runs another instruction, and
   keeps the exit code for the next ROM, which reads it from
   ``RIA_ATTR_EXIT_CODE``.

   When another ROM is the launcher, that ROM runs again, as `Launcher`_
   describes. Otherwise, an :doc:`pico` returns to its monitor, and the
   :doc:`emu` exits with the same exit code, unless it runs with
   ``--debug``. The other machines stay stopped.

   :Operation: RIA_OP_EXIT 0xFF
   :C proto: stdlib.h
   :param status: The exit code. 0 is success, and any other value is an
      error.


Files
-----

.. _api-open:

OPEN
~~~~

.. c:function:: C int open (const char *path, int oflag)

.. asm:: open_file path: string, oflag: uint8 -> return: int8

   Opens a file or a device stream, and returns a file descriptor.

   .. tab:: C

      .. code-block:: c

         int fd = open("scores.dat", O_WRONLY | O_CREAT | O_TRUNC);
         if (fd < 0)
             puts("Cannot open scores.dat");

   .. tab:: ASM

      .. code-block:: rp6asm

                 open_file "scores.dat", #O_WRONLY | O_CREAT | O_TRUNC
                 bmi failed
                 sta fd

   ``oflag`` is the options below, ORed together. It must include O_RDONLY,
   O_WRONLY, or O_RDWR, or the call fails with EINVAL. O_RDONLY is 0x01, not 0
   as on most POSIX systems, so an ``oflag`` of 0 fails.

   .. list-table::
      :widths: 10 18 72

      * - 0x01
        - O_RDONLY
        - Open for reading only.
      * - 0x02
        - O_WRONLY
        - Open for writing only.
      * - 0x03
        - O_RDWR
        - Open for reading and writing.
      * - 0x10
        - O_CREAT
        - Create the file when it does not exist.
      * - 0x20
        - O_TRUNC
        - With O_WRONLY or O_RDWR, set the length of the file to 0.
      * - 0x40
        - O_APPEND
        - Set the read/write position to the end of the file once, at the
          open, not before each write.
      * - 0x80
        - O_EXCL
        - With O_CREAT, fail when the file exists.

   :Operation: RIA_OP_OPEN 0x14
   :C proto: fcntl.h
   :param path: Path of the file or the device stream.
   :param oflag: Options, ORed together.
   :returns: The lowest free file descriptor. -1 on error.
   :errno: EACCES, EBUSY, EEXIST, EINVAL, EIO, EMFILE, ENODEV, ENOENT, ENOMEM,
      ENOSPC


CLOSE
~~~~~

.. c:function:: C int close (int fildes)

.. asm:: close_file fildes: uint8 -> return: int8

   ``close()`` closes a file descriptor.

   :Operation: RIA_OP_CLOSE 0x15
   :C proto: fcntl.h
   :param fildes: File descriptor from open().
   :returns: 0 on success. -1 on error.
   :errno: EBADF, EIO, ENOSPC


DUP
~~~

.. c:function:: C int dup (int fildes)

.. asm:: dup fildes: uint8 -> return: int8

   ``dup()`` gives the open file of ``fildes`` another descriptor, the
   lowest one free. The two descriptors share one read/write position, and
   the file closes when the last of them closes.

   :Operation: RIA_OP_DUP 0x12
   :C proto: unistd.h
   :param fildes: File descriptor.
   :returns: The new file descriptor. -1 on error.
   :errno: EBADF, EMFILE


.. _api-dup2:

DUP2
~~~~

.. c:function:: C int dup2 (int fildes, int fildes2)

.. asm:: dup2 fildes: int16, fildes2: uint8 -> return: int8

   ``dup2()`` gives the open file of ``fildes`` the descriptor
   ``fildes2``. The two descriptors share one read/write position, and the
   file closes when the last of them closes. If ``fildes2`` is already
   open, ``dup2()`` closes it first and does not report an error from that
   close. If ``fildes`` and ``fildes2`` are the same descriptor, ``dup2()``
   changes nothing.

   :Operation: RIA_OP_DUP2 0x13
   :C proto: unistd.h
   :param fildes: File descriptor.
   :param fildes2: The descriptor it is to have.
   :returns: ``fildes2``. -1 on error.
   :errno: EBADF, EINVAL


READ
~~~~

.. c:function:: C int read (int fildes, void *buf, unsigned count)

   ``read()`` reads up to ``count`` bytes from a file into ``buf``. It is a C
   library function that calls `READ_XSTACK`_ as many times as it needs to.

   :C proto: unistd.h
   :param fildes: File descriptor from open().
   :param buf: Destination of the data.
   :param count: Number of bytes to read. 0x7FFF max.
   :returns: The number of bytes read. -1 on error.
   :errno: EAGAIN, EBADF, EBUSY, EINTR, EINVAL, EIO


READ_XSTACK
~~~~~~~~~~~

.. c:function:: C int read_xstack (void *buf, unsigned count, int fildes)

.. asm:: read_xstack count: uint16, fildes: uint8 -> return: int16, pop: bytes

   ``read_xstack()`` reads up to ``count`` bytes from a file into ``buf``,
   through the XSTACK. In assembly, the bytes stay on the XSTACK until the
   program pops them:

   .. code-block:: rp6asm
      :caption: RP6ASM

              read_xstack #128, fd
              bmi failed
              xstack_pop buffer       ; as many as were read

   :Operation: RIA_OP_READ_XSTACK 0x16
   :C proto: rp6502.h
   :param buf: Destination of the data.
   :param count: Number of bytes to read. 0x200 max.
   :param fildes: File descriptor from open().
   :returns: The number of bytes read. -1 on error.
   :errno: EAGAIN, EBADF, EBUSY, EINTR, EINVAL, EIO


.. _api-read-xram:

READ_XRAM
~~~~~~~~~

.. c:function:: C int read_xram (unsigned xaddr, unsigned count, int fildes)

.. asm:: read_xram xaddr: uint16, count: uint16, fildes: uint8 -> return: int16

   ``read_xram()`` reads up to ``count`` bytes from a file into XRAM at
   ``xaddr``.

   :Operation: RIA_OP_READ_XRAM 0x17
   :C proto: rp6502.h
   :param xaddr: Destination address in XRAM.
   :param count: Number of bytes to read. 0x7FFF max.
   :param fildes: File descriptor from open().
   :returns: The number of bytes read. -1 on error.
   :errno: EAGAIN, EBADF, EBUSY, EINTR, EINVAL, EIO


WRITE
~~~~~

.. c:function:: C int write (int fildes, const void *buf, unsigned count)

   ``write()`` writes ``count`` bytes from ``buf`` to a file. It is a C library
   function that calls `WRITE_XSTACK`_ as many times as it needs to.

   :C proto: unistd.h
   :param fildes: File descriptor from open().
   :param buf: Source of the data.
   :param count: Number of bytes to write. 0x7FFF max.
   :returns: The number of bytes written. -1 on error.
   :errno: EAGAIN, EBADF, EBUSY, EINTR, EINVAL, EIO, ENOSPC


WRITE_XSTACK
~~~~~~~~~~~~

.. c:function:: C int write_xstack (const void *buf, unsigned count, int fildes)

.. asm:: write_xstack buf: push, fildes: uint8 -> return: int16

   ``write_xstack()`` writes ``count`` bytes from ``buf`` to a file, through
   the XSTACK. In assembly, it writes all that is on the XSTACK:

   .. code-block:: rp6asm
      :caption: RP6ASM

              xstack_push buffer, #128
              write_xstack fd

   :Operation: RIA_OP_WRITE_XSTACK 0x18
   :C proto: rp6502.h
   :param buf: Source of the data.
   :param count: Number of bytes to write. 0x200 max.
   :param fildes: File descriptor from open().
   :returns: The number of bytes written. -1 on error.
   :errno: EAGAIN, EBADF, EBUSY, EINTR, EINVAL, EIO, ENOSPC


WRITE_XRAM
~~~~~~~~~~

.. c:function:: C int write_xram (unsigned xaddr, unsigned count, int fildes)

.. asm:: write_xram xaddr: uint16, count: uint16, fildes: uint8 -> return: int16

   ``write_xram()`` writes ``count`` bytes from XRAM at ``xaddr`` to a file.

   :Operation: RIA_OP_WRITE_XRAM 0x19
   :C proto: rp6502.h
   :param xaddr: Source address in XRAM.
   :param count: Number of bytes to write. 0x7FFF max.
   :param fildes: File descriptor from open().
   :returns: The number of bytes written. -1 on error.
   :errno: EAGAIN, EBADF, EBUSY, EINTR, EINVAL, EIO, ENOSPC


LSEEK
~~~~~

.. c:function:: C long f_lseek (long offset, char whence, int fildes)
                C off_t lseek (int fildes, off_t offset, int whence)

.. asm:: f_lseek offset: int32, whence: int8, fildes: uint8 -> return: int32

   ``lseek()`` and ``f_lseek()`` move the read/write position of a file.
   ``f_lseek(0, SEEK_CUR, fd)`` returns the current position.

   A seek past the end of a file that is open for writing extends the
   file with zeros. On a full drive, that seek fails with ENOSPC and does
   not change the file or the position. A seek past the end of a file
   that is open only for reading stops at the end.

   This gets the size of a file, by a seek to its end:

   .. tab:: C

      .. code-block:: c

         long size = f_lseek(0, SEEK_END, fd);

   .. tab:: ASM

      .. code-block:: rp6asm

                 f_lseek #0, #SEEK_END, fd

   cc65 and llvm-mos give SEEK_SET, SEEK_CUR, and SEEK_END different
   values, so each compiler has its own operation ID. RP6ASM uses the one of
   llvm-mos:

   .. list-table::
      :header-rows: 1
      :widths: 25 25 25

      * -
        - RIA_OP_LSEEK_LLVM
        - RIA_OP_LSEEK_CC65
      * - RIA_OP_LSEEK
        - 0x1D
        - 0x1A
      * - SEEK_SET
        - 0
        - 2
      * - SEEK_CUR
        - 1
        - 0
      * - SEEK_END
        - 2
        - 1

   :Operation: See the table above.
   :C proto: f_lseek: rp6502.h, lseek: unistd.h
   :param offset: Distance in bytes from the position that ``whence``
      selects.
   :param whence: SEEK_SET for the start of the file, SEEK_CUR for the current
      position, or SEEK_END for the end of the file.
   :param fildes: File descriptor from open().
   :returns: The new read/write position. -1 on error. A position past
      0x7FFFFFFF does not fit in the returned long, so that seek fails
      with ERANGE and does not change the position.
   :errno: EBADF, EINVAL, EIO, ENOSPC, ERANGE, ESPIPE


SYNCFS
~~~~~~

.. c:function:: C int syncfs (int fildes)

.. asm:: syncfs fildes: uint8 -> return: int8

   ``syncfs()`` waits until the writes to a file descriptor are done. For a
   file, it writes the pending data to storage. For ``PCM:`` and the MIDI
   devices, it waits until the data has played or been sent. For ``CON:``
   and ``TTY:``, it waits until the terminals show the text.

   :Operation: RIA_OP_SYNCFS 0x1E
   :C proto: unistd.h
   :param fildes: File descriptor from open().
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBADF, EINVAL, EIO, ENOSPC


ISATTY
~~~~~~

.. c:function:: C int isatty (int fildes)

.. asm:: isatty fildes: uint8 -> return: int8

   ``isatty()`` returns 1 when a file descriptor is the console, a ``CON:``
   or a ``TTY:``, whichever descriptor it is on.

   :Operation: RIA_OP_ISATTY 0x11
   :C proto: unistd.h
   :param fildes: File descriptor.
   :returns: 1 for the console, and 0 for any other file descriptor. For a
      closed one, 0 in C, or -1 in assembly.
   :errno: EBADF


Paths
-----

STAT
~~~~

.. c:function:: C int f_stat (const char* path, f_stat_t* dirent)

.. asm:: f_stat path: string -> return: int8, pop: f_stat_t

   ``f_stat()`` returns the :ref:`directory entry <api-directory-entries>`
   of a file or a directory. For the root of a drive, such as ``/`` or
   ``MSC0:/``, it returns a directory named ``/``, with size 0 and zero
   dates.

   .. tab:: C

      .. code-block:: c

         f_stat_t entry;
         if (f_stat("scores.dat", &entry) == 0)
             printf("%lu bytes\n", entry.fsize);

   .. tab:: ASM

      .. code-block:: rp6asm

                 f_stat "scores.dat"
                 bmi failed
                 xstack_pop entry, #f_stat_t.size
                 lda entry.fsize         ; the low byte of the size

         .segment BUFFERS, type=bss
         entry:  .bss f_stat_t

   :Operation: RIA_OP_STAT 0x1F
   :C proto: rp6502.h
   :param path: Path of a file or a directory.
   :param dirent: The returned f_stat_t data.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


REMOVE
~~~~~~

.. c:function:: C int remove (const char* name)

.. asm:: remove name: string -> return: int8

   ``remove()`` removes a file or an empty directory. It is the lightest
   of the three calls that remove an entry, because it does not test the
   type of the entry first. The removal fails with EACCES on a read-only
   file.

   :Operation: RIA_OP_REMOVE 0x1B
   :C proto: stdio.h
   :param name: Path of the file or the directory to remove.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBUSY, EEXIST, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


UNLINK
~~~~~~

.. c:function:: C int unlink (const char* name)

   ``unlink()`` removes a file. It makes two API calls: `STAT`_ tests that
   the entry is not a directory, and `REMOVE`_ removes it. ``unlink()``
   fails with EACCES on a directory, and on a read-only file.

   :C proto: unistd.h
   :param name: Path of the file to remove.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBUSY, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


RMDIR
~~~~~

.. c:function:: C int rmdir (const char* name)

   ``rmdir()`` removes an empty directory. It makes two API calls: `STAT`_
   tests that the entry is a directory, and `REMOVE`_ removes it.
   ``rmdir()`` fails with EACCES on a file.

   :C proto: unistd.h
   :param name: Path of the directory to remove.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBUSY, EEXIST, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


RENAME
~~~~~~

.. c:function:: C int rename (const char* oldname, const char* newname)

.. asm:: rename oldname: string, newname: string -> return: int8

   ``rename()`` renames or moves a file or a directory on its drive. A
   replacement of a read-only file, or of a file by a directory or a
   directory by a file, fails with EACCES. A move to another drive fails
   with ENODEV.

   :Operation: RIA_OP_RENAME 0x1C
   :C proto: stdio.h
   :param oldname: Path of the file or directory to rename.
   :param newname: New path.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBUSY, EEXIST, EINVAL, EIO, ENODEV, ENOENT, ENOMEM, ENOSPC


CHMOD
~~~~~

.. c:function:: C int f_chmod (const char* path, unsigned char attr, unsigned char mask)

.. asm:: f_chmod path: string, attr: uint8, mask: uint8 -> return: int8

   ``f_chmod()`` changes the attributes of a file or a directory, the bits
   of ``fattrib`` in its :ref:`directory entry <api-directory-entries>`. It
   changes only the attributes whose bits are set in ``mask``, and it does
   not change the Directory attribute.

   :Operation: RIA_OP_CHMOD 0x26
   :C proto: rp6502.h
   :param path: Path of a file or a directory.
   :param attr: New attributes.
   :param mask: Attributes to change.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


UTIME
~~~~~

.. c:function:: C int f_utime (const char* path, unsigned fdate, unsigned ftime, unsigned crdate, unsigned crtime)

.. asm:: f_utime path: string, fdate: uint16, ftime: uint16, crdate: uint16, crtime: uint16 -> return: int8

   ``f_utime()`` sets the dates and times of a file or a directory, in the
   format of its :ref:`directory entry <api-directory-entries>`. An
   ``fdate`` of 0 keeps the modification date and time, and a ``crdate`` of
   0 keeps the creation date and time.

   :Operation: RIA_OP_UTIME 0x27
   :C proto: rp6502.h
   :param path: Path of a file or a directory.
   :param fdate: Modification date.
   :param ftime: Modification time.
   :param crdate: Creation date.
   :param crtime: Creation time.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


MKDIR
~~~~~

.. c:function:: C int f_mkdir (const char* name)

.. asm:: f_mkdir name: string -> return: int8

   ``f_mkdir()`` creates a directory.

   :Operation: RIA_OP_MKDIR 0x28
   :C proto: rp6502.h
   :param name: Path of the directory to make.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EEXIST, EINVAL, EIO, ENODEV, ENOENT, ENOMEM, ENOSPC


Directories
-----------

OPENDIR
~~~~~~~

.. c:function:: C int f_opendir (const char* name)

.. asm:: f_opendir name: string -> return: int8

   ``f_opendir()`` opens a directory and returns a directory descriptor for it.

   :Operation: RIA_OP_OPENDIR 0x20
   :C proto: rp6502.h
   :param name: Path of a directory.
   :returns: Directory descriptor. -1 on error.
   :errno: EACCES, EINVAL, EIO, EMFILE, ENODEV, ENOENT, ENOMEM


READDIR
~~~~~~~

.. c:function:: C int f_readdir (f_stat_t* dirent, int dirdes)

.. asm:: f_readdir dirdes: uint8 -> return: int8, pop: f_stat_t

   ``f_readdir()`` returns the next :ref:`directory entry
   <api-directory-entries>` of a directory. At the end of the
   directory, it succeeds with an empty ``fname``.

   :Operation: RIA_OP_READDIR 0x21
   :C proto: rp6502.h
   :param dirent: The returned f_stat_t data.
   :param dirdes: Directory descriptor from f_opendir().
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBADF, EINVAL, EIO, ENOENT, ENOMEM


CLOSEDIR
~~~~~~~~

.. c:function:: C int f_closedir (int dirdes)

.. asm:: f_closedir dirdes: uint8 -> return: int8

   ``f_closedir()`` closes a directory descriptor.

   :Operation: RIA_OP_CLOSEDIR 0x22
   :C proto: rp6502.h
   :param dirdes: Directory descriptor from f_opendir().
   :returns: 0 on success. -1 on error.
   :errno: EBADF, EINVAL


TELLDIR
~~~~~~~

.. c:function:: C long f_telldir (int dirdes)

.. asm:: f_telldir dirdes: uint8 -> return: int32

   ``f_telldir()`` returns the read position of a directory descriptor, as
   a location for ``f_seekdir()``.

   :Operation: RIA_OP_TELLDIR 0x23
   :C proto: rp6502.h
   :param dirdes: Directory descriptor from f_opendir().
   :returns: Location. -1 on error.
   :errno: EBADF, EINVAL


SEEKDIR
~~~~~~~

.. c:function:: C int f_seekdir (long loc, int dirdes)

.. asm:: f_seekdir loc: int32, dirdes: uint8 -> return: int8

   ``f_seekdir()`` restores the read position of a directory descriptor to
   a location from ``f_telldir()``.

   :Operation: RIA_OP_SEEKDIR 0x24
   :C proto: rp6502.h
   :param loc: Location from f_telldir().
   :param dirdes: Directory descriptor from f_opendir().
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBADF, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


REWINDDIR
~~~~~~~~~

.. c:function:: C int f_rewinddir (int dirdes)

.. asm:: f_rewinddir dirdes: uint8 -> return: int8

   ``f_rewinddir()`` sets the read position of a directory descriptor to
   the start of the directory.

   :Operation: RIA_OP_REWINDDIR 0x25
   :C proto: rp6502.h
   :param dirdes: Directory descriptor from f_opendir().
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EBADF, EINVAL, EIO, ENODEV, ENOENT


Drives
------

CHDIR
~~~~~

.. c:function:: C int chdir (const char* name)

.. asm:: chdir name: string -> return: int8

   ``chdir()`` changes the current directory. On a host with named drives,
   it also changes the drive.

   :Operation: RIA_OP_CHDIR 0x29
   :C proto: unistd.h
   :param name: Path of the directory to make current.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


.. _api-getcwd:

GETCWD
~~~~~~

.. c:function:: C char* getcwd (char* buf, size_t size)

.. asm:: getcwd -> return: uint8, pop: string

   ``getcwd()`` returns the current directory, as an absolute path that
   starts with its drive, such as ``MSC0:/games``. When the path is longer
   than 255 bytes, as it can be in the directory that the :doc:`emu` was
   started from, ``getcwd()`` fails with ERANGE.

   :Operation: RIA_OP_GETCWD 0x2B
   :C proto: unistd.h
   :param buf: The returned path.
   :param size: Size of ``buf``.
   :returns: In C, ``buf``, or NULL on error. In assembly, the length of the
      path, or -1 on error.
   :errno: EACCES, EINVAL, EIO, ENODEV, ENOENT, ENOMEM, ERANGE


GETLABEL
~~~~~~~~

.. c:function:: C int f_getlabel (const char* drive, char* label)

.. asm:: f_getlabel drive: string -> return: int8, pop: string

   ``f_getlabel()`` returns the volume label of a drive, the name that a
   file manager shows for it, and returns the length of the label.
   ``label`` must hold 12 bytes: 11 and the terminator. A blank label
   comes back as an empty string. The call works on :doc:`pico` USB drives and on
   ``SAVE:`` (see :ref:`Saves <port-save>`). On the :doc:`emu`, it fails
   with ENOSYS on the host's own drives, ``FS:`` or ``A:`` to ``Z:``.

   :Operation: RIA_OP_GETLABEL 0x2D
   :C proto: rp6502.h
   :param drive: Device name of the drive, such as ``MSC0:``.
   :param label: The returned label.
   :returns: Length of the returned label. -1 on error.
   :errno: EINVAL, EIO, ENODEV, ENOSYS


SETLABEL
~~~~~~~~

.. c:function:: C int f_setlabel (const char* name)

.. asm:: f_setlabel name: string -> return: int8

   ``f_setlabel()`` changes the volume label of a drive, the name that a
   file manager shows for it. ``name`` is the device name of the drive
   followed by the new label, such as ``MSC0:GAMES``. A label has at most
   11 characters. The call works on :doc:`pico` USB drives and on ``SAVE:`` (see
   :ref:`Saves <port-save>`). On the :doc:`emu`, it fails with ENOSYS on
   the host's own drives, ``FS:`` or ``A:`` to ``Z:``.

   :Operation: RIA_OP_SETLABEL 0x2C
   :C proto: rp6502.h
   :param name: Device name of the drive, then the label, such as
      ``MSC0:GAMES``.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EINVAL, EIO, ENODEV, ENOSPC, ENOSYS


GETFREE
~~~~~~~

.. c:function:: C int f_getfree (const char* drive, unsigned long* free, unsigned long* total)

.. asm:: f_getfree drive: string -> return: int8, pop: uint32, pop: uint32

   ``f_getfree()`` returns the free space and the total space of a
   drive, in 512-byte blocks. In assembly, the free space comes off the
   XSTACK first, and then the total space.

   :Operation: RIA_OP_GETFREE 0x2E
   :C proto: rp6502.h
   :param drive: Device name of the drive, such as ``MSC0:``.
   :param free: The returned free space.
   :param total: The returned total space.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EINVAL, EIO, ENODEV, ENOENT, ENOMEM


Line Editor
-----------

.. _api-rln-lastkey:

RLN_LASTKEY
~~~~~~~~~~~

.. c:function:: C int ria_rln_lastkey (char* key, unsigned char* action)

.. asm:: ria_rln_lastkey -> return: int8, pop: uint8, pop: string

   ``ria_rln_lastkey()`` returns the last key that the :ref:`line editor
   <term-nonblocking-read-line>` received during a read from ``CON:``,
   and clears it. A key is one character or an escape sequence. A string
   from `RLN_POKE`_ also sets the last key. A key longer than 32 bytes is
   not returned.

   ``action`` is 1 when the line editor handled the key, and 0 when it did
   not. For example, the line editor does not handle Left at the start of
   the line.

   In assembly, the action comes off the XSTACK first, and then the key.

   :Operation: RIA_OP_RLN_LASTKEY 0x30
   :C proto: rp6502.h
   :param key: The returned bytes, with no terminator. ``key`` must hold
      32 bytes.
   :param action: The returned flag.
   :returns: Length of the key sequence. 0 when no key is available or the
      line editor is not reading a line. -1 on error.
   :errno: EINVAL


.. _api-rln-peek:

RLN_PEEK
~~~~~~~~

.. c:function:: C int ria_rln_peek (char* peek, unsigned char* pos)

.. asm:: ria_rln_peek -> return: uint8, pop: uint8, pop: string

   ``ria_rln_peek()`` returns the text in the :ref:`line editor
   <term-nonblocking-read-line>` and the position of the cursor in it. It
   fails with EINVAL when the line editor is not reading a line.

   In assembly, the position comes off the XSTACK first, and then the text.

   :Operation: RIA_OP_RLN_PEEK 0x31
   :C proto: rp6502.h
   :param peek: The returned text. ``peek`` must hold
      ``RIA_ATTR_RLN_LENGTH`` + 1 bytes, 256 at most.
   :param pos: The returned position of the cursor in the text.
   :returns: Length of the text. -1 on error.
   :errno: EINVAL


.. _api-rln-poke:

RLN_POKE
~~~~~~~~

.. c:function:: C int ria_rln_poke (const char* poke)

.. asm:: ria_rln_poke poke: string -> return: int8

   ``ria_rln_poke()`` types a string into the :ref:`line editor
   <term-nonblocking-read-line>`, as if the user typed it, in overwrite
   mode. When the line editor is not reading a line, the poke starts one,
   as the first ``read()`` of ``CON:`` does, and the string goes in before
   anything that the user typed ahead. It fails with EBUSY while a line
   that has ended waits for the program to read it, and after the input
   of the console has ended.

   A control byte, 0x00 to 0x1F, ends the line and discards the rest of
   the string. So a poke that starts with a control byte while no line is
   being read starts a line and ends it at once, before the user types
   anything. An empty string sends 0x00. ESC (``\33``) is the
   exception: it starts an escape sequence, which must end within the same
   string. A poke never lands in the middle of a key that the user is
   typing. When ``RIA_ATTR_RLN_LENGTH`` is 2 or more, the line editor
   shows the byte that ends the input at the cursor in caret notation,
   ``^@`` to ``^_``, but does not put it in the text. CR (``\r``) shows
   nothing.

   :Operation: RIA_OP_RLN_POKE 0x32
   :C proto: rp6502.h
   :param poke: String to send to the line editor, with a length of at
      most 512 in C, or 255 in assembly.
   :returns: 0. -1 on error.
   :errno: EBUSY, EINVAL


Time
----

TIME_GET
~~~~~~~~

.. c:function:: C time_t time (time_t *timep)

.. asm:: time -> return: int8, pop: int64

   ``time()`` returns the current time in seconds since the Unix epoch,
   1970-01-01T00:00:00Z. llvm-mos has 64-bit integers, and its ``time_t``
   is a ``long long``. cc65 has integers of at most 32 bits, so its
   ``time_t`` is an ``unsigned long``, and its ``time()`` fails with
   ERANGE when the seconds do not fit. A cc65 program keeps all 64 bits
   when it leaves the time on the XSTACK, as `Chaining API Calls`_ describes.

   :Operation: RIA_OP_TIME_GET 0x3F
   :C proto: time.h
   :returns: In C, the current time, or -1 on error. In assembly, 0, or -1 on
      error.
   :errno: EINVAL, ERANGE


TIME_SET
~~~~~~~~

.. c:function:: C int time_set (long long time)

.. asm:: time_set time: int64 -> return: int8

   ``time_set()`` sets the clock, in seconds since the Unix epoch. Only
   an :doc:`pico` can set its clock. On other machines the call fails
   with EACCES. llvm-mos passes all 64 bits. cc65 has integers of at most
   32 bits, so it declares ``time`` as an ``unsigned long``, and a cc65
   program can set only the years 1970 to 2106.

   :Operation: RIA_OP_TIME_SET 0x3E
   :C proto: rp6502.h
   :param time: Seconds since 1970-01-01T00:00:00Z.
   :returns: 0 on success. -1 on error.
   :errno: EACCES, EINVAL


GMTIME
~~~~~~

.. c:function:: C struct tm *gmtime (const time_t *timep)

.. asm:: gmtime time: int64 -> return: int8, pop: tm

   ``gmtime()`` converts seconds since the Unix epoch to broken-down time
   in UTC. The ``struct tm`` has this layout:

   .. code-block:: c

      struct tm {
         int16_t tm_sec;   /* 0-61 */
         int16_t tm_min;   /* 0-59 */
         int16_t tm_hour;  /* 0-23 */
         int16_t tm_mday;  /* 1-31 */
         int16_t tm_mon;   /* 0-11 */
         int16_t tm_year;  /* years since 1900 */
         int16_t tm_wday;  /* 0-6, Sunday = 0 */
         int16_t tm_yday;  /* 0-365 */
         int16_t tm_isdst; /* >0 DST, 0 no DST, <0 unknown */
      };

   :Operation: RIA_OP_GMTIME 0x3A
   :C proto: time.h
   :returns: In C, a pointer to a static struct tm, or NULL on error. In
      assembly, 0, or -1 on error.
   :errno: EINVAL, ERANGE


LOCALTIME
~~~~~~~~~

.. c:function:: C struct tm *localtime (const time_t *timep)

.. asm:: localtime time: int64 -> return: int8, pop: tm

   ``localtime()`` converts seconds since the Unix epoch to local
   broken-down time, in the time zone of the machine. On an :doc:`pico`,
   the time zone is a :ref:`setting <pico-settings>` of the monitor.

   :Operation: RIA_OP_LOCALTIME 0x3B
   :C proto: time.h
   :returns: In C, a pointer to a static struct tm, or NULL on error. In
      assembly, 0, or -1 on error.
   :errno: EINVAL, ERANGE


MKTIME
~~~~~~

.. c:function:: C time_t mktime (struct tm *timep)

.. asm:: mktime tm: tm -> return: int8, pop: int64

   ``mktime()`` converts local broken-down time to seconds since the Unix
   epoch.

   :Operation: RIA_OP_MKTIME 0x3C
   :C proto: time.h
   :returns: In C, seconds since the Unix epoch, or -1 on error. In assembly,
      0, or -1 on error.
   :errno: EINVAL, ERANGE


STRFTIME
~~~~~~~~

.. c:function:: C size_t strftime (char *buf, size_t bufsize, const char *format, const struct tm *tm)

.. asm:: strftime tm: tm, format: string -> return: int16, pop: string

   ``strftime()`` formats a broken-down time as a string. Every member of
   the ``struct tm`` must be in range, as `GMTIME`_ and `LOCALTIME`_
   return it.

   This gets the local time as text, such as ``15:07``:

   .. tab:: C

      .. code-block:: c

         char text[6];
         time_t now = time(NULL);
         strftime(text, sizeof(text), "%H:%M", localtime(&now));

   .. tab:: ASM

      .. code-block:: rp6asm

                 time
                 localtime
                 strftime "%H:%M"
                 xstack_pop text         ; 5 characters, and no 0

   `Chaining API Calls`_ describes how the assembly works.

   ``%z %Z`` follow the time zone of the machine, and ``%a %A %b %B %c %p
   %r %x %X`` follow its locale. On an :doc:`pico`, the locale and the
   time zone are :ref:`settings <pico-settings>` of the monitor. The
   :doc:`emu` uses the locale and the time zone of the computer that runs
   it. The :doc:`web` and the :doc:`fpga` use the C locale, in English.
   The format and the result are code page text.

   Every machine has the same conversions, which are these. The ones
   marked \* are not in C99.

   .. list-table::
      :widths: 12 88
      :header-rows: 1

      * - Conversion
        - Result
      * - ``%a %A``
        - The day of the week, short and whole: ``Sun``, ``Sunday``.
      * - ``%b %h %B``
        - The month, short and whole: ``Sep``, ``September``.
      * - ``%c``
        - The date and time in the locale's form.
      * - ``%C``
        - The century: the year without its last two digits.
      * - ``%d %e``
        - The day of the month, ``01`` to ``31``, padded with a zero
          or with a space.
      * - ``%D``
        - ``%m/%d/%y``.
      * - ``%F``
        - ``%Y-%m-%d``.
      * - ``%g %G``
        - The year of the ISO 8601 week, as two digits and whole.
      * - ``%H %I``
        - The hour, ``00`` to ``23`` and ``01`` to ``12``.
      * - ``%k %l`` \*
        - ``%H`` and ``%I`` padded with a space.
      * - ``%j``
        - The day of the year, ``001`` to ``366``.
      * - ``%m``
        - The month, ``01`` to ``12``.
      * - ``%M``
        - The minute, ``00`` to ``59``.
      * - ``%n %t``
        - A newline and a tab.
      * - ``%p``
        - AM or PM in the locale's words.
      * - ``%P`` \*
        - ``%p`` in lower case.
      * - ``%r``
        - The time on a 12-hour clock in the locale's form.
      * - ``%R``
        - ``%H:%M``.
      * - ``%s`` \*
        - The seconds since 1970, read from the date as `MKTIME`_ reads
          it.
      * - ``%S``
        - The second, ``00`` to ``60``.
      * - ``%T``
        - ``%H:%M:%S``.
      * - ``%u %w``
        - The day of the week as a number: ``1`` to ``7`` from Monday,
          and ``0`` to ``6`` from Sunday.
      * - ``%U %W``
        - The week of the year, ``00`` to ``53``, with weeks from Sunday
          and from Monday.
      * - ``%V``
        - The ISO 8601 week, ``01`` to ``53``.
      * - ``%x %X``
        - The date, and the time, in the locale's form.
      * - ``%y %Y``
        - The year, as two digits and whole.
      * - ``%z``
        - The offset from UTC: ``-0800``.
      * - ``%Z``
        - The time zone's name.
      * - ``%%``
        - A percent sign.

   A flag after the ``%`` changes the padding of a number \*: ``-`` for
   none, ``_`` for spaces, and ``0`` for zeros, so ``%-d`` is ``5`` where
   ``%d`` is ``05``. The ``%E`` and ``%O`` modifiers have no effect.
   Anything else after a ``%`` is copied as it is.

   :Operation: RIA_OP_STRFTIME 0x3D
   :C proto: time.h
   :returns: Length of the result. 0 when the result is empty or does not fit.
      On error, 0 in C, or -1 in assembly.
   :errno: EINVAL


ASCTIME
~~~~~~~

.. c:function:: C char* asctime (const struct tm* tm)
                C char* ctime (const time_t* timep)

   ``asctime()`` and ``ctime()`` return the time in the English form of C,
   such as ``Sun Sep 16 01:03:52 1973``, in any locale.

   :C proto: time.h
   :returns: Pointer to a static string. NULL on error.
   :errno: EINVAL, ERANGE


Attributes
----------

ATTR_GET
~~~~~~~~

.. c:function:: C long ria_attr_get (unsigned char id)

.. asm:: ria_attr_get id: uint8 -> return: int32

   ``ria_attr_get()`` returns the value of a RIA attribute. It fails with
   EINVAL for an unknown ID. `RIA Attributes`_ lists the attributes.

   :Operation: RIA_OP_ATTR_GET 0x0A
   :C proto: rp6502.h
   :param id: Attribute ID. One of the ``RIA_ATTR_*`` constants.
   :returns: The value. -1 on error.
   :errno: EINVAL


ATTR_SET
~~~~~~~~

.. c:function:: C int ria_attr_set (long val, unsigned char id)

.. asm:: ria_attr_set val: int32, id: uint8 -> return: int8

   ``ria_attr_set()`` sets the value of a RIA attribute. It fails with
   EINVAL for an unknown ID, for a read-only attribute, and for a value
   outside the range of the attribute. This runs the 6502 at 4 MHz:

   .. tab:: C

      .. code-block:: c

         ria_attr_set(4000, RIA_ATTR_PHI2_KHZ);

   .. tab:: ASM

      .. code-block:: rp6asm

                 ria_attr_set #4000, #RIA_ATTR_PHI2_KHZ

   :Operation: RIA_OP_ATTR_SET 0x0B
   :C proto: rp6502.h
   :param val: New value.
   :param id: Attribute ID. One of the ``RIA_ATTR_*`` constants.
   :returns: 0 on success. -1 on error.
   :errno: EINVAL


Registers
---------

SPIN
~~~~

.. c:function:: C int ria_spin (void)

   ``ria_spin()`` is ``JSR RIA_SPIN``, which `Application Binary
   Interface`_ describes. It waits until the running API call finishes.
   It returns with A and X loaded from ``RIA_A`` and ``RIA_X``.

   :C proto: rp6502.h


DROP
~~~~

.. c:function:: C void ria_drop (void)

.. asm:: xstack_drop

   ``ria_drop()`` empties the XSTACK. A program uses it to discard data that a
   call returned, with one instruction instead of a loop of pops. It is
   ``STZ RIA_OP``, and the only API call that does not need a `SPIN`_.

   :Operation: RIA_OP_DROP_XSTACK 0x00
   :C proto: rp6502.h


VSYNC
~~~~~

.. c:function:: C unsigned char ria_vsync (void)

   ``ria_vsync()`` returns the VSYNC register, which is ``RIA_VSYNC`` in
   assembly. The register increments every 1/60 second while the :doc:`vga`
   is connected.

   :C proto: rp6502.h


.. _api-irq:

IRQ
~~~

.. c:function:: C unsigned char ria_irq_read (void)
                C void ria_irq_write (unsigned char mask)

   The RIA can interrupt the 6502 on three events:

   - ``RIA_IRQ_VSYNC``, bit 7, at each increment of the `VSYNC`_ register.
   - ``RIA_IRQ_SIGINT``, bit 6, when a terminal of the :ref:`console
     manifold <term-console-manifold>` sends Ctrl-C.
   - ``RIA_IRQ_OP``, bit 5, when an API call finishes. `EXIT`_
     and `DROP`_ do not count. Turn this interrupt on before you begin
     making calls.

   ``ria_irq_write()`` enables the interrupt of each event whose bit is 1
   in ``mask``, and disables the others. For example,
   ``ria_irq_write(RIA_IRQ_VSYNC)`` enables VSYNC only. The first
   interrupt comes from an event after the write. A ROM starts with all
   interrupts disabled.

   An interrupt handler calls ``ria_irq_read()`` to learn which events
   happened. ``ria_irq_read()`` returns a 1 in the bit of each event that
   happened, enabled or not, and clears the bits. The read ends the
   interrupt request.

   :C proto: rp6502.h
   :param mask: The interrupts to enable.


.. _api-directory-entries:

Directory Entries
=================

`STAT`_ and `READDIR`_ return a directory entry in an ``f_stat_t``, which
``rp6502.h`` defines:

.. code-block:: c

   typedef struct {
      unsigned long fsize;
      unsigned fdate;
      unsigned ftime;
      unsigned crdate;
      unsigned crtime;
      unsigned char fattrib;
      char altname[12 + 1];
      char fname[255 + 1];
   } f_stat_t;

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Member
     - Description
   * - ``fsize``
     - The size of the file in bytes. 0 for a directory.
   * - ``fdate``, ``ftime``
     - The date and the time of the last modification. On a FAT drive, a
       directory keeps the date and the time of its creation here.
   * - ``crdate``, ``crtime``
     - The date and the time of the creation. 0 when the drive does not
       store them.
   * - ``fattrib``
     - The attributes, in the bits below.
   * - ``altname``
     - The short 8.3 name, such as ``NOTES~1.TXT``, where the drive has
       one. Empty otherwise.
   * - ``fname``
     - The name.

A date and a time are each 16 bits, in the format of FAT:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Bits
     - Date
   * - 15-9
     - Year, from 1980 (0 to 127)
   * - 8-5
     - Month (1 to 12)
   * - 4-0
     - Day (1 to 31)

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Bits
     - Time
   * - 15-11
     - Hour (0 to 23)
   * - 10-5
     - Minute (0 to 59)
   * - 4-0
     - Second, divided by 2 (0 to 29)

The attributes are these bits of ``fattrib``:

.. list-table::
   :widths: 10 20 70
   :header-rows: 1

   * - Bit
     - Attribute
     - Meaning
   * - 0x01
     - Read Only
     - The file cannot be written or removed.
   * - 0x02
     - Hidden
     - Marks an entry to leave out of a normal listing.
   * - 0x04
     - System
     - Marks an entry of an operating system.
   * - 0x10
     - Directory
     - The entry is a directory.
   * - 0x20
     - Archive
     - Marks a file that changed since a backup program cleared this
       bit. A machine sets it when it creates or writes a file.


.. _api-ria-attributes:

RIA Attributes
==============

Each RIA attribute has a value from 0 to 0x7FFFFFFF.
:c:func:`ria_attr_get` returns the value of an attribute, and
:c:func:`ria_attr_set` sets it.

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - ID / Name
     - Description
   * - | 0x00
       | ``RIA_ATTR_ERRNO_OPT``
     - The C runtime sets this attribute, so a C program does not use it.
       An assembly program that reads ``RIA_ERRNO`` sets it as `Errno
       Translations`_ describes.
   * - | 0x01
       | ``RIA_ATTR_PHI2_KHZ``
     - The clock speed of the 6502, in kHz. Set it to a value from 100 to
       8000 to change the speed. On an :doc:`pico`, a set rounds the speed
       up, so get the attribute after a set to learn the speed.
   * - | 0x02
       | ``RIA_ATTR_CODE_PAGE``
     - The OEM code page of the filesystem, the console, and the built-in
       font of the :doc:`vga`. Set it to 437, 720, 737, 771, 775, 850,
       852, 855, 857, 860, 861, 862, 863, 864, 865, 866, or 869.
   * - | 0x03
       | ``RIA_ATTR_RLN_LENGTH``
     - The maximum number of characters that the user can type into a
       line of the :ref:`line editor <term-nonblocking-read-line>`, from
       0 to 255. It is 254 after a reset of the 6502. With 0, the user can
       enter only a blank line.
   * - | 0x04
       | ``RIA_ATTR_LRAND``
     - Read-only. A random number from 0 to 0x7FFFFFFF. A program can use
       it directly, or seed ``rand()`` with
       ``srand(ria_attr_get(RIA_ATTR_LRAND))``.
   * - | 0x05
       | ``RIA_ATTR_BEL``
     - Set it to 0 to silence the bell of the VGA terminal, which rings when
       a program prints BEL (``\a``). Set it to 1 to turn it back on.
   * - | 0x06
       | ``RIA_ATTR_LAUNCHER``
     - Set it to 1 to register the running ROM as the launcher, and to 0
       to clear the registration. A get returns 1 while any ROM is the
       launcher. `Launcher`_ describes how a launcher works.
   * - | 0x07
       | ``RIA_ATTR_EXIT_CODE``
     - Read-only. The exit code of the last ROM that exited, 0 to 65535,
       for a launcher to test. ``exit(-1)`` reads back as 65535.
   * - | 0x08
       | ``RIA_ATTR_SIGINT``
     - Read-only. 1 after the user presses Ctrl-C on a terminal, even
       while the input before the Ctrl-C is still unread. A get clears it.
       It is the SIGINT bit of `IRQ`_.
   * - | 0x09
       | ``RIA_ATTR_RLN_CAPS``
     - Compatibility for programs from 8-bit systems that had no lower
       case. Set it to 1 to change the letters that the user types into
       the line editor to upper case, or to 2 to invert their case.
   * - | 0x0A
       | ``RIA_ATTR_RLN_WIDTH``
     - The width of the terminal, in columns. The line editor uses it, and a
       program that fits its output to the terminal can read it. It is the
       width of the VGA terminal until a program sets it. Set it to a width
       from 2 to 255 when the user types on another terminal, such as a USB
       serial terminal, or to 0 to use the width of the VGA terminal again.
   * - | 0x0B
       | ``RIA_ATTR_RLN_HEIGHT``
     - The height of the terminal, in rows. The line editor uses it, and a
       program that fits its output to the terminal can read it. It is the
       height of the VGA terminal until a program sets it. Set it to a height
       from 1 to 255 when the user types on another terminal, such as a USB
       serial terminal, or to 0 to use the height of the VGA terminal again.
   * - | 0x0C
       | ``RIA_ATTR_RLN_SUPPRESS_NL``
     - Set it to 1 for a program that draws a form. Whatever ends the line,
       such as the user pressing Enter, then leaves the cursor on the row of
       the field, so a field on the last row does not scroll the terminal.
       The line that the program reads still ends with ``\n``.
   * - | 0x0D
       | ``RIA_ATTR_TERM_QUIET``
     - Set it to 1 to turn off the replies of the VGA terminal to
       :ref:`reports <term-reports>`.
   * - | 0x0E
       | ``RIA_ATTR_PCM_UNDERRUNS``
     - Read-only. The times the buffer of the :ref:`PCM <ria-pcm>` device
       ran dry since the last get, up to 0x7FFFFFFF. A get clears it, and
       so does opening the device.
   * - | 0x0F
       | ``RIA_ATTR_OPL_OVERRUNS``
     - Read-only. The writes to the :ref:`OPL2 <ria-opl2>` that came too
       fast for its queue and were dropped, since the last get, up to
       0x7FFFFFFF. A get clears it, and so does mapping the OPL2.
   * - | 0x10
       | ``RIA_ATTR_CLK_RUN_MS``
     - Read-only. The time that the 6502 has run since the release of
       reset, in milliseconds. It wraps about every 24.9 days. This is the
       C ``clock()``, which has a ``CLOCKS_PER_SEC`` of 1000.
   * - | 0x11
       | ``RIA_ATTR_CLK_RUN_CS``
     - Read-only. The run time of the 6502 in 1/100 seconds. It wraps
       about every 249 days.
   * - | 0x12
       | ``RIA_ATTR_CLK_RUN_DS``
     - Read-only. The run time of the 6502 in 1/10 seconds. It wraps
       about every 6.8 years.
   * - | 0x13
       | ``RIA_ATTR_CLK_RUN_S``
     - Read-only. The run time of the 6502 in seconds. It wraps about
       every 68 years.


.. _api-launcher:

Launcher
========

A ROM is the whole state of the machine as it comes out of reset, like a
cartridge, so a ROM that starts replaces whatever ran before. A ROM also
takes arguments through `ARGV`_ and returns an exit code through
`EXIT`_, like a program. A launcher puts the two together: it is a ROM
that starts other ROMs with `EXEC`_, and runs again when each one exits.
A menu for an anthology of games works this way. So does a shell that
runs a compiler, a linker, and a packager, and stops when a step fails.

To write a launcher:

#. Set ``RIA_ATTR_LAUNCHER`` to 1 with :c:func:`ria_attr_set`.
#. Start a ROM with `EXEC`_, with its arguments.
#. When that ROM exits, the launcher runs again from the start, with only
   its own path in ``argv``. ``RIA_ATTR_EXIT_CODE`` holds the exit code
   of the ROM that exited.

The launcher starts fresh each time, with every file closed and the
console on 0, 1, and 2, so it keeps anything that it needs between runs in
a file, such as the next step of a shell. The
registration clears when the launcher itself exits. When a ROM that the
launcher starts does not load, the RIA prints the error on the console,
and the launcher does not run again.

A menu works best when every game in it has a way to exit, such as an
Exit item in its menu. On a keyboard, Alt-F4 also exits the running ROM as
``exit(-1)`` does, so the launcher runs again and reads 65535 from
``RIA_ATTR_EXIT_CODE``. In the launcher itself, Alt-F4 is an ordinary key.


Application Binary Interface
============================

Every API call goes through the RIA registers. The C libraries and the macros
of :doc:`rp6asm` do what this section describes, so only a program that makes a
call itself needs it. The calling convention is based on `cc65 fastcall
<https://cc65.github.io/doc/cc65-intern.html>`__: the last argument goes in
registers, and the arguments before it go on a stack.

.. _api-call:

Making an API Call
------------------

The ``ASM`` declaration of a call gives the size and the order of all that it
takes and returns. An API call takes five steps:

#. Push each argument except the last to the extended stack (XSTACK) of
   the RIA, from left to right. A write of ``RIA_XSTACK`` pushes a byte.
   Push the last byte of each argument first, which is the high byte of a
   number.
#. Put the last argument in ``RIA_A`` for 8 bits, in ``RIA_A`` and
   ``RIA_X`` for 16 bits, or in ``RIA_A``, ``RIA_X``, and ``RIA_SREG``
   for 32 bits. A string, a ``push``, and a number of 64 bits go on the XSTACK
   even when they are last.
#. Store the operation ID in ``RIA_OP``. The call starts at once. In RP6ASM,
   the ID is ``op`` of the macro, as in ``ria_attr_set.op``. The include files
   of cc65 and llvm-mos have a constant for each ID, such as
   ``RIA_OP_ATTR_SET``.
#. ``jsr RIA_SPIN``. It returns when the call finishes, with the return
   value in A and X. The high 16 bits of a 32-bit return value are in
   ``RIA_SREG``.
#. Before the next call, pop any data that the call returned on the
   XSTACK with reads of ``RIA_XSTACK``, or discard it with
   ``stz RIA_OP``, as `DROP`_ describes.

This call of ``ria_attr_set`` runs the 6502 at 4 MHz:

.. code-block:: rp6asm
   :caption: RP6ASM

           lda #>4000
           sta RIA_XSTACK
           lda #<4000
           sta RIA_XSTACK
           lda #RIA_ATTR_PHI2_KHZ
           sta RIA_A
           lda #ria_attr_set.op
           sta RIA_OP
           jsr RIA_SPIN
           bmi failed

``xreg`` is the only call that differs. Its last value goes on the XSTACK too,
16 bits like the ones before it, and ``RIA_A`` and ``RIA_X`` carry nothing.
Its operation ID is $01.

``val`` is an ``int32``, but 4000 fits in 16 bits, so the example pushes only
two bytes, as `Short Stacking`_ describes.

When a call fails, ``RIA_A``, ``RIA_X``, and ``RIA_SREG`` hold -1,
``RIA_ERRNO`` holds the errno, and the XSTACK is empty, so there is
nothing to pop. A call changes ``RIA_SREG`` only when it returns 32 bits
or fails.

A return value of 8 bits is all in A, and X is 0. The exception is a failure,
where X is $FF.

``RIA_SPIN`` is a short program in the RIA registers, and the RIA changes
the program as the call runs:

.. code-block:: text

   FFF1: bra $??    ; RIA_BUSY: -2 or 0
   FFF3: lda #$??   ; RIA_A
   FFF5: ldx #$??   ; RIA_X
   FFF7: rts

``RIA_BUSY`` is the offset of the ``bra``. While the call runs, it is -2, and
the ``bra`` branches to itself. When the call finishes, it is 0, and the
program goes on to load A and X. X is loaded last, so when ``RIA_SPIN``
returns, flag N is the top bit of X, and ``bmi`` branches on an error. The top
bit of a 32-bit return value is in ``RIA_SREG+1`` instead.

To do other work while a call runs, poll ``RIA_BUSY`` in place of
``jsr RIA_SPIN``, as `XRAM Transfers`_ shows.

Short Stacking
--------------

Only the first argument that a program pushes can be shorter than its
type, and only when the value fits. For this reason, ``offset`` is the
first argument of `LSEEK`_:

.. asm:: f_lseek offset: int32, whence: int8, fildes: uint8 -> return: int32
   :no-link:
   :no-contents-entry:

Push an offset that fits in 16 bits as two bytes in place of four. The
RIA extends a short signed argument with its sign, so two bytes carry
-32768 to 32767, and it fills a short unsigned argument with zeros.

.. warning::

   Size a short push by the signed range. An offset of 200 pushed as the
   single byte 0xC8 arrives as -56, because the top bit of 0xC8 is the
   sign. Push 0x00 and then 0xC8 to send 200.

Strings and Structures
----------------------

The RIA cannot read or write 6502 RAM, so strings, structures, and
buffers go on the XSTACK, up to 512 bytes for each call. The first byte is on
top, so push the data from its last byte to its first. What a call returns
comes off the XSTACK from its first byte to its last.

A path has a length of at most 255. A string ends with a 0, which is pushed
first. When a string is the first thing on the XSTACK, a program may leave out
the 0, because a pop from the empty XSTACK returns 0. A string that is pushed
on top of other data, such as the new name of `RENAME`_ or the format of
`STRFTIME`_, needs its 0.

A returned string comes without the 0, except inside a structure, such as
``f_stat_t`` or the argv data. A call that returns data of variable size
returns its length in bytes. The length does not include data of fixed size,
such as a structure or the position byte of `RLN_PEEK`_.

`WRITE_XSTACK`_ takes the number of bytes from the size of the data on the
XSTACK, so there is no argument for it.

XRAM Transfers
--------------

`READ_XRAM`_ and `WRITE_XRAM`_ move data between a file and XRAM without
passing it through 6502 RAM. They work like DMA: start a transfer, and
the 6502 is free to do other work while it runs.

An :doc:`pico` moves up to 1 MB per second, and most other machines are
faster. Even well below that speed, all 64 KB of XRAM loads several times
per second, with no wait states for the 6502. READ_XRAM and WRITE_XRAM
are why the Picocomputer 6502 has no paged memory: data moves between
storage and XRAM fast enough that paged memory is not worth its cost and
complication.

A program does not have to wait for a transfer. It can start one, go on
with its other work, and check ``RIA_BUSY`` each time through its main
loop. Bit 7 of ``RIA_BUSY`` is 1 while the transfer runs. This starts to read
16 KB into XRAM at ``picture``:

.. code-block:: rp6asm
   :caption: RP6ASM

           lda #>picture           ; xaddr
           sta RIA_XSTACK
           lda #<picture
           sta RIA_XSTACK
           lda #>$4000             ; count
           sta RIA_XSTACK
           stz RIA_XSTACK
           lda fd                  ; fildes
           sta RIA_A
           lda #read_xram.op
           sta RIA_OP

   loop:   bit RIA_BUSY
           bpl done
           jsr play_music          ; other work
           bra loop

The C functions and the macros ``read_xram`` and ``write_xram`` wait for the
transfer to finish. To transfer in the background from C, set up the call
with ``RIA.xstack``, ``RIA.a``, and ``RIA.op``, and test
``RIA.busy & 0x80``.

Chaining API Calls
------------------

Some calls return data on the XSTACK that another call takes as its
argument. Make the second call without popping the data first, and the
data goes straight from one call to the next. This prints the date and the
time:

.. code-block:: rp6asm
   :caption: RP6ASM

           time
           localtime
           strftime "%A, %B %d, %Y, %H:%M:%S%n"
           write_xstack #STDOUT

``time`` leaves the seconds on the XSTACK, where ``localtime`` takes them and
leaves a ``tm``. ``strftime`` takes the ``tm`` and leaves the text, which
``write_xstack`` writes.

A C program can chain calls when it makes them itself. A program that copies a
file this way needs no buffer for the data:

.. code-block:: C

   #include <rp6502.h>

   #pragma optimize (push, off) // for cc65
   int copy(int src, int dst)
   {
       int n;
       for (;;)
       {
           RIA.xstack = 0x02;            // count: 512, high byte first
           RIA.xstack = 0x00;
           RIA.a = src;
           RIA.op = RIA_OP_READ_XSTACK;  // read a block onto the XSTACK
           n = ria_spin();
           if (n <= 0)
               return n;                 // 0 at the end of the file
           RIA.a = dst;
           RIA.op = RIA_OP_WRITE_XSTACK; // write the block from the XSTACK
           if (ria_spin() != n)
               return -1;
       }
   }
   #pragma optimize (pop)

A cc65 program needs a chain of time calls to keep all 64 bits of the time,
because its 32-bit ``time_t`` cannot hold them. It makes the calls of
`TIME_GET`_ and `LOCALTIME`_ and leaves their data on the XSTACK. Then it
pushes the format with its 0, calls `STRFTIME`_, and pops as many bytes as
that call returns.

Any call that returns seconds, `TIME_GET`_ or `MKTIME`_, chains into
`GMTIME`_, `LOCALTIME`_, or `TIME_SET`_. Any call that returns a
``struct tm``, `GMTIME`_ or `LOCALTIME`_, chains into `MKTIME`_ or
`STRFTIME`_.


.. _api-errno:

Errno Translations
==================

``errno`` in C is ``RIA_ERRNO``, the register that a failed API call
sets. cc65 and llvm-mos give the errno names different numbers, so
``RIA_ATTR_ERRNO_OPT`` selects the numbers that ``RIA_ERRNO`` uses: 1
for cc65, or 2 for llvm-mos. In a C program, the C runtime has already
selected the numbers of its compiler before ``main()`` starts. An
assembly program must select them itself. RP6ASM has the numbers of llvm-mos:

.. code-block:: rp6asm
   :caption: RP6ASM

           ria_attr_set #2, #RIA_ATTR_ERRNO_OPT

Until then, the option is 0, and every failed API call sets ``RIA_ERRNO`` to
$FFFF.

cc65 has no EDOM or EILSEQ, so a cc65 program gets EUNKNOWN, 18, in
their place.

.. list-table::
   :header-rows: 1
   :widths: 34 33 33

   * -
     - cc65
     - llvm-mos
   * - option
     - 1
     - 2
   * - ENOENT
     - 1
     - 2
   * - ENOMEM
     - 2
     - 12
   * - EACCES
     - 3
     - 13
   * - ENODEV
     - 4
     - 19
   * - EMFILE
     - 5
     - 24
   * - EBUSY
     - 6
     - 16
   * - EINVAL
     - 7
     - 22
   * - ENOSPC
     - 8
     - 28
   * - EEXIST
     - 9
     - 17
   * - EAGAIN
     - 10
     - 11
   * - EIO
     - 11
     - 5
   * - EINTR
     - 12
     - 4
   * - ENOSYS
     - 13
     - 38
   * - ESPIPE
     - 14
     - 29
   * - ERANGE
     - 15
     - 34
   * - EBADF
     - 16
     - 9
   * - ENOEXEC
     - 17
     - 8
   * - EDOM
     - 18
     - 33
   * - EILSEQ
     - 18
     - 84
   * - EUNKNOWN
     - 18
     - 85


Host Error Codes
================

Every library and every operating system has its own error codes. The
RIA maps them to the errno names that cc65 and llvm-mos both have. The
table shows the littlefs codes without their ``LFS_ERR_`` prefix, and
the Windows codes without their ``ERROR_`` prefix. A code that is not in
the table becomes ``EIO``.

.. list-table::
   :header-rows: 1
   :widths: 14 22 20 20 24

   * -
     - FatFs
     - littlefs
     - POSIX
     - Windows
   * - ENOENT
     - FR_NO_FILE, FR_NO_PATH
     - NOENT, NOTDIR
     - ENOENT, ENOTDIR
     - FILE_NOT_FOUND, PATH_NOT_FOUND, NO_MORE_FILES, DIRECTORY
   * - EACCES
     - FR_DENIED, FR_WRITE_PROTECTED
     - ISDIR
     - EACCES, EPERM, EROFS, EISDIR
     - ACCESS_DENIED, WRITE_PROTECT
   * - EINVAL
     - FR_INVALID_NAME, FR_INVALID_PARAMETER
     - INVAL, NAMETOOLONG
     - EINVAL, ENAMETOOLONG
     - FILENAME_EXCED_RANGE, INVALID_NAME, INVALID_PARAMETER, NEGATIVE_SEEK
   * - ENODEV
     - FR_NOT_READY, FR_INVALID_DRIVE, FR_NOT_ENABLED, FR_NO_FILESYSTEM
     -
     - ENODEV, ENXIO, EXDEV
     - NOT_READY, BAD_UNIT, INVALID_DRIVE, NOT_SAME_DEVICE
   * - ENOSPC
     - FR_NO_SPACE
     - FBIG, NOSPC
     - ENOSPC, EFBIG, EDQUOT
     - DISK_FULL, HANDLE_DISK_FULL, DISK_QUOTA_EXCEEDED, CANNOT_MAKE, FILE_TOO_LARGE
   * - EEXIST
     - FR_EXIST, FR_NOT_EMPTY
     - EXIST, NOTEMPTY
     - EEXIST, ENOTEMPTY
     - ALREADY_EXISTS, FILE_EXISTS, DIR_NOT_EMPTY
   * - EMFILE
     - FR_TOO_MANY_OPEN_FILES
     -
     - EMFILE, ENFILE
     - TOO_MANY_OPEN_FILES
   * - ENOMEM
     - FR_NOT_ENOUGH_CORE
     - NOMEM
     - ENOMEM
     - NOT_ENOUGH_MEMORY, OUTOFMEMORY
   * - EBUSY
     - FR_LOCKED
     -
     - EBUSY, ETXTBSY
     - BUSY, PIPE_BUSY, SHARING_VIOLATION, LOCK_VIOLATION
   * - EBADF
     - FR_INVALID_OBJECT
     - BADF
     - EBADF
     - INVALID_HANDLE
   * - EAGAIN
     - FR_TIMEOUT
     -
     - EAGAIN
     -
   * - EINTR
     -
     -
     - EINTR
     - OPERATION_ABORTED
   * - ESPIPE
     -
     -
     - ESPIPE
     -
   * - ERANGE
     -
     -
     - ERANGE
     -
   * - EIO
     - FR_DISK_ERR, FR_INT_ERR, FR_MKFS_ABORTED
     - IO, CORRUPT, NOATTR
     - EIO
     -
