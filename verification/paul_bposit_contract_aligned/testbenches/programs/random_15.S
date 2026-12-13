.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x4a78111e
li x14, 0x2e9bb7ce
.word 0x02e6800b
li x13, 0x0a060182
li x14, 0x594496e7
.word 0x00e6800b
li x13, 0x4ab0f198
li x14, 0x37a82aca
.word 0x02e6800b
li x13, 0x659b2023
li x14, 0x12cd4811
.word 0x00e6800b
li x13, 0x7ce4c51d
li x14, 0x197ff39a
.word 0x02e6800b
li x13, 0x7a5f752c
li x14, 0x282b3ac9
.word 0x02e6800b
li x13, 0x737a3e65
li x14, 0x027c175c
.word 0x02e6800b
li x13, 0x6fa91e35
li x14, 0x7c8ae36c
.word 0x02e6800b
.word 0x0400078B
li x16, 0x82000001
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
