# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles

async def load32(dut, operand1, operand2, operation):
    for shift in (0, 16):
        chunk = (operand1 >> shift) & 0xFFFF
        dut.ui_in.value = chunk & 0xFF
        dut.uio_in.value = chunk >> 8
        await FallingEdge(dut.clk)

    for shift in (0, 16):
        chunk = (operand2 >> shift) & 0xFFFF
        dut.ui_in.value = chunk & 0xFF
        dut.uio_in.value = chunk >> 8
        await FallingEdge(dut.clk)
    
    OPCODES = {
        'sum': 0, 'sub': 1, 'sll': 2, 'slt': 3, 'sltu': 4,
        'xor': 5, 'srl': 6, 'sra': 7, 'or': 8, 'and': 9,
    }


    dut.ui_in.value = OPCODES[operation]

async def check(dut, a, b, expected):
    await load32(dut, a, b, 'sum')
    await ClockCycles(dut.clk, 1)
    await FallingEdge(dut.clk)  # let outputs settle
    actual = int(dut.uo_out.value)
    assert actual == expected, f"FAIL: {a} + {b}: expected {expected}, got {actual}"
    dut._log.info(f"PASS: {a} + {b} = {actual}")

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
    dut.rst_n.value = 1

    // addition tests
    check(dut, 10, 20, 30)
    check(dut, 0, 20, 20)
    chec(dut, 4294967295, 2, 1)


    # Keep testing the module by changing the input values, waiting for
    # one or more clock cycles, and asserting the expected output values.
