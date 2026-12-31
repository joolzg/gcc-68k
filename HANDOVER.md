# Handover, 1 January 2027

The compiler works and is installed in `toolchain/`, with patches 01 to 30. Patches 15 to 17, 22 and 23 fix
wrong-code bugs of GCC itself. All six games are built with the installed compiler. Other programs should be built again, mainly
those with `float` or `double`: libgcc is new too.

[README.md](README.md) has what each patch does, how to build, and the scripts in `bench/`. This file has the rest: where
things stand, what is open, and what went wrong before.

## Where things stand

Cycles on an emulated 68000 without the wait states of the ST, at `-O2`. Fewer is better.

| Program | Our GCC | Original GCC | Difference | rg-cc 0.12.59 | Difference |
|---|--:|--:|--:|--:|--:|
| CoreMark, 10 rounds | 26,986,362 | 32,084,930 | -15.9% | 30,996,514 | -12.9% |
| zlib, compressing 100,000 bytes | 173,533,396 | 220,535,416 | -21.3% | 233,696,134 | -25.7% |
| zlib, decompressing them | 17,667,566 | 20,540,006 | -14.0% | 20,644,696 | -14.4% |
| Doom8088ST, 128 pictures | 324,833,336 | 385,667,496 | -15.8% | 378,854,986 | -14.3% |

In the games: the C code of Galaga takes about 53,200 cycles per game step (59,279 with the original GCC), Pheonix 10,012 to 10,215
(11,720 to 12,005), the sound of BattleZone 2,811 (3,552). [README.md](README.md) has the sizes too. To measure the original again, use
the label `orig` for `gal.sh`, `cmpc.sh` and `bp.sh` with `-B` of `build/work/opt/orig/`; `opt/inst/` is the installed compiler.

| Game | Built with patches 01 to 30 | Tested by running |
|---|---|---|
| Galaga | yes | yes, 1,200 steps, memory the same as before |
| Pheonix | yes | yes, three seeds, plays the same. The TT version is not tested |
| BattleZone | yes | yes in Hatari, the user listened to the sound |
| Asteroids, Tempest, StarWars | yes | started in Hatari on 1 January and they looked right. The user did not say yet if everything was good, mainly the sound |

## Open work, in this order

1. **Asteroids, Tempest and StarWars:** ask the user if they played well, see above.
2. **Known bugs of GCC:** patch 22 fixes about 70 from GCC's list, for all 680x0 and ColdFire CPUs, and those we found ourselves.
   [BUGS.md](BUGS.md) has our own bugs and what is left. New bugs go in there at once. Bugs of the 68000 come first.
