"""Decespugliatore a scoppio rattoppato: motore giallo sbiadito, asta spezzata tenuta da una stecca di legno e dal nastro, mezzo coperchio di bidone come riparo, tre fili di nylon rosso.
Nessuna base adatta (Fab, cataloghi CC0, Sketchfab, 2026-12-26): schema comune di questi attrezzi, forme nostre, nella famiglia di motosega e aspiraspine.
Misure in decimi di millimetro; 1,13 m. In piedi: motore in basso, testina in alto; avanti (a > 0) e' il lato che in gioco guarda in su.
Parti: testina coi fili (gira), grilletto, maniglia dell'avviamento, spine infilate nel riparo (si tolgono)."""
import random
from mathutils import noise
SC, AC, FE, GO, NA, LE, PL, RO, SP = (MAT[k] for k in ("Scocca", "Acciaio", "Ferro", "Gomma", "Nastro", "Legno", "Plastica", "Rosso", "Spine")); rn = random.Random(8)
def Q(x, a, z): return P(x, a, Y0 - z)
def rum(*p): return noise.noise(Vector(p))
def morbida(pt, k=6):
    q = [Vector(p) for p in pt]; q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]; f = []
    for i in range(1, len(q) - 2):
        for j in range(k): t = j / k; f.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return [Q(*c) for c in f + [q[-2]]]
def scatola(nome, x0, x1, a0, a1, st, r, mat, n=5, **k):
    """Blocco a spigoli tondi, sezioni (z, rientro) lungo l'altezza."""
    return giri(nome, [[Q(x, a, z) for x, a in smussa([(x0 + d, a0 + d, max(r - d, 8)), (x1 - d, a0 + d, max(r - d, 8)), (x1 - d, a1 - d, max(r - d, 8)), (x0 + d, a1 - d, max(r - d, 8))], n)] for z, d in st], mat, **k)
def di_taglio(nome, poli, st, mat, n=4, **k):
    """Sagoma (a, z, raggio) spessa lungo x; st = [(x, rientro)] verso il centro."""
    q = smussa(poli, n); ca, cz = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q); L = max(math.hypot(a - ca, z - cz) for a, z in q)
    return giri(nome, [[Q(x, ca + (a - ca) * (1 - d / L), cz + (z - cz) * (1 - d / L)) for a, z in q] for x, d in st], mat, **k)
def fascia(nome, z0, z1, r, seme, dita=26, cx=0, ca=0, sa=0):
    """Giro di nastro storto; sa: quanto sporge davanti, dove copre la stecca."""
    R = []
    for t, o in ((0, -12), (0, 8), (.25, 10), (.55, 8), (.8, 10), (1, 8), (1, -12)):
        g = []
        for i in range(30):
            q = 2 * pi * i / 30; z = z0 + (z1 - z0) * t + (dita * sin(q + seme) + 9 * rum(cos(q) * 2, sin(q) * 2, seme)) * (1 if t in (0, 1) else .6); w = r + o + (4 * rum(cos(q) * 3, sin(q) * 3 + t * 2, seme) if o > 0 else 0); g.append(Q(cx + w * cos(q), ca + w * sin(q) + sa * max(0, sin(q)) ** .8, z))
        R.append(g)
    giri(nome, R, NA, chiuso=True, micro=.8, ang=50)
