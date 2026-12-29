| Vectors at 0, each benchmark is called through the table by run.c
	.text
	.globl _start
_start:
	.long 0x7fff0, 0x400
| -Os calls these for structures
	.weak memcpy, memset
memcpy:	movem.l 4(%sp),%a0-%a1
	move.l 12(%sp),%d1
	jra 2f
1:	move.b (%a1)+,(%a0)+
2:	subq.l #1,%d1
	jcc 1b
	move.l 4(%sp),%d0
	move.l %d0,%a0
	rts
memset:	move.l 4(%sp),%a0
	move.l 8(%sp),%d0
	move.l 12(%sp),%d1
	jra 2f
1:	move.b %d0,(%a0)+
2:	subq.l #1,%d1
	jcc 1b
	move.l 4(%sp),%d0
	move.l %d0,%a0
	rts
	.section .note.GNU-stack,"",@progbits
