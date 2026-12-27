"""Macchinetta di Damn Cactus, dal disegno. Misure in mm ricavate dalla camera ricostruita (errore sotto 5 px, prova del 2026-12-25 in _sandbox/Gara3D).
Le parti che si muovono o si scambiano sono in asset.json, "parti"; ammacca() rende la lamiera meno dritta (regola 19).
Q(x, a, z): x dal centro verso destra di chi guarda, a davanti al piano dello sportello, z da terra.

PARTE            FORMA VISTA NEL DISEGNO                                                  STRUMENTO
sportello        lastra spessa 146 con bordi tondi 45, vano a finestra, vano cassetto      lastra + tagli
corpo            cassa dietro, fessura sottile tra i due, spigoli tondi                    lastra + tagli
cornice          nastro di ferro bombato attorno al vetro, angoli tondi 75                 cornice chiusa
colonna          piastra stretta con cappuccio, fessura, tasti incassati, mensola, tasca   lastra + tagli, profili
contatore        piastra con 4 viti, tre rulli avorio tra due guance, manovella            lastra, torniti, tubo
imbuto           cono di lamiera con labbro e collo dritto, staccato dal muro              tornito, staffa
spine            coni lunghi un po' curvi: ciuffo sopra, ciuffo sotto, mucchio a terra     coni
pannello         cornice di alluminio, celle, inclinato 45 gradi, legato col filo          cornice, tubi
vetrina          ripiani, molle; pinzetta, pettine, nastro, sega appesi a ganci             profili, tubi
retro            griglia di sfiato (nel disegno non si vede: scelta nostra)                 lastra, listelli
"""
import random
AR, FE, FS, AC, FI, IN, TA, RU, LE, NA, CA, CE, SP, LA, VE = (MAT[k] for k in ("Arancio", "Ferro", "FerroScuro", "Acciaio", "Filo", "Interno", "Tasti", "Rulli", "Legno", "Nastro", "Cartone", "Celle", "Spine", "Lamiera", "Vetro"))
_oggetto, _conto = oggetto, [0]
def oggetto(nome, *a, **k):      # i nomi corti sono pezzi provvisori da fondere: devono essere tutti diversi
    if len(nome) <= 3: _conto[0] += 1; nome = f"{nome}_{_conto[0]}"
    return _oggetto(nome, *a, **k)
