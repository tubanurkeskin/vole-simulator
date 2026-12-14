from memory import Memory
from float8 import add_float8, decode_float8, FloatOverflowError


class InvalidInstructionError(Exception):
    """Raised when opcode 0 or malformed instruction is encountered."""
    pass


class StepLimitExceededError(Exception):
    """Raised when execution exceeds maximum allowed steps (infinite loop protection)."""
    pass


class CPU:
    def __init__(self, memory: Memory, start_pc: int = 0x00, max_steps: int = 1000, trace: bool = True):
        self.memory = memory
        self.registers = [0x00] * 16
        self.pc = start_pc & 0xFF
        self.ir = 0x0000
        self.halted = False
        self.max_steps = max_steps
        self.trace = trace
        self.steps_executed = 0
        self.output_buffer = []

    @staticmethod
    def _to_signed8(val: int) -> int:
        val &= 0xFF
        return val - 256 if val >= 128 else val

    @staticmethod
    def disassemble(ir: int) -> str:
        op = (ir >> 12) & 0xF
        r = (ir >> 8) & 0xF
        x = (ir >> 4) & 0xF
        y = ir & 0xF
        xy = ir & 0xFF

        mnemonics = {
            0x1: f"LOAD  R{r:X}, [{xy:02X}]",
            0x2: f"LOAD  R{r:X}, #{xy:02X}",
            0x3: f"STORE R{r:X}, [{xy:02X}]",
            0x4: f"MOVE  R{x:X} -> R{y:X}",
            0x5: f"ADDI  R{r:X}, R{x:X}, R{y:X}",
            0x6: f"ADDF  R{r:X}, R{x:X}, R{y:X}",
            0x7: f"OR    R{r:X}, R{x:X}, R{y:X}",
            0x8: f"AND   R{r:X}, R{x:X}, R{y:X}",
            0x9: f"XOR   R{r:X}, R{x:X}, R{y:X}",
            0xA: f"ROT   R{r:X}, {y} bits",
            0xB: f"JUMP  {xy:02X} if R{r:X} == R0",
            0xC: "HALT",
            0xD: f"LOADI R{r:X}, [R{y:X}]",
            0xE: f"STORI R{r:X}, [R{y:X}]",
            0xF: f"OUT   R{r:X} (mode {y:X})",
        }
        return mnemonics.get(op, f"INVALID ({ir:04X})")

    def step(self) -> bool:
        if self.halted:
            return False

        if self.steps_executed >= self.max_steps:
            raise StepLimitExceededError(f"Execution exceeded max step limit ({self.max_steps}).")

        current_pc = self.pc

        high_byte = self.memory.read(self.pc)
        low_byte = self.memory.read((self.pc + 1) & 0xFF)
        self.ir = (high_byte << 8) | low_byte
        self.pc = (self.pc + 2) & 0xFF

        opcode = (self.ir >> 12) & 0x0F
        r = (self.ir >> 8) & 0x0F
        x = (self.ir >> 4) & 0x0F
        y = self.ir & 0x0F
        xy = self.ir & 0xFF

        asm = self.disassemble(self.ir)

        if opcode == 0x0:
            raise InvalidInstructionError(f"Invalid opcode 0x0 at PC={current_pc:02X} (IR={self.ir:04X})")

        elif opcode == 0x1:
            self.registers[r] = self.memory.read(xy)

        elif opcode == 0x2:
            self.registers[r] = xy

        elif opcode == 0x3:
            self.memory.write(xy, self.registers[r])

        elif opcode == 0x4:
            self.registers[y] = self.registers[x]

        elif opcode == 0x5:
            self.registers[r] = (self.registers[x] + self.registers[y]) & 0xFF

        elif opcode == 0x6:
            try:
                self.registers[r] = add_float8(self.registers[x], self.registers[y])
            except FloatOverflowError as e:
                self.halted = True
                if self.trace:
                    print(f"[Step {self.steps_executed + 1:03d}] PC={current_pc:02X} | IR={self.ir:04X} | {asm:<22} -> ERROR: {e}")
                raise

        elif opcode == 0x7:
            self.registers[r] = (self.registers[x] | self.registers[y]) & 0xFF

        elif opcode == 0x8:
            self.registers[r] = (self.registers[x] & self.registers[y]) & 0xFF

        elif opcode == 0x9:
            self.registers[r] = (self.registers[x] ^ self.registers[y]) & 0xFF

        elif opcode == 0xA:
            shift = y % 8
            val = self.registers[r]
            self.registers[r] = ((val >> shift) | (val << (8 - shift))) & 0xFF

        elif opcode == 0xB:
            if self.registers[r] == self.registers[0]:
                self.pc = xy

        elif opcode == 0xC:
            self.halted = True

        elif opcode == 0xD:
            target_addr = self.registers[y]
            self.registers[r] = self.memory.read(target_addr)

        elif opcode == 0xE:
            target_addr = self.registers[y]
            self.memory.write(target_addr, self.registers[r])

        elif opcode == 0xF:
            val = self.registers[r]
            if y == 1:
                out_str = f"R{r:X} = {val:02X} (int: {self._to_signed8(val)})"
            elif y == 2:
                out_str = f"R{r:X} = {val:02X} (float: {decode_float8(val)})"
            elif y == 3:
                ch = chr(val) if 32 <= val <= 126 else "."
                out_str = f"R{r:X} = {val:02X} (ascii: '{ch}')"
            else:
                out_str = f"R{r:X} = {val:02X}"
            self.output_buffer.append(out_str)
            print(f"[OUTPUT] {out_str}")

        self.steps_executed += 1

        if self.trace:
            reg_preview = f"R0={self.registers[0]:02X} R{r:X}={self.registers[r]:02X}"
            print(
                f"[Step {self.steps_executed:03d}] PC={current_pc:02X}->{self.pc:02X} | "
                f"IR={self.ir:04X} | {asm:<22} | {reg_preview}"
            )

        return not self.halted

    def run(self):
        while not self.halted:
            self.step()

    def dump_registers(self) -> str:
        lines = [f"PC: {self.pc:02X} | IR: {self.ir:04X} | Steps: {self.steps_executed}"]
        row1 = " ".join(f"R{i:X}:{self.registers[i]:02X}" for i in range(8))
        row2 = " ".join(f"R{i:X}:{self.registers[i]:02X}" for i in range(8, 16))
        lines.append(row1)
        lines.append(row2)
        return "\n".join(lines)

