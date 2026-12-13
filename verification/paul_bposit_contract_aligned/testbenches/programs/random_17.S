.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x2c55b7af
li x14, 0x2e73241a
.word 0x00e6800b
li x13, 0x4d9dea1c
li x14, 0x7c23edab
.word 0x00e6800b
li x13, 0x2a6c019f
li x14, 0x4f78ed98
.word 0x02e6800b
li x13, 0x60e0cf18
li x14, 0x11f08209
.word 0x02e6800b
li x13, 0x302c8341
li x14, 0x4fcd69c2
.word 0x02e6800b
li x13, 0x6a3d1ef0
li x14, 0x1c34dff0
.word 0x00e6800b
li x13, 0x74554135
li x14, 0x6389ecd3
.word 0x00e6800b
li x13, 0x33d60964
li x14, 0x05c317f6
.word 0x02e6800b
.word 0x0400078B
li x16, 0x7d1d19c9
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
