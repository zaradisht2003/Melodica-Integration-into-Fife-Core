.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x0de4f01b
li x14, 0x5196177c
.word 0x02e6800b
li x13, 0x5ffb262f
li x14, 0x232a6838
.word 0x02e6800b
li x13, 0x282f087d
li x14, 0x6bdb53c8
.word 0x02e6800b
li x13, 0x24714bfa
li x14, 0x7c11c020
.word 0x02e6800b
li x13, 0x4bb079ae
li x14, 0x4afef223
.word 0x02e6800b
li x13, 0x421bf75f
li x14, 0x4e696863
.word 0x02e6800b
li x13, 0x6f7557a3
li x14, 0x4a4f334b
.word 0x00e6800b
li x13, 0x7a568cf5
li x14, 0x1d9bc685
.word 0x02e6800b
.word 0x0400078B
li x16, 0x872326d9
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
