"""Pinza da barbecue arrugginita, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 30 cm, a misura della mano del gioco (22 cm). In piedi: la curva a U a z = 0, le palette in alto.
Una curva ferma e due bracci (parti mobili: si stringono di 3,4 gradi l'uno), ognuno con paletta dentata, guancia di legno e due rivetti."""
FE, LE = MAT["Ferro"], MAT["Legno"]; NV = 7
def Q(x, a, z): return P(x, a, Y0 - z)
def interp(tab, z):
    k = max(0, min(len(tab) - 2, next((i for i in range(len(tab) - 1) if tab[i + 1][0] >= z), len(tab) - 2))); p = [tab[max(0, min(len(tab) - 1, i))] for i in (k - 1, k, k + 1, k + 2)]; h = p[2][0] - p[1][0]; t = max(0, min(1, (z - p[1][0]) / h)); o = []
    for j in range(1, len(tab[0])):
        m1 = (p[2][j] - p[0][j]) / max(1e-6, p[2][0] - p[0][0]) * h; m2 = (p[3][j] - p[1][j]) / max(1e-6, p[3][0] - p[1][0]) * h
        o.append((2 * t ** 3 - 3 * t * t + 1) * p[1][j] + (t ** 3 - 2 * t * t + t) * m1 + (-2 * t ** 3 + 3 * t * t) * p[2][j] + (t ** 3 - t * t) * m2)
    return o
RU, ZG = 172, 200      # raggio della U, quota dove finisce la curva
# z: distanza dal centro, mezza larghezza, quanto i bordi piegano verso l'altro braccio
BR = [(150, 170, 128, 0), (300, 178, 128, 0), (800, 212, 124, 0), (1500, 258, 120, 0), (2050, 286, 116, 0), (2280, 292, 118, 6), (2380, 293, 150, 34), (2520, 292, 172, 58), (2700, 284, 170, 66), (2860, 268, 142, 60), (2960, 250, 96, 40), (3000, 240, 58, 24)]
SP = 30
def braccio(nome, s):
    zz = [150, 158, 230, 400, 700, 1000, 1300, 1600, 1850, 2050, 2180, 2280, 2330, 2380, 2420]; den = 6; pz = 82; z0 = 2440
    dent = {}      # smerlo: ogni dente sale piano e torna di scatto
    for k in range(den):
        for t, e in ((0, 0), (.30, 20), (.62, 24), (.86, 4)): zz.append(z0 + pz * (k + t)); dent[zz[-1]] = e
    zz += [2945, 2972, 2992, 3000]; R = []
    for z in zz:
        x, w, cu = interp(BR, z); x1, x0 = interp(BR, min(3000, z + 5))[0], interp(BR, max(150, z - 5))[0]; t = Vector((x1 - x0, 0, min(3000, z + 5) - max(150, z - 5))).normalized(); n = Vector((t.z, 0, -t.x)); c = Vector((x, 0, z)); e = dent.get(z, 0)
        fuori, dentro = [], []
        for j in range(NV):
            v = 2 * j / (NV - 1) - 1; k = abs(v) ** 2.2; giu = cu * k + (e if j in (0, NV - 1) else 0); a = w * v * (1 - .10 * k * (cu > 1))
            fuori.append((c + n * (SP / 2 - giu), a)); dentro.append((c + n * (-SP / 2 - giu), a * (1 if cu < 1 else 1 - (SP * .35 / w) * abs(v))))
        R.append([Q(s * p.x, a, p.z) for p, a in fuori + dentro[::-1]])
    n = 2 * NV; v = [p for r in R for p in r]; f, iso = [], []
    for a in range(len(R) - 1):
        for i in range(n): f.append((a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i)); iso.append((1 if i < NV - 1 else 2 if i == NV - 1 else 3 if i < n - 1 else 4, 0))
    f += [tuple(range(n)), tuple((len(R) - 1) * n + i for i in range(n))]; iso += [(5, 0), (6, 0)]
    oggetto(nome, v, f, FE, isole=iso, micro=3, ang=38)
def curva():
    """Lama piegata a U: entra di poco nei due bracci, un filo piu' stretta e sottile di loro."""
    R = []; pp = [(-interp(BR, ZG + 40)[0], ZG + 40, 0)] + [(-RU * cos(g), RU + 15 - RU * sin(g), g) for g in [pi * k / 14 for k in range(15)]] + [(interp(BR, ZG + 40)[0], ZG + 40, pi)]; h = SP / 2 - 1.5
    for x, z, g in pp:
        n = Vector((-cos(g), 0, -sin(g))); c = Vector((x, 0, z)); R.append([Q(p.x, a, p.z) for u, a in ((h, -125.5), (h, 125.5), (-h, 125.5), (-h, -125.5)) for p in [c + n * u]])
    n = 4; v = [p for r in R for p in r]; f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(R) - 1) for i in range(n)]; iso = [(i + 1, 0) for a in range(len(R) - 1) for i in range(n)]
    f += [(0, 1, 2, 3), tuple((len(R) - 1) * n + i for i in range(n))]; iso += [(5, 0), (6, 0)]; oggetto("curva", v, f, FE, isole=iso, micro=3, ang=38)
def guancia(nome, s):
    """Legno: segue il braccio da fuori, capi tondi, dorso bombato."""
    ZA, ZB = 370, 1640; R = []; quote = [(0, .62), (.006, .78), (.022, .92), (.05, 1), (.16, 1.0), (.32, .97), (.5, .95), (.68, .98), (.84, 1.0), (.95, 1), (.978, .92), (.994, .78), (1, .62)]
    for t, q in quote:
        z = ZA + (ZB - ZA) * t; x = interp(BR, z)[0]; n = Vector((.999, 0, -.066)); c = Vector((x, 0, z)) + n * (SP / 2 - 1); W, H = 122 * (.55 + .45 * q), 84 * q * (1 + .05 * sin(t * 9))
        sez = smussa([(0, -W, 0), (H, -W, min(44, H * .5)), (H, W, min(44, H * .5)), (0, W, 0)], 4); R.append([Q(s * p.x, a, p.z) for u, a in sez for p in [c + n * u]])
    giri(nome, R, LE, micro=2, ang=62)
def rivetto(nome, s, z):
    x = interp(BR, z)[0] + SP / 2 - 1 + 84 * .96; n = Vector((s * .998, 0, -.066)); o = Q(s * x, 0, z) - n * 8
    tornio(nome, [(30, 0), (30, 9), (25, 15), (14, 19), (0, 20)], o, n, FE, seg=14, micro=1)
def tutto():
    curva()
    for l, s in (("dx", 1), ("sx", -1)):
        braccio("braccio_" + l, s); guancia("guancia_" + l, s)
        for k, z in enumerate((560, 1450)): rivetto(f"rivetto_{l}_{k + 1}", s, z)
