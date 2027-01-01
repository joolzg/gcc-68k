/* Bugs of the m68k part of GCC, for every CPU. main returns the number of the first wrong case */
#define NO __attribute__((noipa))
typedef unsigned long long ull; typedef long long ll;
/* PR 127841: subtract from memory with a source in memory */
NO void subhi(ull *p, ull *q) { *p -= *q << 32; }
NO void addhi(ull *p, ull *q) { *p += *q << 32; }
NO ull many(ull a, ull b, ull c, ull d, ull e, ull f) { a -= b << 32; b -= c << 32; c -= d << 32; d -= e << 32; e -= f << 32; f -= a << 32; return a ^ b * 3 ^ c * 5 ^ d * 7 ^ e * 9 ^ f * 11; }
/* PR 130073: compare with zero */
struct s { int code; ll val; };
NO int classify(struct s *p) { if (p->val > 0 && p->val <= 8) return 1; if (p->val < 0 && p->val >= -8) return 2; return 0; }
NO int le0(ll a, ll *q) { int r = a <= 0; *q = a; return r; }
NO int gt0(ll a, ll *q) { int r = 0; if (a > 0) r = 3; *q = a; return r; }
/* the address of a store must outlive the scratch register */
NO void shi(ll *p, short *q) { *p = (ll)*q << 32; }
NO ll *shipre(ll *p, short *q) { *--p = (ll)*q << 32; return p; }
NO void hi32(ll *p, int i, ll *q) { p[i] = *q >> 32; }
NO ll rnd63(ll *p, int i) { ull x = p[i]; return x + (x >> 63); }
NO void d2i(int *p, int i, double d) { p[i] = d; }
NO void d2s(short *p, int i, double d) { p[i] = d; }
NO void d2c(signed char *p, int i, double d) { p[i] = d; }
NO ull umul(unsigned a, unsigned b) { return (ull)a * b; }
NO ll smul(int a, int b) { return (ll)a * b; }
NO unsigned div10(unsigned a) { return a / 10; }
NO int div7(int a) { return a / 7; }
NO double pi(void) { return 3.14159265358979323846; }
NO double x8(double a) { return a * 8.0; }
NO int isless(double a, double b) { return a < b; }
/* infinity and a NaN with the same high half */
typedef union { ull u; double d; } du;
NO int unordered(double a, double b) { return (a < b) | (a > b) << 1 | (a == b) << 2 | !(a != b) << 3; }
/* PR 126121: bit numbers */
NO void setb(unsigned char *p, int n) { *p |= 1 << (n & 7); }
NO void clrb(unsigned char *p, int n) { *p &= ~(1 << (n & 7)); }
NO void setbn(unsigned char *p, int n) { *p |= 1 << n; }
NO void clrbn(unsigned char *p, int n) { *p &= ~(1 << n); }
/* the same with numbers that are known to be small, or almost */
NO void setlt8(unsigned char *p, unsigned n) { if (n < 8) *p |= 1 << n; }
NO void setlt9(unsigned char *p, unsigned n) { if (n < 9) *p |= 1 << n; }
NO void clrlt8(volatile unsigned char *p, unsigned char n) { if (n < 8) *p &= ~(1 << n); }
NO void clrlt9(volatile unsigned char *p, unsigned char n) { if (n < 9) *p &= ~(1 << n); }
NO void setneg(unsigned char *p, int n) { if (n < 8) *p |= n >= 0 ? 1 << n : 0; }
NO void setall(unsigned char *p, unsigned char *q) { int i; for (i = 0; i < 8; i++) if (q[i]) *p |= 1 << i; }
NO void setb7(unsigned char *p, int n) { *p |= 0x80 >> (n & 7); }
/* PR 129298: the address of a variable is not a constant for __builtin_constant_p, so this path must stay */
static struct { ll a[2]; } __attribute__((aligned(32))) aligned;
static inline __attribute__((always_inline)) int known(void *base, unsigned size) { __UINTPTR_TYPE__ p = (__UINTPTR_TYPE__)base + 8;
  if (__builtin_constant_p(p) && (p & 7) == 0) return 1; else if (__builtin_constant_p(size)) return 2; else return 3; }
