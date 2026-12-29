# fuzz64.py <seed>: a random program with loops, 64 bit values, bit-fields and tables, for GEN=fuzz64.py fuzz.sh
import random,sys
R=random.Random(int(sys.argv[1])); c=R.choice
print('typedef unsigned long long u; typedef unsigned w; typedef unsigned short h; typedef unsigned char b;\nstatic u H; static void __attribute__((noinline)) m(u x){H=(H^x)*0x100000001b3ull;H^=H>>31;}')
T=['u','w','h','b']; W=[33,40,41,17,9,7,63,24]
f=[c(W) for _ in range(4)]; print('struct s{'+''.join(f'u f{i}:{n};' for i,n in enumerate(f))+'}; static struct s g; static b B[256]; static h M[256];')
for n in range(4):
    v=[f'v{i}' for i in range(6)]; ty={x:c(T) for x in v}
    def e(d=0):
        k=R.randrange(10) if d<3 else R.randrange(3)
        if k<2: return c(v)
        if k==2: return str(c([0,1,255,256,65535,65536,7,15,0x100000000]))+'ull' if R.random()<.3 else str(c([1,3,255,511,65535]))
        if k==3: return f'(({c(T)})({e(d+1)}))'
        if k==4: return f'(({e(d+1)})>>{R.randrange(1,8)})'
        if k==5: return f'((u)({e(d+1)})<<{R.randrange(1,40)})'
        if k==6: return f'g.f{R.randrange(4)}'
        if k==7: return f'{c(["B","M"])}[(b)({e(d+1)})]'
        return f'(({e(d+1)}){c("+-*&|^")}({e(d+1)}))'
    print(f'static void __attribute__((noinline)) t{n}('+','.join(f'{ty[x]} {x}' for x in v)+'){')
    print(f'  h k={R.randrange(2,12)}; do {{')
    for _ in range(R.randrange(4,10)):
        q=R.random()
        if q<.55: print(f'    {c(v)}={e()};')
        elif q<.7: print(f'    g.f{R.randrange(4)}={e()};')
        elif q<.8: print(f'    {c(["B","M"])}[(b)({c(v)})]={e()};')
        elif q<.9: print(f'    if({e()}{c(["!=0","==0",">5"])}) {c(v)}={e()};')
        else: print(f'    m({e()});')
    print('  } while(--k); '+''.join(f'm({x});' for x in v)+'}')
print('unsigned b_test(void){H=1;for(int i=0;i<256;i++){B[i]=i*37;M[i]=i*7919;}')
for n in range(4): print(f'  for(int i=0;i<3;i++)t{n}('+','.join(f'{R.getrandbits(64)}ull' for _ in range(6))+');m(g.f0);m(g.f1);m(g.f2);m(g.f3);')
print('return (w)(H^H>>32);}')
