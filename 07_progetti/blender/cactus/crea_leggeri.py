"""Versioni leggere di cholla e saguaro per la distanza, ricavate dalle stesse forme e con le stesse texture dei modelli approvati.
Nel Blender aperto, su un file vuoto:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"](); ns["foto"](); ns["esporta"]()
LIVELLI
  _LOD1            pezzo per pezzo: quattro punti per costa, ciuffo con tutte le spine a tre lati
  _LOD2            pezzo per pezzo: due punti per costa con lo spigolo vivo, ciuffo con poche spine piu' larghe (stessa superficie vista da lontano)
  SM_X_A_Lontano   pianta intera in un oggetto solo, ciuffi compresi: solo per le piante ancora intatte. Materiali: 0 pelle, 1 spine
Il taglio fra ceppo e fusto del saguaro ha gli stessi punti e le stesse normali anche nei livelli leggeri."""
import bpy, json, os, sys, numpy as np
from math import pi, radians
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/'); sys.path.insert(0, QUI)
import importlib, forma_cholla as FC, forma_saguaro as FS; importlib.reload(FC); importlib.reload(FS); TAU = 2 * pi
B = {'__file__': QUI + '/crea_botte.py', '__name__': 'botte'}; exec(open(QUI + '/crea_botte.py', encoding='utf-8').read(), B)
FAM = {'Cholla': dict(f=FC, file='cactus_cholla_v001', json='posizioni_cholla.json', ciuffo='SM_Ciuffo_', mat='M_CactusCholla', polpa=(*FC.POLPA,), areola=(2688, 3288), ra=.0042),
       'Saguaro': dict(f=FS, file='cactus_saguaro_v001', json='posizioni_saguaro.json', ciuffo='SM_Ciuffo12_', mat='M_CactusSaguaro', polpa=(*FS.POLPA,), areola=(*FS.AREOLA,), ra=.0085)}
for d in FAM.values(): d['dati'] = json.load(open(QUI + '/' + d['json']))
KT = float(np.interp(FS.TAGLIO, FS.ASSI['Fusto']['z'], FS.ASSI['Fusto']['l'])) / FS.LF; CT = np.array(FAM['Saguaro']['dati']['taglio'])
# livello -> punti per costa, righe (in passi fra i ciuffi), righe nella cupola, spigolo vivo sulle coste, quante spine per ciuffo
LIV = {1: dict(pc=4, righe=.5, cup=(.3, .55, .78, .93), vivo=False, sp={'Cholla': 4, 'Saguaro': 12}), 2: dict(pc=2, righe=1.6, cup=(.45, .82), vivo=True, sp={'Cholla': 2, 'Saguaro': 4}), 3: dict(pc=2, righe=3.4, cup=(.6,), vivo=True, sp={'Cholla': 1, 'Saguaro': 1})}
OGNI = {'Cholla': 1, 'Saguaro': 1}      # pianta lontana: un ciuffo ogni quanti resta (uno su due faceva macchie)
def liscia(fam, tipo, u, k, fin):
    """Punto medio su una finestra lungo il pezzo: con poche righe i bernoccoli non devono diventare gobbe a caso."""
    p = FAM[fam]['f'].punto
    if fin <= 0: return p(tipo, u, k)
    m = np.minimum(np.minimum(k, 1 - k) * .98, fin / 2); return np.mean([p(tipo, u, k + m * x) for x in np.linspace(-1, 1, 9)], 0)
