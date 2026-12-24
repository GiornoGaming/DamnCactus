"""Cactus a botte di Damn Cactus, con le spine separate. Nato dal codice del teaser (../teaser/scene.py: fusto, braccio, spine, areole).
Nel Blender aperto:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"]()
MISURE dal disegno 01_concept/props/cactus_famiglia_it03.png, ritaglio 1120x1440 della botte: 1195 px = 0,90 m (il secchio accanto fa 30 cm).
PEZZI
  SM_CactusBotte        17 coste (angoli e pelle da AssetFurnace, pelle.py), profilo misurato sul disegno; un'areola per spina, che resta quando la spina e' tolta
  SM_CactusBotte_Ramo   braccio gia' tagliato come nel disegno, 9 coste, entra di 3 cm nel fusto; taglio concavo con l'orlo verde
  SM_Spina_A/B/C        perno alla base, punta verso +Z, 10 cm: ogni spina e' un oggetto suo, che usa una di queste tre mesh
  posizioni_spine.json  base, direzione, lunghezza, costa di ogni spina: e' la lista che legge il gioco
Verso: chi guarda sta a -Y, il braccio a destra (+X)."""
import bpy, bmesh, json, os, numpy as np
from math import pi, cos, sin, radians
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/')
PX = .90 / 1195; TAU = 2 * pi; COSTE, PER = 17, 10; HB = 3136 / 4096; sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
# (y del disegno, meta' larghezza, centro)
SAGOMA = [(1395, 228, 392), (1300, 262, 388), (1200, 284, 383), (1100, 302, 383), (1000, 316, 384), (900, 325, 380), (800, 330, 376), (700, 330, 375), (600, 325, 375), (500, 312, 373), (400, 283, 370), (300, 222, 366), (250, 165, 363), (218, 100, 361), (204, 45, 360), (200, 0, 360)]

def profilo(n=2000):
    """Dall'alto in basso: quota, raggio, spostamento laterale; fitto e a passo costante."""
    s = np.array(SAGOMA, float)[::-1]; z = (1395 - s[:, 0]) * PX; r = s[:, 1] * PX; dx = (s[:, 2] - 392) * PX
    l = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(r)))]; u = np.linspace(0, l[-1], n)
    lis = lambda y: np.convolve(np.pad(np.interp(u, l, y), 130, 'reflect', reflect_type='odd'), np.hanning(261) / np.hanning(261).sum(), 'valid')
    z, r, dx = lis(z), lis(r).clip(0), lis(dx); r[0] = 0; l = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(r)))]; return z, r, dx, l
Z, RAG, DX, ARCO = profilo(); LUNGO = ARCO[-1]
CR = np.load(QUI + '/sorgenti/creste.npz')['angoli']; CR = CR[np.linspace(0, len(CR) - 1, 400).astype(int)]
REG = np.arange(COSTE + 1) / COSTE * TAU; CR = .5 * CR + .5 * (REG + (CR[200] - REG).mean())         # a meta' fra le coste vere e coste regolari
rng = np.random.default_rng(24); PASSO = .041;
FASI = []
for c in range(COSTE): a = np.arange(.05 + .024 * rng.random(), LUNGO - .015, PASSO); FASI.append(a + rng.normal(0, .0035, len(a)))

def pelle(u, s):
    """Punto della superficie: u = costa (intero = cresta), s = metri dal colmo lungo il profilo."""
    u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); k = np.clip(s / LUNGO, 0, 1); c = np.clip(np.floor(u).astype(int), 0, COSTE - 1); f = u - c
    ri = k * 399; i0 = np.clip(ri.astype(int), 0, 398); q = ri - i0; A = lambda cc: CR[i0, cc] * (1 - q) + CR[i0 + 1, cc] * q; th = A(c) * (1 - f) + A(c + 1) * f
    z, r, dx = (np.interp(s, ARCO, y) for y in (Z, RAG, DX)); t = np.abs((f + .5) % 1 - .5) * 2; forma = .45 * (1 - np.cos(t * pi / 2)) ** 1.25 + .55 * (.5 - .5 * np.cos(t * pi))      # solco morbido, non una piega
    g = .150 * (.35 + .65 * sm(s / .30)); vic = np.where(f > .5, (c + 1) % COSTE, c); gobba = np.zeros_like(s)
    for cc in range(COSTE):
        m = vic == cc
        if m.any(): gobba[m] = np.exp(-((s[m][:, None] - FASI[cc][None]) / .0125) ** 2).sum(1)
    onda = 1 + .010 * np.sin(3 * th + 5 * z + .7) + .008 * np.sin(5 * th - 9 * z) + .006 * np.sin(c * 2.4 + 21 * z)
    R = r * onda * (1 - g * forma) + sm(s / .12) * (.0030 * gobba * np.exp(-(t / .38) ** 2) + .0035 * np.exp(-(t / .16) ** 2))
    z = z - .010 * np.exp(-(s / .035) ** 2); return np.stack([R * np.cos(th) + dx, R * np.sin(th), z], -1)
