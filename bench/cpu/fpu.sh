#!/bin/bash
# fpu.sh <m68k-gcc> <folder of libgcc.sh> [flags]: float, double and long double on every kind of 68k CPU, software and hardware, checked exactly
HERE=$(cd "$(dirname "$0")" && pwd); export CC=$1 LIBS=$2 FLAGS=${3:--O2} HERE W=$(mktemp -d) LIMIT=60; trap 'rm -rf "$W"' EXIT
one() { set -- $1; n=$1 cpu=$2; shift 2; m=soft
  case $n in 68020f|68030f|2040|2060) m=68881;; 68040|68060) m=68040;; cf547x) m=cf;; esac
  for t in float longdouble; do case $n$t in cf*longdouble) continue;; esac
    $CC $FLAGS $* -DCOUNT=${COUNT:-1000} -w -fno-builtin -fno-tree-loop-distribute-patterns -nostdlib -static -T $HERE/link.ld -Wl,--build-id=none,--no-warn-rwx-segments -o $W/$n.$t $HERE/start.s $HERE/$t.c $HERE/lib.c $LIBS/m/$n/libgcc.a 2>&1 | head -5
    echo "$n $t $FLAGS $(bash $HERE/run.sh $cpu $W/$n.$t | python3 -I $HERE/floatchk.py $m)"; done; }
export -f one; grep -v '^#' $HERE/cpus.txt | { [ -n "$CPUS" ] && grep -E "^(${CPUS// /|}) " || cat; } | tr '\n' '\0' | xargs -0 -P ${JOBS:-4} -n1 bash -c 'one "$1"' _
