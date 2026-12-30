# fuzzbits.py <seed>: random code with words that are changed byte by byte, tests of their bits, sums of bytes, and pointers
# with an offset that seldom changes, for GEN=fuzzbits.py fuzz.sh
import random,sys
R=random.Random(int(sys.argv[1])); c=R.choice; r=R.randrange
print('''typedef unsigned w; typedef unsigned short h; typedef unsigned char b; typedef short sh; typedef signed char sb; typedef int i;
typedef union { h w; struct { b h,l; }; } P; typedef union { w w; struct { h h,l; }; b b[4]; } Q;
static w H; static void __attribute__((noinline)) m(w x){H=(H^x)*16777619u;H^=H>>13;}
static b M[1024]; static h X[64]; static b __attribute__((noinline)) slow(h a){m(a); return a>>3;}
#define RD(a) (((a)&0x8000)?(M+512)[(sh)(a)>>6]:slow(a))''')
C16=lambda: c(['0x8b00','0x9200','0x6800','0x7fff','0x8000','0xff00','0','0x00ff','0x4000',hex(r(65536))])
C8=lambda: c([str(1<<r(8)),str(255^(1<<r(8))),str(r(256)),'0','1','255'])
C32=lambda: c(['0x80000000','0xffff0000','0x7fffffff',hex(r(2**32)),'0xff','0xffff','65536'])
W=['p.w','q.w']; B=['p.l','p.h','q.l','q.h','a','d']
def e8(): return c([lambda:c(B),lambda:C8(),lambda:f'(b)({c(B)}{c("+-&|^")}{c(B+[C8()])})',lambda:f'(b)({c(B)}{c(["<<",">>"])}{r(8)})',lambda:f'(b)({c(W)}>>{r(9)})',lambda:f'z.b[{r(4)}]',lambda:'RD(p.w)',lambda:'(b)v'])()
def e16(): return c([lambda:c(W),lambda:C16(),lambda:f'(h)({c(W)}{c("+-&|^")}{c(W+[C16()])})',lambda:f'(h)({c(W)}{c(["<<",">>"])}{r(16)})',lambda:c(['z.h','z.l']),lambda:f'(h)((sh){c(W)}>>{r(16)})',lambda:f'(h)({c(B)}*{c(B)})',lambda:f'(h)(sh)(sb){c(B)}'])()
def e32(): return c([lambda:'z.w',lambda:C32(),lambda:f'(z.w{c("+-&|^")}{c(["z.w","s",C32(),c(W),c(B)])})',lambda:f'(z.w{c(["<<",">>"])}{r(32)})',lambda:f'(w)((i)z.w>>{r(32)})',lambda:f'(w)(i)(sh){c(W)}',lambda:'(w)-z.w',lambda:'(w)~s',lambda:f'(w)({c(W)}*{c(W)})'])()
def cond():
    k=r(9); x=c(W)
    if k==0: return f'{x}&{1<<r(16)}'
    if k==1: return f'(sh){x}{c(["<",">=",">","<="])}{c(["0","0","-1",str(r(65536)-32768)])}'
    if k==2: return f'{x}{c(["<",">=",">","<=","==","!="])}{C16()}'
    if k==3: return f'{c(B)}{c(["<",">=","==","!="])}{C8()}'
    if k==4: return f'(z.w&{hex(1<<r(32))})'
    if k==5: return f'(i)z.w{c(["<",">=",">","<="])}{c(["0","-1","(i)"+C32()])}'
    if k==6: return f'(sb){c(B)}{c(["<",">="])}0'
    if k==7: return f'({x}&{C16()}){c(["==","!="])}{C16()}'
    return f'z.w{c(["<",">=",">","<=","==","!="])}{C32()}'
def st(n,deep):
    k=r(13)
    if k<3: return f'{c(["p","q"])}.{c("lh")}{c(["=","=","+=","-=","^=","|=","&="])}{e8()};'
    if k==3: return f'{c(W)}{c(["=","=","+=","-=","^=","|=","&="])}{e16()};'
    if k==4: return f'z.w{c(["=","+=","-=","^=","|=","&="])}{e32()};'
    if k==5: return c([f'z.{c("hl")}={e16()};',f'z.b[{r(4)}]={e8()};'])
    if k==6: return f'{c("ad")}={e8()};'
    if k==7: return f's{c(["+=","^="])}{c(["RD(p.w)","RD(q.w)",cond(),e32()])};'
    if k==8: return c(['p=q;','q=p;','{P t=p;p=q;q=t;}','p.l++;','q.h--;'])
    if k==9: return 'g=M+(z.w&63); '+'v+=g[%d]; s+=v; '*4%tuple(r(8) for _ in range(4))
    if k==10: return f'm({c([e32,e16,e8])()});'
    if deep and k==11: return f'if({cond()}) {{ {" ".join(st(n,deep-1) for _ in range(r(1,4)))} }}'+(f' else {{ {" ".join(st(n,deep-1) for _ in range(r(1,3)))} }}' if r(2) else '')
    if deep: return f'for(int j{deep}=0;j{deep}<{r(2,6)};j{deep}++) {{ {" ".join(st(n,deep-1) for _ in range(r(1,5)))} if({cond()}) {c(["break;","continue;","s+=3;"])} }}'
    return 's++;'
N=6
for n in range(N):
    print(f'static w __attribute__((noinline)) t{n}(h x,b a,w y,b d){{ P p={{.w=x}},q={{.w={C16()}}}; Q z={{.w=y}}; w s=0,v=y>>3; const b*g; {c(["","p.w|=0x8000;","p.h=0x92;","z.w&=0xff;","z.h=0;"])}')
    for _ in range(r(6,14)): print('  '+st(n,2))
    print('  m(p.w); m(q.w); m(z.w); m(a^d<<8); return s+v; }')
for n in range(3):
    t=c(['b','h']); o=c(['w','int','h']); u=c(['p[len-1]!=y','p[1]==y','(m(*p),0)','0'])
    print(f'''static w __attribute__((noinline)) l{n}(const {t}*base,h i,{o} len,{t} x,{t} y,int n){{ w s=0; const h*nx=X; do {{ const {t}*p=base+{c(["i","(i&63)"])};
  if(p[len]{c(["==","!="])}x||{u}) {{ {c(["continue;","continue;","s++; continue;"])} }} {c(["s+=*p;","s^=p[2];","m(p-base);"])} len={c(["len+1","(len+n)&31","p[1]&15","s&15"])}; {c(["","if(len>40) break;","x=p[len];"])} }} while((i=nx[i&63])>{r(3)} && --n); return s+len*7; }}''')
print('unsigned b_test(void){H=1; for(int k=0;k<1024;k++)M[k]=k*37>>2; for(int k=0;k<64;k++)X[k]=k*11+5&63;')
for n in range(N):
    for _ in range(5): print(f'  m(t{n}({c([C16(),str(r(65536))])},{r(256)},{c([C32(),hex(r(2**32))])},{r(256)}));')
for n in range(3):
    for _ in range(3): print(f'  m(l{n}((void*)(M+{2*r(20)}),{r(64)},{r(1,12)},M[{r(300)}],M[{r(300)}],{r(1,60)}));')
print('  return H;}')
