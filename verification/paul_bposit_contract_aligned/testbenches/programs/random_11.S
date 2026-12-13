.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x65957234
li x14, 0x37ae5515
.word 0x00e6800b
li x13, 0x73374b30
li x14, 0x717d9c1d
.word 0x00e6800b
li x13, 0x5a2d1a21
li x14, 0x6bd09d2c
.word 0x00e6800b
li x13, 0x553f0de8
li x14, 0x3de85549
.word 0x02e6800b
li x13, 0x2354c619
li x14, 0x5545eff0
.word 0x00e6800b
li x13, 0x07545718
li x14, 0x1b037124
.word 0x00e6800b
li x13, 0x6c73520f
li x14, 0x347c88c1
.word 0x02e6800b
li x13, 0x1916132c
li x14, 0x4fd6e2d6
.word 0x02e6800b
.word 0x0400078B
li x16, 0x7d3437a5
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
