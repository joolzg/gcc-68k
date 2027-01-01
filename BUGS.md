# New bugs of GCC found here

Bugs that we found ourselves in GCC 16.2, so without a number (PR) of GCC's bug list. Bugs that others reported have their
number at the start of the patches, most of them in `patches/22-fix-known-bugs.patch`.

State: *fixed* = in patch 22, or in another one where it says so. "Reported" says if GCC knows about it. Their list was searched on
1 January 2027. `reports/gcc-bug-reports.md` (only on this computer) has the facts for each report. GCC takes no patches written
by an AI, so a report has to be in your own words.

Order of work: bugs that affect the 68000 come first, then those of the other CPUs. So the 68000 is also the first in every test.

## 1. Bugs that affect the 68000

### Compiler

| # | Bug | Example | Seen to fail | State | Reported |
|---|---|---|---|---|---|
| 1 | `adddi_lshrdi_63`: the index register is overwritten by the first load and then used for the second one | `long long f(unsigned long long *p, int i) { return p[i] + (p[i] >> 63); }` | yes, 68000, `-O1` and up | fixed | no |
| 2 | `ashrdi_const32_mem`: the scratch register can be the index register of the address that is written after it | `p[i] = *q >> 32;` with `long long` | no, found by reading | fixed | no |
| 4 | `ashldi_sexthi`: the scratch register can be the address register of the result | `*p = (long long)*q << 32;` with `short *q` | no, found by reading | fixed | no |
| 5 | `ashldi_sexthi` with `*--p`: the low half is cleared before the source is read, wrong if they overlap | `*--p = (long long)*q << 32;` | no, found by reading | fixed | no |
| 15 | A 64-bit copy whose destination steps an address register, and whose source uses the same register: the second half is read 4 bytes too far. Related to PR 123853, but it needs no late-combine | `do { *(long long *)d = *(long long *)(d + k); d += 8; } while (--n);` with `char *d; long k;` | yes, 68000 and 68020, `-O1` and up, with reload and LRA | fixed in patch 15 | no |
| 16 | `x << 32` on the stack is pushed as an argument from the wrong place | `reports/` | yes, 68000, `-O1` | fixed in patch 13 | no |
| 17 | `combine_reloads` uses a register before it is loaded | `reports/` | yes, 68000, `-O1` | fixed in patch 06 | no |
| 18 | The compiler crashes in `simplify_subreg` at `-O2` if a volatile variable is in a shift | `a[p & 63] &= (unsigned short)(16u ^ v) >> 8;` | yes, 68000 | fixed in patch 20 | no |
| 14 | There is no `length` attribute, so every instruction counts as 0 bytes. The limits for copied code in `bb-reorder.cc` and `shrink-wrap.cc` never apply. No wrong programs, but 4 to 7% more code | any large program with `-O2` | yes, 68000 | fixed, with an estimate | no |

### Software floating point (libgcc), all CPUs without an FPU

| # | Bug | Example | Seen to fail | State | Reported |
|---|---|---|---|---|---|
| 6 | `__divdf3`: a number divided by zero gives NaN and not infinity if the low 32 bits of the number are not zero | `1.1 / 0.0` | yes, 68000 | fixed | no |
| 7 | `__muldf3`: infinity times NaN gives infinity | `inf * nan` | yes, 68000 | fixed | no |
| 8 | `__subsf3`, `__addsf3`: the result zero is -0 if the first number is negative | `-2.0f + 2.0f` | yes, 68000 | fixed | no |
| 9 | `__gtxf2`, `__gexf2` (`long double`): true if a number is NaN | `nan > 1.0L` | yes, 68000 | fixed, with PR 128893 | no |
| 10 | `__divdf3`: the bit that says that a result is not exact is lost, so the last bit of a division is sometimes wrong | `0x1.fffffffffffffp+0 / 0x1.ffffffffffffep+0` gives 1.0 | yes, 68000, 18 of 1000 difficult cases | fixed | no |
| 12 | `__cmpdf2`: infinity compared with a NaN whose high 32 bits are those of infinity gives "greater" and not "unordered" | `INFINITY > nan` with the NaN `0x7ff0000000000001`. The usual NaN is `0x7fffffffffffffff` and works | yes, 68000 | fixed in patch 23 | no |

