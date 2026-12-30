"""Macchinetta di Damn Cactus, dal disegno. Misure in mm ricavate dalla camera ricostruita (errore sotto 5 px, prova del 2026-12-25 in _sandbox/Gara3D).
Le parti che si muovono o si scambiano sono in asset.json, "parti"; ammacca() rende la lamiera meno dritta (regola 19).
Q(x, a, z): x dal centro verso destra di chi guarda, a davanti al piano dello sportello, z da terra.

Dal 2026-12-29 (richiesta dell'utente): la vetrina e' il menu degli acquisti, come in 01_concept/ui/macchinetta_vetrina_it01.png; l'imbuto sta di lato e il tubo entra all'altezza dei tasti, come le monete.

PARTE            FORMA VISTA NEL DISEGNO                                                  STRUMENTO
sportello        lastra spessa 146 con bordi tondi 45, vano a finestra, vano cassetto      lastra + tagli
corpo            cassa dietro, fessura sottile tra i due, spigoli tondi                    lastra + tagli
cornice          nastro di ferro bombato attorno al vetro, angoli tondi 62                 cornice chiusa
vetrina          cinque ripiani (posti in posti_vetrina.py, uno per oggetto in vendita), divisori alti dietro, spirali, targhette con viti, lampadina  profili, tubi, torniti
colonna destra   targa dei soldi, scheda di ferro con barra e pulsante, sette rulli        lastre, cornici, torniti
tasti            piastra stretta sotto i rulli, tasti incassati, sportellino del resto     lastra + tagli
imbuto           cono di lamiera con labbro e collo, di lato; tubo a soffietto nel fianco  tornito, tubo
spine            coni lunghi un po' curvi: ciuffo nell'imbuto, qualcuna a terra            coni
pannello         cornice di alluminio, celle, inclinato 45 gradi, legato col filo          cornice, tubi
retro            griglia di sfiato (nel disegno non si vede: scelta nostra)                 lastra, listelli
"""
import random
AR, FE, FS, AC, FI, IN, TA, RU, LE, CE, SP, LA, SM, RO, VD, LU, VE, PE = (MAT[k] for k in ("Arancio", "Ferro", "FerroScuro", "Acciaio", "Filo", "Interno", "Tasti", "Rulli", "Legno", "Celle", "Spine", "Lamiera", "Smalto", "Rosso", "Verde", "Luce", "Vetro", "Petrolio"))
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

