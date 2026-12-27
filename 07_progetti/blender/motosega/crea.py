"""Motosega elettrica col filo strappato. Forme e misure dalla base scaricata Mini Chainsaw scan LOWPOLY (sixonetwo, CC-BY), ingrandita di 1,2 come la sega; mesh e colori rifatti: la scansione ha un marchio vero, la luce cotta e la catena fusa alla lama.
Misure in decimi di millimetro. In piedi: filo a z = 0, punta della barra in alto; il sopra della motosega e' +X, il motore guarda avanti.
Parti: la catena (maglie tutte uguali, a coppie, su un giro chiuso) e il grilletto."""
import random
from mathutils import noise
SC, AC, LA, CA, GO, NA, RA = (MAT[k] for k in ("Scocca", "Acciaio", "Lama", "Catena", "Gomma", "Nastro", "Rame")); rn = random.Random(5)
Z0 = 900                                  # quanto scende il filo sotto l'impugnatura
def Q(x, a, z): return P(x, a, Y0 - (z + Z0))
def rum(*p): return noise.noise(Vector(p))
AB, RB, ZT, ZR = -115, 372, 5640, 2960    # barra: profondita', mezza larghezza, centro della punta, centro del pignone
CORPO = [(150, 0, 110), (420, 1500, 420), (560, 2120, 200), (930, 2360, 130), (930, 2900, 150), (650, 3090, 150), (650, 3700, 110), (60, 3800, 150), (-820, 3150, 190), (-920, 1700, 260), (-930, 430, 260), (-190, 0, 130)]
VANO = [(-250, 1560, 110), (-190, 500, 170), (-330, 330, 110), (-690, 480, 170), (-720, 1560, 110)]
def rientra(poli, d):
    """Contorno (x, z, raggio) spostato in dentro di d, con i raggi che seguono (convessi piu' stretti, concavi piu' larghi)."""
    n = len(poli); ar = sum(poli[i - 1][0] * poli[i][1] - poli[i][0] * poli[i - 1][1] for i in range(n)); s = 1 if ar > 0 else -1; out = []
    for i, (x, z, r) in enumerate(poli):
        p = Vector((x, z)); u = (p - Vector(poli[i - 1][:2])).normalized(); w = (Vector(poli[(i + 1) % n][:2]) - p).normalized(); nu, nw = Vector((-u.y, u.x)) * s, Vector((-w.y, w.x)) * s
        m = (nu + nw).normalized(); q = p + m * (d / max(m.dot(nu), .3)); conv = (u.x * w.y - u.y * w.x) * s > 0; out.append((q.x, q.y, max(r - d, 6) if conv else r + d))
    return out
def sagoma(poli, a, d=0, n=6): return [Q(x, a, z) for x, z in smussa(rientra(poli, d) if d else poli, n)]
def piastra(nome, poli, st, mat, n=6, **k): return giri(nome, [sagoma(poli, a, d, n) for a, d in st], mat, **k)
def riquadro(x0, x1, z0, z1, r): return [(x0, z0, r), (x1, z0, r), (x1, z1, r), (x0, z1, r)]
def viti(nome, pp, verso, r=34):
    pz = []
    for i, (x, a, z) in enumerate(pp): pz.append(tornio(f"vv{i}", [(r, -12), (r, 8), (r - 6, 15), (r * .55, 15), (r * .5, 6), (0, 6)], Q(x, a, z), AV * verso, AC, seg=14, micro=.6))
    fondi(nome, pz)
def scocca():
    c = piastra("scocca", CORPO, [(-255, 78), (-238, 36), (-205, 10), (-165, 0), (165, 0), (205, 10), (238, 36), (255, 78)], SC, 8, micro=1.2, ang=40)
    scava(c, [sagoma(VANO, a, d, 6) for a, d in ((-275, -75), (-240, -34), (-200, -8), (-165, 0), (165, 0), (200, -8), (240, -34), (275, -75))])      # impugnatura coi bordi tondi
    scava(c, [sagoma(riquadro(-475, 475, 2470, 3990, 40), a, 0, 3) for a in (-196, -36)])                    # sede della barra
    scava(c, [sagoma(riquadro(-330, -40, 1110, 1625, 30), a, 0, 3) for a in (-112, 112)])                    # sede del grilletto
    piastra("carter", [(480, 1900, 170), (520, 3560, 130), (90, 3660, 150), (-700, 3080, 170), (-800, 1790, 200)], [(225, 0), (300, 0), (330, 14), (345, 46)], SC, 6, micro=1.2, ang=40)
    piastra("fianco", [(430, 2060, 150), (520, 3540, 120), (60, 3640, 150), (-690, 3080, 170), (-770, 2180, 200)], [(-235, 0), (-285, 0), (-306, 12), (-314, 40)], AC, 6, micro=1.2, ang=40)
    viti("viti_dietro", [(340, -312, 2230), (420, -312, 3400), (-560, -312, 3030), (-620, -312, 2330)], -1); viti("viti_davanti", [(420, 343, 3420), (-560, 343, 3020), (250, 250, 700), (-800, 250, 640), (860 - 60, 250, 2630)], 1)
    fondi("dadi", [tornio(f"dd{i}", [(96, -6), (96, 10), (62, 12), (62, 56), (54, 64), (40, 64), (40, 92), (32, 100), (0, 100)], Q(x, -312, z), -AV, AC, seg=12, micro=1) for i, (x, z) in enumerate(((0, 2830), (0, 3230)))])
    piastra("artiglio", [(420, 3560, 10), (420, 3990, 14), (330, 3780, 10), (240, 4010, 14), (150, 3790, 10), (60, 4000, 14), (-40, 3800, 10), (-40, 3560, 10)], [(268, 0), (306, 0)], AC, 2, micro=5)
