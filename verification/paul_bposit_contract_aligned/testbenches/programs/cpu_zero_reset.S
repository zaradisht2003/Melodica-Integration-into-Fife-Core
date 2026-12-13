.section .text
.global _start
_start:
.word 0x0600000b
li x13, 0xb8000000
li x14, 0x40000000
.word 0x00e6800b
.word 0x0600000b
.word 0x0400078b
bnez x15, fail
li x13, 0
.word 0x00e6800b
.word 0x0400078b
bnez x15, fail
li x13, 0x40000000
.word 0x00e6800b
.word 0x0400078b
bne x15, x13, fail
.word 0x0600000b
.word 0x0600000b
.word 0x0400078b
bnez x15, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
