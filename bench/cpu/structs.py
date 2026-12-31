# structs.py <seed>: random program with arrays, structs, unaligned structs and bit fields in structs. main returns 0 if the result is EXP
import random,sys
r=random.Random(int(sys.argv[1])); o=[]; T=['signed char','unsigned char','short','unsigned short','int','unsigned']; n=0
S=[]   # name, fields(kind,type,dim or bits)
def mk(d):
    global n; n+=1; me=f's{n}'; F=[]
    for i in range(r.randint(2,6)):
        k=r.random()
        if k<.35: F.append(('a',r.choice(T),r.choice([2,3,4,5,8,40,200])))
        elif k<.55: F.append(('b',r.choice(['int','unsigned','unsigned short','unsigned char','signed char']),0))
        elif k<.75 and d: F.append(('s',mk(d-1),r.choice([0,2,3,7])))
        else: F.append(('v',r.choice(T),0))
    L=[]
    for i,(k,t,m) in enumerate(F):
        if k=='a': L.append(f'{t} f{i}[{m}];')
        elif k=='b':
            w={'int':32,'unsigned':32,'unsigned short':16,'unsigned char':8,'signed char':8}[t]; L.append(f'{t} f{i}:{r.randint(1,w)};')
        elif k=='s': L.append(f'struct {t} f{i}'+(f'[{m}]' if m else '')+';')
        else: L.append(f'{t} f{i};')
    a=r.choice(['','',' __attribute__((packed))']) ; o.append(f'struct{a} {me} {{ '+' '.join(L)+' };'); D[me]=F; return me
D={}
top=[mk(2) for _ in range(2)]
o.append('extern void abort(void);')
for i,t in enumerate(top): o.append(f'struct {t} g{i}[3];')
def ref(b,t,args):
    k=r.randrange(len(D[t])); kind,ty,m=D[t][k]; s=f'{b}f{k}'
    def ix(m):
        a=r.choice(args); q=r.random()
        if m>3 and q<.3: c=r.randint(1,m-2); return f'[({a})%{m-c}u+{c}]'
        if m>3 and q<.5: c=r.randint(1,m-2); return f'[{m-1}-({a})%{m-c}u]'
        if q<.6: return f'[{r.randrange(m)}]'
        return f'[({a})%{m}u]'
    if kind=='a': return s+ix(m)
    if kind=='s': return ref(s+(ix(m) if m else '')+'.',ty,args)
    return s
f=[]
for i in range(8):
    k=r.randrange(2); t=top[k]; A=['i','j','(unsigned char)i','(unsigned short)j']; b=[]
    B=lambda: r.choice(['p->','p->',f'g{k}[i%3u].',f'g{k}[1].','p[-1].','p[1].'])
    b.append('unsigned s = 0, n;')
    for _ in range(r.randint(3,8)):
        x,y=ref(B(),t,A),ref(B(),t,A); q=r.random()
        if q<.3: b.append(f'{x} = {y} + {r.choice(["i","j","7","s"])};')
        elif q<.45: b.append(f'{x} {r.choice(["+=","^=","|=","&=","-="])} {r.choice(["i","j",str(r.randint(1,300))])};')
        elif q<.7: b.append(f's = s * 3 + {x};')
        elif q<.85: b.append(f'if ({x} {r.choice(["<",">","==","!="])} {y}) s += 5; else {x} = j;')
        else:
            A2=A+['n','n']; b.append(f'for (n = 0; n < {r.randint(2,9)}; n++) {{ {ref(B(),t,A2)} += n ^ s; s += {ref(B(),t,A2)}; }}')
    b.append('return s;'); st=r.choice(['__attribute__((noinline)) ','static ','__attribute__((noinline)) static '])
    f.append(k); o.append(f'{st}unsigned fn{i}(struct {t} *p, unsigned i, unsigned j) {{ '+'\n  '.join(b)+' }')
o.append('int main(void) { unsigned i, h = 1; for (i = 0; i < 24; i++) {')
for i,k in enumerate(f): o.append(f'  h = h * 31 + fn{i}(&g{k}[1], i * 7 + {r.randrange(9)}, h >> 5);')
o.append('  }\n#ifdef EXP\n return h != EXP;\n#else\n __builtin_printf("%uu\\n", h); return 0;\n#endif\n}')
print('\n'.join(o))
