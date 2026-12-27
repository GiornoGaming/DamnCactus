"""Un foglio solo dalle foto di piu' attrezzi: python unisci.py <uscita.jpg> <foto> ..."""
import sys
from PIL import Image
f = [Image.open(p).convert("RGB") for p in sys.argv[2:]]; f = [i.resize((round(i.width * 760 / i.height), 760), Image.LANCZOS) for i in f]; r = [f[i:i + 3] for i in range(0, len(f), 3)]
o = Image.new("RGB", (max(sum(i.width + 8 for i in q) for q in r), 768 * len(r)), (30, 30, 30))
for y, q in enumerate(r):
    x = 0
    for i in q: o.paste(i, (x, y * 768)); x += i.width + 8
o.save(sys.argv[1], quality=90)
