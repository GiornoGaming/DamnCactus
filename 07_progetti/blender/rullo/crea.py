"""Rullo da imbianchino con la colla, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 26 cm, a misura della mano del gioco (22 cm). In piedi: manico a z = 0, rullo in alto lungo X.
Parti: il rullo gira sul ferro; la colla e' figlia del rullo e si puo' togliere (colla secca, rullo pulito)."""
import random
from mathutils import noise
RO, FE, NA, LA, CO = (MAT[k] for k in ("Rosso", "Ferro", "Nastro", "Lana", "Colla")); rn = random.Random(9)
def Q(x, a, z): return P(x, a, Y0 - z)
ZR, XR, LR, RR = 2340, -200, 975, 268      # asse del rullo, suo centro, mezza lunghezza, raggio
def rum(*p): return noise.noise(Vector(p))
def sez(w, h, q, z, n=24):
    """Sezione tra tonda (q = 0) e quadrata coi bordi tondi (q = 1)."""
    e = 2 / (2 + 5 * q); return [Q(math.copysign(abs(cos(t)) ** e, cos(t)) * w, math.copysign(abs(sin(t)) ** e, sin(t)) * h, z) for t in [2 * pi * (i + .5) / n for i in range(n)]]
MA = [(12, 156, 0), (34, 167, 0), (300, 170, 0), (700, 163, 0), (900, 152, .06), (1010, 146, .25), (1120, 140, .6), (1230, 134, .9), (1390, 131, 1), (1424, 127, 1), (1438, 118, 1)]
def raggio(z):
    k = max(0, min(len(MA) - 2, next((i for i in range(len(MA) - 1) if MA[i + 1][0] >= z), 0))); a, b = MA[k], MA[k + 1]; t = max(0, min(1, (z - a[0]) / (b[0] - a[0]))); return a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
def manico():
    m = giri("manico", [sez(118, 118, 0, 430), sez(122, 122, 0, 60), sez(130, 130, 0, 6), sez(142, 142, 0, 0)] + [sez(r, r * (1 - .10 * q), q, z) for z, r, q in MA], RO, micro=1.2, ang=50)
    scava(m, [[Q(x, a, 318 + z) for x, z in smussa([(-44, -36, 16), (44, -36, 16), (44, 36, 16), (-44, 36, 16)], 3)] for a in (230, 60)])
def fascia(nome, z0, z1, pend, su, seme):
    """Giro di nastro telato: segue il manico, orli in pendenza, qualche grinza."""
    R = []; n = 28
    for k, (t, o) in enumerate(((0, -6), (0, su), (.2, su + 1), (.4, su), (.6, su + 1), (.8, su), (1, su), (1, -6))):
        r = []
        for i in range(n):
            g = 2 * pi * (i + .5) / n; z = z0 + (z1 - z0) * t + pend * cos(g) + 7 * sin(3 * g + seme) * (t - .5); w, q = raggio(z); e = 2 / (2 + 5 * q); o_ = o + (3.5 * rum(g * 2.2, t * 3, seme) if o > 0 else 0)
            r.append(Q(math.copysign(abs(cos(g)) ** e, cos(g)) * (w + o_), math.copysign(abs(sin(g)) ** e, sin(g)) * (w * (1 - .10 * q) + o_), z))
        R.append(r)
    giri(nome, R, NA, micro=.8, ang=50)
def ferro():
    linea = smussa([(-15, 1405, 0), (-15, 1650, 105), (925, 1965, 105), (925, ZR, 100), (LR + XR - 330, ZR, 0)], 6, False); p = []
    for (x0, z0), (x1, z1) in zip(linea, linea[1:]):
        k = max(1, round(math.hypot(x1 - x0, z1 - z0) / 260)); p += [Q(x0 + (x1 - x0) * i / k, 0, z0 + (z1 - z0) * i / k) for i in range(k)]
    tubo("ferro", p + [Q(*(linea[-1][0], 0, linea[-1][1]))], 39, FE, seg=14, micro=2)
