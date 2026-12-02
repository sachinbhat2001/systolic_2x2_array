import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ReadOnly, RisingEdge, Timer


def to_signed(val, bits):
    val = int(val)
    if val & (1 << (bits - 1)):
        val -= 1 << bits
    return val


@cocotb.test()
async def test_skewed_matmul_2x2(dut):
    """Verify skewed 2x2 signed matrix multiply C = A * B."""
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst.value = 1
    dut.clear_acc.value = 0
    dut.a0_in.value = 0
    dut.a1_in.value = 0
    dut.b0_in.value = 0
    dut.b1_in.value = 0

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    dut.rst.value = 0

    # A = [[1, 2], [3, -1]], B = [[4, 5], [2, 3]]
    # C = [[8, 11], [10, 12]]
    a0_stream = [1, 2, 0, 0]
    a1_stream = [0, 3, -1, 0]
    b0_stream = [4, 2, 0, 0]
    b1_stream = [0, 5, 3, 0]

    for cyc in range(4):
        dut.a0_in.value = a0_stream[cyc]
        dut.a1_in.value = a1_stream[cyc]
        dut.b0_in.value = b0_stream[cyc]
        dut.b1_in.value = b1_stream[cyc]
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

    await ReadOnly()
    c00 = to_signed(dut.c00.value, 20)
    c01 = to_signed(dut.c01.value, 20)
    c10 = to_signed(dut.c10.value, 20)
    c11 = to_signed(dut.c11.value, 20)

    dut._log.info(f"Result C = [[{c00}, {c01}], [{c10}, {c11}]]")
    assert (c00, c01, c10, c11) == (8, 11, 10, 12)