def corpo(fam, tipo, liv, da=0., a=1.):
    """vertici, facce, uv, normali (per angolo di faccia) di un pezzo; il saguaro si divide a KT"""
    d, q = FAM[fam], LIV[liv]; F = d['f']; t, A = F.TIPI[tipo], F.ASSI[tipo]; L = A['l'][-1]; kc = A['corpo'] / L; m = t['coste'] * q['pc']; passo = (F.PASSO if fam == 'Saguaro' else t['passo']) / L; n = max(3, int(round(kc / (passo * q['righe']))) + 1); k = np.r_[np.linspace(0, kc, n), kc + (1 - kc) * np.array(q['cup'])]
    if tipo == 'Fusto': s = .4 * passo * q['righe']; k = np.unique(np.r_[k[(np.abs(k - KT) > s) & (np.abs(k - .5) > s)], KT, .5])
    fin = 0 if liv == 1 else passo * max(1, q['righe'] * .5); u = np.arange(m) / m; P = liscia(fam, tipo, u[None], k[:, None], fin); eu, ek = .004, min(.004, passo * .2)
    def nor(uu, kk): N = np.cross(liscia(fam, tipo, uu + eu, kk, fin) - liscia(fam, tipo, uu - eu, kk, fin), liscia(fam, tipo, uu, np.clip(kk + ek, 0, 1), fin) - liscia(fam, tipo, uu, np.clip(kk - ek, 0, 1), fin)); return N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)
    kk = np.clip(k, .002, .996)[:, None]; NV = nor(u[None], kk)
    NA, NB = (nor((u + .30 / m)[None], kk), nor((u + .70 / m)[None], kk)) if q['vivo'] else (NV, np.roll(NV, -1, 1))      # normali a inizio e fine di ogni spicchio
    if fam == 'Saguaro':
        def tex(j, i, d1, alto):
            meta = m * t['giro'] // t['coste']; fu = tipo == 'Fusto'; x, y, w, h = F.STRISCE['braccio' if not fu else 'alto' if alto else 'basso']; s = k[i] * L if i < len(k) else L; f = ((F.LF if alto else F.LF / 2) - s) / (F.LF / 2) if fu else (L - s) / F.LB; return ((x + w * (j % meta + d1) / meta) / 4096, 1 - (y + h * f) / 4096)
    else:
        def tex(j, i, d1, alto): x, y, w, h = t['rett']; return ((x + w * (j + d1) / m) / 4096, 1 - (y + h * (1 - (k[i] if i < len(k) else 1))) / 4096)
    R = [i for i in range(len(k)) if da - 1e-9 <= k[i] <= a + 1e-9]; vs = P[R].reshape(-1, 3).tolist(); fs, uv, ns = [], [], []; z = {r: i * m for i, r in enumerate(R)}
    for i, i2 in zip(R, R[1:]):
        for j in range(m): o = (j + 1) % m; al = k[i] >= .5 - 1e-9; fs.append([z[i] + j, z[i] + o, z[i2] + o, z[i2] + j]); uv += [tex(j, i, 0, al), tex(j, i, 1, al), tex(j, i2, 1, al), tex(j, i2, 0, al)]; ns += [NA[i, j], NB[i, j], NB[i2, j], NA[i2, j]]
    if a >= 1:
        e = len(vs); vs.append(F.punto(tipo, 0, 1).tolist()); i = R[-1]; g = np.gradient(np.array([F.punto(tipo, u, x).mean(0) for x in (.985, .999)]), axis=0)[0]; g /= np.linalg.norm(g)
        for j in range(m): fs.append([z[i] + j, z[i] + (j + 1) % m, e]); uv += [tex(j, i, 0, True), tex(j, i, 1, True), tex(j, len(k), .5, True)]; ns += [NA[i, j], NB[i, j], g]
    def chiudi(i, su, dentro):
        if liv == 3: return      # nella pianta intera i tagli non si vedono
        b = len(vs); c = P[i].mean(0); r = np.linalg.norm(P[i] - c, axis=1).mean(); g = np.array([0, 0, 1. if su else -1.]); h = lambda j: (lambda v: v / np.linalg.norm(v))(g + .7 * (P[i][j] - c) / r); vs.extend(P[i].tolist()); vs.append((c + g * r * dentro).tolist()); x0, y0, rp = d['polpa']; pu = lambda j: ((x0 + rp * np.cos(TAU * j / m)) / 4096, 1 - (y0 + rp * np.sin(TAU * j / m)) / 4096)
        for j in range(m): o = (j + 1) % m; f = [b + j, b + o, b + m]; w = [pu(j), pu(j + 1), (x0 / 4096, 1 - y0 / 4096)]; fs.append(f if su else f[::-1]); uv.extend(w if su else w[::-1]); ns.extend(([h(j), h(o), g] if su else [g, h(o), h(j)]) if dentro > 0 else [g] * 3)
    if a < 1: chiudi(R[-1], True, -.045)
    if da > 0: chiudi(R[0], False, -.045)
    elif tipo in ('Tronco', 'Fusto'):      # sotto la sabbia
        b = len(vs); vs += (P[0] - [0, 0, .12 if tipo == 'Fusto' else .06]).tolist()
        for j in range(m): o = (j + 1) % m; fs.append([b + j, b + o, o, j]); uv += [tex(j, 0, 0, False), tex(j, 0, 1, False)] * 1 + [tex(j, 0, 1, False), tex(j, 0, 0, False)]; ns += [NA[0, j], NB[0, j], NB[0, j], NA[0, j]]
    else: chiudi(0, False, .25)
    if liv == 1:      # le areole restano come rombi: si vedono dove un ciuffo e' gia' stato tolto
        ax, ay = d['areola']; r = d['ra'] * 1.15; Z = F.CIUFFI[tipo]
        for p, n, (_, kq) in zip(Z['p'], Z['n'], Z['uk']):
            if not da <= kq <= a: continue
            n = V(n); s = n.orthogonal().normalized(); w = n.cross(s); b = len(vs); c = V(p) + n * r * .30; vs += [tuple(c + s * r), tuple(c + w * r), tuple(c - s * r), tuple(c - w * r)]; fs.append([b, b + 1, b + 2, b + 3]); uv += [((ax + 70 * x) / 4096, 1 - (ay + 70 * y) / 4096) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]; ns += [np.array(n)] * 4
    vs = np.array(vs)
    if tipo == 'Fusto' and da > 0: vs = vs - CT
    return vs, fs, uv, np.array(ns)
