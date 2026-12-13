.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x02000001
li x14, 0x02000001
.word 0x00e6800b
li x13, 0x02000001
li x14, 0x02000000
.word 0x02e6800b
li x13, 0x02000001
li x14, 0x02000000
.word 0x02e6800b
li x13, 0x02000000
li x14, 0x02000000
.word 0x00e6800b
.word 0x0400078B
li x16, 0x02000000
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
