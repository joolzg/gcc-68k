# Handover, 30 December 2026

The compiler works and is installed in `toolchain/`, with patches 01 to 18. Patches 15 to 17 fix seven wrong-code bugs of GCC
itself. All games are built with the installed compiler, or have the same code as with it.
Other programs should be built again.

[README.md](README.md) has what each patch does, how to build, and the scripts in `bench/`. This file has the rest: where
things stand, what is open, and what went wrong before.

## Where things stand

Cycles on an emulated 68000 without the wait states of the ST, at `-O2`. Fewer is better.

| Program | Our GCC | rg-cc 0.12.59 | Difference |
|---|--:|--:|--:|
| CoreMark, 10 rounds | 27,583,506 | 30,996,514 | -11.0% |
| zlib, compressing 100,000 bytes | 177,211,066 | 233,696,134 | -24.2% |
| zlib, decompressing them | 18,815,800 | 20,644,696 | -8.9% |
| Doom8088ST, 128 pictures | 331,181,806 | 378,854,986 | -12.6% |

In the games: the C code of Galaga takes about 53,600 cycles per game step (54,282 before patch 14), Pheonix 10,518 to 10,815.

| Game | Built with patches 01 to 18 | Tested by running |
|---|---|---|
| Galaga | yes | yes, 1,200 steps, memory the same as before |
| Pheonix | yes | yes, three seeds, plays the same. The TT version is not tested |
| Tempest | yes | **no** |
| Asteroids, BattleZone | no, but their code is the same | **no** |
| StarWars | yes, the program is the same as before | yes in Hatari, an earlier version |

## Open work, in this order

1. **Play Asteroids, BattleZone and Tempest** for a while.
2. **Two open bugs of GCC that are still in our compiler.** Neither gives wrong code in a C program with normal flags:
   a compiler crash with `-mpcrel` ([PR 80786](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=80786)), and a wrong result of functions that use
   `__builtin_eh_return`, which only libgcc does, for C++ exceptions
   ([PR 126736](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=126736)).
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

4. **More speed.** Make a profile of Doom and Galaga and take the most expensive pattern that is left. Do not go on with saving
   registers: a perfect solution would gain about 1% in Doom, 0.5% in CoreMark and nothing in zlib.

## Changing the compiler

1. Edit `src/gcc-16.2.0`. It is not in git, so **a change that is not in `patches/` is lost** when `src/` is made again.
2. `bash build/work/mkv.sh r15a` makes a trial compiler, without touching the installed one.
3. Test it (next section).
4. Make a new patch with `diff -u` against the source with all earlier patches. Apply all patches to a clean copy of
   `build/upstream/gcc-16.2.0` and compare it with `src/`. Add a line to the table in the README.
5. Ask the user before you install (`bench/rebuild.sh`), commit, push or rebuild the games. Other sessions build the games with
   the installed compiler.

## Tests

`build/work` has the setup for real programs and games. It is not in git and only on this computer. `r14a` in it is
the installed compiler, with patches 01 to 18, to compare with. The user wants at most 4 cores in use for tests, all of them
together: put `taskset -c 0-3` in front, and use `JOBS=4` or less. For a trial compiler `r15a`:

| Command | What it shows |
|---|---|
| `bash build/work/chk.sh r15a r14a 500 80` | CoreMark, zlib and Doom, and 80 random programs from seed 500 |
| `cd build/work; bash opt/gal.sh r15a -B$PWD/opt/r15a/` | Galaga in Hatari. `galdyn/r15a/z80.bin` has to be the same as `galdyn/r8b/z80.bin` |
| `bash build/work/snd/cmpc.sh r15a -B$PWD/build/work/opt/r15a/` | Sound of BattleZone, all C code, Pheonix with three seeds. Prints DIFFERENT if it plays differently |
| `cd build/work/rgcc; python3 -I allasm.py r15a` | Code of all games in `as/r15a`. Use it with `bench/saved.py`, and `diff -rq` it with `as/r14a` to see if a change affects the games |
| `python3 -I build/work/overlap.py build/work/rgcc/as/r15a/*.s` | Instructions with the bug of patch 15. Those with the stack pointer are normal pushes |
| `bash build/work/pr/run.sh r15a $PWD/build/work/opt/w15a/m68k-linux-gnu-gcc` | The examples of patches 15 and 16. All 14 have to be right |
| `cd build/work/ex/h; bash bp.sh doom rgn -O2` | The same programs with rg-cc |