O = Q(0, -170, 9760); DG = (SU * .64 - AV * .77).normalized(); PG = (-SU * .77 - AV * .64).normalized()      # testina: centro, asse (verso terra), verso di chi gioca
def H(r, g, t): return O + (PG * cos(g) + X * sin(g)) * r + DG * t
def motore():
    z = Q(0, 0, 0)
    tornio("carter", [(300, 560), (500, 566), (540, 600), (540, 720), (520, 740), (520, 1560), (540, 1580), (540, 1700), (510, 1736), (300, 1750)], z, SU, SC, seg=40, micro=2)
    tornio("campana", [(300, 1720), (470, 1732), (470, 1800), (440, 1850), (300, 2160), (236, 2290), (236, 2400), (214, 2424), (120, 2430)], z, SU, SC, seg=36, micro=2)
    pz = []      # prese d'aria della campana
    for i in range(10):
        g = 2 * pi * (i + .5) / 10; d, t = X * cos(g) + AV * sin(g), AV * cos(g) - X * sin(g); u = (SU * 310 - d * 140).normalized(); k = u.cross(t).normalized(); k = k if k.dot(d) > 0 else -k; c = z + d * 370 + SU * 2005
        pz.append(giri(f"pa{i}", [[c + u * a + t * b + k * h for a, b in smussa([(-105, -34, 30), (105, -24, 22), (105, 24, 22), (-105, 34, 30)], 3)] for h in (-14, 5)], GO, micro=1.5))
    fondi("prese_aria", pz)
    # avviamento: coperchio con raggiera, come il motore della motosega
    R = 560; tornio("avviamento", [(R - 50, 250), (R - 50, 170), (R - 30, 150), (R + 6, 156), (R + 14, 184), (R + 14, 470), (R - 10, 540), (R - 70, 566), (300, 570)], z, SU, SC, seg=40, micro=2)
    tornio("fondo_avviamento", [(0, 262), (R - 40, 262), (R - 40, 300), (0, 300)], z, SU, GO, seg=32, micro=.5); pz = []
    for i in range(14):
        g = 2 * pi * i / 14; d, t = X * cos(g) + AV * sin(g), AV * cos(g) - X * sin(g); pz.append(giri(f"rg{i}", [[z + d * r + t * (s * w) + SU * h for s, h in ((-1, 270), (1, 270), (1, 172), (-1, 172))] for r, w in ((130, 15), (R - 38, 30))], SC, micro=4))
    fondi("raggiera", pz); tornio("mozzo", [(160, 272), (160, 170), (146, 152), (60, 148), (52, 160), (0, 160)], z, SU, SC, seg=24, micro=2)
    # cilindro con le alette, testa, candela
    o = Q(0, 380, 1160); p = [(250, 0)]
    for i in range(6): t = 170 + i * 88; w = 430 - 10 * abs(i - 2); p += [(300, t), (w, t + 6), (w, t + 38), (300, t + 46)]
    tornio("cilindro", p + [(300, 720), (340, 730), (340, 800), (300, 834), (120, 846)], o, AV, AC, seg=32, micro=1.2)
    tornio("candela", [(90, 836), (110, 842), (110, 900), (60, 910), (60, 960)], o, AV, AC, seg=6, micro=2)
    tornio("cappuccio", [(70, 920), (92, 926), (96, 1010), (84, 1060), (84, 1130), (50, 1156), (0, 1160)], o, AV, GO, seg=16, micro=1.5)
    tubo("cavo_candela", morbida([(0, 1470, 1150), (0, 1500, 1330), (40, 1420, 1560), (90, 1120, 1740), (130, 760, 1800), (150, 440, 1690)], 4), 32, GO, seg=8)
    # marmitta a destra, con la griglia; filtro a sinistra
    scatola("marmitta", 500, 860, -60, 640, [(820, 40), (846, 12), (880, 0), (1500, 0), (1534, 12), (1560, 40)], 90, FE, micro=2)
    fondi("fessure", [scatola(f"fe{i}", 846, 874, 40, 540, [(z_, 0), (z_ + 52, 0)], 10, GO, 2, micro=3) for i, z_ in enumerate((930, 1040, 1150, 1260, 1370))])
    tubo("scarico", [Q(700, 560, 1200), Q(700, 720, 1200), Q(716, 800, 1190), Q(760, 860, 1170)], 70, FE, seg=14, micro=1)
    tornio("filtro", [(200, 480), (330, 486), (344, 510), (344, 700), (322, 760), (250, 800), (100, 812)], Q(0, 180, 1180), -X, SC, seg=28, micro=2)
    tornio("pomolo_filtro", [(100, 800), (104, 806), (104, 860), (90, 880), (0, 886)], Q(0, 180, 1180), -X, GO, seg=10, micro=2)
    # serbatoio sotto, col tappo; piedino di ferro
    scatola("serbatoio", -450, 450, -980, -440, [(420, 90), (446, 34), (490, 0), (1420, 0), (1476, 34), (1500, 90)], 170, PL, 6, micro=2)
    tornio("tappo", [(150, -20), (150, 30), (170, 40)] + [(174, 60), (174, 150), (160, 172), (60, 180), (0, 180)], Q(-200, -720, 1486), SU, GO, seg=14, micro=2)
    tubo("tubo_benzina", morbida([(230, -640, 1470), (240, -640, 1640), (180, -480, 1760), (120, -300, 1720), (100, -250, 1625)], 4), 26, RO, seg=8)
    tubo("piedino", morbida([(-380, -330, 420), (-440, -640, 350), (-440, -980, 330), (-300, -1090, 326), (300, -1090, 326), (440, -980, 330), (440, -640, 350), (380, -330, 420)], 3), 36, FE, seg=10)
    fondi("viti", [tornio(f"v{i}", [(40, -10), (40, 14), (32, 22), (20, 22), (18, 10), (0, 10)], Q(590 * 0 + 556 * cos(g), 556 * sin(g), 380), X * cos(g) + AV * sin(g), AC, seg=12, micro=.8) for i, g in enumerate((.6, 2.2, 3.7, 5.6))])
