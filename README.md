<p align="center">
  <img src="docs/hero.svg" width="100%" alt="Animated banner: the Two-Pass Assembler name next to an editor. Lines of valid1.as are typed in and each one turns into hexadecimal bytes in valid1.ob. The branch bytes stay blank in the first pass and are filled in by the second pass, then a green status says 0 errors.">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/C-ANSI%20C90-FFB000?style=flat-square&logo=c&logoColor=white" alt="C: ANSI C90">
  <img src="https://img.shields.io/badge/build-gcc%20%2B%20make-0B0F14?style=flat-square&logo=gnu&logoColor=white" alt="Build: gcc and make">
  <img src="https://img.shields.io/badge/flags--ansi%20--pedantic%20--Wall-1E9E4A?style=flat-square" alt="Flags: -ansi -pedantic -Wall">
  <img src="https://img.shields.io/badge/runs%20on-Linux-16202B?style=flat-square&logo=linux&logoColor=white" alt="Runs on Linux">
</p>

A **two-pass assembler** for a small MIPS-like assembly language, written in **plain ANSI C**.
Give it `.as` source files and it gives back **machine code in hex** (`.ob`), plus the **entry** and **external** label lists (`.ent`, `.ext`) that a linker would need.

This is the final project ("Maman 14") of the Open University of Israel course **20465: Laboratory in Systems Programming**.

<table>
  <tr>
    <td align="center"><img src="docs/run-clean.svg" width="280" alt="Terminal: running the assembler on valid2.as prints nothing, and four new files appear next to it: valid2.am, valid2.ob, valid2.ent and valid2.ext."><br><b>Clean run</b><br>no output, four new files</td>
    <td align="center"><img src="docs/run-errors.svg" width="280" alt="Terminal: running the assembler on two invalid files prints each error with its file and line number, and no .ob file is written."><br><b>Errors</b><br>file and line for each one, no <code>.ob</code></td>
    <td align="center"><img src="docs/run-output.svg" width="280" alt="Terminal: the valid2.ob file, a header with 20 code bytes and 3 data bytes, then each address with up to four bytes in hexadecimal."><br><b>Output</b><br>addresses and bytes in hex</td>
  </tr>
</table>

<br>

## Contents

