# Random programs with (x >> 16) & mask: fixed point steps through a table, masks known to be short, long, or short on one path only
import random,sys
r=random.Random(int(sys.argv[1]))
print('#include <stdint.h>\ntypedef uint32_t u32;\n#define N __attribute__((noinline))\nstatic uint8_t tab[65536];')
def mask(n):
    return r.choice([f'u32 {n}=p&0xff',f'u32 {n}=(p>>8)&0xff',f'u32 {n}=(uint16_t)p',f'u32 {n}=(uint16_t)q|1',f'u32 {n}=p&0x1ffff',f'u32 {n}=p',
        f'u32 {n}=(h&1)?(uint8_t)p:(uint16_t)q',f'u32 {n}=(h&1)?(uint8_t)p:q',f'u32 {n}=(int16_t)p',f'u32 {n}=(uint16_t)p; if (h&2) {n}+=q&0xffff',
        f'u32 {n}=(uint8_t)p; {n}<<={r.randrange(1,24)}',f'u32 {n}=(uint16_t)p>>3',f'u32 {n}={r.choice([255,0xffff,0x10001,0x3f00])}'])
def use(x,m):
    t=r.choice(['u32','u32','int32_t','uint16_t'])
    return r.choice([f'(({x}>>16)&{m})',f'({m}&({x}>>16))',f'((({x}>>16)&{m})<<{r.randrange(1,12)})',f'(u32)({t})(({x}>>16)&{m})',
        f'((({x}>>16)&{m})+({x}>>16))',f'((({x}>>16)&{m})^(({x}>>16)&n))',f'(({x}>>16)|{m})',f'(({x}>>16)^({x}&{m}))',f'((({x}>>{r.choice([8,15,17,24])})&{m}))'])
for f in range(12):
    L=[f'N u32 f{f}(u32 x,u32 y,u32 p,u32 q,u32 h){{',f' {mask("m")}; {mask("n")};']
    for _ in range(r.randrange(1,4)):
        a,b=use(r.choice('xy'),'m'),use(r.choice('xyh'),'n'); c=r.randrange(5); e=r.choice([f'{a}|{b}',f'{a}+{b}',f'{a}^{b}',a])
        if c==0: L.append(f' h=h*33+({e});')
        elif c==1: L.append(f' for (int w={r.randrange(2,20)};w>0;w--) {{ h=h*5+tab[({e})&0xffff]; x+=p*{r.randrange(1,99999)}; y+=q; {r.choice(["","m>>=1;","n=x>>20;","m=n;","if (w&1) n|=h;","y=x>>16;"])} }}')
        elif c==2: L.append(f' {{ u32 t=x>>16; h+=t&m; {r.choice(["x=t;","x+=3;","h^=t;","m=t;","y=t&n;"])} h=h*7+({e}); }}')
        elif c==3: L.append(f' if (({e})>{r.randrange(1,60000)}) h+=x; else {{ h^=({b}); m=(uint8_t)y; }}')
        else: L.append(f' x=({e}); y=x<<16|(h&0xffff); h+=({use("y","m")});')
    print('\n'.join(L)+'\n return h; }')
    print(f'u32 b_{f}(void){{ u32 h={r.randrange(1<<30)}; for (int32_t i=0;i<65536;i+=1+(i&31)) tab[i]=i*7+(i>>8); for (u32 i=0;i<12;i++) h=f{f}(i*{r.randrange(1<<32)}u,h^{r.randrange(1<<32)}u,i*{r.randrange(1<<32)}u+h,h*{r.randrange(1<<30)}u,h); return h; }}')
print('#ifdef MAIN\nint printf(const char*,...);\nint main(void){')
for f in range(12): print(f' printf("b_{f} %x\\n",(unsigned)b_{f}());')
print(' return 0; }\n#endif')
