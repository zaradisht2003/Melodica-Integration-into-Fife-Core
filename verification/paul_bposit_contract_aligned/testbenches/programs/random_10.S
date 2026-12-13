.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x7bc81f93
li x14, 0x06b17c3a
.word 0x00e6800b
li x13, 0x1d38c23a
li x14, 0x1a564556
.word 0x00e6800b
li x13, 0x6f2d77dc
li x14, 0x3fe7a74a
.word 0x02e6800b
li x13, 0x040f4521
li x14, 0x79a2291a
.word 0x00e6800b
li x13, 0x2c7196ff
li x14, 0x3b22292c
.word 0x00e6800b
li x13, 0x2bfa0cd6
li x14, 0x6ed9f27f
.word 0x00e6800b
li x13, 0x6ed70a49
li x14, 0x0d7de320
.word 0x00e6800b
li x13, 0x4ef2f122
li x14, 0x20d78eef
.word 0x00e6800b
.word 0x0400078B
li x16, 0x925dd377
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