FIN = (806, 1050, 62, -150, 1120); VANO = (746, 990, 42, -150, 1120); CASS = (606, 180, 16, -150, 300)
CD = 412      # asse della colonna destra
exec(compile(open(B + "/posti_vetrina.py", encoding="utf-8").read(), "posti_vetrina.py", "exec"))      # RIPIANI, POSTI, CARTELLI, DIVISORI: diciassette oggetti su cinque ripiani, divisi per uso
def cassa():
    s = lastra("sportello", W, H, 46, [(6, -146), (0, -140)] + [(i, a - 44) for i, a in tondo(44, 1, 0, pi / 2 * .97, 6)], 0, H / 2, AR, micro=1.2)
    c = lastra("corpo", W - 6, H - 5, 44, [(7, -153), (0, -160)] + [(i, -PR + 38 + a) for i, a in tondo(38, -1, 0, pi / 2 * .97, 5)], 0, H / 2 - .5, AR, micro=1.2)
    cornice("gomma", W - 40, H - 40, 30, [(0, -160), (0, -145), (60, -145), (60, -160)], 0, H / 2, IN, n=3, micro=.5)
    for o, a0, a1 in ((s, 60, -200), (c, -100, -620)): taglia(o, *VANO[:3], a0, a1, *VANO[3:])
    for o, a0, a1 in ((s, 60, -200), (c, -100, -260)): taglia(o, *CASS[:3], a0, a1, *CASS[3:])
    vasca("interno", 744, 988, 41, -149, -610, 6, *VANO[3:], PE); vasca("fondo_cassetto", 604, 178, 15, -149, -240, 4, *CASS[3:], FS)
    cornice("stipite", 744, 988, 41, [(0, -1), (0, -146), (6, -146), (6, -1)], *VANO[3:], PE, n=3, micro=.6); cornice("stipite_cassetto", 604, 178, 15, [(0, -8), (0, -146), (4, -146), (4, -8)], *CASS[3:], FS, n=3, micro=.6)
    lastra("vetro", 731, 975, 35, [(0, -14), (0, -9)], *VANO[3:], VE, micro=.3)
    bombata = lambda t, a: [(t + 6, -4), (0, -4), (0, a * .55), (t * .16, a * .88), (t * .38, a), (t * .62, a), (t * .86, a * .84), (t, a * .5), (t, a * .2), (t + 6, 1)]
    cornice("cornice", *FIN[:3], bombata(32, 23), *FIN[3:], FE, n=8, micro=1.2)
    cornice("cornice_cassetto", 672, 246, 40, bombata(32, 20), *CASS[3:], FE, micro=1.2)
    f = lastra("sportellino", 588, 159, 8, [(0, -34), (0, -26), (3, -23)], -150, 302.5, FS, n=3); ruota([f.name], -5, "X", Q(-150, -28, 382))
    for n, z in (("su", 1412), ("giu", 368)):
        fondi("cerniera_" + n, [tornio(f"cern{i}", cil(15, z - 66 + i * 44.5, z - 66 + i * 44.5 + 41, 3, 3, 2), Q(-W / 2 - 7, -146, 0), SU, FE, seg=16, micro=.8) for i in range(3)] + [tornio("cern_p", [(9, z - 70), (9, z + 72)], Q(-W / 2 - 7, -146, 0), SU, FE, seg=10, micro=.8)])
        scatola("ala_sportello_" + n, (-W / 2 - 3.5, -W / 2 + 6), (-141, -118), (z - 66, z + 66), FE, micro=1); fondi("ala_corpo_" + n, [scatola("al2", (-W / 2 - 3.5, -W / 2 + 6), (-174, -151), (z - 66, z + 66), FE, micro=1)])
    lastra("piastra_retro", 560, 300, 22, [(0, -PR - 9), (0, -PR + 14)], 0, 1210, FE, micro=1.2)
    fondi("griglia", [giri("gr", [[Q(x, a, z) for a, z in ((-PR - 6, k), (-PR - 21, k - 15), (-PR - 17, k - 18), (-PR - 6, k - 7))] for x in (-228, 228)], FS, micro=.8) for k in range(1112, 1330, 34)] + [tornio("gv", [(9, 7), (9, 12), (5, 15), (0, 16)], Q(x, -PR, z), -AV, FS, seg=10, micro=.5) for x in (-255, 255) for z in (1085, 1335)])
    fondi("piedini", [tornio("pd", cil(34, -2, 8, 1, 1, 1), Q(x, a, 0), SU, FS, seg=16, micro=.5) for x in (-520, 520) for a in (-240, -780)])

def viti_(nome, punti, a, r=6):
    fondi(nome, [tornio("v", [(r, a - 2), (r, a + 1.5), (r * .7, a + 3.5), (0, a + 4.2)], Q(x, 0, z), AV, FE, seg=10, micro=.3) for x, z in punti])
def spirale(nome, x, zr):      # comincia dietro l'oggetto, scura: davanti gli toglieva lettura
    g, n = 3.6, round(3.6 * (28 if D >= 1 else 24)); return tubo(nome, [Q(x + 50 * cos(pi - .25 + 2 * pi * g * k / n), -139 - 330 * k / n, zr + 55 + 50 * sin(pi - .25 + 2 * pi * g * k / n)) for k in range(n + 1)], 5, FS, seg=8)
