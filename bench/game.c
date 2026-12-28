/* Typical game code. Every b_ function returns a checksum. */
#include <stdint.h>
#include <stdbool.h>
#define NOINLINE __attribute__((noinline, noclone))
extern uint16_t screen[16000];
extern uint8_t bytes[1024];
static uint32_t rnd = 1;
static NOINLINE uint16_t random16(void) { rnd = rnd * 69069 + 141; return rnd >> 16; }
static NOINLINE void clear(void) { uint32_t *p = (uint32_t *)screen; for (int i = 0; i < 8000; i++) *p++ = 0; }
static NOINLINE uint32_t check(void) { uint32_t s = 1; const uint32_t *p = (uint32_t *)screen; for (int i = 0; i < 8000; i++) s = (s << 1 | s >> 31) ^ *p++; return s; }
uint32_t b_clear(void) { clear(); return check(); }

static NOINLINE void line(int16_t x, int16_t y, int16_t x2, int16_t y2)
{
    int16_t dx = x2 - x, dy = y2 - y, step = 40; uint16_t bit = 0x8000 >> (x & 15); uint16_t *p = screen + y * 40 + (x >> 4);
    if (dy < 0) { dy = -dy; step = -40; }
    int16_t error = dx >> 1;
    if (dx >= dy) for (int16_t i = dx; i >= 0; i--) { *p |= bit; bit >>= 1; if (!bit) { bit = 0x8000; p++; } error -= dy; if (error < 0) { error += dx; p += step; } }
    else { error = dy >> 1; for (int16_t i = dy; i >= 0; i--) { *p |= bit; p += step; error -= dx; if (error < 0) { error += dy; bit >>= 1; if (!bit) { bit = 0x8000; p++; } } } }
}
uint32_t b_line(void) { rnd = 5; clear(); for (int i = 0; i < 40; i++) { int16_t x = random16() % 300, y = random16() % 390; int16_t x2 = random16() % 620; line(x, y, x2 > x ? x2 : x, random16() % 390); } return check(); }

static NOINLINE void text(uint8_t *to, const char *s, const uint8_t *font)
{
    for (; *s; s++, to++) { const uint8_t *c = &font[(*s & 63) * 8]; uint8_t *q = to; for (int i = 0; i < 8; i++) { *q = c[i]; q += 80; } }
}
uint32_t b_text(void) { clear(); for (int i = 0; i < 20; i++) text((uint8_t *)screen + i * 640, "HELLO ATARI ST, SCORE 0123456789", bytes); return check(); }

typedef struct { int16_t x, y, dx, dy; uint8_t type, state; uint16_t timer; } object_t;
static object_t objects[32];
static NOINLINE void setup(void) { rnd = 9; for (int i = 0; i < 32; i++) { object_t *o = &objects[i]; o->x = random16() & 1023; o->y = random16() & 511; o->dx = (random16() & 15) - 8; o->dy = (random16() & 7) - 4; o->type = random16() & 3; o->state = random16() & 1; o->timer = i; } }
static NOINLINE void move_all(void)
{
    for (int i = 0; i < 32; i++) {
        if (!objects[i].state) continue;
        objects[i].x += objects[i].dx; objects[i].y += objects[i].dy;
        if (objects[i].x < 0) objects[i].x += 1024; else if (objects[i].x >= 1024) objects[i].x -= 1024;
        if (objects[i].y < 0 || objects[i].y > 511) objects[i].dy = -objects[i].dy;
        if (objects[i].timer && --objects[i].timer == 0) objects[i].type = 0;
    }
}
static NOINLINE int hits(int16_t x, int16_t y, int16_t size)
{
    int n = 0; for (int i = 0; i < 32; i++) { const object_t *o = &objects[i]; int16_t dx = o->x - x, dy = o->y - y; if (dx < 0) dx = -dx; if (dy < 0) dy = -dy; if (o->state && dx < size && dy < size) n++; } return n;
}
uint32_t b_objects(void) { uint32_t s = 0; setup(); for (int i = 0; i < 40; i++) move_all(); for (int i = 0; i < 32; i++) s = s * 31 + objects[i].x + objects[i].y * 3 + objects[i].type; return s; }
uint32_t b_hits(void) { uint32_t s = 0; setup(); for (int i = 0; i < 40; i++) s = s * 3 + hits(i * 20, i * 10, 150); return s; }

