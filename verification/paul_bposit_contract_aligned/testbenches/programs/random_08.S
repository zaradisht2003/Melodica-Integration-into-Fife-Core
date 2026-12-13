.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x59020df2
li x14, 0x6473072f
.word 0x02e6800b
li x13, 0x3fa698bc
li x14, 0x42818564
.word 0x00e6800b
li x13, 0x30fc98a0
li x14, 0x427f2a38
.word 0x00e6800b
li x13, 0x3c7d55a0
li x14, 0x2c9dd1ee
.word 0x00e6800b
li x13, 0x1694dc5d
li x14, 0x0ccf6c47
.word 0x00e6800b
li x13, 0x36498a2e
li x14, 0x132bdf38
.word 0x02e6800b
li x13, 0x72f0e2ff
li x14, 0x61964258
.word 0x00e6800b
li x13, 0x6e255c76
li x14, 0x031b3fa2
.word 0x02e6800b
.word 0x0400078B
li x16, 0x7a01ea1b
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
