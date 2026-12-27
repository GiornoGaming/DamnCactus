"""Mangianastri portatile del 1987, dal disegno ritrovamenti_konver_it01: piatto, verde oliva spento, griglia in alto, cassetta in vista (lo sportellino ha perso il vetro), sei tasti davanti con il primo rosso, un adesivo a strisce del circo.
Misure in decimi di millimetro; 26 x 16 x 5,4 cm. Appoggiato: fondo a z = 0, i tasti verso -Y. Parti: le due bobine (girano), il tasto per ascoltare (si abbassa)."""
OL, NE, GR, TA, RO, CS, BO, ET, AD, AC, GO = (MAT[k] for k in ("Oliva", "Nero", "Griglia", "Tasti", "Rosso", "Cassetta", "Bobine", "Etichetta", "Adesivo", "Acciaio", "Gomma"))
W, F, H = 1300, 800, 470
def Q(x, a, z): return P(x, a, Y0 - z)
def scende(a): return 34 * (a + F) / (2 * F)      # il coperchio e' inclinato verso chi ascolta
def rett(x0, x1, a0, a1, r, n=4): return smussa([(x0, a0, r), (x1, a0, r), (x1, a1, r), (x0, a1, r)], n)
def blocco(nome, x0, x1, a0, a1, z0, z1, mat, r=20, sm_=10, pend=0, **k):
    """scatola con gli angoli tondi e lo spigolo alto morbido; pend = quanto scende davanti"""
    R = []
    for z, d in ((z0, 0), (z1 - sm_, 0), (z1 - sm_ * .3, sm_ * .3), (z1, sm_)): R.append([Q(x, a, z - (pend * (a - a0) / (a1 - a0) if z > z0 else 0)) for x, a in rett(x0 + d, x1 - d, a0 + d, a1 - d, max(4, r - d))])
    return giri(nome, R, mat, micro=1.2, ang=40, **k)
def foro(ob, x0, x1, a0, a1, z0, z1, r=14): scava(ob, [[Q(x, a, z) for x, a in rett(x0, x1, a0, a1, r)] for z in (z0, z1)])
def corpo():
    R = [[Q(x, a, z) for x, a in rett(-W + d, W - d, -F + d, F - d, 90 - d * .6, 6)] for z, d in ((14, 46), (22, 24), (44, 8), (70, 0), (238, 0), (246, 6), (250, 14))]; giri("fondo", R, NE, micro=1.4, ang=40)
    R = [[Q(x, a, z - (scende(a) if z > 300 else 0)) for x, a in rett(-W + d, W - d, -F + d, F - d, 90 - d * .6, 6)] for z, d in ((240, 14), (252, 6), (262, 0), (H - 60, 4), (H - 26, 16), (H - 8, 38), (H, 72), (H, 92))]; c = giri("guscio", R, OL, micro=1.6, ang=40)
    foro(c, -1130, 730, 486, 900, 330, 700, 10); foro(c, -640, 640, -70, 400, 352, 700, 26); foro(c, -1140, 1140, -712, -150, 436, 700, 34)
    foro(c, 830, 1130, 520, 640, 420, 700, 40)
    blocco("griglia_fondo", -1136, 1136, -708, -154, 426, 440, NE, 30, 3); bb = []
    for i in range(15): a = -690 + i * 37.4; bb.append(blocco(f"st{i}", -1132, 1132, a, a + 19, 436, 464 + 1.5 * sin(i * 2.1), GR, 6, 5))
    fondi("griglia", bb); blocco("traversa", -30, 30, -708, -154, 438, 468, GR, 8, 5)
    fondi("piedini", [tornio(f"pi{x}{a}", [(0, 0), (60, 0), (68, 6), (68, 20)], Q(x * 1090, a * 610, 0), SU, GO, seg=14, micro=1) for x in (-1, 1) for a in (-1, 1)])
    tornio("volume", [(0, -8), (128, -8), (128, 34), (118, 44), (0, 44)], Q(W - 92, -420, 352), X, NE, seg=36, micro=1.4); fondi("volume_tacche", [blocco(f"vt{i}", W - 74, W - 52, -420 + 131 * cos(t) - 5, -420 + 131 * cos(t) + 5, 352 + 131 * sin(t) - 6, 352 + 131 * sin(t) + 5, NE, 2, 1) for i in range(20) for t in [2 * pi * i / 20]])
    fondi("microfono", [tornio(f"mi{i}{j}", [(0, 0), (9, 0), (9, 7), (0, 8)], Q(870 + i * 44, 556 + j * 44, 416), SU, AC, seg=8, micro=.5) for i in range(6) for j in range(2)])
    fondi("viti", [tornio(f"vi{x}{a}", [(0, 0), (22, 0), (20, 5), (0, 7)], Q(x, a, H - 1 - scende(a)), SU, AC, seg=12, micro=.6) for x, a in ((-1190, -640), (1190, -640), (1190, 640), (-1190, 640))])