def spine_vere(o):
    """base, punta e raggio di ogni spina del ciuffo approvato, dalla sua mesh; la piu' lunga per prima"""
    me = o.data; pad = list(range(len(me.vertices)))
    def su(i):
        while pad[i] != i: pad[i] = pad[pad[i]]; i = pad[i]
        return i
    for e in me.edges: a, b = map(su, e.vertices); pad[max(a, b)] = min(a, b)
    G = {}; [G.setdefault(su(i), []).append(i) for i in range(len(pad))]; out = []
    for g in G.values(): p = np.array([me.vertices[i].co for i in g]); l = 6 if len(g) == 25 else 5 if len(g) == 21 else 4; b = p[:l].mean(0); q = p[l:2 * l]; out.append((b, p[-1], float(np.linalg.norm(q - q.mean(0), axis=1).mean())))
    return sorted(out, key=lambda x: -np.linalg.norm(x[1] - x[0]))
def spina(vs, fs, uv, ns, b, p, g):
    """tre facce, senza fondo; normali tonde"""
    d = V(p - b); L = d.length; d.normalize(); s = d.orthogonal().normalized(); w = d.cross(s); n = [np.array(s * np.cos(TAU * j / 3) + w * np.sin(TAU * j / 3)) for j in range(3)]; k = len(vs); vs += [(b + x * g).tolist() for x in n] + [np.asarray(p).tolist()]
    for j in range(3): o = (j + 1) % 3; fs.append([k + j, k + o, k + 3]); uv += [(j / 3, .02), ((j + 1) / 3, .02), ((j + .5) / 3, .985)]; h = n[j] + n[o]; ns += [n[j], n[o], h / np.linalg.norm(h)]
def ciuffo(fam, o, liv):
    S = spine_vere(o); n = LIV[liv]['sp'][fam]; T = S[:n] if n < 4 or fam == 'Cholla' else S[:n]; area = lambda X: sum(np.linalg.norm(p - b) * g for b, p, g in X); largo = 1.30 * (area(S) + (pi * FAM[fam]['ra'] ** 2 if liv > 1 else 0)) / area(T); vs, fs, uv, ns = [], [], [], []      # da lontano conta anche il cuscinetto chiaro sotto il ciuffo; 1,30 = triangolo al posto del tondo, punta dritta al posto della gobba
    for b, p, g in T: spina(vs, fs, uv, ns, b, p, g * largo)
    return np.array(vs), fs, uv, np.array(ns)
