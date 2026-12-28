#!/bin/bash
# Interrupt handlers may only use registers that they saved: irq.sh <m68k-gcc>
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
for f in -O1 -O2 -O3 -Os "-O3 -funroll-loops" "-O2 -fsection-anchors"; do
  $1 $f -m68000 -fomit-frame-pointer -S -o - "$HERE/irq.c" | python3 -I -c '
import re,sys
name=None; bad=n=0
def regs(mask,push):
    o=["d%d"%i for i in range(8)]+["a%d"%i for i in range(8)]
    return {r for i,r in enumerate(o) if mask>>((15-i) if push else i)&1}
for l in sys.stdin:
    m=re.match(r"(irq\w*):",l)
    if m: name=m[1]; saved=set(); n+=1; continue
    if not name or not l.startswith("\t") or l.startswith("\t."): continue
    l=l.strip()
    if m:=re.match(r"movem\.l #(\d+),-\(%sp\)",l): saved|=regs(int(m[1]),True); continue
    if m:=re.match(r"move\.l %(\w\d),-\(%sp\)",l): saved.add(m[1])
    for r in re.findall(r"%([da]\d)",l):
        if r not in saved: print("  NOT SAVED",name,r,":",l); bad+=1
    if l=="rte": name=None
print(sys.argv[1],n,"handlers,",bad,"errors"); sys.exit(bad>0 or n==0)' "$f"
done
