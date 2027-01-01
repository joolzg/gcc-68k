#!/usr/bin/env python3
"""Random programs with many float and double values that are kept over calls, for CPUs with an FPU. All values are small
enough to be exact, so there is no rounding and every CPU and level has to give the same. Usage: fuzzfpu.py <seed>"""
import random, sys
r = random.Random(int(sys.argv[1]))
FUNCS = 12
print('''typedef unsigned int uint; int printf(const char *, ...);
#define NO __attribute__((noipa))
float fin[32]; double din[32]; int iin[16]; volatile uint sink; struct pl { float x, y; double z; int n; } pl[4];
NO float call_f1(float a) { return a + 1; } NO float call_f2(float a, float b) { return a - b; } NO double call_d1(double a) { return a * 2; }
NO double call_d2(double a, float b) { return a + b; } NO float call_fi(int a) { return a & 255; } NO int ifd(double a) { return (int)a & 127; }
NO float call_fp(struct pl *p) { p->n++; return p->x + p->y; } NO void v0(void) { sink++; }
#define RF(x) ((float)((int)(x) & 1023))
#define RD(x) ((double)((int)(x) & 1023))
static uint mix(uint h, uint v) { return (h << 5 | h >> 27) ^ v; }
''')

def function(k):
    nf, nd, ni = r.choice([(6, 2, 2), (3, 5, 3), (9, 0, 3), (4, 4, 6), (12, 3, 2), (2, 0, 8), (5, 1, 9)])
    F, D, I = [f'f{i}' for i in range(nf)], [f'd{i}' for i in range(nd)], [f'i{i}' for i in range(ni)]
    def atom(deep=0):
        c = r.random()
        if c < .55: return r.choice(F)
        if c < .75 and D: return r.choice(D)
        if c < .83: return r.choice(['p->x', 'p->y', 'p->z'])
        if c < .9: return r.choice(['0.5f', '2.0f', '3.0f', '1.0', '7.0'])
        return f'(float){r.choice(I)}' if r.random() < .5 else r.choice(['fin', 'din']) + f'[{r.randrange(16)}]'
    def call():
        a, b = atom(), atom()
        return r.choice([f'call_f1({a})', f'call_f2({a}, {b})', f'call_d1({a})', f'call_d2({a}, {b})', f'call_fi({r.choice(I)})', 'call_fp(p)', f'(float)ifd({a})'])
    def expr():
        c = r.random()
        if c < .35: return f'{atom()} {r.choice("+-*")} {atom()}'
        if c < .65: return f'{atom()} * {atom()} {r.choice("+-")} {atom()}'
        if c < .9: return f'{call()} {r.choice("+-")} {atom()}'
        return f'-{atom()} + {atom()}'
    def stmt(d):
        c = r.random()
        if c < .5:
            if D and r.random() < .3: return f'{r.choice(D)} = RD({expr()});'
            return f'{r.choice(F)} = RF({expr()});'
        if c < .58: return f'{r.choice(F)} = {r.choice(F + D)};'        # a copy, in the same or another mode
        if c < .66: return f'{r.choice(["p->x", "p->y", "p->z"])} = RF({expr()});'
        if c < .74: return f'{r.choice(I)} = (int)({atom()}) + {r.choice(I)} & 0xffff;'
        if c < .78: return 'v0();'
        if c < .92 and d < 2:
            e = f' else {{ {stmt(d + 1)} {stmt(d + 1)} }}' if r.random() < .5 else ''
            return f'if ({atom()} {r.choice(["<", ">", "<=", "==", "!="])} {atom()}) {{ {stmt(d + 1)} {stmt(d + 1)} }}{e}'
        if d < 1: return f'for (int j{d} = 0; j{d} < {r.randint(2, 4)}; j{d}++) {{ {" ".join(stmt(d + 1) for _ in range(r.randint(3, 7)))} }}'
        return f'{r.choice(I)} += ifd({atom()});'
    out = [f'NO uint b_{k}(struct pl *p, int n, float a, double b) {{ uint h = n;']
    out.append('  float ' + ', '.join(f'{v} = ' + r.choice([f'fin[{i}]', f'fin[{i}] - a', 'a']) for i, v in enumerate(F)) + ';')
    if D: out.append('  double ' + ', '.join(f'{v} = ' + r.choice([f'din[{i}]', f'din[{i}] + b', 'b']) for i, v in enumerate(D)) + ';')
    out.append('  int ' + ', '.join(f'{v} = iin[{i}]' for i, v in enumerate(I)) + ';')
    out.append('  for (int k = 0; k < n; k++) {')
    out += ['    ' + stmt(0) for _ in range(r.randint(6, 16))] + ['  }']
    out += [f'  h = mix(h, (int){v});' for v in F + D + I]
    return '\n'.join(out) + '\n  return h; }'

for k in range(FUNCS): print(function(k))
print('''static void init(int s) { for (int i = 0; i < 32; i++) { fin[i] = (i * 37 + s) & 255; din[i] = (i * 53 + s * 3) & 511; }
  for (int i = 0; i < 16; i++) iin[i] = i * 11 + s; for (int i = 0; i < 4; i++) { pl[i].x = i + s; pl[i].y = i * 9; pl[i].z = 77 - i; pl[i].n = 0; } }
int main(void) { uint h;''')
for k in range(FUNCS): print(f'  h = 0; for (int s = 0; s < 4; s++) {{ init(s); h = mix(h, b_{k}(&pl[s], 3 + s, s + 5, s * 3)); h = mix(h, (int)(pl[s].x + pl[s].y + pl[s].z) + pl[s].n); }} printf("b_{k} %d\\n", (int)h);')
print('  return 0; }')
