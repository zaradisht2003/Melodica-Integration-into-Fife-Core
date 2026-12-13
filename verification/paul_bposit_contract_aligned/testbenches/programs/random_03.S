.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x265df6f5
li x14, 0x23e96f79
.word 0x00e6800b
li x13, 0x6899279a
li x14, 0x1db0ffb2
.word 0x00e6800b
li x13, 0x61bad661
li x14, 0x30f2a9a6
.word 0x00e6800b
li x13, 0x4dac9779
li x14, 0x5f182392
.word 0x00e6800b
li x13, 0x0efd7b00
li x14, 0x0b65a872
.word 0x00e6800b
li x13, 0x3f2b7512
li x14, 0x0b854136
.word 0x02e6800b
li x13, 0x64047a7c
li x14, 0x7981bcfa
.word 0x00e6800b
li x13, 0x44bed1df
li x14, 0x43ea7cc4
.word 0x00e6800b
.word 0x0400078B
li x16, 0x7d41be63
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
