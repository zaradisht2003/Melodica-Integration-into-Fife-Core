.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x5412130b
li x14, 0x039e5f4e
.word 0x00e6800b
li x13, 0x60b1c13d
li x14, 0x4cf24b00
.word 0x02e6800b
li x13, 0x35241736
li x14, 0x46898c2c
.word 0x02e6800b
li x13, 0x0b2d45fd
li x14, 0x61adc5c6
.word 0x02e6800b
li x13, 0x451caf85
li x14, 0x666547cc
.word 0x00e6800b
li x13, 0x4fc07425
li x14, 0x1ee53afe
.word 0x02e6800b
li x13, 0x2fdc1223
li x14, 0x3b7ca697
.word 0x00e6800b
li x13, 0x6c97718c
li x14, 0x453c0c3a
.word 0x00e6800b
.word 0x0400078B
li x16, 0x7012b689
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