def vetrina():
    rip = []
    for z, _ in RIPIANI: rip += [scatola("r1", (-519, 219), (-598, -73), (z - 10, z), PE, micro=1), scatola("r2", (-519.5, 219.5), (-72, -58), (z - 58, z + 3), PE, micro=2)]
    fondi("ripiani", rip)
    fondi("divisori", [prof_x("d", smussa([(-76, z + 1, 0), (-76, z + 52, 14), (-108, z + 84, 24), (-590, z + 90, 0), (-590, z + 1, 0)], 4), x - 2.5, x + 2.5, PE, micro=.8) for x, z in DIVISORI if abs(x - VX1) > 1])
    fondi("targhette", [lastra("t", largo(passo) - 17, 50, 8, [(0, -58), (0, -52), (2, -49.5)], x, z - 27.5, SM, n=3, micro=.6) for x, z, passo in POSTI]); viti_("viti_targhette", [(x + q * (largo(passo) / 2 - 15), z - 11) for x, z, passo in POSTI for q in (-1, 1)], -49.5, 3)
    # cartelli smaltati in verticale: a cosa serve cio' che sta alla loro destra
    fondi("cartelli", [lastra("k", 35, h, 7, [(0, -58), (0, -52), (2, -49)], x, z, SM, n=3, micro=.6) for x, z, h, _, _ in CARTELLI]); viti_("viti_cartelli", [(x, z + q * (h / 2 - 7)) for x, z, h, _, _ in CARTELLI for q in (-1, 1)], -49, 3)
    spirale("spirale", *POSTI[0][:2])      # una sola: le altre sedici sono copie, posate in gioco
    tornio("portalampada", smussa([(26, 0, 0), (26, 7, 3), (17, 10, 3), (17, 34, 4), (13, 38, 0)], 3, False), Q(LAMPADA_X, -215, 1612), -SU, FS, seg=18, micro=.6)
    tornio("lampadina", [(12, 36)] + [(12 + 17 * sin(min(1, t * 1.25) * pi / 2) * (1 if t < .8 else 1), 36 + 34 * t) for t in (.25, .5, .75)] + [(29 * cos(q), 72 + 29 * sin(q)) for q in (.15, .5, .85, 1.2)] + [(0, 101)], Q(LAMPADA_X, -215, 1612), -SU, LU, seg=20, micro=.3)
    # lucchetto: uno solo, appeso all'angolo della targhetta
    x, z = LUC; lastra("lucchetto", 38, 32, 6, [(1.5, -47), (0, -45), (0, -31), (1.5, -29)], x, z, FE, n=3, micro=.6)
    tubo("arco", [Q(x - 11, -38, z + 10)] + [Q(x + 11 * cos(q), -38, z + 24 + 12 * sin(q)) for q in [pi - pi * k / 8 for k in range(9)]] + [Q(x + 11, -38, z + 10)], 3.6, AC, seg=8)

RUL = [294 + 15.5 + i * 32 + 8 * ((i > 0) + (i > 3)) for i in range(7)]; ZR = 1135      # centri dei sette rulli: 1 | 000 | 000
def colonna():
    lastra("targa_soldi", 290, 100, 12, [(0, -6), (0, 7), (3, 11)], CD, 1592, SM, micro=1); viti_("viti_soldi", [(CD + x, 1592 + z) for x in (-129, 129) for z in (-34, 34)], 11, 8)
    lastra("scheda", 290, 325, 14, [(0, -6), (0, 9), (3, 13)], CD, 1362, AC, micro=1); viti_("viti_scheda", [(CD + x, 1362 + z) for x in (-130, 130) for z in (-147, 147)], 13, 8)
    lastra("barra_fondo", 250, 26, 4, [(0, 11), (0, 14)], CD, 1360, IN, n=3, micro=.3); cornice("barra_cornice", 260, 36, 8, [(0, 11), (0, 18), (2, 20), (5, 20), (6, 18), (6, 11)], CD, 1360, FE, n=3, micro=.4)
    lastra("tacca", 19, 18, 2.5, [(0, 13), (0, 16), (1.5, 17.5)], CD - 110, 1360, VD, n=2, micro=.3)      # una: in gioco se ne accendono fino a undici
    cornice("cornice_pulsante", 262, 106, 18, [(0, 11), (0, 22), (3, 26), (9, 26), (12, 22), (12, 11)], CD, 1262, FS, n=4, micro=.8); lastra("pulsante", 234, 78, 12, [(0, 12), (0, 34), (2, 39), (7, 42)], CD, 1262, RO, micro=1)
    c = lastra("colonna", 192, 372, 26, [(0, -4), (0, 18), (3, 24), (9, 28)], CD, 828, FE, micro=1.5); s = bpy.data.objects["sportello"]
    taglia(c, 134, 262, 10, 60, 17, CD, 872); taglia(c, 104, 54, 10, 60, -40, CD, 690); taglia(s, 100, 50, 8, 60, -115, CD, 690)
    vasca("tasca", 99, 49, 8, 14, -110, 3, CD, 690, FS); lastra("tastiera", 132, 260, 9, [(0, 8), (0, 18)], CD, 872, FS, n=3, micro=.8)
    fondi("tasti", [lastra("k", 31, 35, 6, [(0, 16), (0, 26), (1.5, 29), (4, 30.5)], CD - 40 + i * 40, 963 - r * 45, TA, n=3, micro=.6) for r in range(5) for i in range(3)])
    lastra("insegna", 470, 66, 10, [(0, -8), (0, 5), (2, 7)], -222, 1698, AR, micro=.8)

