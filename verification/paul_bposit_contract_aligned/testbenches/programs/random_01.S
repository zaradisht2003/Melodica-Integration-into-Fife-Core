.section .text
.global _start
_start:
.word 0x0600000B
li x13, 0x154128e4
li x14, 0x1af4b862
.word 0x00e6800b
li x13, 0x74c42766
li x14, 0x69f9762b
.word 0x00e6800b
li x13, 0x5013e649
li x14, 0x27758ad1
.word 0x02e6800b
li x13, 0x13fd64f3
li x14, 0x22f4ed1a
.word 0x00e6800b
li x13, 0x5aab48f0
li x14, 0x2edad1c8
.word 0x02e6800b
li x13, 0x28f78852
li x14, 0x1e61748a
.word 0x00e6800b
li x13, 0x4326e8d8
li x14, 0x0fc21a68
.word 0x02e6800b
li x13, 0x5a389f60
li x14, 0x3bb1f3b3
.word 0x02e6800b
.word 0x0400078B
li x16, 0x7c843416
bne x15, x16, fail
li x28, 1
j done
fail:
li x28, 3
done:
lui x30, 0x6fff0
sw x28, 16(x30)
hang: j hang
