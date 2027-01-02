# Handover, 2 January 2027

The compiler works and is installed in `toolchain/`, with patches 01 to 34 and 36 to 40 (35 is not in use, see `patches/unused/`). Patches 15 to 17, 22, 23 and 31 to 33 fix
wrong-code bugs of GCC itself. Galaga is built with patches 01 to 32, Tempest with all up to 37, the other four with 01 to 30. Patches 31 to 33 do not change
their code. Patch 34 changes a little in Galaga, Pheonix, BattleZone and Tempest, and 36 one loop each in Asteroids and
BattleZone, but no speed that is worth a new build. Programs that use an FPU have to be built again (patch 33). Other programs should be built again, mainly
those with `float` or `double`: libgcc is new too.

Patch 37 changes one file each in Galaga, Pheonix, StarWars, Tempest and the TT version of BattleZone. In Tempest `x * 32000` takes
50 cycles in place of 76, but it is done so rarely that a picture is only 16 cycles of 440,000 faster. Only Tempest was built again with it,
and played in Hatari, all eight files. Qix is built with it too.

Patches 38 and 39 change nothing in the code of the six games, also not in their TT and Falcon versions. **Programs for a CPU with an FPU should be built again:** with the old libgcc
some functions gave wrong numbers, `(double)x` with a 64 bit `x` for example (see BUGS.md). Give the CPU option when linking too. Actua
Soccer for the TT and the Amiga gets about 6% faster by a new build, which is not made yet.

Patch 40 makes code smaller and changes files in all six games. None is built again with it: it brings 1 to 2% less C code and no speed, and
Galaga would get 0.6% slower.

[README.md](README.md) has what each patch does, how to build, and the scripts in `bench/`. This file has the rest: where
things stand, what is open, and what went wrong before.

## Where things stand

Cycles on an emulated 68000 without the wait states of the ST, at `-O2`. Fewer is better.

| Program | Our GCC | Original GCC | Difference | rg-cc 0.12.59 | Difference |
|---|--:|--:|--:|--:|--:|
| CoreMark, 10 rounds | 27,408,504 | 32,646,592 | -16.0% | 31,154,728 | -12.0% |
| zlib, compressing 100,000 bytes | 179,134,550 | 229,460,122 | -21.9% | 240,130,052 | -25.4% |
| zlib, decompressing them | 18,697,440 | 21,417,646 | -12.7% | 21,459,252 | -12.9% |
| Doom8088ST, 128 pictures | 326,405,812 | 393,302,534 | -17.0% | 378,977,356 | -13.9% |

In the games: the C code of Galaga takes about 53,400 cycles per game step (59,279 with the original GCC), Pheonix 10,043 to 10,245
(11,785 to 12,066), the sound of BattleZone 2,811 (3,560). [README.md](README.md) has the sizes too. To measure the original again, use
the label `orig` for `gal.sh`, `cmpc.sh` and `bp.sh` with `-B` of `build/work/opt/orig/`; `opt/inst/` is the installed compiler.

| Game | Built with patches | Tested by running |
|---|---|---|
| Galaga | 01 to 32 | yes, 1,200 steps, memory the same as before |
| Pheonix | 01 to 30 | yes, three seeds, plays the same. The TT version is not tested |
| BattleZone | 01 to 30 | yes in Hatari, the user listened to the sound |
| Tempest | 01 to 34, 36, 37 | yes, 16 runs the same as the 6502 for each of the four versions, and all eight files in Hatari |
| Asteroids, StarWars | 01 to 30 | yes in Hatari on 1 January 2027, the user played them and they played well |

## Open work, in this order

1. **Known bugs of GCC:** patch 22 fixes about 70 from GCC's list, for all 680x0 and ColdFire CPUs, and those we found ourselves.
   Patches 31 and 32 fix those that were left and matter here, and 33 that GCC fixed on its branch for 16.3.
   [BUGS.md](BUGS.md) has our own bugs and what is left. Look at the branch `releases/gcc-16` again now and then. New bugs go in there at once. Bugs of the 68000 come first.
