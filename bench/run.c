/* Runs the b_ functions on a 68000 and counts the cycles. Usage: run <program.bin> <name>=<address>... */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "m68k.h"
static unsigned char mem[0x80000];
static const char *name = "?";
#define DONE 0x7ff00
#define EXIT 0x7ff10
static void odd(const char *what, unsigned a) { printf("%s ADDRESS_ERROR %s at %x, pc %x\n", name, what, a, m68k_get_reg(NULL, M68K_REG_PPC)); exit(2); }
static unsigned char *at(unsigned a, unsigned n) { a &= 0xffffff; if (a + n > sizeof mem) { printf("%s BUS_ERROR %x pc %x\n", name, a, m68k_get_reg(NULL, M68K_REG_PPC)); exit(2); } return mem + a; }
unsigned m68k_read_memory_8(unsigned a) { return *at(a, 1); }
unsigned m68k_read_memory_16(unsigned a) { if (a & 1) odd("read", a); unsigned char *p = at(a, 2); return p[0] << 8 | p[1]; }
unsigned m68k_read_memory_32(unsigned a) { return m68k_read_memory_16(a) << 16 | m68k_read_memory_16(a + 2); }
void m68k_write_memory_8(unsigned a, unsigned v) { *at(a, 1) = v; }
void m68k_write_memory_16(unsigned a, unsigned v) { if (a & 1) odd("write", a); unsigned char *p = at(a, 2); p[0] = v >> 8; p[1] = v; }
void m68k_write_memory_32(unsigned a, unsigned v) { m68k_write_memory_16(a, v >> 16); m68k_write_memory_16(a + 2, v); }
unsigned m68k_read_disassembler_8(unsigned a) { return m68k_read_memory_8(a); }
unsigned m68k_read_disassembler_16(unsigned a) { return m68k_read_memory_16(a); }
unsigned m68k_read_disassembler_32(unsigned a) { return m68k_read_memory_32(a); }
int main(int argc, char **argv)
{
    static unsigned char image[sizeof mem]; int bad = 0;
    unsigned long long limit = getenv("LIMIT") ? strtoull(getenv("LIMIT"), 0, 0) : 400000000ull;
    FILE *f = fopen(argv[1], "rb"); size_t n = fread(image, 1, sizeof image, f); fclose(f); (void)n;
    m68k_init(); m68k_set_cpu_type(M68K_CPU_TYPE_68000);
    for (int i = 2; i < argc; i++) {
        char *eq = strchr(argv[i], '='); unsigned start = strtoul(eq + 1, 0, 16); unsigned long long cycles = 0; *eq = 0; name = argv[i];
        memcpy(mem, image, sizeof mem);
        m68k_write_memory_32(0, 0x7fe00); m68k_write_memory_32(4, start); m68k_pulse_reset(); m68k_execute(1);
        m68k_set_reg(M68K_REG_PC, start); m68k_set_reg(M68K_REG_SP, 0x7fe00); m68k_write_memory_32(0x7fe00, DONE);
        /* Callee saved registers must survive */
        for (int r = 2; r < 8; r++) m68k_set_reg(M68K_REG_D0 + r, 0xdead0000 + r);
        for (int r = 2; r < 7; r++) m68k_set_reg(M68K_REG_A0 + r, 0xbeef0000 + r);
        while (m68k_get_reg(NULL, M68K_REG_PC) != DONE) { if (m68k_get_reg(NULL, M68K_REG_PC) == EXIT) { printf("%s %08x %llu\n", name, m68k_get_reg(NULL, M68K_REG_D0), cycles); return 0; } cycles += m68k_execute(1); if (cycles > limit) { printf("%s TIMEOUT\n", name); return 3; } }
        for (int r = 2; r < 8; r++) if (m68k_get_reg(NULL, M68K_REG_D0 + r) != 0xdead0000u + r) { printf("%s CLOBBERED d%d\n", name, r); bad = 1; }
        for (int r = 2; r < 7; r++) if (m68k_get_reg(NULL, M68K_REG_A0 + r) != 0xbeef0000u + r) { printf("%s CLOBBERED a%d\n", name, r); bad = 1; }
        printf("%s %08x %llu\n", name, m68k_get_reg(NULL, M68K_REG_D0), cycles);
    }
    return bad;
}
