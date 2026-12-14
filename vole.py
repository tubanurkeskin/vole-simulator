import argparse
import sys
from memory import Memory, MemoryErrorVole
from cpu import CPU, InvalidInstructionError, StepLimitExceededError
from float8 import FloatOverflowError


def parse_hex_or_int(val_str: str) -> int:
    try:
        return int(val_str, 16)
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid hexadecimal address: '{val_str}'")


def main():
    parser = argparse.ArgumentParser(
        description="Vole Machine Simulator (ISTUN COE101 - Fall 2026-2027)"
    )
    parser.add_argument("program", help="Path to the machine-language program file")
    parser.add_argument(
        "--start",
        type=parse_hex_or_int,
        default=0x00,
        help="Starting hex address in memory (default: 00)",
    )
    parser.add_argument(
        "--no-trace",
        action="store_true",
        help="Disable step-by-step execution trace",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=1000,
        help="Maximum execution steps before halting (default: 1000)",
    )

    args = parser.parse_args()

    mem = Memory()
    try:
        entry_pc = mem.load_program(args.program, start_addr=args.start)
    except MemoryErrorVole as e:
        print(f"[LOADER ERROR] {e}", file=sys.stderr)
        sys.exit(1)

    cpu = CPU(
        memory=mem,
        start_pc=entry_pc,
        max_steps=args.max_steps,
        trace=not args.no_trace,
    )

    print("=" * 60)
    print("VOLE MACHINE SIMULATOR - INITIAL STATE")
    print("=" * 60)
    print(cpu.dump_registers())
    print("\nInitial Memory:")
    print(mem.dump())

    print("\n" + "=" * 60)
    print("EXECUTION TRACE & OUTPUT")
    print("=" * 60)

    exit_code = 0
    try:
        cpu.run()
        print("\n[STATUS] Program halted normally (HALT).")
    except FloatOverflowError as e:
        print(f"\n[RUNTIME ERROR] FLOAT OVERFLOW: {e}", file=sys.stderr)
        exit_code = 2
    except InvalidInstructionError as e:
        print(f"\n[RUNTIME ERROR] INVALID INSTRUCTION: {e}", file=sys.stderr)
        exit_code = 3
    except StepLimitExceededError as e:
        print(f"\n[RUNTIME ERROR] STEP LIMIT EXCEEDED: {e}", file=sys.stderr)
        exit_code = 4
    except MemoryErrorVole as e:
        print(f"\n[RUNTIME ERROR] MEMORY ERROR: {e}", file=sys.stderr)
        exit_code = 5

    print("\n" + "=" * 60)
    print("VOLE MACHINE SIMULATOR - FINAL STATE")
    print("=" * 60)
    print(cpu.dump_registers())
    print("\nFinal Memory:")
    print(mem.dump())
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

