/* The C library of the tests. printf goes to the serial port of qemu, and so does main's result. */
typedef __SIZE_TYPE__ size_t; typedef unsigned long long ull;
extern void exit(int) __attribute__((noreturn)); extern int sys_write(int, const void *, unsigned); extern void bad_trap(void), linux_call(void);
unsigned vectors[256] __attribute__((aligned(1024)));
void fpu_on(void) {
  int i;
  for (i = 0; i < 256; i++) vectors[i] = (unsigned)bad_trap;
  vectors[32] = (unsigned)linux_call;
#ifndef __mc68000__
  __asm__ volatile("movec %0,%%vbr" : : "r"(vectors));
#elif defined __mcoldfire__
  __asm__ volatile("movec %0,%%vbr" : : "r"(vectors));
#elif defined __mc68010__ || defined __mc68020__ || defined __mc68030__ || defined __mc68040__ || defined __mc68060__
  __asm__ volatile("movec %0,%%vbr" : : "r"(vectors));
#else
  for (i = 2; i < 256; i++) *(volatile unsigned *)(i * 4) = vectors[i];
#endif
}
void *memset(void *s, int c, size_t n) { char *p = s; while (n--) *p++ = c; return s; }
void *memcpy(void *d, const void *s, size_t n) { char *p = d; const char *q = s; while (n--) *p++ = *q++; return d; }
void *memmove(void *d, const void *s, size_t n) { char *p = d; const char *q = s; if (p < q) while (n--) *p++ = *q++; else while (n--) p[n] = q[n]; return d; }
int memcmp(const void *a, const void *b, size_t n) { const unsigned char *p = a, *q = b; for (; n--; p++, q++) if (*p != *q) return *p - *q; return 0; }
size_t strlen(const char *s) { size_t n = 0; while (s[n]) n++; return n; }
int strcmp(const char *a, const char *b) { while (*a && *a == *b) a++, b++; return (unsigned char)*a - (unsigned char)*b; }
char *strcpy(char *d, const char *s) { char *p = d; while ((*p++ = *s++)); return d; }
static char heap[1 << 20] __attribute__((aligned(16))); static size_t used;
void *malloc(size_t n) { void *p = heap + used; used += (n + 15) & ~15; return used <= sizeof heap ? p : 0; }
void *calloc(size_t a, size_t b) { return malloc(a * b); }
void free(void *p) { (void)p; }
/* %d %u %x %c %s, with l, ll and widths like %08x. Floating point as its bits: %f %g %e %a give the 64 bits in hexadecimal. */
int printf(const char *f, ...) {
  __builtin_va_list a; char o[512]; int n = 0; __builtin_va_start(a, f);
  for (; *f && n < 400; f++) {
    int l = 0, neg = 0; ull v; unsigned base = 10; char t[24]; int k = 0, w = 0;
    if (*f != '%') { o[n++] = *f; continue; }
    if (f[1] == '0') while (f[1] >= '0' && f[1] <= '9') w = w * 10 + *++f - '0';
    for (f++; *f == 'l' || *f == '.' || (*f >= '0' && *f <= '9'); f++) l += *f == 'l';
    switch (*f) {
    case 'c': o[n++] = __builtin_va_arg(a, int); continue;
    case 's': { const char *s = __builtin_va_arg(a, const char *); while (*s && n < 400) o[n++] = *s++; continue; }
    case 'f': case 'g': case 'e': case 'a': { union { double d; ull u; } x; x.d = __builtin_va_arg(a, double); v = x.u; base = 16; break; }
    case 'x': base = 16; /* fallthrough */
    case 'u': v = l > 1 ? __builtin_va_arg(a, ull) : __builtin_va_arg(a, unsigned); break;
    case 'd': { long long d = l > 1 ? __builtin_va_arg(a, long long) : __builtin_va_arg(a, int); neg = d < 0; v = neg ? -(ull)d : d; break; }
    default: o[n++] = *f; continue; }
    do { unsigned r = 0; int i; ull q = 0; /* without 64 bit division, that is one of the things to test */
      for (i = 63; i >= 0; i--) { r = r * 2 + ((v >> i) & 1); if (r >= base) { r -= base; q |= 1ull << i; } } t[k++] = "0123456789abcdef"[r]; v = q; } while (v || k < w);
    if (neg) o[n++] = '-';
    while (k) o[n++] = t[--k];
  }
  sys_write(1, o, n); return n;
}
int puts(const char *s) { return printf("%s\n", s); }
int putchar(int c) { return printf("%c", c); }
void put_result(int r) { printf("\nrc %d\n", r); }
