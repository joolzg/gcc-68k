# fuzzvars.py <seed>: variables changed and tested in memory, stores from high to low addresses, single bits
# that are masked and tested, addresses that are only rarely needed, and ranges of addresses, for GEN=fuzzvars.py fuzz.sh
import random,sys
R=random.Random(int(sys.argv[1])); c=R.choice; r=R.randrange
print('typedef unsigned w; typedef unsigned short h; typedef unsigned char b; typedef short sh; typedef signed char sb; typedef int i;\nstatic w H; static void __attribute__((noinline)) m(w x){H=(H^x)*16777619u;H^=H>>13;}')
print('struct s { b x; b y; h z; w q; b t[24]; }; static struct s P[9]; static b A[256]; static w L[64]; static h B[128]; static volatile b V;')
G=[(t,f'g{t}{k}') for t in ['b','h','w','sb','sh'] for k in range(3)]
for t,g in G: print(f'{c(["static ",""])}{t} {g};')
print('static w __attribute__((noinline)) far(struct s *p, w x) { p->t[x&15]+=x; return p->q+x; }\nstatic w __attribute__((noinline)) far2(b *p) { p[1]^=3; return p[0]+p[2]; }')
def con(): return str(c([1,2,3,5,8,9,-1,-4,-9,15,127,128,200,255,300,1000,-300,0x7fff,0x8000,70000,0x12345,-100000]))
def change(v='x'):
    t,g=c(G); o=c(['+','-','&','|','^']); y=c([con(),con(),v,c(G)[1],f'A[{v}&255]','p->q'])
    k=r(6); z=c([f'm({r(99)});',f'{v} += {con()};','return x;',f'{c(G)[1]}++;'])
    if k==0: return f'{g} {o}= {y};'
    if k==1: return f'if (({g} {o}= {y}) {c(["==","!=","==","!=","<",">"])} 0) {{ {z} }}'
    if k==2: return f'if ({c(["--","++"])}{g} {c(["==","!="])} 0) {{ {z} }}'
    if k==3: return f'{v} += ({g} {o}= {y});'
    if k==4: return f'{g} = {y} {o} {g}; if ({g}) {{ {z} }}'
    return f'if (!({g} = {y} {o} {g})) {{ {z} }} {v} ^= {c(G)[1]};'
def down():
    t,a=c([('b','A'),('h','B'),('w','L')]); n=r(2,6); k=r(3); e=c(['x','x>>8','7','0','0','-1',a+'[x&31]'])
    if k==0: return f'{{ {t} *u = {a}+40+(x&15); '+' '.join(f'u[-{j}] {c(["=","=","=","+=","^="])} {c([e,"0","x"])};' for j in range(n))+f' x += u[-{r(4)}]; }}'
    if k==1: return f'{{ {t} *u = {a}+60; do {{ '+' '.join(f'*u-- = {c([e,"x"])};' for j in range(n))+f' }} while (u > {a}+{c([8,20,33])}); }}'
    return f'{{ {t} *u = {a}+60, *v = {a}+{c([32,42])}; for (int j = 0; j < {r(1,6)}; j++) {{ '+' '.join(f'*--v = {c(["*--u","*--u","u[-1]","x"])};' for j in range(n))+' x ^= *u; } }'
def bit():
    t=c('bbhw'); k=r(16 if t=='h' else 8 if t=='b' else 32); s=c(['A[x&255]','x','gb0','gh1','p->x'])
    return f'{{ {t} f = {s}; {t} e = f & {hex(1<<k)}u; if (e) x += {c(["f","p->z","A[f&255]","3"])}; {c(["x ^= e;","m(e);","gb1 = e;","gw2 += e;"])} }}'
def late():
    k=c([4,8,16]); bits=[1<<r(8) for _ in range(3)]
    return f'{{ struct s *u = P; for (int j = {r(2,9)}; j; j--, u++) {{ {c(["b","h"])} *{"" if 0 else "a"} = (void *) &u->{c(["t[0]","t[4]","z"])}; if (u->x & {bits[0]}) x += far2 ((b *) a); {c(["","x += u->y;","u->x ^= x;","u->z++;"])} if (__builtin_expect ((u->x & {bits[1]}) != 0, 0)) {{ x += far (u, x) ; }} {c(["","if (x & 64) { u++; if (!--j) break; }","if (u->y > x) x -= far2 ((b *) a);"])} }} }}'
def span():
    t,a=c([('b','A'),('h','B'),('w','L')]); k=r(3); lo,hi=c([(16384,4095),(16416,4095),(20000,8191),(1000,300)]); s=c([1,1,2,3])
    if k==0: return f'{{ w q = (x & 0x7fff) + {c([0,12000,15000])}; for (int j = {r(3,40)}; j; j--, q += {c([1,1,64,500])}) {{ b *u = (b *) q; if ((w) (u - {lo}) <= {hi}) {c(["A[q & 255] ^= x","x += q","gb1++"])}; if ((w) u > {c([4095,16383,20480])}) x ^= {c(["q","3","gw0"])}; }} }}'
    if k==1: return f'{{ {t} *u = {a} + (x & 15); {c(["","*u += 3;","u[2] = x;"])} w q = (w) u + {c([100,135,1000,-300,20000,-32768])}; __asm__ ("" : "+d" (q)); x += q - (w) {a}; {c(["","x ^= *u;","m(u[1]);"])} }}'
    return f'{{ {t} *u = {a} + 50, *e = {a} + {c([20,33])}; do {{ *u {c(["+=","^=","="])} x; u -= {s}; }} while (u > e); x += u - {a}; }}'
N=10
for n in range(N):
    print(f'static w __attribute__((noinline)) t{n}(struct s *p, w x) {{')
    for _ in range(r(1,5)): print('  '+c([change,change,change,down,bit,late,span,span])())
    print('  return x; }')
print('static void fill(w s) { for (int j=0;j<256;j++) { s=s*1103515245+12345; A[j]=s>>16; B[j&127]=s>>12; L[j&63]=s; ((b*)P)[j]=s>>20; }')
print('  '+' '.join(f'{g}=(s>>{r(20)}){c(["","","&1","&3"])};' for _,g in G)+' }')
for k in range(2):
    print(f'unsigned b_t{k}(void) {{ H = 1;')
    for n in range(N):
        for _ in range(3): print(f'  fill({r(1<<30)}); m(t{n}(P+{r(3)}, {c([r(1<<30),r(200),0,1])}));')
        print('  '+' '.join(f'm({g});' for _,g in G))
    print('  for (int j=0;j<256;j++) { m(A[j]); m(B[j&127]); m(L[j&63]); } for (unsigned j=0;j<sizeof P;j++) m(((b*)P)[j]); return H; }')