def motore():
    o = Q(-330, 0, 2285); R = 520; tornio("motore", [(R + 60, 290), (R + 60, 352), (R + 44, 372), (R + 4, 384), (R, 400), (R - 4, 1170), (R + 18, 1182), (R + 24, 1200), (R + 24, 1330), (R + 10, 1356), (R - 24, 1362), (R - 44, 1350), (R - 50, 1290), (R - 50, 1262)], o, AV, SC, seg=40, micro=2)
    tornio("fondo_motore", [(R - 30, 1240), (R - 30, 1268), (0, 1268)], o, AV, GO, seg=32, micro=.5)
    pz = []
    for i in range(16):
        g = 2 * pi * i / 16; d, t = X * cos(g) + SU * sin(g), SU * cos(g) - X * sin(g)
        pz.append(giri(f"rg{i}", [[o + d * r + t * (s * w) + AV * a for s, a in ((-1, 1255), (1, 1255), (1, h), (-1, h))] for r, w, h in ((120, 13, 1348), (R - 38, 27, 1348))], SC, micro=4))
    fondi("raggiera", pz); tornio("mozzo", [(150, 1255), (150, 1346), (136, 1362), (60, 1366), (52, 1354), (0, 1354)], o, AV, SC, seg=24, micro=2)
    fondi("alette", [tornio(f"al{i}", [(R - 14, t), (R + 22, t + 6), (R + 22, t + 30), (R - 14, t + 36)], o, AV, SC, seg=40, micro=1.5) for i, t in enumerate((470, 560, 650))])
def manico():
    o = Q(800, 0, 2630); tornio("manico", [(150, 200), (176, 246), (176, 300), (150, 330), (134, 360), (134, 1330), (150, 1344), (166, 1360), (166, 1420), (146, 1452), (90, 1466), (0, 1468)], o, AV, SC, seg=24, micro=2)
    tornio("gommino", [(130, 940), (154, 946)] + [p for i in range(7) for p in ((154, 952 + i * 52), (154, 978 + i * 52), (142, 984 + i * 52), (142, 998 + i * 52))] + [(154, 1316), (130, 1326)], o, AV, GO, seg=24, micro=.8)
    for nome, t0, t1, su, pend, seme in (("nastro_a", 380, 640, 8, 30, 1), ("nastro_b", 560, 840, 16, -34, 6)):
        R = []; n = 28
        for t, q in ((0, -8), (0, su), (.2, su + 1), (.4, su), (.6, su + 1), (.8, su), (1, su), (1, -8)):
            R.append([o + AV * (t0 + (t1 - t0) * t + pend * cos(g) + 8 * sin(3 * g + seme) * (t - .5)) + (X * cos(g) + SU * sin(g)) * (134 + q + (4 * rum(2 * cos(g), 2 * sin(g), t * 3 + seme) if q > 0 else 0)) for g in [2 * pi * i / n for i in range(n)]])
        giri(nome, R, NA, micro=.8, ang=50)
    tornio("tappo_olio", [(120, -30), (120, 16), (104, 26), (104, 40)] + [(118, 46), (122, 60), (122, 130), (112, 148), (60, 154), (0, 154)], Q(500, 0, 1905), (X - SU * .22).normalized(), GO, seg=16, micro=2)
def barra():
    b = smussa([(-RB, 2560, 60), (RB, 2560, 60)] + [(RB * cos(g), ZT + RB * sin(g), 0) for g in [pi * i / 18 for i in range(19)]], 4)
    giri("barra", [[Q(x * k, AB + a, z if z < ZT else ZT + (z - ZT) * k) for x, z in b] for a, k in ((-24, .985), (-18, 1), (18, 1), (24, .985))], LA, micro=.8, ang=30)
    fondi("borchie", [tornio(f"br{i}{s}", [(22, -6), (22, 4), (15, 9), (0, 10)], Q(x, AB + s * 24, z), AV * s, AC, seg=10, micro=.5) for s in (-1, 1) for i, (x, z) in enumerate([(0, ZT)] + [(130 * cos(g), ZT + 130 * sin(g)) for g in [pi / 2 + 2 * pi * k / 5 for k in range(5)]])])
