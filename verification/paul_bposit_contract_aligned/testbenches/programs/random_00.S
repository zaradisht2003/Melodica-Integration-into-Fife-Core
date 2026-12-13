.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x40f4fe01
li x14, 0x2e5dd041
.word 0x00e6800b
li x13, 0x2d43d0f6
li x14, 0x25b415f1
.word 0x02e6800b
li x13, 0x071ee2b1
li x14, 0x2fd7c95e
.word 0x00e6800b
li x13, 0x06c2711e
li x14, 0x5a3f0d7a
.word 0x02e6800b
li x13, 0x5c4a6c7d
li x14, 0x70c4f346
.word 0x00e6800b
li x13, 0x1dcc50c4
li x14, 0x7b7194a4
.word 0x02e6800b
li x13, 0x3e6cecdb
li x14, 0x76ea6ca8
.word 0x02e6800b
li x13, 0x027717e3
li x14, 0x1f773d24
.word 0x02e6800b
.word 0x0400078B
li x16, 0x8e447580
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
