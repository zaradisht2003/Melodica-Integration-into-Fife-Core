.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x669de7b5
li x14, 0x0e567d56
.word 0x02e6800b
li x13, 0x3b72a7e5
li x14, 0x4e026ebc
.word 0x02e6800b
li x13, 0x500a4c9f
li x14, 0x32531c3e
.word 0x00e6800b
li x13, 0x797020ef
li x14, 0x6fe6e5b0
.word 0x00e6800b
li x13, 0x58619a90
li x14, 0x7d09424d
.word 0x00e6800b
li x13, 0x22e0c119
li x14, 0x7c655308
.word 0x02e6800b
li x13, 0x365b41aa
li x14, 0x235a1a6b
.word 0x00e6800b
li x13, 0x6c5df6dc
li x14, 0x69cb5c94
.word 0x02e6800b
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
