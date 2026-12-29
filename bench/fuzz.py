import random, sys
R = random.Random(int(sys.argv[1])); T = ["u8", "u16", "u32", "s8", "s16", "s32"]
print("typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef signed char s8; typedef short s16; typedef long s32;")
print("struct __attribute__((packed, may_alias)) U { u32 v; };")
print("u8 ab[72]; u16 aw[64]; u32 al[64]; struct S { u8 a; s16 b; u8 c; u32 d; s8 e; u8 f; } st[16];")
N = R.choice([1, 2, 3, 4, 5, 6, 8, 9]); print(f"struct B {{ u8 b[{N}]; }}; static char c1 = 1; static struct B bs[8]; u8 c2 = 2; struct B bt[8]; static struct {{ u8 x; struct B b; }} bu[8];")  # bytes, that may be at an odd address
G = [(f"g{i}", R.choice(T)) for i in range(8)]
for n, t in G: print(f"{R.choice(['', 'volatile '])}{t} {n};")
K = [0, 1, 2, 3, 7, 8, 15, 16, 31, 100, 127, 128, 255, 256, 300, 511, 1000, 4660, 32767, 32768, 65280, 65535, 65536, 100000, 0x12345678, 0xffff0000, 0xff00ff]
H = []  # local functions with arguments of all kinds.  C has no order for a call in an expression, so it is a statement
def call(v, d):
    n, ps = R.choice(H)
    return f"{n}(" + ", ".join(f"{t[:-2].replace('u8', 'ab').replace('u16', 'aw')} + ({e(v, 0)} & 31)" if t.endswith(" *") else e(v, d-1) for t in ps) + ")"
def e(v, d):
    c = R.randrange(12) if d > 0 else R.randrange(3)
    if c == 0: return f"{R.choice(K)}u"
    if c < 3: return R.choice(v)
    a, b = e(v, d-1), e(v, d-1)
    if c < 6: return f"({a} {R.choice('+-&|^')} {b})"
    if c == 6: return f"((u32){a} {R.choice(['<<', '>>'])} {R.choice([1,2,3,4,7,8,12,15])})"
    if c == 7: return f"(({R.choice(T)}){a})"
    if c == 8: return R.choice([f"ab[{a} & 63]", f"aw[{a} & 63]", f"al[{a} & 63]", f"st[{a} & 15].{R.choice('abcdef')}"])
    if c == 9: return f"({a} {R.choice(['<', '>', '==', '!=', '<=', '>='])} {b})"
    if c == 10: return f"({a} {R.choice(['*', '/ 10 +', '% 10 +', '/ 7 +', '* 40 +'])} {b})" if R.random() < .6 else f"({a} ? {b} : {e(v, d-1)})"
    k = R.choice(["", "+1", "+2"]); i = f"({a} & 31)"
    return R.choice([f"(ab[{i}] << 8 | ab[{i}+1])", f"(ab[{i}+1] << 8 | ab[{i}])", f"(~{a})", f"(-{a})"])
def pair(a):  # quotient and remainder of the same number
    t = R.choice(["u32", "s32", "u16", "s16", "u8"]); k = R.choice([3, 5, 7, 10, 10, 60, 100, 1000, 40000, 65535, 65537]) if t[1:] == "32" else R.choice([3, 5, 7, 10, 10, 60, 100])
    k = f"{k}" + ("u" if t[0] == "u" else ""); return R.choice([f"((({t}){a} / {k}) * 3 ^ (({t}){a} % {k}))", f"(({t}){a} % {k})", f"(({t}){a} / {k})"])
