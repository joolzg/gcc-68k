# Handover, 1 January 2027

The compiler works and is installed in `toolchain/`, with patches 01 to 34, 36 and 37 (35 is not in use, see `patches/unused/`). Patches 15 to 17, 22, 23 and 31 to 33 fix
wrong-code bugs of GCC itself. Galaga is built with patches 01 to 32, Tempest with all, the other four with 01 to 30. Patches 31 to 33 do not change
their code. Patch 34 changes a little in Galaga, Pheonix, BattleZone and Tempest, and 36 one loop each in Asteroids and
BattleZone, but no speed that is worth a new build. Programs that use an FPU have to be built again (patch 33). Other programs should be built again, mainly
those with `float` or `double`: libgcc is new too.

Patch 37 changes one file each in Galaga, Pheonix, StarWars, Tempest and the TT version of BattleZone. In Tempest `x * 32000` takes
50 cycles in place of 76, but it is done so rarely that a picture is only 16 cycles of 440,000 faster. Only Tempest was built again with it,
and played in Hatari, all eight files. Qix is built with patches 01 to 34 and 36.

[README.md](README.md) has what each patch does, how to build, and the scripts in `bench/`. This file has the rest: where
things stand, what is open, and what went wrong before.

## Where things stand

Cycles on an emulated 68000 without the wait states of the ST, at `-O2`. Fewer is better.

| Program | Our GCC | Original GCC | Difference | rg-cc 0.12.59 | Difference |
|---|--:|--:|--:|--:|--:|
| CoreMark, 10 rounds | 27,408,824 | 32,646,592 | -16.0% | 31,154,728 | -12.0% |
| zlib, compressing 100,000 bytes | 179,134,594 | 229,460,122 | -21.9% | 240,130,052 | -25.4% |
| zlib, decompressing them | 18,697,012 | 21,417,646 | -12.7% | 21,459,252 | -12.9% |
| Doom8088ST, 128 pictures | 326,306,002 | 393,302,534 | -17.0% | 378,977,356 | -13.9% |

In the games: the C code of Galaga takes about 53,100 cycles per game step (59,279 with the original GCC), Pheonix 10,042 to 10,244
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
   - First a way to measure: our emulator counts cycles of a 68000. A 68030 needs its caches counted too, and the 68882. QEMU does not count
     cycles. See how exact Hatari is for a TT.
   - Make a profile of a match, and look at the code of the most expensive functions.
   - See which of our passes help there too.
   - A libgcc for the 68020 and up. There is only one now, built for the 68000, so `-msoft-float` (a Falcon without FPU) is slower than it
     could be. `-mcpu=68030` uses the FPU unless there is `-msoft-float`.

   To think about in the future, both seen in `DrawMOB` of Actua Soccer (`Frontend/sprite.c`):
   - An idea of the user: reserve the place for the arguments once in front of a loop, and store them with `move.l %d2,4(%sp)` and
     `move.l %d5,(%sp)`, so that no `lea 12(%sp),%sp` is needed in every round. All arguments have to be stored every time, as the
     called function may change them. On a 68000 this saves 8 cycles per round with one argument and 4 with two, nothing with three, and loses
     4 with four (calculated, for arguments in registers; `pea` is often better as it is). Not measured on a 68030. The TT version has
     about 250 loops with one call, some 210 of them with one to three arguments.
   - `add.l #640,%d4` in a loop as `lea 640(%a2),%a2`, if an address register is free: 8 cycles in place of 16, and 2 bytes shorter.

## Changing the compiler

1. Edit `src/gcc-16.2.0`. It is not in git, so **a change that is not in `patches/` is lost** when `src/` is made again.
2. `bash build/work/mkv.sh r38a` makes a trial compiler, without touching the installed one.
3. Test it (next section).
4. Make a new patch with `FILES=files38 bash build/work/mkpatch.sh 38-name build/work/hdr38` (`files38` is the list of changed files, `hdr38` the
   text at the start). It has to print `different: 0`. By hand: `diff -u` against the source with all earlier patches. Apply all patches to a clean copy of
   `build/upstream/gcc-16.2.0` and compare it with `src/`. Add a line to the table in the README.
5. Ask the user before you install (`bench/rebuild.sh`), commit, push or rebuild the games. Other sessions build the games with
   the installed compiler.

## Tests

