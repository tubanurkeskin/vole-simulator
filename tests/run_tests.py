import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from memory import Memory
from cpu import CPU, InvalidInstructionError
from float8 import encode_float8, decode_float8, add_float8, FloatOverflowError


def run_unit_tests():
    print("--- Running Float8 Unit Tests ---")
    assert encode_float8(1.25) == 0x5A, f"Expected 0x5A, got {encode_float8(1.25):#04x}"
    assert decode_float8(0x5A) == 1.25
    assert encode_float8(-0.75) == 0xCC, f"Expected 0xCC, got {encode_float8(-0.75):#04x}"
    assert decode_float8(0xCC) == -0.75
    assert encode_float8(0.001) == 0x00, "Underflow should return 0x00"
    assert encode_float8(1.3125) == 0x5A, "Mantissa must truncate, not round"
    assert add_float8(0x5A, 0xDA) == 0x00, "1.25 + (-1.25) should equal 0x00"
    print("[PASS] All Float8 unit tests passed!\n")


def run_integration_tests():
    print("--- Running Simulator Integration Tests ---")
    base_dir = os.path.dirname(__file__)

    mem = Memory()
    mem.load_program(os.path.join(base_dir, "test_float_basic.txt"))
    cpu = CPU(mem, trace=False)
    cpu.run()
    assert cpu.registers[3] == 0x68, f"Expected R3=0x68, got {cpu.registers[3]:#04x}"
    assert mem.read(0x20) == 0x68
    print("[PASS] test_float_basic.txt")

    mem = Memory()
    mem.load_program(os.path.join(base_dir, "test_float_overflow.txt"))
    cpu = CPU(mem, trace=False)
    overflow_caught = False
    try:
        cpu.run()
    except FloatOverflowError:
        overflow_caught = True
    assert overflow_caught, "Expected FloatOverflowError on test_float_overflow.txt"
    print("[PASS] test_float_overflow.txt")

    mem = Memory()
    mem.load_program(os.path.join(base_dir, "test_int_logic.txt"))
    cpu = CPU(mem, trace=False)
    cpu.run()
    assert cpu.registers[3] == 0xFF
    assert cpu.registers[4] == 0x00
    assert cpu.registers[5] == 0xF0
    assert cpu.registers[6] == 0x0F
    print("[PASS] test_int_logic.txt")

    mem = Memory()
    mem.load_program(os.path.join(base_dir, "test_memory_indirect.txt"))
    cpu = CPU(mem, trace=False)
    cpu.run()
    assert mem.read(0x30) == 0xAB
    assert cpu.registers[5] == 0xAB
    print("[PASS] test_memory_indirect.txt")

    mem = Memory()
    mem.load_program(os.path.join(base_dir, "test_loop_jump.txt"))
    cpu = CPU(mem, trace=False)
    cpu.run()
    assert cpu.registers[1] == 0x00
    print("[PASS] test_loop_jump.txt")

    mem = Memory()
    mem.load_program(os.path.join(base_dir, "test_error_invalid.txt"))
    cpu = CPU(mem, trace=False)
    invalid_caught = False
    try:
        cpu.run()
    except InvalidInstructionError:
        invalid_caught = True
    assert invalid_caught, "Expected InvalidInstructionError"
    print("[PASS] test_error_invalid.txt")


if __name__ == "__main__":
    run_unit_tests()
    run_integration_tests()
    print("\nALL TESTS PASSED SUCCESSFULLY!")