def normale(u, s, e=.004):
    a = pelle(u, s + e) - pelle(u, max(s - e, 0)); w = .06; b = pelle((u + w) % COSTE, s) - pelle((u - w) % COSTE, s); n = V(np.cross(a, b)).normalized(); p = V(pelle(u, s)); return n if n.dot(p - V((0, 0, .42))) > 0 else -n

def dirada():
    """In cima le coste si stringono: si tengono solo i posti lontani almeno 3,2 cm dagli altri."""
    presi = []; a = radians(-38); braccio = np.array([.245 * cos(a), .245 * sin(a), .405])      # niente spine dove si attacca il braccio
    for s, c in sorted((s, c) for c in range(COSTE) for s in FASI[c]):
        p = pelle(c, s)
        if np.linalg.norm(p - braccio) > .082 and all(np.linalg.norm(p - q[2]) > .032 for q in presi): presi.append((s, c, p))
    for c in range(COSTE): FASI[c] = np.array(sorted(s for s, k, _ in presi if k == c))
dirada()

def mesh(nome, vs, fs, uv, mat, coll):
    """uv = una coppia per angolo di faccia"""
    for d in (bpy.data.objects.get(nome),):
        if d: bpy.data.objects.remove(d)
    v = bpy.data.meshes.get(nome)
    if v and not v.users: bpy.data.meshes.remove(v)
    me = bpy.data.meshes.new(nome); me.from_pydata(np.asarray(vs).tolist(), [], fs); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, 'f4').ravel()); me.materials.append(mat)
    me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.validate(); me.update(); o = bpy.data.objects.new(nome, me); coll.objects.link(o); return o
def cassetto(nome, padre=None):
    c = bpy.data.collections.get(nome) or bpy.data.collections.new(nome); p = padre or bpy.context.scene.collection
    if c.name not in p.children: p.children.link(c)
    return c
def griglia(P, U, chiuso=True):
    """P[riga, colonna] punti, U[riga, colonna + 1] uv -> facce a quad"""
    n, m = P.shape[:2]; fs, uv = [], []
    for i in range(n - 1):
        for j in range(m if chiuso else m - 1): k = (j + 1) % m; fs.append([i * m + j, (i + 1) * m + j, (i + 1) * m + k, i * m + k]); uv += [U[i, j], U[i + 1, j], U[i + 1, j + 1], U[i, j + 1]]
    return fs, uv
LA = 12      # lati di un'areola: con 8 da vicino sembrava un dado
def areola(p, n, r, l=LA):
    """Cuscinetto morbido appoggiato sulla cresta: tre anelli e un colmo"""
    a = n.orthogonal().normalized(); b = n.cross(a); vs = [p + (a * cos(TAU * k / l) + b * sin(TAU * k / l)) * r * q + n * r * h for q, h in ((1, -.30), (.86, .16), (.50, .40)) for k in range(l)] + [p + n * r * .47]
    fs = [[i * l + k, i * l + (k + 1) % l, (i + 1) * l + (k + 1) % l, (i + 1) * l + k] for i in range(2) for k in range(l)] + [[2 * l + k, 2 * l + (k + 1) % l, 3 * l] for k in range(l)]; return vs, fs