def mask(a): return R.choice([f"(ab[{a} & 63] {R.choice('&|')} {R.choice([1, 3, 7, 15, 63, 127, 248])})", f"(aw[{a} & 63] {R.choice('&|')} {R.choice([3, 15, 127, 0xfff0])})", f"(u16)(al[{a} & 63] >> 16)", f"(s16)((s32)al[{a} & 63] >> 16)"])
plain = e
def e(v, d):  # what Z80 code in C does: bytes that make words, and address ranges
    if d < 1 or R.random() > .2: return plain(v, d)
    if R.random() < .3: return R.choice([pair, mask])(plain(v, d-1))
    a, b = plain(v, d-1), plain(v, d-1); lo = R.choice([1, 32, 255, 256, 4096, 16384, 16416, 32768, 49152, 65000, 65535, 65536]); n = R.choice([1, 2, 63, 256, 4096, 65536 - lo, 65537 - lo, 65535])
    return R.choice([f"((u32)(u16){a} - {lo}u {R.choice(['<', '<=', '>', '>='])} {max(n, 0)}u)", f"((u32)((u8){a} << 8 | (u8){b}) - {lo}u {R.choice(['<', '>='])} {max(n, 0)}u)",
        f"((struct U *)(ab + ({a} & 63)))->v", f"((u32)(ab + ({a} & 63)) - (u32)ab)", f"*(ab + (u8)(((u16){a} & 255) | {R.choice([0x100, 0x4100])}) % 64)",
        f"((u16){a} >> 8)", f"((u8)((u16){a} >> 8))", f"((u8)({a} >> 8) {R.choice(['==', '!=', '<'])} {R.choice([0, 1, 63, 64, 128, 255])})", f"(u16)(({a} & 255) | ((u8){b} << 8))", f"(u16)(({a} & 0xff00) | (u8){b})",
        f"(u16)(((u16){a} & 255) | {R.choice([0x100, 0x4000, 0x8000, 0xff00])})", f"(u32)((u8){a} << 8 | (u8){b})", f"(u8)((u8){a} << 1 | (u8){b} >> 7)", f"(u8)((u8){a} >> 1 | (u8){b} << 7)", f"((u8){a} >> 7)", f"(u8)((u8){a} << 7)"])
def tail(v, rt, regs):  # end with a call, through a pointer or not: a jump, the arguments must survive it
    h = [x for x in H if x[0] in RT and RT[x[0]] == (rt, regs)] or [x for x in H if RT[x[0]][0] == rt]
    if not h: return None
    n, ps = R.choice(h)
    return f"{n}(" + ", ".join((R.choice([w for w in PV if w[1] == t] or [(t[:-2].replace("u8", "ab").replace("u16", "aw") + f" + {R.randrange(32)}", t)])[0] if t.endswith(" *") else R.choice([x for x in v if "(" not in x])) for t in ps) + ")"