W, PR, H, DAV = 1234, 868, 1750, 434
def Q(x, a, z): return P(x, DAV + a, Y0 - z)
def rr(w, h, r, cx, cz, a, ins=0, n=6): return [Q(cx + x, a, cz + z) for x, z in smussa([(sx * (w / 2 - ins), sz * (h / 2 - ins), max(r - ins, 1.5)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n)]
def lastra(nome, w, h, r, staz, cx, cz, mat, n=6, **k): return giri(nome, [rr(w, h, r, cx, cz, a, i, n) for i, a in staz], mat, **k)
def cornice(nome, w, h, r, prof, cx, cz, mat, n=6, **k): return giri(nome, [rr(w, h, r, cx, cz, a, i, n) for i, a in prof], mat, chiuso=True, **k)
def vasca(nome, w, h, r, a0, a1, sp, cx, cz, mat): return lastra(nome, w, h, r, [(sp, a1 + sp), (sp, a0), (0, a0), (0, a1)], cx, cz, mat, n=3, micro=1)
def prof_x(nome, poli, x0, x1, mat, **k): return giri(nome, [[Q(x, a, z) for a, z in poli] for x in (x0, x1)], mat, **k)
def sagoma(nome, poli, a0, a1, mat, **k): return giri(nome, [[Q(x, a, z) for x, z in poli] for a in (a0, a1)], mat, **k)
def scatola(nome, x, a, z, mat, **k): return giri(nome, [[Q(q, a[0], z[0]), Q(q, a[1], z[0]), Q(q, a[1], z[1]), Q(q, a[0], z[1])] for q in x], mat, **k)
def tondo(R, k, t0, t1, seg):      # quarto di raccordo: (rientro, a)
    return [(R * (1 - cos(t)), k * R * sin(t)) for t in [t0 + (t1 - t0) * i / nn(seg) for i in range(nn(seg) + 1)]]
def curva(p, passi=5):
    p = [Vector(q) for q in p]; q = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []; passi = nn(passi)
    for i in range(1, len(q) - 2):
        for s in range(passi): t = s / passi; o.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (-q[i - 1] + 3 * q[i] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return o + [p[-1]]
def tubo(nome, p, r, mat, seg=8, **k):      # terna trasportata: non si torce
    seg = seg if D >= 1 else max(5, seg - 2); R = []; t0 = (p[1] - p[0]).normalized(); u = t0.orthogonal().normalized()
    for i, c in enumerate(p):
        t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized(); u = (u - t * u.dot(t)).normalized(); w = t.cross(u); q = r(i / (len(p) - 1)) if callable(r) else r
        R.append([c + (u * cos(2 * pi * j / seg) + w * sin(2 * pi * j / seg)) * q for j in range(seg)])
    return giri(nome, R, mat, micro=k.pop("micro", .3), ang=k.pop("ang", 80), **k)      # 80: si smussano solo le punte, non i lati del tubo
def anello(nome, prof, o, asse, mat, seg, **k):
    """Solido di rivoluzione cavo: profilo chiuso [(raggio, t)] fatto girare, senza tappi."""
    seg = lati(seg); asse = asse.normalized(); u = asse.cross(AV if abs(asse.dot(AV)) < .9 else X).normalized(); w = asse.cross(u)
    return giri(nome, [[o + asse * t + (u * cos(2 * pi * i / seg) + w * sin(2 * pi * i / seg)) * q for q, t in prof] for i in range(seg)], mat, chiuso=True, **k)
def fondi(nome, obs):
    """Pezzi uguali in un oggetto solo: isole UV rinumerate, stessi modificatori del primo."""
    a = obs[0]; bm = bmesh.new(); li = bm.faces.layers.int.new("isola"); bm.faces.layers.int.new("taglio"); base = 0
    for o in obs:
        n = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f[li] += base
        base = max(f[li] for f in bm.faces) + 1
    bm.to_mesh(a.data); bm.free()
    for o in obs[1:]: bpy.data.objects.remove(o, do_unlink=True)
    a.name = a.data.name = nome; return a
def taglia(ob, w, h, r, a0, a1, cx, cz):
    t = lastra("taglio_" + ob.name + str(int(cz)), w, h, r, [(0, a1), (0, a0)], cx, cz, ob.data.materials[0], n=4)
    for q in t.data.attributes["isola"].data: q.value += 50 + len(ob.modifiers) * 10
    t.modifiers.clear(); HS.as_cutter(t, ob); HS.add_boolean(ob, t)

FIN = (820, 1172, 75, -105, 1058); VANO = (762, 1114, 48, -105, 1058); CASS = (606, 160, 16, -97, 254)
def cassa():
    s = lastra("sportello", W, H, 46, [(6, -146), (0, -140)] + [(i, a - 44) for i, a in tondo(44, 1, 0, pi / 2 * .97, 6)], 0, H / 2, AR, micro=1.2)
    c = lastra("corpo", W - 6, H - 5, 44, [(7, -153), (0, -160)] + [(i, -PR + 38 + a) for i, a in tondo(38, -1, 0, pi / 2 * .97, 5)], 0, H / 2 - .5, AR, micro=1.2)
    cornice("gomma", W - 40, H - 40, 30, [(0, -160), (0, -145), (60, -145), (60, -160)], 0, H / 2, IN, n=3, micro=.5)
    for o, a0, a1 in ((s, 60, -200), (c, -100, -620)): taglia(o, *VANO[:3], a0, a1, *VANO[3:])
    for o, a0, a1 in ((s, 60, -200), (c, -100, -260)): taglia(o, *CASS[:3], a0, a1, *CASS[3:])
    vasca("interno", 760, 1112, 47, -149, -610, 6, -105, 1058, IN); vasca("fondo_cassetto", 604, 158, 15, -149, -240, 4, -97, 254, FS)
    cornice("stipite", 760, 1112, 47, [(0, -1), (0, -146), (6, -146), (6, -1)], -105, 1058, IN, n=3, micro=.6); cornice("stipite_cassetto", 604, 158, 15, [(0, -8), (0, -146), (4, -146), (4, -8)], -97, 254, FS, n=3, micro=.6)
    lastra("vetro", 747, 1099, 41, [(0, -14), (0, -9)], -105, 1058, VE, micro=.3)
    bombata = lambda t, a: [(t + 6, -4), (0, -4), (0, a * .55), (t * .16, a * .88), (t * .38, a), (t * .62, a), (t * .86, a * .84), (t, a * .5), (t, a * .2), (t + 6, 1)]
    cornice("cornice", *FIN[:3], bombata(32, 23), *FIN[3:], FE, n=8, micro=1.2)
    cornice("cornice_cassetto", 672, 226, 40, bombata(32, 20), -97, 254, FE, micro=1.2)
    f = lastra("sportellino", 588, 139, 8, [(0, -34), (0, -26), (3, -23)], -97, 256.5, FS, n=3); ruota([f.name], -5, "X", Q(-97, -28, 326))
    for n, z in (("su", 1412), ("giu", 368)):
        fondi("cerniera_" + n, [tornio(f"cern{i}", cil(15, z - 66 + i * 44.5, z - 66 + i * 44.5 + 41, 3, 3, 2), Q(-W / 2 - 7, -146, 0), SU, FE, seg=16, micro=.8) for i in range(3)] + [tornio("cern_p", [(9, z - 70), (9, z + 72)], Q(-W / 2 - 7, -146, 0), SU, FE, seg=10, micro=.8)])
        scatola("ala_sportello_" + n, (-W / 2 - 3.5, -W / 2 + 6), (-141, -118), (z - 66, z + 66), FE, micro=1); fondi("ala_corpo_" + n, [scatola("al2", (-W / 2 - 3.5, -W / 2 + 6), (-174, -151), (z - 66, z + 66), FE, micro=1)])
    lastra("piastra_retro", 560, 300, 22, [(0, -PR - 9), (0, -PR + 14)], 0, 1210, FE, micro=1.2)
    fondi("griglia", [giri("gr", [[Q(x, a, z) for a, z in ((-PR - 6, k), (-PR - 21, k - 15), (-PR - 17, k - 18), (-PR - 6, k - 7))] for x in (-228, 228)], FS, micro=.8) for k in range(1112, 1330, 34)] + [tornio("gv", [(9, 7), (9, 12), (5, 15), (0, 16)], Q(x, -PR, z), -AV, FS, seg=10, micro=.5) for x in (-255, 255) for z in (1085, 1335)])
    fondi("piedini", [tornio("pd", cil(34, -2, 8, 1, 1, 1), Q(x, a, 0), SU, FS, seg=16, micro=.5) for x in (-520, 520) for a in (-240, -780)])

def vetrina():
    rip = []
    for z in (1358, 1056, 767): rip += [scatola("r1", (-474, 264), (-600, -92), (z - 12, z - 2), FE, micro=1), scatola("r2", (-474, 264), (-92, -80), (z - 43, z), FE, micro=2)]
    fondi("ripiani", rip)
    ml = []
    for z in (1432, 1130, 841, 577):
        for i, x in enumerate((-317, -88, 141)):
            g = 2.3; n = round(g * (24 if D >= 1 else 22)); f = random.Random(int(z + x)).uniform(0, 6)
            ml.append(tubo("m", [Q(x + 68 * cos(f + 2 * pi * g * k / n), -112 - 200 * k / n, z + 68 * sin(f + 2 * pi * g * k / n)) for k in range(n + 1)], 4.2, AC, seg=6))
    fondi("molle", ml)
    # pinzetta: due bracci che si toccano in alto, punte piegate in dentro
    bracci = []
    for s in (-1, 1): bracci.append(spazza("b", [(0, s * 4, 13), (60, s * 7, 14), (180, s * 17, 13), (290, s * 27, 11), (345, s * 31, 8), (372, s * 26, 4)], Q(-362, -46, 1362), -SU, X, 5, AC, micro=1))
    fondi("pinzetta", bracci + [scatola("t", (-370, -354), (-52, -40), (1330, 1368), AC, micro=2)])
    # pettine: dorso a destra che si allarga, denti a sinistra
    d = []; n = 19; z0, z1 = 1062, 1352
    for i in range(n): a = z0 + (z1 - z0) * i / n; d += [(-160, a), (-212, a + 1.5), (-212, a + 6.5), (-160, a + 8)]
    sagoma("pettine", [(-206, 1052), (-206, 1057)] + d[:0] + [p for p in d] + [(-206, 1356), (-206, 1366), (-124, 1366), (-108, 1340), (-101, 1240), (-104, 1130), (-118, 1052)], -50, -40, AC, micro=1)
    # nastro: anello, anima di cartone, linguetta
    anello("nastro", smussa([(59, -36, 0), (106, -36, 4), (106, 36, 4), (59, 36, 0)], 2), Q(-91, -58, 890), AV, NA, seg=40, micro=1)
    anello("anima", [(60, -37.5), (60, 37.5), (53, 37.5), (53, -37.5)], Q(-91, -58, 890), AV, CA, seg=32, micro=.8)
    sagoma("linguetta", [(-92, 1000), (-150, 987), (-190, 955), (-222, 905), (-262, 880), (-262, 876), (-219, 899), (-186, 950), (-147, 983), (-92, 996)], -92, -24, NA, micro=.8)
    # sega a mano (il coltello del disegno e' uscito dal gioco il 2026-12-23): manico di legno ad anello, lama che si stringe, denti a sinistra
    tubo("manico", curva([Q(x, -48, z) for x, z in ((98, 1128), (84, 1180), (76, 1258), (90, 1322), (120, 1344), (150, 1318), (156, 1240), (150, 1172), (140, 1126))], 4), lambda t: 14.5 + 2.5 * sin(pi * t), LE, seg=8, micro=.8)
    sagoma("ceppo", smussa([(66, 1086, 10), (166, 1086, 10), (172, 1140, 22), (120, 1158, 60), (70, 1144, 18)], 4), -63, -33, LE, micro=4)
    d = []; z0, z1, n = 792, 1078, 20; bx = lambda z: 112 - 44 * (z - 780) / 300
    for i in range(n): a = z0 + (z1 - z0) * i / n; q = (z1 - z0) / n; d += [(bx(a), a), (bx(a) - 9, a + q * .82)]
    sagoma("lama", [(166, 1092), (150, 784), (118, 782)] + d + [(bx(1080), 1080), (72, 1092)], -50.5, -45.5, AC, micro=.6)
    fondi("rivetti", [tornio("rv", [(7, -2), (7, 1), (5, 3)], Q(x, -33, z), AV, FE, seg=10, micro=.4) for x, z in ((92, 1112), (146, 1112))])
    # ganci
    g = []
    for x, z in ((-362, 1366), (-121, 1350)): g.append(tubo("g", curva([Q(x, -86, 1343), Q(x, -62, 1345), Q(x, -38, z - 4), Q(x, -28, z), Q(x, -29, z + 12)], 3), 3, FI, seg=6))
    g.append(tubo("g", curva([Q(119, a, z) for a, z in ((-86, 1346), (-77, 1334), (-62, 1322), (-36, 1322), (-25, 1334), (-26, 1346))], 3), 3, FI, seg=6))
    g.append(tubo("g", curva([Q(-91, -84, 1040), Q(-91, -64, 1040), Q(-88, -44, 1010), Q(-76, -16, 990), Q(-86, -14, 960), Q(-93, -30, 942), Q(-93, -70, 944)], 3), 3, FI, seg=6)); fondi("ganci", g)

def colonna():
    c = lastra("colonna", 192, 790, 34, [(0, -4), (0, 18), (3, 24), (9, 28)], 467, 894, FE, micro=1.5); s = bpy.data.objects["sportello"]
    taglia(c, 134, 262, 10, 60, 17, 468, 946); taglia(c, 128, 36, 5, 60, -40, 468, 1163); taglia(c, 104, 104, 10, 60, -40, 473, 650)
    taglia(s, 124, 32, 4, 60, -70, 468, 1163); taglia(s, 100, 100, 8, 60, -115, 473, 650)
    vasca("fessura", 123, 31, 4, 10, -65, 3, 468, 1163, IN); vasca("tasca", 99, 99, 8, 14, -110, 3, 473, 650, FS)
    lastra("tastiera", 132, 260, 9, [(0, 8), (0, 18)], 468, 946, FS, n=3, micro=.8)
    fondi("tasti", [lastra("k", 31, 35, 6, [(0, 16), (0, 26), (1.5, 29), (4, 30.5)], 428 + i * 40, 1037 - r * 45, TA, n=3, micro=.6) for r in range(5) for i in range(3)])
    prof_x("cappuccio", smussa([(22, 1180, 0), (22, 1232, 0), (44, 1230, 14), (60, 1208, 14), (62, 1180, 6), (54, 1180, 3), (50, 1200, 10), (36, 1212, 10), (29, 1212, 0), (29, 1180, 0)], 3), 393, 541, FE, micro=.8)
    prof_x("mensola", smussa([(20, 706, 0), (20, 726, 3), (78, 729, 7), (90, 716, 6), (86, 700, 4), (79, 706, 5)], 3), 386, 562, FE, micro=1)

def contatore():
    lastra("base_contatore", 326, 206, 18, [(0, -24), (0, 14), (3, 19)], 445, 316, FE, micro=1.2)
    fondi("viti", [tornio("v", [(10, 18), (10, 22), (7, 26), (0, 27.5)], Q(x, 0, z), AV, FE, seg=12, micro=.5) for x in (299, 591) for z in (230, 402)])
    o = Q(0, 52, 322)
    for i in range(3): tornio(f"rullo_{i + 1}", cil(71, 336 + i * 74.5, 336 + i * 74.5 + 71, 9, 9, 3), o, X, RU, seg=40, micro=.8)
    fondi("guance", [tornio("gs", smussa([(20, 303, 0), (66, 303, 10), (78, 312, 6), (78, 333, 4), (20, 333, 0)], 3, False), o, X, FE, seg=32, micro=1), tornio("gd", smussa([(20, 562, 0), (78, 562, 4), (78, 580, 6), (66, 589, 10), (20, 589, 0)], 3, False), o, X, FE, seg=32, micro=1)])
    tubo("manovella", curva([Q(585, 52, 322), Q(616, 52, 321.5), Q(631, 54, 306), Q(633, 58, 268), Q(638, 60, 248), Q(654, 60, 243), Q(664, 60, 243)], 3), 7.5, FE)
    tornio("pomolo", smussa([(6, 654, 0), (13, 654, 3), (16, 682, 20), (14, 720, 6), (4, 724, 0)], 3, False), Q(0, 60, 243), X, LE, seg=14, micro=1)

IX, IA = -106, 302
def coni(nome, L, seg=6):
    """Spine: lama appiattita appena curva, base chiusa. L: (base, punta, raggio, freccia)."""
    v, f, iso = [], [], []; seg = seg if D >= 1 else 5
    for q, (a, b, r, fr) in enumerate(L):
        t = (b - a).normalized(); u = t.orthogonal().normalized(); w = t.cross(u); n0 = len(v); st = (0, .45, .8)
        for s in st: c = a.lerp(b, s) + fr * (4 * s * (1 - s)); v += [c + (u * cos(2 * pi * j / seg) + w * sin(2 * pi * j / seg) * .72) * 1.25 * r * (1 - s * .93) for j in range(seg)]
        v.append(b); i = q * 3 + 1
        for k in range(2):
            for j in range(seg): f.append((n0 + k * seg + j, n0 + k * seg + (j + 1) % seg, n0 + (k + 1) * seg + (j + 1) % seg, n0 + (k + 1) * seg + j)); iso.append((i, 1 if j == 0 else 2 if j == seg - 1 else 0))
        for j in range(seg): f.append((n0 + 2 * seg + j, n0 + 2 * seg + (j + 1) % seg, n0 + 3 * seg)); iso.append((i, 1 if j == 0 else 2 if j == seg - 1 else 0))
        f.append(tuple(n0 + j for j in range(seg))); iso.append((i + 1, 0))
    ob = oggetto(nome, v, f, SP, micro=.4, seg=1, ang=80, isole=iso); return ob
def imbuto():
    anello("imbuto", [(59, 146), (66, 146), (66, 232), (71, 242), (217, 426), (223, 430), (226, 436), (223, 442), (217, 441), (212, 434), (64, 246), (59, 236)], Q(IX, IA, 0), SU, LA, seg=48, micro=1.2)
    lastra("staffa", 96, 58, 14, [(0, -3), (0, 8), (3, 12)], -226, 428, FE, micro=1); fondi("bulloni", [tornio("b", cil(9, 11, 21, 2, 3, 1), Q(x, 0, 428), AV, FE, seg=6, micro=.8) for x in (-256, -196)])
    tubo("braccio_staffa", curva([Q(-226, 8, 430), Q(-224, 60, 431), Q(-208, 94, 424), Q(-189, 119, 408)], 4), 9, FE)
    R = random.Random(5); L = []; z = Vector((0, 0, 1))
    tornio("fondo_spine", cil(143, 334, 344, 2, 2, 1), Q(IX, IA, 0), SU, SP, seg=24, micro=.5)
    for i in range(40):
        g = i * 2.39996; k = math.sqrt((i + .5) / 40); d = Vector((cos(g), sin(g), 0)); inc = math.radians(4 + 40 * k + R.uniform(-7, 7)); l = R.uniform(250, 440) - 50 * k
        b = Q(IX, IA, 330) + d * (112 * k); L.append((b, b + (d * sin(inc) + z * cos(inc)) * l, R.uniform(10, 16), d * R.uniform(-15, 10)))
    coni("spine_sopra", L); L = []
    for i in range(18):
        g = i * 2.39996; k = math.sqrt((i + .5) / 18); d = Vector((cos(g), sin(g), 0)); b = Q(IX, IA, 200) + d * (40 * k); e = Q(IX, IA, 6) + d * (40 * k + 16 + 88 * k * R.uniform(.6, 1.3)); L.append((b, e, R.uniform(8, 13), d * R.uniform(-4, 6)))
    coni("spine_sotto", L); L = []
    for i in range(26):
        g = R.gauss(.25, .55) + (pi if R.random() < .5 else 0); c = Q(IX + 290 + R.uniform(-215, 215), IA + 190 + R.uniform(-190, 190), 8 + (i % 5) * 6); d = Vector((cos(g), sin(g), R.uniform(-.03, .03))) * R.uniform(90, 195); L.append((c - d, c + d, R.uniform(6, 9.5), Vector((-d.y, d.x, 0)) * R.uniform(-.12, .12)))
    coni("spine_terra", L)

PX0, PL, PP = (-222, -86, 1778), 734, 496; TILT, GIRO = 45.6, .75
def pannello():
    ini = {o.name for o in bpy.data.objects}; cx = PL / 2; U = lambda x, y, z: Q(x, -y, z)      # locale: x lungo il bordo davanti, y verso il fondo, z fuori dal pannello
    def rp(ins, z, r=8, n=2): return [U(cx + x, PP / 2 + y, z) for x, y in smussa([(sx * (PL / 2 - ins), sy * (PP / 2 - ins), max(r - ins, 1.5)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n)]
    giri("telaio", [rp(i, z) for i, z in ((24, -20), (0, -20), (0, 24), (3, 27), (17, 27), (20, 24), (20, 14), (24, 14))], FE, chiuso=True, micro=1)
    giri("celle", [rp(21, 6), rp(21, 15)], CE, micro=.5); giri("retro_pannello", [rp(21, -8), rp(21, 5)], FS, micro=.5)
    b = -23; f = []
    for x0, x1, x2, h in ((345, 372, 442, 0), (418, 374, 368, 6)):
        f.append(tubo("w", curva([U(x0, -4, b), U(x0, -7, 2), U(x0, 10, 31), U((x0 + x1) / 2 + (12 if h else -14), 120, 33), U(x1, 262, 36 + h), U((x1 + x2) / 2, 380, 33), U(x2, PP - 8, 32), U(x2, PP + 7, 4), U(x2, PP + 3, b)], 4), 5.2, FI))
    f.append(tubo("w", curva([U(-3, 330, b), U(-7, 330, 4), U(10, 330, 31), U(180, 296, 32), U(368, 270, 44), U(560, 268, 32), U(PL - 10, 262, 32), U(PL + 7, 262, 4), U(PL + 3, 262, b)], 4), 5.2, FI))
    f.append(tubo("w", curva([U(372 + 22 * cos(t), 266 + 20 * sin(t), 40 + 10 * sin(2 * t)) for t in [2 * pi * k / 8 for k in range(12)]], 3), 5.2, FI)); fondi("filo", f)
    M = Matrix.Translation(Q(*PX0) * S) @ Matrix.Rotation(math.radians(GIRO), 4, "Z") @ Matrix.Rotation(math.radians(TILT), 4, "X") @ Matrix.Translation(-U(0, 0, 0) * S)
    for o in bpy.data.objects:
        if o.name not in ini: o.data.transform(M)
    fondi("puntelli", [scatola("p", (x, x + 26), (-86 - 345, -86 - 319), (1735, 2070), FE, micro=2) for x in (-120, 390)])
    fondi("staffe_tetto", [q for x in (-130, 380) for q in (scatola("p", (x, x + 60), (-262, -92), (1757, 1766), FE, micro=1.5), scatola("p", (x, x + 60), (-262, -176), (1735, 1758), FE, micro=2))])
    tubo("gancio", curva([Q(150, -100, 1798), Q(138, -78, 1776), Q(112, -34, 1760), Q(86, 5, 1744), Q(78, 27, 1700), Q(76, 32, 1660), Q(74, 31, 1625), Q(68, 14, 1600), Q(58, 2, 1604), Q(52, 10, 1622)], 5), 5.2, FI)

def tutto():
    cassa(); vetrina(); colonna(); contatore(); imbuto(); pannello()
    # imperfezioni misurate (regola 19)
    ruota(["cornice", "vetro"], .35, "Y", Q(-105, 0, 1058)); ruota(["cornice_cassetto"], -.5, "Y", Q(-97, 0, 254)); ruota(["base_contatore", "viti"], .8, "Y", Q(445, 0, 316)); ruota(["cappuccio"], -.8, "Y", Q(468, 0, 1200)); ruota(["mensola"], .9, "Y", Q(473, 0, 715))
    ruota(["pinzetta"], 1.2, "Y", Q(-362, 0, 1362)); ruota(["pettine"], -1.4, "Y", Q(-121, 0, 1360)); ruota(["manico", "ceppo", "lama", "rivetti"], 1.0, "Y", Q(112, 0, 1350)); ruota(["puntelli"], .6, "Y", Q(150, -400, 1750))
    ammacca()

RETT = ((-515, 305, 472, 1644), (371, 563, 499, 1289), (282, 650, 213, 419), (-433, 239, 141, 367))      # cornice, colonna, contatore, cassetto: qui la lamiera resta dritta
def ammacca(amp=13):
    """Lamiera non piu' dritta (regola 19): sportello, corpo e gomma suddivisi a griglia e mossi da un rumore largo. Lo stesso campo per tutti: le fessure restano uguali."""
    from mathutils import noise
    g = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
    botte = [(Q(-620, -470, 1130), 170, 15), (Q(-620, -640, 520), 130, 13), (Q(620, -420, 760), 190, 15), (Q(-180, -868, 640), 200, 14)]      # colpi presi: punto, raggio, quanto rientra
    for nome, passo in (("sportello", 85), ("corpo", 75), ("gomma", 170)):
        o = bpy.data.objects[nome]; tagli = [m.object for m in o.modifiers if m.type == "BOOLEAN"]
        for m in o.modifiers:
            if m.type == "BEVEL": m.material = 1
            if m.type == "WEIGHTED_NORMAL": m.show_viewport = False
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        for m in list(o.modifiers):
            if m.type == "WEIGHTED_NORMAL": m.show_viewport = True
            else: o.modifiers.remove(m)
        for t in tagli: bpy.data.objects.remove(t, do_unlink=True)
        for k in ("custom_normal",):
            if k in me.attributes: me.attributes.remove(me.attributes[k])
        o.data = me; me.name = nome; bm = bmesh.new(); bm.from_mesh(me)
        fuori = lambda p: abs(p.x) > W / 2 - 60 or not 60 < p.z < H - 60 or not -PR + 60 < -p.y - DAV < -156      # pelle esterna; le pareti dei vani restano ferme
        for asse, da, a in ((X, -W / 2, W / 2), (AV, -PR, 0), (SU, 0, H)):
            n = int((a - da) / passo)
            for k in range(1, n):
                q = da + (a - da) * k / n; c = {0: Q(q, 0, 0), 1: Q(0, q, 0), 2: Q(0, 0, q)}[(X, AV, SU).index(asse)] * S
                bmesh.ops.bisect_plane(bm, geom=list({g_ for f_ in bm.faces if fuori(f_.calc_center_median() / S) for g_ in (f_, *f_.edges, *f_.verts)}), plane_co=c, plane_no=asse, dist=1.5 * S)
        for v in bm.verts:
            p = v.co / S; x, a, z = p.x, -p.y - DAV, p.z
            if not fuori(p): continue
            f = 1.0
            if a > -156:
                for x0, x1, z0, z1 in RETT: f = min(f, g(12, 100, math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))))
            for cz in (1412, 368): f = min(f, g(95, 210, (p - Q(-W / 2, -146, cz)).length))
            if a < -PR + 60: f = min(f, g(10, 90, math.hypot(max(abs(x) - 280, 0), max(1060 - z, 0, z - 1360))))
            d = (noise.noise_vector(p / 430 + Vector((3.1, 7.7, 1.3))) + .3 * noise.noise_vector(p / 150)) * amp * f
            d.z *= g(0, 160, z) * (1 - .75 * g(1690, 1745, z))
            for c, ra, pr in botte:
                q = (p - c).length
                if q < ra: d += (Q(0, -PR / 2, p.z) - p).normalized() * pr * (1 - (q / ra) ** 2) ** 2
            v.co += d * S
        bm.to_mesh(me); bm.free(); me.update()
