"""Teaser di prova di Damn Cactus (24 dic 2026), metodo nano-code2video: una tabella SHOTS, una scena, un render.
Provino: blender -b --factory-startup -P scene.py -f 40 -f 150 ...   Film: bash render.sh
Cactus, macchinetta e deserto sono comparse del teaser, NON gli asset del gioco. La mano e' quella vera (mano_v009.blend, solo letta)."""
import bpy, os, sys, numpy as np
from math import sin, cos, pi, exp, radians, sqrt
from mathutils import Vector as V, Matrix, Quaternion, Euler
QUI = os.path.dirname(os.path.abspath(__file__)); GIOCO = os.path.normpath(QUI + '/../../..')
W, H, FPS, DUR = 1920, 1080, 24, 467 / 24
N = round(DUR * FPS); TAU = 2 * pi; rng = np.random.default_rng(7)
# stacchi e colpi cadono su una griglia di mezzo secondo (120 battute al minuto)
CADONO, POP, SCHIACCIA = (2.5, 3.25), 9.5, 11.0      # le due scritte, lo strappo, il numero nuovo
# t0, t1, camera da/a, bersaglio da/a, lente, diaframma, fuoco ('mano' o un punto), movimento
SHOTS = [
    (0, 1, (-.16, -.36, .33), (.17, -.33, .37), (-.02, 0, .31), (.03, 0, .33), 35, 5.6, (0, -.09, .32), 'lin'),             # sfiora le spine
    (1, 2, (-.20, -.56, .36), (-.22, -.44, .35), (-.262, -.02, .345), (-.262, -.02, .340), 60, 5.6, (-.268, -.02, .37), 'lin'),   # la goccia
    (2, 5, (.75, -3.7, 1.15), (.16, -2.42, .50), (0, 0, .10), (.03, 0, .33), 28, 8, (0, -.6, .12), 'scatto'),            # la condanna
    (5, 6.75, (.16, -1.36, .20), (.09, -1.08, .22), (.12, 0, .24), (.10, 0, .235), 35, 4, (.05, -.1, .2), 'scatto'),        # entra la mano
    (6.75, 7.5, (.20, -.68, .27), (.19, -.60, .26), (.12, -.07, .225), (.13, -.07, .225), 50, 5.6, 'mano', 'scatto'),        # strattone 1
    (7.5, 8, (.34, -.40, .10), (.31, -.36, .11), (.13, -.08, .235), (.14, -.08, .235), 45, 5.6, 'mano', 'scatto'),           # strattone 2, da sotto
    (8, 10.25, (.19, -.56, .25), (.17, -.43, .24), (.13, -.07, .225), (.135, -.07, .23), 50, 5.6, 'mano', 'sm'),            # tensione e strappo
    (10.25, 12.25, (.20, -1.42, .33), (.17, -1.32, .31), (.15, 0, .180), (.15, 0, .165), 35, 10, 'mano', 'scatto'),            # una in meno
    (12.25, DUR, (0, -1.15, .30), (0, 2.6, 3.7), (0, -3, .32), (0, -27, 5.7), 28, 8, None, 'fine'),                        # il finale, uguale alla v001
]
VERT = os.environ.get('TAGLIO') == '9x16'      # versione verticale: stessi tempi e stessa azione, altre inquadrature
if VERT:
    W, H = 1080, 1920
    INQ = [      # come SHOTS, senza i tempi: camera da/a, bersaglio da/a, lente
        ((-.16, -.40, .33), (.15, -.37, .37), (-.02, 0, .30), (.02, 0, .32), 30),
        ((-.20, -.56, .36), (-.22, -.46, .35), (-.243, -.02, .315), (-.243, -.02, .310), 50),
        ((.50, -4.1, 2.05), (.09, -2.70, 1.25), (.04, 0, -.10), (.05, 0, .06), 28),
        ((.20, -1.62, .24), (.16, -1.38, .26), (.14, 0, .25), (.13, 0, .24), 30),
        ((.20, -.88, .28), (.19, -.78, .27), (.13, -.07, .225), (.14, -.07, .225), 50),
        ((.34, -.42, .08), (.31, -.38, .09), (.12, -.08, .235), (.13, -.08, .235), 30),
        ((.19, -.80, .26), (.17, -.60, .24), (.135, -.07, .225), (.14, -.07, .23), 50),
        ((.20, -1.78, .42), (.17, -1.66, .40), (.17, 0, .20), (.17, 0, .19), 28),
        ((0, -1.15, .30), (0, 2.6, 3.7), (0, -3, .32), (0, -27, 5.7), 21)]
    SHOTS = [(*x[:2], *q, *x[7:]) for x, q in zip(SHOTS, INQ)]
NOME = '_9x16' if VERT else ''
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
def key(t, ks):
    """Valore al tempo t da una lista (tempo, valore), con partenze e arrivi morbidi."""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: u = sm((t - a) / (b - a)); return x + (y - x) * u
    return ks[-1][1]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
sc = bpy.context.scene; link = sc.collection.objects.link