def maniglia():
    c = tubo("corda", [Q(-540, 60, 420), Q(-640, 60, 416), Q(-740, 62, 410)], 20, GO, seg=8); tornio("boccola", [(30, 0), (62, 4), (62, 60), (44, 70), (30, 72)], Q(-562, 60, 420), -X, AC, seg=14, micro=1)
    tornio("maniglia", [(0, -240), (54, -236), (78, -214), (80, -160), (66, -90), (70, 0), (66, 90), (80, 160), (78, 214), (54, 236), (0, 240)], Q(-770, 62, 408), AV, GO, seg=14, micro=1.5)
def asta():
    z = Q(0, 0, 0); tornio("asta_a", [(100, 2380), (132, 2384), (132, 6990), (100, 6994)], z, SU, AC, seg=24, micro=1.5)
    k = (SU + X * .022 + AV * .012).normalized(); tornio("asta_b", [(100, 0), (132, 4), (132, 2700), (100, 2704)], Q(-46, -20, 7030), k, AC, seg=24, micro=1.5)      # spezzata: il pezzo davanti e' un po' storto
    n = 12; R = []      # stecca: un manico di scopa segato, con le teste scheggiate
    for t, s in ((0, .8), (.012, 1), (.2, 1), (.4, 1), (.6, 1), (.8, 1), (.988, 1), (1, .82)):
        R.append([Q((78 + 5 * rum(i, t * 4, 1)) * s * cos(2 * pi * i / n) + 14 * sin(t * 3), 208 + (78 + 5 * rum(i, t * 4, 2)) * s * sin(2 * pi * i / n), 6080 + 1840 * t + (46 * rum(i * 1.7, t, 3) if t in (0, 1) else 0)) for i in range(n)])
    giri("stecca", R, LE, micro=1.5, ang=50)
    for i, (a, b, s) in enumerate(((6260, 6520, 1), (6420, 6640, 4), (7340, 7600, 2), (7500, 7760, 5))): fascia(f"nastro_{i}", a, b, 138 + 7 * (i % 2), s, dita=30 if i % 2 else -24, cx=-36 if i > 1 else 0, ca=-13 if i > 1 else 0, sa=172 if i > 1 else 158)
    # impugnatura, paramano, levetta rossa
    p = [(120, 2560), (196, 2566), (206, 2584), (206, 2630), (184, 2650)]
    for i in range(8): h = 2690 + i * 104; p += [(178, h), (190, h + 20), (190, h + 64), (178, h + 84)]
    tornio("impugnatura", p + [(184, 3560), (214, 3580), (214, 3900), (196, 3930), (120, 3936)], z, SU, GO, seg=28, micro=2)
    tubo("paramano", morbida([(0, -120, 2610), (0, -330, 2640), (0, -440, 2780), (0, -460, 3200), (0, -450, 3620), (0, -340, 3770), (0, -120, 3800)], 4), 40, FE, seg=10, micro=1)
    di_taglio("stop", [(196, 3660, 0), (196, 3830, 0), (262, 3800, 24), (252, 3690, 24)], [(-60, 6), (-50, 0), (50, 0), (60, 6)], RO, micro=2)
    tubo("cavo_gas", morbida([(150, -30, 3860), (170, -20, 4040), (172, 20, 4060), (196, 60, 3900), (226, 70, 3500), (228, 70, 3000), (232, 90, 2660), (330, 130, 2380), (400, 170, 2100), (410, 170, 1900), (380, 160, 1690)], 4), 24, GO, seg=8)
    tornio("anello_cinta", [(120, 4440), (156, 4446), (156, 4560), (120, 4566)], z, SU, FE, seg=24, micro=1.5); tubo("occhiello", [Q(150 * 0 + 92 * cos(g), 232 + 92 * sin(g), 4503) for g in [2 * pi * i / 18 + .01 for i in range(19)]][:-1] + [Q(92 * cos(.01), 232 + 92 * sin(.01) - 1.5, 4503)], 18, FE, seg=8)
