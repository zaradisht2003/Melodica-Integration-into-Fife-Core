.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x32ef9469
li x14, 0x0831af25
.word 0x02e6800b
li x13, 0x30324788
li x14, 0x6b8dc226
.word 0x02e6800b
li x13, 0x7d6aa793
li x14, 0x15c43f5e
.word 0x02e6800b
li x13, 0x32cbc0e3
li x14, 0x4f3d2292
.word 0x00e6800b
li x13, 0x43fb052b
li x14, 0x297eb237
.word 0x02e6800b
li x13, 0x41acb942
li x14, 0x592820ef
.word 0x00e6800b
li x13, 0x312706db
li x14, 0x408cf7c1
.word 0x02e6800b
li x13, 0x4a8e9f55
li x14, 0x71293e08
.word 0x00e6800b
.word 0x0400078B
li x16, 0x87ef4275
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
