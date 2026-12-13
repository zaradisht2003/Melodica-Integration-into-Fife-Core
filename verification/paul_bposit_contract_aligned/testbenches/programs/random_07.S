.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x7bee3703
li x14, 0x094c04d3
.word 0x00e6800b
li x13, 0x7003b9f1
li x14, 0x4c78106d
.word 0x00e6800b
li x13, 0x37e57ecd
li x14, 0x72011ef1
.word 0x02e6800b
li x13, 0x4c02f6b6
li x14, 0x64532119
.word 0x00e6800b
li x13, 0x64c40356
li x14, 0x6218828a
.word 0x00e6800b
li x13, 0x1555d4af
li x14, 0x5605eead
.word 0x00e6800b
li x13, 0x73e042a3
li x14, 0x7307c862
.word 0x02e6800b
li x13, 0x4bb71050
li x14, 0x5c799170
.word 0x00e6800b
.word 0x0400078B
li x16, 0x824477a1
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
