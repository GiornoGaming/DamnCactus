"""Aspiraspine a zaino, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 32 cm, alla scala degli altri attrezzi del disegno. In piedi sul fusto (z = 0), la cassetta aperta guarda avanti.
Parti: le spine dentro la cassetta si tolgono (vuoto, pieno)."""
import random
from mathutils import noise, geometry
AC, FE, TU, NA, NE, RO, CU, SP = (MAT[k] for k in ("Acciaio", "Ferro", "Tubo", "Nastro", "Nero", "Rosso", "Cuoio", "Spine")); rn = random.Random(12)
def Q(x, a, z): return P(x, a, Y0 - z)
def rum(*p): return noise.noise(Vector(p))
BX0, BX1, BZ0, BZ1, BA0, BA1 = -780, 270, 900, 2450, -350, 330      # cassetta
VX0, VX1, VZ0, VZ1 = -705, 195, 985, 1895                           # la sua apertura
ZF, RF = 400, 386                                                   # fusto: altezza dell'asse, raggio
BO, BU = Q(578, -20, 1020), (SU + X * .03).normalized()             # bombola: fondo, asse
def quadro(x0, x1, z0, z1, r, a, d=0, n=4): return [Q(x, a, z) for x, z in smussa([(x0 + d, z0 + d, max(r - d, 3)), (x1 - d, z0 + d, max(r - d, 3)), (x1 - d, z1 - d, max(r - d, 3)), (x0 + d, z1 - d, max(r - d, 3))], n)]
def blocco(nome, x0, x1, z0, z1, a0, a1, r, mat, d=8, **k): return giri(nome, [quadro(x0, x1, z0, z1, r, a, e) for a, e in ((a0, 0), (a1 - d, 0), (a1, d))], mat, **k)
def cassetta():
    c = giri("cassetta", [quadro(BX0, BX1, BZ0, BZ1, 60, a, d, 5) for a, d in ((BA0, 16), (BA0 + 16, 0), (BA1 - 16, 0), (BA1, 16))], FE, micro=3)
    scava(c, [quadro(VX0, VX1, VZ0, VZ1, 50, a, 0, 4) for a in (420, -250)])
    giri("cornice", [quadro(VX0 - e, VX1 + e, VZ0 - e, VZ1 + e, 50 + e, a, 0, 5) for e, a in ((-7, 300), (-7, 346), (6, 358), (40, 358), (52, 346), (52, 300))], FE, chiuso=True, micro=1.5)
    blocco("sotto_filtro", -335, 215, 2175, 2428, 320, 346, 40, FE, micro=2); blocco("filtro", -318, 198, 2192, 2412, 335, 388, 34, NE, d=12, micro=3)
    blocco("placca_a", -712, -548, 2120, 2408, 322, 343, 10, FE, micro=2); blocco("placca_b", -482, -402, 2316, 2436, 322, 341, 8, FE, micro=2)
    fondi("ribattini", [tornio(f"rb{i}", [(21, -8), (21, 4), (15, 12), (0, 15)], Q(x, BA1 - 2, z), AV, AC, seg=10, micro=.5) for i, (x, z) in enumerate(((-735, 2405), (238, 2400), (-742, 930), (232, 930)))])
def bombola():
    tornio("bombola", [(190, 0), (258, 14), (284, 48), (284, 330), (293, 338), (293, 356), (284, 364), (284, 1235), (297, 1243), (297, 1284), (284, 1292), (284, 1400), (296, 1408), (296, 1440), (276, 1482), (210, 1528), (128, 1545)], BO, BU, AC, seg=32, micro=2)
    tornio("tappo", [(114, 1530), (114, 1636), (100, 1654), (0, 1656)], BO, BU, FE, seg=24, micro=2)
    tornio("fascia_bombola", [(275, 660), (297, 664), (297, 748), (275, 752)], BO, BU, NA, seg=32, micro=1)
