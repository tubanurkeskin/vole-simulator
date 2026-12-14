class MemoryErrorVole(Exception):
    """Raised on invalid memory access or malformed program file."""
    pass


class Memory:
    def __init__(self, size: int = 256):
        self.size = size
        self.cells = [0x00] * size

    def clear(self):
        self.cells = [0x00] * self.size

    def read(self, address: int) -> int:
        if not (0 <= address < self.size):
            raise MemoryErrorVole(f"Memory read out of bounds: {address:#04x}")
        return self.cells[address] & 0xFF

    def write(self, address: int, value: int):
        if not (0 <= address < self.size):
            raise MemoryErrorVole(f"Memory write out of bounds: {address:#04x}")
        self.cells[address] = value & 0xFF

    def load_program(self, filepath: str, start_addr: int = 0x00) -> int:
        if not (0 <= start_addr < self.size):
            raise MemoryErrorVole(f"Invalid start address: {start_addr:#04x}")

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except FileNotFoundError:
            raise MemoryErrorVole(f"Program file not found: {filepath}")

        current_addr = start_addr
        first_loaded_addr = None

        for line_num, raw_line in enumerate(lines, start=1):
            for comment_char in ("#", ";"):
                if comment_char in raw_line:
                    raw_line = raw_line.split(comment_char, 1)[0]
            line = raw_line.strip()
            if not line:
                continue

            addr = current_addr
            instr_str = line

            if ":" in line:
                parts = line.split(":", 1)
                addr_str = parts[0].strip()
                instr_str = parts[1].strip()
                try:
                    addr = int(addr_str, 16)
                except ValueError:
                    raise MemoryErrorVole(f"Line {line_num}: Invalid hex address '{addr_str}'")
            elif len(line.split()) == 2:
                addr_str, instr_str = line.split()
                try:
                    addr = int(addr_str, 16)
                except ValueError:
                    raise MemoryErrorVole(f"Line {line_num}: Invalid hex address '{addr_str}'")

            instr_clean = instr_str.replace(" ", "")

            if len(instr_clean) != 4:
                raise MemoryErrorVole(
                    f"Line {line_num}: Instruction '{instr_str}' must be exactly 4 hex digits (2 bytes)."
                )
            try:
                int(instr_clean, 16)
            except ValueError:
                raise MemoryErrorVole(
                    f"Line {line_num}: Non-hexadecimal characters in instruction '{instr_str}'."
                )

            if addr < 0 or addr + 1 >= self.size:
                raise MemoryErrorVole(
                    f"Line {line_num}: Instruction at {addr:#04x} exceeds 256-byte memory limit."
                )

            high_byte = int(instr_clean[0:2], 16)
            low_byte = int(instr_clean[2:4], 16)

            self.write(addr, high_byte)
            self.write(addr + 1, low_byte)

            if first_loaded_addr is None:
                first_loaded_addr = addr

            current_addr = addr + 2

        return start_addr if first_loaded_addr is None else first_loaded_addr

    def dump(self) -> str:
        header = "     " + " ".join(f"{col:02X}" for col in range(16))
        rows = [header, "    " + "-" * 48]
        for row in range(16):
            base = row * 16
            vals = " ".join(f"{self.cells[base + col]:02X}" for col in range(16))
            rows.append(f"{base:02X} | {vals}")
        return "\n".join(rows)

