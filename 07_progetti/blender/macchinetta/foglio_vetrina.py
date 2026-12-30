"""Foglio per l'ok: la vetrina piena, il disegno, la macchinetta intera, il tubo e la borraccia. uv run --with pillow python foglio_vetrina.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Q = Path(__file__).resolve().parent; G = Q.parents[2]; M = Q / "controlli_texture"; F = lambda s: ImageFont.truetype(str(G.parent / "_libreria/font/Roboto-BoldCondensed.ttf"), s)
A = lambda p: Image.open(p).convert("RGB"); f = lambda i, h: i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
b = f(A(M / "vetrina_menu.png"), 1200); H = 480
giu = [(A(G / "01_concept/ui/macchinetta_vetrina_it01.png"), "IL DISEGNO"), (A(M / "vetrina_intera.png").crop((300, 130, 1240, 1120)), "IMBUTO DI LATO"), (A(M / "vetrina_tubo_sotto.png").crop((250, 0, 1150, 1000)), "IL TUBO NUOVO"), (A(Q.parent / "borraccia/controlli_texture/p_tre_quarti.png").crop((300, 150, 900, 1050)), "LA BORRACCIA")]
giu = [(f(i, H), t) for i, t in giu]; o = Image.new("RGB", (b.width, 60 + 1200 + 60 + H), (24, 22, 20)); g = ImageDraw.Draw(o); o.paste(b, (0, 60)); g.text((20, 10), "LA MACCHINETTA NUOVA, CON GLI OGGETTI VERI DENTRO", fill="white", font=F(38))
k = (b.width - sum(i.width for i, _ in giu)) / 3; x = 0
for i, t in giu: o.paste(i, (round(x), 1320)); g.text((x + 10, 1270), t, fill="white", font=F(34)); x += i.width + k
o.save(M / "foglio_vetrina.jpg", quality=92); print(o.size, round(k))