def grilletto():
    di_taglio("grilletto", [(-150, 3560, 20), (-290, 3540, 60), (-300, 3400, 50), (-262, 3280, 90), (-322, 3126, 14), (-276, 3070, 12), (-204, 3330, 0)], [(-56, 14), (-46, 3), (-36, 0), (36, 0), (46, 3), (56, 14)], RO, micro=1, ang=40)
def archetto():
    tubo("archetto", morbida([(0, 150, 5060), (300, 180, 5070), (560, 330, 5110), (660, 640, 5180), (560, 960, 5250), (260, 1130, 5290), (-260, 1130, 5290), (-560, 960, 5250), (-660, 640, 5180), (-560, 330, 5110), (-300, 180, 5070), (0, 150, 5060)], 4), 58, FE, seg=14, micro=1)
    c = morbida([(-560, 960, 5250), (-260, 1130, 5290), (0, 1150, 5295), (260, 1130, 5290), (560, 960, 5250)], 7); n = len(c) - 1; tubo("gommino", c, lambda t: 92 - (9 if round(t * n) % 2 else 0) + (10 if t in (0, 1) else 0), GO, seg=16, micro=.6, ang=70)
    scatola("morsetto", -200, 200, -190, 250, [(4960, 16), (4976, 0), (5150, 0), (5166, 16)], 60, AC, micro=2); fondi("bulloni", [tornio(f"bu{i}", [(46, -8), (46, 40), (38, 48), (0, 48)], Q(s * 128, 246, 5062), AV, AC, seg=6, micro=2) for i, s in enumerate((-1, 1))])
