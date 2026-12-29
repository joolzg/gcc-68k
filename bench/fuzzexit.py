# fuzzexit.py <seed>: random functions that can return early, before their registers are saved, for GEN=fuzzexit.py fuzz.sh
import random,sys
R=random.Random(int(sys.argv[1])); c=R.choice
print('typedef unsigned w; typedef int l; typedef unsigned short h; typedef short sh; typedef unsigned char b;\nstatic w H; static void __attribute__((noinline)) m(w x){H=(H^x)*16777619u;H^=H>>13;}')
print('struct s{struct s *n;w a;h x;b y,z;w t[4];}; static struct s P[8]; static b B[256]; static h M[256]; static w G[8]; static h K[8];')
T=['w','l','h','sh','b']; F=[]
def mem(p,i): return c([f'{p}->a',f'{p}->x',f'{p}->y',f'{p}->z',f'{p}->t[{R.randrange(4)}]',f'G[{R.randrange(8)}]',f'K[{R.randrange(8)}]',f'B[(b)({i})]',f'M[(b)({i})]'])
for n in range(6):
    args=[('struct s*','p')]+[(c(T),f'a{i}') for i in range(R.randrange(0,3))]; R.shuffle(args); V=[a for t,a in args if a!='p']
    def e(d=0):
        k=R.randrange(7) if d<2 else R.randrange(2)
        if k<=1: return c(V) if V and R.random()<.8 else str(c([0,1,3,20,255,4096,65535]))
        if k==2: return mem('p',e(d+1))
        if k==3: return f'({c(T)})({e(d+1)})'
        if k==4: return f'(({e(d+1)}){c([">>","<<"])}{R.randrange(1,5)})'
        return f'(({e(d+1)}){c("+-&|^")}({e(d+1)}))'
    ret=c(['void','w','h']); print(f'static {ret} __attribute__((noinline)) f{n}('+','.join(f'{t} {a}' for t,a in args)+'){')
    for i in range(R.randrange(1,4)):
        t=c(T); print(f'  {t} v{i}={c([mem("p",e(1)),e()])};'); V.append(f'v{i}')
    if R.random()<.4: print(f'  struct s *q=p->n; w *o=p->t+{R.randrange(4)};'); q='q'
    else: q='p'
    x=c(V); y=c([x,x,mem('p',x),e(1)]); cond=f'{y}{c(["==","!=",">","<"])}{c(["0","0",c(V),str(R.randrange(200))])}'
    if q=='q' and R.random()<.5: cond=c(['q==0','q==p'])
    if R.random()<.5: cond=f'__builtin_expect({cond},{R.randrange(2)})'
    if R.random()<.3: print(f'  if({cond}) {{ G[{R.randrange(8)}]={c(["1","0",x])}; return {"" if ret=="void" else c(["0","7",x])}; }}')
    else: print(f'  if({cond}) return {"" if ret=="void" else c(["0","7",x])};')
    if q=='q': print('  if(q==0) q=p; m(*o);')
    print(f'  h k={R.randrange(2,9)}; do {{')
    for _ in range(R.randrange(3,8)):
        r=R.random()
        if r<.5: v=c(V); print(f'    {v}={e()};')
        elif r<.7: print(f'    {q}->{c(["a","x","y","z","t[2]"])}={e()};')
        elif r<.85: print(f'    m({e()});')
        else: print(f'    if({e()}) {c(V)}+={e()};')
    print('  } while(--k); '+''.join(f'm({v});' for v in V)+(f' return {c(V)};' if ret!='void' else '')+'}'); F.append((n,ret,args))
print('unsigned b_test(void){H=1;for(int i=0;i<256;i++){B[i]=i*37;M[i]=i*7919;}')
print('for(int i=0;i<8;i++){P[i].n=i&1?&P[i/2]:0;P[i].a=i&2?i*0x1234567u:0;P[i].x=i*77&(i&1?-1:0);P[i].y=i*i;P[i].z=i&1;G[i]=i*99;K[i]=i&3?i:0;for(int j=0;j<4;j++)P[i].t[j]=i*j;}')
print('w a=1,d=2,g=3,j=4; for(int i=0;i<24;i++){')
for n,ret,args in F:
    call=f'f{n}('+','.join('&P[i&6]' if a=='p' and R.random()<.3 else '&P[i&7]' if a=='p' else c(['0','i','i*0x10001u','a','d','(i&1)*300']) for t,a in args)+')'
    print(f'  {call}; a+=i^d; d^=a<<1; g+=a; j-=g;' if ret=='void' else f'  m({call}+a); a+=d; d^=g+i; g+=j; j-=a;')
print('  m(a);m(d);m(g);m(j);} for(int i=0;i<8;i++){m(P[i].a);m(P[i].x);m(P[i].y);m(P[i].z);m(P[i].t[2]);m(G[i]);} return H;}')
