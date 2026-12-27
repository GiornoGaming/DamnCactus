"""Foglio dell'aspiraspine accanto al disegno: controlli/foglio_attrezzi4.jpg."""
from PIL import Image
D = Image.open('../../01_concept/props/attrezzi_fila_it01.png').convert('RGB'); h = 1000; C = 'attrezzi/controlli/'
def r(i): return i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
f = [r(D.crop((1560, 530, 2130, 1230))), r(Image.open(C + 'telo4_vicino.png').convert('RGB')), r(Image.open(C + 'telo4.png').convert('RGB'))]
o = Image.new('RGB', (sum(i.width for i in f) + 40, h), (30, 30, 30)); x = 0
for i in f: o.paste(i, (x, 0)); x += i.width + 20
o.save(C + 'foglio_attrezzi4.jpg', quality=92)
