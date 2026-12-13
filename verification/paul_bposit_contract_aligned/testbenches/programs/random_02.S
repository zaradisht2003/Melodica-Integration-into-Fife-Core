.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x716582a6
li x14, 0x3e949bbd
.word 0x00e6800b
li x13, 0x2da8c6ac
li x14, 0x30bc80a6
.word 0x00e6800b
li x13, 0x2afed79a
li x14, 0x3d4ce1b1
.word 0x02e6800b
li x13, 0x69702f29
li x14, 0x5e78ba4e
.word 0x02e6800b
li x13, 0x0819ed24
li x14, 0x110785a9
.word 0x02e6800b
li x13, 0x05fc5616
li x14, 0x517804ee
.word 0x02e6800b
li x13, 0x3581f14b
li x14, 0x71641203
.word 0x02e6800b
li x13, 0x2f327762
li x14, 0x6ff60053
.word 0x00e6800b
.word 0x0400078B
li x16, 0x8c262f3b
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
