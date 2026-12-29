#!/bin/bash
# rg-cc of the Reservoir Gods (https://rg.atari.org/tools/rg-cc) as a second compiler to compare with.
#   rg-cc.sh <rg-cc> kernels            cycles of the benchmarks with rg-cc -O2, -O3 and -Os
#   rg-cc.sh <rg-cc> fuzz <seed> <n>    random programs: GCC without our patches at -O0 against rg-cc
# It uses the stack calling convention, with the names of GCC (without the underscore).
set -uo pipefail
export HERE=$(cd "$(dirname "$0")" && pwd) RG=$1 W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
export T=${T:-$HERE/../toolchain/bin/m68k-linux-gnu-} REF=${REF:-$HERE/../build/baseline/bin/m68k-linux-gnu-gcc}
export L="-m68000 -nostdlib -static -T $HERE/link.ld -Wl,--build-id=none,--no-warn-rwx-segments,--no-warn-execstack"
# Its multiply and divide routines have their arguments in registers, so they need other names than ours
mkdir "$W/rt"; "$RG" -q --emit-runtime "$W/rt" || exit 1
${T}nm --defined-only "$W/rt/libintrt.a" | awk 'NF==3 && $2 ~ /[A-Z]/ {print $3" rg"$3}' | sort -u > "$W/map"
${T}objcopy --redefine-syms="$W/map" "$W/rt/libintrt.a" "$W/rgint.a"
cc() { # <in.c> <out.o> <flags>
  local i=$1 o=$2; shift 2
  "$RG" -q -w -c --abi cdecl --no-pcrel-globals --no-relax-pcrel "$@" "$i" -o "$o" 2> "$o.log" || { grep -m1 error "$o.log"; return 1; }
  ${T}objcopy --redefine-syms="$W/map" "$o"; ${T}nm "$o" | awk '{n=$NF} n ~ /^_/ {print n" "substr(n,2)}' | sort -u > "$o.map"
  ${T}objcopy --redefine-syms="$o.map" "$o"; }
run() { # <elf>: "name result cycles" of every benchmark
  ${T}objcopy -O binary "$1" "$1.bin"
  for b in $(${T}nm "$1" | awk '$3 ~ /^b_/ {print $3"="$1}' | sort); do "$HERE/out/run" "$1.bin" "$b" 2>&1; done; }
one() {
  local s=$1 d=$W/$1 r n f; mkdir "$d"; python3 -I "$HERE/fuzz.py" "$s" > "$d/t.c"
  $REF -O0 -fwrapv -std=gnu11 -w -ffreestanding $L -o "$d/e" "$HERE/start.s" "$d/t.c" -lgcc || { echo "BADREF $s"; return; }
  r=$(run "$d/e" | awk '!/TIMEOUT/ {print $1,$2}')  # endless at -O0: nothing to compare with
  for f in -O1 -O2 -O3 -Os; do
    cc "$d/t.c" "$d/t.o" $f > "$d/m" && ${T}gcc $L -o "$d/e" "$HERE/start.s" "$d/t.o" "$W/rgint.a" -lgcc 2> "$d/m" || { echo "BUILD $s $f $(head -1 "$d/m")"; continue; }
    n=$(run "$d/e" | awk 'NR==FNR {k[$1]; next} $1 in k {print $1,$2}' <(echo "$r") -)
    [[ $n == "$r" ]] || { echo "DIFF seed $s $f"; diff <(echo "$r") <(echo "$n") | head -4; }
  done; rm -rf "$d"; echo "ok $s"; }
kernels() {
  local d=$W/k$1 f; mkdir "$d"
  for f in kernels sprites_st game; do cc "$HERE/$f.c" "$d/$f.o" -DSPRITES "$1" || return; done
  ${T}gcc $L -o "$d/e" "$HERE/start.s" "$d"/{kernels,sprites_st,game}.o "$W/rgint.a" -lgcc && run "$d/e" | awk '{print $1,$2,$3}' > "$W/result$1"; }
export -f cc run one
case $2 in
  kernels) for f in -O2 -O3 -Os; do kernels $f & done; wait
    paste -d' ' "$W"/result-{O2,O3,Os} | awk 'BEGIN{printf "%-16s%12s%12s%12s\n","rg-cc","-O2","-O3","-Os"} {printf "%-16s%12s%12s%12s%s\n",$1,$3,$6,$9,($2==$5&&$2==$8)?"":" DIFFERENT"}';;
  fuzz) seq "$3" $(($3+$4-1)) | xargs -P "${JOBS:-6}" -I{} bash -c 'one {}' > "$W/log"
    grep -v '^ok' "$W/log" | head -40; echo "$(grep -c '^ok' "$W/log") programs, $(grep -c '^DIFF' "$W/log") differences, $(grep -c '^B' "$W/log") not built";;
  *) sed -n '2,5p' "$0"; exit 1;;
esac