RT = {}; PV = []
def lv(v): return R.choice([R.choice(v)] * 3 + [f"((struct U *)(ab + ({e(v,1)} & 63)))->v", f"ab[{e(v,1)} & 63]", f"aw[{e(v,1)} & 63]", f"al[{e(v,1)} & 63]", f"st[{e(v,1)} & 15].{R.choice('abcdef')}"])
def s(v, d, ind, loops):
    p = "  " * ind; c = R.randrange(10)
    if H and R.random() < .25: print(f"{p}{{ {R.choice(T)} t = {call(v, 2)}; {R.choice(v)} {R.choice(['=', '+=', '^='])} t; }}"); return
    if R.random() < .08:  # a small loop that runs a constant number of times
        a, b = R.choice(["ab", "aw", "al"]), R.choice(["ab", "aw", "al"]); n = R.choice([4, 5, 8, 9, 12, 17, 20, 24, 31, 32, 60, 63]); o = R.randrange(0, 65 - n); t = {"ab": "u8", "aw": "u16", "al": "u32"}
        print(f"{p}{{ {t[a]} *to = {a} + {o}; {t[b]} *from = {b}{R.choice(['', f' + {64 - n}'])}; {R.choice(T)} x = {R.choice(v)}; for (int n = 0; n < {n}; n++) {R.choice(['*to++ = x;', '*to++ = *from++;', '*to++ ^= x;', '*to++ += *from++;', '{ *to++ = *from++ & x; }', '{ x += *from++; }', '{ x = x * 2 ^ *from++; *to++ = x; }', '{ to[n] = 0; }', '{ *to++ = *from++; x++; }'])} {R.choice(v)} += x; }}"); return
    if R.random() < .06:  # the same count on both ways out of a condition: one constant for two loops, or for a loop and a value
        n = R.choice([4, 8, 12, 20, 32, 60]); g = [x for x, _ in G]
        def body(): return " ".join(f"{R.choice(g)} {R.choice(['+=', '-=', '^='])} {R.choice([R.choice(g), str(R.randint(1, 8)) + 'u', str(R.choice(K)) + 'u'])};" for _ in range(R.randint(1, 3)))
        def loop(): return f"for (int n = 0; n < {n}; n++) {{ {body()} }}"
        print(f"{p}if ({e(v, 1)}) {{ {loop()} }} else {{ {R.choice([loop(), loop(), f'{R.choice(g)} += {n - 1}u;'])} }}"); return
    if R.random() < .06:  # pointers with steps of their own, and two that change places
        t = {"ab": "u8", "aw": "u16", "al": "u32"}; a, b = R.choice(list(t)), R.choice(list(t)); n = R.choice([4, 6, 8, 12, 16, 20]); m = R.randrange(1, 64 // n + 1); q = R.randrange(1, 64 // n + 1); x = R.choice(v)
        if R.random() < .4: print(f"{p}{{ {t[a]} *to = {a}, *from = {a} + {R.randrange(1, 32)}; for (int n = 0; n < {R.choice([8, 12, 20, 31])}; n++) {{ {t[a]} x = *to; {R.choice(['*to++ = *from; *from++ = x;', '*to++ = *from + 1; *from++ ^= x;', '*to = from[1]; from[1] = x; to++; from++;'])} }} }}"); return
        w, y = (f"{a} + {m * (n - 1)}", f"to -= {m};") if R.random() < .5 else (a, f"to += {m};"); f = R.choice(["*from", "*from++", "x", "*from + x"]); f2 = "" if "++" in f else f"from += {q};"
        body = R.sample([f"*to {R.choice(['=', '^=', '+='])} {f};", y, f2], 3) if R.random() < .5 else [f"*to {R.choice(['=', '^='])} {f};", y, f2]
        print(f"{p}{{ {t[a]} *to = {w}; {t[b]} *from = {b}; {R.choice(T)} x = {x}; for (int n = 0; n < {n - 1}; n++) {{ {' '.join(body)} }} {x} += to - {a}; }}"); return
    if R.random() < .06:  # structures of bytes
        a, b = [R.choice(["bs[zi]", "bt[zi]", "bu[zi].b", "(*zq)"]) for _ in "ab"]; n = R.randrange(N)
        print(f"{p}{{ int zi = {e(v, 1)} & 7; struct B *zq = &{R.choice(['bs', 'bt'])}[{e(v, 1)} & 7]; {R.choice(v)} += c1 + c2; " + R.choice([f"{a} = {b};", f"{a} = {b}; {b} = bt[{n % 8}];",
            f"struct B zt = {a}; zt.b[{n}] += {R.choice(v)}; {b} = zt;", f"for (int zn = 0; zn < {N}; zn++) {a}.b[zn] = {R.choice(['0', '1', 'zn', b + '.b[zn]'])};", f"{a} = (struct B){{0}};",
            f"u8 zt[{N}]; for (int zn = 0; zn < {N}; zn++) zt[zn] = {b}.b[zn] ^ zi; {a}.b[{n}] = zt[zi % {N}] + zt[{n}];"]) + f" {R.choice(v)} ^= {b}.b[{n}]; }}"); return
    if R.random() < .06:  # an index that is also the value, or is needed again afterwards
        a = R.choice(["((struct U *)(ab + i))->v", "((struct U *)(ab + i))->v", "ab[i]", "aw[i]", "al[i]", "st[i & 15].c"]); b = R.choice(["ab[i]", "aw[i]", "al[i]", "((struct U *)(ab + i))->v", "i"])
        print(f"{p}{{ {R.choice(['u32', 'u16', 's32', 'u8'])} i = {e(v, 1)} & 63; {R.choice([f'{a} = i;', f'{a} = {b};', f'i = {b} & 63; {a} = i;', f'{a} = i << 8 | (i & 255);', f'{a} += i;'])} {R.choice(v)} {R.choice(['=', '^='])} {R.choice(['i', b])}; }}"); return
    if c < 6 or d == 0: print(f"{p}{lv(v)} {R.choice(['=', '=', '+=', '-=', '^=', '|=', '&='])} {e(v, 2)};"); return
    if c < 8:
        print(f"{p}if ({e(v, 2)}) {{"); [s(v, d-1, ind+1, loops) for _ in range(R.randint(1, 3))]
        if R.random() < .4: print(f"{p}}} else {{"); s(v, d-1, ind+1, loops)
        print(p + "}"); return
    if loops >= 2: return
    i = f"i{loops}"; n = R.choice([1, 2, 5, 16, 32, 60])
    print(f"{p}for ({R.choice(['int', 'u16', 's16', 's32', 'u8'])} {i} = {R.choice([f'0; {i} < {n}; {i}++', f'{n}; {i} > 0; {i}--'])}) {{")
    if R.random() < .5:
        a = R.choice(["ab", "aw", "al"]); print(f"{p}  {a}[{i}] {R.choice(['=', '+='])} {R.choice([e(v, 1), a + f'[{i}+1]', f'{R.choice(K)}u'])};")
    [s(v + [i] if False else v, d-1, ind+1, loops+1) for _ in range(R.randint(1, 4))]; print(p + "}")
for f in range(9):
    ps = [R.choice(T + ["u8 *", "u16 *"]) for _ in range(R.randint(1, 6))]
    rt = R.choice(T); regs = R.random() < .4; attr = "__attribute__((regparm)) " if regs else ""  # stock GCC ignores this one
    print(f"{R.choice(['static ', ''])}__attribute__((noinline{R.choice(['', ',noclone', ',noipa'])})) {attr}{rt} h{f}(" + ", ".join(f"{t} a{i}" for i, t in enumerate(ps)) + ")\n{")
    v = [f"a{i}[{R.randrange(8)}]" if t.endswith(" *") else f"a{i}" for i, t in enumerate(ps)]
    for i in range(R.randint(0, 2)):
        print(f"  {R.choice(T)} v{i} = {e(v, 2)};"); v.append(f"v{i}")
    if R.random() < .3: print(f"  if ({e(v, 1)}) return {e(v, 2)};")
    for _ in range(R.randint(0, 3)): s(v, 1, 1, 1)
    PV[:] = [(f"a{i}", t) for i, t in enumerate(ps) if t.endswith(" *")]
    big = R.random() < .1
    if R.random() < .5 and (c := tail(v, rt, regs)):
        if big: print("  volatile u8 big[33000]; big[a0 ? 5 : 32999] = 1; __asm__ volatile (\"\" ::: \"d2\", \"d3\", \"d4\", \"a2\", \"a3\");")
        print(f"  if ({e(v, 1)}) return {c};")
        if (c2 := tail(v, rt, regs)): print(f"  return {c2};\n}}")
        else: print(f"  return {e(v, 3)};\n}}")
    else: print(f"  return {e(v, 3)};\n}}")
    if R.random() < .4: print(f"{attr}{rt} (*volatile ph{f})(" + ", ".join(ps) + f") = h{f};"); H.append((f"ph{f}", ps)); RT[f"ph{f}"] = (rt, regs)
    else: H.append((f"h{f}", ps)); RT[f"h{f}"] = (rt, regs)
fs = 6
for f in range(fs):
    L = [(f"v{i}", R.choice(T)) for i in range(R.randint(3, 7))]
    print(f"static {R.choice(['', '__attribute__((noinline)) '])}u32 f{f}(u32 p, u8 q, u16 r)\n{{")
    for i, (n, t) in enumerate(L): print(f"  {t} {n} = {R.choice(['p', 'q', 'r', R.choice(K)])};")
    v = [n for n, _ in L] + ["p", "q", "r"] + [n for n, _ in G]
    for _ in range(R.randint(5, 14)): s(v, 3, 1, 0)
    print("  return " + " + ".join(f"(u32){n} * {2*i+3}u" for i, n in enumerate(v)) + ";\n}")
print("static u32 sum(void) { u32 h = 0; for (int i = 0; i < 64; i++) h = (h << 5 | h >> 27) ^ ab[i] ^ aw[i] ^ al[i]; for (int i = 0; i < 16; i++) h = (h << 5 | h >> 27) + st[i].a + st[i].b + st[i].c + st[i].d + st[i].e + st[i].f; for (int i = 0; i < 8; i++) for (int k = 0; k < sizeof bs[0].b; k++) h = (h << 5 | h >> 27) + bs[i].b[k] + bt[i].b[k] * 3 + bu[i].b.b[k] * 5 + bu[i].x; return h; }")
for f in range(fs):
    print(f"u32 b_f{f}(void) {{ for (int i = 0; i < 64; i++) {{ ab[i] = i * 37 + 11; aw[i] = i * 1237; al[i] = i * 0x1234567; }} for (int i = 0; i < 16; i++) {{ st[i].a = i * 7; st[i].b = i * -911; st[i].c = 200 - i; st[i].d = i * 99991; st[i].e = -i; st[i].f = i; }} for (int i = 0; i < 8; i++) for (int k = 0; k < sizeof bs[0].b; k++) {{ bs[i].b[k] = i * 41 + k; bt[i].b[k] = i * 59 - k; bu[i].b.b[k] = i * 97 ^ k; bu[i].x = i; }}")
    for i, (n, t) in enumerate(G): print(f"  {n} = {i * 7919 + 77}u;")
    print(f"  u32 h = 0; for (int k = 0; k < 6; k++) h = h * 31 + f{f}(k * 0x1020304 + 9, k * 51, k * 13001); return h ^ sum(); }}")
