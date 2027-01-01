#!/bin/bash
# fuzzfpu.sh <m68k-gcc> <folder of libgcc.sh> <first seed> <count>: programs of fuzzfpu.py at all levels, compared with -O0. CPUS="68030f ..." for others, GEN=fuzzswap.py for other programs
HERE=$(cd "$(dirname "$0")" && pwd); export CC=$1 LIBS=$2 HERE W=$(mktemp -d) LIMIT=60 CPUS=${CPUS:-68030f 68040 cf547x}; trap 'rm -rf "$W"' EXIT
one() { s=$1 D=$W/$1; mkdir $D; python3 -I $HERE/../${GEN:-fuzzfpu.py} $s > $D/t.c; grep -v '^#' $HERE/cpus.txt | grep -E "^(${CPUS// /|}) " | while read n cpu f; do
  go() { $CC $1 $f -DMAIN -w -nostdlib -static -T $HERE/link.ld -Wl,--build-id=none,--no-warn-rwx-segments -o $D/e $HERE/start.s $D/t.c $HERE/lib.c $LIBS/m/$n/libgcc.a 2> $D/err && bash $HERE/run.sh $cpu $D/e < /dev/null || echo "BUILD $(grep -m1 -iE 'error|undefined' $D/err)"; }
  go -O0 > $D/r; [ $(grep -c '^b_' $D/r) = 12 ] || echo "BADREF $n $s $(tail -1 $D/r)"
  for o in -O1 "-O2 -fomit-frame-pointer" -O3 "-Os -fomit-frame-pointer"; do go "$o" > $D/n; cmp -s $D/r $D/n || diff $D/r $D/n | awk -v p="DIFF $n $s [$o]" '/^>/{print p, $2, $3}'; done; done; echo ok; rm -rf $D; }
export -f one; seq $3 $(($3+$4-1)) | xargs -P ${JOBS:-4} -n1 bash -c 'one $1' _ > $W/out
echo "$(grep -c ^ok $W/out) programs, $(grep -c ^DIFF $W/out) differences, $(grep -c ^BADREF $W/out) bad references"; grep -v ^ok $W/out | head -${SHOW:-15}
