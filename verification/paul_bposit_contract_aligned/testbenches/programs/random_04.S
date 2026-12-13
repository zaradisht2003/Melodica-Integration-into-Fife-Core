.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x5a585804
li x14, 0x19252456
.word 0x00e6800b
li x13, 0x0e22fb20
li x14, 0x7732aa49
.word 0x00e6800b
li x13, 0x50efe4c4
li x14, 0x2d4aacdb
.word 0x02e6800b
li x13, 0x463aabce
li x14, 0x7030c771
.word 0x02e6800b
li x13, 0x33312086
li x14, 0x6f5d743f
.word 0x00e6800b
li x13, 0x1146bfff
li x14, 0x2cf2e6bd
.word 0x02e6800b
li x13, 0x6bd64122
li x14, 0x2c564de6
.word 0x00e6800b
li x13, 0x636237ad
li x14, 0x3172946b
.word 0x02e6800b
.word 0x0400078B
li x16, 0x8eea8e4b
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
