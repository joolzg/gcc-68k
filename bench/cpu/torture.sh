#!/bin/bash
# torture.sh <m68k-gcc> <folder of libgcc.sh> <result folder> <flags>: GCC's execute tests on every kind of 68k CPU, in qemu
# CPUS="68000 cf5208" takes only those (names in cpus.txt), TESTS="a b" only those tests. About a minute per CPU with JOBS=4.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); export CC=$1 LIBS=$(cd "$2" && pwd) RES=$3 FLAGS=$4 HERE; mkdir -p "$RES"; W=$(mktemp -d); export W
trap 'rm -rf "$W"' EXIT
T=$HERE/../../src/gcc-16.2.0/gcc/testsuite/gcc.c-torture/execute
F="-fno-builtin -fno-tree-loop-distribute-patterns"; export F
one() {
  IFS=$'\t' read -r name cpu flags t <<<"$1"; n=$(basename "$t" .c); case $t in */ieee/*) n=ieee-$n;; esac; e=$W/$name.$n
  own=$(sed -nE 's/.*dg-(additional-)?options (\{ )?"([^"]*)"( \})* *\}.*/\3/p' "$t" | tr '\n' ' ')
  if ! timeout 240 $CC $FLAGS $flags -std=gnu17 -w $own -nostdlib -static -T "$HERE/link.ld" -Wl,--build-id=none,--no-warn-rwx-segments,--no-warn-execstack -o $e.elf "$W/$name.start" "$t" "$W/$name.lib" "$LIBS/m/$name/libgcc.a" 2>$e.err; then
    grep -q 'internal compiler error\|unrecognizable\|Assembler messages\|does not satisfy' $e.err && echo "$name $n ICE" || echo "$name $n nobuild"; rm -f $e.elf $e.err; return; fi
  r=$(LIMIT=20 bash "$HERE/run.sh" $cpu $e.elf | tail -1); [ "$r" = "rc 0" ] && echo "$name $n pass" || echo "$name $n FAIL ${r#rc }"
  rm -f $e.elf $e.err
}
export -f one
while read -r name cpu flags; do
  case $name in '#'*|'') continue;; esac; [[ -n ${CPUS:-} && " $CPUS " != *" $name "* ]] && continue
  $CC -O1 $F $flags -w -c -o "$W/$name.lib" "$HERE/lib.c"; $CC $flags -c -o "$W/$name.start" "$HERE/start.s"
  { if [[ -n ${TESTS:-} ]]; then for t in $TESTS; do case $t in ieee-*) ls "$T/ieee/${t#ieee-}.c";; *) ls "$T/$t.c";; esac; done; else ls "$T"/*.c "$T"/ieee/*.c; fi; } | while read -r t; do printf '%s\t%s\t%s\t%s\0' "$name" "$cpu" "$flags" "$t"; done |
    xargs -0 -P "${JOBS:-4}" -n1 bash -c 'one "$1"' _ | sort > "$RES/$name"
  echo "$name $FLAGS: $(awk '{print $3}' "$RES/$name" | sort | uniq -c | tr '\n' ' ')"
done < "$HERE/cpus.txt"
