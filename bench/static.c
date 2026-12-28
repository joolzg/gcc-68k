/* Static 68000 cycles: static <text.bin>. Prints "cycles<TAB>instruction" for every instruction. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "m68k.h"
extern unsigned char m68ki_cycles[][0x10000];
static unsigned char m[0x400000];
unsigned m68k_read_memory_8(unsigned a) { return m[a & 0x3fffff]; }
unsigned m68k_read_memory_16(unsigned a) { return m68k_read_memory_8(a) << 8 | m68k_read_memory_8(a + 1); }
unsigned m68k_read_memory_32(unsigned a) { return m68k_read_memory_16(a) << 16 | m68k_read_memory_16(a + 2); }
void m68k_write_memory_8(unsigned a, unsigned v) {} void m68k_write_memory_16(unsigned a, unsigned v) {} void m68k_write_memory_32(unsigned a, unsigned v) {}
unsigned m68k_read_disassembler_8(unsigned a) { return m68k_read_memory_8(a); }
unsigned m68k_read_disassembler_16(unsigned a) { return m68k_read_memory_16(a); }
unsigned m68k_read_disassembler_32(unsigned a) { return m68k_read_memory_32(a); }
int main(int argc, char **argv)
{
    FILE *f = fopen(argv[1], "rb"); unsigned n = fread(m, 1, sizeof m, f), pc = 0; char s[200];
    m68k_init(); m68k_set_cpu_type(M68K_CPU_TYPE_68000);
    while (pc < n) {
        unsigned op = m68k_read_memory_16(pc), c = m68ki_cycles[0][op], len = m68k_disassemble(s, pc, M68K_CPU_TYPE_68000);
        if ((op & 0xf000) == 0xe000 && (op & 0xc0) != 0xc0) { unsigned k = op >> 9 & 7; c += 2 * (op & 0x20 ? 8 : k ? k : 8); }
        if ((op & 0xfb80) == 0x4880) c += __builtin_popcount(m68k_read_memory_16(pc + 2)) * (op & 0x40 ? 8 : 4);
        printf("%u\t%s\n", c, s); pc += len;
    }
}
