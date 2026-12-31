# fuzzloop.py <seed>: random loops with many constants and bit tests, and values that live across them, for GEN=fuzzloop.py fuzz.sh
import random,sys
R=random.Random(int(sys.argv[1])); c=R.choice; r=R.randrange
print('typedef unsigned w; typedef unsigned short h; typedef unsigned char b; typedef short sh; typedef int i;\nstatic w H; static void __attribute__((noinline)) m(w x){H=(H^x)*16777619u;H^=H>>13;}')
print('static b A[256]; static h B[256]; static w C[64]; static volatile b V; static w __attribute__((noinline)) call(w x){V=x;return x*5+V;}')
K8=[3,15,31,39,63,96,127,200,240]; K16=[1000,4095,0x3ff,-96,0x7fe0,300,-16385]; K32=[70000,0x12345,-100000,0xff00ff,0x8000001]
def con(t): return str(c({'b':K8,'h':K8+K16,'w':K8+K16+K32}[t]))
N=8; sig=[]
def val(vs):
    k=r(7)
    return ['p[j]','q[j&127]','(b)j',vs[0],vs[-1],'p[(j+1)&255]','(h)(j*3)'][k]
def stmt(vs,d=0):
    v=c(vs); t=c('bbhhw'); k=r(13)
    if k==0: return f'if (p[j] & {1<<r(8)}) {v} += {con("w")};'
    if k==1: return f'if (!({v} & {hex(1<<r(32))}u)) {v} ^= {con("w")};'
    if k==2: return f'if (({t})({val(vs)} & {con(t)}) {c(["==","!=","<",">"])} ({t}){con(t)}) {v} += {val(vs)};'
    if k==3: return f'p[j] = {con("b")};'
    if k==4: return f'q[j&127] {c(["=","&=","|=","+=","^="])} {con("h")};'
    if k==5: return f'{v} = ({v} & {con("w")}) + {val(vs)};'
    if k==6: return f'C[j&63] {c(["=","+=","^="])} {con("w")};'
    if k==7: return f'if ({val(vs)} {c(["==",">"])} {con("h")}) {c(["break","break","continue"])};'
    if k==8 and d<1: return f'if (p[j] & {1<<r(7)}) {{ {stmt(vs,1)} {stmt(vs,1)} }} else {{ {stmt(vs,1)} }}'
    if k==9: return f'{v} += (p[(j+{r(4)})&255] & {1<<r(8)}) ? {con("h")} : {con("h")};'
    if k==10: return f'p[j] {c(["&=","|=","^=","+="])} {con("b")};'
    if k==11 and r(4)==0: return f'{v} = call({v});'
    return f'{v} ^= ({t})({val(vs)} + {con(t)});'
def loop(vs):
    n=c(['n','n','n&31','40','16','200','m2']); b=' '.join(stmt(vs) for _ in range(c([1,1,2,2,3,4,6])))
    k=r(5)
    if k==0: return f'for (j = 0; j < ({n}); j++) {{ {b} }}'
    if k==1: return f'for (j = ({n}); j-- > 0; ) {{ {b} }}'
    if k==2: return f'j = {r(9)}; do {{ {b} j++; }} while (j < ({n}));'.replace('continue;','{ j++; continue; }')
    if k==3: return f'for (k = 0; k < {c([2,3,"(n&3)"])}; k++) {{ {vs[0]} += k; for (j = 0; j < ({n}); j++) {{ {b} }} }}'
    return f'if (n & 1) for (j = {r(5)}; j < ({n}); j += {c([1,2,3])}) {{ {b} }}'
for n in range(N):
    vs=[f'v{x}' for x in range(c([1,2,3,5,7]))]
    print(f'{c(["static ",""])}w __attribute__((noinline)) t{n}(b *p, h *q, int n, int m2, w a) {{ int j, k; '+' '.join(f'w {v} = a * {R.randrange(1,99)};' for v in vs))
    for _ in range(c([1,1,2,2,3])): print('  '+loop(vs)+(c(['',' m(v0);'])))
    print('  return '+' + '.join(f'{v} * {2*x+3}' for x,v in enumerate(vs))+'; }')
# The caller has values in all registers that a function must save
print('static w __attribute__((noinline)) keep(int f, int n, int m2, w a) { w x1=a+1,x2=a+2,x3=a+3,x4=a+4,x5=a+5,x6=a+6; b *y1=A+a%7,*y2=A+a%11; h *y3=B+a%5; w s;')
print('  __asm__ volatile("" : "+r"(x1),"+r"(x2),"+r"(x3),"+r"(x4),"+r"(x5),"+r"(x6),"+a"(y1),"+a"(y2),"+a"(y3)); switch (f) {')
for n in range(N): print(f'  case {n}: s = t{n}(A, B, n, m2, a); break;')
print('  default: s = 0; }\n  __asm__ volatile("" : "+r"(x1),"+r"(x2),"+r"(x3),"+r"(x4),"+r"(x5),"+r"(x6),"+a"(y1),"+a"(y2),"+a"(y3));')
print('  return s + x1*3 + x2*5 + x3*7 + x4*11 + x5*13 + x6*17 + (w)(y1-A)*19 + (w)(y2-A)*23 + (w)(y3-B)*29; }')
print('static void fill(w s) { for (int j=0;j<256;j++) { s=s*1103515245+12345; A[j]=s>>16; B[j]=s>>12; C[j&63]=s; } }')
for k in range(2):
    print(f'unsigned b_t{k}(void) {{ H = 1;')
    for n in range(N):
        for _ in range(2): print(f'  fill({r(1<<30)}); m(keep({n}, {r(1,120)}, {r(1,60)}, {r(1<<20)}));')
    print('  for (int j=0;j<256;j++) { m(A[j]); m(B[j]); m(C[j&63]); } return H; }')