def catena():
    """Giro chiuso attorno alla barra: maglie a coppie, una liscia e una col dente (un dente a destra, uno a sinistra)."""
    r = RB + 30; tr = ZT - ZR; L = 2 * tr + 2 * pi * r; n = 4 * round(L / 140 / 4); p = L / n
    def punto(s):
        s %= L
        if s < tr: return Vector((r, ZR + s)), Vector((0, 1))
        s -= tr
        if s < pi * r: g = s / r; return Vector((r * cos(g), ZT + r * sin(g))), Vector((-sin(g), cos(g)))
        s -= pi * r
        if s < tr: return Vector((-r, ZT - s)), Vector((0, -1))
        g = (s - tr) / r; return Vector((-r * cos(g), ZR - r * sin(g))), Vector((sin(g), -cos(g)))
    pz = []
    for i in range(n):
        c, t = punto((i + .5) * p); o = Q(c.x, AB, c.y); T_ = X * t.x + SU * t.y; F = X * t.y - SU * t.x; h = p * .5      # T_ avanti, F fuori dalla barra
        prof = [(-h * 1.10, -26), (h * 1.10, -26), (h * 1.16, 6), (h * .9, 26), (-h * .9, 26), (-h * 1.16, 6)]
        w = 30 if i % 2 else 43; pz.append(giri(f"mg{i}", [[o + T_ * u + F * f + AV * a for u, f in prof] for a in (-w, w)], CA, micro=3))
        if i % 2:
            s = 1 if i % 4 == 1 else -1; de = [(-h * .95, 14), (h * .80, 14), (h * 1.0, 86), (h * .30, 74), (-h * .75, 48)]; pz.append(giri(f"dn{i}", [[o + T_ * u + F * f + AV * a for u, f in de] for a in sorted((s * 8, s * 58))], CA, micro=3))
        else: pz.append(tornio(f"pn{i}", [(15, -50), (15, 50)], o + T_ * h * .55, AV, CA, seg=8, micro=1))
    fondi("catena", pz)
def grilletto():
    gr = [(-90, 1505, 30), (-90, 1150, 30), (-330, 1165, 40), (-420, 1190, 50), (-375, 1330, 120), (-400, 1450, 60), (-300, 1500, 60)]
    piastra("grilletto", gr, [(-92, 16), (-80, 4), (-66, 0), (66, 0), (80, 4), (92, 16)], GO, 4, micro=.8, ang=40)
def filo():
    o = Q(-20, 0, 25); tornio("guaina", [(128, 0), (128, 40), (112, 60)] + [q for i in range(4) for q in ((112 - i * 9, 66 + i * 62), (112 - i * 9, 98 + i * 62), (92 - i * 9, 104 + i * 62), (92 - i * 9, 122 + i * 62))] + [(62, 330), (40, 334)], o, -SU, GO, seg=18, micro=1)
    pt = [(-20, 0, -260), (-20, 0, -430), (-60, -20, -600), (-210, -60, -760), (-450, -110, -830), (-690, -150, -760), (-850, -170, -590), (-960, -165, -430)]; q = [Vector(p) for p in pt]; q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]; f = []
    for i in range(1, len(q) - 2):
        for k in range(4): t = k / 4; f.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    f.append(q[-2]); p = [Q(*c) for c in f]; tubo("filo", p, 58, GO, seg=14, micro=1.5); d = (p[-1] - p[-2]).normalized(); l = d.cross(AV).normalized(); pz = []
    for i, (s, h) in enumerate(((1, .2), (-1, .5), (.1, -1))):
        v = l * (s * 24) + AV * (h * 22); m = [GO, RA][0]; pz.append(tubo(f"an{i}", [p[-1] + v - d * 30, p[-1] + v + d * 70, p[-1] + v * 1.9 + d * (130 + 20 * i)], 19, RA if i != 1 else GO, seg=8, micro=1))
    fondi("trefoli", [pz[0], pz[2]]); pz[1].name = pz[1].data.name = "anima"
    c = p[-1] + l * -24 + AV * 11; fondi("rame", [tubo(f"rm{i}", [p[-1] + d * 100 + l * -38 + AV * 18, p[-1] + d * (190 + 12 * i) + l * (-50 + 22 * (i - 1.5)) + AV * (24 + 14 * (i % 2)), p[-1] + d * (250 + 18 * i) + l * (-60 + 40 * (i - 1.5)) + AV * (30 + 30 * (i % 2) - 10)], lambda t: 6 - 3 * t, RA, seg=6, micro=.3) for i in range(4)])
def tutto():
    scocca(); motore(); manico(); barra(); catena(); grilletto(); filo(); ruota(["tappo_olio"], 4, "Y", Q(500, 0, 1905))