def fusto():
    o = Q(-510, 0, ZF); tornio("fusto", [(150, -4), (300, 0), (362, 12), (RF, 40), (RF, 74), (RF - 9, 84), (RF - 9, 1176), (RF, 1186), (RF, 1212), (362, 1240), (300, 1252), (150, 1256)], o, X, AC, seg=36, micro=2.5)
    for n, t0, t1 in (("cinta_a", 205, 335), ("cinta_b", 985, 1110)): tornio(n, [(368, t0), (398, t0 + 4), (400, t0 + 14), (400, t1 - 14), (398, t1 - 4), (368, t1)], o, X, FE, seg=36, micro=1.5)
    for n, x in (("staffa_a", -240), ("staffa_b", 105)):      # reggono la cassetta e salgono sul davanti
        if x < 0: giri(n, [[Q(x + s * 52, a + t * ka, z + t * kz) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for a, z, ka, kz in ((262, 690, 20, 15), (320, 745, 26, 12), (334, 800, 26, 3), (328, 968, 24, 0))], FE, micro=1.2)
        giri(n + "_sotto", [[Q(x + s * 60, a, z) for s, a in ((-1, -200), (1, -200), (1, 160), (-1, 160))] for z in (740, 910)], FE, micro=4)
    v = Q(538, 262, ZF + 300); d = (AV * .66 + SU * .75).normalized(); w = X.cross(d)      # morsetto della seconda cinta
    pz = [giri(f"mo{i}", [[v + X * (sx * 46) + w * (k * 40 + sy * 13) + d * t for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (-24, 62)], FE, micro=4) for i, k in enumerate((-1, 1))]
    fondi("morsetto", pz); tornio("vite", [(0, -96), (24, -95), (24, -76), (13, -74), (13, 82), (0, 84)], v + d * 28, w, AC, seg=12, micro=1)
def curva(pt, passo):
    """Catmull-Rom per i punti dati, ricampionata a passo costante."""
    q = [Vector(p) for p in pt]; q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]; f = []
    for i in range(1, len(q) - 2):
        for k in range(24):
            t = k / 24; f.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    f.append(q[-2]); L = [0]
    for a, b in zip(f, f[1:]): L.append(L[-1] + (b - a).length)
    n = max(2, round(L[-1] / passo)); out = []; j = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        out.append(f[j] + (f[j + 1] - f[j]) * ((s - L[j]) / max(L[j + 1] - L[j], 1e-6)))
    return [Q(*p) for p in out]
def soffietto(nome, pt, r=122, passo=58):
    """Tubo a soffietto: tre giri per ogni piega, cresta larga e gola stretta."""
    p = curva(pt, passo / 3); n = 3 * ((len(p) - 1) // 3); p = p[:n] + [p[-1]]
    tubo(nome, p, lambda t: r - (17 if round(t * n) % 3 == 0 else 0) + 2 * rum(t * 9, r, 1), TU, seg=16, micro=.3, ang=75)
def manicotto(nome, a, b, r, mat, orlo=10):
    a, b = Q(*a), Q(*b); L = (b - a).length; tornio(nome, [(r - 30, 0), (r + orlo, 4), (r + orlo, 34), (r, 44), (r, L - 44), (r + orlo, L - 34), (r + orlo, L - 4), (r - 30, L)], a, b - a, mat, seg=24, micro=1.5)
def tubi():
    soffietto("tubo_arco", [(-170, 0, 2690), (-178, 0, 2840), (-262, 0, 3010), (-440, 5, 3073), (-635, 15, 2985), (-800, 25, 2770), (-905, 35, 2480), (-960, 40, 2200)])
    manicotto("collare_su", (-170, 0, 2440), (-170, 0, 2720), 128, AC)
    tornio("orlo_su", [(120, 0), (160, 4), (160, 26), (120, 34)], Q(-170, 0, 2446), SU, RO, seg=24, micro=1.5)
    manicotto("giunzione_a", (-956, 40, 2220), (-988, 41, 2030), 128, AC); manicotto("giunzione_b", (-986, 41, 2044), (-1013, 41, 1770), 121, FE, 8)
    tornio("fascetta_a", [(118, 0), (141, 3), (141, 38), (118, 41)], Q(-988, 41, 2020), Vector((-.1, 0, -1)), RO, seg=24, micro=1.5)
    soffietto("tubo_sin", [(-1010, 41, 1790), (-1050, 40, 1520), (-1150, 34, 1190), (-1225, 25, 900), (-1175, 15, 640), (-1010, 5, 460), (-800, 0, 402), (-650, 0, ZF)])
    manicotto("collo_sin", (-690, 0, ZF), (-500, 0, ZF), 140, AC, 14)
    soffietto("tubo_des", [(880, 0, ZF), (1010, -4, 425), (1160, -15, 545), (1228, -35, 760), (1165, -65, 1010), (1030, -100, 1215), (860, -130, 1390)])
    manicotto("collo_des", (735, 0, ZF), (925, 0, ZF), 140, AC, 14); manicotto("innesto", (905, -122, 1340), (700, -160, 1520), 130, FE, 8)
    tubo("tubo_rosso", curva([(225, 170, 1005), (345, 172, 985), (470, 150, 905), (585, 90, 878), (622, 30, 935), (622, 0, 1060)], 60), 47, RO, seg=12, micro=1)
    tornio("dado_rosso", [(50, 0), (66, 4), (66, 40), (50, 46)], Q(268, 172, 1000), X, FE, seg=16, micro=1.5)
def sagoma(d, n=72):
    """Contorno teso attorno a cassetta e bombola, visto dall'alto: dove passa il nastro."""
    k = [(x, a) for x, a in ((BX0 + 16 - d, BA0 + 4 - d), (BX0 - d, BA0 + 16 - d), (BX0 - d, BA1 - 16 + d), (VX0 - 50, 359 + d), (VX1 + 50, 359 + d), (BX1, BA0 - d))]      # davanti monta sulla cornice
    c = BO + BU * 950; k += [(c.x + (300 + d) * cos(2 * pi * i / 40), -c.y + (300 + d) * sin(2 * pi * i / 40)) for i in range(40)]
    h = [k[i] for i in geometry.convex_hull_2d([Vector(p) for p in k])]; L = [0]
    for a, b in zip(h, h[1:] + h[:1]): L.append(L[-1] + math.dist(a, b))
    h.append(h[0]); s = sorted(set([round(x, 1) for x in L[:-1]] + [L[-1] * i / n for i in range(n)])); s = [x for i, x in enumerate(s) if i == 0 or x - s[i - 1] > 16]; out = []; j = 0
    for x in s:
        while L[j + 1] < x - 1e-6 and j < len(L) - 2: j += 1
        t = (x - L[j]) / max(L[j + 1] - L[j], 1e-6); out.append((h[j][0] + (h[j + 1][0] - h[j][0]) * t, h[j][1] + (h[j + 1][1] - h[j][1]) * t))
    return out
def giro_nastro(nome, z0, z1, px, pa, su, giu, seme):
    b = sagoma(0); cx, ca = sum(p[0] for p in b) / len(b), sum(p[1] for p in b) / len(b); R = []
    for t, o in ((0, giu), (0, su), (.22, su + 2), (.5, su), (.78, su + 2), (1, su), (1, giu)):
        r = []
        for i, (x, a) in enumerate(b):
            p, w = b[i - 1], b[(i + 1) % len(b)]; u = Vector((w[1] - p[1], p[0] - w[0])).normalized(); u = u if u.dot(Vector((x - cx, a - ca))) > 0 else -u; z = z0 + (z1 - z0) * t + px * (x - cx) / 1000 + pa * (a - ca) / 1000 + 9 * rum(x / 210, a / 210, seme) * (1 if t in (0, 1) else .4); q = o + (5 * rum(x / 90, a / 90 + t * 2, seme) if o > 0 else 0)
            r.append(Q(x + u.x * q, a + u.y * q, z))
        R.append(r)
    giri(nome, R, NA, chiuso=True, micro=.8, ang=50)
def lembo(nome, pt, seme):
    """Coda di nastro strappata: punti (x, avanti, z, mezza larghezza, direzione della larghezza)."""
    R = []
    for i, (x, a, z, h, (lx, la, lz)) in enumerate(pt):
        c = Q(x, a, z); l = (X * lx + AV * la + SU * lz).normalized(); p, q = Q(*pt[max(i - 1, 0)][:3]), Q(*pt[min(i + 1, len(pt) - 1)][:3]); s = (q - p).normalized().cross(l).normalized() * 5
        R.append([c + l * h + s, c + s * 1.8, c - l * h + s, c - l * h - s, c - s * .2, c + l * h - s])
    giri(nome, R, NA, micro=.5, ang=60)
def nastro():
    giro_nastro("nastro_a", 1900, 2085, 75, 0, 8, -20, 1); giro_nastro("nastro_b", 1905, 2110, -80, 40, 20, -8, 5)
    lembo("lembo_sin", [(-792, 330, 2010, 80, (0, 0, 1)), (-806, 250, 1960, 78, (0, .5, .8)), (-815, 190, 1830, 66, (0, 1, .35)), (-828, 165, 1680, 48, (0, 1, .1)), (-838, 180, 1540, 30, (0, 1, -.1)), (-832, 205, 1410, 3, (0, 1, 0))], 1)
    lembo("lembo_sin_b", [(-794, 300, 1960, 50, (0, .3, 1)), (-822, 290, 1850, 48, (0, 1, .4)), (-846, 312, 1720, 34, (.2, 1, .1)), (-842, 335, 1600, 3, (.2, 1, 0))], 2)
    lembo("lembo_des", [(60, 384, 2010, 78, (0, 0, 1)), (190, 394, 1975, 62, (.2, 0, 1)), (330, 412, 1915, 36, (.3, 0, 1)), (455, 436, 1850, 3, (.3, 0, 1))], 3)
def cinghie():
    for n, x, s in (("cinghia_a", -560, -1), ("cinghia_b", 50, 1)):
        p = [(-335, 2330), (-400, 2350), (-462, 2270), (-505, 2080), (-520, 1800), (-505, 1500), (-455, 1230), (-390, 1090), (-335, 1080)]; R = []
        for i, (a, z) in enumerate(p):
            d = Vector((p[min(i + 1, len(p) - 1)][0] - p[max(i - 1, 0)][0], p[min(i + 1, len(p) - 1)][1] - p[max(i - 1, 0)][1])).normalized(); c = x + s * 45 * sin(pi * i / (len(p) - 1)); w = 62 + 14 * sin(pi * i / (len(p) - 1))
            R.append([Q(c + k * w, a - d.y * o, z + d.x * o) for k, o in ((-1, -11), (1, -11), (1, 11), (-1, 11))])
        giri(n, R, CU, micro=4, ang=40)
        giri(n + "_fibbia", [[Q(x + s * 38 + k * (96 - e), a - .16 * (z - 1300), z) for k, z in ((-1, 1330 - e), (1, 1330 - e), (1, 1410 + e * 0), (-1, 1410))] for a, e in ((-462, 0), (-500, 0))], AC, micro=4)
def spine():
    """Un letto mosso sul fondo e le spine vere sopra, a mucchio; qualcuna esce dal bordo."""
    nx, nz = 14, 14; v, f = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, z = VX0 + 4 + (VX1 - VX0 - 8) * i / nx, VZ0 + 4 + (VZ1 - VZ0 - 8) * j / nz; b = min(i, nx - i, j, nz - j); v.append(Q(x, 60 + 55 * rum(x / 130, z / 130, 7) + 40 * rum(x / 60, z / 60, 3) - (0 if b else 25), z))
    g = nx + 1; n = len(v); f = [(j * g + i, j * g + i + 1, (j + 1) * g + i + 1, (j + 1) * g + i) for j in range(nz) for i in range(nx)]; iso = [(1, 0)] * len(f)
    orlo = [i for i in range(g)] + [j * g + nx for j in range(1, nz + 1)] + [nz * g + i for i in range(nx - 1, -1, -1)] + [j * g for j in range(nz - 1, 0, -1)]
    v += [v[i] - AV * 120 for i in orlo]; m = len(orlo); f += [(orlo[(k + 1) % m], orlo[k], n + k, n + (k + 1) % m) for k in range(m)] + [tuple(n + k for k in range(m))]; iso += [(2, 0)] * m + [(3, 0)]
    oggetto("letto", v, f, SP, isole=iso, micro=.3, ang=85)
    den = lambda x, z, o: VX0 + o < x < VX1 - o and VZ0 + o < z < VZ1 - o; pz = []
    def una(a, b, r):
        a, b = Vector(a), Vector(b); c = (a + b) / 2 + Vector((rn.uniform(-1, 1), rn.uniform(-.4, .4), rn.uniform(-1, 1))) * (b - a).length * .03
        pz.append(tubo(f"sp{len(pz)}", [Q(*a), Q(*c), Q(*b)], lambda t: r * (1 - t) ** .8 + 1.2, SP, seg=5, micro=.05))
    k = 0
    while k < 96:      # dentro
        L = rn.uniform(300, 760); g_ = rn.uniform(0, 2 * pi); x, z = rn.uniform(VX0, VX1), rn.uniform(VZ0, VZ1); a0 = 95 + 170 * (k / 96) + rn.uniform(-25, 25); a1 = a0 + rn.uniform(-60, 95); q = (x + L * cos(g_), z + L * sin(g_))
        if den(x, z, 24) and den(*q, 10) and max(a0, a1) < 350 or (den(x, z, 24) and den(*q, 40) and k > 80): una((x, a0, z), (q[0], a1, q[1]), rn.uniform(16, 27)); k += 1
    k = 0
    while k < 12:      # escono sopra il bordo
        x, z = rn.uniform(VX0 + 60, VX1 - 60), rn.uniform(VZ0 + 60, VZ1 - 260); g_ = rn.uniform(0, 2 * pi) if k > 5 else rn.uniform(-2.4, -.7); L = rn.uniform(380, 600); a0, a1 = rn.uniform(150, 230), rn.uniform(440, 560); q = (x + L * cos(g_), z + L * sin(g_))
        if den(*q, 0) or q[1] > 1860 or not (-960 < q[0] < 470 and q[1] > 790): continue
        t = next(i / 200 for i in range(201) if not den(x + (q[0] - x) * i / 200, z + (q[1] - z) * i / 200, 0))
        if a0 + (a1 - a0) * t < 382: continue
        una((x, a0, z), (q[0], a1, q[1]), rn.uniform(20, 28)); k += 1
    fondi("spine", pz)
def tutto():
    cassetta(); bombola(); fusto(); tubi(); nastro(); cinghie(); spine(); ruota(["filtro", "sotto_filtro"], 1.1, "Y", Q(-60, 340, 2300)); ruota(["placca_b"], -2, "Y", Q(-440, 330, 2376))