# ---------- materiali
def mat(nome, col, ruv=.5, met=0, sss=0, raggio=(1, .3, .15), scala=.01, col2=None, sc_rum=8, soglia=(.4, .6), bump=0, sc_bump=60, d_bump=.001, solco=None, fog=170, trasm=0, emi=0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A = nt.nodes.new; L = nt.links.new
    b = A('ShaderNodeBsdfPrincipled'); I = b.inputs; o = A('ShaderNodeOutputMaterial'); co = A('ShaderNodeTexCoord').outputs['Object']
    I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = ruv; I['Metallic'].default_value = met; I['Transmission Weight'].default_value = trasm
    I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = raggio; I['Subsurface Scale'].default_value = scala
    if emi: I['Emission Color'].default_value = (*col, 1); I['Emission Strength'].default_value = emi
    def rum(s, d=5): n = A('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; L(co, n.inputs['Vector']); return n.outputs[0]
    def mix(f, a, c):
        n = A('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0])
        for i, x in ((6, a), (7, c)):
            if isinstance(x, tuple): n.inputs[i].default_value = (*x, 1)
            else: L(x, n.inputs[i])
        return n.outputs[2]
    def rampa(v, a, c): n = A('ShaderNodeMapRange'); L(v, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = c; return n.outputs[0]
    c = col
    if col2: c = mix(rampa(rum(sc_rum), *soglia), col, col2)
    if solco: at = A('ShaderNodeAttribute'); at.attribute_name = 'solco'; c = mix(at.outputs['Fac'], c, solco)
    if not isinstance(c, tuple): L(c, I['Base Color'])
    if bump: bu = A('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = d_bump; L(rum(sc_bump, 8), bu.inputs['Height']); L(bu.outputs[0], I['Normal'])
    foschia(nt, b, o, fog); return m
def foschia(nt, b, o, fog):
    """Prospettiva aerea: piu' e' lontano, piu' prende il colore dell'orizzonte (solo per la camera)."""
    A = nt.nodes.new; L = nt.links.new
    if not fog: L(b.outputs[0], o.inputs[0]); return
    d = A('ShaderNodeCameraData').outputs['View Distance']; lp = A('ShaderNodeLightPath').outputs['Is Camera Ray']
    def op(k, a, c): n = A('ShaderNodeMath'); n.operation = k; [L(x, n.inputs[i]) if not isinstance(x, (int, float)) else setattr(n.inputs[i], 'default_value', x) for i, x in enumerate((a, c))]; return n.outputs[0]
    f = op('MULTIPLY', op('SUBTRACT', 1.0, op('POWER', 2.71828, op('DIVIDE', d, -float(fog)))), lp)
    e = A('ShaderNodeEmission'); e.inputs[0].default_value = (.74, .60, .55, 1); e.inputs[1].default_value = .95; mx = A('ShaderNodeMixShader')
    L(f, mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])

BUCCIA = mat('Buccia', (.035, .26, .165), .36, sss=.25, raggio=(.35, 1, .5), scala=.012, col2=(.06, .33, .19), sc_rum=9, bump=.35, sc_bump=70, d_bump=.0012, solco=(.012, .12, .10))
SPINA = mat('Spina', (.87, .72, .43), .32, sss=.6, raggio=(1, .7, .35), scala=.006)
AREOLA = mat('Areola', (.78, .52, .18), .8)
ARANCIO = mat('Arancio', (.84, .135, .010), .45, col2=(.33, .19, .13), sc_rum=3.2, soglia=(.60, .68), bump=.3, sc_bump=25, d_bump=.004)
FERRO = mat('Ferro', (.32, .29, .26), .45, .8, col2=(.17, .10, .06), sc_rum=6)
VETRO = mat('Vetro', (.035, .03, .028), .22, col2=(.27, .18, .10), sc_rum=2.5, soglia=(.42, .72))
NUVOLA = mat('Nuvola', (.93, .92, .94), 1, sss=1, raggio=(1, .95, .95), scala=5, fog=0, emi=.10)
GIALLO = mat('Cannuccia', (.86, .58, .09), .4, sss=.2, scala=.004)
ACQUA = mat('Acqua', (.75, .93, 1), .02, trasm=1, fog=0)
TITOLO_A = mat('TitoloArancio', (.88, .13, .008), .4, col2=(.42, .20, .11), sc_rum=1.1, soglia=(.60, .70), bump=.3, sc_bump=4, d_bump=.02, fog=600)
TITOLO_V = mat('TitoloVerde', (.035, .36, .13), .34, sss=.2, raggio=(.35, 1, .5), scala=.12, col2=(.06, .45, .16), sc_rum=1, bump=.3, sc_bump=5, d_bump=.02, fog=600)

# ---------- mesh
def ogg(nome, pezzi, mats, liscio=True, solco=None):
    """pezzi = [(vertici Nx3, facce, indice materiale)] -> un oggetto solo."""
    vs, fs, mi, k = [], [], [], 0
    for v, f, m in pezzi: vs.append(np.asarray(v)); fs += [[i + k for i in q] for q in f]; mi += [m] * len(f); k += len(v)
    me = bpy.data.meshes.new(nome); me.from_pydata(np.concatenate(vs).tolist(), [], fs); [me.materials.append(m) for m in mats]
    me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [liscio] * len(fs))
    if solco is not None: a = me.attributes.new('solco', 'FLOAT', 'POINT'); x = np.zeros(k, 'f4'); x[:len(solco)] = solco; a.data.foreach_set('value', x)
    o = bpy.data.objects.new(nome, me); link(o); return o
def fusto(asse, raggi, coste, nv, onda=0.0, g=.17):
    """Fusto a coste lungo un asse nel piano XZ. Ritorna vertici, facce, solco, punti sulle creste e loro normali."""
    P = np.array(asse, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Y = np.array([0, 1., 0]); A = np.cross(Y, T)
    th = np.arange(nv) * TAU / nv; r = 1 - np.abs(np.cos(coste * th / 2)); f = 1 - g * r ** 1.4; nu = len(P)
    R = np.array(raggi)[:, None] * f[None] * (1 + onda * np.sin(3 * th[None] + 9 * np.linspace(0, 1, nu)[:, None]))
    v = P[:, None] + R[..., None] * (np.cos(th)[None, :, None] * A[:, None] + np.sin(th)[None, :, None] * Y)
    q = [[i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j] for i in range(nu - 1) for j in range(nv)]
    du = np.gradient(v, axis=0); dv = np.roll(v, -1, 1) - np.roll(v, 1, 1); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9
    cr = np.arange(coste) * (nv // coste)
    return v.reshape(-1, 3), q, np.tile(r ** 1.5, nu), v[:, cr], n[:, cr]
def spine(ps, ds, ls, rs, lati=6):
    """Aculei: base, meta', punta."""
    ps, ds = np.asarray(ps, float), np.asarray(ds, float); ds = ds / np.linalg.norm(ds, axis=1)[:, None]; n = len(ps); ls, rs = np.broadcast_to(ls, n), np.broadcast_to(rs, n)
    a = np.cross(ds, np.where(np.abs(ds[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]])); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(ds, a); t = np.arange(lati) * TAU / lati
    giro = np.cos(t)[None, :, None] * a[:, None] + np.sin(t)[None, :, None] * b[:, None]
    v = np.concatenate([ps[:, None] + giro * rs[:, None, None], (ps + ds * ls[:, None] * .5)[:, None] + giro * rs[:, None, None] * .62, (ps + ds * ls[:, None])[:, None]], 1).reshape(-1, 3); m = 2 * lati + 1
    f = [q for i in range(n) for j in range(lati) for q in ([i * m + j, i * m + (j + 1) % lati, i * m + lati + (j + 1) % lati, i * m + lati + j], [i * m + lati + j, i * m + lati + (j + 1) % lati, i * m + 2 * lati])]
    return v, f
def areole(ps, r):
    u = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * r; F = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    return (np.asarray(ps)[:, None] + u).reshape(-1, 3), [[i * 6 + k for k in q] for i in range(len(ps)) for q in F]
def botte(R, z0, z1, p, nu=70):
    f = np.linspace(-pi / 2 + .02, pi / 2 - .004, nu); s = lambda x: np.sign(x) * np.abs(x) ** (2 / p); zc, h = (z0 + z1) / 2, (z1 - z0) / 2
    return [(0, 0, zc + h * z) for z in s(np.sin(f))], R * np.abs(s(np.cos(f))) * (1 - .10 * np.sin(-f).clip(0))
def braccio(pts, R, nu=60):
    """Asse da pochi punti (Catmull-Rom) con la punta tonda."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); c = []
    for i in range(1, len(p) - 2):
        for u in np.linspace(0, 1, 40, endpoint=False): c.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * u + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * u * u + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * u ** 3))
    c = np.array(c); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; l = s[-1]; u = np.linspace(0, 1, nu); q = l * (1 - (1 - u) ** 1.5); q[-1] = l * .9999
    return np.stack([np.interp(q, s, c[:, k]) for k in range(3)], 1), R * np.sqrt(np.clip(1 - ((q - (l - R)) / R).clip(0) ** 2, 1e-4, 1))
def cactus(nome, tronchi, lung, grosso, passo, vuoto=None, areola=.0028):
    """tronchi = [(asse, raggi, coste, vertici per giro)]"""
    corpi, sol, ps, ds = [], [], [], []
    for asse, raggi, coste, nv in tronchi:
        v, f, so, cr, no = fusto(asse, raggi, coste, nv, .015); corpi.append((v, f, 0)); sol.append(so); c = np.array(asse); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cr[:, 0], axis=0), axis=1))]
        for j in range(coste):
            for d in np.arange(passo * rng.uniform(.3, 1), s[-1] * .985, passo):
                i = int(np.searchsorted(s, d + rng.normal(0, passo * .08))); i = min(max(i, 0), len(s) - 1); ps.append(cr[i, j]); ds.append(no[i, j] + rng.normal(0, .16, 3) + [0, 0, .12])
    ps, ds = np.array(ps), np.array(ds); ok = ps[:, 2] > .004
    if vuoto is not None: ok &= np.linalg.norm(ps - np.array(vuoto[0]), axis=1) > vuoto[1]
    a = areole(ps[ps[:, 2] > .004], areola); ps, ds = ps[ok], ds[ok]
    return ogg(nome, corpi + [(*spine(ps, ds, lung * rng.uniform(.6, 1.15, len(ps)), grosso), 1), (*a, 2)], [BUCCIA, SPINA, AREOLA], solco=np.concatenate(sol))

# ---------- terreno
def alt(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); k = np.clip((r - 9) / 60, 0, 1) ** 1.3
    d = 3.4 * np.abs(np.sin(x * .021 + 1.1 * np.sin(y * .013) + .4)) + 2.2 * np.sin(y * .031 + .8 * np.sin(x * .017)) + 1.3 * np.sin((x + y) * .055)
    davanti = np.clip((y + 6) / 10, 0, 1)      # verso il titolo il deserto resta piano
    return k * d * (.35 + .65 * davanti) + .012 * np.sin(x * 2.1 + np.sin(y * 1.7)) * np.sin(y * 2.6) + .016 * np.exp(-(r / .2) ** 2)
n = 720; u = np.linspace(-1, 1, n); g = np.sinh(u * 7.2) / np.sinh(7.2) * 420; X, Y = np.meshgrid(g, g); idx = np.arange(n * n).reshape(n, n)
me = bpy.data.meshes.new('Sabbia'); me.from_pydata(np.stack([X, Y, alt(X, Y)], -1).reshape(-1, 3).tolist(), [], np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4).tolist())
me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); link(bpy.data.objects.new('Sabbia', me))
m = bpy.data.materials.new('Sabbia'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A = nt.nodes.new; L = nt.links.new; me.materials.append(m)
b = A('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .92; co = A('ShaderNodeTexCoord').outputs['Object']; S = GIOCO + '/_inbox/scaricati/sabbia_golden_desert_sand/Golden_Desert_Sand_sj0iffua_2K_'
def tex(f, scala, dati): mp = A('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scala,) * 3; L(co, mp.inputs[0]); i = A('ShaderNodeTexImage'); i.image = bpy.data.images.load(S + f); i.image.colorspace_settings.name = 'Non-Color' if dati else 'sRGB'; L(mp.outputs[0], i.inputs[0]); return i.outputs[0]
bw = A('ShaderNodeRGBToBW'); L(tex('BaseColor.jpg', .9, False), bw.inputs[0]); cr = A('ShaderNodeValToRGB'); L(bw.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements
e[0].position = .12; e[0].color = (.60, .175, .022, 1); e[1].position = .62; e[1].color = (.95, .42, .085, 1); L(cr.outputs[0], b.inputs['Base Color'])
wv = A('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 3.2; wv.inputs['Distortion'].default_value = 5; wv.inputs['Detail'].default_value = 3; wv.inputs['Detail Scale'].default_value = .7; mp = A('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, 1.25); L(co, mp.inputs[0]); L(mp.outputs[0], wv.inputs[0])
gr = A('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 420; L(co, gr.inputs['Vector']); norm = None
for h, dist, f in ((wv.outputs[1], .011, .45), (tex('Displacement.jpg', .9, True), .02, .7), (gr.outputs[0], .0012, .6)):
    bu = A('ShaderNodeBump'); bu.inputs['Strength'].default_value = f; bu.inputs['Distance'].default_value = dist; L(h, bu.inputs['Height'])
    if norm: L(norm, bu.inputs['Normal'])
    norm = bu.outputs[0]
L(norm, b.inputs['Normal']); foschia(nt, b, A('ShaderNodeOutputMaterial'), 170)

# ---------- cactus protagonista
PERNO = bpy.data.objects.new('Perno', None); link(PERNO)
asse, raggi = botte(.118, -.05, .335, 2.5, 110); ANG = radians(-38)
D = V((cos(ANG), sin(ANG), .30)).normalized()
v, f, so, cr_, no_ = fusto(asse, raggi, 14, 14 * 14, .015); i = int(np.argmin(np.abs(cr_[:, 0, 2] - .215))); j = round((ANG % TAU) / TAU * 14) % 14; BASE = V(cr_[i, j]); D = (V(no_[i, j]) + V((0, 0, .22))).normalized()
LUNGA = .098; PRESA = BASE + D * .060
ramo = braccio([(-.07, 0, .085), (-.125, 0, .088), (-.166, 0, .125), (-.172, 0, .185), (-.170, 0, .236)], .041)
eroe = cactus('Eroe', [(asse, raggi, 14, 196), (*ramo, 9, 126)], .078, .0019, .034, (BASE, .052)); eroe.parent = PERNO
eroe.shape_key_add(name='Base'); sk = eroe.shape_key_add(name='Tira'); co_ = np.empty(len(eroe.data.vertices) * 3, 'f4'); eroe.data.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3)
TENDA = .020; co_ += (np.exp(-(np.linalg.norm(co_ - np.array(BASE), axis=1) / .019) ** 2) * TENDA)[:, None] * np.array(D); sk.data.foreach_set('co', co_.ravel())
vera = ogg('SpinaVera', [(*spine([-D * .006], [D], LUNGA + .006, .0026, 10), 0)], [SPINA])
def tubo(nome, pts, r, m, parent=None):
    c = bpy.data.curves.new(nome, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 3
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    c.materials.append(m); o = bpy.data.objects.new(nome, c); link(o); o.parent = parent; return o
tubo('Cannuccia', [(-.168, -.004, .195), (-.174, -.008, .262), (-.192, -.014, .335), (-.203, -.015, .372), (-.212, -.016, .384), (-.226, -.017, .386), (-.268, -.02, .379)], .0085, GIALLO, PERNO).modifiers.new('s', 'SOLIDIFY').thickness = .0012
GOCCIA0 = V((-.268, -.02, .366)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0065); goccia = bpy.context.object; goccia.data.materials.append(ACQUA); bpy.ops.object.shade_smooth()
schizzi = []
for _ in range(16): o = goccia.copy(); link(o); o.scale = [rng.uniform(.15, .42)] * 3; schizzi.append((o, D * rng.uniform(.3, .9) + V(rng.normal(0, .28, 3)) + V((0, 0, .5))))

# ---------- macchinetta, saguaro, sassi, nuvole
MAC = bpy.data.objects.new('Macchinetta', None); link(MAC); MAC.location = (-3.9, 9.4, alt(-3.9, 9.4) - .03); MAC.rotation_euler = (radians(2), radians(-1.5), radians(-24)); MAC.scale = (1.35,) * 3
def scatola(c, d, m, s=.02):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(scale=True); o.location = c; o.parent = MAC; o.data.materials.append(m); bv = o.modifiers.new('b', 'BEVEL'); bv.width = s; bv.segments = 4; bpy.ops.object.shade_smooth()
for c, d, m, s in [((0, 0, .95), (1, .85, 1.8), ARANCIO, .05), ((-.13, -.425, 1.17), (.66, .05, 1.06), FERRO, .03), ((-.13, -.443, 1.17), (.56, .04, .95), VETRO, .02), ((-.13, -.46, 1.02), (.54, .02, .025), FERRO, .005), ((-.13, -.46, 1.33), (.54, .02, .025), FERRO, .005),
                   ((.36, -.43, 1.16), (.17, .06, .62), FERRO, .02), ((.36, -.455, 1.18), (.10, .03, .2), SPINA, .01), ((.36, -.455, .95), (.09, .03, .1), VETRO, .01), ((-.1, -.43, .32), (.62, .05, .27), FERRO, .03), ((-.1, -.45, .32), (.54, .03, .19), VETRO, .02), ((0, .02, 1.93), (.8, .6, .05), FERRO, .01)]: scatola(c, d, m, s)
def saguaro(nome, h, r, bracci):
    t = [(*braccio([(0, 0, -.2), (0, 0, h * .4), (.02 * h, 0, h * .75), (.015 * h, 0, h)], r, 90), 12, 96)]
    for lato, z, l, k in bracci: t.append((*braccio([(0, 0, z), (lato * l * .7, 0, z + .02 * h), (lato * l, 0, z + .12 * h), (lato * l, 0, z + k * h)], r * .62, 60), 9, 72))
    return cactus(nome, t, r * .55, r * .016, r * .48, areola=r * .03)
SAG = [saguaro('Saguaro1', 4.2, .34, [(-1, 1.5, .85, .35), (1, 1.2, .95, .40)]), saguaro('Saguaro2', 3.3, .29, [(1, 1.3, .75, .30)]), saguaro('Saguaro3', 2.5, .27, [(-1, .9, .65, .38), (1, 1.2, .6, .22)])]
TONDI = [cactus(f'Tondo{k}', [(*botte(R, -.08, h, p, 40), c, c * 8)], l, .0022 * R / .13, .042 * R / .13, areola=.003 * R / .13) for k, (R, h, p, c, l) in enumerate([(.19, .30, 2.1, 13, .10), (.16, .42, 2.5, 12, .09), (.34, .85, 2.5, 18, .16)])]
def copia(o, x, y, s, rz, incl=.05):
    c = bpy.data.objects.new(o.name, o.data); link(c); c.location = (x, y, float(alt(x, y)) - .01 * s); c.scale = (s,) * 3; c.rotation_euler = (rng.normal(0, incl), rng.normal(0, incl), rz); return c
copia(SAG[0], 5.6, 13, 1.05, .1, 0); copia(SAG[1], -14, 38, 1.1, 2, 0); copia(SAG[2], 17, 47, 1.2, 1, 0)
for x, y, k, s in [(1.7, 3.2, 0, .8), (-1.5, 2.4, 0, .55)]: copia(TONDI[k], x, y, s, 1)
# il condannato si volta: cactus fino all'orizzonte (y < 0, mai inquadrati prima dell'ultimo stacco)
TY = -27.
VICINI = [copia(TONDI[1], .05, -2.05, 1.0, .4, 0)]      # nascosti finche' la camera non si volta
for _ in range(3000):
    y = -2.6 - 250 * rng.random() ** 1.9; x = rng.normal(0, 1) * (3 + .42 * -y); s = rng.uniform(.75, 1.35); alto = rng.random() < .30
    if y > -4.5 and abs(x) < .55 or abs(x) < 17 and TY - 9 < y < TY + 7: continue
    alto = alto and y < -8 and not (abs(x) < 19 and y > TY - 45)
    c = copia(SAG[rng.integers(3)] if alto else TONDI[rng.integers(3)], x, y, s, rng.uniform(0, TAU)); y > -8 and VICINI.append(c)
for o in SAG + TONDI: o.hide_render = True
prima = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GIOCO + '/_inbox/scaricati/roccia_namaqualand_boulder_02/namaqualand_boulder_02_2k.gltf'); sasso = next(o for o in set(bpy.data.objects) - prima if o.type == 'MESH'); sasso.hide_render = True; sasso.data.materials.clear(); sasso.data.materials.append(mat('Sasso', (.52, .27, .13), .9, col2=(.36, .17, .09), sc_rum=3, bump=.6, sc_bump=12, d_bump=.02))
for _ in range(38): a = rng.uniform(0, TAU); r = .9 + 9 * rng.random() ** 1.5; copia(sasso, r * cos(a), r * sin(a), .008 + .09 * rng.random() ** 4 * min(1, r / 3), a * 3, .6)
def nuvola(cx, y, z, l, seme):
    r = np.random.default_rng(seme); bm = []
    for k in range(9): u = r.uniform(-1, 1); R = l * (.13 + .17 * (1 - abs(u)) * r.uniform(.7, 1.2)); bm.append((u * l * .62, r.uniform(-.1, .1) * l, R * .55 + r.random() * l * .30 * (1 - abs(u)) ** 1.2, R))
    for x0, y0, z0, R in list(bm):
        for _ in range(13): d = r.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]) * .9 - .15; q = R * r.uniform(.28, .5); bm.append((x0 + d[0] * R * .88, y0 + d[1] * R * .88, z0 + d[2] * R * .88, q))
    mb = bpy.data.metaballs.new('n'); mb.resolution = mb.render_resolution = l / 110; mb.threshold = .35
    for x0, y0, z0, R in bm: e = mb.elements.new(); e.co = (x0, y0, max(z0, R * .30)); e.radius = R * 1.25
    o = bpy.data.objects.new(f'n{seme}', mb); link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(NUVOLA); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); c = bpy.data.objects.new('Nuvola', me); link(c); c.location = (cx, y, z)
    for sc_, st in ((.075, .030), (.028, .010)): tx = bpy.data.textures.new('n', 'CLOUDS'); tx.noise_scale = l * sc_; tx.noise_depth = 2; dm = c.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = l * st; dm.texture_coords = 'LOCAL'
    return c
NUV = [nuvola(*a) for a in [(-95, 300, 38, 150, 1), (140, 330, 34, 120, 2), (15, 420, 22, 80, 3), (-230, 380, 30, 110, 4), (-150, -330, 58, 170, 5), (165, -350, 50, 150, 6), (10, -420, 40, 90, 7)]]

# ---------- titolo 3D
FONT = bpy.data.fonts.load('C:/Windows/Fonts/ariblk.ttf')
def scritta(t, m, irta, verso=pi, r=rng):
    c = bpy.data.curves.new(t, 'FONT'); c.body = t; c.font = FONT; c.size = 7; c.extrude = .8; c.bevel_depth = .2; c.bevel_resolution = 4; c.space_character = 1.04; o = bpy.data.objects.new(t, c); link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.transform(Matrix.Rotation(verso, 4, 'Z') @ Matrix.Rotation(pi / 2, 4, 'X')); me.materials.clear(); me.materials.append(m)
    o = bpy.data.objects.new(t, me); link(o)
    if irta:
        me.calc_loop_triangles(); tr = me.loop_triangles; ar = np.array([q.area for q in tr]); ps, ds = [], []
        for q in r.choice(len(tr), round((93 if verso else 50) * len(t.replace('.', '').replace(' ', ''))) + 2, p=ar / ar.sum()):
            w = r.dirichlet((1, 1, 1)); nn = np.array(tr[q].normal)
            if nn[1] * (1 if verso else -1) < -.5: continue
            ps.append(sum(np.array(me.vertices[i].co) * k for i, k in zip(tr[q].vertices, w))); ds.append(nn + r.normal(0, .22, 3))
        ogg(t + '_spine', [(*spine(ps, ds, r.uniform(.6, 1.3, len(ps)), .05), 0)], [SPINA]).parent = o
    xs = [v.co.x for v in me.vertices]; return o, min(xs), max(xs)
T1, a1, b1 = scritta('DAMN', TITOLO_A, False); T2, a2, b2 = scritta('CACTUS', TITOLO_V, True); T1.location = (-(a1 + b1) / 2, TY, 0); T2.location = (-(a2 + b2) / 2, TY, 0); T1.rotation_euler.y = .035; ZT = float(alt(0, TY)) - .25; ALTA = max(v.co.z for v in T2.data.vertices) - min(v.co.z for v in T1.data.vertices) - .25
CADE = (SHOTS[-1][0] + 2.9, SHOTS[-1][0] + 3.9)      # DAMN cade nella sabbia; CACTUS spunta da sotto e lo solleva

# le scritte dell'inizio sono parenti del titolo: stesso carattere, stessa vernice, stesse spine, piantate nella sabbia
SCR_A = mat('ScrittaArancio', (.88, .13, .008), .4, col2=(.42, .20, .11), sc_rum=1.1, soglia=(.60, .70), bump=.3, sc_bump=4, d_bump=.0006)
SCR_V = mat('ScrittaVerde', (.035, .36, .13), .34, sss=.2, raggio=(.35, 1, .5), scala=.003, col2=(.06, .45, .16), sc_rum=1, bump=.3, sc_bump=5, d_bump=.0006)
r2 = np.random.default_rng(11); SCRITTE = []
def pianta(testo, m, irta, largo, x, y, da, a, cade, storta):
    """largo = metri da un capo all'altro; visibile fra da e a; cade = quando tocca terra (None = c'e' gia')"""
    o, x0, x1 = scritta(testo, m, irta, 0, r2); k = largo / (x1 - x0); o.scale = (k,) * 3; o.rotation_euler = (radians(-4), storta, 0); SCRITTE.append((o, k, V((x - (x0 + x1) / 2 * k, y, float(alt(x, y)) - .004)), da, a, cade)); return o
S3, S8 = SHOTS[2], SHOTS[7]
RIGHE = [('LA TUA', SCR_A, .78, -.36, 0, .012), ('CONDANNA', SCR_A, 1.14, -.70, 0, -.010), ('1.000.000', SCR_V, 1.02, -1.10, 1, .008), ('DI SPINE', SCR_V, .86, -1.50, 1, -.010)] if VERT else [('LA TUA CONDANNA', SCR_A, 1.34, -.36, 0, .012), ('1.000.000 DI SPINE', SCR_V, 1.58, -1.0, 1, -.008)]
for t_, m_, l_, y_, c_, st in RIGHE: pianta(t_, m_, m_ is SCR_V, l_, .05, y_, S3[0], S3[1], CADONO[c_], st)
VECCHIO = pianta('1.000.000', SCR_V, True, .74, .155, -.42, S8[0], SCHIACCIA + .09, None, .01); pianta('999.999', SCR_V, True, .62, .155, -.42, S8[0], S8[1], SCHIACCIA, -.02)
GRANI = []; SAB = mat('Granelli', (.80, .30, .05), .95)
for t0, y, l, x in (*((CADONO[c_], y_, l_, .05) for _, _, l_, y_, c_, _ in RIGHE), (SCHIACCIA, -.42, .62, .155)):
    for _ in range(70):
        if GRANI: g0 = GRANI[0][0].copy(); link(g0)
        else: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); g0 = bpy.context.object; g0.data.materials.append(SAB)
        g0.scale = [r2.uniform(.0012, .005)] * 3; GRANI.append((g0, t0, V((x + r2.uniform(-.5, .5) * l, y + r2.normal(0, .02), 0)), V((r2.normal(0, .25), r2.normal(-.2, .4), r2.uniform(.5, 1.7)))))

# ---------- mano vera
with bpy.data.libraries.load(QUI + '/../mano/mano_v009.blend') as (da, a): a.collections = ['Mano']
sc.collection.children.link(a.collections[0]); MANO = bpy.data.objects.new('MANO', None); link(MANO); O = bpy.data.objects; ossa = O['Ossa']; bpy.data.objects.remove(O['Riferimento'])
p = QUI + '/../mano/crea_mano.py'; ns = {'__file__': os.path.normpath(p), '__name__': 'mano'}; exec(open(p, encoding='utf-8').read(), ns); mondo = ns['mondo']
for b in ossa.pose.bones: b.rotation_mode = 'QUATERNION'
ns['posa'](None); aperta = {b.name: b.matrix_basis.copy() for b in ossa.pose.bones}; ns['posa']('pinza'); pinza = {b.name: b.matrix_basis.copy() for b in ossa.pose.bones}
PINZA = (mondo((102, 415, 120)) + mondo((122, 483, 120))) / 2; SCALA = 1.2
perni = []
for nome, q in (('Maglia_1', (0, 0)), ('Maglia_2', (0, 0)), ('Maglia_3', (0, 0))):    # la catena dondola: un perno in cima a ogni maglia
    bb = [V(c) for c in O[nome].bound_box]; c = sum(bb, V()) / 8; c.z = max(x.z for x in bb) - .006; e = bpy.data.objects.new('P' + nome, None); link(e); e.parent = perni[-1][0] if perni else MANO; e.location = c - (perni[-1][1] if perni else V()); O[nome].parent = e; O[nome].location = -c; perni.append((e, c))
for n_ in ('Ossa', 'Manetta', 'Cerniera', 'Occhiello'): O[n_].parent = MANO
m = bpy.data.materials['Pelle']; next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Subsurface Scale'].default_value = .008

# ---------- azione: tutto dipende solo da t
def smorza(t, t0, f, k): return 0 if t < t0 else exp(-k * (t - t0)) * cos(TAU * f * (t - t0))
def tiro(t): return key(t, [(6.95, 0), (7.08, .48), (7.4, .06), (7.52, .06), (7.64, .66), (7.92, .12), (8.02, .12), (8.2, .60), (8.6, .55), (9.4, 1), (POP, 1)]) + .03 * sin(t * 71) * sm((t - 8.3) / 1.1) if t < POP else 0
def piega(t): return .13 * tiro(t) if t < POP else -.0 + .13 * smorza(t, POP, 3.1, 3.4)
def rot_perno(t): a = piega(t); return Euler((-a * .55 * D.y / -.6, a, 0))
def base(t): return rot_perno(t).to_matrix() @ (BASE + D * TENDA * tiro(t))
fuori = PRESA + D * .02
def mano(t):
    if t < POP: return key(t, [(5.0, V((.60, -.20, -.02))), (5.42, V((.070, -.045, .050))), (5.62, V((.088, -.035, .034))), (5.95, V((.078, -.03, .030))), (6.3, V((0, 0, 0)))]) + (base(t) - BASE), key(t, [(5.0, V((.1, .45, -.1))), (5.42, V((0, -.06, 0))), (5.7, V((0, .07, 0))), (6.3, V((0, 0, 0)))])
    s = base(POP - 1e-4) - BASE
    return key(t, [(POP, s), (POP + .16, D * .19 + V((.02, -.02, .03))), (10.2, V((.50, -.12, -.04))), (10.52, V((.075, -.085, .075))), (10.72, V((.095, -.08, .055))), (SCHIACCIA, V((.09, -.08, .058))), (SCHIACCIA + .1, V((.095, -.07, .085))), (SCHIACCIA + .4, V((.09, -.08, .056))), (12.3, V((.085, -.085, .062)))]), key(t, [(POP, V((0, 0, 0))), (POP + .2, V((0, .30, 0))), (10.2, V((0, .5, 0))), (10.52, V((0, -.10, .05))), (10.75, V((0, .05, -.06))), (SCHIACCIA, V((0, .02, 0))), (SCHIACCIA + .1, V((0, -.09, .04))), (SCHIACCIA + .45, V((0, .06, -.05))), (12.3, V((0, -.02, .06)))])
def M_mano(t): o, r = mano(t); return Matrix.Translation(PRESA + o) @ Euler(r).to_matrix().to_4x4() @ Matrix.Scale(SCALA, 4) @ Matrix.Translation(-PINZA)
RITARDO = {'pinky': 0, 'ring_': .05, 'middl': .10, 'index': .16, 'thumb': .13}      # le dita si chiudono una dopo l'altra
chiude = lambda t, d=0: key(t - d, [(5.0, .55), (5.35, 0), (5.72, .28), (6.3, 1)])
def K(o, f, *ch): [o.keyframe_insert(c, frame=f) for c in ch]
MANO.rotation_mode = vera.rotation_mode = 'QUATERNION'; R0 = M_mano(6.6).inverted(); riposo = Matrix.Translation(BASE); ang = [0, 0, 0]; vel = [0, 0, 0]; px = None; vpx = 0
for f in range(1, N + 2):
    t = (f - 1) / FPS; M = M_mano(t); MANO.matrix_world = M; K(MANO, f, 'location', 'rotation_quaternion', 'scale')
    vera.matrix_world = riposo if t < 6.6 else M @ R0 @ riposo; K(vera, f, 'location', 'rotation_quaternion')
    PERNO.rotation_euler = rot_perno(t); K(PERNO, f, 'rotation_euler'); sk.value = tiro(t) if t < POP else max(0, .5 * smorza(t, POP + .08, 7, 14)); sk.keyframe_insert('value', frame=f)
    vx = 0 if px is None else (M.translation.x - px) * FPS; ax = (vx - vpx) * FPS if f > 2 else 0; px, vpx = M.translation.x, vx
    for i, (e, _) in enumerate(perni):      # pendolo a tre maglie, spinto dalla mano
        for _s in range(4): vel[i] += (-(60 + 25 * i) * ang[i] - 3.2 * vel[i] - np.clip(ax, -25, 25) * (1.4 + .5 * i)) / FPS / 4; ang[i] += vel[i] / FPS / 4
        e.rotation_euler = (0, float(np.clip(-ang[i], -.55, .55)), 0); K(e, f, 'rotation_euler')
    u, w_ = t - CADE[0], t - CADE[1]; su = 0 if w_ < 0 else ALTA * (1 - exp(-7 * w_) * cos(w_ * 11))
    T2.location.z = ZT - ALTA - 2.4 + su * (ALTA + 2.4) / ALTA; T1.location.z = ZT + ((50 if VERT else 24) * min(1, -u / .34) if u < 0 else .5 * abs(sin(u * 9)) * exp(-7 * u)) + max(0, su) * 1.0; T1.scale.z = 1 if u < 0 else 1 - .10 * exp(-9 * u) * cos(u * 26); T1.rotation_euler.y = .035 + (.05 * exp(-4 * w_) * sin(w_ * 14) if w_ > 0 else 0)
    T1.hide_render = u < -.36; K(T1, f, 'location', 'scale', 'rotation_euler', 'hide_render'); K(T2, f, 'location')
    u = t - 1.62; goccia.location = GOCCIA0 - V((0, 0, .002 + .5 * 9.8 * max(0, u) ** 2)); s = 1.55 * (.45 + .55 * sm((t - .9) / .7)) if t < 1.92 else 0; goccia.scale = (s * .9, s * .9, s * (1.15 + .25 * sm((t - 1.3) / .3))); K(goccia, f, 'location', 'scale')
    for o, k, z0, da, a, t0 in SCRITTE:
        u = t - (t0 if t0 is not None else -9); o.location = z0 + V((0, 0, 1.7 * min(1, -u / .2) if u < 0 else .035 * abs(sin(u * 13)) * exp(-9 * u))); o.scale.z = k * (1 if u < 0 else 1 - .16 * exp(-11 * u) * cos(u * 30)); K(o, f, 'location')
        if o is VECCHIO and t > SCHIACCIA - .01: o.scale.z = k * .12
        K(o, f, 'scale'); o.hide_render = not da <= t < a or u < -.2
        for x in (o, *o.children): x.hide_render = o.hide_render; K(x, f, 'hide_render')
    for o, t0, z0, w in GRANI: u = t - t0; o.location = z0 + w * max(0, u) + V((0, 0, -4.9 * max(0, u) ** 2)); o.hide_render = not 0 <= u < .5; K(o, f, 'location', 'hide_render')
    for o, w in schizzi: u = t - POP; o.location = BASE + D * .01 + w * max(0, u) + V((0, 0, -4.9)) * max(0, u) ** 2; o.hide_render = not 0 <= u < .8; K(o, f, 'location', 'hide_render')
    for x in (O['Mano'], O['Unghie'], O['Manetta'], O['Cerniera'], O['Occhiello'], O['Maglia_1'], O['Maglia_2'], O['Maglia_3'], vera): x.hide_render = t >= SHOTS[-1][0] or t < SHOTS[3][0] and x is not vera; K(x, f, 'hide_render')
for b in ossa.pose.bones:
    for f in [round(x * FPS) + 1 for x in np.arange(4.9, 6.7, 1 / FPS)]:
        l, q, _ = aperta[b.name].decompose(); l2, q2, _ = pinza[b.name].decompose(); k = chiude((f - 1) / FPS, RITARDO.get(b.name[:5], .1)); b.location = l.lerp(l2, k); b.rotation_quaternion = q.slerp(q2, k); K(b, f, 'location', 'rotation_quaternion')

# ---------- camere: una per riga di SHOTS, legata da un marcatore (cosi' il motion blur non attraversa gli stacchi)
MOTO = {'lin': lambda u, d: u / d, 'sm': lambda u, d: sm(u / d), 'fine': lambda u, d: sm((u - .5) / 3.6),
        'scatto': lambda u, d: .88 * (1 - exp(-9 * max(0, u))) + .12 * max(0, u) / d}      # arriva di colpo, poi continua piano
for i, (t0, t1, c0, c1, b0, b1, lente, dia, fuoco, moto) in enumerate(SHOTS):
    cam = bpy.data.objects.new(f'Cam{i + 1}', bpy.data.cameras.new(f'Cam{i + 1}')); link(cam); cd = cam.data; cd.lens = lente; cd.clip_start = .01; cd.clip_end = 2000; cam.rotation_mode = 'QUATERNION'; cd.dof.use_dof = True; cd.dof.aperture_fstop = dia
    mk = sc.timeline_markers.new(f'S{i + 1}', frame=round(t0 * FPS) + 1); mk.camera = cam
    for f in range(round(t0 * FPS), round(t1 * FPS) + 3):
        t = (f - 1) / FPS; u = MOTO[moto](t - t0, t1 - t0)
        scossa = smorza(t, POP, 11, 9) * .004 + sum(smorza(t, x, 9, 6) * .10 for x in CADE) + sum(smorza(t, x, 10, 9) * .018 for x in CADONO) + smorza(t, SCHIACCIA, 10, 9) * .010 + sum(smorza(t, x, 10, 12) * .002 for x in (7.05, 7.6))
        loc = V(c0).lerp(V(c1), u) + V((.0025 * sin(t * 1.3 + i), 0, .002 * sin(t * 1.9))) + V((0, 0, scossa)); tgt = V(b0).lerp(V(b1), u)
        cam.location = loc; cam.rotation_quaternion = (tgt - loc).to_track_quat('-Z', 'Y'); K(cam, f, 'location', 'rotation_quaternion')
        cd.dof.focus_distance = ((PRESA + mano(t)[0] if fuoco == 'mano' else V(fuoco)) - loc).length if fuoco else (V((0, -2.1, .3)) - loc).length + 25 * u; cd.dof.keyframe_insert('focus_distance', frame=f)

# ---------- luce, cielo, render
l = bpy.data.lights.new('Sole', 'SUN'); l.energy = 8.5; l.angle = radians(.9); l.color = (1, .92, .80); o = bpy.data.objects.new('Sole', l); link(o); o.rotation_mode = 'QUATERNION'; 
FV = round(SHOTS[-1][0] * FPS) + 1      # nel controcampo il sole passa davanti, altrimenti il titolo resta in ombra
for f, d in ((FV - 1, (.62, -.22, .72)), (FV, (.60, .42, .68))): o.rotation_quaternion = V(d).to_track_quat('Z', 'Y'); K(o, f, 'rotation_quaternion')
for c in VICINI:
    for f in (1, FV): c.hide_render = f < FV; K(c, f, 'hide_render')

w = bpy.data.worlds.new('Cielo'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); A = nt.nodes.new; L = nt.links.new
x = A('ShaderNodeSeparateXYZ'); L(A('ShaderNodeTexCoord').outputs['Generated'], x.inputs[0]); r = A('ShaderNodeValToRGB'); L(x.outputs[2], r.inputs[0]); b = A('ShaderNodeBackground'); L(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1; L(b.outputs[0], A('ShaderNodeOutputWorld').inputs[0])
e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.60, .58, .68, 1); e[1].position = 1; e[1].color = (.006, .04, .32, 1)
for p, c in ((.05, (.30, .46, .85)), (.16, (.055, .20, .74)), (.40, (.012, .075, .50))): e.new(p).color = (*c, 1)
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
R = sc.render; R.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU'; c.samples = 40; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True
c.max_bounces = 6; c.diffuse_bounces = 3; c.transmission_bounces = 6; c.sample_clamp_indirect = 6; R.use_persistent_data = True; R.use_motion_blur = True; R.motion_blur_shutter = .5
R.resolution_x, R.resolution_y, R.fps = W, H, FPS; sc.frame_start, sc.frame_end = 1, N; R.image_settings.file_format = 'PNG'; R.filepath = QUI + f'/build{NOME}/f'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .25
bpy.ops.wm.save_as_mainfile(filepath=QUI + f'/teaser_v002{NOME}.blend')      # si apre e si guarda come una scena normale
