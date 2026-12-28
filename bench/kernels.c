/* Small loops as they are used in ST programs. Every b_ function returns a checksum. */
#include <stdint.h>
#define NOINLINE __attribute__((noinline, noclone))

void *memset(void *s, int c, unsigned long n) { uint8_t *p = s; while (n--) *p++ = c; return s; }
void *memcpy(void *d, const void *s, unsigned long n) { uint8_t *p = d; const uint8_t *q = s; while (n--) *p++ = *q++; return d; }

uint16_t screen[16000];
uint32_t longs[256], longs2[256];
uint8_t bytes[1024];

static uint32_t sum16(const uint16_t *p, uint16_t n) { uint32_t s = 1; while (n--) s = (s << 5) - s + *p++; return s; }

static NOINLINE void init(void) { for (int i = 0; i < 1024; i++) bytes[i] = i * 37 + (i >> 3); for (int i = 0; i < 256; i++) longs[i] = i * 0x01234567u + 99; }

static NOINLINE void fill16(uint16_t *p, uint16_t n, uint16_t v) { while (n--) *p++ = v; }
uint32_t b_fill(void) { fill16(screen, 2000, 0x5aa5); fill16(screen, 0, 1); fill16(screen + 5, 1, 7); return sum16(screen, 64); }

static NOINLINE void copy32(uint32_t *d, const uint32_t *s, int n) { for (int i = 0; i < n; i++) d[i] = s[i]; }
uint32_t b_copy(void) { init(); for (int i = 0; i < 8; i++) copy32(longs2, longs, 256); return longs2[255] ^ longs2[0] ^ longs2[77]; }

/* 16 colours, the count is a constant */
static NOINLINE void invert(uint16_t *d) { for (int i = 0; i < 16; i++) d[i] ^= 0x777; }
uint32_t b_fixed(void) { fill16(screen, 16, 0x123); for (int i = 0; i < 51; i++) invert(screen); return sum16(screen, 16); }

/* Masked sprite, 16 pixels wide, 4 planes */
static NOINLINE void sprite(uint16_t *d, const uint16_t *s, uint16_t rows, uint16_t shift)
{
    while (rows--) {
        const uint32_t mask = ~((uint32_t)*s++ << (16 - shift));
        for (int i = 0; i < 4; i++) {
            const uint32_t v = (uint32_t)*s++ << (16 - shift);
            d[i] = (d[i] & (mask >> 16)) | (v >> 16);
            d[i + 4] = (d[i + 4] & mask) | v;
        }
        d += 80;
    }
}
uint32_t b_sprite(void) { init(); fill16(screen, 1600, 0x1111); for (int i = 0; i < 16; i++) sprite(screen + i, (uint16_t *)longs, 16, i); return sum16(screen, 1400); }

/* Little endian words at any address, the way 6502 data is read */
static NOINLINE uint16_t word(const uint8_t *p) { return p[0] | (p[1] << 8); }
uint32_t b_le16(void) { uint32_t s = 0; init(); for (uint16_t i = 0; i < 1000; i++) s += word(bytes + i); return s; }
static NOINLINE uint16_t be_word(const uint8_t *p) { return (p[0] << 8) | p[1]; }
uint32_t b_be16(void) { uint32_t s = 0; init(); for (uint16_t i = 0; i < 1000; i++) s += be_word(bytes + i); return s; }

static NOINLINE uint16_t row(uint16_t y, uint16_t w) { return y * w; }
static NOINLINE uint32_t area(uint16_t y, uint16_t w) { return (uint32_t)y * w; }
uint32_t b_mul16(void) { uint32_t s = 0; for (uint16_t i = 0; i < 500; i++) s += row(i, 160) + area(i, 40000); return s; }
static NOINLINE uint32_t mul(uint32_t a, uint32_t b) { return a * b; }
uint32_t b_mul32(void) { uint32_t s = 1; for (uint16_t i = 0; i < 500; i++) s = mul(s, 0x10dcd + i) + 141; return s; }
uint32_t b_rand(void) { uint32_t s = 1; for (uint16_t i = 0; i < 500; i++) s = s * 69069 + 141; return s; }

static NOINLINE uint32_t low(uint32_t a, uint32_t b) { return ((a + b) & 0xffff) + ((a ^ b) & 0x3f); }
uint32_t b_mask(void) { uint32_t s = 1; for (uint16_t i = 0; i < 500; i++) s += low(s, 0x12345 * (uint32_t)i); return s; }
static NOINLINE uint16_t nibble(uint16_t a) { return (a >> 12) + (uint16_t)(a << 11); }
uint32_t b_shift(void) { uint32_t s = 0; for (uint16_t i = 0; i < 500; i++) s += nibble(i * 131); return s; }
static NOINLINE void plot(uint16_t *r, int16_t x) { r[x >> 4] |= 0x8000 >> (x & 15); }
uint32_t b_plot(void) { fill16(screen, 40, 0); for (int16_t x = 0; x < 640; x += 3) plot(screen, x); return sum16(screen, 40); }
/* More than 65536 times, this is where a 16 bit counter goes wrong */
static NOINLINE uint32_t longloop(uint32_t n) { uint32_t s = 0; do { s = (s << 1) ^ (s >> 3) ^ n; } while (--n); return s; }
uint32_t b_long(void) { return longloop(70000) + longloop(65536) + longloop(65537) + longloop(1); }
static NOINLINE uint32_t find(const uint8_t *p, uint16_t n, uint8_t c) { for (uint16_t i = 0; i < n; i++) if (p[i] == c) return i; return n; }
uint32_t b_find(void) { init(); fill16(screen, 500, 0); return find((uint8_t *)screen, 1000, 7) + find(bytes, 1000, bytes[600]) * 65536; }

/* The real thing: make_sprite() of the Asteroids project, for made up shapes */
#ifdef SPRITES
typedef struct { const uint8_t *end; uint16_t row_size; const uint8_t *erase_end; uint16_t erase_row_size; } sprite_code_t;
const sprite_code_t sprite_code[3] = {{(uint8_t *)0x70000, 8, (uint8_t *)0x71000, 6}, {(uint8_t *)0x72000, 14, (uint8_t *)0x73000, 10}, {(uint8_t *)0x74000, 20, (uint8_t *)0x75000, 14}};
extern const void *make_sprite(const uint8_t *vectors, uint32_t address, int32_t scale, uint32_t shift);
static uint8_t vectors[0x2000];
uint32_t b_sprites_st(void)
{
    uint32_t s = 0; uint8_t *v = vectors + 0x1000; uint16_t r = 77;
    for (int shape = 0; shape < 4; shape++) { uint8_t *p = v + shape * 64;
        for (int i = 0; i < 12; i++) { uint16_t a, b; r = r * 25173u + 13849; a = 0x6000 | (r & 0x4ff); r = r * 25173u + 13849; b = 0x7000 | (r & 0x4ff);
            if (i & 1) { a ^= 0x400; b ^= 0x400; }
            *p++ = a; *p++ = a >> 8; *p++ = b; *p++ = b >> 8; }
        *p++ = 0; *p++ = 0xd0; }
    for (int shape = 0; shape < 4; shape++) for (uint16_t shift = 0; shift < 16; shift += 5) { const uint16_t *q = make_sprite(vectors, 0x1000 + shape * 64, 0, shift);
        s = s * 31 + (q[0] == 0x4000 ? 1 : sum16(q, 40)); }
    return s;
}
#endif