def cassetta():
    blocco("vano", -634, 634, -64, 394, 340, 362, NE, 22, 3); c = blocco("nastro_corpo", -500, 500, -20, 318, 360, 432, CS, 18, 8); foro(c, -150, 150, 90, 190, 410, 600, 16)
    for x in (-212, 212): scava(c, [[Q(x + 62 * cos(t), 140 + 62 * sin(t), z) for t in [2 * pi * i / 20 for i in range(20)]] for z in (380, 600)])
    e = blocco("etichetta", -452, 452, 0, 262, 428, 434.5, ET, 14, 1.5); foro(e, -300, 300, 70, 212, 300, 600, 40); blocco("nastro_orlo", -330, 330, 262, 318, 428, 440, CS, 10, 4)
    for x in (-108, 108): tornio(f"matassa{x}", [(0, 0), (46 if x > 0 else 66, 0), (46 if x > 0 else 66, 6), (0, 6)], Q(x * .9, 140, 408), SU, NE, seg=20, micro=.6)
def bobine():
    for n_, x in (("bobina_l", -212), ("bobina_r", 212)):
        pz = [tornio(n_ + "a", [(30, -2), (56, -2), (56, 44), (52, 48), (34, 48), (30, 44), (30, -2)], Q(x, 140, 384), SU, BO, seg=24, micro=.8)]
        for i in range(6): t = 2 * pi * i / 6; u, v = Vector((cos(t), sin(t))), Vector((-sin(t), cos(t))); pz.append(giri(f"{n_}d{i}", [[Q(x + u.x * r + v.x * s, 140 + u.y * r + v.y * s, z) for r, s in ((14, -5), (34, -6), (34, 6), (14, 5))] for z in (386, 428)], BO, micro=.6))
        fondi(n_, pz)
def tasti():
    x0 = -1118; l = 302
    for i in range(6):
        a = x0 + i * l + 8; ob = blocco(["tasto_registra", "tasto_play", "tasto_indietro", "tasto_avanti", "tasto_stop", "tasto_pausa"][i], a, a + l - 18, 500, 792, 330, 428 - (6 if i == 4 else 0) + 2 * sin(i * 3), RO if i == 0 else TA, 14, 9, pend=44)
        blocco(f"orlo{i}", a + 24, a + l - 42, 520, 536, 418, 432, TA if i else RO, 5, 3)
def adesivo():
    n = 14; g = lambda u, v: Q(700 + 340 * u + 70 * v, 20 + 300 * v - 60 * u, H - scende(20 + 300 * v - 60 * u) - .4 + (9 * max(0, u + v - 1.55) ** 1.4 * 10)); R = []
    for h_ in (0, 2.2): R.append([g(u, v) + SU * h_ for u, v in [(i / n, 0) for i in range(n)] + [(1, i / n) for i in range(n)] + [(1 - i / n, 1) for i in range(n)] + [(0, 1 - i / n) for i in range(n)]])
    giri("adesivo", R, AD, micro=.3)
def tutto():
    corpo(); cassetta(); bobine(); tasti(); adesivo()
