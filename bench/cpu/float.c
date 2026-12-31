/* float and double: prints operands and results of random calculations, floatchk.py checks them exactly */
int printf(const char *, ...);
typedef union { double d; unsigned w[2]; } D; typedef union { float f; unsigned w; } F; typedef unsigned long long ull;
#define NO __attribute__((noipa))
static unsigned s = 54321; static unsigned rn(void) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
static D mkd(void) { D r; unsigned k = rn() % 12; int e = 1023 + (int)(rn() % 60) - 30; unsigned hi = rn() & 0xfffff; r.w[1] = rn();
  switch (rn() % 8) { case 0: r.w[1] = 0; break; case 1: hi = r.w[1] = 0; break; case 2: hi = 0xfffff; r.w[1] = ~0u; break; case 3: r.w[1] &= 0xe0000000; break; case 4: hi = 0; r.w[1] &= 1; break; case 5: r.w[1] = (r.w[1] & 0xe0000000) | 0x10000000; break; }
  if (k == 0) e = rn() & 0x7ff; if (k == 1) e = rn() % 60; if (k == 2) e = 2046 - rn() % 50; if (k == 3) e = 1023 - 126 - (int)(rn() % 30) + 3; if (k == 4) e = 1023 + 127 - (int)(rn() % 4) + 1; if (k == 5) e = 0;
  if (k == 6) { unsigned q = rn() % 3; if (q == 0) e = hi = r.w[1] = 0; if (q == 1) { e = 2047; hi = r.w[1] = 0; } if (q == 2) { e = 2047; hi |= 0x80000; } }
  r.w[0] = (rn() & 0x80000000u) | e << 20 | hi; return r; }
static F mkf(void) { F r; unsigned k = rn() % 12, m = rn() & 0x7fffff; int e = 127 + (int)(rn() % 40) - 20;
  switch (rn() % 6) { case 0: m = 0; break; case 1: m = 0x7fffff; break; case 2: m &= 0x7ff000; break; case 3: m = rn() & 1; break; }
  if (k == 0) e = rn() & 0xff; if (k == 1) e = rn() % 30; if (k == 2) e = 254 - rn() % 30; if (k == 5) e = 0; if (k == 6) { unsigned q = rn() % 3; if (q == 0) e = m = 0; if (q == 1) { e = 255; m = 0; } if (q == 2) { e = 255; m |= 0x400000; } }
  r.w = (rn() & 0x80000000u) | e << 23 | m; return r; }
#define OPS(T, n) NO T n##add(T a, T b) { return a + b; } NO T n##sub(T a, T b) { return a - b; } NO T n##mul(T a, T b) { return a * b; } NO T n##div(T a, T b) { return a / b; } \
  NO T n##neg(T a) { return -a; } NO T n##abs(T a) { return a < 0 ? -a : a; } \
  NO int n##cmp(T a, T b) { return (a < b) | (a <= b) << 1 | (a == b) << 2 | (a != b) << 3 | (a >= b) << 4 | (a > b) << 5 | __builtin_isunordered(a, b) << 6; } \
  NO int n##br(T a, T b) { int r = 0; if (a < b) r |= 1; if (a <= b) r |= 2; if (a == b) r |= 4; if (a != b) r |= 8; if (a >= b) r |= 16; if (a > b) r |= 32; if (__builtin_isunordered(a, b)) r |= 64; return r; } \
  NO int n##nb(T a, T b) { int r = 0; if (!(a < b)) r |= 1; if (!(a <= b)) r |= 2; if (!(a == b)) r |= 4; if (!(a != b)) r |= 8; if (!(a >= b)) r |= 16; if (!(a > b)) r |= 32; if (!__builtin_isunordered(a, b)) r |= 64; return r; } \
  NO int n##zr(T a) { int r = 0; if (a < 0) r |= 1; if (a <= 0) r |= 2; if (a == 0) r |= 4; if (a != 0) r |= 8; if (a >= 0) r |= 16; if (a > 0) r |= 32; if (a != a) r |= 64; return r; } \
  NO T n##si(int a) { return a; } NO T n##us(unsigned a) { return a; } NO T n##di(long long a) { return a; } NO T n##ud(ull a) { return a; } NO T n##hi(short a) { return a; } NO T n##uh(unsigned short a) { return a; } NO T n##qi(signed char a) { return a; } \
  NO int n##fsi(T a) { return a; } NO unsigned n##fus(T a) { return a; } NO long long n##fdi(T a) { return a; } NO ull n##fud(T a) { return a; } NO short n##fhi(T a) { return a; } NO signed char n##fqi(T a) { return a; }
OPS(double, d) OPS(float, f)
NO float d2f(double a) { return a; } NO double f2d(float a) { return a; }
static void pd(double d) { D x; x.d = d; printf(" %08x%08x", x.w[0], x.w[1]); } static void pf(float f) { F x; x.f = f; printf(" %08x", x.w); }
#define TEST(n, p, mk, un) { un a = mk(), b = mk(), c; unsigned r = rn(), u; long long l = ((long long)(int)rn() << 32 | rn()) >> (rn() & 63); u = r >> (r & 31); \
  if (rn() % 5 == 0) { b = a; ((unsigned *)&b)[sizeof b / 4 - 1] ^= rn() & 1; if (a.n != a.n) b = a; } if (rn() % 9 == 0) { b = a; *(unsigned *)&b ^= 0x80000000; } \
  printf(#n); p(a.n); p(b.n); p(n##add(a.n, b.n)); p(n##sub(a.n, b.n)); p(n##mul(a.n, b.n)); p(n##div(a.n, b.n)); p(n##neg(a.n)); p(n##abs(a.n)); \
  printf(" %x %x %x %x", n##cmp(a.n, b.n), n##br(a.n, b.n), n##nb(a.n, b.n) ^ 127, n##zr(a.n)); \
  printf(" %08x %08x%08x", u, (unsigned)(l >> 32), (unsigned)l); p(n##si(u)); p(n##us(u)); p(n##di(l)); p(n##ud(l)); p(n##hi(u)); p(n##uh(u)); p(n##qi(u)); \
  c = mk(); if (!(c.n < 1e30 && c.n > -1e30)) c.n = 1; while (c.n >= 1.8446744e19 || c.n <= -9e18) c.n = c.n * (un){ .n = 0.0625 }.n; p(c.n); l = n##fdi(c.n); printf(" %08x %08x %08x%08x", n##fsi(c.n), n##fus(c.n), (unsigned)(l >> 32), (unsigned)l); \
  l = n##fud(c.n); printf(" %08x%08x %x %x", (unsigned)(l >> 32), (unsigned)l, n##fhi(c.n) & 0xffff, n##fqi(c.n) & 0xff);
int main(void) { int i; for (i = 0; i < COUNT; i++) { TEST(d, pd, mkd, D) pf(d2f(a.d)); printf("\n"); } TEST(f, pf, mkf, F) pd(f2d(a.f)); printf("\n"); } } return 0; }
