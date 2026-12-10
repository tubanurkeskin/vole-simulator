memory = [0] * 256

with open("ornek.txt", encoding="utf-8") as dosya:
    for satir_no, satir in enumerate(dosya, start=1):
       satir = satir.split(";", 1)[0].strip()
       if not satir:
            continue
       adres, deger = satir.strip().split(":", 1)
       deger = deger.strip()
       if len(deger) == 2:
           memory[int(adres, 16)] = int(deger.strip(), 16)
       elif len(deger) == 4:
            memory[int(adres, 16)] = int(deger[:2], 16)
            memory[int(adres, 16) + 1] = int(deger[2:], 16)
           
