"""floatchk.py soft|68881|68040|cf < output of float.c or longdouble.c: checks every result exactly.
soft and cf: every result is the nearest value. 68881: rounded to 64 bits first, as GCC computes there; 68040: the same or directly."""
import sys
from fractions import Fraction as Fr
from collections import Counter
sys.set_int_max_str_digits(0)
P = {'x': (15, 63, 16383, 64, -16383, 16383), 'd': (11, 52, 1023, 53, -1022, 1023), 'f': (8, 23, 127, 24, -126, 127)}
def val(h, t):
    n = int(h, 16); eb, mb, bias = P[t][:3]
    if t == 'x':
        s, e, m = n >> 95, n >> 80 & 0x7fff, n & (1 << 64) - 1
        if e == 0x7fff: return s, 'n' if m & (1 << 63) - 1 else 'i'
        return s, Fr(m) * Fr(2) ** (e - 16446)
    s, e, m = n >> eb + mb, n >> mb & (1 << eb) - 1, n & (1 << mb) - 1
    if e == (1 << eb) - 1: return s, 'n' if m else 'i'
    if e: m |= 1 << mb
    else: e = 1
    return s, Fr(m) * Fr(2) ** (e - bias - mb)
def rnd(v, t, far=False):
    if v == 0 or isinstance(v, str): return v
    p, emin, emax = P[t][3:]; e = v.numerator.bit_length() - v.denominator.bit_length()
    if Fr(2) ** e > v: e -= 1
    if Fr(2) ** (e + 1) <= v: e += 1
    u = Fr(2) ** ((e if far else max(e, emin)) - p + 1); q = v / u; k = q.numerator // q.denominator; r = q - k
    if r > Fr(1, 2) or r == Fr(1, 2) and k & 1: k += 1
    return 'i' if k * u >= Fr(2) ** (emax + 1) else k * u
mode = sys.argv[1]; bad = Counter(); ex = {}; n = 0
def good(v, t):
    a = rnd(v, t); b = rnd(rnd(v, 'x'), t)
    # the FPU registers have a larger exponent, so a tiny number is rounded in the register and once more in memory
    c = rnd(rnd(v, t, True), t) if mode in ('68040', 'cf') and t != 'x' else a
    return (b,) if mode == '68881' else (a, b, c) if mode == '68040' else (a, c)
def ck(name, got, exp, t, *what):
    ok = got[1] == 'n' if exp[1] == 'n' else got[0] == exp[0] and got[1] in good(exp[1], t)
    if not ok: bad[name] += 1; ex.setdefault(name, what)
def num(z): return (Fr(2) ** 40000 if z[1] == 'i' else z[1]) * (-1 if z[0] else 1)
def sg(v): return int(v < 0), abs(Fr(v))
def add(a, b):
    if 'n' in (a[1], b[1]): return 0, 'n'
    if a[1] == 'i': return (0, 'n') if b[1] == 'i' and a[0] != b[0] else a
    if b[1] == 'i': return b
    v = num(a) + num(b)
    return sg(v) if v else (a[0] if a[0] == b[0] else 0, Fr(0))
def mul(a, b):
    A, B, s = a[1], b[1], a[0] ^ b[0]
    if 'n' in (A, B): return 0, 'n'
    if 'i' in (A, B): return (0, 'n') if 0 in (A, B) else (s, 'i')
    return s, A * B
def div(a, b):
    A, B, s = a[1], b[1], a[0] ^ b[0]
    if 'n' in (A, B) or A == B and A in ('i', 0): return 0, 'n'
    return (s, 'i') if A == 'i' or B == 0 else (s, Fr(0)) if B == 'i' else (s, A / B)
def cmpr(a, b):
    if 'n' in (a[1], b[1]): return 0x48
    p, q = num(a), num(b); return (p < q) | (p <= q) << 1 | (p == q) << 2 | (p != q) << 3 | (p >= q) << 4 | (p > q) << 5
def eq(name, got, exp, *what):
    if int(got, 16) != exp: bad[name] += 1; ex.setdefault(name, (*what, got, hex(exp)))
def fix(t0, c, got, t):
    s, v = c; v = int(v) * (-1 if s else 1)
    for (name, lo, hi, bits), g in zip((('si', -2**31, 2**31, 32), ('us', 0, 2**32, 32), ('di', -2**63, 2**63, 64), ('ud', 0, 2**64, 64), ('hi', -2**15, 2**15, 16), ('qi', -128, 128, 8)), got):
        if lo <= v < hi: eq(f'{t} fix {name}', g, v & (1 << bits) - 1, t0)
signed = lambda u, b: u - (u >> b - 1 << b)
for l in sys.stdin:
    t = l.split()
    if not t or t[0] not in 'Adf':
        if t and t != ['rc', '0']: print('?', *t); bad['?'] += 1
        continue
    n += 1; k = 'x' if t[0] == 'A' else t[0]; V = lambda i, u=k: val(t[i], u); a, b = V(1), V(2); w = t[1:3]
    ck(k + ' add', V(3), add(a, b), k, *w, t[3]); ck(k + ' sub', V(4), add(a, (b[0] ^ 1, b[1])), k, *w, t[4]); ck(k + ' mul', V(5), mul(a, b), k, *w, t[5]); ck(k + ' div', V(6), div(a, b), k, *w, t[6]); ck(k + ' neg', V(7), (a[0] ^ 1, a[1]), k, t[1], t[7])
    if k == 'x':
        eq('x cmp', t[8], cmpr(a, b), *w); ck('x to d', V(9, 'd'), a, 'd', t[1], t[9]); ck('x to f', V(10, 'f'), a, 'f', t[1], t[10]); ck('d to x', V(12), V(11, 'd'), 'x', t[11], t[12]); ck('f to x', V(14), V(13, 'f'), 'x', t[13], t[14])
        u, q = int(t[15], 16), int(t[18], 16)
        for i, x in ((16, signed(u, 32)), (17, u), (19, signed(q, 64)), (20, q)): ck(f'x float{i}', V(i), sg(x), 'x', t[15], t[18], t[i])
        fix(t[21], V(21), t[22:26], 'x'); continue
    if a[1] != 'n': ck(k + ' abs', (V(8)[0] if a[1] else 0, V(8)[1]), (0, a[1]), k, t[1], t[8])
    for i, m in (9, 'cmp'), (10, 'branch'), (11, 'not'): eq(f'{k} {m}', t[i], cmpr(a, b), *w)
    eq(k + ' zero', t[12], cmpr(a, (0, Fr(0))), t[1]); u, q = int(t[13], 16), int(t[14], 16)
    for i, m, x in ((15, 'si', signed(u, 32)), (16, 'us', u), (17, 'di', signed(q, 64)), (18, 'ud', q), (19, 'hi', signed(u & 65535, 16)), (20, 'uh', u & 65535), (21, 'qi', signed(u & 255, 8))): ck(f'{k} float {m}', V(i), sg(x), k, t[13], t[14], t[i])
    fix(t[22], V(22), t[23:29], k); o = 'f' if k == 'd' else 'd'; ck(f'{k} to {o}', V(29, o), a, o, t[1], t[29])
print(n, 'lines:', dict(bad) or 'all right')
for k, v in ex.items(): print('  ', k, *v)
sys.exit(bool(bad) or not n)
