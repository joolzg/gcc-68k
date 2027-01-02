# GCC for the Atari ST

Builds `m68k-linux-gnu-gcc` 16.2.0 (C and C++) with optimizations for the 68000, for programs without a libc
(`-nostdlib`). There is no libc or libstdc++ to link with, only libgcc.

    ./build.sh                      # installs in toolchain/, continues where it stopped
    export PATH="$PWD/toolchain/bin:$PATH"

## What it brings

Compared with the original GCC 16.2.0 (with patches 01 and 02, it does not work for a 68000 without them), at `-O2`, measured on
2 January 2027 with patches 01 to 34 and 36 to 40. Cycles on an emulated 68000 without the wait states of the ST, only Galaga has them.

| Program | Original, cycles | Ours, cycles | Time | Original, bytes | Ours, bytes | Size |
|---|--:|--:|--:|--:|--:|--:|
| zlib, compressing 100,000 bytes | 229,460,122 | 179,134,550 | -22% | 53,981 | 49,141 | -9% |
| zlib, decompressing them | 21,417,646 | 18,697,440 | -13% | | | |
| Sound of BattleZone | 3,560 | 2,811 | -21% | | | |
| CoreMark, 10 rounds | 32,646,592 | 27,408,504 | -16% | 13,000 | 10,776 | -17% |
| Doom8088ST, 128 pictures | 393,302,534 | 326,405,812 | -17% | 149,142 | 137,138 | -8% |
| Pheonix, C code per step | 12,066 | 10,245 | -15% | 63,172 | 51,984 | -18% |
| Galaga, C code per step | 59,280 | 53,438 | -10% | 68,534 | 53,162 | -22% |

The slowest step of Pheonix went from 216,456 to 144,760 cycles. The C code of Tempest is 15% smaller, of BattleZone 13%, of
Asteroids 10%, and Linux 7.3.5 for the ST 11% at `-O2` and 4% at `-Os`.

## The patches

`build.sh` downloads the sources, checks them and applies `patches/`:

| Patch | What it does |
|---|---|
| 01, 02 | Strict alignment, and allow the 68000 for this target |
| 03 | Bug in GCC: wrong condition after `dbpl` and `dbmi`, a loop could go on forever |
| 04 | The optimizations for the 68000 |
| 05 | Bug in GCC: a byte load became a 32 bit load, also at odd addresses |
| 06 | Bug in GCC: a register in an address was used before it was loaded |
| 07 | One division for `n / 10` and `n % 10` together |
| 08 | Not more addresses in registers than there are, none for `2(a2)` in a loop, and 32 bit stores at even addresses |
| 09 | 32 bit division in libgcc: one `divu` instead of two where that is enough |
| 10 | Fast CRC loops, fewer registers for long sums. Fixes a compiler crash that our inline division could cause |
| 11 | Clears a register once before a loop, removes masks and copies that do nothing, faster `x >> 9` and tests of pointers |
| 12 | Short branches for what is rarely taken, 8 cycles instead of 12 |
| 13 | Bug in GCC: a 64 bit value `x << 32` was sometimes pushed from the wrong place on the stack |
| 14 | Functions that can return at once do so before they save registers |
| 15 | Bugs in GCC: loops that copy to or from a fixed address, as a screen, could write or read at the wrong place. Also a compiler crash |
| 16 | Bug in GCC: a store that was still needed was sometimes deleted |
| 17 | Four bugs in GCC: a loop over the high halves of a `long long` array read the wrong places, `volatile` stores could disappear or use only a part of a 32 bit value, and a copy in memory could go to the wrong place |
| 18 | Fewer copies between registers, and copies out of loops where possible. Also fixes a compiler crash with `long long` at `-O2` |
| 19 | Loops count down from the number of rounds, and take the last value of a pointer from its register, without working it out again |
| 20 | Loops that look for something, as `memchr`, step the pointer while they compare, and end with one `dbcc`. Fixes two compiler crashes and `__builtin_eh_return` |
| 21 | Knows which bits of a register are set when only a byte of it changes. Tests with a known answer go away, and the code behind them: Galaga is 3% smaller. Sums of bytes stay in one register |
| 22 | Known bugs of GCC that can give wrong programs, for all 680x0 and ColdFire CPUs, and mistakes in the software floating point of libgcc. [BUGS.md](BUGS.md) has those that we found ourselves, and what is left |
| 23 | `bset` and `bclr` for a bit in memory where GCC knows that its number is 0 to 7. Bugs: on a 68020 to 68060, clearing a bit with a number above 7 could damage other memory (since patch 22), and comparing infinity with some NaN values |
| 24 | `float` and `double` on the 68000 and 68010: multiplication takes less than half the time, the others 30 to 40% less. The routines come from the clang-68k project |
| 25 | Arrays inside structs: `p->array[i]` uses the address `8(%a0,%d0.l)` instead of adding the 8 separately, which saves 8 to 12 cycles each time. A pointer is not replaced any more by up to four values that go over the stack |
| 26 | Constants in loops: `btst` with the bit number in a register, and when no register is free, one that the loop does not use is saved before the loop and restored after it. The game logic of Pheonix is 3% faster. Bug of patch 20: `-mpcrel` made stores that do not exist |
| 27 | A counter in memory is changed there: `subq.w #1,x` and not four instructions. Also `-(%a0)` for stores from high to low addresses, no `btst` when an `and` before it already gave the answer, and an address that a loop rarely needs is only calculated then. The game logic of Pheonix is 2% faster |
| 28 | An address that a loop only copies in two parts is calculated there too, `cmp.w #4095,%a0` in a loop gets its constant in a free register, and `move.l %a0,%d0` with `add.l #1000,%d0` becomes a `lea`. Pheonix is 0.5% faster |
| 29 | GCC did not know how long an instruction is, so its limits for copied code did nothing. Now the games are 4 to 7% smaller and as fast as before. Better code with `-Os` |
| 30 | The variable that is used most and has no register is now at `(%sp)`, the cheapest place on the stack, where GCC had the saved registers. Values are no longer calculated before a branch when that only costs registers, or splits `addq.l #1,8(%a1)`. CoreMark is 1.7% faster, the sound of BattleZone 1.8%, zlib and Doom 0.4% |
| 31 | Wrong programs when memory is read with several types, and one of those reads is on a path that does not run (PR 128637, 128638, 128645), and when a loop reads one place in two ways (PR 127858). Two equal `switch` tables no longer end in "value out of range" (PR 104028). Smaller bugs (PR 126270, 128461, 129533). No speed change |
| 32 | 33 fixes of the official GCC 16 branch since 16.2, and two of GCC 17. Ten of the bugs gave wrong programs on a 68000, for example comparisons of bit-fields that are put together, and loops over a constant string. Also a wrong `strlen` after the start of a string was overwritten (PR 129326). No speed change |
| 33 | Wrong values with an FPU, 68020 to 68060 and ColdFire: a `float` that was kept over a call was sometimes read back from the wrong 4 bytes. Actua Soccer for the TT had it. Does not change code for a 68000 |
| 34 | 16 bit multiplication by a constant on the 68000 and 68010: `x * 40` is done with shifts and additions where that is faster, 32 cycles in place of 50. Not with `-Os`. Hardly changes the speed of the games, CoreMark, zlib and Doom |
| 36 | `while ((*d++ = *s++) != 0);` copies straight from memory to memory, 22 cycles per character in place of 26. With `-Os` loops have more often a pointer for each array and no index: CoreMark is 0.4% smaller, the games 0.3%, zlib 0.1%, Linux hardly. That string copy takes 22 cycles in place of 50 |
| 37 | `tab[i]` with a 16 bit index on the 68000 and 68010: one `muls.w` in place of shifts and additions of 32 bits where that is faster, for about 320 of 418 sizes of a structure, up to 68 cycles. With `-Os` where it is at least 6 bytes smaller: Doom is 308 bytes smaller, Linux 416. Hardly changes the speed of the games, CoreMark and zlib |
| 38 | libgcc for the 68020 and up, with and without FPU. Programs for an FPU got wrong numbers from the only one that there was, and 64 bit divisions are faster now |
| 39 | No `clr.w` before the `swap` in `(x >> 16) & mask` if the mask has at most 16 bits |
| 40 | No copies of code to save a jump ("jump threading") on paths that GCC expects in less than 15% of the calls of a function. The C code of the games is 1.3% smaller, zlib 1.6%, Doom 0.8%. Just as fast, except Galaga: 0.6% slower |

`patches/unused/` has patches that work but are not worth it yet. `build.sh` does not apply them.

Build programs again that were made without patches 15 to 17 and 22, or with another GCC 15 or 16, mainly if they copy to a fixed
address or have arrays of `long long`. They can be wrong without any warning.

## Arguments in registers

Functions that are `static` and only called directly get their arguments in registers: two numbers in `d0` and `d1`,
two pointers in `a0` and `a1`, the rest on the stack. So it helps to make functions `static` where possible.
`-mno-local-regparm` turns it off.

All other functions have their arguments on the stack, as assembler code expects. To have them in registers as well, also
for calls through a pointer or to assembler code, use an attribute on the function and on the type of the pointer:

    void plot(int x, int y, char *screen) __attribute__((regparm));      /* x: d0, y: d1, screen: a0 */
    uint8_t (*read)(void *user, uint16_t address) __attribute__((regparm));

Mixing the two kinds is a compile error.

## Other CPUs

