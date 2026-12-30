#!/bin/bash
# Random programs, compared with a reference compiler at -O0: fuzz.sh <m68k-gcc> <reference gcc> <first seed> <count>
# GEN=fuzz64.py makes programs with 64 bit values and bit-fields instead.
set -uo pipefail
export HERE=$(cd "$(dirname "$0")" && pwd) CC=$1 REF=$2; export W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
one() {
  s=$1; d=$W/$s; mkdir "$d"; python3 -I "$HERE/${GEN:-fuzz.py}" "$s" > "$d/t.c"
  go() { # <gcc> <flags>
    $1 $2 -m68000 -std=gnu11 -w -ffreestanding -fwrapv -nostdlib -static -T "$HERE/link.ld" -Wl,--build-id=none,--no-warn-rwx-segments,--no-warn-execstack -o "$d/e" "$HERE/start.s" "$d/t.c" -lgcc 2>"$d/err" || { echo "BUILD $(grep -m1 error "$d/err")"; return; }
    ${1%gcc}objcopy -O binary "$d/e" "$d/b"
    for b in $(${1%gcc}nm "$d/e" | awk '$3 ~ /^b_/ {print $3"="$1}' | sort); do "$HERE/out/run" "$d/b" "$b" 2>&1 | awk '{print $1,$2}'; done; }
  r=$(go "$REF" -O0)
  slow=$(awk '/TIMEOUT/ {print $1}' <<<"$r"); slow=${slow:-none}  # endless at -O0: nothing to compare with
  r=$(grep -vwF "$slow" <<<"$r")
  for f in "-O1" "-O2 -fomit-frame-pointer" "-O3 -fsection-anchors" "-Os -fomit-frame-pointer"; do
    n=$(go "$CC" "$f" | grep -vwF "$slow"); [[ $n == "$r" ]] || { echo "DIFF seed $s $f"; diff <(echo "$r") <(echo "$n") | head -4; }
  done; grep -qE 'ERROR|BUILD' <<<"$r" && echo "BADREF $s $(head -1 <<<"$r")"
  echo "ok $s"
}
export -f one
seq "$3" $(($3+$4-1)) | xargs -P "${JOBS:-4}" -I{} bash -c 'one {}' > "$W/log"
grep -v '^ok' "$W/log" | head -${SHOW:-30}; echo "$(grep -c '^ok' "$W/log") programs, $(grep -c '^DIFF' "$W/log") differences, $(grep -c '^BADREF' "$W/log") bad references"
