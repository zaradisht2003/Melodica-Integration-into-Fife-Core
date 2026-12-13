.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x78abd99d
li x14, 0x29bc69cd
.word 0x00e6800b
li x13, 0x385f8964
li x14, 0x32a35dc2
.word 0x00e6800b
li x13, 0x26de3764
li x14, 0x761fb325
.word 0x00e6800b
li x13, 0x6359ac06
li x14, 0x3bbc709b
.word 0x02e6800b
li x13, 0x385f4886
li x14, 0x2e086aee
.word 0x02e6800b
li x13, 0x04b2957d
li x14, 0x407ddd60
.word 0x00e6800b
li x13, 0x7a126690
li x14, 0x542cbd4f
.word 0x02e6800b
li x13, 0x705b5230
li x14, 0x15ec4bd2
.word 0x00e6800b
.word 0x0400078B
li x16, 0x83b1b1ca
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
