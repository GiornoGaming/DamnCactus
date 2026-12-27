"""Rasoio di sicurezza, forma e misura dal disegno attrezzi_fila_it01: lungo 27 cm, come il rullo. Misure in unita' da 0,15 mm (1800 = 27 cm). In piedi: fondo del manico a z = 0, testa in alto.
La testa e' un guscio bombato inclinato di 45 gradi: il manico entra dal lato bombato, la lama sta dall'altro."""
AC, LA, SC = MAT["Acciaio"], MAT["Lama"], MAT["Scuro"]
def Q(x, a, z): return P(x, a, Y0 - z)
C = Q(0, 0, 1665); T = math.radians(45); NN = AV * sin(T) - SU * cos(T); VV = SU * sin(T) + AV * cos(T)      # normale verso il manico, direzione larga della testa
def H(x, v, n): return C + X * x + VV * v + NN * n
arco = lambda v: 60 * (1 - (v / 135) ** 2) - 60      # guscio: n = 0 in cima, -60 agli orli
def manico():
    ZR = [(0, 20), (4, 40), (16, 58), (36, 68), (70, 72), (300, 75), (620, 76), (900, 72), (1080, 68), (1120, 67), (1150, 66), (1175, 65), (1195, 64), (1215, 63), (1235, 62), (1300, 59), (1400, 55), (1500, 54), (1560, 54)]
    PI = [(0, .72), (1080, .74), (1120, .78), (1150, .83), (1175, .88), (1195, .93), (1215, .98), (1235, 1.05), (1600, 1.1)]; R = []; n = 28
    for z, r in ZR:
        k = next(i for i in range(len(PI) - 1) if PI[i + 1][0] >= z); t = (z - PI[k][0]) / (PI[k + 1][0] - PI[k][0]); pf = (PI[k][1] + (PI[k + 1][1] - PI[k][1]) * t) * r; pl = pf * 1.16; g = [2 * pi * (i + .5) / n for i in range(n)]
        R.append([Q(max(-pl, min(pl, cos(q) * r)), max(-pf, min(pf, sin(q) * r)), z) for q in g])
    giri("manico", R, AC, micro=2.5, ang=27)
    tornio("collare", [(50, 1478), (60, 1482), (66, 1492), (66, 1506), (59, 1514), (59, 1522), (68, 1530), (68, 1548), (62, 1556), (60, 1575), (62, 1610), (70, 1650), (74, 1690)], Q(0, 0, 0), SU, AC, seg=32, micro=1.5)
def testa():
    n = 14; vv = [-135 + 270 * i / n for i in range(n + 1)]; sez = [(v, arco(v)) for v in vv] + [(135, -92), (-135, -92)]; st = [(-368, .955), (-360, .985), (-350, 1), (350, 1), (360, .985), (368, .955)]
    t = giri("testa", [[H(x, v * k, (u + 50) * k - 50) for v, u in sez] for x, k in st], AC, micro=3, ang=32)
    for v0, v1, xx in ((84, 104, 300), (-106, -90, 285)): scava(t, [[H(x, v, u) for x, v in smussa([(-xx, v0, 8), (xx, v0, 8), (xx, v1, 8), (-xx, v1, 8)], 2)] for u in (30, -70)])
    for s in (-1, 1): scava(t, [[H(s * x, v * .70 * 1, -78 + (arco(v * .7) + 62) * .72) for v in (-120, -80, -40, 0, 40, 80, 120)] + [H(s * x, 84, -80), H(s * x, -84, -80)] for x in (400, 340)])
    for v0, v1, xx, nome in ((66, 80, 312, "labbro_su"), (108, 119, 312, "labbro_orlo"), (-86, -76, 296, "labbro_giu")):      # orli rialzati delle fessure
        giri(nome, [[H(x, v, arco(v) + o) for v, o in ((v0, -5), (v0 + 2, 5), ((v0 + v1) / 2, 7), (v1 - 2, 5), (v1, -5))] for x in (-xx, xx)], AC, micro=2)
    for s, l in ((-1, "sx"), (1, "dx")):      # nervature a tetto, dal collo verso i lati
        pp = [(40 + 220 * i / 9, 52 - 50 * (i / 9) ** 1.15) for i in range(10)]; tubo("nervo_" + l, [H(s * x, v, arco(v) + 1) for x, v in pp], lambda t: 8.5 - 3.5 * t, AC, seg=10, micro=1)
    fondi("viti", [tornio(f"vt_{i}", [(17, -8), (17, 5), (14, 8), (9, 8), (8, 4), (0, 4)], H(x, 42, arco(42) - 1), (NN + VV * .28).normalized(), AC, seg=16, micro=1) for i, x in enumerate((-262, 262))])
    giri("lama", [[H(x, v, u) for x, v in smussa([(-338, -152, 10), (338, -152, 10), (338, 152, 10), (-338, 152, 10)], 2)] for u in (-97.5, -92.5)], LA, micro=1.5)
    giri("piastra", [[H(x, v, u) for x, v in smussa([(-(352 - d), -(122 - d), 22), (352 - d, -(122 - d), 22), (352 - d, 122 - d, 22), (-(352 - d), 122 - d, 22)], 4)] for d, u in ((0, -98), (0, -110), (10, -122), (34, -132))], AC, micro=2)
def tutto():
    manico(); testa()