def testa():
    tornio("collo", [(110, 9330), (176, 9336), (190, 9360), (190, 9640), (150, 9690), (0, 9700)], Q(0, 0, 0), SU, AC, seg=24, micro=2)
    tornio("ingranaggi", [(0, -330), (150, -326), (220, -290), (262, -210), (270, -100), (270, 30), (240, 60), (240, 150), (120, 156)], O, DG, AC, seg=28, micro=2)
    fondi("bulloni_testa", [tornio(f"bt{i}", [(38, -10), (38, 26), (32, 32), (0, 32)], H(196, g, -296) , -DG, AC, seg=6, micro=1.5) for i, g in enumerate((.8, 2.4, 3.9, 5.5))])
    # riparo: mezzo coperchio di bidone tagliato male
    G = 1.62; n = 26; pro = [(250, 130), (560, 108), (640, 62), (720, 62), (800, 112), (1240, 128), (1330, 84), (1400, 84), (1480, 134), (1600, 190), (1660, 300), (1672, 460), (1700, 476), (1700, 500), (1650, 498)]; R = []
    den = [(1636, 320), (1580, 214), (1470, 158), (1396, 108), (1336, 108), (1246, 152), (794, 136), (714, 86), (646, 86), (566, 132), (250, 154)]
    for i in range(n + 1):
        u = 2 * i / n - 1; q = []
        for r, t in pro + den:
            e = .05 * rum(r / 130, 3 * (u > 0), 7) if i in (0, n) else 0; w = 1 + (.012 * rum(u * 2.2, r / 700, 4) if r > 900 else 0); q.append(H(r * w, G * u + e, t + (14 * rum(u * 2.6, r / 500, 9) if r > 900 else 0)))
        R.append(q)
    giri("riparo", R, AC, micro=1, ang=34)
    m = [(-250, 940, 128), (-250, 940, 60), (-215, 940, -20), (-130, 940, -52), (130, 940, -52), (215, 940, -20), (250, 940, 60), (250, 940, 128)]; tubo("manico_coperchio", [H(math.hypot(x, r), math.atan2(x, r), t) for x, r, t in m], 34, FE, seg=10, micro=1)
    fascia_ = tornio("fascetta", [(120, 8960), (158, 8966), (158, 9140), (120, 9146)], Q(0, 0, 0), SU, FE, seg=24, micro=1.5)
    a, b = Q(0, -130, 9050), H(560, 0, 118); d = (b - a).normalized(); w = d.cross(X).normalized(); giri("staffa", [[c + X * (s * 90) + w * (k * 16) for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (a - d * 10, a.lerp(b, .5), b + d * 12)], FE, micro=5)
def testina():
    p = [(110, 140), (150, 150), (150, 230), (330, 240), (450, 262), (476, 290), (476, 380), (452, 396), (452, 452), (476, 468), (476, 560), (440, 610), (330, 640), (300, 700), (230, 724), (0, 730)]; tornio("rocchetto", p, O, DG, GO, seg=32, micro=2)
    pz = [giri(f"co{i}", [[H(r, g + s * w, t) for s, t in ((-1, 476), (1, 476), (1, 560), (-1, 560))] for r, w in ((440, .09), (510, .07))], GO, micro=6) for i, g in enumerate([2 * pi * k / 9 for k in range(9)])]; fondi("coste", pz)
    fondi("occhielli", [tornio(f"oc{i}", [(28, 0), (64, 4), (64, 44), (40, 56), (28, 56)], H(452, g, 424), H(1, g, 0) - H(0, g, 0), AC, seg=12, micro=1) for i, g in enumerate([.5 + 2 * pi * k / 3 for k in range(3)])])
    pz = []
    for i in range(3):
        g = .5 + 2 * pi * i / 3; L = (1500, 1430, 1240)[i]; pz.append(tubo(f"fi{i}", [H(420 + (L - 420) * t, g - .20 * t * t, 424 + 70 * t * t + 16 * rum(t * 3, i, 2)) for t in [k / 8 for k in range(9)]], lambda t: 27, RO, seg=8, micro=1))
    fondi("fili", pz)
def spine():
    pz = []
    while len(pz) < 15:
        g, r = rn.uniform(-1.4, 1.4), rn.uniform(860, 1580); e = H(1, g, 0) - H(0, g, 0); d = (-DG * rn.uniform(.6, 1) + e * rn.uniform(-.3, .8) + X * rn.uniform(-.5, .5)).normalized(); b = H(r, g, 126); L = rn.uniform(260, 460); rr = rn.uniform(15, 22)
        pz.append(tubo(f"sp{len(pz)}", [b, b + d * L * .5 + e * rn.uniform(-8, 8), b + d * L], lambda t: rr * (1 - t) ** .8 + 1.2, SP, seg=5, micro=.05))
    fondi("spine", pz)
def tutto():
    motore(); maniglia(); asta(); grilletto(); archetto(); testa(); testina(); spine(); ruota(["cappuccio"], 5, "X", Q(0, 1340, 1160)); ruota(["archetto", "gommino", "morsetto", "bulloni"], 4, "Z", Q(0, 0, 5060)); ruota(["pomolo_filtro"], 9, "X", Q(-800, 180, 1180))
