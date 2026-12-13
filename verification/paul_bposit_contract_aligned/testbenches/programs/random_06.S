.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x5ef2a081
li x14, 0x2afa918e
.word 0x00e6800b
li x13, 0x08169395
li x14, 0x5608659d
.word 0x02e6800b
li x13, 0x29c08125
li x14, 0x69cb6c06
.word 0x00e6800b
li x13, 0x53bb5efd
li x14, 0x22b0f3bc
.word 0x02e6800b
li x13, 0x7ac7ecf7
li x14, 0x1c542036
.word 0x02e6800b
li x13, 0x411be3ef
li x14, 0x72356ddc
.word 0x00e6800b
li x13, 0x05d6d42f
li x14, 0x5f680d57
.word 0x00e6800b
li x13, 0x2be452e3
li x14, 0x6b769f8c
.word 0x00e6800b
.word 0x0400078B
li x16, 0x8f9eddda
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
