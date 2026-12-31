| Start code for tests in qemu-system-m68k, all 680x0 and ColdFire: runs main, the last line of the output is "rc <result>"
	.text
	.globl	_start, exit, abort, sys_write
_start:	move.l	#__stack,%sp
	jsr	fpu_on
	jsr	main
	move.l	%d0,-(%sp)
	jsr	exit
abort:	move.l	#134,-(%sp)
	jsr	exit
| A wrong instruction or address ends with 99
	.globl	bad_trap, linux_call
| Linux clears the cache with trap #0, for nested functions. qemu has no cache
linux_call: rte
bad_trap: move.l #99,-(%sp)
	jsr	exit
exit:	move.l	4(%sp),-(%sp)
	jsr	put_result
| Switch the machine off
	lea	0xff009000,%a0
	moveq	#2,%d0
	move.l	%d0,4(%a0)
1:	bra	1b
| int sys_write (int fd, const void *p, unsigned n): the goldfish serial port
sys_write: move.l 8(%sp),%a0
	move.l	12(%sp),%d1
	lea	0xff008000,%a1
	bra	2f
1:	moveq	#0,%d0
	move.b	(%a0)+,%d0
	move.l	%d0,(%a1)
	subq.l	#1,%d1
2:	tst.l	%d1
	bne	1b
	rts
	.section .note.GNU-stack,"",@progbits
