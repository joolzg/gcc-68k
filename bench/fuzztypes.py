#!/usr/bin/env python3
"""Random programs that read and write the same memory with several types. What runs is valid C: a load has the type of the
last store, or may alias everything. On the paths that do not run the types are wrong, so a compiler must not use them
for the others (PR 128637, 128638, 128645). Usage: fuzztypes.py <seed>"""
import random, sys
r = random.Random(int(sys.argv[1]))
SIZE = {'int': 4, 'long': 4, 'float': 4, 'short': 2, 'S.a': 2, 'S.b': 2, 'char': 1, 'ai': 4, 'as': 2, 'cpy4': 4, 'cpy2': 2, 'zero': 4, 'll': 8}
ANY = {'char', 'ai', 'as', 'cpy4', 'cpy2', 'zero'}
PTR = ['p', 'q', '(p+o)', 'w']

LOAD = False    # loads mostly use one pointer, or nothing is ever the same value
def addr(t, off):
    a = 'p' if r.random() < (.9 if LOAD else .45) else r.choice(PTR)
    return f"({a}+{off})" if off else a
def lval(t, off):
    a = addr(t, off)
    if t in ('S.a', 'S.b'): return f"((struct S *)({a}{'-2' if t == 'S.b' else ''}))->{t[2]}"
    return f"*({ {'char': 'unsigned char', 'll': 'long long'}.get(t, t)} *){a}"
def place(t):
    if t == 'S.a': return r.choice([0, 4])
    if t == 'S.b': return r.choice([2, 6])
    return r.randrange(0, 8, SIZE[t]) if r.random() < .15 else 0

def stmt(depth, loop):
    global LOAD
    k = r.random()
    if depth and k < .4:
        c = r.randrange(5); return ('if', c, block(depth - 1, loop), block(depth - 1, loop) if r.random() < .6 else [])
    if depth and not loop and k < .42: return ('for', r.randrange(1, 4), block(depth - 1, True))
    LOAD = k > .7
    t = r.choice(['int'] * 4 + ['float'] * 4 + ['ai', 'cpy4'] * 2 + ['long', 'short', 'S.a', 'as', 'cpy2', 'll'] + ([] if LOAD else ['zero', 'zero', 'short', 'S.b', 'char', 'char']))
    off = r.randrange(4) if t == 'char' else place(t)
    if not LOAD:
        v = 0 if t == 'zero' else r.randrange(1, 100)
        if t == 'zero': s = f"memset({addr(t, off)},0,4);"
        elif t in ('cpy4', 'cpy2'):
            s = f"{{ {'int' if t == 'cpy4' else 'short'} u={v}; memcpy(AL({addr(t, off)},{SIZE[t]}),&u,{SIZE[t]}); }}"
        else: s = f"{lval(t, off)}={r.choice(['x', str(v), str(v)]) if t != 'float' else v};"
        return ('store', t, off, s)
    if t in ('cpy4', 'cpy2'): s = f"{{ {'int' if t == 'cpy4' else 'short'} u; memcpy(&u,AL({addr(t, off)},{SIZE[t]}),{SIZE[t]}); s=s*3+u; }}"
    elif t == 'float': s = f"{{ union {{ float f; int i; }} u; u.f={lval(t, off)}; s=s*3+u.i; }}"
    else: s = f"s=s*3+(int){lval(t, off)};"
    return ('load', t, off, s)
def block(depth, loop): return [stmt(depth, loop) for _ in range(r.randrange(1, 4))]

def run(b, mem, c):
    """Is every load that runs allowed?"""
    for s in b:
        if s[0] == 'if':
            if not run(s[2] if c[s[1]] else s[3], mem, c): return False
        elif s[0] == 'for':
            if not all(run(s[2], mem, c) for _ in range(s[1])): return False
        else:
            kind, t, off, n = s[0], s[1], s[2], SIZE[s[1]]
            ty = t if t not in ANY else None
            for i in range(n):
                if kind == 'store': mem[off + i] = (ty, off) if ty else None
                elif ty and mem[off + i] not in (None, (ty, off)): return False
                # bytes written as char or with memcpy have no type of their own here
    return True
def show(b, ind=1):
    for s in b:
        if s[0] == 'if':
            print(' ' * ind + f"if (c{s[1]}) {{"); show(s[2], ind + 1)
            if s[3]: print(' ' * ind + '} else {'); show(s[3], ind + 1)
            print(' ' * ind + '}')
        elif s[0] == 'for': print(' ' * ind + f"for (int i{ind}=0;i{ind}<n{s[1]};i{ind}++) {{"); show(s[2], ind + 1); print(' ' * ind + '}')
        else: print(' ' * ind + s[3])

print("""void *memcpy(void *, const void *, unsigned long); void *memset(void *, int, unsigned long);
typedef int __attribute__((may_alias)) ai; typedef short __attribute__((may_alias)) as; struct S { short a, b; };
#define AL(p,n) __builtin_assume_aligned(p,n)
static long long M[2];""")
for f in range(60):
    while True:
        c = [r.randrange(2) for _ in range(5)]
        b = [x for _ in range(r.randrange(2, 5)) for x in block(r.randrange(1, 4), False)]
        if run(b, [None] * 8, c): break
    print(f"__attribute__((noipa)) int f{f}(char *p,char *q,char *w,int o,int x,int c0,int c1,int c2,int c3,int c4,int n1,int n2,int n3) {{ int s=0;")
    show(b); print(" return s*31+((unsigned char *)p)[3]+((ai *)q)[1]; }")
    print(f"int b_{f}(void) {{ M[0]=0x0102030405060708LL; return f{f}((char *)M,(char *)M,(char *)M,0,{r.randrange(99)},{','.join(map(str, c))},1,2,3)+*(ai *)M; }}")
