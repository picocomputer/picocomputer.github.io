# Picocomputer Manual

The manual is the Sphinx reStructuredText in `source/`. Write it for
engineers and programmers, in plain language. The manual talks to a
person. Write each passage the way you would explain it to that person.

## Write for a person

**Most important rule:** Write for a person - a person learning about the
machine or referencing the manual.

**Answer the reader's questions, in order.** A section answers three
questions for the person who arrives at it, in this order:

1. What is this?
2. Why would I want it?
3. How do I use it?

The first sentence answers the first question for a person who has never
heard of the thing. Start from what the reader is trying to do, not from
how the system works.

**Leave out what is not a thing.** Do not name a problem, a limit, or a
technique that the reader does not have to deal with. Naming it tells the
reader that it matters. A place where the machine does not do what the
standard or the reader expects is a thing: say it.

**Test every sentence.** The rules apply to every sentence of the section,
not only to the sentences that changed. A correction from the owner is a
rule for the whole manual, not a fix for one sentence. Check each claim
against the source before writing it.

**Edit the passage, not the sentence.** Before any change, read the
section from its start, as the person who arrives there.

**Test each passage.** Before you report a change, read the section from
its heading as a person reading the manual.

## Procedure

The default of an agent is the smallest change that satisfies the last
instruction. That default is always wrong. Do these steps for every
section, every time, before you report it:

1. Read this file again. The rules fade during a long session.
2. Read the whole section from its heading, as its reader.
3. Test every sentence. Does the reader need it? Is it true in the
   source? Is it how a person would say it? Fix or cut each one that
   fails.
4. Check that the section opens with what the thing is, why the reader
   would want it, and how to use it.
5. When the owner corrects one thing, work out the rule behind it. Find
   every other place in the section that breaks the same rule, and fix
   those too before you reply.
6. Report with a link to the lines and one line of text.

## Rules

**Plain speech.** Write it the way a person says it. Do not count what does
not need counting: "The download is `basic.sav`", not "The download is one
file, `basic.sav`". Do not write "each" or "every one of" where a plain plural
does the job: "Programs are saved as plain text", not "Each program is plain
text".

**Serial comma.** Put a comma before the "and" or "or" that ends a list
of three or more items.

**No hype, jokes, or idioms.** Do not add them. The owner writes these
where they matter. Leave the ones already in the text.

**RFC 2119 words.** Use the RFC 2119 words with their RFC meanings. "Must"
and "must not" state a requirement. "Should" and "should not" state a
recommendation. "May" states an option. "Can" states an ability. A command
that does not run without an argument requires that argument. These rules
govern the RFC words when the text uses them. They do not require the text
to use them.

**Machines are not beings.** Machines and software have no motives,
feelings or personalities. State what they do as fact. Use the
established term of the field.

**No first person.** No I, me, my, we, our, us. The manual is not a letter
from its author.

**Errors.** Prefer solid systems and clear messages to documentation of
errors. Decide each case on its own. An error that the project does not
control may be documented. The errno lists on the API page are a contract
and must be complete and exact.

## Line width

Wrap prose at 79 columns.

## Glossary

**6502 RAM.** The 64 KB address space of the 6502.

**API call.** One request that a 6502 program makes to the RIA. The
program writes the operation ID of the API call to RIA_OP.

**asset.** A file that `rp6502_asset()` packages into a ROM.

**canvas.** The grid of pixels that the VGA draws.

**console.** The standard streams of a program: stdin, stdout, stderr,
CON:, and TTY:. Terminals attach to the console through the console
manifold.

**debug overlay.** The windows of machine state that `--debug` draws
over the emulator window, such as the CPU, the VIA, and the memory
editors.

**device name.** A name that ends in ":" and that can begin a path, such
as CON:, ROM:, SAVE:, MSC0:, and FS:.

**directory.** A container of files. The manual does not use "folder".

**drive.** A storage device, such as a USB drive. Each drive has its own
device name, such as MSC0:.

**emulator.** RP6502-EMU, the program `rp6502-emu`.

**exit code.** The integer that `exit()` takes and `main()` returns.

**extended RAM (XRAM).** The 64 KB of memory outside the address space of
the 6502.

**extended register (XREG).** A 16-bit register of a PIX device, set with
`xreg()`.

**extended stack (XSTACK).** The 512-byte stack in the RIA for the
arguments and the returned data of API calls.

**file name.** The last part of a path.

**fill layer.** The text, tile, or bitmap layer of a plane.

**host.** The modern side behind the RIA registers that does the work of
API calls: the Pico 2, the soft CPU of the RP6502-FPGA, the computer under
the RP6502-EMU, or the browser under the RP6502-WEB.

**keycode.** The USB HID usage number of a key.

**line editor.** The editor of the RIA that reads a line of text from the
console. The source code calls it RLN. The manual calls it the line
editor.

**machine.** One implementation of the Picocomputer: RP6502-PICO,
RP6502-FPGA, RP6502-EMU, or RP6502-WEB.

**monitor.** The program that an RP6502-PICO runs on the console for
configuration and for loading ROMs.

**opcode.** A 6502 instruction byte.

**operation ID.** The name or the number that a program writes to RIA_OP
to make an API call, such as RIA_OP_ARGV.

**passkey.** The key that a telnet client sends to connect.

**path.** The string that locates a file or a directory, with an optional
device name.

**Pico 2.** The Raspberry Pi Pico 2 board that runs the RIA or the VGA
firmware.

**PIX.** The arrangement of device interfaces in XRAM. The PIX bus is the
5-wire bus between the RIA and the VGA on an RP6502-PICO.

**program.** The code that the 6502 runs, as the actor of an action. A
program reads input, writes output, draws, and opens files.

**RIA.** The RP6502 Interface Adapter: the 32 registers at $FFE0-$FFFF
and what implements them.

**ROM.** A file that ends in `.rp6502`, and the unit that starts, stops,
receives arguments, and returns an exit code.

**scanline.** One row of pixels of the canvas.

**Side Bar.** The part of the VS Code window that shows Run and Debug,
CMake, Testing, and other views.

**template.** The GitHub project template. A project made from it is
"your project".

**terminal.** A device that a user types into and reads from.

**VGA terminal.** The terminal of the VGA system: the terminal emulator
that mode 0 draws, with the keyboard. Use "terminal" alone for any
terminal, and "VGA terminal" only where the text is about this one. A
machine built without the VGA system has no VGA terminal.

**USB drive.** Removable USB storage that the RIA mounts as MSC0: to
MSC9:.

**VGA.** The RP6502 Video Graphics Array. "The VGA"
alone can read as if a word is missing, because VGA also names other
things, such as the VGA connector and a VGA monitor, so the owner may
add a modifier, as in "the VGA system".

**web player.** `rp6502-<version>-web.zip`, and the files that
`rp6502_web()` makes from it with a ROM.