`build/work` has the setup for real programs and games. It is not in git and only on this computer. `r37e` in it is
the installed compiler, with patches 01 to 34, 36 and 37, to compare with. Linux was last booted with `r37d`, which makes the same code, its own tests last ran with `r30k` (01 to 30). The results are in `ex/repos/`.
The user wants at most 4 cores in use for tests, all of them
together: put `taskset -c 0-3` in front, and use `JOBS=4` or less. For a trial compiler `r38a`:

| Command | What it shows |
|---|---|
| `bash build/work/fullchk.sh r38a r37e 1700000` | **All of the checks below**, on 4 cores, results in `build/work/cr38a`. Use a new seed every time |
| `bash build/work/chk.sh r38a r37e 500 80` | CoreMark, zlib and Doom, and 80 random programs from seed 500 |
| `cd build/work; bash opt/gal.sh r38a -B$PWD/opt/r38a/` | Galaga in Hatari. `galdyn/r38a/z80.bin` has to be the same as `galdyn/r8b/z80.bin` |
| `bash build/work/snd/cmpc.sh r38a -B$PWD/build/work/opt/r38a/` | Sound of BattleZone, all C code, Pheonix with three seeds. Prints DIFFERENT if it plays differently |
| `cd build/work/rgcc; python3 -I allasm.py r38a` | Code of all games in `as/r38a`. Use it with `bench/restored.py`, and `diff -rq` it with `as/r37e` to see if a change affects the games |
| `PATH=$PWD/toolchain/bin:$PATH python3 -I build/work/cmpgames.py backup36` | Which files of the games get other code from the installed compiler than from the one in `backup36`. All six games with their TT and Falcon versions, so it shows which to build again |
| `bash bench/copytest.sh <gcc> build/baseline/bin/m68k-linux-gnu-gcc` | Copies that test the value (patch 36). 0 wrong, and not 0 copies. Not in `fullchk.sh` |
| `python3 -I build/work/overlap.py build/work/rgcc/as/r38a/*.s` | Instructions with the bug of patch 15. Those with the stack pointer are normal pushes |
| `bash build/work/pr/run.sh r38a $PWD/build/work/opt/w38a/m68k-linux-gnu-gcc` | The examples of patches 15 and 16. All 14 have to be right |
| `cd build/work/ex/h; bash bp.sh doom rgn -O2` | The same programs with rg-cc |
| `bench/linux.sh`, see its start | Linux 7.3.5 with 453 files at `-Os`, and with its own tests at `-O2` and `-Os`: 243 test results in `test`, 791 in `test2`. Compare with `build/baseline`, with `test2` both give 789 ok and 2 not ok, because of the configuration. Up to half an hour each |
| `bash build/work/pr/new/ft.sh <gcc> 5000 100 <label>` | 100 programs of `fuzztypes.py` at five settings, much faster than `fuzz.sh`. `ftred.py` there makes a failing one smaller |
| `cd build/work/pr/new; bash swrun.sh <gcc> 1 50` | Programs with big `switch` tables. Prints errors of the assembler (PR 104028) |
| `bash build/work/pr/new/up16/all.sh r38a=$PWD/build/work/opt/w38a` | The tests of the bugs in patch 32, on a 68000. `004_pr126153.c` and `009_pr127377.c` are not made for this CPU and always BAD |

For a change that is not only for the 68000 there are the tests in `bench/cpu/`, for 13 kinds of CPU:

| Command | What it shows |
|---|---|
| `bash build/work/cpuchk.sh r38a` | Compiles libgcc for every CPU, then runs the fixed bugs, exact floating point and the examples from GCC's list. 15 minutes |
| `bash build/work/cpu3.sh r38a` | The execute tests of GCC on every CPU, several hours. Run `cpuchk.sh` first. Only the three FPU tests of section 4 of BUGS.md may fail |

`build/work/opt/w38a/m68k-linux-gnu-gcc` is the trial compiler for the scripts in `bench/`. The result of `torture.sh` has to be the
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
- **libgcc** belongs to the compiler since patch 09. `bench/rebuild.sh` installs both. `mkv.sh` takes the installed libgcc, so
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
| `backup36` | 01 to 34 and 36 |
| `backup34`, `backup33`, `backup32`, `backup30` | 01 to 34, 33, 32, 30 |
| `backup29`, `backup28`, `backup27`, `backup26` | 01 to 29, 28, 27, 26 |
| `backup24` | 01 to 24 |
| `backup22`, `backup21`, `backup20` | 01 to 22, 21, 20 |
| `backup18`, `backup17`, `backup16` | 01 to 18, 17, 16 |
| `backup14` | 01 to 14 |
| `backup` | 01 to 12, with the games built with it |