def metti(nome, dati, mats, coll):
    vs, fs, uv, ns = dati[:4]; o = B['mesh'](nome, vs, fs, uv, mats[0], coll); assert len(o.data.loops) == len(ns), nome; [o.data.materials.append(m) for m in mats[1:]]
    if len(dati) > 4: o.data.polygons.foreach_set('material_index', dati[4])
    o.data.normals_split_custom_set(np.asarray(ns).tolist()); return o
def ferita(o, liv):
    """il segno verde: un disco bombato"""
    m = {1: 14, 2: 8}[liv]; me = o.data; p = np.array([v.co for v in me.vertices]); r = float(np.hypot(p[:, 0], p[:, 1]).max()); h = float(p[:, 2].max()); b = float(p[:, 2].min()); return m, r, h, b
PEZZI = {'Cholla': ['Tronco', 'Lungo', 'Medio', 'Corto'], 'Saguaro': ['Ceppo', 'Fusto', 'Grande', 'Medio', 'Piccolo']}
def dati_di(fam, pz, liv): return corpo(fam, 'Fusto', liv, 0, KT) if pz == 'Ceppo' else corpo(fam, 'Fusto', liv, KT, 1) if pz == 'Fusto' else corpo(fam, pz, liv)
def posti(fam, nome):
    """pezzi e ciuffi scoperti di una pianta, dal file che usa anche il gioco"""
    D = FAM[fam]['dati']; P, C = [], []
    for x in D['piante'][nome]:
        W = Matrix.Translation(x['posizione']) @ Quaternion(x['quaternione']).to_matrix().to_4x4() @ Matrix.Scale(x['scala'], 4); P.append((x['tipo'], W)); via = set(x['coperti'])
        for i, y in enumerate(D['ciuffi'][x['tipo']]):
            if i not in via: g = y['lunga'] / .1 * (x['scala'] if fam == 'Saguaro' else 1); C.append((y['tipo'], Matrix.Translation(W @ V(y['base'])) @ ((W.to_3x3() @ V(y['dir'])).normalized().to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), y['giro'])).to_matrix().to_4x4() @ Matrix.Scale(g, 4)))
    return P, C
def lontano(fam, nome, tufi):
    P, C = posti(fam, nome); vs, fs, uv, ns, mi = [], [], [], [], []; n = 0
    def agg(d, W, m):
        nonlocal n; v, f, u, nn = d; M = np.array(W); vs.append(np.asarray(v) @ M[:3, :3].T + M[:3, 3]); fs.extend([[i + n for i in q] for q in f]); uv.extend(u); w = np.asarray(nn) @ M[:3, :3].T; ns.append(w / np.linalg.norm(w, axis=1, keepdims=True)); mi.extend([m] * len(f)); n += len(v)
    for tp, W in P: agg(dati_di(fam, tp, 3), W, 0)
    r = np.random.default_rng(7); o = OGNI[fam]      # uno a caso in ogni gruppo: a passo fisso resterebbero nude sempre le stesse coste
    for i in range(0, len(C), o): tp, W = C[min(i + int(r.integers(o)), len(C) - 1)]; agg(tufi[tp], W, 1)
    return np.concatenate(vs), fs, uv, np.concatenate(ns), mi
