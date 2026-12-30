"""Disegna le figurine piatte della raccolta: contenitori (solo interfaccia, non hanno un modello) e attrezzi ancora fatti di blocchi. python figurine_raccolta.py -> 03_texture/interfaccia/T_Icona_*.png
Quando sacchetto, setaccio e rastrello avranno il modello vero, la loro figurina si rifa' da li' come cannuccia e pinzette (07_progetti/blender/interfaccia/icone.py)."""
from pathlib import Path
from PIL import Image, ImageDraw
import math
FUORI = Path(__file__).resolve().parents[3] / "03_texture/interfaccia"; S = 1024; K = S / 256
PANNO, SCURO, FILO, CUOIO, OTTONE, JUTA, LEGNO, FERRO = (178, 160, 126), (128, 111, 84), (92, 78, 58), (120, 78, 48), (206, 176, 104), (190, 152, 98), (150, 96, 56), (150, 150, 146)
def tela(): i = Image.new("RGBA", (S, S), (0, 0, 0, 0)); return i, ImageDraw.Draw(i)
def k(*v): return [x * K for x in v]
def tondo(d, b, r, c, bordo=FILO, w=4): d.rounded_rectangle(k(*b), r * K, c + (255,), bordo + (255,), int(w * K))
def poli(d, p, c, bordo=FILO, w=4): q = [(x * K, y * K) for x, y in p]; d.polygon(q, c + (255,)); d.line(q + [q[0], q[1]], bordo + (255,), int(w * K), "curve")
def linea(d, p, c, w): d.line([(x * K, y * K) for x, y in p], c + (255,), int(w * K), "curve"); [d.ellipse(k(x - w / 2, y - w / 2, x + w / 2, y + w / 2), c + (255,)) for x, y in (p[0], p[-1])]
def cuci(d, p, c=(224, 208, 172)):
    for (a, b), (e, f) in zip(p, p[1:]):
        n = max(1, int(math.hypot(e - a, f - b) / 9))
        for i in range(n): t, u = i / n, (i + .55) / n; d.line(k(a + (e - a) * t, b + (f - b) * t, a + (e - a) * u, b + (f - b) * u), c + (255,), int(2 * K))
def fibbia(d, x, y, l=18, h=16): tondo(d, (x - l / 2, y - h / 2, x + l / 2, y + h / 2), 3, OTTONE, w=3); d.rectangle(k(x - l / 2 + 5, y - 2, x + l / 2 - 5, y + 2), FILO + (255,))
def tasche(d):
    poli(d, [(58, 58), (198, 58), (190, 172), (128, 214), (66, 172)], PANNO); tondo(d, (48, 44, 208, 78), 8, SCURO); cuci(d, [(70, 90), (76, 166), (128, 200), (180, 166), (186, 90)]); fibbia(d, 128, 61, 14, 14)
def gilet(d):
    for s in (1, -1): f = lambda x: 128 + s * (x - 128); poli(d, [(f(92), 28), (f(122), 78), (f(122), 226), (f(46), 226), (f(46), 116), (f(62), 84), (f(64), 36)], PANNO); a, b = sorted((f(56), f(112))); tondo(d, (a, 158, b, 210), 6, SCURO, w=3); tondo(d, (a + 4, 104, b - 4, 142), 6, SCURO, w=3); cuci(d, [(a + 6, 168), (b - 6, 168)])
    for y in (100, 136, 172, 208): d.ellipse(k(123, y - 5, 133, y + 5), OTTONE + (255,))
def marsupio(d):
    linea(d, [(14, 96), (60, 104), (196, 104), (242, 96)], CUOIO, 16); poli(d, [(48, 88), (208, 88), (214, 140), (188, 186), (68, 186), (42, 140)], PANNO); poli(d, [(48, 88), (208, 88), (202, 122), (128, 140), (54, 122)], SCURO); fibbia(d, 128, 134, 22, 20); cuci(d, [(58, 142), (78, 174), (178, 174), (198, 142)])
def zaino(d, g=False):
    d.arc(k(98, 10, 158, 70), 180, 360, FILO + (255,), int(8 * K))
    if g: tondo(d, (52, 18, 204, 58), 19, JUTA); [d.line(k(x, 19, x, 57), CUOIO + (255,), int(7 * K)) for x in (88, 168)]
    a, b = (34, 222) if g else (56, 200); y = 52 if g else 38
    for s in (a - 14, b - 12): tondo(d, (s, 128, s + 26, 212), 9, SCURO)
    tondo(d, (a, y, b, 232), 28, PANNO); tondo(d, (a, y, b, y + 74), 26, SCURO); tondo(d, (a + 22, 150, b - 22, 218), 10, SCURO, w=3); cuci(d, [(a + 30, 162), (b - 30, 162)])
    for x in (a + 38, b - 38): d.line(k(x, y + 50, x, y + 98), CUOIO + (255,), int(10 * K)); fibbia(d, x, y + 82)
def sacchetto(d):
    poli(d, [(98, 92), (60, 132), (46, 184), (66, 226), (128, 234), (190, 226), (210, 184), (196, 132), (158, 92)], JUTA); poli(d, [(98, 88), (78, 40), (104, 52), (128, 34), (152, 52), (178, 40), (158, 88)], JUTA); tondo(d, (90, 80, 166, 98), 8, CUOIO, w=3)
    for x in (84, 110, 146, 172): d.line(k(x, 134, x + (x - 128) * .18, 212), (164, 126, 78, 255), int(3 * K))
def setaccio(d):
    linea(d, [(168, 168), (232, 232)], LEGNO, 20); d.ellipse(k(22, 22, 194, 194), LEGNO + (255,), FILO + (255,), int(4 * K)); d.ellipse(k(42, 42, 174, 174), (58, 50, 40, 255), FILO + (255,), int(3 * K))
    for i in range(-4, 5): q = i * 14; l = math.sqrt(max(0, 63 ** 2 - q * q)); d.line(k(108 + q, 108 - l, 108 + q, 108 + l), FERRO + (255,), int(3 * K)); d.line(k(108 - l, 108 + q, 108 + l, 108 + q), FERRO + (255,), int(3 * K))
def rastrello(d):
    linea(d, [(222, 26), (92, 170)], LEGNO, 14); a, b = (42, 122), (146, 216); linea(d, [a, b], FERRO, 13)
    for i in range(7): t = i / 6; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; linea(d, [(x, y), (x - 24, y + 27)], FERRO, 6)
def borraccia(d):
    tondo(d, (104, 22, 152, 62), 6, FERRO); d.line(k(104, 36, 152, 36), FILO + (255,), int(3 * K)); tondo(d, (58, 54, 198, 234), 52, (168, 172, 168)); d.arc(k(76, 74, 180, 214), 150, 250, (220, 224, 220, 255), int(8 * K)); tondo(d, (56, 118, 200, 146), 4, CUOIO, w=3); fibbia(d, 128, 132, 24, 22)
for n, f in dict(tasche=tasche, gilet=gilet, marsupio=marsupio, zaino=zaino, zaino_grande=lambda d: zaino(d, True), sacchetto=sacchetto, setaccio=setaccio, rastrello=rastrello, borraccia=borraccia).items():
    i, d = tela(); f(d); i.resize((256, 256), Image.LANCZOS).save(FUORI / f"T_Icona_{n}.png")
print("figurine in", FUORI)
