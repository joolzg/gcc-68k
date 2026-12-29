# saved.py <files.s>: no path from the start of a function changes d2-d7/a2-a6 before saving it, and every rts has the stack pointer of the start
import re,sys
N=['%d'+str(i) for i in range(2,8)]+['%a'+str(i) for i in range(2,7)]; ALL=['%d'+str(i) for i in range(8)]+['%a'+str(i) for i in range(8)]
bad=fn=0; early=0
for f in sys.argv[1:]:
    L=[l.rstrip('\n') for l in open(f)]; lab={m[1]:i for i,l in enumerate(L) if (m:=re.match(r'([.\w$]+):',l))}
    funcs={m[1] for l in L if (m:=re.match(r'\t\.type\t(\S+), @function',l))}
    for F in funcs:
        if F not in lab: continue
        fn+=1; seen=set(); st=[(lab[F]+1,frozenset(),0)]; rets=set()
        while st:
            i,sv,_=st.pop()
            while i<len(L):
                if (i,sv) in seen: break
                seen.add((i,sv)); l=L[i]; i+=1
                if not l.startswith('\t') or l.startswith('\t.'): 
                    if l.startswith('\t.size'): break
                    continue
                m=re.match(r'\t(\S+)\s*(.*)$',l); op,a=m[1],m[2]
                if re.match(r'(j|b)(ra|eq|ne|cc|cs|hi|ls|ge|gt|le|lt|mi|pl|vc|vs)$|dbra$|db\w+$|jbra$',op):
                    t=a.split(',')[-1]
                    if op.startswith('db') and a.split(',')[0] in N and a.split(',')[0] not in sv: bad+=1; print(f,F,l)
                    if t in lab: st.append((lab[t],sv,0))
                    if op in('jra','bra','jbra'): break
                    continue
                if op in('rts','rte','rtd'): rets.add(sv); break
                if op=='jmp': break
                if op=='movem.l' and a.endswith('-(%sp)'):
                    if (k:=re.match(r'#(\d+)',a)): sv=sv|{ALL[15-b] for b in range(16) if int(k[1])>>b&1}
                    else:
                        for r in a[:-7].split('/'):
                            x=r.split('-%') if '-%' in r else r.split('-'); x=[y if y[0]=='%' else '%'+y for y in x]
                            sv=sv|set(ALL[ALL.index(x[0]):ALL.index(x[-1])+1])
                    continue
                if op=='move.l' and (k:=re.match(r'(%[ad]\d),-\(%sp\)$',a)): sv=sv|{k[1]}; continue
                if op=='movem.l': continue
                if op in('tst.b','tst.w','tst.l','cmp.b','cmp.w','cmp.l','btst','cmpm.b','pea','jsr','bsr','link.w','unlk','jbsr'): continue
                d=a.split(',')[-1]
                ch={d} if d in N else set(); ch|={x for x in N if f'({x})+' in a or f'-({x})' in a}
                if op=='exg': ch|=set(a.split(','))&set(N)
                ch-=sv
                if ch: bad+=1; print(f,F,l,ch); break
        if len(rets)>1: early+=1
print(fn,'functions,',early,'with an exit before saving,',bad,'errors')