def lana():
    n = 36; R = []; pr = [(0, .60), (6, .82), (20, .93), (48, .985), (90, 1)]; q = [(-LR + a, k) for a, k in pr] + [(-LR + 90 + (2 * LR - 180) * i / 22, 1) for i in range(1, 22)] + [(LR - a, k) for a, k in reversed(pr)]
    for x, k in q:
        R.append([Q(XR + x, sin(g) * r, ZR + cos(g) * r) for g in [2 * pi * i / n for i in range(n)] for r in [RR * k * (1 + .020 * rum(x / 120, 2 * cos(g), 2 * sin(g)) + .012 * rum(x / 42, 5 * cos(g), 5 * sin(g)))]])
    giri("lana", R, LA, micro=.5, ang=70)
    for l, s in (("dx", 1), ("sx", -1)): tornio("tappo_" + l, [(138, -30), (138, 12), (132, 18), (74, 18), (66, 10), (0, 10)] if s < 0 else [(138, -30), (138, 12), (132, 18), (52, 18), (48, 6), (0, 6)], Q(XR + s * (LR - 2), 0, ZR), X * s, RO, seg=28, micro=1.5)
GOC = [(-880, 78, 66, 1), (-640, 30, 44, 0), (-505, 80, 70, 1), (-262, 56, 34, 0), (120, 44, 54, 0), (430, 72, 56, 1)]      # x, gradi in piu', mezza larghezza, se poi pende nel vuoto
GOD = [(-730, 60, 50, 0), (-160, 95, 48, 1), (270, 50, 44, 0)]
def colla():
    A0, A1, N = -1060, 625, 86; R = []; M = 15
    camp = lambda x, l: max([d * math.exp(-abs((x - c) / w) ** 3.2) for c, d, w, _ in l])
    for k in range(N + 1):
        x = A0 + (A1 - A0) * k / N; b = min(1, 1.02 * (1 - abs(2 * k / N - 1) ** 9)) ** .5 if 0 < k < N else .05; f1, f2 = camp(x, GOC), camp(x, GOD)
        tf = (90 + 9 * sin(x / 95) + 6 * sin(x / 41 + 1) + f1) * (.35 + .65 * b); tb = -(44 + 8 * sin(x / 120 + 2) + 6 * sin(x / 50) + f2) * (.35 + .65 * b); r = []
        for i in range(M):
            s = i / (M - 1); s = .5 - .5 * cos(pi * s) * (.55 + .45 * abs(cos(pi * s))); g = math.radians(tb + (tf - tb) * s); o = 32 * max(0, 1 - abs(2 * s - 1) ** 5) ** .5 * (.25 + .75 * b)
            o += 20 * (f1 / 80) * math.exp(-((s - .90) / .075) ** 2) + 5 * rum(x / 150, g * 1.5, 3); q = RR + o - (9 if i in (0, M - 1) else 0); r.append(Q(x, sin(g) * q, ZR + cos(g) * q))
        r += [Q(x, sin(g) * (RR - 26), ZR + cos(g) * (RR - 26)) for g in [math.radians(tb + (tf - tb) * s) for s in (.85, .5, .15)]]; R.append(r)
    n = len(R[0]); v = [p for r in R for p in r]; f, iso = [], []
    for a in range(N):
        for i in range(n): f.append((a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i)); iso.append((1 if i < M - 1 else 2, 0))
    f += [tuple(range(n)), tuple(N * n + i for i in range(n))]; iso += [(3, 0), (4, 0)]; oggetto("colla", v, f, CO, isole=iso, micro=.3, ang=85)
    gg = []
    for lista, s, base in ((GOC, 1, 90), (GOD, -1, 44)):
        for x, d, w, pende in lista:
            if not pende: continue
            g = math.radians((base + d) * .72); L = rn.uniform(250, 370); h = w * .72; o = Q(x, s * sin(g) * (RR - 2), ZR + cos(g) * (RR - 2)); gg.append(tornio("gc", [(0, -110), (h * .25, -90), (h * .55, -40), (h * .80, 10), (h * .84, L * .25), (h * .60, L * .52), (h * .62, L * .68), (h * .92, L * .86), (h * .84, L * .95), (h * .45, L * 1.0), (0, L * 1.02)], o, -SU, CO, seg=14, micro=.3))
            gg[-1].name = f"gc_{len(gg)}"
    fondi("gocce", gg)
def tutto():
    manico(); fascia("nastro_giu", 575, 830, 46, 8, 1); fascia("nastro_su", 770, 1010, -30, 15, 4); ferro(); lana(); colla()