`build/work/opt/w15a/m68k-linux-gnu-gcc` is the trial compiler for the scripts in `bench/`. The result of `torture.sh` has to be the
same as in `build/work/t6`: 19 to 24 tests fail there with every version. Run it at `-O2`, `-O3` and `-Os`, each with
`-fomit-frame-pointer`.

Run `fuzz.sh` with all four generators: without `GEN`, and with `GEN=fuzz64.py`, `GEN=fuzzexit.py` and `GEN=fuzzcopy.py`. All of
them have to give 0 differences. They also test `-O1`, where fewer passes run after ours: a mistake there only showed at that level.

## What went wrong before

- **Random programs only test what they contain.** `fuzz.py` used the early exit of patch 14 once in 987 functions. When you
  add an optimization, count how often the tests use it. If that is rare, write a generator for it, as `fuzz64.py`,
  `fuzzexit.py` and `fuzzcopy.py`. The original GCC has to agree with itself on every new generator first.
- **Look at GCC's list of open m68k bugs** now and then. Patches 15 to 17 come from there. None of our tests had found these
  bugs, and our optimizations made one of them more frequent. On 30 December 2026 the list had 70 bugs. All titles were read,
  and the reports and examples of those that can matter for a 68000 without FPU. PR 129742 (an argument below the stack
  pointer) is not in GCC 16. The example of PR 128820 works with and without our fix: we only saw the mistake in the source.
- **An instruction that steps a register** (`(%a0)+`) may use the same register in its other address in RTL, but the 68000 does it
  differently. `m68k_fix_stepped_registers` corrects this at the end, for all passes. `fatal_insn` there means a case that is
  not handled yet: better than wrong code.
- **Interrupt handlers** are only covered by `irq.sh`. A handler once used a register it had not saved.
- **Register pairs:** `d5` can be half of the 64 bit value in `d4:d5`. Use `m68k_mentions_p`, not `reg_mentioned_p`.
- **`reg_overlap_mentioned_p`** does not count a register that is only set.
- **`IN_RANGE (x, low, high)`** is true for almost everything when `high` is below `low`.
- **`-B<folder>/`** silently uses the installed compiler when there is no `cc1` in the folder.
- **`m68k-linux-gnu-gcc` in `/usr/bin`** is the one of Ubuntu. Its libgcc does not work on a 68000. Put `toolchain/bin` first in
  `PATH`.
- **libgcc** belongs to the compiler since patch 09. `bench/rebuild.sh` installs both. `mkv.sh` takes the installed libgcc, so
  that is not enough for a change in libgcc itself.
- **`-flto` uses an old compiler.** `bench/rebuild.sh` installs `cc1` and `cc1plus` but not `lto1`, which is from 29 December and
  lacks the later patches. Do not use `-flto` before that is changed.
- **`/tmp` has a quota.** Dumps with `-da` and `-g` can be gigabytes. When it is full, tests stop with strange results.
- **Moving an instruction to a way out of a loop** can make a new block between `jcc` and `dbra`. Then they no longer become one
  `dbcc`, and the loop is slower than before. `m68k_dbcc_exit_p` prevents it.
- **Measurements of Galaga** differ by up to 0.4% from run to run.

## Agreed with the user

- GCC stays at 16.2.0, no change to the development version.
- `-fsection-anchors` stays off: zlib's CRC gets 26% slower and Doom 1.8%.
- `-fipa-ra` stays off for the 68000. It gave wrong code and gained 0.05%.
- Xenophobe is left alone.
- `reports/` is not committed unless the user asks. It is only on this computer.
- Judge optimizations on real programs, not only on the small benchmarks.

To go back: `build/work/backup17` has the compiler before patch 18, `backup16` the one before 17, `build/work/backup14` has the compiler before patches 15 and 16, `build/work/backup` the one before 13 and 14
and the games built with it.
