#!/bin/bash
# cases.sh <m68k-gcc> <folder of libgcc.sh>: cases.c on every CPU at all levels; prints what is not right
HERE=$(cd "$(dirname "$0")" && pwd); export CC=$1 LIBS=$2 HERE W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
one() { set -- $1; n=$1 cpu=$2; shift 2; bad=; for o in -O0 -O1 -O2 -O3 -Os "-O2 -fomit-frame-pointer" "-O3 -fno-omit-frame-pointer -mlra" "-O0 -mlra"; do
  $CC $o $* -w -fno-tree-loop-distribute-patterns -nostdlib -static -T $HERE/link.ld -Wl,--build-id=none,--no-warn-rwx-segments -o $W/$n $HERE/start.s $HERE/cases.c $HERE/lib.c $LIBS/m/$n/libgcc.a 2>$W/$n.err && r=$(bash $HERE/run.sh $cpu $W/$n | tail -1) || r="does not build: $(grep -m1 -i error $W/$n.err | cut -c1-150)"
  [ "$r" = "rc 0" ] || bad="$bad [$o: $r]"; done; echo "$n ${bad:-right}"; }
export -f one; grep -v '^#' $HERE/cpus.txt | { [ -n "$CPUS" ] && grep -E "^(${CPUS// /|}) " || cat; } | tr '\n' '\0' | xargs -0 -P ${JOBS:-4} -n1 bash -c 'one "$1"' _ | sort
