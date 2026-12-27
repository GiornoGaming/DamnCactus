"""Bocca dell'aspiraspine: la lancia che si tiene in mano, con il tubo che va allo zaino. Non ha un disegno: riprende forme, misure e materiali dell'aspiraspine approvato (soffietto da 24 mm, manicotti, anelli rossi, nastro) e l'imbuto della macchinetta.
Misure in decimi di millimetro; 63 cm chiusa. In piedi: tubo in basso, bocca in alto; avanti (a > 0) e' il lato che in gioco guarda in su.
Parti: canna con la bocca (si sfila di 20 cm per arrivare in alto), spine nella griglia, leva di scarico, lancetta del manometro (il quadrante guarda chi gioca)."""
import random
from mathutils import noise
AC, FE, TU, NA, NE, RO, QU, SP = (MAT[k] for k in ("Acciaio", "Ferro", "Tubo", "Nastro", "Nero", "Rosso", "Quadrante", "Spine")); rn = random.Random(5)
def Q(x, a, z): return P(x, a, Y0 - z)
def rum(*p): return noise.noise(Vector(p))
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
    p = curva(pt, passo / 3); n = 3 * ((len(p) - 1) // 3); p = p[:n] + [p[-1]]
    tubo(nome, p, lambda t: r - (17 if round(t * n) % 3 == 0 else 0) + 2 * rum(t * 9, r, 1), TU, seg=16, micro=.3, ang=75)
def manicotto(nome, a, b, r, mat, orlo=10):
    a, b = Q(*a), Q(*b); L = (b - a).length; tornio(nome, [(r - 30, 0), (r + orlo, 4), (r + orlo, 34), (r, 44), (r, L - 44), (r + orlo, L - 34), (r + orlo, L - 4), (r - 30, L)], a, b - a, mat, seg=24, micro=1.5)
def giro_nastro(nome, z0, z1, r, seme, r1=None, dita=26):
    """Fascia di nastro un po' storta attorno a un tubo; r1: raggio in cima, se cambia."""
    r1 = r1 or r; R = []
    for t, o in ((0, -14), (0, 7), (.25, 9), (.55, 7), (.8, 9), (1, 7), (1, -14)):
        g = []
        for i in range(28):
            q = 2 * pi * i / 28; z = z0 + (z1 - z0) * t + (dita * sin(q + seme) + 9 * rum(cos(q) * 2, sin(q) * 2, seme)) * (1 if t in (0, 1) else .6); w = r + (r1 - r) * t + o + (4 * rum(cos(q) * 3, sin(q) * 3 + t * 2, seme) if o > 0 else 0); g.append(Q(w * cos(q), w * sin(q), z))
        R.append(g)
    giri(nome, R, NA, chiuso=True, micro=.8, ang=50)
ZG = 3330      # manometro
def fermo():
    soffietto("tubo", [(0, 0, 1680), (0, -6, 1420), (40, -60, 1080), (210, -170, 700), (560, -300, 400), (1010, -400, 270), (1330, -440, 262)])
    manicotto("attacco", (1290, -436, 262), (1590, -462, 272), 128, AC); tornio("anello_attacco", [(120, 0), (150, 3), (150, 36), (120, 40)], Q(1560, -460, 271), Vector((1, .087, .033)), RO, seg=24, micro=1.5)
    manicotto("collo", (0, 0, 1640), (0, 0, 1930), 130, AC); tornio("anello_collo", [(120, 0), (152, 4), (152, 40), (120, 44)], Q(0, 0, 1905), SU, RO, seg=24, micro=1.5)
    p = [(120, 1940), (178, 1946), (186, 1962), (186, 1992), (172, 2008)]
    for i in range(9): z = 2030 + i * 104; p += [(160, z), (172, z + 22), (174, z + 62), (160, z + 84)]
    p += [(172, 2976), (188, 2992), (188, 3024), (176, 3040), (120, 3044)]; tornio("impugnatura", p, Q(0, 0, 0), SU, NE, seg=28, micro=2)
    tornio("canna_fuori", [(112, 3000), (132, 3004), (132, 4240), (112, 4244)], Q(0, 0, 0), SU, AC, seg=32, micro=1.5)
    tornio("fermo", [(112, 4150), (148, 4154), (156, 4168), (156, 4300), (148, 4314), (111, 4318)], Q(0, 0, 0), SU, FE, seg=32, micro=2)      # morsetto che blocca la canna
    pz = [giri(f"or{i}", [[Q(s * 34 - s * 0 + dx, a, z) for dx, a, z in ((-13, 140, 4180), (13, 140, 4180), (13, 232, 4186), (13, 246, 4204), (13, 246, 4266), (13, 232, 4284), (13, 140, 4290), (-13, 140, 4290))][:0] or [Q(s * 34 + e, a, z) for a, z in smussa([(138, 4176, 0), (246, 4176, 26), (246, 4292, 26), (138, 4292, 0)], 3)] for e in (-14, 14)], FE, micro=2) for i, s in enumerate((-1, 1))]; fondi("orecchie", pz)
    vt = [tornio("vt0", [(0, -92), (24, -90), (24, -72), (13, -70), (13, 74), (0, 76)], Q(0, 204, 4234), X, AC, seg=12, micro=1), giri("vt1", [[Q(x, 204 + u, 4234 + w) for u, w in smussa([(-20, -92, 14), (20, -92, 14), (16, 0, 0), (20, 92, 14), (-20, 92, 14), (-16, 0, 0)], 3)] for x in (62, 80)], AC, micro=3)]; fondi("galletto", vt)
    # manometro: fascetta, gambo, cassa
    tornio("fascetta", [(122, ZG - 70), (146, ZG - 66), (146, ZG + 66), (122, ZG + 70)], Q(0, 0, 0), SU, FE, seg=32, micro=1.5)
    tornio("gambo", [(60, 120), (60, 172), (44, 178), (44, 236), (60, 242), (60, 300)], Q(0, 0, ZG), AV, AC, seg=6, micro=2)
    tornio("cassa", [(0, -150), (210, -150), (272, -138), (316, -104), (330, -66), (330, -6), (342, 0), (342, 34), (330, 42), (308, 42), (298, 30), (298, -26), (0, -26)], Q(0, 590, ZG), -SU, AC, seg=40, micro=2)
    tornio("quadrante", [(0, -34), (296, -34), (296, -14), (0, -14)], Q(0, 590, ZG), -SU, QU, seg=40, micro=.6)
    tornio("perno_lancetta", [(0, -20), (12, -20), (12, 20), (9, 23), (0, 23)], Q(0, 590, ZG), -SU, AC, seg=12, micro=.6)
    # ceppo della leva
    pz = [giri(f"ce{i}", [[Q(s * 62 + e, a, z) for a, z in smussa([(-120, 3060, 0), (-120, 3250, 0), (-215, 3236, 40), (-268, 3150, 40), (-215, 3066, 40)], 3)] for e in (-12, 12)], FE, micro=2) for i, s in enumerate((-1, 1))]; fondi("ceppo", pz)
    tornio("fascetta_leva", [(122, 3080), (150, 3084), (150, 3226), (122, 3230)], Q(0, 0, 0), SU, FE, seg=32, micro=1.5)
    tornio("spina_leva", [(0, -92), (20, -90), (24, -84), (24, -76), (14, -74), (14, 74), (24, 76), (24, 84), (20, 90), (0, 92)], Q(0, -215, 3150), X, AC, seg=12, micro=1)
    giro_nastro("nastro_fuori", 3560, 3830, 133, 2); giro_nastro("nastro_fuori_b", 3700, 3960, 137, 4.4, dita=-34)
def leva():
    pt = [(-215, 3172, 62), (-222, 3120, 66), (-286, 3010, 64), (-352, 2850, 62), (-372, 2620, 62), (-366, 2380, 60), (-372, 2200, 58), (-402, 2090, 54), (-446, 2030, 44)]; R = []
    q = [pt[0]] + pt + [pt[-1]]; L = []
    for i in range(1, len(q) - 2):
        for k in range(3): t = k / 3; L.append([.5 * (2 * q[i][j] + (q[i + 1][j] - q[i - 1][j]) * t + (2 * q[i - 1][j] - 5 * q[i][j] + 4 * q[i + 1][j] - q[i + 2][j]) * t * t + (3 * q[i][j] - q[i - 1][j] - 3 * q[i + 1][j] + q[i + 2][j]) * t ** 3) for j in range(3)])
    L.append(list(pt[-1]))
    for i, (a, z, w) in enumerate(L):
        a0, z0 = L[max(i - 1, 0)][:2]; a1, z1 = L[min(i + 1, len(L) - 1)][:2]; d = Vector((a1 - a0, z1 - z0)).normalized(); n = Vector((-d.y, d.x)); h = 24; e = .72 if i in (0, len(L) - 1) else 1; b = 44 * e
        R.append([Q(x, a + n.x * u, z + n.y * u) for x, u in smussa([(-b, -h * e, 14), (b, -h * e, 14), (b, h * e, 14), (-b, h * e, 14)], 3)])
    giri("leva", R, RO, micro=1.5, ang=40)
def lancetta():
    g = math.radians(-130); u = Vector((sin(g), cos(g))); w = Vector((u.y, -u.x)); o = lambda s, t, k: Q(u.x * s + w.x * t, 590 + u.y * s + w.y * t, ZG + k)      # visto da dietro, x e' la destra
    pz = [giri("la0", [[o(s, t, k) for s, t in ((-74, -15), (-74, 15), (-20, 11), (120, 9), (232, 2), (232, -2), (120, -9), (-20, -11))] for k in (4, -3)], RO, micro=.6), tornio("la1", [(14, -5), (34, -5), (34, 9), (28, 14), (14, 14)], Q(0, 590, ZG), -SU, RO, seg=20, micro=1)]; fondi("lancetta", pz)
def canna():
    tornio("canna_dentro", [(80, 2060), (108, 2064), (108, 5140), (80, 5144)], Q(0, 0, 0), SU, AC, seg=32, micro=1.5)
    manicotto("collo_bocca", (0, 0, 4960), (0, 0, 5250), 126, FE); tornio("anello_bocca", [(110, 0), (150, 4), (150, 40), (110, 44)], Q(0, 0, 5236), SU, RO, seg=24, micro=1.5)
    def amm(q, z, k):      # latta: ondulata piano, con un'ammaccatura
        g = (q - 5.35 + pi) % (2 * pi) - pi; return 1 + k * (.045 * rum(cos(q) * 1.1, sin(q) * 1.1, z / 420) - .13 * math.exp(-(g / .42) ** 2 - ((z - 5960) / 170) ** 2))
    n = 40; R = []
    pr_ = [(5262, 112, 0), (5270, 128, 0), (5330, 138, .2), (5430, 170, .5), (5540, 226, .8), (5660, 300, 1), (5780, 374, 1), (5890, 430, 1), (5980, 464, 1), (6050, 482, 1), (6072, 498, 1), (6096, 503, 1), (6116, 494, 1), (6120, 478, 1), (6104, 466, 1), (6060, 464, 1), (5980, 448, 1), (5890, 414, 1), (5780, 358, 1), (5660, 284, 1), (5540, 210, .8), (5430, 154, .5), (5330, 122, .2), (5300, 100, 0)]
    for z, r, k in pr_: R.append([Q(r * amm(2 * pi * i / n, z, k) * cos(2 * pi * i / n), r * amm(2 * pi * i / n, z, k) * sin(2 * pi * i / n), z) for i in range(n)])
    giri("imbuto", R, AC, micro=1, ang=46)
    pz = []      # denti di lamiera sul bordo, come un pettine: strappano le spine
    for i in range(12):
        q = 2 * pi * (i + .5) / 12 + .05 * rum(i, 3, 1); r = 505 * amm(q, 6080, 1); e = Vector((cos(q), sin(q))); t = Vector((-e.y, e.x)); h = 250 + 26 * rum(i * 3, 1, 2); sg = []
        for s, w, o in ((0, 46, 6), (90, 46, 6), (130, 44, 2), (h * .8, 27, -26), (h, 13, -44)):
            c = e * (r + o); sg.append([Q(c.x + t.x * k * w + e.x * m, c.y + t.y * k * w + e.y * m, 5990 + s) for k, m in ((-1, -8), (1, -8), (1, 8), (-1, 8))])
        pz.append(giri(f"de{i}", sg, FE, micro=2))
    fondi("denti", pz)
    fondi("ribattini", [tornio(f"ri{i}", [(17, -6), (17, 4), (12, 10), (0, 12)], Q((512 * amm(q, 6030, 1)) * cos(q), (512 * amm(q, 6030, 1)) * sin(q), 6030), Q(cos(q), sin(q), 0) - Q(0, 0, 0), AC, seg=10, micro=.5) for i in range(12) for q in [2 * pi * (i + .5) / 12 + .05 * rum(i, 3, 1)]])
    z = 5900; pz = []      # griglia: ferma i pezzi di cactus
    for k, (dx, da, o) in enumerate(((1, 0, -150), (1, 0, 0), (1, 0, 150), (0, 1, -150), (0, 1, 0), (0, 1, 150))):
        L = math.sqrt(405 ** 2 - o * o); pz.append(tubo(f"gr{k}", [Q(dx * s * L + da * o, da * s * L + dx * o, z + (9 if dx else -9) + 5 * rum(s * 2, k, 1)) for s in (-1, -.5, 0, .5, 1)], 9.5, FE, seg=6, micro=.3))
    fondi("griglia", pz); giro_nastro("nastro_bocca", 4860, 5080, 112, 1, 134)
def spine():
    pz = []; k = 0
    while k < 16:
        q, r = rn.uniform(0, 2 * pi), 300 * math.sqrt(rn.random()); x, a = r * cos(q), r * sin(q); L = rn.uniform(330, 560); g, i = rn.uniform(0, 2 * pi), rn.uniform(.15, .75); d = Vector((sin(i) * cos(g), sin(i) * sin(g), cos(i))); b = Vector((x, a, rn.uniform(5760, 5860))); e = b + d * L
        if math.hypot(e.x, e.y) > 400: continue
        c = (b + e) / 2 + Vector((rn.uniform(-9, 9), rn.uniform(-9, 9), 0)); rr = rn.uniform(16, 24); pz.append(tubo(f"sp{k}", [Q(*b), Q(*c), Q(*e)], lambda t: rr * (1 - t) ** .8 + 1.2, SP, seg=5, micro=.05)); k += 1
    fondi("spine", pz)
def tutto():
    fermo(); leva(); lancetta(); canna(); spine()
