#!/bin/bash
# structs.sh <m68k-gcc> <folder of libgcc.sh> <first seed> <last seed>: random struct programs, compared with the compiler of this computer
HERE=$(cd "$(dirname "$0")" && pwd); export CC=$1 LIBS=$2 HERE W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
one() { s=$1; f=$W/$s; python3 -I $HERE/structs.py $s > $f.c
 gcc -O0 -fsanitize=undefined -fno-sanitize=alignment -w -o $f.h $f.c && E=$($f.h 2>$f.u) || { echo "$s: does not run here"; return; }
 [ -s $f.u ] && { echo "$s: undefined behaviour"; rm -f $f.*; return; }
 while read -r n cpu fl; do for o in ${LEVELS:--O1 -O2 -O3 -Os}; do
  $CC $o -fomit-frame-pointer $fl -w -DEXP=$E -nostdlib -static -T $HERE/link.ld -Wl,--build-id=none,--no-warn-rwx-segments -o $f.$n $HERE/start.s $f.c $HERE/lib.c $LIBS/m/$n/libgcc.a 2>$f.e \
   && r=$(bash $HERE/run.sh $cpu $f.$n | tail -1) || r="does not build: $(grep -m1 -i error $f.e | cut -c1-120)"
  [ "$r" = "rc 0" ] && echo right || echo "$s $n $o: $r"; done; done < <(grep -v '^#' $HERE/cpus.txt | { [ -n "$CPUS" ] && grep -E "^(${CPUS// /|}) " || cat; }); rm -f $f.*; }
export -f one; seq $3 $4 | xargs -P ${JOBS:-4} -I{} bash -c 'one {}' | sort | uniq -c | sort -rn