## 2. Bugs of other CPUs only

| # | Bug | Example | Seen to fail | State | Reported |
|---|---|---|---|---|---|
| 3 | `fix_truncdfsi2`, `hi2`, `qi2` (68040): the same with the two scratch registers of a conversion to an integer in memory | `p[i] = d;` with `int *p; double d;` | no, found by reading | fixed | no |
| 13 | 68020 to 68060: clearing bit `n` of a byte in memory, with `n` of 8 or more, clears a bit in the memory **in front of** the byte. The combiner makes a bit-field of it, and `bfclr` takes any position. The byte should stay the same. In the original compiler it is a wrong bit in the byte itself (PR 126121); patch 22 fixed that and so uncovered this one | `*p &= ~(1 << n);` with `unsigned char *p` | yes, 68020, 68040, and GCC 17 of 27 December 2026 | fixed in patch 23 | no |
| 19 | All CPUs with an FPU: a `float` in `fp0` or `fp1` that is kept over a call is saved with its 12 bytes (8 on ColdFire) and read back as a `float` from the last 4 of them, which is garbage. GCC thinks that a register can be read in any mode, as the 68k port does not define `TARGET_CAN_CHANGE_MODE_CLASS`. The pass "late combine" then does it | `fmove.x %fp1,-28(%fp)` and later `fmove.s -20(%fp),%fp0`. Needs more values than there are other FPU registers, as in `init_anim` of Actua Soccer | yes, 68030 and 68040, `-O2`, `-O3` and `-Os`, and ColdFire, also with the original GCC. The code is the same in GCC 17 | fixed in patch 33 | no |
| 20 | No wrong results, only slow: `include/longlong.h` says that the 68020, 68030, 68040 and CPU32 multiply 32x32 to 64 bits and divide 64 by 32 bits, but it only tests `__mc68020__`. GCC does not define that for `-mcpu=68030` and `-mcpu=68040`, so a libgcc built for these uses the code of the 68000 for 64-bit division and multiplication, and does not use `bfffo` | build libgcc with `-mcpu=68030` and look at `__divdi3`: 32/32 bit divisions and `mulu.w`, no 64/32 bit `divu.l` | yes, 68030. For the 68040 only the missing macro was checked | fixed in patch 38 | no, and not searched yet |

## 3. Not a bug on Linux, but wrong for us

| # | What | Example | Seen to fail | State |
|---|---|---|---|---|
| 11 | Nested functions whose address is taken call Linux (`trap #0`) to clear the cache. Without Linux, as on an Atari ST, this crashes. The 68000 and 68010 have no cache, so they do not make the call any longer. From the 68020 on the call is needed, because there is a cache. A program without Linux then needs its own `__clear_cache` or `trap #0` handler | `int f(int a) { int g(int b) { return a + b; } return call(g); }` | yes, 68000 | fixed for 68000 and 68010 |

A mistake of our own, not of GCC: until patch 38 there was only a libgcc for the 68000. A program for an FPU got wrong numbers from
its functions that return `float`, `double` or complex numbers, as they are in `d0` and not in `fp0`: `(double)x` with a 64 bit `x`, for example.
Seen on the 68020 to 68060. `bench/cpu/shipped.sh` tests it; the tests before made their own libgcc for each CPU, so they did not see it.

A mistake of our own patch 20, not of GCC: with `-mpcrel`, a store to a global variable became `move.l %d0,(x:w,%pc)`, which no 68k has. The
assembler gives an error, so there are no wrong programs. Patch 26 fixes it.

## 4. By design: the FPU rounds differently

The original compiler gives the same results in all of these cases.

- **68020 and 68030 with an FPU, and `-m68020-40`, `-m68020-60`:** the 68881 calculates with 64 bits of mantissa, and GCC keeps the extra
  bits until a value is stored in memory. So `x + small == x` can be false where it is true elsewhere (PR 95921 is about the same for
  `sqrt`). Three tests of GCC fail because of this: `ieee/20030331-1`, `ieee/mul-subnormal-single-1` and `ieee/pr109008`. With
  `-fexcess-precision=standard` they pass.
