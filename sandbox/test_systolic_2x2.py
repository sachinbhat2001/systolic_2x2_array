import random
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ReadOnly, RisingEdge, Timer


def to_signed(val, bits):
    val = int(val)
    if val & (1 << (bits - 1)):
        val -= 1 << bits
    return val


def matmul_ref_2x2(mat_a, mat_b):
    """Golden reference for C = A * B where A, B are 2x2 signed matrices."""
    a00, a01 = mat_a[0]
    a10, a11 = mat_a[1]
    b00, b01 = mat_b[0]
    b10, b11 = mat_b[1]

    c00 = a00 * b00 + a01 * b10
    c01 = a00 * b01 + a01 * b11
    c10 = a10 * b00 + a11 * b10
    c11 = a10 * b01 + a11 * b11
    return (c00, c01, c10, c11)


def ensure_clock(dut, period_ns=10):
    if not getattr(dut, "_clk_started", False):
        cocotb.start_soon(Clock(dut.clk, period_ns, unit="ns").start())
        dut._clk_started = True


async def apply_reset(dut):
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


async def drive_skewed_matmul(dut, mat_a, mat_b, clear_on_first_cycle=False):
    """Drive two 2x2 matrices A and B with row/col wavefront skew across 4 cycles."""
    a00, a01 = mat_a[0]
    a10, a11 = mat_a[1]
    b00, b01 = mat_b[0]
    b10, b11 = mat_b[1]

    a0_stream = [a00, a01, 0, 0]
    a1_stream = [0, a10, a11, 0]
    b0_stream = [b00, b10, 0, 0]
    b1_stream = [0, b01, b11, 0]

    for cyc in range(4):
        dut.clear_acc.value = 1 if (clear_on_first_cycle and cyc == 0) else 0
        dut.a0_in.value = a0_stream[cyc]
        dut.a1_in.value = a1_stream[cyc]
        dut.b0_in.value = b0_stream[cyc]
        dut.b1_in.value = b1_stream[cyc]
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

    dut.clear_acc.value = 0
    await ReadOnly()
    return (
        to_signed(dut.c00.value, 20),
        to_signed(dut.c01.value, 20),
        to_signed(dut.c10.value, 20),
        to_signed(dut.c11.value, 20),
    )


@cocotb.test()
async def test_skewed_matmul_2x2(dut):
    """Verify two back-to-back directed signed 2x2 matrix multiplications."""
    ensure_clock(dut, period_ns=10)
    await apply_reset(dut)

    mat_a1 = [[1, 2], [3, -1]]
    mat_b1 = [[4, 5], [2, 3]]
    res1 = await drive_skewed_matmul(dut, mat_a1, mat_b1, clear_on_first_cycle=False)
    exp1 = matmul_ref_2x2(mat_a1, mat_b1)
    dut._log.info(f"Run 1 Result C1 = {res1} (expected {exp1})")
    assert res1 == exp1, f"Run 1 mismatch: got {res1}, expected {exp1}"

    await Timer(1, unit="ns")

    mat_a2 = [[-2, 4], [5, -3]]
    mat_b2 = [[-1, 2], [3, -4]]
    res2 = await drive_skewed_matmul(dut, mat_a2, mat_b2, clear_on_first_cycle=True)
    exp2 = matmul_ref_2x2(mat_a2, mat_b2)
    dut._log.info(f"Run 2 Result C2 = {res2} (expected {exp2})")
    assert res2 == exp2, f"Run 2 mismatch: got {res2}, expected {exp2}"


@cocotb.test()
async def test_randomized_matmul_2x2(dut):
    """Verify 20 randomized signed INT8 2x2 matrix multiplications against Python model."""
    ensure_clock(dut, period_ns=10)
    await apply_reset(dut)

    rng = random.Random(2026)

    for idx in range(20):
        mat_a = [[rng.randint(-128, 127) for _ in range(2)] for _ in range(2)]
        mat_b = [[rng.randint(-128, 127) for _ in range(2)] for _ in range(2)]

        # Pulse clear_acc on every run after the first to keep PE accumulation isolated
        actual = await drive_skewed_matmul(
            dut,
            mat_a,
            mat_b,
            clear_on_first_cycle=(idx > 0),
        )
        expected = matmul_ref_2x2(mat_a, mat_b)
        assert actual == expected, (
            f"Random case #{idx} mismatch:\n"
            f"A={mat_a}, B={mat_b}\n"
            f"actual={actual}, expected={expected}"
        )
        await Timer(1, unit="ns")

    dut._log.info("Passed all 20 randomized signed INT8 2x2 matrix multiplications.")
# import cocotb
# from cocotb.clock import Clock
# from cocotb.triggers import ReadOnly, RisingEdge, Timer


# def to_signed(val, bits):
#     val = int(val)
#     if val & (1 << (bits - 1)):
#         val -= 1 << bits
#     return val


# async def drive_skewed_matmul(dut, mat_a, mat_b, clear_on_first_cycle=False):
#     """Drive two 2x2 matrices A and B with row/col wavefront skew across 4 cycles."""
#     a00, a01 = mat_a[0]
#     a10, a11 = mat_a[1]
#     b00, b01 = mat_b[0]
#     b10, b11 = mat_b[1]

