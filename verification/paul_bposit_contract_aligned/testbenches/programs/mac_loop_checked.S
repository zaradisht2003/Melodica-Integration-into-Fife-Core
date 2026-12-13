.section .text
.global _start
_start:
.word 0x0600000b
li x12, 100
li x13, 0x40000000
li x14, 0x50000000
mac:
.word 0x00e6800b
addi x12, x12, -1
bnez x12, mac
.word 0x0400078b
li x16, 0x71200000
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