def contatore():
    lastra("base_contatore", 290, 104, 14, [(0, -24), (0, 12), (3, 16)], CD, ZR, FE, micro=1.2); viti_("viti", [(CD + x, ZR + z) for x in (-135, 135) for z in (-41, 41)], 16, 5)
    o = Q(0, 34, ZR)
    for i, x in enumerate(RUL): tornio(f"rullo_{i + 1}", cil(42, x - 15.5, x + 15.5, 3, 3, 2), o, X, RU, seg=36, micro=.4)
    fondi("guance", [tornio("gs", smussa([(12, 279, 0), (40, 279, 7), (47, 285, 4), (47, 292, 2), (12, 292, 0)], 3, False), o, X, FE, seg=28, micro=.6), tornio("gd", smussa([(12, 533, 0), (47, 533, 2), (47, 540, 4), (40, 546, 7), (12, 546, 0)], 3, False), o, X, FE, seg=28, micro=.6)])
    tubo("manovella", curva([Q(542, 34, ZR), Q(612, 34, ZR), Q(624, 38, ZR - 10), Q(627, 48, ZR - 40), Q(632, 54, ZR - 56), Q(646, 56, ZR - 60), Q(658, 56, ZR - 60)], 3), 6.5, FE)
    tornio("pomolo", smussa([(5, 648, 0), (11, 648, 3), (13.5, 672, 16), (12, 700, 5), (3, 704, 0)], 3, False), Q(0, 56, ZR - 60), X, LE, seg=14, micro=1)
    lastra("targa_liberta", 176, 34, 6, [(0, -6), (0, 5), (2, 7.5)], CD, 1048, AC, n=3, micro=.6); viti_("viti_liberta", [(CD + q, 1048) for q in (-78, 78)], 7.5, 4)