#     a0_stream = [a00, a01, 0, 0]
#     a1_stream = [0, a10, a11, 0]
#     b0_stream = [b00, b10, 0, 0]
#     b1_stream = [0, b01, b11, 0]

#     for cyc in range(4):
#         dut.clear_acc.value = 1 if (clear_on_first_cycle and cyc == 0) else 0
#         dut.a0_in.value = a0_stream[cyc]
#         dut.a1_in.value = a1_stream[cyc]
#         dut.b0_in.value = b0_stream[cyc]
#         dut.b1_in.value = b1_stream[cyc]
#         await RisingEdge(dut.clk)
#         await Timer(1, unit="ns")

#     dut.clear_acc.value = 0
#     await ReadOnly()
#     return (
#         to_signed(dut.c00.value, 20),
#         to_signed(dut.c01.value, 20),
#         to_signed(dut.c10.value, 20),
#         to_signed(dut.c11.value, 20),
#     )


# @cocotb.test()
# async def test_skewed_matmul_2x2(dut):
#     """Verify two back-to-back signed 2x2 matrix multiplications without reset."""
#     cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

#     dut.rst.value = 1
#     dut.clear_acc.value = 0
#     dut.a0_in.value = 0
#     dut.a1_in.value = 0
#     dut.b0_in.value = 0
#     dut.b1_in.value = 0

#     await RisingEdge(dut.clk)
#     await Timer(1, unit="ns")
#     dut.rst.value = 0

#     # Run 1: A1 = [[1, 2], [3, -1]], B1 = [[4, 5], [2, 3]]
#     # C1 = [[1*4 + 2*2, 1*5 + 2*3], [3*4 + (-1)*2, 3*5 + (-1)*3]] = [[8, 11], [10, 12]]
#     res1 = await drive_skewed_matmul(
#         dut,
#         mat_a=[[1, 2], [3, -1]],
#         mat_b=[[4, 5], [2, 3]],
#         clear_on_first_cycle=False,
#     )
#     dut._log.info(f"Run 1 Result C1 = [[{res1[0]}, {res1[1]}], [{res1[2]}, {res1[3]}]]")
#     assert res1 == (8, 11, 10, 12), f"Run 1 mismatch: got {res1}"

#     await Timer(1, unit="ns")

#     # Run 2 (back-to-back with clear_acc on cycle 0):
#     # A2 = [[-2, 4], [5, -3]], B2 = [[-1, 2], [3, -4]]
#     # C2 = [
#     #   [(-2)*(-1) + 4*3,     (-2)*2 + 4*(-4)],
#     #   [5*(-1) + (-3)*3,      5*2 + (-3)*(-4)]
#     # ] = [[14, -20], [-14, 22]]
#     res2 = await drive_skewed_matmul(
#         dut,
#         mat_a=[[-2, 4], [5, -3]],
#         mat_b=[[-1, 2], [3, -4]],
#         clear_on_first_cycle=True,
#     )
#     dut._log.info(f"Run 2 Result C2 = [[{res2[0]}, {res2[1]}], [{res2[2]}, {res2[3]}]]")
#     assert res2 == (14, -20, -14, 22), f"Run 2 mismatch: got {res2}"

# # import cocotb
# # from cocotb.clock import Clock
# # from cocotb.triggers import ReadOnly, RisingEdge, Timer


# # def to_signed(val, bits):
# #     val = int(val)
# #     if val & (1 << (bits - 1)):
# #         val -= 1 << bits
# #     return val


# # @cocotb.test()
# # async def test_skewed_matmul_2x2(dut):
# #     """Verify skewed 2x2 signed matrix multiply C = A * B."""
# #     cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

# #     dut.rst.value = 1
# #     dut.clear_acc.value = 0
# #     dut.a0_in.value = 0
# #     dut.a1_in.value = 0
# #     dut.b0_in.value = 0
# #     dut.b1_in.value = 0

# #     await RisingEdge(dut.clk)
# #     await Timer(1, unit="ns")
# #     dut.rst.value = 0

# #     # A = [[1, 2], [3, -1]], B = [[4, 5], [2, 3]]
# #     # C = [[8, 11], [10, 12]]
# #     a0_stream = [1, 2, 0, 0]
# #     a1_stream = [0, 3, -1, 0]
# #     b0_stream = [4, 2, 0, 0]
# #     b1_stream = [0, 5, 3, 0]

# #     for cyc in range(4):
# #         dut.a0_in.value = a0_stream[cyc]
# #         dut.a1_in.value = a1_stream[cyc]
# #         dut.b0_in.value = b0_stream[cyc]
# #         dut.b1_in.value = b1_stream[cyc]
# #         await RisingEdge(dut.clk)
# #         await Timer(1, unit="ns")

# #     await ReadOnly()
# #     c00 = to_signed(dut.c00.value, 20)
# #     c01 = to_signed(dut.c01.value, 20)
# #     c10 = to_signed(dut.c10.value, 20)
# #     c11 = to_signed(dut.c11.value, 20)

# #     dut._log.info(f"Result C = [[{c00}, {c01}], [{c10}, {c11}]]")
# #     assert (c00, c01, c10, c11) == (8, 11, 10, 12)
