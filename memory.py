def yukle(dosya_adi):
    memory = [0] * 256
    hatalar = []

    with open(dosya_adi, encoding="utf-8") as dosya:
        for satir_no, satir in enumerate(dosya, start=1):
           satir = satir.split(";", 1)[0].strip()
           if not satir:
                continue
           if ":" not in satir:
                hatalar.append(satir_no)
                continue
           adres, deger = satir.strip().split(":", 1)
           deger = deger.strip()
           if len(adres.strip()) != 2 or len(deger) not in (2, 4):
                hatalar.append(satir_no)
                continue
           if any(karakter not in "0123456789ABCDEFabcdef" for karakter in adres.strip() + deger):
                hatalar.append(satir_no)
                continue
           if len(deger) == 4 and int(adres, 16) == 0xFF:
                hatalar.append(satir_no)
                continue
           if len(deger) == 2:
                memory[int(adres, 16)] = int(deger.strip(), 16)
           elif len(deger) == 4:
                memory[int(adres, 16)] = int(deger[:2], 16)
                memory[int(adres, 16) + 1] = int(deger[2:], 16)
    return memory, hatalar

               
