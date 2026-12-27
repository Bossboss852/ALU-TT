# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge

async def load32(dut, operand1, operand2, operation):
    for shift in (0, 16):
        chunk = (operand1 >> shift) & 0xFFFF
        dut.uio_in.value = chunk & 0xFF
        dut.ui_in.value = chunk >> 8
        await FallingEdge(dut.clk)

    for shift in (0, 16):
        chunk = (operand2 >> shift) & 0xFFFF
        dut.uio_in.value = chunk & 0xFF
        dut.ui_in.value = chunk >> 8
        await FallingEdge(dut.clk)
    
    OPCODES = {
        'sum': 0, 'sub': 1, 'sll': 2, 'slt': 3, 'sltu': 4,
        'xor': 5, 'srl': 6, 'sra': 7, 'or': 8, 'and': 9,
    }


    dut.ui_in.value = OPCODES[operation]
    await FallingEdge(dut.clk) 

async def check(dut, expected):
    expected &= 0xFFFFFFFF
    actual = 0
    for i in range(4):
        await FallingEdge(dut.clk)
        actual |= int(dut.uo_out.value) << (8 * i)
    await FallingEdge(dut.clk)  # zero-flag cycle
    zero = int(dut.uo_out.value)
    assert actual == expected, f"FAIL: expected {expected}, got {actual}"
    assert zero == int(expected == 0), f"FAIL: wrong zero flag {zero} for result {actual}"
    dut._log.info(f"PASS: got {actual}")

@cocotb.test()
async def test_project(dut):
    dut._log.info("Start")

    # Set the clock period to 10 us (100 KHz)
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())

    # Reset
    dut._log.info("Reset")
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    # addition tests
    await load32(dut, 10, 20, 'sum')
    await check(dut, 30)
    await load32(dut, 0, 20, 'sum')
    await check(dut, 20)
    await load32(dut, 4294967295, 2, 'sum')
    await check(dut, 1)

    # subtraction tests
    await load32(dut, 10, 20, 'sub')
    await check(dut, -10)
    await load32(dut, 0, 20, 'sub')
    await check(dut, -20)
    await load32(dut, -4294967295, -2, 'sub')
    await check(dut, 3)
    await load32(dut, 0, 1, 'sub')
    await check(dut, -1)
    await load32(dut, 20, 20, 'sub')
    await check(dut, 0)

    # shift left logical tests
    await load32(dut, 1, 31, 'sll')
    await check(dut, 0x80000000)
    await load32(dut, 2, 1, 'sll')
    await check(dut, 4)
    await load32(dut, 0x80000000, 1, 'sll')
    await check(dut, 0)
    await load32(dut, 5, 32, 'sll')
    await check(dut, 5)

    # signed less than
    await load32(dut, 1, 31, 'slt')
    await check(dut, 1)
    await load32(dut, 2, 1, 'slt')
    await check(dut, 0)
    await load32(dut, 0, 1, 'slt')
    await check(dut, 1)
    await load32(dut, -2, 32, 'slt')
    await check(dut, 1)
    await load32(dut, -1, 0, 'slt')
    await check(dut, 1)
    await load32(dut, 0x80000000, 1, 'slt')           # most negative < 1
    await check(dut, 1)
    await load32(dut, 0x7FFFFFFF, -1, 'slt')          # most positive < -1? no
    await check(dut, 0)
    await load32(dut, -5, -5, 'slt')                  # equal is not less than
    await check(dut, 0)

    # unsigned less than
    await load32(dut, 1, 31, 'sltu')
    await check(dut, 1)
    await load32(dut, 2, 1, 'sltu')
    await check(dut, 0)
    await load32(dut, -1, 1, 'sltu') # -1 is the largest unsigned number once masked to 32 bits
    await check(dut, 0)
    await load32(dut, 5, 32, 'sltu')
    await check(dut, 1)

    # exclusive or
    await load32(dut, 1, 0, 'xor')
    await check(dut, 1)
    await load32(dut, 0, 0, 'xor')
    await check(dut, 0)
    await load32(dut, -1, 1, 'xor') # -1 is the largest unsigned number once masked to 32 bits
    await check(dut, (0b11111111111111111111111111111110))
    await load32(dut, 1, 1, 'xor')
    await check(dut, 0)

    # shift right logical
    await load32(dut, 1, 1, 'srl')
    await check(dut, 0)
    await load32(dut, -1, 31, 'srl')
    await check(dut, 1)
    await load32(dut, 3, 1, 'srl')
    await check(dut, 1)
    await load32(dut, -1, 32, 'srl')   # shifts by 0
    await check(dut, -1)

    # shift right arithmetic
    await load32(dut, -1, 31, 'sra')
    await check(dut, -1)
    await load32(dut, -8, 1, 'sra')            # sign is preserved
    await check(dut, -4)
    await load32(dut, 0x80000000, 4, 'sra')    # ones fill from the left
    await check(dut, 0xF8000000)
    await load32(dut, 0x7FFFFFFF, 31, 'sra')   # positive fills with zeros
    await check(dut, 0)
    await load32(dut, -8, 32, 'sra')           # shifts by 0
    await check(dut, -8)

    # or
    await load32(dut, 1, 1, 'or')
    await check(dut, 1)
    await load32(dut, -1, 31, 'or')
    await check(dut, -1)
    await load32(dut, 3, 1, 'or')
    await check(dut, 3)
    await load32(dut, 8, 2, 'or')
    await check(dut, 10)
    await load32(dut, 0xAAAAAAAA, 0x55555555, 'or')
    await check(dut, 0xFFFFFFFF)

    # and
    await load32(dut, 1, 1, 'and')
    await check(dut, 1)
    await load32(dut, -1, 31, 'and')
    await check(dut, 31)
    await load32(dut, 3, 1, 'and')
    await check(dut, 1)
    await load32(dut, 8, 2, 'and')
    await check(dut, 0)
    await load32(dut, 0xAAAAAAAA, 0x55555555, 'and')
    await check(dut, 0)
    # Keep testing the module by changing the input values, waiting for
    # one or more clock cycles, and asserting the expected output values.
