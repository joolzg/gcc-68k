#!/bin/bash
# Compare compilers and flags: bench.sh "<label>|<m68k-gcc>|<flags>"...
# Cycles on a 68000 for each benchmark. Every result is checked against the first -O0 build.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ST=${ST:-$HOME/Projects/AtariSt}; M=$ST/Musashi; OUT=${OUT:-$HERE/out}
mkdir -p "$OUT/musashi"
if [[ ! -x $OUT/run ]]; then
  cp -r "$M"/*.[ch] "$M/softfloat" "$OUT/musashi/"
  patch -s -d "$OUT/musashi" -p1 < "$HERE/emulator-times.patch"  # times of the 68000 that are wrong in Musashi
  (cd "$OUT/musashi"; gcc -w -o m68kmake m68kmake.c; ./m68kmake >/dev/null
   gcc -w -O2 -I. -o "$OUT/run" "$HERE/run.c" m68kcpu.c m68kops.c m68kdasm.c softfloat/softfloat.c -lm)
fi
build() { # <dir> <gcc> <flags>
  local d=$OUT/$1 cc=$2 f="$3 -m68000 -std=gnu11 -fomit-frame-pointer -ffreestanding -fno-tree-loop-distribute-patterns" s="$HERE/sprites_st.c"
  rm -rf "$d"; mkdir -p "$d"
  $cc $f -DSPRITES -S -o "$d/kernels.s" "$HERE/kernels.c"; $cc $f -S -o "$d/sprites_st.s" "$s"; $cc $f -S -o "$d/game.s" "$HERE/game.c"
  $cc -m68000 -nostdlib -static -T "$HERE/link.ld" -Wl,--build-id=none,--no-warn-rwx-segments,--no-warn-execstack -o "$d/a.elf" "$HERE/start.s" "$d/kernels.s" "$d/sprites_st.s" "$d/game.s" -lgcc
  local p=${cc%gcc}; ${p}objcopy -O binary "$d/a.elf" "$d/a.bin"
  # Every benchmark is its own process, so a crash only stops that one
  for b in $(${p}nm "$d/a.elf" | awk '$3 ~ /^b_/ {print $3"="$1}' | sort); do
    "$OUT/run" "$d/a.bin" "$b" >> "$d/result" || echo "  !! $1: $(tail -1 "$d/result")"
  done
  ${p}size "$d/a.elf" | awk 'NR==2{print "code_size - "$1}' >> "$d/result"
}
IFS='|' read -r _ cc _ <<<"$1"; build reference "$cc" -O0 & pids=($!)
names=(); for a in "$@"; do IFS='|' read -r l cc f <<<"$a"; names+=("$l"); build "$l" "$cc" "$f" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
python3 -I - "$OUT" "${names[@]}" <<'P'
import sys
o,*n=sys.argv[1:]
def load(d): return {p[0]:p[1:] for p in (l.split() for l in open(f"{o}/{d}/result")) if len(p)==3 and p[2].isdigit()}
ref=load("reference"); r={x:load(x) for x in n}
print(f"{'':16}"+"".join(f"{x:>18}" for x in n))
for k in ref:
    row=f"{k:16}"
    for x in n:
        v=r[x].get(k)
        if not v: row+=f"{'CRASH':>18}"; continue
        base=r[n[0]].get(k); pct=f" {100*(int(v[1])-int(base[1]))/int(base[1]):+.0f}%" if base and x!=n[0] else ""
        row+=f"{v[1]+pct+('' if v[0]==ref[k][0] else ' WRONG'):>18}"
    print(row)
P