def tutto():
    k = B['cassetto']('Cactus_leggeri'); ve = B['cassetto']('Approvati', k); le = B['cassetto']('Leggeri', k); es = {}
    for fam, d in FAM.items():      # i modelli approvati si prendono dai loro file, non si rifanno
        nomi = [f'SM_{fam}_{p}' for p in (*PEZZI[fam], 'Ferita')] + [d['ciuffo'] + x for x in 'ABC']
        with bpy.data.libraries.load(f"{QUI}/{d['file']}.blend", link=False) as (a, b): b.objects = [n for n in nomi if n in a.objects]; assert len(b.objects) == len(nomi)
        for o in b.objects: ve.objects.link(o); o.hide_render = False
        if fam == 'Cholla': ms = bpy.data.materials['M_SpinaCholla']
        else: [x.user_remap(ms) for x in list(bpy.data.materials) if x.name.startswith('M_SpinaCholla.')]
        mc = bpy.data.materials[d['mat']]; tufi3 = []
        for liv in (1, 2):
            for p in PEZZI[fam]: metti(f'SM_{fam}_{p}_LOD{liv}', dati_di(fam, p, liv), [mc], le)
            for x in 'ABC': metti(f"{d['ciuffo']}{x}_LOD{liv}", ciuffo(fam, bpy.data.objects[d['ciuffo'] + x], liv), [ms], le)
            m, r, h, b = ferita(bpy.data.objects[f'SM_{fam}_Ferita'], liv); a = np.arange(m) / m * TAU; c = np.stack([np.cos(a), np.sin(a), 0 * a], 1); an = [(r, b), (r * .985, h * .35), (r * .80, h)] if liv == 1 else [(r, b), (r * .96, h * .8)]; vs = np.concatenate([c * q + [0, 0, z] for q, z in an] + [[[0, 0, h * .6]]]); fs, uv, ns = [], [], []; x0, y0, rp = d['polpa']; pu = lambda j, s: ((x0 + rp * s * np.cos(TAU * j / m)) / 4096, 1 - (y0 + rp * s * np.sin(TAU * j / m)) / 4096); up = np.array([0, 0, 1.]); T = [(1., .97), (.97, .80)] if liv == 1 else [(1., .96)]
            for i, (s0, s1) in enumerate(T):
                for j in range(m): o = (j + 1) % m; fs.append([i * m + j, i * m + o, (i + 1) * m + o, (i + 1) * m + j]); uv += [pu(j, s0), pu(j + 1, s0), pu(j + 1, s1), pu(j, s1)]; nl = [c[j] + up * (.1 if i == 0 else .9), c[o] + up * (.1 if i == 0 else .9), c[o] * .5 + up, c[j] * .5 + up]; ns += [v / np.linalg.norm(v) for v in nl]
            for j in range(m): o = (j + 1) % m; b0 = len(T) * m; fs.append([b0 + j, b0 + o, len(vs) - 1]); uv += [pu(j, T[-1][1]), pu(j + 1, T[-1][1]), (x0 / 4096, 1 - y0 / 4096)]; ns += [up] * 3
            metti(f'SM_{fam}_Ferita_LOD{liv}', (vs, fs, uv, np.array(ns)), [mc], le)
        for x in 'ABC':
            S = spine_vere(bpy.data.objects[d['ciuffo'] + x]); vs, fs, uv, ns = [], [], [], []; b, p, g = S[0]; p = b + (p - b) * .80; largo = 1.30 * (sum(np.linalg.norm(q - a) * w for a, q, w in S) + pi * d['ra'] ** 2) / np.linalg.norm(p - b) * OGNI[fam]; spina(vs, fs, uv, ns, b, p, largo); tufi3.append((np.array(vs), fs, uv, np.array(ns)))
        for nome in 'ABC': metti(f'SM_{fam}_{nome}_Lontano', lontano(fam, nome, tufi3), [mc, ms], le)
    tri = lambda n: sum(len(p.vertices) - 2 for p in bpy.data.objects[n].data.polygons)
    for fam, d in FAM.items():
        for nome in 'ABC': P, C = posti(fam, nome); es[f'{fam} {nome}'] = [sum(tri(f'SM_{fam}_{t}{s}') for t, _ in P) + sum(tri(d['ciuffo'] + 'ABC'[t] + s) for t, _ in C) for s in ('', '_LOD1', '_LOD2')] + [tri(f'SM_{fam}_{nome}_Lontano')]
    B['set_'](); ve.hide_viewport = le.hide_viewport = True
    for o in (*ve.objects, *le.objects): o.hide_render = True
    return dict(triangoli=es, pezzi={o.name: tri(o.name) for o in le.objects})
def pianta(fam, nome, liv, x=0., coll='Prova', via=0.):
    """monta una pianta con un livello (0 = approvato, 3 = pianta intera); via = parte dei ciuffi gia' tolta"""
    c = B['cassetto'](coll); d = FAM[fam]; S = Matrix.Translation((x, 0, 0)); r = np.random.default_rng(1)
    def m(n, W): o = bpy.data.objects.new('p_' + n, bpy.data.objects[n].data); c.objects.link(o); o.matrix_world = S @ W
    if liv == 3: m(f'SM_{fam}_{nome}_Lontano', Matrix()); return c
    s = f'_LOD{liv}' if liv else ''; P, C = posti(fam, nome); [m(f'SM_{fam}_{t}{s}', W) for t, W in P]; [m(d['ciuffo'] + 'ABC'[t] + s, W) for t, W in C if r.random() >= via]; return c
