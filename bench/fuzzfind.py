# fuzzfind.py <seed>: random loops that look for something and stop there, for GEN=fuzzfind.py fuzz.sh
import random,sys
R=random.Random(int(sys.argv[1])); c=R.choice; r=R.randrange
print('#define A_ __attribute__((may_alias))\ntypedef unsigned w A_; typedef unsigned short h A_; typedef unsigned char b; typedef short sh A_; typedef signed char sb; typedef int i A_;\nstatic w H; static void __attribute__((noinline)) m(w x){H=(H^x)*16777619u;H^=H>>13;}')
print('static w A[160],B[160],G[8];')
N=10; T=['b','b','sb','h','h','sh','w','i']; sig=[]
def cond(t,two):
    x,y=c(['*p','*p','p[0]']),'*q' if two else c(['v','v','v',str(r(4)),'0'])
    if c([0,0,0,1]): x,y=y,x
    k=r(9)
    return f'{x}{c(["==","!=","<",">",">=","<="]) if k<5 else c(["==","!="])}{y}' if k<8 else f'(*p&{1<<r(7)}){c(["==","!="])}0'
for n in range(N):
    t=c(T); two=R.random()<.45; k=r(7); st=' q++;' if two else ''; step=c(['p++;'+st]*3+[st+' p++;','p++;'+st+' s++;','s+=n; p++;'+st, f'p+={c([1,2])};'+st])
    after=c(['']*4+['if(*p==w3) s+=5;','s+=*p;','if(p[-1]!=w3) s^=7;','G[s&7]++;'])
    out=c(['s']*2+['(b*)p-(b*)P','(b*)p-(b*)P','*p+s','n','n*3+s']+(['*p-*q','*p-*q','(b*)q-(b*)Q'] if two else []))
    ty=c(['w','h','i']) ; f=c(['static ',''])
    a=cond(t,two); d=c([cond(t,two),cond(t,False)])
    pre=c(['']*3+['s=v;','G[1]=v;','s=*p;'])
    print(f'{f}w __attribute__((noinline)) t{n}({t} *p,{t} *q,{t} v,{ty} n,{t} w3){{ {t} *P=p,*Q=q; w s=0; {pre}')
    if k==0: print(f'  while(n--) {{ if({a}) return {out}; {step} {after} }}')
    elif k==1: print(f'  {t} *e=p+n; while(p<e) {{ if({a}) break; {step} {after} }}')
    elif k==2: print(f'  int j; for(j=0;j<n;j++) {{ if({a}) break; {step} {after} }} s+=j;')
    elif k==3: print(f'  do {{ if({a}) goto out; {after} {step} }} while(--n); s++; out:;')
    elif k==4: print(f'  while(n && {a}) {{ {step} n--; if({d}) {{ s+=3; {c(["","break;","continue;"])} }} }}')
    elif k==5: print(f'  for(;n;n--) {{ if({a}) {{ s+=2; {step} if({d}) return {out}; }} else {{ {step} }} {after} }}')
    else: print(f'  if({a}) {{ {step} if({d}) {{ {step} s+=9; }} else s+=n; }} else {{ {c(["",step])} s^=3; }}')
    print(f'  return {out}; }}'); sig.append(t)
print('static void fill(int k){b*a=(b*)A,*z=(b*)B;for(int i=0;i<640;i++)a[i]=z[i]=k==0?i&3?0:i>>2&3:k==1?(i*7&127):k==2?(i&1?i>>3:0):1;}')
print('unsigned b_test(void){H=1;')
for n in range(N):
    for _ in range(4):
        L=r(1,50); print(f'  fill({r(4)}); ((b*)B)[{r(200)}]^={r(1,9)}; ((b*)A)[{r(200)}]^={r(1,255)}; m(t{n}(({sig[n]}*)(A+4),({sig[n]}*)(B+4),{c([str(r(4)),str(r(128)),str(r(65536))])},{L},{r(5)}));')
print('  for(int i=0;i<8;i++)m(G[i]); return H;}')
