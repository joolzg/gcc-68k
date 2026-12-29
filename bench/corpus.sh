#!/bin/bash
# Compile the C code of all ST projects and add up the size and the static cycles: corpus.sh <m68k-gcc> <dir> <flags>
HERE=$(cd "$(dirname "$0")" && pwd); export HERE CC=$1 D=$2 FLAGS=$3 ST=${ST:-$HOME/Projects/AtariSt}; rm -rf "$D"; mkdir -p "$D"
O=$HERE/out/musashi
[[ -f $O/m68kops.c ]] || { echo "Run bench.sh first, it makes the emulator"; exit 1; }
[[ -x $HERE/out/static ]] || gcc -w -O2 -I"$O" -o "$HERE/out/static" "$HERE/static.c" "$O"/{m68kcpu,m68kops,m68kdasm}.c "$O/softfloat/softfloat.c" -lm || exit 1
one() { p=$1; f=$2; n=$(basename $p)-$(basename $f .c)
  $CC $FLAGS -m68000 -std=gnu11 -fomit-frame-pointer -D__ATARIST__ -DSAVE_GAME=0 -DSCREEN_WIDTH=640 -DSCREEN_HEIGHT=400 -I$ST/$p/include -I$ST/$p/src -w -S -o $D/$n.s $f 2>$D/$n.err || { grep -q 'internal compiler' $D/$n.err && echo "ICE $n"; rm -f $D/$n.s; return; }
  $CC -m68000 -c -o $D/$n.o $D/$n.s && ${CC%gcc}objcopy -O binary -j .text $D/$n.o $D/$n.bin && "$HERE/out/static" $D/$n.bin > $D/$n.cyc; }
export -f one
for p in Xenophobe Converted/{Asteroids,Galaga,Pheonix,Tempest,BattleZone}; do
  python3 -I -c "
import json
for c in json.load(open('$ST/$p/build_atari/compile_commands.json')):
    if c['file'].endswith('.c'): print('$p',c['file'])" 2>/dev/null; done | sort -u | xargs -P ${JOBS:-10} -L1 bash -c 'one $0 $1'
echo "$FLAGS: $(cat $D/*.cyc | awk '{c+=$1;n++} END{print n" instructions, "c" cycles"}'), $(cat $D/*.bin | wc -c) bytes"
