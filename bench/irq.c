/* Handlers that tempt the compiler to use another register */
#define IRQ __attribute__((interrupt_handler)) void
extern volatile unsigned short a, b, c, d; extern volatile unsigned char m1, m2, m3; extern volatile unsigned long l1, l2;
extern unsigned short buf[100]; extern unsigned char bytes[64]; extern struct { short x, y; unsigned char on, n; } obj[32];
IRQ irq_store(void) { a = 0x1234; b = 0x1234; c = 0x1234; d = 0x1234; m1 = 0x55; m2 = 0x55; m3 = 0x55; }
IRQ irq_long(void) { l1 = 0x12345678; l2 = 0x12345678; l1 += 100000; l2 += 100000; l1 = 0; l2 = 0; }
IRQ irq_modify(void) { a++; a += 300; a |= 0x700; a ^= 0x700; b |= 0x700; }
IRQ irq_loop(void) { for (int i = 0; i < 100; i++) { buf[i] = 0x1234; a = 0x1234; b = 0x4321; c = 0x4321; } }
IRQ irq_clear(void) { for (int i = 0; i < 100; i++) buf[i] = 0; }
IRQ irq_bytes(void) { a = bytes[0] << 8 | bytes[1]; b = bytes[3] << 8 | bytes[2]; c = a >> 8; m1 = b >> 8; l1 = bytes[4] & 15; }
IRQ irq_objects(void) { for (int i = 0; i < 32; i++) if (obj[i].on) { obj[i].x += 300; obj[i].y += 300; if (obj[i].x > 1000) obj[i].on = 0; } }
IRQ irq_divide(void) { l1 = l2 / 10; a = l2 % 10; l2 = l1 * 1000; }
