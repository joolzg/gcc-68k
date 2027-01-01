#!/bin/bash
# Copies that test the value (patch 36): copytest.sh <m68k-gcc> <reference m68k-gcc>
# Every result has to be the same as with the reference at -O0. Run bench.sh first, it makes the emulator.
HERE=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; T=${T:-$HERE/../toolchain/bin/m68k-linux-gnu-}
python3 -I "$HERE/copytest.py" > "$W/t.c"
go() { # <gcc> <flags> <name>
  "$1" -m68000 $2 -w -S -o "$W/$3.s" "$W/t.c" && ${T}gcc -m68000 -nostdlib -static -T "$HERE/link.ld" -Wl,--build-id=none,--no-warn-rwx-segments,--no-warn-execstack -o "$W/$3.e" "$HERE/start.s" "$W/$3.s" -lgcc &&
  ${T}objcopy -O binary "$W/$3.e" "$W/$3.b" && "$HERE/out/run" "$W/$3.b" $(${T}nm "$W/$3.e" | awk '$3 ~ /^b_/ {print $3"="$1}' | sort) > "$W/$3.r" 2>&1; }
go "$2" -O0 ref || { echo "the reference does not work"; exit 1; }
n=0 bad=0
for f in -O1 -O2 "-O2 -fomit-frame-pointer" "-O2 -g" -O3 "-Os -fomit-frame-pointer" "-O2 -funroll-loops"; do
  go "$1" "$f" new || { echo "$f does not work"; bad=1; continue; }
  w=$(diff <(cut -d' ' -f1,2 "$W/ref.r") <(cut -d' ' -f1,2 "$W/new.r") | grep -c '^<'); [ "$w" = 0 ] || bad=1
  echo "$f: $(wc -l < "$W/new.r") results, $w wrong, $(grep -cE '^.move\.[bwl] [^%#][^,]*,(\(|[0-9])' "$W/new.s") copies from memory to memory"
done
exit $bad
