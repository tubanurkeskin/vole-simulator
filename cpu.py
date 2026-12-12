def run_cpu(memory, start_pc=0):
    registers = [0] * 16   # R0'dan RF'ye 16 yazmaç (hepsi başta 0)
    pc = start_pc          # Başlangıç adresi (varsayılan 00)

    while True:
        current_pc = pc                     # Durursak hangi adreste durduğumuzu bilmek için
        byte1 = memory[pc]                  # İlk bayt (örneğin C0)
        byte2 = memory[(pc + 1) & 0xFF]     # İkinci bayt (örneğin 00)
        ir = (byte1 << 8) | byte2           # İki baytı birleştirip 4 basamaklı komut yapıyoruz

        pc = (pc + 2) & 0xFF                # Komutu çalıştırmadan önce PC'yi 2 ilerletiyoruz[span_0](start_span)[span_0](end_span)
        opcode = (ir >> 12) & 0xF           # İlk basamağı (işlem kodunu) alıyoruz[span_1](start_span)[span_1](end_span)

        if opcode == 0xC:                   # C komutu gelirse dur (HALT)[span_2](start_span)[span_2](end_span)
            print(f"HALT at PC={current_pc:02X}")
            break


if __name__ == "__main__":
    test_bellek = [0] * 256
    test_bellek[0] = 0xC0
    test_bellek[1] = 0x00
    run_cpu(test_bellek)
