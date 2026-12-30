"""Rastrello di ferro da giardino, vecchio: manico storto spezzato e rimesso insieme col nastro, ghiera, due archi fino alla barra, denti tozzi; uno piegato, uno perso e sostituito da un chiodone legato col fil di ferro.
Basi gratuite su Fab e Sketchfab troppo realistiche o sottili (2026-12-30): forme nostre, nella famiglia del decespugliatore. L'utente ha scelto di farlo noi.
Misure in millimetri; 1,36 m. In piedi: fondo del manico a terra, testa in alto, denti verso chi guarda (a > 0)."""
from mathutils import noise
LE, FE, NA = (MAT[k] for k in ("Legno", "Ferro", "Nastro"))
def Q(x, a, z): return P(x, a, Y0 - z)
def rum(*p): return noise.noise(Vector(p))
def morbida(pt, k=6):
    q = [Vector(p) for p in pt]; q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]; f = []; k = nn(k)
    for i in range(1, len(q) - 2):
        for j in range(k): t = j / k; f.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return [Q(*c) for c in f + [q[-2]]]
ZB = 1322; asse = lambda z: (15 * sin(z / 300) + 7 * sin(z / 140 + 1), 8 * sin(z / 260 + 2))      # il manico non e' mai dritto
SPZ = 640      # dove si e' spezzato
def bastone(nome, st, seme, n=16):
    R = []
    for z, r, sch in st:
        cx, ca = asse(z); dx = 5.5 if nome == "manico_alto" else 0
        R.append([Q(cx + dx + (r + 1.1 * rum(cos(q) * 1.6, sin(q) * 1.6 + z / 90, seme)) * cos(q), ca + (r + 1.1 * rum(cos(q) * 1.6 + 5, sin(q) * 1.6 + z / 90, seme)) * sin(q), z + sch * (22 * rum(cos(q) * 2.6, sin(q) * 2.6, seme + 4) + 13 * cos(q))) for q in [2 * pi * i / n for i in range(n)]])
    giri(nome, R, LE, micro=1, ang=48)
def manico():
    r = lambda z: 23.6 - .0022 * z + .9 * rum(z / 120, 3, 1)
    bastone("manico_basso", [(0, 16, 0), (3, 21, 0), (12, 25, 0)] + [(z, r(z), 0) for z in range(60, SPZ - 20, 66)] + [(SPZ - 22, r(SPZ), 0), (SPZ, r(SPZ) * .97, 1)], 2)
    bastone("manico_alto", [(SPZ + 9, r(SPZ) * .97, 1)] + [(SPZ + 32, r(SPZ), 0)] + [(z, r(z), 0) for z in range(SPZ + 70, 1080, 66)] + [(1092, 20.5, 0)], 2)
    for i, (z0, z1, s, d) in enumerate(((548, 592, 1, 5), (580, 620, 4, -6), (668, 710, 2, 6), (698, 742, 5, -5))):
        G = []; cx, ca = asse((z0 + z1) / 2); cx += 5.5 if z0 > SPZ else 0
        for t, o in ((0, -1.6), (0, 1.1), (.25, 1.5), (.55, 1.1), (.8, 1.5), (1, 1.1), (1, -1.6)):
            g = []
            for j in range(32):
                q = 2 * pi * j / 32; z = z0 + (z1 - z0) * t + d * sin(q + s) + 2 * rum(cos(q) * 2, sin(q) * 2, s); w = 23.8 + 1.0 * (i % 2) + o + 10.4 * max(0, sin(q)) ** 5 * (1 if o > 0 else .9) + (.7 * rum(cos(q) * 3, sin(q) * 3 + t * 2, s) if o > 0 else 0); g.append(Q(cx + w * cos(q), ca + w * sin(q), z))
            G.append(g)
        giri(f"nastro_{i}", G, NA, chiuso=True, micro=.2, ang=50)
    # stecca di ferro lungo la rottura: un tondino legato sotto il nastro
    c0, c1 = asse(518), asse(770); tubo("tondino", [Q(asse(518 + 252 * t)[0] + 5.5 * t * t * (3 - 2 * t), 26.4 + c0[1] + (c1[1] - c0[1]) * t + 1.4 * sin(t * 9), 518 + 252 * t) for t in [k / 6 for k in range(7)]], 5.2, FE, seg=9, micro=.8)
