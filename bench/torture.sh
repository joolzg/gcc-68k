#!/bin/bash
# Run GCC's execute tests on the emulated 68000: torture.sh <m68k-gcc> <result file> <flags>
# Prints how many tests pass. A test that does not build (it needs a libc, a file system...) is a "nobuild".
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); export CC=$1 FLAGS=$3 HERE; RES=$2; export W=$(mktemp -d)
trap 'rm -rf "$W"' EXIT
T=$HERE/../src/gcc-16.2.0/gcc/testsuite/gcc.c-torture/execute
$CC $FLAGS -fno-builtin -fno-tree-loop-distribute-patterns -std=gnu17 -w -c -o "$W/lib.o" "$HERE/torture_lib.c"; $CC -c -o "$W/start.o" "$HERE/start.s"
one() {
  n=$(basename "$1" .c); e=$W/$n
  if ! timeout 60 $CC $FLAGS -std=gnu17 -w -nostdlib -static -T "$HERE/link.ld" -Wl,--build-id=none,--no-warn-rwx-segments,--no-warn-execstack -o $e.elf "$W/start.o" "$1" "$W/lib.o" -lgcc 2>$e.err; then
    grep -q 'internal compiler error\|unrecognizable\|Assembler messages' $e.err && echo "$n ICE" || echo "$n nobuild"; rm -f $e.*; return; fi
  ${CC%gcc}objcopy -O binary $e.elf $e.bin
  r=$(timeout 20 "$HERE/out/run" $e.bin b_test=$(${CC%gcc}nm $e.elf | awk '$3=="b_test"{print $1}') 2>&1 | tail -1)
  case "$r" in "b_test 00000000 "*) echo "$n pass";; *) echo "$n FAIL $(cut -d' ' -f2 <<<"$r")";; esac
  rm -f $e.*
}
export -f one
{ if [[ -n ${TESTS:-} ]]; then printf "$T/%s.c\n" $TESTS; else ls "$T"/*.c; fi; } | xargs -P "${JOBS:-5}" -I{} bash -c 'one {}' | sort > "$RES"
echo "$RES: $(awk '{print $2}' "$RES" | sort | uniq -c | tr '\n' ' ')"
