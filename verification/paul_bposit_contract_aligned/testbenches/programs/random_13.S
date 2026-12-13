.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x432cb125
li x14, 0x4f9ef91d
.word 0x02e6800b
li x13, 0x684d3033
li x14, 0x19bba709
.word 0x00e6800b
li x13, 0x05bae69f
li x14, 0x53635817
.word 0x02e6800b
li x13, 0x3c3002a3
li x14, 0x4000b1fc
.word 0x02e6800b
li x13, 0x6c2cb7fa
li x14, 0x7a92e286
.word 0x00e6800b
li x13, 0x0cdefba3
li x14, 0x1c1e0953
.word 0x02e6800b
li x13, 0x6d0f3a86
li x14, 0x49cdb96b
.word 0x02e6800b
li x13, 0x6383172c
li x14, 0x083309be
.word 0x00e6800b
.word 0x0400078B
li x16, 0x7dffffff
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