- [Strong points](#strong-points)
- [How it works](#how-it-works)
- [The language](#the-language)
  - [1. R format: three registers](#1-r-format-three-registers)
  - [2. I format: registers and a number or a label](#2-i-format-registers-and-a-number-or-a-label)
  - [3. J format: jumps and calls](#3-j-format-jumps-and-calls)
  - [4. Directives: data and labels](#4-directives-data-and-labels)
  - [5. Limits](#5-limits)
- [Error handling](#error-handling)
- [Limitations](#limitations)
- [Run it yourself](#run-it-yourself)
  - [Requirements](#requirements)
  - [1. Build](#1-build)
  - [2. Assemble a file](#2-assemble-a-file)
  - [3. Read the output](#3-read-the-output)
- [Project structure](#project-structure)
- [Future work](#future-work)

<br>

## Strong points

- **Labels can be used before they exist:** the second pass fills in every address the first pass could not know yet.
- **Macros:** `mcro` ... `mcroend` blocks are expanded into a `.am` file before assembly starts.
- **35 clear error messages:** each one shows the file and line, for example `file1.am:22: error: unknown operation name`.
- **Finds all errors in a stage:** a stage reads the whole file before it stops, so you see every problem in that stage at once.
- **One bad file never stops the rest:** each input file runs on its own, so `./assembler a.as b.as` still assembles `b.as` when `a.as` fails.
- **No old output left behind:** old `.ob`, `.ent` and `.ext` files are deleted at the start of each run.
- **Strict C90:** builds with `-ansi -pedantic -Wall` and no warnings. Uses only the C standard library.
- **Small, separate modules:** 12 `.c` files, about 2,100 lines. Each file is one stage or one data structure.

<br>

## How it works

<p align="center">
  <img src="docs/pipeline.svg" width="100%" alt="Animated pipeline: valid2.as goes through the pre-assembler, the .am file, the first pass, the second pass and the output writer, which writes the .ob, .ent and .ext files. A glowing dot moves along the arrows and each stage lights up in turn. The pre-assembler uses the macro table, both passes use the symbol table, and any error stops that file and moves on to the next one.">
</p>

A label can be used on line 3 and defined on line 40. One read of the file cannot know every address, so the assembler reads it **twice**.
The first pass writes the parts it knows and leaves blanks. The second pass fills the blanks once every label has an address.

| Stage | Reads | Does | Writes |
|---|---|---|---|
| Pre-assembler | `.as` | Saves each macro in the macro table and replaces every macro call with its body | `.am` |
| First pass | `.am` | Adds every label to the symbol table and encodes instructions and data. Branch distances and label addresses stay blank | memory images |
| Second pass | `.am` | Fills the blanks, marks `.entry` labels and records every use of an `.extern` label | memory images |
| Output writer | memory images | Runs only if both passes found **0 errors** | `.ob`, `.ent`, `.ext` |

<br>

## The language

<p align="center">
  <img src="docs/encode.svg" width="100%" alt="Animated encoding table: three source lines, add $1, $2, $3 (R format), addi $5, 10, $6 (I format) and jmp DONE (J format). For each line the opcode, register and number fields drop into a 32-bit bar, and then the four bytes appear lowest byte first: 40 18 22 00, 0A 00 A6 28 and 74 00 00 78.">
</p>

Every instruction is **4 bytes** (32 bits). The bytes are written **lowest byte first** (little-endian), and the first instruction is placed at **address 100**.
There are 27 instructions in three formats.

### 1. R format: three registers

Bit layout, high to low: opcode (6), rs (5), rt (5), rd (5), funct (5), unused (6).

| Instructions | Opcode | Funct | Example | Bytes |
|---|---|---|---|---|
| `add`, `sub`, `and`, `or`, `nor` | 0 | 1 to 5 | `add $1, $2, $3` | `40 18 22 00` |
| `move`, `mvhi`, `mvlo` | 1 | 1 to 3 | `move $20, $4` | `40 20 80 06` |

### 2. I format: registers and a number or a label

Bit layout, high to low: opcode (6), rs (5), rt (5), immediate (16).

| Instructions | Opcode | Example | What the immediate holds |
|---|---|---|---|
| `addi`, `subi`, `andi`, `ori`, `nori` | 10 to 14 | `addi $5, 10, $6` | the number (`0A 00 A6 28`) |
| `bne`, `beq`, `blt`, `bgt` | 15 to 18 | `bne $5, $6, LOOP` | distance to the label, filled in the second pass (`-8` gives `F8 FF A6 3C`) |
| `lb`, `sb`, `lw`, `sw`, `lh`, `sh` | 19 to 24 | `sw $0, 4, $6` | the offset (`04 00 06 58`) |

### 3. J format: jumps and calls

Bit layout, high to low: opcode (6), register flag (1), address (25).

| Instruction | Opcode | Example | Bytes |
|---|---|---|---|
| `jmp` | 30 | `jmp DONE` or `jmp $4` | `74 00 00 78` (DONE is at 116) |
| `la` | 31 | `la MSG` | `78 00 00 7C` |
| `call` | 32 | `call helper` | `00 00 00 80` (external, so the address is 0) |
| `hlt` | 63 | `hlt` | `00 00 00 FC` |

### 4. Directives: data and labels

| Directive | Does | Example |
|---|---|---|
| `.db`, `.dh`, `.dw` | Store 8-bit, 16-bit or 32-bit integers | `NUM: .dw 100, -50` |
| `.asciz` | Store a string and a zero byte after it | `MSG: .asciz "hi"` |
| `.entry` | Make a label in this file visible to other files | `.entry START` |
| `.extern` | Use a label that is defined in another file | `.extern helper` |
| `mcro` ... `mcroend` | Define a macro (handled by the pre-assembler) | `mcro PRINT_SETUP` |

### 5. Limits

| Item | Limit |
|---|---|
| Source line | 80 characters |
| Label name | 31 characters: a letter, then letters and digits |
| Registers | `$0` to `$31` |
| Code | 4096 bytes |
| Data | 4096 bytes. A new data line is refused once more than 3936 bytes are used, because one line can add up to 160 bytes |

<br>

## Error handling

Errors go to standard output as `file:line: error: message`, and the assembler moves on to the next input file:

```text
test-files/file1.am:22: error: unknown operation name
test-files/file4.am:5: error: not a legal quoted string
```

- Pre-assembler errors point to lines in the **`.as`** file.
- First-pass and second-pass errors point to lines in the **`.am`** file. These can differ from the `.as` lines after macros are expanded.
- If a stage finds errors, the file stops after that stage and no `.ob`, `.ent` or `.ext` file is written.

<details>
<summary>All 35 error messages</summary>

| Stage | Message |
|---|---|
| Pre-assembler | `line is longer than 80 characters` |
| Pre-assembler | `macro definition is missing a name` |
| Pre-assembler | `macro definition is missing its mcroend` |
| Pre-assembler | `macro is already defined` |
| Pre-assembler | `macro name cannot be an instruction or directive name` |
| Pre-assembler | `extra characters after macro name` |
| Pre-assembler | `extra characters after macro call` |
| Pre-assembler | `extra characters after mcroend` |
| Pre-assembler | `mcroend without a matching mcro` |
| Pre-assembler | `mcro or mcroend must be the first word on its line` |
| First pass | `not a legal label name` |
| First pass | `label name cannot be an instruction or directive name` |
| First pass | `label is already defined` |
| First pass | `unknown directive` |
| First pass | `unknown operation name` |
| First pass | `wrong number of operands for this operation` |
| First pass | `commas are placed incorrectly in the operand list` |
| First pass | `commas are placed incorrectly in the value list` |
| First pass | `operand is not a legal register` |
| First pass | `operand is not a legal 16-bit number` |
| First pass | `operand is not a legal label` |
| First pass | `operand is not a legal label or register` |
| First pass | `at least one value is required` |
| First pass | `value is not a legal integer` |
| First pass | `value is out of range for this directive` |
| First pass | `not a legal quoted string` |
| First pass | `.extern takes exactly one label` |
| First pass | `symbol is already defined, cannot be extern` |
| First pass | `program is too large for the memory image` |
| Second pass | `undefined label` |
| Second pass | `a branch target cannot be an external symbol` |
| Second pass | `branch distance is out of range` |
| Second pass | `.entry takes exactly one label` |
| Second pass | `entry symbol was not defined in this file` |
| Second pass | `an external symbol cannot also be an entry` |

</details>

<br>

## Limitations

- **The exit status is always `0`**, even when a file has errors. Scripts must check the printed output or look for the `.ob` file.
- **Errors after macro expansion use `.am` line numbers**, not the line numbers of the original `.as` file.
- **The Makefile does not track header files.** After you change a file in `.h/`, run `make clean && make`.
- **It assembles but does not link.** The `.ent` and `.ext` files are written for a linker, but this project has no linker.
- **No automated test script.** The sample programs in `test-files/` and their expected output are checked by hand.

<br>

## Run it yourself

### Requirements

| What | Why |
|---|---|
| `gcc` | Compiles the C90 source |
| `make` | Runs the build steps in the `Makefile` |
| Linux, or WSL on Windows | The course target is Ubuntu |

No other packages are needed. The code uses only the C standard library (`stdio.h`, `stdlib.h`, `string.h`, `ctype.h`, `limits.h`).

On Ubuntu, install `gcc` and `make` with:

```bash
sudo apt update
sudo apt install build-essential
```

### 1. Build

```bash
git clone https://github.com/Eyals10/Linux_Assembler_Pj.git
cd Linux_Assembler_Pj
make
```

This builds an executable named `assembler` with `-ansi -pedantic -Wall`. To rebuild from scratch:

```bash
make clean && make
```

### 2. Assemble a file

Pass one or more source files:

```bash
./assembler test-files/valid1.as test-files/valid2.as
```

The output files are written next to each input file:

| File | Contents | Written when |
|---|---|---|
| `.am` | The source after macro expansion | The pre-assembler finds no errors |
| `.ob` | Machine code in hexadecimal | Both passes find no errors |
| `.ent` | Each `.entry` label and its address | The `.ob` file is written and the file has at least one `.entry` |
| `.ext` | Each place an external label is used | The `.ob` file is written and an external label is used |

Sample programs:

| Files | What they test |
|---|---|
| `valid1.as` | Arithmetic, load and store, a backward branch and `.dw` data |
| `valid2.as` | A macro, `.entry`, `.extern` and an `.asciz` string. It writes all four output files |
| `file1.as` to `file4.as` | Wrong programs: bad macros, syntax errors, bad operands and undefined labels |

### 3. Read the output

<details>
<summary>Full example: <code>test-files/valid2.as</code></summary>

**Input (`valid2.as`):**

```asm
; valid2.as - macros, entry/extern, and a string
.entry START
.extern helper

mcro PRINT_SETUP
 la MSG
 call helper
mcroend

START: add $1, $1, $2
 PRINT_SETUP
 jmp DONE
DONE: hlt
MSG: .asciz "hi"
```

**Object file (`valid2.ob`):** the first line gives the code size and the data size in bytes. Each next line is a decimal address followed by up to four bytes in hex.

```text
20 3
0100 40 10 21 00
0104 78 00 00 7C
0108 00 00 00 80
0112 74 00 00 78
0116 00 00 00 FC
0120 68 69 00
```

**Entries file (`valid2.ent`):**

```text
START 0100
```

**Externals file (`valid2.ext`):** `call helper` at address 108 uses the external label.

```text
helper 0108
```

</details>

<br>

## Project structure

```text
.
├── .c/                    C source, one module per stage or data structure
│   ├── assembler.c        entry point: runs every stage for each input file
│   ├── preassembler.c     expands macros and writes the .am file
│   ├── first_pass.c       builds the symbol table, encodes instructions and data
│   ├── second_pass.c      fills label addresses, handles .entry and .extern
│   ├── output_writer.c    writes the .ob, .ent and .ext files
│   ├── macro_table.c      linked list of macros and their body lines
│   ├── symbol_table.c     linked list of labels: address, kind, entry flag
│   ├── opcode_table.c     the 27 instructions and the reserved-word check
│   ├── memory_image.c     code and data images, instruction and data counters
│   ├── line_parser.c      splits a line into label, operation and operands
│   ├── num_utils.c        parses numbers, checks ranges, takes bits and bytes
│   └── errors.c           prints errors and remembers if the file had any
├── .h/                    matching headers, plus constants.h (shared limits)
├── test-files/            valid and invalid sample programs with expected output
├── docs/                  README pictures (made by tools/make_visuals.py)
├── tools/make_visuals.py  rebuilds the pictures: python tools/make_visuals.py
├── Makefile
└── README.md
```

> [!NOTE]
> `.c/` and `.h/` start with a dot, so a plain `ls` hides them. Use `ls -a` to see them.

<br>

## Future work

- Return a non-zero exit status when any file has errors.
- Map `.am` line numbers back to the original `.as` lines in error messages.
- Add header files to the Makefile's dependencies.
- Add a test script that assembles `test-files/` and compares the output with the expected files.
