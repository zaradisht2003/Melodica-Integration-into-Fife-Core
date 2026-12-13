.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x35658a72
li x14, 0x61080d4c
.word 0x02e6800b
li x13, 0x3aa455dc
li x14, 0x2863e788
.word 0x00e6800b
li x13, 0x621ac254
li x14, 0x43d43e97
.word 0x02e6800b
li x13, 0x474fa32e
li x14, 0x4e186a2a
.word 0x02e6800b
li x13, 0x3c375371
li x14, 0x3e90539b
.word 0x00e6800b
li x13, 0x4cb8011a
li x14, 0x41d799b7
.word 0x00e6800b
li x13, 0x69691956
li x14, 0x1d48f833
.word 0x02e6800b
li x13, 0x454ef00a
li x14, 0x434a8858
.word 0x00e6800b
.word 0x0400078B
li x16, 0x9a062792
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
