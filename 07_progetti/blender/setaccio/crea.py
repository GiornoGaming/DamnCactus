"""Setaccio da cercatore: cerchio di legno curvato a vapore con la giunta a vista legata col cuoio, rete di ferro intrecciata con due fili rotti, manico tozzo rattoppato.
Nessuna base adatta (Fab, cataloghi CC0, SimReady, Sketchfab, 2026-12-30): il setaccio nelle librerie non c'e'. Forme nostre, nella famiglia di pettine e decespugliatore.
Misure in millimetri; 52 cm. In piedi: manico in basso, il cerchio guarda avanti (a > 0 = verso chi guarda)."""
from mathutils import noise
LE, FE, RE, NA, CU = (MAT[k] for k in ("Legno", "Ferro", "Rete", "Nastro", "Cuoio"))
def Q(x, a, z): return P(x, a, Y0 - z)
def rum(*p): return noise.noise(Vector(p))
ZC, RE_ = 330, 188      # centro e raggio esterno del cerchio
def H(r, g, a):      # g: 0 a destra, pi/2 in alto; il cerchio e' un po' ovale
    k = 1 + .014 * cos(2 * g + .6) + .005 * sin(3 * g); return Q(r * k * cos(g), a, ZC + r * k * sin(g))
def spira(nome, g0, g1, r0, r1, sp, a0, a1, n, seme, mat, **k):
    """Listello curvato: parte a raggio r0 e finisce a r1, sopra il proprio inizio."""
    R = []; n = nn(n, 24)
    for i in range(n + 1):
        t = i / n; g = g0 + (g1 - g0) * t; q = min(t, 1 - t) * n; s = .62 if q < .5 else 1      # teste assottigliate
        r = r0 + (r1 - r0) * sm_(.80, .97, t); w = 2.2 * rum(cos(g) * 2, sin(g) * 2, seme); b0, b1 = a0 + 2.4 * rum(cos(g) * 1.4, sin(g) * 1.4, seme + 5), a1 + 2.4 * rum(cos(g) * 1.4, sin(g) * 1.4, seme + 9)
        R.append([H(r + w + d, g, a) for d, a in smussa([(-sp * s, b0, 2.6), (0, b0, 2.6), (0, b1, 2.6), (-sp * s, b1, 2.6)], 2)])
    return giri(nome, R, mat, micro=.8, ang=40, **k)
