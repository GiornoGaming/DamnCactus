"""Fogli del terzo gruppo accanto al disegno: controlli/foglio_attrezzi3a.jpg (rullo, epilatore), foglio_attrezzi3b.jpg (rasoio)."""
from PIL import Image
D = Image.open('../../01_concept/props/attrezzi_fila_it01.png').convert('RGB'); h = 1000; C = 'attrezzi/controlli/'
def r(i): return i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
def riga(f, n):
    o = Image.new('RGB', (sum(i.width for i in f) + 20 * (len(f) - 1), h), (30, 30, 30)); x = 0
    for i in f: o.paste(i, (x, 0)); x += i.width + 20
    o.save(C + n, quality=92)
A = lambda n: r(Image.open(C + n).convert('RGB'))
riga([r(D.crop((1090, 620, 1620, 1190))), A('telo3_vicino.png')], 'foglio_attrezzi3a.jpg')
riga([r(D.crop((1985, 640, 2290, 1200))), A('telo3_rasoio.png'), A('telo3.png')], 'foglio_attrezzi3b.jpg')