There is a libgcc for the 68000 to 68010 and CPU32, one for the 68020 to 68040 and one for the 68060 and `-m68020-60`. The last two
also exist for `-msoft-float`. The compiler chooses by the options that it gets **when it links**, so give it `-mcpu=68030` there
too. Without it, `float` and `double` results of libgcc are in the wrong register. Give only one `-mcpu=`: with two, the library
can be the one of the wrong CPU, and a 68000 crashes.

## Options worth trying

- **`-flto`** optimizes all files together. Doom is 3.9% faster with it, CoreMark 1.2%, the C code of Galaga 0.9% and Pheonix 0.1%, but
  zlib is up to 11% slower. Measured before patch 30.
- **`-O3`** makes CoreMark 0.9% faster with 32% more code, and Doom and zlib slightly slower. It is for single files with small loops.

## Changing the compiler

[HANDOVER.md](HANDOVER.md) has the state of the work, what is open, and the tests with real programs and games.

Edit `src/gcc-16.2.0`, compile it with `bench/rebuild.sh`, and put the changes in `patches/` afterwards: `src/` is not in git.

The scripts in `bench/` compare compilers on an emulated 68000. They use Musashi and the C code of the games in
`~/Projects/AtariSt`, or in the folder in the variable `ST`.

Run `bench.sh` first, it makes the emulator for the others.

| Script | What it does |
|---|---|
| `bench.sh "label\|gcc\|flags"...` | Cycles of code from the games. Checks the results too |
| `corpus.sh gcc folder flags` | Cycles and size of all C code of the games, counted without running it. Empties the folder first |
| `torture.sh gcc file flags` | The execute tests of GCC |
| `fuzz.sh gcc reference seed count` | Random programs, compared with a reference compiler. With `GEN=fuzz64.py` in front they use 64 bit values and bit-fields, with `GEN=fuzzexit.py` functions that can return early, with `GEN=fuzzcopy.py` loops that copy, with `GEN=fuzzprod.py` arrays of structures and products by a constant, with `GEN=fuzzswap.py` the high half of a number with a mask, with `GEN=fuzzfind.py` loops that look for something, with `GEN=fuzzbits.py` words that are changed byte by byte, with `GEN=fuzzloop.py` loops with many constants and bit tests, with `GEN=fuzzvars.py` variables that are changed in memory and stores from high to low addresses, with `GEN=fuzztypes.py` memory that is read and written with several types |
| `rg-cc.sh rg-cc kernels`, `rg-cc.sh rg-cc fuzz seed count` | The same benchmarks and random programs with [rg-cc](https://rg.atari.org/tools/rg-cc) as a second compiler |
| `irq.sh gcc` | Interrupt handlers only use registers they saved. The other tests do not see this |
| `linux.sh name gcc-prefix boot\|test\|test2 Os\|O2` | Builds [Linux for the Atari ST](https://github.com/udoschneider/stlx) and starts it in Hatari, `test` and `test2` with the tests that Linux has for itself. `linux-log.py` compares the results of two compilers |
| `restored.py files.s` | Every function gives the registers of the caller back with the right values, on every path to `rts` |
| `copytest.sh gcc reference` | Copies that also test the value, in all sizes and with all comparisons |

`bench/cpu/` has the tests for all 13 kinds of 68k CPU, from the 68000 to ColdFire with an FPU. They run in
`qemu-system-m68k`. `libgcc.sh gcc folder` comes first, it makes a libgcc for each CPU.

| Script | What it does |
|---|---|
| `cases.sh gcc folder` | The bugs of the m68k part that were fixed |
| `fpu.sh gcc folder` | `float`, `double` and `long double`, compared with exact results |
| `fuzzfpu.sh gcc folder seed count` | Random programs with `float` and `double` values that are kept over calls, on the 68030, 68040 and ColdFire with an FPU |
| `structs.sh gcc folder first last` | Random programs with arrays, unaligned structs and bit-fields in structs. The compiler of this computer gives the right results |
| `torture.sh gcc folder results flags` | The execute tests of GCC. `CPUS="68000 68040"` takes only those CPUs |

To compare with, `build/baseline` has a GCC with only patches 01 and 02. `build.sh` does not make that one.
Some tests of GCC fail with it as well, so look at the difference between the two.

## Licence

Copyright (C) 2026-2027 Julian Gardner. The parts of the patches that come from GCC are copyright of the Free Software Foundation and
the other authors of GCC.

The same licence as GCC: everything here is free software, and you may share and change it under the GNU General Public License,
version 3 or (at your option) any later version, see [COPYING](COPYING). There is no warranty.

- What the patches change in libgcc also has the GCC Runtime Library Exception 3.1, see [COPYING.RUNTIME](COPYING.RUNTIME). So
  programs built with this compiler do not have to be under the GPL.
- `float68000.S` and `double68000.S` in patch 24 come from the clang-68k project and stay under the Apache License 2.0 with LLVM
  Exceptions, see [COPYING.APACHE](COPYING.APACHE).