static inline __attribute__((always_inline)) int known2(void *base) { if (__builtin_constant_p(base)) return 1; return 2; }
NO int isknown(void) { return known(&aligned, sizeof aligned); }
NO int isknown2(void) { return known2(&aligned); }
#if defined __HAVE_68881__ || defined __mcffpu__
/* PR 123213: a handler that computes must not change the condition codes of the FPU */
#ifdef __mcoldfire__
#define CTRL "fmove.l"
#define FTST "ftst.d"
#else
#define CTRL "fmovem.l"
#define FTST "ftst.x"
#endif
extern volatile double va, vb, vc; volatile double va = 3, vb = 5, vc;
NO __attribute__((interrupt_handler)) void handler(void) { vc = va * vb - 100; if (vc < 0) va += 1; }
NO __attribute__((interrupt_handler, optimize("no-omit-frame-pointer"))) void handler2(void) { volatile int x[9]; x[3] = vb; vc = va * x[3] - 100; if (vc < 0) va += 1; }
NO static int irq(void (*h)(void)) {
  unsigned base, before, after; double keep = 7.5; void (**v)(void);
  extern unsigned vectors[]; v = (void (**)(void))vectors; v[32] = h; (void)base;
  __asm__ volatile("" FTST " %2\n\t" CTRL " %%fpsr,%0\n\ttrap #0\n\t" CTRL " %%fpsr,%1" : "=d"(before), "=d"(after) : "f"(keep) : "memory");
  __asm__ volatile("" : : "f"(keep));
  return before == after && keep == 7.5 && (after & 0x0c000000) == 0; }
#endif
/* PR 128637, 128638, 128645: a load on a path that does not run has another type than the memory */
typedef int __attribute__((may_alias)) any32; typedef short __attribute__((may_alias)) any16; struct two { short a, b; }; int never; float fsink;
__attribute__((noipa)) long part(unsigned char *b, unsigned char *w, long z) { __builtin_memset(b, 0, 4); *(long *)w = z; b[2] = 1; if (never) fsink = *(float *)b; return *(long *)b; }
__attribute__((noipa)) int mixed(char *p, char *w, int c1, int c4) { int s = 0; if (c4) { s = *(any16 *)p; *(any32 *)p = 0; s = s * 3 + *(short *)p; } *(float *)w = 25; if (c1) { s = s * 3 + ((struct two *)p)->a; s = s * 3 + *(long *)p; } return s * 3 + *(any16 *)p; }
__attribute__((noipa)) long spec(char *b, int o, int m, int k) { *(long *)b = 1; if (m) *(float *)(b + o) = 5; else *(long *)b = 2; if (k) return *(float *)b; return *(long *)b; }
__attribute__((noipa)) int conv(char *p, char *q, int c0, int c1, int c2) { int s = 0; union { float f; int i; } u;
  if (c1) { u.f = *(float *)p; s = u.i; *(any32 *)q = 14; } *(int *)q = 59;
  if (c1) { if (c0) { s += ((struct two *)p)->a; *(unsigned char *)(q + 3) = 15; u.f = *(float *)p; s = s * 3 + u.i; } if (c2) { u.f = *(float *)p; s = s * 3 + u.i; *(short *)p = 87; } s = s * 3 + *(int *)p; } return s; }
