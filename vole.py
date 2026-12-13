import argparse
import re
from memory import yukle
from cpu import run_cpu

parser = argparse.ArgumentParser()
parser.add_argument("dosya_adi")
parser.add_argument("--start", default="00")
parser.add_argument("--trace", action="store_true")
ayarlar = parser.parse_args()
if not re.fullmatch(r"[0-9A-Fa-f]{2}", ayarlar.start):
    parser.error("--start için 00 ile FF arasında iki haneli bir adres girin.")
start_pc = int(ayarlar.start, 16)
try:
    memory, hatalar = yukle(ayarlar.dosya_adi)
except (OSError, UnicodeError) as hata:
    parser.exit(1, f"Dosya okunamadı: {hata}\n")
if hatalar:
    for numara in hatalar:
        print(f"Hatalı satır: {numara}")
    raise SystemExit(1)
ilk_bellek = memory.copy()
ciktilar, durma_mesaji, registers = run_cpu(memory, start_pc=start_pc)
for satir in ciktilar:
    print(satir)
print(durma_mesaji)
for numara, deger in enumerate(registers):
    print(f"R{numara:X} = {deger:02X}")
for adres, ilk_deger in enumerate(ilk_bellek):
    if memory[adres] != ilk_deger:
        print(f"Bellek[{adres:02X}] = {memory[adres]:02X}")