def testa():
    cx, ca = asse(1080); cx += 5.5; o = Q(cx, ca, 1040)
    tornio("ghiera", [(20, 0), (27.4, .5), (28.6, 3), (28.6, 11), (26.6, 14), (25.6, 60), (25, 78), (28, 81), (28, 95), (25, 106), (18, 116), (0, 118)], o, SU, FE, seg=22, micro=.6)
    tornio("ribattino", [(5.5, -2), (5.5, 2.4), (3.8, 4.2), (0, 4.8)], Q(cx, ca + 25.4, 1072), AV, FE, seg=10, micro=.3)
    for s, n in ((-1, "arco_sx"), (1, "arco_dx")):      # due archi, dalla ghiera alla barra
        c = morbida([(cx + s * 3, ca, 1128), (cx + s * 14, ca, 1172), (cx + s * 62, ca - 3, 1226), (s * 138, 0, 1262), (s * 178, 1, 1294), (s * 185, 0, ZB - 4)], 4); tubo(n, c, lambda t: 12.6 - 1.6 * t, FE, seg=12, micro=.6)
    # barra: un po' imbarcata
    R = []; L = 256
    for x in [-L, -L + 3] + [-L + 2 * L * k / 12 for k in range(1, 12)] + [L - 3, L]:
        d = 2.5 if abs(x) == L else 0; b = barra(x); R.append([Q(x, b[0] + a, b[1] + z) for a, z in smussa([(-11 + d, -16 + d, 5), (11 - d, -16 + d, 5), (11 - d, 16 - d, 5), (-11 + d, 16 - d, 5)], 2)])
    giri("barra", R, FE, micro=.7, ang=40)
    X9 = [-236 + 472 * i / 7 for i in range(8)]
    for i, x in enumerate(X9):
        if i == 5: continue
        b = barra(x); k = 1 + .06 * rum(i, 2, 8); st = [(4, 14, 13.5), (14, 14.6, 14), (30, 13.6, 13.4), (60, 12, 11.8), (92, 9.6, 9.4), (114, 6.4, 6.2), (122, 3.6, 3.4)]; pg = -.85 if i == 2 else 0; R = []
        for t, w, h in st:      # sezione quadra smussata; curva in giu' verso la punta
            t *= k; cu = 10 * (t / 108) ** 2; lx = pg * 46 * (t / 108) ** 1.7 + 3 * rum(i, t / 60, 2); R.append([Q(x + lx + u, b[0] + t * (1 - .12 * abs(pg)), b[1] - cu + v + 26 * abs(pg) * (t / 108) ** 1.6) for u, v in smussa([(-w, -h, w * .42), (w, -h, w * .42), (w, h, w * .42), (-w, h, w * .42)], 2)])
        giri(f"dente_{i}", R, FE, micro=.5, ang=40)
    x = X9[5]; b = barra(x)      # il chiodone al posto del dente perso
    o = Q(x - 7, b[0] - 34, b[1] + 23); d = (AV + SU * -.17 + X * .20).normalized(); tornio("chiodone", [(0, -6), (17, -5), (19, -1), (17, 3), (7.4, 6), (7.4, 128), (5, 146), (.8, 166)], o, d, FE, seg=10, micro=.4)
    f = []      # fil di ferro: tre giri attorno a barra e chiodo
    for q in range(33): g = 2 * pi * q / 8; f.append(Q(x - 13 + 26 * (.5 - .5 * cos(q * .42)) + 2.5 * sin(q * 2.3), b[0] + (16 + .10 * q) * cos(g), b[1] + 6.5 + (27 + .10 * q) * sin(g)))
    f += [f[-1] + X * 10 + AV * 6 + SU * 9, f[-1] + X * 14 + AV * 18 + SU * 22]; tubo("fildiferro", f, 2.9, FE, seg=6, micro=.2)
def barra(x): return (3.5 * cos(x / 90) - 3, ZB + 5 * sin(x / 170) - .00012 * x * x)
def tutto():
    manico(); testa(); ruota(["barra", "fildiferro", "chiodone"] + [f"dente_{i}" for i in range(8) if i != 5], 1.4, "Y", Q(0, 0, ZB))
