# fuzzcopy.py <seed>: random loops that copy between two places at a fixed distance, for GEN=fuzzcopy.py fuzz.sh
import random,sys
R=random.Random(int(sys.argv[1])); c=R.choice
print('typedef unsigned long long u; typedef unsigned w; typedef unsigned short h; typedef unsigned char b; typedef short sh; typedef signed char sb;\nstatic w H; static void __attribute__((noinline)) m(w x){H=(H^x)*16777619u;H^=H>>13;}')
print('static u Z[1200]; static w G[8]; struct s{w a;h x;b y,z;};')
N=8; T={'b':1,'sb':1,'h':2,'sh':2,'w':4,'u':8,'struct s':8}
for n in range(N):
    t=c(list(T)); z=T[t]; down=R.random()<.5; f=c(['static ','']); num=t!='struct s'
    def val(x):
        if not num: return x
        return c([x,x,x,x,f'{x}+{R.randrange(1,99)}',f'{x}^v',f'~{x}',f'{x}|1',f'({c(["b","h","w"])}){x}'])
    k=R.randrange(9); P='p--; ' if down else ''; Q='' if down else ' p++;'
    op='=' if not num else c(['=']*7+['+=','^='])
    print(f'{f}void __attribute__((noinline)) t{n}({t} *p,{t} *q,long o,h n,w v){{')
    if k==0: print(f'  {t} *e=p{"-" if down else "+"}n; do {{ {P}*({t}*)((b*)p+o){op}{val("*p")};{Q} }} while(p!=e);')
    elif k==1: print(f'  {"for(int i=n;i>0;i--)" if down else "for(int i=0;i<n;i++)"} {{ q[i]{op}{val("p[i]")}; {c(["","",f"v+=p[i{c(chr(43)+chr(45))}1];"]) if num else ""} }}')
    elif k==2: print(f'  do {{ {P}{t} x=*p;{Q} *({t}*)((b*)p+o{"+" if R.random()<.5 else "-"}{z*R.randrange(3)}){op}{val("x")}; }} while(--n);')
    elif k==3: print(f'  long d=(b*)q-(b*)p; while(n--) {{ {P}*({t}*)((b*)p+d){op}{val("*p")};{Q} {c(["","G[n&7]+=v;"])} }}')
    elif k==4: print(f'  do {{ {P}*({t}*)((b*)p+o){op}{val("*p")}; *({t}*)((b*)p+o+{z*160}){op}{val("*p")};{Q} }} while(--n);')
    elif k>5: # to or from a fixed address, as a screen
        s=R.randrange(10,90); g=f'({t}*)((b*)Z+{8*R.randrange(64,70)})'; i=f'[i+{R.randrange(3)}]' if R.random()<.3 else '[i]'; a,q=(f'(({t}*)0x13000)',f'({g})') if k<8 else (f'({g})',f'(({t}*)0x13000)')
        print(f'  for({"int" if R.random()<.7 else "h"} i={f"{s};i>0;i--" if down else f"0;i<{s};i++"}) {a}{i}{op}{val(q+i)};')
    else: print(f'  {t} *a=({t}*)((b*)Z+4800); for(int i={"n;i>0;i--" if down else "0;i<n;i++"}) a[i]{op}{val("p[i]")};')
    print('  G[1]^=v; }')
print('static void fill(void){for(int i=0;i<1200;i++)Z[i]=i<200?i*0x9E3779B97F4A7C15ull+i:0;for(int i=0;i<200;i++)((u*)0x13000)[i]=i*0x1234567ull;} static void sum(void){for(int i=0;i<1200;i++){m(Z[i]);m(Z[i]>>32);}for(int i=0;i<200;i++)m(((u*)0x13000)[i]^((u*)0x13000)[i]>>32);}')
print('unsigned b_test(void){H=1;')
for n in range(N):
    for _ in range(2):
        o=R.choice([2400,3200,2408,2416]); L=R.randrange(1,60)
        print(f'  fill(); t{n}((void*)(Z+64),(void*)((b*)(Z+64)+{o}),{o},{L},{R.randrange(1<<16)}); sum();')
print('  for(int i=0;i<8;i++)m(G[i]); return H;}')