def vuota(coll='Prova'): [bpy.data.objects.remove(o) for o in list(B['cassetto'](coll).objects)]
def camera(nome, p, mira, lente=None, fov=None):
    sc = bpy.context.scene; cd = bpy.data.cameras.get(nome) or bpy.data.cameras.new(nome); o = bpy.data.objects.get(nome) or bpy.data.objects.new(nome, cd); o.name in sc.collection.objects or sc.collection.objects.link(o); cd.clip_start = .01; cd.clip_end = 500; o.location = p; o.rotation_euler = (V(mira) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cd.sensor_fit = 'HORIZONTAL'
    if fov: cd.angle = radians(fov)
    else: cd.lens = lente
    sc.camera = o; return o
def scatta(file, ris, zona=None):
    """zona = (x0, x1, y0, y1) in frazioni del quadro, y dal basso: si disegna e si salva solo quella"""
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y = ris; r.use_border = r.use_crop_to_border = bool(zona)
    if zona: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = zona
    r.filepath = f'{QUI}/render/{file}.png'; bpy.ops.render.render(write_still=True); r.use_border = r.use_crop_to_border = False
ALTA = {'Cholla': 1.35, 'Saguaro': 3.2}; LARGA = {'Cholla': 1.7, 'Saguaro': 2.0}
def vista(fam, liv, dist, nome='A', suf=''):
    """come la vede chi gioca: 1920x1080, campo di 90 gradi, occhi a 1,6 m; si salva solo il riquadro della pianta"""
    vuota(); pianta(fam, nome, liv); camera('Leggeri_vista', (0, -dist, 1.6), (0, 0, 1.6), fov=90); k = 960 / dist; zx = LARGA[fam] / 2 * k / 1920; y = lambda z: .5 + (z - 1.6) * k / 1080
    scatta(f'leggeri/{fam}_{dist}m_{liv}{suf}', (1920, 1080), (max(.5 - zx, 0), min(.5 + zx, 1), max(y(-.08), 0), min(y(ALTA[fam]), 1)))
METRI = dict(LOD1=6, LOD2=12, Lontano=25)      # da qui in poi, a 1920x1080 con campo di 90 gradi e pianta in scala 1: se il gioco ingrandisce la pianta si moltiplicano per la stessa scala
def esporta():
    """Centimetri, come crea_cholla.py: un fbx per pezzo e per livello in 02_modelli/props/cactus/leggeri/, piu' livelli_cactus.json. Texture e materiali sono quelli gia' pubblicati."""
    MOD = GIOCO + '/02_modelli/props/cactus/leggeri'; os.makedirs(MOD, exist_ok=True); sc = bpy.context.scene; k = bpy.data.collections.new('Uscita'); sc.collection.children.link(k); u = sc.unit_settings.scale_length; sc.unit_settings.scale_length = .01; mm = [bpy.data.materials.get(n) or bpy.data.materials.new(n) for n in ('Corpo', 'Spine')]; nomi = [o.name for o in bpy.data.collections['Leggeri'].objects]; tri = {}
    try:
        for n in nomi:
            v = bpy.data.objects[n]; o = v.copy(); o.data = v.data.copy(); o.matrix_world = Matrix(); k.objects.link(o); v.name = n + '_'; o.name = n; o.data.transform(Matrix.Scale(100, 4)); o.hide_render = False
            for i in range(len(o.data.materials)): o.data.materials[i] = mm[i]
            for x in sc.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f'{MOD}/{n}.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', use_tspace=False, bake_anim=False); tri[n] = sum(len(p.vertices) - 2 for p in o.data.polygons); d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); v.name = n
    finally: bpy.data.collections.remove(k); sc.unit_settings.scale_length = u
    json.dump(dict(nota="metri dalla camera, pianta in scala 1, 1920x1080, campo 90 gradi; Lontano = pianta intera intatta, materiali 0 Corpo e 1 Spine", da_metri=METRI, triangoli=tri), open(MOD + '/livelli_cactus.json', 'w'), indent=1); return len(nomi)
