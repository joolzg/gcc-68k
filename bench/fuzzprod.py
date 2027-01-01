# Random programs with products of small numbers by constants: arrays of structures, shifts and additions by hand, loops
import random,sys
r=random.Random(int(sys.argv[1])); T=['int8_t','uint8_t','int16_t','uint16_t']
print('#include <stdint.h>\ntypedef uint32_t u32;\n#define N __attribute__((noinline))\nvolatile int16_t sink;')
sizes=[r.choice([r.randrange(3,60),r.randrange(60,500),r.choice([288,100,1000,320,160,1672,332,7*64,255,257])])&~1 or 6 for _ in range(4)]
for k,s in enumerate(sizes):
    a=r.randrange(0,max(1,(s-4)//2))*2
    print(f'struct S{k} {{ char p[{a}]; int16_t v; char q[{s-2-a}]; }} a{k}[24]; /* {s} bytes */')
def val(): return r.choice(['x','y','(x&15)','(y>>2)','(x+y)','(x^3)','z'])
def steps(t):
    # one chain of shifts and additions, some steps used again
    o=[f'  u32 b=(u32)(int32_t)({t}){val()}, t0=b;']; n=r.randrange(2,7)
    for i in range(1,n+1):
        p=lambda: r.choice(['b']+[f't{j}' for j in range(i)]); q=f't{i-1}'
        o.append(f'  u32 t{i}='+r.choice([f'{q}<<{r.randrange(1,9)}',f'{q}<<{r.randrange(1,20)}',f'{q}+{p()}',f'{q}-{p()}',f'{p()}-{q}',f'-{q}',f'({q}<<{r.randrange(1,7)})+b'])+';')
    o.append(f'  h=h*33+t{n}'+r.choice(['',f'+t{r.randrange(n+1)}','^b'])+';'); return '\n'.join(o)
K=r.randrange(3,6)
for f in range(K):
    t,u=r.choice(T),r.choice(T); k=r.randrange(4)
    print(f'N u32 f{f}({t} x,{u} y,u32 h){{ int16_t z=x+y;'); 
    for _ in range(r.randrange(1,4)):
        c=r.randrange(5); i=f'({r.choice(T)})({val()}&15)'; e=f'(uint8_t)({val()}%23u)'; m=r.choice([i,e,'w'])
        if c==0: print(f' {{ {r.choice(T)} w={i}; h+=a{k}[{m}].v; a{k}[{m}].v=h; }}')
        elif c==1: print(f' {{ {r.choice(T)} w={e}; if (h&1) a{k}[w].v+=y; else h^=a{(k+1)%4}[w].v; h+=a{k}[w].q[0]; }}')
        elif c==2: print(f' for ({r.choice(T)} w=0;w<{r.randrange(2,20)};w+={r.choice([1,1,2,3])}) {{ h=h*5+a{k}[w].v; if (h&4) a{k}[({i})].v=w; }}')
        elif c==3: print(f' {{\n{steps(r.choice(T))}\n }}')
        else: print(f' {{ u32 l=0; for (int16_t w=0;w<5;w++) {{\n{steps(r.choice(T))}\n  l=l*3+b+w; x+=w; }} h^=l; }}')
    print(' return h; }')
    print(f'u32 b_{f}(void){{ u32 h={r.randrange(1<<30)}; for (int16_t i=0;i<24;i++) a{k}[i].v=i*{r.randrange(1,3000)}; for (int32_t i=0;i<12;i++) h=f{f}(({t})(i*{r.randrange(1,70000)}-{r.randrange(40000)}),({u})(i*{r.randrange(1,70000)}),h); return h; }}')