/* Moving loads and stores out of loops: PR 127858, 128461, and a store that may alias everything after one that does not */
struct lnode { struct lnode *prev, *next; }; struct owner { int id; struct lnode list; };
__attribute__((noipa)) int stale(struct owner *o, struct lnode *l, struct lnode *v, int n) { struct lnode **field = &o->list.prev; int s = 0, i; for (i = 0; i < n; i++) { struct lnode *b = o->list.prev; l->prev = &v[i]; if (b == *field) s++; } return s; }
struct __attribute__((scalar_storage_order("little-endian"))) lit { short a; }; struct lit lits[2]; int one = 1;
__attribute__((noipa)) int order(void) { int i, x = 0; lits[1].a = 2; for (i = 0; i < one; i++) { x = lits[1].a; (&lits[0])[1].a = 0; } return x; }
__attribute__((noipa)) int loopany(char *p, int n) { int i, s = 0; for (i = 0; i < n; i++) { s = s * 3 + ((struct two *)p)->a; *(any16 *)p = 45; s = s * 3 + *(int *)p; } return s; }
/* A loop over a constant string (PR 127966), bit-fields set in parts (PR 128322), and a string that is overwritten with a shorter one (PR 129326) */
__attribute__((noipa)) int over(void) { int i = 0; while (((unsigned char *)"\x80\x80")[i] == 128) i++; return i; }
union parts { unsigned char b[8]; struct { ull lo : 32, y : 19, rest : 13; } a; struct { ull x0 : 4, x1 : 8, x2 : 31, x3 : 3, x4 : 4, x5 : 14; } bf; };
__attribute__((noipa)) unsigned parts(union parts *p, unsigned v) { p->b[6] = 209; p->a.y = v; p->b[5] = 39; return p->bf.x4; }
__attribute__((noipa)) void halfzero(char *s) { int i; for (i = 0; i < 32; i++) s[i] = i < 8 ? 'B' : 0; }
__attribute__((noipa)) int shorter(char *s, char *d) { halfzero(s); __builtin_memcpy(s, "AAAAAAAA", 8); __builtin_strcpy(d, "0123456789abcdefghijklmnopqrstuvwxyzABCD"); if (__builtin_strlen(d) != 40) return 1; __builtin_memcpy(d, s, 24); return __builtin_strlen(d); }
#if defined __HAVE_68881__ || defined __mcffpu__
/* A float in fp0 or fp1 that is kept over a call was read back from a part of its 12 bytes (patch 33) */
NO float fromint(int a) { return a & 255; } NO int toint(double a) { return (int)a & 127; }
#define RF(x) ((float)((int)(x) & 1023))
NO int overcall(float *in, int n, float a, double b) {
  float f0 = a, f2 = in[2] - a, f3 = in[3], f4 = a, f6 = in[6], f7 = in[7], f8 = a, f10 = in[10]; double d0 = in[0] + b, d1 = b; int i0 = 3, i1 = 14, j;
  while (n--) for (j = 0; j < 4; j++) { i0 = ((int)d0 + i1) & 0xffff; f3 = d1; f7 = RF(fromint(i1) - d1); f2 = RF(f6 * in[1] - f8); f2 = RF(f8 + f4); i1 += toint(f10); }
  return (int)f7; }
