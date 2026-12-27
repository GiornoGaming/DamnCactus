"""Coltellino a serramanico, dal disegno macchinetta_it01 (vetrina). Misure in decimi di millimetro; 25 cm aperto, come nel disegno rispetto alle pinzette. In piedi: fondo del manico a z = 0, punta in alto, filo verso +X.
Due guance di legno scuro scheggiate sopra un legno chiaro, ghiera d'acciaio, due cartelle, molla sul dorso, lama che gira di 180 gradi e rientra nel manico: per questo e' un po' piu' stretta che nel disegno."""
AC, LA, LE, CH = MAT["Acciaio"], MAT["Lama"], MAT["Legno"], MAT["Chiaro"]
def Q(x, a, z): return P(x, a, Y0 - z)
def inter(tab, z):
    if z <= tab[0][0]: return tab[0][1:]
    for p, q in zip(tab, tab[1:]):
        if z <= q[0]: t = (z - p[0]) / (q[0] - p[0]); t = t * t * (3 - 2 * t); return tuple(a + (b - a) * t for a, b in zip(p[1:], q[1:]))
    return tab[-1][1:]
PX, PZ = 15, 1275      # perno
XS = [(0, -122), (880, -122), (1090, -134), (1400, -134)]; XO = [(0, 126), (300, 151), (700, 150), (960, 118), (1090, 112), (1400, 114)]
def bordo(z, d=0):
    arco = lambda R: R - math.sqrt(max(0, (R - d) ** 2 - (R - z) ** 2)) if z < R else d
    return inter(XS, z)[0] + arco(110), inter(XO, z)[0] - arco(120)
cima = lambda v: 1372 - 26 * abs(v) ** 3 - (16 * v ** 2 if v > 0 else 0)
def profilo(d=0):
    zz = [d + .6, d + 3, d + 8, d + 16, 28, 42, 60, 82, 108, 135, 180, 300, 420, 560, 700, 780, 860, 930, 1000, 1090, 1200, 1318]; sx, dx = zip(*[bordo(z, d) for z in zz]); vv = [-1, -.96, -.8, -.5, 0, .5, .8, .96, 1]; a, b = bordo(1340, d)
    return list(zip(dx, zz)) + [(a + (b - a) * (v + 1) / 2, cima(v) - 6 - d) for v in vv[::-1]] + list(zip(sx, zz))[::-1]
def guscio_(nome, s, giri_, mat, vv, d, h, base=23, **k):
    """Mezza guancia bombata sopra la cartella: ogni giro e' (z oppure funzione di v, quota dell'altezza, rientro in piu')."""
    R = []
    for z, q, e in giri_:
        zf = z if callable(z) else (lambda v, z=z: z); fuori, dentro = [], []
        for v in vv:
            zv = zf(v); a, b = bordo(zv, d + e); x = (a + b) / 2 + (b - a) / 2 * v; al = 24 + h * q * (1 - .20 * v * v - .34 * abs(v) ** 9); fuori.append(Q(x, s * al, zv)); dentro.append(Q(x, s * base, zv))
        R.append(fuori + dentro[::-1])
    return giri(nome, R, mat, **k)
V0 = [-1, -.97, -.90, -.8, -.6, -.35, 0, .35, .6, .8, .90, .97, 1]
ROTTO = {1: [(-1, 392), (-.97, 386), (-.88, 372), (-.74, 380), (-.60, 352), (-.44, 340), (-.30, 346), (-.14, 318), (.02, 300), (.18, 306), (.32, 284), (.385, 291), (.45, 424), (.515, 279), (.60, 262), (.74, 268), (.88, 244), (.97, 232), (1, 236)],
         -1: [(-1, 176), (-.97, 180), (-.88, 172), (-.74, 190), (-.60, 184), (-.44, 208), (-.30, 204), (-.14, 226), (.02, 250), (.09, 246), (.14, 350), (.20, 254), (.34, 262), (.48, 286), (.62, 280), (.76, 304), (.88, 310), (.97, 326), (1, 322)]}
def guancia(l, s):
    r = ROTTO[s]; vv = [v for v, _ in r]; zb = lambda v: r[min(range(len(r)), key=lambda i: abs(r[i][0] - v))][1]
    piu = lambda t, k: (lambda v: zb(v) + t + (560 - zb(v)) * k)
    guscio_("guancia_" + l, s, [(piu(0, 0), .60, 0), (piu(9, 0), .84, 0), (piu(26, .02), .97, 0), (piu(40, .28), 1, 0), (560, 1, 0), (700, .98, 0), (840, .97, 0), (960, .98, 0), (1060, 1, 0), (1076, 1, 0), (1081, .95, 2)], LE, vv, 4, 56, micro=.7, ang=34)
    g = guscio_("fondo_" + l, s, [(9.6, .62, 0), (14, .84, 0), (22, .95, 0), (40, 1, 0), (62, 1, 0), (88, 1, 0), (114, 1, 0), (145, 1, 0), (200, 1, 0), (330, 1, 0), (470, .9, 0)], CH, V0, 8, 31, base=21.6, micro=.6, ang=34); foro(g)
    guscio_("ghiera_" + l, s, [(1084, .95, 2), (1089, 1.03, 0), (1200, 1.04, 0), (lambda v: cima(v) - 46, 1.03, 0), (lambda v: cima(v) - 20, .95, 1), (lambda v: cima(v) - 7, .82, 4), (lambda v: cima(v) - .5, .62, 9)], AC, V0, 2.6, 56, base=22.3, micro=.7, ang=34)
    tornio("rivetto_" + l, [(15, -8), (15, 1), (12, 5), (6, 7.5), (0, 8)], Q(-20, s * (24 + 56 * .98), 1000), AV * s, AC, seg=16, micro=.6)