IX, IA, IK = 846, -330, .8; IZ = lambda z: 1010 + (z - 146) * IK      # di lato, a destra: il collo sta a 101 cm, il labbro a 125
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
    anello("imbuto", [(r * IK, IZ(z)) for r, z in ((59, 146), (66, 146), (66, 232), (71, 242), (217, 426), (223, 430), (226, 436), (223, 442), (217, 441), (212, 434), (64, 246), (59, 236))], Q(IX, IA, 0), SU, LA, seg=48, micro=1.2)
    # tubo a soffietto: dal collo dell'imbuto al fianco, all'altezza dei tasti
    # Curva ad arco di raggio 125 (il doppio e piu' del tubo, cosi' le pieghe interne non si accavallano), quattro giri per piega a passo uguale, solo quadrati e nessuno smusso
    RC, giu, su = 125, 872, 1034; l1, l2 = su - giu - RC, RC * pi / 2; L_ = l1 + l2 + (IX - RC - 604); np_ = round(L_ / 14)
    def asse_(s): return Q(IX, IA, su - s) if s < l1 else Q(IX - RC + RC * cos((s - l1) / RC), IA, giu + RC - RC * sin((s - l1) / RC)) if s < l1 + l2 else Q(IX - RC - (s - l1 - l2), IA, giu)
    tubo("tubo", [asse_(L_ * (k + .5) / (4 * np_)) for k in range(4 * np_)], lambda t: 50 if round(t * (4 * np_ - 1)) % 4 < 2 else 45.5, FS, seg=22, micro=0, ang=179, tappi=False)
    anello("fascetta", [(55, 1010), (60, 1012), (60, 1030), (55, 1032), (50, 1032), (50, 1010)], Q(IX, IA, 0), SU, FE, seg=28, micro=.6)
    anello("flangia", [(48, 600), (82, 600), (82, 624), (78, 628), (56, 630), (56, 640), (48, 640)], Q(0, IA, 872), X, FE, seg=32, micro=1); fondi("bulloni", [tornio("b", cil(8, 627, 637, 2, 3, 1), Q(0, IA + 67 * cos(q), 872 + 67 * sin(q)), X, FE, seg=6, micro=.6) for q in [pi / 4 + pi / 2 * k for k in range(4)]])
    scatola("staffa", (600, 626), (IA - 38, IA + 38), (1168, 1228), FE, micro=2); tubo("braccio_staffa", curva([Q(618, IA, 1206), Q(642, IA, 1207), Q(664, IA, 1203), Q(IX - 134, IA, 1192)], 4), 8, FE)
    R = random.Random(5); L = []; z = Vector((0, 0, 1))
    tornio("fondo_spine", cil(143 * IK, IZ(334), IZ(344), 2, 2, 1), Q(IX, IA, 0), SU, SP, seg=24, micro=.5)
    for i in range(40):
        g = i * 2.39996; k = math.sqrt((i + .5) / 40); d = Vector((cos(g), sin(g), 0)); inc = math.radians(4 + 40 * k + R.uniform(-7, 7)); l = (R.uniform(250, 440) - 50 * k) * IK
        b = Q(IX, IA, IZ(330)) + d * (112 * k * IK); L.append((b, b + (d * sin(inc) + z * cos(inc)) * l, R.uniform(8.5, 13), d * R.uniform(-12, 8)))
    coni("spine_sopra", L); L = []
    for i in range(16):
        g = R.gauss(.25, .55) + (pi if R.random() < .5 else 0); c = Q(IX + 20 + R.uniform(-150, 190), IA + 60 + R.uniform(-170, 200), 8 + (i % 4) * 6); d = Vector((cos(g), sin(g), R.uniform(-.03, .03))) * R.uniform(90, 195); L.append((c - d, c + d, R.uniform(6, 9.5), Vector((-d.y, d.x, 0)) * R.uniform(-.12, .12)))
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
    ruota(["cornice", "vetro"], .3, "Y", Q(*VANO[3:4], 0, VANO[4])); ruota(["cornice_cassetto"], -.5, "Y", Q(-150, 0, 300)); ruota(["targa_soldi", "viti_soldi"], -.7, "Y", Q(CD, 0, 1592)); ruota(["scheda", "viti_scheda"], .35, "Y", Q(CD, 0, 1362)); ruota(["targa_liberta", "viti_liberta"], 1.1, "Y", Q(CD, 0, 1048)); ruota(["colonna"], -.4, "Y", Q(CD, 0, 828)); ruota(["puntelli"], .6, "Y", Q(150, -400, 1750))
    ammacca()

RETT = ((-553, 253, 595, 1645), (267, 557, 1030, 1642), (316, 508, 642, 1014), (-486, 186, 177, 423), (-457, 13, 1665, 1731))      # cornice, colonna, tasti, cassetto, insegna: qui la lamiera resta dritta
def ammacca(amp=13):
    """Lamiera non piu' dritta (regola 19): sportello, corpo e gomma suddivisi a griglia e mossi da un rumore largo. Lo stesso campo per tutti: le fessure restano uguali."""
    from mathutils import noise
    g = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
    botte = [(Q(-620, -470, 1130), 170, 15), (Q(-620, -640, 520), 130, 13), (Q(620, -620, 520), 190, 15), (Q(-180, -868, 640), 200, 14)]      # colpi presi: punto, raggio, quanto rientra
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
            if x > W / 2 - 60: f = min(f, g(80, 190, math.hypot(a - IA, z - 872)), g(45, 150, math.hypot(a - IA, z - 1198)))
            for cz in (1412, 368): f = min(f, g(95, 210, (p - Q(-W / 2, -146, cz)).length))
            if a < -PR + 60: f = min(f, g(10, 90, math.hypot(max(abs(x) - 280, 0), max(1060 - z, 0, z - 1360))))
            d = (noise.noise_vector(p / 430 + Vector((3.1, 7.7, 1.3))) + .3 * noise.noise_vector(p / 150)) * amp * f
            d.z *= g(0, 160, z) * (1 - .75 * g(1690, 1745, z))
            for c, ra, pr in botte:
                q = (p - c).length
                if q < ra: d += (Q(0, -PR / 2, p.z) - p).normalized() * pr * (1 - (q / ra) ** 2) ** 2
            v.co += d * S
        bm.to_mesh(me); bm.free(); me.update()