- **68040, 68060 and ColdFire with an FPU:** extremely small results are rounded twice, once in the register and once when they are
  stored, so the last bit can be wrong. This is about `float` values below 1.2e-38. `ieee/mul-subnormal-single-1` fails, also with
  `-fexcess-precision=standard`.

## 5. Known at GCC, and not fixed here

Bugs from GCC's list that we looked at for patch 22 and left open.

| PR | What | Why it is open |
|---|---|---|
| 98262 | `a6` in the list of an `asm` | GCC says that `a6` cannot be used there. No wrong program |
| 121847, 128546 | Compiler crashes with the new register allocator | Only with `-mlra`, which is off for us |
| 121941 | Thread-local variables, weak symbols | Only for Linux |
| 122108, 123816, 123915 | Fixed-point types (`_Accum`, `_Fract`) | Cannot happen: our target does not have these types, the compiler gives an error |
| 28889, 28896 | `-fstack-limit-symbol` on a 68000 | Not a wrong program: the compiler warns that a 68000 does not have it, and ignores it |
| 118977 | `__atomic_test_and_set` is missing on ColdFire | Belongs to libatomic, which we do not build |
| 126604 | C++: `std::inclusive_scan` | We build no libstdc++ |

### Fixed in patches 31 and 32

An earlier version of this file said that the first three do not happen on a 68000. Their examples use `double` and 64-bit
`long`, which hides the bug here. With types of 4 bytes it is there.

| PR | What | Seen to fail on a 68000, also with the original GCC | Fix |
|---|---|---|---|
| 128637 | A value made of several stores is used for a load with another type | `-O2`, `-O3`, `-Os` | the one of GCC 17 |
| 128638 | A load is moved past a store of another type, because of a load on a path that does not run | `-O2`, `-O3` | our own, GCC has none |
| 128645 | The same with partial PRE | `-O3` | our own, GCC has none |
| 104028 | "value out of range": two equal `switch` tables become one, and it is too far away from the code that reads it | `-Os`, 23 of 100 programs made for it. An error of the assembler, no wrong program | our own, GCC has none |
| 127858 | A load is moved out of a loop past a store to the same place, if the place is read in two ways. Plain C without casts is enough | `-O2`, `-O3` | the one of GCC 16.3 |
| 128461 | The byte order of a `scalar_storage_order` struct is lost in a loop | `-O1` and up | the one of GCC 17 |
| 126270 | The upper bits of a register are garbage after a sign extension was removed | no, found by reading | our own, GCC has none |
| 129326 | `strlen` gives the old length after a shorter string was copied over the start of a longer one | `-O2`, `-O3` | our own, GCC has none |
| 129533 | C++: a loop in a constant expression that is left with `return` forgets a destructor | yes, all CPUs | a part of the one of GCC 17 |

The official GCC 16 branch had 243 bugs fixed between 16.2 and 1 January 2027. Patch 32 has those that are for all CPUs and not only for
vectors or `_BitInt`. Their tests were run on a 68000: 126153, 126563, 127521, 127762, 127764, 127966, 128008, 128054, 128302 and 129249 gave
wrong programs there. The header of the patch has the whole list.
Bugs found later in those fixes were looked for too: the one for 127377 had a mistake (PR 128322), which GCC corrected only in version 17. That
correction and the one of PR 128818 are in patch 32.

PR 120070 (compiler crash in `reload`, three examples) is fixed since patch 18. PR 33068 (`volatile` bit-fields in C++) works in GCC 16.

PR 127989 (`volatile` read with fewer bits than declared) does not happen on a 68k.

## Tests

`bench/cpu/` has the tests: `cases.sh` for the compiler, `fpu.sh` for floating point. They run on every kind of 68k CPU in qemu.
`fuzzfpu.sh` there runs random programs with many `float` and `double` values that are kept over calls. It finds bug 19 in about 1 of 3 programs.