3. **Send the bug reports.** The texts are in `reports/`. The user sends them, in their own words: GCC has
   [rules about AI](https://gcc.gnu.org/ai-policy.html) and does not take patches written by one.

   | Text | Our patch | At GCC |
   |---|---|---|
   | `gcc-push-shift32-bug.md` | 13 | not reported yet |
   | `gcc-reload-bug.md` | 06 | not reported yet |
   | `gcc-pr128524-comment.md` | 03 | half of it reported, as PR 128524 |
   | `gcc-pr125728-comment.md` | 05 | reported as PR 125728, with the same fix |
   | no text yet | 15 | half of it reported, as [PR 123853](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=123853). 64 bit copies that read at the wrong place are not in it |
   | not needed | 16 | reported as [PR 129019](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=129019), with the same fix |
   | not needed | 17 | all four are reported: PR 66087, 127585, 128820 and 128845 |
   | not needed | 18 | the crash is reported as [PR 127300](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=127300), with `-O1 -fext-dce`. It also happens at `-O2`: `bench/fuzz64.py 994103` |
   | no text yet | 22 | our own bugs in [BUGS.md](BUGS.md), and our fixes for PR 129298 and 129851, for which GCC has none |
   | no text yet | 20 | the crash in combine: we did not find it in the list of m68k bugs, `build/work/pr/t/combine-crash.c` is the example. PR 80786 and 126736 are reported |

4. **More speed.** Ways to find something:
   - Make a profile of Doom, Galaga and Pheonix and take the most expensive pattern that is left. For Pheonix: `build/work/ph/php` is the
     game with a profile, `ph/top.py` lists the functions, `hot.py` shows their code.
   - `build/work/ex/h/flags.sh <version> <flag>...` switches GCC's own optimizations off one by one. That is how a part of patch 30 was
     found: some of them are for CPUs with many registers. Then find out *which part* does the harm, as a flag is mostly good and bad.
     Still open: `-fno-tree-fre` (Doom 0.2% faster, CoreMark 2.5% slower) and `-fno-tree-dominator-opts` (CoreMark 0.6% faster, Doom
     0.3% slower).
   - `build/work/dead.py all 20 <folder>` lists instructions whose result is not needed: about 2% in the games.

   Open ideas:
   - Checks if an address is in a range, `add.l #-16384,%d1 ; cmp.l #4095,%d1`, can be done with `lea` and `cmp.w` (10 places in Pheonix, a
     few cycles).
   - `-flto` works and the games play the same with it. The README has the numbers. It is not in use, the user decides that per game.

   Tried without success, do not start again:
   - Places in low memory as extra registers. `$800.w` costs the same as `8(%sp)`, so it is at most 0.2%, measured with
     `build/work/d8.py`. The user dropped it, also for global variables.
   - `(%a0)+` for loops that read the next character first (16 places in the games, only when text is printed).
   - Register pairs of the Z80 as plain numbers (Galaga 9% slower).
   - `window + best_len` outside the loop of zlib (0.8% in zlib, nothing elsewhere).
   - Saving registers in another way: a perfect solution would gain about 1% in Doom, 0.5% in CoreMark and nothing in zlib.

## Changing the compiler

1. Edit `src/gcc-16.2.0`. It is not in git, so **a change that is not in `patches/` is lost** when `src/` is made again.
2. `bash build/work/mkv.sh r31a` makes a trial compiler, without touching the installed one.
3. Test it (next section).
4. Make a new patch with `diff -u` against the source with all earlier patches. Apply all patches to a clean copy of
   `build/upstream/gcc-16.2.0` and compare it with `src/`. Add a line to the table in the README.
5. Ask the user before you install (`bench/rebuild.sh`), commit, push or rebuild the games. Other sessions build the games with
   the installed compiler.

## Tests

`build/work` has the setup for real programs and games. It is not in git and only on this computer. `r30k` in it is
the installed compiler, with patches 01 to 30, to compare with. Its results on Linux are in `ex/repos/r30k-*`.
The user wants at most 4 cores in use for tests, all of them
together: put `taskset -c 0-3` in front, and use `JOBS=4` or less. For a trial compiler `r31a`:

| Command | What it shows |
|---|---|
| `bash build/work/fullchk.sh r31a r30k 1700000` | **All of the checks below**, on 4 cores, results in `build/work/cr31a`. Use a new seed every time |
| `bash build/work/chk.sh r31a r30k 500 80` | CoreMark, zlib and Doom, and 80 random programs from seed 500 |
| `cd build/work; bash opt/gal.sh r31a -B$PWD/opt/r31a/` | Galaga in Hatari. `galdyn/r31a/z80.bin` has to be the same as `galdyn/r8b/z80.bin` |
| `bash build/work/snd/cmpc.sh r31a -B$PWD/build/work/opt/r31a/` | Sound of BattleZone, all C code, Pheonix with three seeds. Prints DIFFERENT if it plays differently |
| `cd build/work/rgcc; python3 -I allasm.py r31a` | Code of all games in `as/r31a`. Use it with `bench/restored.py`, and `diff -rq` it with `as/r30k` to see if a change affects the games |
| `python3 -I build/work/overlap.py build/work/rgcc/as/r31a/*.s` | Instructions with the bug of patch 15. Those with the stack pointer are normal pushes |
| `bash build/work/pr/run.sh r31a $PWD/build/work/opt/w31a/m68k-linux-gnu-gcc` | The examples of patches 15 and 16. All 14 have to be right |
| `cd build/work/ex/h; bash bp.sh doom rgn -O2` | The same programs with rg-cc |
| `bench/linux.sh`, see its start | Linux 7.3.5 with 453 files at `-Os`, and with its own tests at `-O2` and `-Os`: 243 test results in `test`, 791 in `test2`. Compare with `build/baseline`, with `test2` both give 789 ok and 2 not ok, because of the configuration. Up to half an hour each |

For a change that is not only for the 68000 there are the tests in `bench/cpu/`, for 13 kinds of CPU:

| Command | What it shows |
|---|---|
| `bash build/work/cpuchk.sh r31a` | Compiles libgcc for every CPU, then runs the fixed bugs, exact floating point and the examples from GCC's list. 15 minutes |
| `bash build/work/cpu3.sh r31a` | The execute tests of GCC on every CPU, several hours. Run `cpuchk.sh` first. Only the three FPU tests of section 4 of BUGS.md may fail |

`build/work/opt/w31a/m68k-linux-gnu-gcc` is the trial compiler for the scripts in `bench/`. The result of `torture.sh` has to be the
same as in `build/work/t6`: 19 to 24 tests fail there with every version. Run it at `-O2`, `-O3` and `-Os`, each with
`-fomit-frame-pointer`.

Run `fuzz.sh` with all eight generators: without `GEN`, and with `GEN=` `fuzz64.py`, `fuzzexit.py`, `fuzzcopy.py`, `fuzzfind.py`, `fuzzbits.py`, `fuzzloop.py` and `fuzzvars.py`.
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
  `fuzzexit.py`, `fuzzcopy.py`, `fuzzfind.py`, `fuzzbits.py`, `fuzzloop.py` and `fuzzvars.py`. The original GCC has to agree with itself on every new generator first.
- **Ideas that did not work, for patch 28.** Putting the address of a table in a register before a loop (`add.l #table,%a0`) must not be
  done before registers are assigned: it pushes other values on the stack. Afterwards the pass for free registers does it already. And a
  second counter in a loop (`subq.b #1,%d3 ; dbra %d0`) looks useless in Galaga, but another copy of the loop needs it.
- **Look at GCC's list of open m68k bugs** now and then. Patches 15 to 17 come from there. None of our tests had found these
  bugs, and our optimizations made one of them more frequent. On 30 December 2026 the list had 70 bugs for
  m68k. For patch 22 the wrong-code bugs of all CPUs were read too, as far as they are in GCC 16. PR 129742 (an argument below the stack
  pointer) is not in GCC 16. The example of PR 128820 works with and without our fix: we only saw the mistake in the source.
- **Fixing one bug can uncover a worse one.** Patch 22 took a wrong `bclr` away, and then a `bfclr` of the 68020 took its place that wrote
  into other memory. The test had only used masked bit numbers. Test the values that the bug needs, on every CPU.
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
| `backup29`, `backup28`, `backup27`, `backup26` | 01 to 29, 28, 27, 26 |
| `backup24` | 01 to 24 |
| `backup22`, `backup21`, `backup20` | 01 to 22, 21, 20 |
| `backup18`, `backup17`, `backup16` | 01 to 18, 17, 16 |
| `backup14` | 01 to 14 |
| `backup` | 01 to 12, with the games built with it |