#endif
int main(void) {
  static ull v[4]; ull a, b; ll l, m[3], *lp; short h; int i, w[4]; short sh[4]; signed char c[4]; unsigned char u;
  a = 0x500000007ull; b = 0x1200000003ull; subhi(&a, &b); if (a != 0x200000007ull) return 1; addhi(&a, &b); if (a != 0x500000007ull) return 2;
  if (many(1, 2, 3, 4, 5, 6) != ((1 - (2ull << 32)) ^ (2 - (3ull << 32)) * 3 ^ (3 - (4ull << 32)) * 5 ^ (4 - (5ull << 32)) * 7 ^ (5 - (6ull << 32)) * 9 ^ (6 - ((1 - (2ull << 32)) << 32)) * 11)) return 3;
  { static const ll t[] = { -32, -8, -1, 0, 1, 8, 9, 32, -0x100000000ll, 0x100000004ll }; static const char e[] = { 0, 2, 2, 0, 1, 1, 0, 0, 0, 0 };
    for (i = 0; i < 10; i++) { struct s x = { 0, t[i] }; if (classify(&x) != e[i]) return 4; if (le0(t[i], &l) != (t[i] < 1) || l != t[i]) return 5; if (gt0(t[i], &l) != (t[i] >= 1) * 3 || l != t[i]) return 6; } }
  h = -5; shi(&l, &h); if (l != -5ll * 0x100000000ll) return 7;
  m[0] = m[1] = m[2] = 0x1111222233334444ll; lp = shipre(m + 2, (short *)&m[1] + 3); if (lp != m + 1 || m[1] != 0x444400000000ll || m[0] != 0x1111222233334444ll) return 8;
  l = -0x7edcba9876543210ll; hi32(m, 2, &l); if (m[2] != -0x7edcba99ll) return 9;
  m[1] = -7; m[0] = 7; if (rnd63(m, 1) != -6 || rnd63(m, 0) != 7) return 10;
  d2i(w, 2, -123456.75); d2s(sh, 3, 1234.99); d2c(c, 1, -100.5); if (w[2] != -123456 || sh[3] != 1234 || c[1] != -100) return 11;
  if (umul(0xfffffffb, 0xfffffff7) != 0xfffffff20000002dull || smul(-5, 0x7fffffff) != -10737418235ll) return 12;
  if (div10(4294967295u) != 429496729 || div7(-1000000001) != -142857143) return 13;
  if (pi() != 3.14159265358979323846 || x8(1.25) != 10.0 || !isless(1, 2) || isless(2, 1)) return 14;
  for (i = 0; i < 40; i++) { u = 0x24; setb(&u, i); if (u != (0x24 | 1 << i % 8)) return 15; clrb(&u, i); if (u != (0x24 & ~(1 << i % 8))) return 16; u = 1; setb7(&u, i); if (u != (1 | 128 >> i % 8)) return 17; }
  for (i = 0; i < 31; i++) { u = 0x24; setbn(&u, i); if (u != (unsigned char)(0x24 | 1 << i)) return 20; clrbn(&u, i); if (u != (unsigned char)((0x24 | 1 << i) & ~(1 << i))) return 21; }
  { static const du t[] = { { 0x7ff0000000000000ull }, { 0x7ff0000000000001ull }, { 0xfff0000000000000ull }, { 0xfff0000000000001ull } }; for (i = 0; i < 4; i++) if (unordered(t[i].d, t[i ^ 1].d) || unordered(1.0, t[i | 1].d)) return 24; }
  for (i = 0; i < 12; i++) { u = 0x24; setlt8(&u, i); if (u != (i < 8 ? 0x24 | 1 << i : 0x24)) return 25; setlt9(&u, i); if (u != (i < 8 ? 0x24 | 1 << i : 0x24)) return 26;
    u = 0xf5; clrlt8(&u, i); if (u != (i < 8 ? 0xf5 & ~(1 << i) : 0xf5)) return 27; u = 0xf5; clrlt9(&u, i); if (u != (i < 8 ? 0xf5 & ~(1 << i) : 0xf5)) return 28; u = 0x24; setneg(&u, i - 4); if (u != (i >= 4 ? 0x24 | 1 << (i - 4) : 0x24)) return 29; }
  { unsigned char q[8] = { 1, 0, 0, 7, 0, 9, 0, 1 }; u = 2; setall(&u, q); if (u != 0xab) return 30; }
  i = isknown(); if (i < 1 || i > 3) return 22; i = isknown2(); if (i < 1 || i > 2) return 23;
  { static ll x; char *p = (char *)&x; if (part((void *)p, (void *)p, 0x50007) != 0x50107) return 31; x = 0; if (mixed(p, p, 0, 1) != 0x41c8) return 32;
    if (spec(p, 0, 1, 1) != 5) return 33; *(any32 *)p = 5; if (conv(p, p, 0, 1, 0) != 5 * 3 + 59) return 34; }
  { static struct owner o; static struct lnode nv[4]; static int x; if (stale(&o, &o.list, nv, 4)) return 35; if (order() != 2) return 36;
    x = 0; if (loopany((char *)&x, 2) != (45 * 65536 * 3 + 45) * 3 + 45 * 65536) return 37; }
  { static union parts x; static char s[32], d[41]; if (over() != 2) return 38; if (parts(&x, 0x30000) != 12) return 39; if (shorter(s, d) != 8) return 40; }
#if defined __HAVE_68881__ || defined __mcffpu__
  { static float in[16]; int i; for (i = 0; i < 16; i++) in[i] = i * 37 & 255; i = overcall(in, 3, 5, 6); if (i != 238) return 41; }
  if (!irq(handler) || vc != -85 || va != 4) return 18; if (!irq(handler2) || vc != -80 || va != 5) return 19;
#endif
  (void)v; return 0; }
