.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x40000000
li x14, 0x40000000
.word 0x00e6800b
.word 0x04000a0b
beq x0, x0, correct
.word 0x00e6800b
.word 0x00e6800b
.word 0x00e6800b
correct:
.word 0x0400078b
li x16, 0x40000000
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