static NOINLINE void digits(uint8_t *to, uint32_t n) { for (int i = 7; i >= 0; i--) { to[i] = '0' + n % 10; n /= 10; } }
static NOINLINE void digits16(uint8_t *to, uint16_t n) { for (int i = 4; i >= 0; i--) { to[i] = '0' + n % 10; n /= 10; } }
uint32_t b_digits32(void) { uint8_t t[8]; uint32_t s = 0; for (uint32_t i = 0; i < 30; i++) { digits(t, i * 123457); for (int j = 0; j < 8; j++) s = s * 7 + t[j]; } return s; }
uint32_t b_digits16(void) { uint8_t t[8]; uint32_t s = 0; for (uint16_t i = 0; i < 30; i++) { digits16(t, i * 2099); for (int j = 0; j < 5; j++) s = s * 7 + t[j]; } return s; }

/* A small byte code machine, like the emulators of arcade boards */
static NOINLINE uint32_t machine(const uint8_t *code, uint16_t steps)
{
    static uint8_t ram[256]; uint8_t a = 0, x = 0; uint8_t pc = 0; bool z = false, c = false; uint32_t s = 0; for (int i = 0; i < 256; i++) ram[i] = i;
    while (steps--) {
        uint8_t op = code[pc++]; uint8_t arg = code[pc++];
        switch (op & 7) {
        case 0: a = arg; z = a == 0; break;
        case 1: a = ram[(uint8_t)(arg + x)]; z = a == 0; break;
        case 2: ram[arg] = a; break;
        case 3: { uint16_t r = a + arg + c; c = r > 255; a = r; z = a == 0; break; }
        case 4: x++; z = x == 0; break;
        case 5: if (!z) pc += arg & 15; break;
        case 6: { uint16_t v = ram[arg] | ram[(uint8_t)(arg + 1)] << 8; v += x; ram[arg] = v; ram[(uint8_t)(arg + 1)] = v >> 8; break; }
        case 7: c = a & 0x80; a = a << 1 | (arg & 1); z = a == 0; break;
        }
    }
    for (int i = 0; i < 256; i++) s = s * 3 + ram[i]; return s + a + x * 256;
}
uint32_t b_machine(void) { rnd = 3; for (int i = 0; i < 256; i++) bytes[i] = random16() >> 8; return machine(bytes, 2000); }

/* Fixed point 8.8 rotation with a table */
static NOINLINE void rotate(const int16_t *in, int16_t *out, int16_t n, int16_t s, int16_t c) { while (n-- > 0) { int16_t x = *in++, y = *in++; *out++ = ((int32_t)x * c - (int32_t)y * s) >> 8; *out++ = ((int32_t)x * s + (int32_t)y * c) >> 8; } }
uint32_t b_rotate(void) { rnd = 7; for (int i = 0; i < 200; i++) screen[i] = random16() & 255; for (int i = 0; i < 5; i++) rotate((int16_t *)screen, (int16_t *)screen + 400, 100, 100 + i, 200 - i); uint32_t s = 0; for (int i = 400; i < 600; i++) s = s * 5 + screen[i]; return s; }
/* Tile map with a pointer table and 32 byte tiles */
static NOINLINE void tiles(uint16_t *to, const uint8_t *map, const uint16_t *set) { for (int y = 0; y < 8; y++) for (int x = 0; x < 20; x++) { const uint16_t *t = set + map[y * 20 + x] % 16 * 16; uint16_t *d = to + y * 16 * 40 + x; for (int i = 0; i < 16; i++) d[i * 40] = t[i]; } }
uint32_t b_tiles(void) { rnd = 11; for (int i = 0; i < 1024; i++) bytes[i] = random16(); clear(); tiles(screen, bytes, (uint16_t *)(bytes + 256)); return check(); }
