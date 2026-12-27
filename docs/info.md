<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

A 32-bit ALU with a clocked loader for Tiny Tapeout's 8-bit ports.

## How to test

Reset with rst_n low, then release it between clock edges.
Supply one row per rising clock edge:

| Clock | ui_in | uio_in |
|---|---|---|
| 0 | A[15:8] | A[7:0] |
| 1 | A[31:24] | A[23:16] |
| 2 | B[15:8] | B[7:0] |
| 3 | B[31:24] | B[23:16] |
| 4 | opcode in bits [3:0] | unused |

During the next 5-clock cycle, uo_out gives the result,
lowest byte first, then the zero flag in bit 0.

## External hardware

None
