"""Foglio per l'ok del 2026-12-30: macchinetta a quattro ripiani, sacchetto, setaccio, rastrello. uv run --with pillow python foglio_raccolta.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Q = Path(__file__).resolve().parent; G = Q.parents[2]; M = Q / "controlli_texture"; F = lambda s: ImageFont.truetype(str(G.parent / "_libreria/font/Roboto-BoldCondensed.ttf"), s)
A = lambda p: Image.open(p).convert("RGB"); f = lambda i, h: i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
b = f(A(M / "vetrina_menu.png"), 1200); H = 620; Z = b.width // 3 - 14
def riquadro(p): i = A(p); k = max(Z / i.width, H / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - Z) // 2, (i.height - H) // 2; return i.crop((x, y, x + Z, y + H))
righe = [[("sacchetto/render/ok_davanti.png", "SACCHETTO"), ("setaccio/render/ok_davanti.png", "SETACCIO"), ("rastrello/render/ok_testa.png", "RASTRELLO, LA TESTA")], [("sacchetto/render/ok_bocca.png", "SACCHETTO, LA BOCCA"), ("setaccio/render/ok_vicino.png", "SETACCIO DA VICINO"), ("rastrello/render/ok_intero.png", "RASTRELLO INTERO")]]
o = Image.new("RGB", (b.width, 70 + 1200 + 2 * (60 + H) + 10), (24, 22, 20)); g = ImageDraw.Draw(o); o.paste(b, (0, 70)); g.text((20, 14), "LA MACCHINETTA A QUATTRO RIPIANI, OGGETTI DIVISI PER USO", fill="white", font=F(40)); y = 1270
for r in righe:
    for k, (p, t) in enumerate(r): x = k * (Z + 21); g.text((x + 10, y + 10), t, fill="white", font=F(34)); o.paste(riquadro(Q.parent / p), (x, y + 60))
    y += 60 + H
o.save(M / "foglio_raccolta.jpg", quality=92); print(o.size)
