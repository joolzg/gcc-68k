/* What the library that the compiler chooses itself has to do right: 64 bit integers, and floating point results in the right register */
#define NO __attribute__((noipa))
typedef long long ll; typedef unsigned long long ull;
NO double fd(ll x) { return (double)x + 1; }
NO float ff(ull x) { return (float)x * 2; }
NO double fu(ull x) { return (double)x / 2; }
NO float fs(ll x) { return (float)x - 1; }
NO ll ld(double x) { return x; }
NO ull uf(float x) { return x; }
NO _Complex double cm(_Complex double a, _Complex double b) { return a * b; }
NO double pw(double x, int n) { return __builtin_powi(x, n); }
NO ll dv(ll a, ll b) { return a / b; }
NO ll md(ll a, ll b) { return a % b; }
NO ull ud(ull a, ull b) { return a / b; }
NO ll ml(ll a, ll b) { return a * b; }
NO int cz(ull a) { return __builtin_clzll(a) * 100 + __builtin_ctzll(a); }
NO int pc(ull a) { return __builtin_popcountll(a); }
int main(void) {
  int n = 0; _Complex double c = cm(3 + 2i, 1 - 4i);
#define IS(x) do { n++; if (!(x)) return n; } while (0)
  IS(fd(41) == 42); IS(ff(21) == 42); IS(fu(84) == 42); IS(fs(-41) == -42); IS(ld(-42.5) == -42); IS(uf(42.5f) == 42);
  IS(__real__ c == 11 && __imag__ c == -10); IS(pw(3, 5) == 243);
  IS(dv(-0x123456789abcdefll, 1000003) == -81985283260ll); IS(dv(-1000000000000ll, 7) == -142857142857ll); IS(md(-1000000000000ll, 7) == -1);
  IS(ud(0xfedcba9876543210ull, 0x100000001ull) == 0xfedcba97ull); IS(ud(0xfedcba9876543210ull, 3) == 0x54f43e32d21c10b0ull); IS(ml(0x123456789ll, -0x987654321ll) == (ll)0x28828bd331e7cc57ull);
  IS(cz(0x0000000100000000ull) == 3132); IS(pc(0xf0f0000000000001ull) == 9);
  return 0;
}
