#!/bin/bash
# shipped.sh <m68k-gcc>: shipped.c on every CPU with -lgcc, so with the library that the compiler chooses; prints what is not right.
# Not for ColdFire, no library for it is installed. libgcc.sh builds one for each CPU, so the other tests do not see if the installed ones are wrong.
HERE=$(cd "$(dirname "$0")" && pwd); export CC=$1 HERE W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
one() { set -- $1; n=$1 cpu=$2; shift 2; bad=; L=$($CC $* -print-multi-directory); for o in -O0 -O2 -Os; do
  $CC $o $* -w -fno-tree-loop-distribute-patterns -nostdlib -static -T $HERE/link.ld -Wl,--build-id=none,--no-warn-rwx-segments -o $W/$n $HERE/start.s $HERE/shipped.c $HERE/lib.c -lgcc 2>$W/$n.err && r=$(bash $HERE/run.sh $cpu $W/$n | tail -1) || r="does not build: $(grep -m1 -iE 'error|undef' $W/$n.err | cut -c1-150)"
  [ "$r" = "rc 0" ] || bad="$bad [$o: $r]"; done; echo "$n ($L) ${bad:-right}"; }
export -f one; grep -v '^#\|^cf' $HERE/cpus.txt | { [ -n "$CPUS" ] && grep -E "^(${CPUS// /|}) " || cat; } | tr '\n' '\0' | xargs -0 -P ${JOBS:-4} -n1 bash -c 'one "$1"' _ | sort