2. **Send the bug reports.** `reports/gcc-bug-reports.md` has all of them: 13 new reports and 6 comments for known ones, with the facts,
   the examples (`reports/pr/`) and what not to send. The user sends them, in their own words: GCC has
   [rules about AI](https://gcc.gnu.org/ai-policy.html) and does not take patches written by one. Write the number of each report into
   that file and into [BUGS.md](BUGS.md). The older texts in `reports/` are contained in it.

3. **More speed.** Ways to find something:
   - Make a profile of Doom, Galaga and Pheonix and take the most expensive pattern that is left. For Pheonix: `build/work/ph/php` is the
     game with a profile, `ph/top.py` lists the functions, `hot.py` shows their code.
   - `build/work/ex/h/flags.sh <version> <flag>...` switches GCC's own optimizations off one by one. That is how a part of patch 30 was
     found: some of them are for CPUs with many registers. Then find out *which part* does the harm, as a flag is mostly good and bad.
     Still open: `-fno-tree-fre` (Doom 0.2% faster, CoreMark 2.5% slower) and `-fno-tree-dominator-opts` (CoreMark 0.6% faster, Doom
     0.3% slower).
   - `build/work/dead.py all 20 <folder>` lists instructions whose result is not needed: about 2% in the games.

   Open ideas:
   - The copy of patch 36 with a counter: `move.b (%a1)+,(%a0)+ ; dbeq`. Now it keeps the register there, as a `dbcc` is worth more.
   - `patches/unused/35-set-behind-a-branch.patch` works, but helps only small functions that check something and return 0 or 1: 4 cycles.
     The user wants to keep it, not in use. Test it together with the next change of `m68k_sink_block`, with a generator for such functions.
   - Patch 34 makes `play_pokey` of BattleZone slower, most sounds by 1 to 3%: shifts for `x * 35` need a second register, and there is
     none free. GCC chooses before it assigns registers. Turning them back into a `muls` afterwards would help.
   - Checks if an address is in a range, `add.l #-16384,%d1 ; cmp.l #4095,%d1`, can be done with `lea` and `cmp.w` (10 places in Pheonix, a
     few cycles).
   - `-flto` works and the games play the same with it. The README has the numbers. It is not in use, the user decides that per game.

   Tried without success, do not start again:
   - Only another cost for `muls.w` with `-Os`: it changes nothing, as GCC never makes a multiplication of shifts again. So patch 37 is a pass.
   - The real cost for 16 x 16 = 32 bit multiplications, as patch 34 has for 16 bit ones: shifts and additions of 32 bits were slower
     for about 300 of 418 constants. Also the real cost of right shifts: Galaga got slower. `build/work/mul/mul.sh` and `cmp.py`
     there measure all constants.
   - Places in low memory as extra registers. `$800.w` costs the same as `8(%sp)`, so it is at most 0.2%, measured with
     `build/work/d8.py`. The user dropped it, also for global variables.
   - `(%a0)+` for loops that read the next character first (16 places in the games, only when text is printed).
   - Register pairs of the Z80 as plain numbers (Galaga 9% slower).
   - `window + best_len` outside the loop of zlib (0.8% in zlib, nothing elsewhere).
   - Saving registers in another way: a perfect solution would gain about 1% in Doom, 0.5% in CoreMark and nothing in zlib.

4. **Speed on a 68030 with an FPU, with Actua Soccer for the TT.** The user said on 1 January 2027 that it is ready to be optimized, and that
   the compiler has to be tested with it. It is in `~/Projects/AtariSt/Converted/Actua Soccer`, its own `HANDOVER.md` has the details. It is
   the first of our programs for this CPU: `-mcpu=68030 -m68881 -O2`, with the 68882 set to round to single precision. About 3 pictures a
   second in a match in Hatari.

   The compiler is tested with it: that found bug 19 of BUGS.md, fixed in patch 33. Since then every picture is the same as on a PC.
   - `build/work/actua.sh <folder of m68k-linux-gnu-gcc>` does that for a 68030 and 68040 with FPU, with fixed point and float. Run it for every
     new patch. It sets the 68882 to single precision, as the TT version does. The game's own `test68k/test.sh` does not, so there pictures
     differ with `-m68881` without a bug. Its files are in `build/work/tmp`: in `/tmp`, which has a quota, scenes did not run and it still said
     "0 differ". Now it says DID NOT RUN.
   - `atariTt/build.sh <folder>` makes the program for the TT, `atariTt/run.sh` starts it in Hatari. `-DTT_TIMING` writes times to `ACTUA.LOG`.
     The TT program itself has not been built and played with patch 33 yet.
   - Still to do: add its code to `allasm.py` and `cmpgames.py`, so that later patches are compared with it too.

   Then the speed. `-mcpu=68030` uses the instructions of the 68020, but most of our passes are only for the 68000 and 68010
   (`TUNE_68000_10` in `m68k.cc`):
   - **Measuring works since 1 January 2027, in `build/work/tt30` (not in git).** `mk.sh` builds the match of Actua Soccer, `run.sh <build> profile`
     plays pictures 600 to 620 on Hatari's 68030, `top.py <build>` lists the functions. The last picture must be `1acdd782`, as on the PC.
     Hatari times `muls.l`, `divs.l`, bit-fields, shifts and the FPU much too cheaply; `top.py` replaces these by Motorola's times, from memory and
     not checked with the manual. So compare builds, and do not trust the absolute cycles. Nothing here measures a 68040.
   - Million cycles for these 20 pictures (corrected). All draw the same last picture:

     | | Original GCC | Patch 37 | with 38 | with 38 and 39 |
     |---|--:|--:|--:|--:|
     | TT | 214.9 | 205.4 | 198.7 | 193.6 |
     | Amiga | 216.4 | 206.8 | 200.4 | 194.5 |

     Patch 40: 193.6 and 195.1, and the program is about 6,000 bytes smaller. Last picture the same.

   - `ground` (drawing the pitch) is still 30% of it.
   - Next: the sum of two 64 bit products goes through address registers for nothing (`addobjy`, `addobjfc`, `addobjnc`), about 1% (estimated).
   - See which of our passes help there too.
   - The pass for known bits runs for the 68020 to 68040 since patch 39, but only for the swap. The rest of it is not measured there.

   To think about in the future, both seen in `DrawMOB` of Actua Soccer (`Frontend/sprite.c`):
   - An idea of the user: reserve the place for the arguments once in front of a loop, and store them with `move.l %d2,4(%sp)` and
     `move.l %d5,(%sp)`, so that no `lea 12(%sp),%sp` is needed in every round. All arguments have to be stored every time, as the
     called function may change them. On a 68000 this saves 8 cycles per round with one argument and 4 with two, nothing with three, and loses
     4 with four (calculated, for arguments in registers; `pea` is often better as it is). Not measured on a 68030. The TT version has
     about 250 loops with one call, some 210 of them with one to three arguments.
   - `add.l #640,%d4` in a loop as `lea 640(%a2),%a2`, if an address register is free: 8 cycles in place of 16, and 2 bytes shorter.

5. **Smaller code, as clang-68k makes it.** Its code is still smaller. 2 January 2027 with patch 40 and the clang of that day, both built new from
   the same source, `-O2`, in bytes (`build/work/tmp/clangcmp/n40`):

   | | Ours | clang | Difference | With patch 39 |
   |---|--:|--:|--:|--:|
   | Galaga, whole program | 97,816 | 93,552 | -4.4% | -4.6% |
   | Galaga, C code | 55,418 | 51,366 | -7.3% | -7.6% |
   | Pheonix, whole program | 71,900 | 68,168 | -5.2% | -5.9% |
   | Pheonix, C code | 24,776 | 21,088 | -14.9% | -16.5% |

   `local/cmp.sh` of clang-68k does not build the gcc side again, so look at its date before you believe its numbers.

   Our instructions are not worse. We copy more code. With `-fno-inline` the C code of Pheonix is 38,570 bytes, clang has 40,194. Four reasons:
   - **Copied blocks in front of jumps with a known answer, "jump threading".** Patch 40 takes a part of it away, see below.
   - **Functions marked `inline`** (`z80.c` of Pheonix: `exec_opcode` 13,316 bytes, clang 5,856). GCC copies them up to
     `max-inline-insns-single` = 70 at `-O2`. clang-68k was told to copy less. With 30 Pheonix is 4.1% smaller and 4.3% slower, with 10
     18% smaller and 4.4% slower. Leave the default, as `inline` in the source asks for speed. Where size matters more, the flag can be given
     for one file.
   - **Small functions that GCC inlines by itself**, up to `max-inline-insns-auto` = 15. See the table below.
   - **The order of the blocks** (`-freorder-blocks`), the largest one, see below.

   **Patch 40** makes no copy on a path that runs in less than 15% of the calls of the function, as far as GCC can estimate. Compared with patch 39:

   | | Pheonix | Galaga | Asteroids | BattleZone | Tempest | zlib | Doom | CoreMark |
   |---|--:|--:|--:|--:|--:|--:|--:|--:|
   | Size (games: C code) | -1.5% | -1.2% | -1.1% | -1.3% | -1.4% | -1.6% | -0.8% | -0.9% |
   | Cycles | 0 | +0.6% | | sound 0 | | 0 | 0 | 0 |
   | Size without any jump threading | -3.4% | -2.3% | -5.2% | -5.9% | -5.4% | | | -6.5% |

   `sound_calculate_step` of Pheonix is 1,618 bytes now, it was 2,222. clang has 1,040. What was learned:
   - Dropping the copies outside loops (the first idea) makes CoreMark 9% slower. Its good ones run about once per call.
   - Between 20% and 25% CoreMark gets 6% slower at once. 20% makes the five games 1.6% smaller and not 1.3%, but is close to that edge. To try
     others: `--param=jump-thread-rare-percent=` and `--param=jump-thread-rare-stmts=`. `build/work/tmp/jt/mkset.sh` makes a trial
     compiler with such a setting, `sz.sh` there measures the sizes and CoreMark, 15 settings in about a minute.
   - The loss of Galaga is in `cpu2_interrupt`, one very large function: as many jumps as before, but more values on the stack. Small changes of
     any limit move it by up to 2%, in both directions. Every setting from 5% up has this loss.
   - `--param=max-jump-thread-duplication-stmts=11` together with 20% makes the games 2.1% smaller, but Doom 0.26% slower. Not in use.
   - With `-Os` nothing is gained: the code of Linux is 156 bytes larger, of 1.1 million.

   **The last two reasons** were found in `galaga_c_cpu1.c`, the largest difference (30,234 and 27,702 bytes, 9,566 and 7,976 instructions).
   Each of them alone is more than that difference: 3,088 bytes for the order of the blocks, 2,582 for `max-inline-insns-auto=5`. Compared with
   patch 40, size is the C code of five games, + is slower:

   | Flag | Size | Galaga step | Pheonix play | zlib compress | decompress | Doom | CoreMark |
   |---|--:|--:|--:|--:|--:|--:|--:|
   | `-fno-reorder-blocks` | -7.9% | +0.5% | +0.6% | +0.3% | +1.0% | +0.5% | +1.7% |
   | `-freorder-blocks-algorithm=simple` | -6.7% | +0.9% | | +0.8% | +2.9% | +0.3% | +0.6% |
   | `--param=max-grow-copy-bb-insns=2` | -2.7% | +0.4% | | +0.4% | +0.6% | +0.2% | +1.9% |
   | `--param=max-grow-copy-bb-insns=4` | -1.3% | +0.1% | -0.6% | +0.1% | +0.6% | 0 | 0 |
   | `--param=max-inline-insns-auto=10` | -3.1% | +1.8% | | 0 | 0 | +0.5% | +0.9% |
   | `--param=max-inline-insns-auto=5` | -5.7% | +2.9% | | 0 | 0 | +0.5% | +3.2% |
   | `-fno-inline-small-functions` | -6.9% | +3.7% | | 0 | 0 | +6.7% | +5.9% |

   With `-fno-reorder-blocks` the whole of Galaga is 92,696 bytes, less than clang, and Pheonix 70,124. Inlining costs too much speed
   to touch. **The order of the blocks is the one to work on:**
   - GCC puts blocks that it expects to run rarely at the end of the function. They need a `bra.w` back, and the jump to them is long:
     `galaga_c_cpu1.c` has 685 long branches, 269 without the pass, clang 395.
   - On a 68000 that is often not even faster: a `bcc.w` that is not taken takes 12 cycles, a `bcc.s` that is taken 10, one that is not taken 8. So
     to jump over a small block is better than to move it far away. GCC does not know this.
   - It also copies blocks of up to `max-grow-copy-bb-insns` = 8 jumps to save a `bra`. 4 is enough, the next step that is nearly free.
   - But the pass is good for loops: without it all programs are slower. So keep that, and do not move small blocks outside the loops.
     Look at `bb-reorder.cc`, `find_traces` and `copy_bb_p`. Could be smaller and faster at the same time, not tried yet.

## Changing the compiler

1. Edit `src/gcc-16.2.0`. It is not in git, so **a change that is not in `patches/` is lost** when `src/` is made again.
2. `bash build/work/mkv.sh r41a` makes a trial compiler, without touching the installed one.
3. Test it (next section).
4. Make a new patch with `FILES=files41 bash build/work/mkpatch.sh 41-name build/work/hdr41` (`files41` is the list of changed files, `hdr41` the
   text at the start). It has to print `different: 0`. By hand: `diff -u` against the source with all earlier patches. Apply all patches to a clean copy of
   `build/upstream/gcc-16.2.0` and compare it with `src/`. Add a line to the table in the README.
5. Ask the user before you install (`bench/rebuild.sh`), commit, push or rebuild the games. Other sessions build the games with
   the installed compiler.

## Tests

`build/work` has the setup for real programs and games. It is not in git and only on this computer. `r40b` in it is
the installed compiler, with patches 01 to 34 and 36 to 40, to compare with. The one before is in `backup39`,
the one before that in `backup37`, with its build folder in `gcc37-build`. Linux was last booted with `r40b`, its own tests last ran with `r30k` (01 to 30). The results are in `ex/repos/`.
The user wants at most 4 cores in use for tests, all of them
together: put `taskset -c 0-3` in front, and use `JOBS=4` or less. For a trial compiler `r41a`:

| Command | What it shows |
|---|---|
| `bash build/work/fullchk.sh r41a r40b 2500000` | **All of the checks below**, on 4 cores, results in `build/work/cr41a`. Use a new seed every time |
| `bash build/work/chk.sh r41a r40b 500 80` | CoreMark, zlib and Doom, and 80 random programs from seed 500 |
| `cd build/work; bash opt/gal.sh r41a -B$PWD/opt/r41a/` | Galaga in Hatari. `galdyn/r41a/z80.bin` has to be the same as `galdyn/r8b/z80.bin` |
| `bash build/work/snd/cmpc.sh r41a -B$PWD/build/work/opt/r41a/` | Sound of BattleZone, all C code, Pheonix with three seeds. Prints DIFFERENT if it plays differently |
| `cd build/work/rgcc; python3 -I allasm.py r41a` | Code of all games in `as/r41a`. Use it with `bench/restored.py`, and `diff -rq` it with `as/r40b` to see if a change affects the games |
| `PATH=$PWD/toolchain/bin:$PATH python3 -I build/work/cmpgames.py backup39` | Which files of the games get other code from the installed compiler than from the one in `backup39`. All six games with their TT and Falcon versions, so it shows which to build again |
| `bash bench/copytest.sh <gcc> build/baseline/bin/m68k-linux-gnu-gcc` | Copies that test the value (patch 36). 0 wrong, and not 0 copies. Not in `fullchk.sh` |
| `python3 -I build/work/overlap.py build/work/rgcc/as/r41a/*.s` | Instructions with the bug of patch 15. Those with the stack pointer are normal pushes |
| `bash build/work/pr/run.sh r41a $PWD/build/work/opt/w41a/m68k-linux-gnu-gcc` | The examples of patches 15 and 16. All 14 have to be right |
| `cd build/work/ex/h; bash bp.sh doom rgn -O2` | The same programs with rg-cc |
| `bench/linux.sh`, see its start | Linux 7.3.5 with 453 files at `-Os`, and with its own tests at `-O2` and `-Os`: 243 test results in `test`, 791 in `test2`. Compare with `build/baseline`, with `test2` both give 789 ok and 2 not ok, because of the configuration. Up to half an hour each |
| `bash build/work/pr/new/ft.sh <gcc> 5000 100 <label>` | 100 programs of `fuzztypes.py` at five settings, much faster than `fuzz.sh`. `ftred.py` there makes a failing one smaller |
| `cd build/work/pr/new; bash swrun.sh <gcc> 1 50` | Programs with big `switch` tables. Prints errors of the assembler (PR 104028) |
| `bash build/work/pr/new/up16/all.sh r41a=$PWD/build/work/opt/w41a` | The tests of the bugs in patch 32, on a 68000. `004_pr126153.c` and `009_pr127377.c` are not made for this CPU and always BAD |

For a change that is not only for the 68000 there are the tests in `bench/cpu/`, for 13 kinds of CPU:

| Command | What it shows |
|---|---|
| `bash build/work/cpuchk.sh r41a` | Compiles libgcc for every CPU, then runs the fixed bugs, exact floating point and the examples from GCC's list. 15 minutes |
| `bash bench/cpu/shipped.sh <gcc>` | The library that the compiler chooses itself, on every CPU. `cpuchk.sh` makes its own for each CPU, so it does not see if the installed ones are wrong. Not in `cpuchk.sh` |
| `GEN=fuzzswap.py CPUS="68020 68030f 68040 68060 2040" bash bench/cpu/fuzzfpu.sh <gcc> build/work/cpu-r41a 52000 60` | Random programs with `(x >> 16) & mask` on these CPUs (patch 39) |
| `bash build/work/cpu3.sh r41a` | The execute tests of GCC on every CPU, several hours. Run `cpuchk.sh` first. Only the three FPU tests of section 4 of BUGS.md may fail |

`build/work/opt/w41a/m68k-linux-gnu-gcc` is the trial compiler for the scripts in `bench/`. The result of `torture.sh` has to be the
same as in `build/work/t6`: 19 to 24 tests fail there with every version. Run it at `-O2`, `-O3` and `-Os`, each with
`-fomit-frame-pointer`.

Run `fuzz.sh` with all ten generators: without `GEN`, and with `GEN=` `fuzz64.py`, `fuzzexit.py`, `fuzzcopy.py`, `fuzzfind.py`, `fuzzbits.py`, `fuzzloop.py`, `fuzzvars.py`, `fuzzprod.py` and `fuzztypes.py`.
All of them have to give 0 differences. They also test `-O1`, where fewer passes run after ours: a mistake there only showed at that level.

## What went wrong before

- **Our programs all used `-O2`.** The Linux kernel uses `-Os`, and there our passes made some code longer: they only counted cycles. It also
  showed that GCC had no lengths for instructions (patch 29). New kinds of programs find more than another profile of the old ones.
- **Linux: failures in `stackinit`** only mean something if they stay with `CFLAGS_stackinit_kunit.o=-fno-defer-pop`. The test wants the stack
  pointer to be the same in two calls, which GCC does not promise. Patch 29 had these failures, patch 30 does not.
- **`tail --pid` does not wait on this computer.** Use `while kill -0 PID; do sleep 5; done` to start a test after another one. Tests that
  run at the same time hit their time limits.
- **Random programs only test what they contain.** `fuzz.py` used the early exit of patch 14 once in 987 functions. When you
  add an optimization, count how often the tests use it. If that is rare, write a generator for it, as `fuzz64.py`,
  `fuzzexit.py`, `fuzzcopy.py`, `fuzzfind.py`, `fuzzbits.py`, `fuzzloop.py`, `fuzzvars.py` and `fuzzprod.py`. The original GCC has to agree with itself on every new generator first.
- **Ideas that did not work, for patch 28.** Putting the address of a table in a register before a loop (`add.l #table,%a0`) must not be
  done before registers are assigned: it pushes other values on the stack. Afterwards the pass for free registers does it already. And a
  second counter in a loop (`subq.b #1,%d3 ; dbra %d0`) looks useless in Galaga, but another copy of the loop needs it.
- **Look at GCC's list of open m68k bugs** now and then. Patches 15 to 17 come from there. None of our tests had found these
  bugs, and our optimizations made one of them more frequent. On 30 December 2026 the list had 70 bugs for
  m68k. For patch 22 the wrong-code bugs of all CPUs were read too, as far as they are in GCC 16. PR 129742 (an argument below the stack
  pointer) is not in GCC 16. The example of PR 128820 works with and without our fix: we only saw the mistake in the source.
- **Fixing one bug can uncover a worse one.** Patch 22 took a wrong `bclr` away, and then a `bfclr` of the 68020 took its place that wrote
  into other memory. The test had only used masked bit numbers. Test the values that the bug needs, on every CPU.
- **No test used an FPU and calls together** before Actua Soccer. `bench/cpu/fuzzfpu.sh` does that now, and `cpuchk.sh` runs it. Its values
  are small whole numbers, so rounding cannot hide or cause a difference.
- **An example that works is not a proof.** The examples of PR 128637, 128638 and 128645 gave the right result on a 68000, so they were left open
  as harmless. They use `double` and 64-bit `long`, which the 68000 handles in parts. With `float` and `int` the programs were wrong. Write
  the example again with types of 4 bytes.
- **A fix from GCC can have a mistake too.** The one for PR 127377 made PR 128322. Look in the list for bugs that name the one you take.
- **An example that does not compile is not tested.** PR 129298 was "the same at all levels" because it needed a header. Look at what
  does not build, and at tests that stop at a time limit.
- **An instruction that steps a register** (`(%a0)+`) may use the same register in its other address in RTL, but the 68000 does it
  differently. `m68k_fix_stepped_registers` corrects this at the end, for all passes. `fatal_insn` there means a case that is
  not handled yet: better than wrong code.
- **Interrupt handlers** are only covered by `irq.sh`. A handler once used a register it had not saved.
- **Register pairs:** `d5` can be half of the 64 bit value in `d4:d5`. Use `m68k_mentions_p`, not `reg_mentioned_p`.
- **`reg_overlap_mentioned_p`** does not count a register that is only set.
- **`IN_RANGE (x, low, high)`** is true for almost everything when `high` is below `low`.
- **A change in `m68k.h`** compiles nearly all of GCC again, 8 minutes on 4 cores. `m68k.cc` takes 20 seconds.
- **`-B<folder>/`** silently uses the installed compiler when there is no `cc1` in the folder.
- **`m68k-linux-gnu-gcc` in `/usr/bin`** is the one of Ubuntu. Its libgcc does not work on a 68000. Put `toolchain/bin` first in
  `PATH`.
- **`float68000.S` and `double68000.S`** in libgcc are copies of the files in `runtime/` of the clang-68k project, with a header. When they
  change there, copy them again and run `bench/cpu/fpu.sh`.
- **libgcc** belongs to the compiler since patch 09. `bench/rebuild.sh` installs the compiler and all five libraries. The folder `build/gcc` has to be made
  with `--enable-multilib` for that, as `build.sh` does since patch 38. A change of `t-linux` or `t-mlibs` needs `s-mlib` in `build/gcc/gcc` to be moved away first. `mkv.sh` takes the installed libgcc, so
  that is not enough for a change in libgcc itself. `bench/cpu/libgcc.sh` makes one with the trial compiler.
- **`/tmp` has a quota.** Dumps with `-da` and `-g` can be gigabytes. When it is full, tests stop with strange results.
- **Moving an instruction to a way out of a loop** can make a new block between `jcc` and `dbra`. Then they no longer become one
  `dbcc`, and the loop is slower than before. The same when
  the block with the `jcc` is copied. `m68k_cannot_copy_insn_p` prevents that.
- **Our emulator had wrong times** until 1 January 2027: 2 cycles too few for `add.l`, `sub.l`, `and.l` and `or.l` between registers and most
  `muls`, 4 too few for `addq.w #1,%a0`, and every division as slow as the slowest. `bench/emulator-times.patch` corrects that in our copy of
  Musashi, `bench.sh` applies it. Cycles from before are 0 to 6% lower, the differences between compilers about the same. Do not compare old
  numbers with new ones. The old programs are in `build/work/emu-old`.
- **To check times of instructions:** `build/work/timing/run.sh` and `run2.sh` compare the emulator with Motorola's table and with Hatari, 672
  instructions. An ST rounds most of them up to 4 cycles, so there `lsl.l #3` takes 16 and not 14. Our emulator does not do that.
- **Measurements of Galaga** differ by up to 0.4% from run to run.

## Agreed with the user

- GCC stays at 16.2.0, no change to the development version.
- `-fsection-anchors` stays off: zlib's CRC gets 26% slower and Doom 1.8%.
- `-fipa-ra` stays off for the 68000. It gave wrong code and gained 0.05%.
- Xenophobe is left alone.
- `reports/` is not committed unless the user asks. It is only on this computer.
- Judge optimizations on real programs, not only on the small benchmarks.

`build/work/phst/new`, the copy of Pheonix for `cmpc.sh`, is older than the game. It is fine for comparing compilers. To test the real game,
give `build/work/ph/ph` the `pheonix.bin` from its `build_atari`.

To go back, `build/work/` has older compilers. The number is that of the last patch in it:

| Folder | Has the patches |
|---|---|
| `backup39` | 01 to 34 and 36 to 39, all five libraries in `lib` |
| `backup37`, `backup36` | 01 to 34 and 36, 37; 01 to 34 and 36 |
| `backup34`, `backup33`, `backup32`, `backup30` | 01 to 34, 33, 32, 30 |
| `backup29`, `backup28`, `backup27`, `backup26` | 01 to 29, 28, 27, 26 |
| `backup24` | 01 to 24 |
| `backup22`, `backup21`, `backup20` | 01 to 22, 21, 20 |
| `backup18`, `backup17`, `backup16` | 01 to 18, 17, 16 |
| `backup14` | 01 to 14 |
| `backup` | 01 to 12, with the games built with it |
