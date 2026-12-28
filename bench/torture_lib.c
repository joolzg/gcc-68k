/* What the torture tests need from the C library */
typedef __SIZE_TYPE__ size_t;
extern int main(void);
int b_test(void) { return main() ? 0xbad1 : 0; }
void exit(int c) { __asm__ volatile("move.l %0,%%d0\n\tmove.l #0x7fe04,%%sp\n\tjmp 0x7ff10" : : "g"(c ? 0xbad2 : 0)); __builtin_unreachable(); }
void abort(void) { __asm__ volatile("move.l #0xbad0,%d0\n\tjmp 0x7ff10"); __builtin_unreachable(); }
void *memset(void *s, int c, size_t n) { char *p = s; while (n--) *p++ = c; return s; }
void *memcpy(void *d, const void *s, size_t n) { char *p = d; const char *q = s; while (n--) *p++ = *q++; return d; }
void *memmove(void *d, const void *s, size_t n) { char *p = d; const char *q = s; if (p < q) while (n--) *p++ = *q++; else while (n--) p[n] = q[n]; return d; }
int memcmp(const void *a, const void *b, size_t n) { const unsigned char *p = a, *q = b; for (; n--; p++, q++) if (*p != *q) return *p - *q; return 0; }
size_t strlen(const char *s) { size_t n = 0; while (s[n]) n++; return n; }
int strcmp(const char *a, const char *b) { while (*a && *a == *b) a++, b++; return (unsigned char)*a - (unsigned char)*b; }
char *strcpy(char *d, const char *s) { char *p = d; while ((*p++ = *s++)); return d; }
static char heap[65536] __attribute__((aligned(8))); static size_t used;
void *malloc(size_t n) { void *p = heap + used; used += (n + 7) & ~7; return used <= sizeof heap ? p : 0; }
void *calloc(size_t a, size_t b) { return malloc(a * b); }
void free(void *p) { (void)p; }