UVA = lambda p, n: [((2560 + 128 + 100 * a) / 4096, 1 - (3136 + 24 + 128 + 100 * b) / 4096) for a, b in p]
def con_areole(vs, fs, uv, posti, r):
    vs, fs, uv = [tuple(x) for x in vs], list(fs), [tuple(x) for x in uv]
    for p, n in posti:
        a, f = areola(p, n, r * rng.uniform(.85, 1.2)); k = len(vs); vs += [tuple(x) for x in a]
        for q in f: fs.append([k + x for x in q]); uv += UVA([(cos(TAU * x / LA) * (1, .86, .5)[x // LA], sin(TAU * x / LA) * (1, .86, .5)[x // LA]) if x < 3 * LA else (0, 0) for x in q], 0)
    return vs, fs, uv

def corpo(mat, coll):
    righe = np.r_[.004, .012, np.linspace(.024, LUNGO, 84)]; u = np.arange(COSTE * PER) / PER; P = pelle(u[None], righe[:, None])
    sotto = np.stack([P[-1] * [k, k, 0] + [0, 0, -h] for k, h in ((.985, .02), (.93, .05))]); P = np.concatenate([P, sotto]); v = 1 - np.r_[righe / LUNGO, 1, 1].clip(0, .998) * HB
    U = np.stack(np.broadcast_arrays(np.arange(COSTE * PER + 1) / (COSTE * PER), v[:, None]), -1); fs, uv = griglia(P, U); m = COSTE * PER; vs = P.reshape(-1, 3).tolist(); n = len(P)
    vs += [pelle(0, 0).tolist(), [0, 0, -.05]]
    for j in range(m): k = (j + 1) % m; fs.append([len(vs) - 2, j, k]); uv += [((j + .5) / m, 1), U[0, j], U[0, j + 1]]; fs.append([len(vs) - 1, (n - 1) * m + k, (n - 1) * m + j]); uv += [((j + .5) / m, 1 - HB), U[-1, j + 1], U[-1, j]]
    posti = [(V(pelle(c, s)), normale(c, s)) for c in range(COSTE) for s in FASI[c]]
    return mesh('SM_CactusBotte', *con_areole(vs, fs, uv, posti, .0050), mat, coll)

ANG = radians(-38)
def ramo(mat, coll):
    pt = np.array([(585, 838), (660, 866), (745, 846), (822, 784), (876, 712), (912, 655)], float); x = (pt[:, 0] - 392) * PX / cos(ANG); z = (1395 - pt[:, 1]) * PX; A = np.stack([x, z], 1); ex = np.vstack([2 * A[0] - A[1], A, 2 * A[-1] - A[-2]]); c = []
    for i in range(1, len(ex) - 2):
        for t in np.linspace(0, 1, 30, endpoint=False): c.append(.5 * (2 * ex[i] + (ex[i + 1] - ex[i - 1]) * t + (2 * ex[i - 1] - 5 * ex[i] + 4 * ex[i + 1] - ex[i + 2]) * t * t + (3 * ex[i] - ex[i - 1] - 3 * ex[i + 1] + ex[i + 2]) * t ** 3))
    c = np.array(c + [A[-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = 26; q = np.linspace(.03, s[-1], n); c = np.stack([np.interp(q, s, c[:, k]) for k in (0, 1)], 1); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    fuori = V((cos(ANG), sin(ANG), 0)); lato = V((-sin(ANG), cos(ANG), 0)); W3 = lambda a: np.array(fuori)[None] * a[:, :1] + np.array([[0, 0, 1.]]) * a[:, 1:]
    C, Tg = W3(c), W3(T); L = np.array(lato); S = np.cross(Tg, L[None]); k = q / q[-1]; R = np.interp(k, [0, .22, .5, .8, 1], [.054, .060, .072, .077, .077]); m = 9 * 8; th = np.arange(m) / m * TAU; t = np.abs((np.arange(m) / 8 + .5) % 1 - .5) * 2
    f = (1 - .085 * (1 - np.cos(t * pi / 2)) ** 1.2)[None] * (1 + .012 * np.sin(2 * th[None] + 7 * k[:, None]) + .008 * np.sin(4 * th[None] - 15 * k[:, None])); P = C[:, None] + (R[:, None] * f)[..., None] * (np.cos(th)[None, :, None] * L + np.sin(th)[None, :, None] * S[:, None])
    y0 = 3136 + 24; U = np.stack(np.broadcast_arrays((24 + 6 + 1468 * np.arange(m + 1) / m) / 4096, 1 - (y0 + 890 - 880 * k[:, None]) / 4096), -1); fs, uv = griglia(P[:, ::-1], U[:, ::-1]); fs, uv = fs, uv
    # taglio: orlo tondo, poi la polpa che scende
    vs = P[:, ::-1].reshape(-1, 3).tolist(); fine, nn = C[-1], Tg[-1]; giro = P[-1, ::-1] - fine; an = th[::-1]; prec = [(n - 1) * m + j for j in range(m)]; pu = [((2000 + 440 * cos(a)) / 4096, 1 - (y0 + 450 + 440 * sin(a)) / 4096) for a in an]
    for kk, giu in ((.988, .0022), (.95, .0030), (.86, .0008), (.70, -.0035), (.45, -.006), (.2, -.0065)):
        b = len(vs); vs += (fine + giro * kk + nn * giu * (1 + .25 * np.sin(3 * an))[:, None]).tolist(); nu = [((2000 + 440 * kk * cos(a)) / 4096, 1 - (y0 + 450 + 440 * kk * sin(a)) / 4096) for a in an]
        for j in range(m): h = (j + 1) % m; fs.append([prec[j], b + j, b + h, prec[h]]); uv += [pu[j], nu[j], nu[h], pu[h]]
        prec, pu = [b + j for j in range(m)], nu
    vs.append((fine - nn * .0065).tolist())
    for j in range(m): h = (j + 1) % m; fs.append([prec[j], len(vs) - 1, prec[h]]); uv += [pu[j], (2000 / 4096, 1 - (y0 + 450) / 4096), pu[h]]
    posti = []
    for cc in range(9):
        for i in range(8 + cc % 2, n - 2, 4): p = V(P[i, cc * 8]); posti.append((p, (p - V(C[i])).normalized()))
    return mesh('SM_CactusBotte_Ramo', *con_areole(vs, fs, uv, posti, .0030), mat, coll)

def spina(nome, curva, grosso, mat, coll):
    """10 cm, base a zero, punta su +Z, un filo incurvata: 7 lati."""
    a = 7; quote = [(-.004, .55), (.0015, .80), (.0065, 1.0), (.030, .76), (.062, .42), (.088, .16)]; vs, fs, uv = [], [], []
    for z, k in quote: vs += [(cos(TAU * j / a) * grosso * k + curva * (max(z, 0) / .1) ** 2, sin(TAU * j / a) * grosso * k, z) for j in range(a)]
    vs.append((curva, 0, .1)); vq = lambda z: .01 + .98 * max(z, 0) / .1
    for i in range(len(quote) - 1):
        for j in range(a): k = (j + 1) % a; fs.append([i * a + j, i * a + k, (i + 1) * a + k, (i + 1) * a + j]); uv += [(j / a, vq(quote[i][0])), ((j + 1) / a, vq(quote[i][0])), ((j + 1) / a, vq(quote[i + 1][0])), (j / a, vq(quote[i + 1][0]))]
    i = len(quote) - 1
    for j in range(a): k = (j + 1) % a; fs.append([i * a + j, i * a + k, len(vs) - 1]); uv += [(j / a, vq(.088)), ((j + 1) / a, vq(.088)), ((j + .5) / a, .995)]
    b = len(vs); vs.append((0, 0, -.004)); [(fs.append([(j + 1) % a, j, b]), uv.extend([(0, 0), (.1, 0), (.05, 0)])) for j in range(a)]
    return mesh(nome, vs, fs, uv, mat, coll)

def tex(nt, f, dati):
    i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(QUI + '/texture/' + f, check_existing=True); i.image.reload(); i.image.colorspace_settings.name = 'Non-Color' if dati else 'sRGB'; return i.outputs[0]
def materiale(nome, bc, n=None, orm=None, ruv=.4, sss=.2, raggio=(.45, 1, .55), scala=.012):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A = nt.nodes.new; L = nt.links.new; b = A('ShaderNodeBsdfPrincipled'); L(b.outputs[0], A('ShaderNodeOutputMaterial').inputs[0]); I = b.inputs
    L(tex(nt, bc, False), I['Base Color']); I['Roughness'].default_value = ruv; I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = raggio; I['Subsurface Scale'].default_value = scala
    if orm: s = A('ShaderNodeSeparateColor'); L(tex(nt, orm, True), s.inputs[0]); L(s.outputs[1], I['Roughness'])
    if n:      # la mappa e' DirectX: per Blender si rovescia il verde
        s = A('ShaderNodeSeparateColor'); c = A('ShaderNodeCombineColor'); v = A('ShaderNodeMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = 1; L(tex(nt, n, True), s.inputs[0]); L(s.outputs[0], c.inputs[0]); L(s.outputs[1], v.inputs[1]); L(v.outputs[0], c.inputs[1]); L(s.outputs[2], c.inputs[2]); k = A('ShaderNodeNormalMap'); k.inputs[0].default_value = .8; L(c.outputs[0], k.inputs[1]); L(k.outputs[0], I['Normal'])
    m.diffuse_color = (.10, .27, .18, 1); return m

def lista_spine():
    r = np.random.default_rng(5); out = []
    for c in range(COSTE):
        for s in FASI[c]:
            p, n = V(pelle(c, s)), normale(c, s); k = p.z / .90
            if p.z < .012: continue
            d = (n + V((0, 0, float(np.interp(k, [0, .25, .55, .85, 1], [-.50, -.30, .02, .30, .45])))) + V(r.normal(0, .085, 3))).normalized(); l = float(np.interp(k, [0, .5, .9, 1], [.088, .080, .098, .118]) * r.uniform(.80, 1.18))
            out.append(dict(base=[round(x, 5) for x in p], dir=[round(x, 5) for x in d], lunga=round(l, 4), costa=c, tipo=int(r.integers(3)), giro=round(float(r.uniform(0, TAU)), 3)))
    return out
def spine(tipi, coll):
    for o in list(coll.objects): bpy.data.objects.remove(o)
    L = lista_spine(); json.dump(dict(unita='metri, Z in alto, chi guarda a -Y', spine=L), open(QUI + '/posizioni_spine.json', 'w'), indent=0)
    for i, x in enumerate(L):
        o = bpy.data.objects.new(f'Spina_{i:03d}', tipi[x['tipo']].data); coll.objects.link(o); o.rotation_mode = 'QUATERNION'; o.location = x['base']; o.rotation_quaternion = V(x['dir']).to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), x['giro']); k = x['lunga'] / .1; o.scale = (.62 + .38 * k, .62 + .38 * k, k); o['costa'] = x['costa']
    return len(L)
def come_disegno(si=True):
    """Come nel disegno: il lato sinistro gia' spinato, restano le areole."""
    n = 0
    for o in bpy.data.collections['Spine'].objects:
        a = (np.degrees(np.arctan2(o.location.y, o.location.x - .5 * -.02)) + 90) % 360      # 0 = verso chi guarda, 90 = destra
        via = si and not (30 < a < 165 or o.location.z > .84 and 0 < a < 180); o.hide_set(via); o.hide_render = via; n += not via
    return n

def set_():
    """Sabbia, cielo, sole e camera del disegno."""
    c = cassetto('Set'); sc = bpy.context.scene
    for o in list(c.objects): bpy.data.objects.remove(o)
    n = 260; g = np.sinh(np.linspace(-1, 1, n) * 6) / np.sinh(6) * 60; X, Y = np.meshgrid(g, g); r = np.hypot(X, Y); H = .010 * np.sin(X * 3.1 + np.sin(Y * 2.7)) * np.sin(Y * 3.6) + np.clip((r - 7) / 40, 0, 1) ** 1.3 * 3.2 * (np.abs(np.sin(X * .045 + 1.1 * np.sin(Y * .03) + .4)) * .7) + .012 * np.exp(-((r - .27) / .05) ** 2)
    i = np.arange(n * n).reshape(n, n); fs = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(); m = bpy.data.materials.get('Sabbia_set') or bpy.data.materials.new('Sabbia_set'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A = nt.nodes.new; L = nt.links.new
    mesh('Sabbia', np.stack([X, Y, H], -1).reshape(-1, 3), fs, np.zeros((len(fs) * 4, 2)), m, c)
    b = A('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .92; L(b.outputs[0], A('ShaderNodeOutputMaterial').inputs[0]); co = A('ShaderNodeTexCoord').outputs['Object']; S = GIOCO + '/_inbox/scaricati/sabbia_golden_desert_sand/Golden_Desert_Sand_sj0iffua_2K_'
    def t(f, dati): i = A('ShaderNodeTexImage'); i.image = bpy.data.images.load(S + f, check_existing=True); i.image.colorspace_settings.name = 'Non-Color' if dati else 'sRGB'; L(co, i.inputs[0]); return i.outputs[0]
    bw = A('ShaderNodeRGBToBW'); L(t('BaseColor.jpg', False), bw.inputs[0]); cr = A('ShaderNodeValToRGB'); L(bw.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = .12; e[0].color = (.50, .125, .012, 1); e[1].position = .62; e[1].color = (.86, .275, .036, 1); L(cr.outputs[0], b.inputs['Base Color'])
    bu = A('ShaderNodeBump'); bu.inputs['Strength'].default_value = .6; bu.inputs['Distance'].default_value = .015; L(t('Displacement.jpg', True), bu.inputs['Height']); wv = A('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 3.6; wv.inputs['Distortion'].default_value = 5; wv.inputs['Detail'].default_value = 3; mp = A('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, 1.25); L(co, mp.inputs[0]); L(mp.outputs[0], wv.inputs[0]); b2 = A('ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .012; L(wv.outputs[1], b2.inputs['Height']); L(bu.outputs[0], b2.inputs['Normal']); L(b2.outputs[0], b.inputs['Normal'])
    l = bpy.data.lights.get('Sole_set') or bpy.data.lights.new('Sole_set', 'SUN'); l.energy = 5.2; l.angle = radians(1.2); l.color = (1, .93, .82); o = bpy.data.objects.new('Sole_set', l); c.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((.42, -.52, .80)).to_track_quat('Z', 'Y')
    w = bpy.data.worlds.get('Cielo_set') or bpy.data.worlds.new('Cielo_set'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); A = nt.nodes.new; L = nt.links.new; x = A('ShaderNodeSeparateXYZ'); L(A('ShaderNodeTexCoord').outputs['Generated'], x.inputs[0]); r = A('ShaderNodeValToRGB'); L(x.outputs[2], r.inputs[0]); b = A('ShaderNodeBackground'); L(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.4; L(b.outputs[0], A('ShaderNodeOutputWorld').inputs[0])
    e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.52, .50, .66, 1); e[1].position = 1; e[1].color = (.006, .04, .30, 1)
    for p, k in ((.02, (.36, .44, .78)), (.06, (.10, .27, .76)), (.14, (.022, .12, .56)), (.30, (.010, .06, .40))): e.new(p).color = (*k, 1)
    alto = 1440 * PX; cd = bpy.data.cameras.get('Cam_disegno') or bpy.data.cameras.new('Cam_disegno'); o = bpy.data.objects.new('Cam_disegno', cd); c.objects.link(o); o.location = ((560 - 392) * PX, -5, .25); o.rotation_euler = (pi / 2, 0, 0); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 24 * 5 / alto; cd.shift_y = (675 * PX - .25) / alto; cd.clip_start = .01
    sc.camera = o; R = sc.render; R.resolution_x, R.resolution_y = 1120, 1440; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .55
def tutto():
    k = cassetto('Cactus_botte'); mc = materiale('M_CactusBotte', 'T_CactusBotte_BC.png', 'T_CactusBotte_N.png', 'T_CactusBotte_ORM.png'); ms = materiale('M_Spina', 'T_Spina_BC.png', ruv=.35, sss=.35, raggio=(1, .7, .4), scala=.004)
    a, b = corpo(mc, k), ramo(mc, k); mod = cassetto('Spine_modelli', k); tipi = [spina('SM_Spina_' + n, cu, g, ms, mod) for n, cu, g in (('A', .002, .0043), ('B', .005, .0040), ('C', -.003, .0046))]
    for i, o in enumerate(tipi): o.location = (.55 + .03 * i, -.1, .02); o.hide_render = True
    n = spine(tipi, cassetto('Spine', k)); set_(); mod.hide_viewport = True; T = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); return dict(fusto=T(a), ramo=T(b), spina=T(tipi[0]), spine=n)