def sm_(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def cerchio():
    # la coda si accavalla sopra la testa in alto a destra: si vede lo scalino
    spira("cerchio", .62, .62 + 2 * pi + .74, RE_ - 11.5, RE_ + 1.5, 11.5, -42, 40, 76, 3, LE)
    spira("cerchietto", 2.2, 2.2 + 2 * pi - .05, RE_ - 25, RE_ - 25, 7, -34, -4, 60, 8, LE)      # tiene la rete, di dietro
    spira("battuta", 4.0, 4.0 + 2 * pi - .06, RE_ - 25.5, RE_ - 25.5, 6.5, 2, 15, 60, 12, LE)      # e davanti
    pz = []      # lacci di cuoio sulla giunta: due file di punti a croce
    for i, (g, inc) in enumerate(((.80, .055), (.80, -.055), (1.17, .055), (1.17, -.055))):
        u = 3.4 * (i % 2); p = [(-37, -26), (-43, -24), (-45, -20), (-45.5, -8), (-44.5, -.5), (-41, 2.8), (-34, 3.6 + u * .3), (-13, 4 + u), (13, 4 + u), (33, 3.6 + u * .3), (40, 2.8), (43.5, -.5), (44.5, -8), (44, -20), (42, -24), (36, -26)]; pz.append(tubo(f"la{i}", [H(RE_ + .5 + r, g + inc * max(-1, min(1, a / 36)), a - 1) for a, r in p], 4.3, CU, seg=7, micro=.3))
    fondi("lacci", pz)
    pz = []      # chiodini
    for i in range(12):
        g = .3 + 2 * pi * i / 12 + .09 * rum(i, 2, 1); a = (24 if i % 2 else -24) + 5 * rum(i, 5, 3)
        if .55 < g % (2 * pi) < 1.45 or 4.45 < g % (2 * pi) < 4.98: continue
        d = (H(2, g, 0) - H(1, g, 0)).normalized(); pz.append(tornio(f"ch{i}", [(5.6, -3), (5.6, 1), (4.2, 2.6), (0, 3.4)], H(RE_ - 11.5, g, a), d, FE, seg=8, micro=.4))
    fondi("chiodi", pz)
def rete():
    """Fili veri che passano sopra e sotto. Passo largo, da cartone; due fili rotti con le punte arricciate."""
    pas, r, amp = 22, 2.6, 2.5; Rm = RE_ - 26; n = int(Rm // pas); pz = []; b = -1.5
    for v in (0, 1):
        for i in range(-n, n + 1):
            u = i * pas + 1.6 * rum(i * .7, v, 4); L = math.sqrt(max(Rm ** 2 - u * u, 0)) + 9
            if L < 26: continue
            m = int(2 * L / pas * 2); T = []
            for k in range(m + 1):
                s = -L + 2 * L * k / m; j = s / pas; h = amp * cos(pi * (j + i + v)); im = -7 * (1 - (u * u + s * s) / Rm ** 2)      # imbarcata al centro
                T.append((s, h + im * (1 if u * u + s * s < Rm ** 2 else 0), u + .9 * rum(s / 40, i, v + 7)))
            punto = lambda s, h, w: Q(s, b + h, ZC + w) if v == 0 else Q(w, b + h, ZC + s)
            tr = [T]
            if (v, i) == (0, 1): tr = [[t for t in T if t[0] < 12], [t for t in T if t[0] > 76]]
            if (v, i) == (1, 2): tr = [[t for t in T if t[0] < -8], [t for t in T if t[0] > 60]]
            for q, t in enumerate(tr):
                pt = [punto(*c) for c in t]
                if len(tr) > 1:      # punta arricciata verso chi guarda
                    e = t[-1] if q == 0 else t[0]; d = 1 if q == 0 else -1; c = [punto(e[0] + d * 12 * sin(a), e[1] + 12 * (1 - cos(a)) * 1.15, e[2] + d * 2.5 * a) for a in (.5, 1.1, 1.8, 2.6)]; pt = pt + c if q == 0 else c[::-1] + pt
                pz.append(tubo(f"fr{v}_{i}_{q}", pt, r, RE, seg=5, micro=.05))
    fondi("rete", pz)
def manico():
    # testa svasata che abbraccia il cerchio, corpo tornito a mano, foro per appenderlo
    R = []
    for z, w, d, r in ((0, 13, 11, 8), (3, 18, 15, 11), (14, 21, 17, 14), (40, 19.5, 16.5, 14), (74, 16.5, 15, 13), (104, 17, 15.5, 12), (124, 22, 18, 11), (140, 34, 23, 10), (150, 46, 26, 9), (156, 52, 27, 8)):
        k = 1.2 * (1 + .05 * rum(z / 30, 2, 3)); d = d * 1.15; cx = 2.6 * sin(z / 62) + 1.4 * rum(z / 50, 9, 1); q = smussa([(-w * k, -d, r), (w * k, -d, r), (w * k, d, r), (-w * k, d, r)], 4)
        R.append([Q(x + cx, a, z + (ZC - math.sqrt(max((RE_ - 14.5) ** 2 - x * x, 0)) - 156 + 2.0 if z == 156 else 0)) for x, a in q])
    giri("manico", R, LE, micro=1, ang=42)
    # due staffe di latta avvitate dal manico al cerchio
    for s, nome in ((1, "staffa_avanti"), (-1, "staffa_dietro")):
        a = s * 41; pr = [(88, s * 18.6), (118, s * 20.6), (134, s * 27), (147, s * 39), (153, s * 41.4), (169, s * 42.2)]
        rg = [[Q(1.6 + w, d + e, z) for w, e in ((-lw, 0), (lw, 0), (lw, s * 2.6), (-lw, s * 2.6))] for (z, d), lw in zip(pr, (13, 14, 14, 14, 14, 11))]; giri(nome, rg, FE, micro=.6)
    fondi("viti", [tornio(f"vi{i}", [(6, -2), (6, 1.4), (4.6, 3), (1.4, 3.2), (1.2, 2), (0, 2)], Q(2 + (1.5 if i % 2 else -1), a, z), AV * s, FE, seg=10, micro=.3) for i, (z, a, s) in enumerate(((101, 21.8, 1), (161, 44, 1), (101, -21.8, -1), (161, -44, -1)))])
    # nastro sulla crepa
    for i, (z0, z1, se, di) in enumerate(((44, 68, 1, 3), (58, 80, 4, -3.4))):
        G = []
        for t, o in ((0, -1), (0, 1.0), (.2, 1.9), (.4, .9), (.62, 2.0), (.8, 1.0), (1, 1.4), (1, -1)):
            g = []
            for j in range(26):
                q = 2 * pi * j / 26; c, e = cos(q), sin(q); f = 1 / (abs(c) ** 3 + abs(e) ** 3) ** (1 / 3); z = z0 + (z1 - z0) * t + di * sin(q + se) + 3.4 * rum(c * 2, e * 2, se); wx, wa = 24.2 + 1.3 * i - .055 * (z - 46), 20.4 + 1.3 * i - .035 * (z - 46)
                g.append(Q(1.8 + (wx + o) * c * f * .97, (wa + o) * e * f * .97, z))
            G.append(g)
        giri(f"nastro_{i}", G, NA, chiuso=True, micro=.15, ang=50)
    f = []      # cordino di cuoio avvolto in fondo, con la punta che pende
    for q in range(43): g = 2 * pi * q / 12; c, e = cos(g), sin(g); k = 1 / (abs(c) ** 3 + abs(e) ** 3) ** (1 / 3); f.append(Q(1.4 + 25.2 * c * k * .96, 21 * e * k * .96, 15 + 5.4 * q / 12))
    e = f[-1]; f += [e + X * -8 + AV * 3 - SU * 2, e + X * -13 + AV * 5 - SU * 9, e + X * -14 + AV * 6 - SU * 18]; tubo("laccio", f, 2.7, CU, seg=6)
def tutto():
    cerchio(); rete(); manico(); ruota(["cerchio", "cerchietto", "battuta", "lacci", "chiodi", "rete"], 1.6, "Y", Q(0, 0, 160))
