"""Foto in una striscia sola: striscia.py uscita.jpg altezza foto[@x0,y0,x1,y1] ..."""
import sys
from PIL import Image
h = int(sys.argv[2]); I = []
for a in sys.argv[3:]:
    p, _, t = a.partition("@"); i = Image.open(p).convert("RGB"); i = i.crop(tuple(map(int, t.split(",")))) if t else i; I.append(i.resize((round(i.width * h / i.height), h), Image.LANCZOS))
o = Image.new("RGB", (sum(i.width + 10 for i in I) - 10, h), (30, 30, 30)); x = 0
for i in I: o.paste(i, (x, 0)); x += i.width + 10
o.save(sys.argv[1], quality=91); print(o.size)
