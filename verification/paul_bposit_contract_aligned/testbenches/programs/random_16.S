.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x0e1c6ddc
li x14, 0x55ba2d66
.word 0x02e6800b
li x13, 0x0b50c4cf
li x14, 0x46179735
.word 0x00e6800b
li x13, 0x451f97f7
li x14, 0x34b67ecc
.word 0x00e6800b
li x13, 0x65ada818
li x14, 0x421fccda
.word 0x02e6800b
li x13, 0x6aaa3835
li x14, 0x3510b89e
.word 0x00e6800b
li x13, 0x130c6dba
li x14, 0x0c26bd5e
.word 0x00e6800b
li x13, 0x0e145666
li x14, 0x2fe5bed6
.word 0x02e6800b
li x13, 0x5b67fb1c
li x14, 0x0d20a650
.word 0x00e6800b
.word 0x0400078B
li x16, 0xa2b4ebfc
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