FX, FZ = -45, 76
def foro(ob): scava(ob, [[Q(FX + 27 * cos(2 * pi * i / 16), a, FZ + 27 * sin(2 * pi * i / 16)) for i in range(16)] for a in (-95, 95)])
def corpo():
    for l, s in (("dav", 1), ("die", -1)):
        c = giri("cartella_" + l, [[Q(x, s * a, z) for x, z in profilo()] for a in (14, 24)], AC, micro=1, ang=40); foro(c); guancia(l, s)
    m = [(-118, 60), (-114, 38), (-98, 18), (-60, 5), (0, 3), (58, 10), (62, 32), (-40, 33), (-78, 48), (-92, 84), (-92, 1200), (-68, 1236), (-68, 1288), (-128, 1288), (-128, 1100), (-116, 880)]
    giri("molla", [[Q(x, a, z) for x, z in m] for a in (-13.4, 13.4)], AC, micro=1, ang=40)
    n = lati(24); giri("occhiello", [[Q(FX + r * cos(2 * pi * i / n), a, FZ + r * sin(2 * pi * i / n)) for r, a in ((19, -54), (24, -61), (31, -61), (36, -52), (28, -48), (26, 0), (28, 48), (36, 52), (31, 61), (24, 61), (19, 54))] for i in range(n)], AC, chiuso=True, micro=.6, ang=50)
#      z: dorso, dove comincia il filo, filo, mezzo spessore del filo, mezzo spessore
LAMA = [(1296, -58, 86, 88, 11.5, 11.5), (1300, -106, 86, 88, 11.5, 11.5), (1340, -109, 92, 94, 11.5, 11.5), (1372, -110, 104, 106, 11.5, 11.5), (1400, -110, 110, 112, 11.5, 11.5), (1462, -110, 111, 113, 11.5, 11.5), (1470, -110, 107, 112, 9, 11.5), (1480, -110, 88, 97, 2.2, 11.5), (1500, -110, 48, 95, 1.2, 11.5), (1530, -110, -8, 95, 1, 11.5), (1560, -110, -34, 96, 1, 11.5), (1640, -110, -36, 97, 1, 11.4),
        (1668, -110, -36, 97.6, 1, 11.4), (1675, -110, -36, 91, 2, 11.4), (1683, -110, -36, 93, 1.6, 11.4), (1690, -110, -36, 98.5, 1, 11.4), (1780, -110, -36, 102, 1, 11.2), (1812, -110, -36, 104, 1, 11.2), (1818, -110, -36, 100, 1.6, 11.2), (1826, -110, -36, 104.5, 1, 11.2), (1900, -110, -36, 109, 1, 11), (1990, -108, -35, 112, 1, 10.6), (2080, -101, -31, 109, 1, 10), (2170, -90, -24, 98, 1, 9.2), (2260, -76, -16, 81, 1, 8.2), (2340, -63, -11, 59, 1, 7), (2410, -52, -10, 32, 1, 5.6), (2460, -45, -14, 5, .9, 4), (2488, -42, -20, -14, .8, 2.6), (2500, -40, -30, -28, .6, 1.4)]
def lama():
    R = []
    def giro(z, b, g, f, e, T): R.append([Q(x, a, z) for x, a in ((b, T * .72), (b + (g - b) * .08, T), ((b + g) / 2, T), (g, T), (f, e), (f, -e), (g, -T), ((b + g) / 2, -T), (b + (g - b) * .08, -T), (b, -T * .72))])
    for i in range(8): q = -pi / 2 + (pi / 2 + math.asin(17 / 75)) * (i + .35) / 7.35; w = 75 * cos(q); giro(PZ + 75 * sin(q), PX - w, PX + w - 2, PX + w, 11.5, 11.5)
    for r in LAMA: giro(*r)
    o = giri("lama", R, LA, micro=.7, ang=34)
    scava(o, [[Q(x, a, z) for x, z in smussa([(-94 + k, 1840 + k, 6), (-70 - k, 1862 + k, 5), (-73 - k, 2000, 20), (-94 + k, 2052 - 2 * k, 3)], 3)] for a, k in ((6.5, 3), (16, 0))])
def tutto():
    corpo(); lama()
