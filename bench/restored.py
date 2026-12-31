# restored.py <files.s>: follows the value that d2-d7/a2-a6 have at the start of a function through registers and the stack.
# On every path to rts, or to a jump to another function, each of them must have its own value back, and the stack pointer must be that of the start.
import re,sys
ALL=['%d'+str(i) for i in range(8)]+['%a'+str(i) for i in range(8)]; KEEP=ALL[2:8]+ALL[10:15]
BR=re.compile(r'(j|b)(ra|eq|ne|cc|cs|hi|ls|ge|gt|le|lt|mi|pl|vc|vs)$|jbra$')
NOSET={'tst','cmp','cmpm','cmpi','cmpa','btst','pea','jsr','bsr','jbsr','nop'}
def num(x):
    try: return int(x)
    except: return None
def split(a):
    o=[];d=0;s=''
    for ch in a:
        d+=(ch=='(')-(ch==')')
        if ch==',' and d==0: o.append(s); s=''
        else: s+=ch
    return o+[s]
bad=fn=paths=unknown=jumps=0
for f in sys.argv[1:]:
    L=[l.rstrip('\n') for l in open(f)]; lab={m[1]:i for i,l in enumerate(L) if (m:=re.match(r'([.\w$]+):',l))}
    funcs=sorted({m[1] for l in L if (m:=re.match(r'\t\.type\t(\S+), @function',l))})
    for F in funcs:
        if F not in lab: continue
        fn+=1; seen=set(); start=(tuple((r,r) for r in KEEP),0,()); st=[(lab[F]+1,start)]; err=None
        while st and not err and len(seen)<400000:
            i,(rg,sp,mem)=st.pop(); R=dict(rg); M=dict(mem); lost=False
            def off(x):
                m=re.match(r'\(?(-?\d*),?\(?%sp\)$',x)
                return None if not m else sp+(int(m[1]) if m[1] else 0)
            def wipe(o,n):
                for k in [k for k in M if k<o+n and o<k+4]: del M[k]
            while i<len(L):
                l=L[i]
                if l.startswith('.L'):
                    key=(i,tuple(sorted(R.items())),sp,tuple(sorted(M.items())))
                    if key in seen: break
                    seen.add(key)
                i+=1
                if l.startswith('\t.size'): break
                if not l.startswith('\t') or l.startswith('\t.'): continue
                m=re.match(r'\t(\S+)\s*(.*)$',l); op,a=m[1],m[2]; A=split(a) if a else []; b=op.split('.')[0]; z={'b':1,'w':2,'l':4}.get(op[-1] if '.' in op else '',4)
                tail=(op in('jra','bra','jbra','jmp') and not A[-1].startswith('.L') and 'pc' not in A[-1]) or (b=='jmp' and re.match(r'\(%a\d\)$|\(\w+:w,%pc\)$',A[-1]))
                if not tail and (BR.match(op) or op.startswith('db')):
                    if op.startswith('db'): R.pop(A[0],None)
                    if A[-1] in lab: st.append((lab[A[-1]],(tuple(sorted(R.items())),sp,tuple(sorted(M.items())))))
                    if op in('jra','bra','jbra'):
                        break
                    continue
                if tail or op in('rts','rte','rtd'):
                    paths+=1; w=[r for r in KEEP if R.get(r)!=r]
                    if lost: unknown+=1; print(f.split('/')[-1],F,'line',i,'not followed')
                    elif w or sp: err=f'line {i}: {" ".join(w)} not restored, stack {sp}'
                    break
                if b=='jmp':
                    jumps+=1; j=i; to=set()
                    while j<len(L) and not re.match(r'\t[a-z]',L[j]):
                        if (m:=re.match(r'\t\.(?:word|long)\s+(\.L\d+)',L[j])): to.add(m[1])
                        j+=1
                    if not to: lost=True; unknown+=1
                    for t in to: st.append((lab[t],(tuple(sorted(R.items())),sp,tuple(sorted(M.items())))))
                    break
                if b=='link': sp-=4; wipe(sp,4); M[sp]=R.get(A[0]); R[A[0]]=('fp',sp); sp+=int(A[1][1:]); continue
                if b=='unlk':
                    t=R.get(A[0])
                    if isinstance(t,tuple): sp=t[1]; R[A[0]]=M.get(sp); sp+=4
                    else: lost=True
                    continue
                if b=='movem':
                    if A[1]=='-(%sp)':
                        k=int(A[0][1:])
                        for q in range(16):
                            if k>>q&1: sp-=4; wipe(sp,4); M[sp]=R.get(ALL[15-q])
                    elif A[0]=='(%sp)+' or off(A[0]) is not None or re.match(r'-?\d+\(%a6\)$',A[0]):
                        k=int(A[1][1:]); o=sp if A[0]=='(%sp)+' else off(A[0])
                        if o is None:
                            t=R.get('%a6'); o=t[1]+int(A[0].split('(')[0]) if isinstance(t,tuple) else None
                        for q in range(16):
                            if k>>q&1:
                                R[ALL[q]]=M.get(o) if o is not None else None
                                if o is not None: o+=4
                        if A[0]=='(%sp)+': sp=o
                    else:
                        if A[1].startswith('#'):
                            for q in range(16):
                                if int(A[1][1:])>>q&1: R.pop(ALL[q],None)
                    continue
                if b=='exg': R[A[0]],R[A[1]]=R.get(A[1]),R.get(A[0]); continue
                if b=='pea': sp-=4; wipe(sp,4); continue
                val=None
                if A and A[0]=='(%sp)+': val=M.get(sp) if z==4 else None; sp+=2 if z==1 else z
                elif A and op=='move.l': val=R.get(A[0]) if A[0] in ALL else M.get(off(A[0])) if off(A[0]) is not None else None
                for x in A:
                    for y in re.findall(r'\((%a[0-6])\)\+|-\((%a[0-6])\)',x): R.pop(y[0] or y[1],None)
                if b in NOSET: continue
                if not A: lost=True; continue
                d=A[-1]
                if d=='%sp':
                    n=num(A[0][1:]) if A[0][0]=='#' else None
                    if b in('addq','add','adda') and n is not None: sp+=n
                    elif b in('subq','sub','suba') and n is not None: sp-=n
                    elif b=='lea' and off(A[0]) is not None: sp=off(A[0])
                    else: lost=True
                    for k in [k for k in M if k<sp]: del M[k]
                elif d=='-(%sp)':
                    sp-=2 if z==1 else z; wipe(sp,z)
                    if op=='move.l' and val: M[sp]=val
                elif d in ALL:
                    if val: R[d]=val
                    else: R.pop(d,None)
                elif off(d) is not None:
                    wipe(off(d),z)
                    if op=='move.l' and val: M[off(d)]=val
        if err: bad+=1; print(f.split('/')[-1],F,err)
print(fn,'functions,',paths,'returns checked,',unknown,'not followed,',jumps,'jump tables,',bad,'errors')
