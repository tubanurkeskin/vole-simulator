def _decode_float8(byte_val):
    sign = -1 if (byte_val & 0x80) else 1
    exp = ((byte_val >> 4) & 0x07) - 3
    mant = (byte_val & 0x0F) / 16.0
    return sign * mant * (2 ** exp)


def _encode_float8(val):
    if val == 0.0:
        return 0x00
    sign_bit = 0x80 if val < 0 else 0x00
    val = abs(val)
    exp = 0
    while val >= 1.0 and exp < 4:
        val /= 2.0
        exp += 1
    while val < 0.5 and exp > -3:
        val *= 2.0
        exp -= 1
    mant = int(round(val * 16.0))
    if mant >= 16:
        mant >>= 1
        exp += 1
    if exp > 4:
        exp = 4
        mant = 15
    elif exp < -3:
        return 0x00
    return sign_bit | ((exp + 3) << 4) | (mant & 0x0F)

def run_cpu(memory, start_pc=0, trace=False):
    registers = [0] * 16   # R0'dan RF'ye 16 yazmaç
    pc = start_pc          # Program sayacı (varsayılan 00)
    steps=0
    ciktilar = []
    while True:
        if steps>=1000:
            durma_mesaji = f"Steps limit reached at PC={pc:02X}"
            break
        steps += 1
        current_pc = pc                     # Durulan adresi raporlamak için
        byte1 = memory[pc]                  # İlk bayt
        byte2 = memory[(pc + 1) & 0xFF]     # İkinci bayt
        ir = (byte1 << 8) | byte2           # 2 baytı birleştir (IR)

        pc = (pc + 2) & 0xFF                # Komut çalışmadan önce PC'yi 2 artır[span_1](start_span)[span_1](end_span)
        opcode = (ir >> 12) & 0xF           # İşlem kodu (1. basamak)[span_2](start_span)[span_2](end_span)
        r = (ir >> 8) & 0xF                 # R yazmacı (2. basamak)[span_3](start_span)[span_3](end_span)
        s = (ir >> 4) & 0xF                 # S yazmacı (3. basamak)[span_4](start_span)[span_4](end_span)
        t = ir & 0xF                        # T yazmacı (4. basamak)[span_5](start_span)[span_5](end_span)
        xy = ir & 0xFF                      # XY adresi (son 2 basamak)[span_6](start_span)[span_6](end_span)

        if opcode == 0xC:                   # HALT: programı durdur[span_7](start_span)[span_7](end_span)
            durma_mesaji = f"HALT at PC={current_pc:02X}"
            break
        elif opcode == 0x0:                 # Geçersiz işlem kodu[span_8](start_span)[span_8](end_span)
            durma_mesaji = f"INVALID INSTRUCTION at PC={current_pc:02X}"
            break
        elif opcode == 0x1:
            registers[r] = memory[xy]
        elif opcode == 0x2:
            registers[r] = xy
        elif opcode == 0x3:
            memory[xy] = registers[r]
        elif opcode == 0xD:
            registers[r] = memory[registers[t]]
        elif opcode == 0xE:
            memory[registers[t]] = registers[r]
        elif opcode == 0xF:
            if t == 0:
                ciktilar.append(f"{registers[r]:02X}")
            elif t == 1:
                deger = registers[r]
                ciktilar.append(str(deger - 256 if deger >= 128 else deger))
            elif t == 2:
                ciktilar.append(chr(registers[r]))   
        elif opcode == 0x4:                 # MOVE: R yazmacını S'ye kopyala[span_9](start_span)[span_9](end_span)
            registers[s] = registers[r]
        elif opcode == 0x6:
                     registers[r] = _encode_float8(
                         _decode_float8(registers[s]) + _decode_float8(registers[t])
                     )
        elif opcode == 0x7:                 # OR: S | T -> R[span_10](start_span)[span_10](end_span)
            registers[r] = registers[s] | registers[t]
        elif opcode == 0x8:                 # AND: S & T -> R[span_11](start_span)[span_11](end_span)
            registers[r] = registers[s] & registers[t]
        elif opcode == 0x9:                 # XOR: S ^ T -> R[span_12](start_span)[span_12](end_span)
            registers[r] = registers[s] ^ registers[t]
        elif opcode == 0x5:
            val_s = registers[s]
            val_t= registers [t]
            res= (val_s + val_t)& 0xFF
            registers[r]=res
            #tasıma overflow kontrolu
            if ((val_s ^ res)&(val_t ^ res)& 0x80) !=0:
                print(f"OVERFLOW at PC={current_pc:02X}")
        elif opcode == 0xA:   
            shift= t& 7
            val= registers[r]
            registers[r]=((val>>shift)| (val<<(8-shift)))&0xFF    
        elif opcode == 0xB:
            if registers[r] == registers[0]:
                pc = xy

        if trace:
            reg_str = " ".join(f"R{i:X}:{registers[i]:02X}" for i in range(16))
            print(f"[TRACE] PC={current_pc:02X} IR={ir:04X} | {reg_str}")

    return ciktilar, durma_mesaji, registers

if __name__ == "__main__":
    test_bellek = [0] * 256
    test_bellek[0] = 0xC0
    test_bellek[1] = 0x00
    run_cpu(test_bellek)


        




