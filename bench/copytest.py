# Functions that copy a value from memory to memory and test it, in all sizes and with all comparisons
print('''#include <stdint.h>
#define N __attribute__((noinline,noclone))
static uint32_t rnd;
static N uint32_t rn(void) { rnd = rnd * 69069 + 1; return rnd >> 8; }
static uint8_t mem[600] __attribute__((aligned(4)));
static N void fill(uint32_t s) { rnd = s; for (int i = 0; i < 600; i++) { mem[i] = rn(); if ((rn() & 15) == 0) mem[i] = 0; } for (int i = 592; i < 600; i++) mem[i] = 0; }
static N uint32_t sum(void) { uint32_t s = 1; for (int i = 0; i < 600; i++) s = ((s << 5) | (s >> 27)) ^ mem[i]; return s; }
#define AT(t, k) ((t *)(mem + (k) * sizeof(t)))
#define PLACE(p) ((uint8_t *)(p) - mem)''')
TYPES = {'b': 'int8_t', 'w': 'int16_t', 'l': 'int32_t'}
TESTS = {'ne': '!=', 'eq': '==', 'lt': '<', 'ge': '>=', 'gt': '>', 'le': '<='}
for t, y in TYPES.items():
    for c, op in TESTS.items():
        n = f'{t}_{c}'
        a, b = f'AT({y}, a)', f'AT({y}, b)'
        print(f'''static N int loop_{n}({y} *d, const {y} *s, {y} *e) {{ do {{ {y} v = *s++; *d++ = v; if (!(v {op} 0)) break; }} while (d < e); return d - e; }}
static N int plain_{n}({y} *d, const {y} *s) {{ if ((*d = *s) {op} 0) {{ d[3] = 7; return 5; }} return 9; }}
static N int offset_{n}({y} *d, const {y} *s) {{ if ((d[2] = s[5]) {op} 0) d[1] = 3; return 4; }}
static N {y} *to_{n}({y} *d, const {y} *s) {{ if ((*d++ = s[1]) {op} 0) return d; return d + 2; }}
static N const {y} *from_{n}({y} *d, const {y} *s) {{ if ((d[4] = *s++) {op} 0) return s; return s + 3; }}
static N {y} needed_{n}({y} *d, const {y} *s) {{ {y} k; if ((k = *d = *s) {op} 0) return k + 1; return 2; }}
uint32_t b_{n}(void)
{{
    uint32_t h = 0;
    for (int i = 0; i < 12; i++) {{
        fill(i * 77 + 3); int a = rn() % 20, b = rn() % 20; if (rn() & 1) *{b} = 0;
        h += loop_{n}({a}, {b}, AT({y}, 60)); h = h * 31 + plain_{n}({a}, {b}); h = h * 31 + offset_{n}({a}, {b});
        h = h * 31 + PLACE(to_{n}({a}, {b})); h = h * 31 + PLACE(from_{n}({a}, {b})); h = h * 31 + needed_{n}({a}, {b}); h = h * 31 + sum();
    }}
    return h;
}}''')
    print(f'''static N {y} *string_{t}({y} *d, const {y} *s) {{ while ((*d++ = *s++) != 0); return d; }}
static N void most_{t}({y} *d, const {y} *s, int n) {{ while (n-- && (*d++ = *s++) != 0); }}
static N void same_{t}({y} *d) {{ while ((*d = *d) != 0) d++; }}
uint32_t b_string_{t}(void)
{{
    uint32_t h = 0;
    for (int i = 0; i < 12; i++) {{
        fill(i * 99 + 5); int b = 30 + rn() % 40, a = rn() % 30; *AT({y}, 100) = 0;
        h = h * 31 + PLACE(string_{t}(AT({y}, a), AT({y}, b))); most_{t}(AT({y}, a + 2), AT({y}, b), rn() % 30); same_{t}(AT({y}, 3)); h = h * 31 + sum();
    }}
    return h;
}}''')
