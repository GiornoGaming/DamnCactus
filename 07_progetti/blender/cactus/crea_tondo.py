"""Cactus a uovo del primo livello di Damn Cactus: tronco con spine grosse e scure (a mani nude non si toccano) e rametti interi, corti e grossi, con spine chiare da prendere.
Nel Blender aperto, su un file vuoto:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"]()   poi ns["foto"]()   poi ns["esporta"]()
Pelle, coste, areole, spine e set vengono da crea_botte.py: stessa famiglia, stesse texture (T_CactusBotte_*).
MISURE dal primo prototipo a blocchi grigi (deciso il 2026-12-24): uovo largo 0,80 m e alto 1,10 m, rametti grossi 21 cm staccati dal tronco. Nel gioco poi si ingrandisce (Grandezza).
PEZZI
  SM_CactusTondo       tronco, 17 coste; le spine grosse sono staccate (SM_Spina_G)
  SM_Rametto_A/B/C     ramo intero, 9 coste, punta tonda. Origine = dove esce dal tronco, +X in fuori. Un oggetto suo, cosi' piu' avanti si potra' tagliare
  posizioni_tondo.json spine del tronco e di ogni rametto (queste nello spazio del rametto)
COLORE: chiara = si prende, scura = no (M_SpinaDura: tronco e spine finte). Le finte (taglia -1) stanno sotto il gomito, corte e sottili. Verso: chi guarda sta a -Y."""
import bpy, json, os, numpy as np
from math import pi, cos, sin, radians
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/')
B = {'__file__': QUI + '/crea_botte.py', '__name__': 'botte'}; exec(open(QUI + '/crea_botte.py', encoding='utf-8').read(), B)
TAU, PX, COSTE = 2 * pi, B['PX'], B['COSTE']
# profilo del tronco: (quota, raggio) in metri
ALTO, LARGO, CENTRO = 1.10, .40, .47      # altezza, raggio, quota del punto piu' largo
def _raggio(z): h = ALTO - CENTRO if z > CENTRO else CENTRO * 1.32; return LARGO * max(0, 1 - (abs(z - CENTRO) / h) ** 2.15) ** (1 / 2.15)
PROF = [(z, _raggio(z)) for z in (0, .06, .14, .24, .35, .47, .58, .69, .79, .88, .955, 1.015, 1.055, 1.08, 1.094)] + [(1.10, 0)]
B['SAGOMA'] = [(1395 - z / PX, r / PX, 392) for z, r in PROF]
B['Z'], B['RAG'], B['DX'], B['ARCO'] = B['profilo'](); B['LUNGO'] = B['ARCO'][-1]; LUNGO = B['LUNGO']
rng = np.random.default_rng(7); B['rng'] = rng; B['FASI'] = [np.array([]) for _ in range(COSTE)]
def dirada(passo=.088, minimo=.078):
    """Poche spine e grosse: posti lontani almeno 8 cm fra loro, niente nei primi 8 cm da terra."""
    a = [np.arange(.03 + passo * .5 * (c % 2) + .012 * rng.random(), LUNGO, passo) for c in range(COSTE)]; presi = []
    for s, c in sorted((s, c) for c in range(COSTE) for s in a[c]):
        p = B['pelle'](c, s)
        if p[2] > .08 and all(np.linalg.norm(p - q[2]) > minimo for q in presi): presi.append((s, c, p))
    for c in range(COSTE): B['FASI'][c] = np.array(sorted(s for s, k, _ in presi if k == c))
dirada()

def tronco(mat, coll):
    for o in [o for o in bpy.data.objects if o.name.startswith('SM_CactusTondo')]: bpy.data.objects.remove(o)      # se resta il vecchio, il nuovo diventa .001 e si esporta quello sbagliato
    for v in [v for v in bpy.data.meshes if v.name.startswith('SM_CactusTondo') and not v.users]: bpy.data.meshes.remove(v)
    vecchia = B['con_areole']; B['con_areole'] = lambda vs, fs, uv, posti, r: vecchia(vs, fs, uv, posti, r * 2.3)
    o = B['corpo'](mat, coll); B['con_areole'] = vecchia; o.name = o.data.name = 'SM_CactusTondo'; return o
def spine_tronco():
    r = np.random.default_rng(9); out = []
    for c in range(COSTE):
        for s in B['FASI'][c]:
            p, n = V(B['pelle'](c, s)), B['normale'](c, s); k = p.z / ALTO
            d = (n + V((0, 0, float(np.interp(k, [0, .3, .6, 1], [-.10, .02, .15, .35])))) + V(r.normal(0, .07, 3))).normalized()
            out.append(dict(base=[round(x, 5) for x in p], dir=[round(x, 5) for x in d], lunga=round(float(np.interp(k, [0, .5, 1], [.100, .118, .130]) * r.uniform(.88, 1.12)), 4), giro=round(float(r.uniform(0, TAU)), 3), tipo=3))
    return out

# asse del rametto nel suo spazio: x in fuori, z in alto; poi l'altezza e la piega di lato cambiano per variante
VARIANTI = {'A': dict(alto=1.0, piega=.018, seme=1), 'B': dict(alto=.88, piega=-.030, seme=2), 'C': dict(alto=1.12, piega=.034, seme=3)}
def asse(v, n=40):
    p = np.array([(-.12, -.006), (-.02, -.003), (.070, .004), (.150, .036), (.204, .100), (.222, .180), (.226, .265), (.223, .345)], float); p[4:, 1] = .100 + (p[4:, 1] - .100) * v['alto']
    ex = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); c = []
    for i in range(1, len(ex) - 2):
        for t in np.linspace(0, 1, 30, endpoint=False): c.append(.5 * (2 * ex[i] + (ex[i + 1] - ex[i - 1]) * t + (2 * ex[i - 1] - 5 * ex[i] + 4 * ex[i + 1] - ex[i + 2]) * t * t + (3 * ex[i] - ex[i - 1] - 3 * ex[i + 1] + ex[i + 2]) * t ** 3))
    c = np.array(c + [p[-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; q = np.linspace(0, s[-1], n); c = np.stack([np.interp(q, s, c[:, k]) for k in (0, 1)], 1)
    k = np.clip((c[:, 1] - .03) / .32, 0, 1.3); return np.stack([c[:, 0], v['piega'] * k ** 1.6, c[:, 1]], 1), q
def rametto(nome, mat, coll):
    v = VARIANTI[nome]; C, q = asse(v); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; R = np.interp(q / q[-1], [0, .22, .45, .7, .9, 1], [.074, .078, .087, .101, .105, .102])
    # punta tonda: altri anelli lungo la tangente
    n = len(C); f = radians(90) * np.array([.16, .32, .48, .63, .77, .89, .97]); C = np.vstack([C, C[-1] + T[-1] * np.sin(f)[:, None] * R[-1] * .92]); T = np.vstack([T, np.repeat(T[-1:], len(f), 0)]); R = np.r_[R, R[-1] * np.cos(f)]
    arco = np.r_[0, np.cumsum(np.hypot(np.linalg.norm(np.diff(C, axis=0), axis=1), np.diff(R)))]; k = arco / arco[-1]; m = 72; th = np.arange(m) / m * TAU; N = len(C)
    L = np.array([0, 1., 0]) - T * T[:, 1:2]; L /= np.linalg.norm(L, axis=1)[:, None]; S = np.cross(L, T)      # S guarda in fuori
    t = np.abs((np.arange(m) / 8 + .5) % 1 - .5) * 2; fondo = np.where(np.arange(N) < n, 1, np.cos(np.r_[np.zeros(n), f]) ** .5)[:, None]
    sag = (1 - .125 * fondo * (1 - np.cos(t * pi / 2))[None] ** 1.15) * (1 + .014 * np.sin(2 * th[None] + 9 * k[:, None] + v['seme']) + .009 * np.sin(4 * th[None] - 15 * k[:, None]))
    creste = th[::8]; r = np.random.default_rng(v['seme']); posti = []
    for c, a in enumerate(creste):
        if abs((a + pi) % TAU - pi) > radians(100): continue      # verso il tronco niente spine: la mano non ci arriva
        for s in np.arange(.250 + .021 * (c % 2), arco[-1] - .050, .042): posti.append((s + r.uniform(-.003, .003), c * 8))
    P = lambda s, j: V([np.interp(s, arco, C[:, x] + R * sag[:, j] * (np.cos(th[j]) * S[:, x] + np.sin(th[j]) * L[:, x])) for x in range(3)])
    posti.sort(key=lambda x: P(*x).z <= .100); buone = sum(P(*x).z > .100 for x in posti)      # sotto il gomito solo spine finte, piccole e sottili: quelle da prendere stanno in alto, dove la mano lavora senza toccare la sabbia
    for s, j in posti:      # ogni areola sta su un piccolo rigonfio, come sulla botte
        sag[:, [j - 1, j, (j + 1) % m]] *= 1 + (.034 * np.exp(-((arco - s) / .010) ** 2) * (np.arange(N) < n + 3))[:, None] * np.array([.6, 1, .6])
    G = C[:, None] + (R[:, None] * sag)[..., None] * (np.cos(th)[None, :, None] * S[:, None] + np.sin(th)[None, :, None] * L[:, None])
    y0 = 3136 + 24; U = np.stack(np.broadcast_arrays((24 + 6 + 1468 * np.arange(m + 1) / m) / 4096, 1 - (y0 + 890 - 880 * k[:, None]) / 4096), -1); fs, uv = B['griglia'](G[:, ::-1], U[:, ::-1]); vs = G[:, ::-1].reshape(-1, 3).tolist()
    vs += [(C[-1] + T[-1] * R[n - 1] * .008).tolist(), C[0].tolist()]; u = U[:, ::-1]
    for j in range(m):
        h = (j + 1) % m; b = (N - 1) * m; fs.append([b + h, b + j, len(vs) - 2]); uv += [u[-1, j + 1], u[-1, j], u[-1, j]]; fs.append([j, h, len(vs) - 1]); uv += [u[0, j], u[0, j + 1], u[0, j]]
    # la cima: tre spine attorno alla punta
    cima = [(arco[-1] - .040, j) for j in (0, 24, 48)]; sp, ar = [], []
    for i, (s, j) in enumerate(posti + cima):
        p = P(s, j); fuori = (p - V([np.interp(s, arco, C[:, x]) for x in range(3)])).normalized(); tg = V([np.interp(s, arco, T[:, x]) for x in range(3)]); in_cima = i >= len(posti)
        nn = (fuori + tg * (.9 if in_cima else 0)).normalized(); d = (nn + V((0, 0, .15 if in_cima else .38)) + V(r.normal(0, .06, 3))).normalized(); x = r.random(); l = r.uniform(.054, .062) if x < .60 else r.uniform(.068, .077) if x < .88 else r.uniform(.086, .096)
        finta = buone <= i < len(posti); l = r.uniform(.016, .024) if finta else l; ar.append((p, nn)); sp.append(dict(base=[round(x_, 5) for x_ in p], dir=[round(x_, 5) for x_ in d], lunga=round(float(l), 4), giro=round(float(r.uniform(0, TAU)), 3), tipo=int(r.integers(3)), taglia=-1 if finta else 0 if l < .065 else 1 if l < .081 else 2))
    o = B['mesh']('SM_Rametto_' + nome, *B['con_areole'](vs, fs, uv, ar, .0052), mat, coll)
    passi = [int(x) for x in np.linspace(3, n - 1, 9)]; return o, sp, [[round(float(x), 4) for x in C[i]] + [round(float(R[i]), 4)] for i in passi]

ATTACCO = (.375, .420)      # raggio e quota dove il rametto esce dal tronco
PROVA = [('A', -62), ('B', 58), ('C', 178)]      # nella scena di Blender: tre rametti; -90 gradi e' verso chi guarda
def metti(coll, tipi, L, W=Matrix(), scarta=None):
    for i, x in enumerate(L):
        b = W @ V(x['base']); d = (W.to_3x3() @ V(x['dir'])).normalized(); k = x['lunga'] / .1
        if scarta and scarta(b, b + d * x['lunga']): continue
        o = bpy.data.objects.new('Spina', tipi[4 if x.get('taglia') == -1 else x['tipo']].data); coll.objects.link(o); o.rotation_mode = 'QUATERNION'; o.location = b; o.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), x['giro']); g = .42 if x.get('taglia') == -1 else .80 + .45 * k; o.scale = (g, g, k)
def dura():
    """Le spine che non si prendono: la stessa texture, scurita. In Unreal e' M_SpinaDura (importa_cactus_mano.py), stesso colore."""
    m = B['materiale']('M_SpinaDura', 'T_Spina_BC.png', ruv=.5, sss=0); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (.10, .035, .022, 1); nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], b.inputs['Base Color']); return m
def tutto():
    k = B['cassetto']('Cactus_tondo'); mc = B['materiale']('M_CactusBotte', 'T_CactusBotte_BC.png', 'T_CactusBotte_N.png', 'T_CactusBotte_ORM.png'); ms = B['materiale']('M_Spina', 'T_Spina_BC.png', ruv=.35, sss=.35, raggio=(1, .7, .4), scala=.004)
    t = tronco(mc, k); mod = B['cassetto']('Spine_modelli', k); tipi = [B['spina']('SM_Spina_' + n, cu, g, ms, mod) for n, cu, g in (('A', .002, .0043), ('B', .005, .0040), ('C', -.003, .0046), ('G', .012, .0125))]; md = dura(); tipi[3].data.materials[0] = md; f = tipi[0].copy(); f.data = tipi[0].data.copy(); f.name = 'Spina_finta'; mod.objects.link(f); f.data.materials[0] = md; tipi.append(f)
    ST = spine_tronco(); dati = dict(unita='metri; i rametti nel loro spazio, x in fuori', attacco=ATTACCO, tronco=ST, rametti={}); rm = B['cassetto']('Rametti', k); sc = B['cassetto']('Spine', k); assi = []
    for o in list(rm.objects) + list(sc.objects): bpy.data.objects.remove(o)
    for n, az in PROVA:
        o, sp, c = rametto(n, mc, rm); dati['rametti'][n] = dict(spine=sp, asse=c); a = radians(az); W = Matrix.Translation((ATTACCO[0] * cos(a), ATTACCO[0] * sin(a), ATTACCO[1])) @ Matrix.Rotation(a, 4, 'Z'); o.matrix_world = W; metti(sc, tipi, sp, W); assi += [(W @ V(x[:3]), x[3]) for x in c]
    via = lambda a, b: any(min((a.lerp(b, u) - p).length for u in (0, .33, .66, 1)) < r + .018 for p, r in assi); metti(sc, tipi, ST, scarta=via)
    json.dump(dati, open(QUI + '/posizioni_tondo.json', 'w'), indent=0); B['set_'](); mod.hide_viewport = True
    for o in mod.objects: o.hide_render = True
    T = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); return dict(tronco=T(t), rametti={n: (T(bpy.data.objects['SM_Rametto_' + n]), sum(x['taglia'] >= 0 for x in d['spine']), len(d['spine']), min(x['base'][2] for x in d['spine'] if x['taglia'] >= 0) + ATTACCO[1]) for n, d in dati['rametti'].items()}, spine_tronco=len(ST), lato=[round(x, 3) for x in t.dimensions])
def foto():
    """Una vista come il disegno e una dagli occhi di chi gioca."""
    sc = bpy.context.scene; os.makedirs(QUI + '/render', exist_ok=True); out = []
    for n, p, mira, lente, ris in (('intero', (.3, -3.6, .95), (0, 0, .56), 55, (1200, 1000)), ('gioco', (.55, -1.75, 1.05), (.2, -.5, .66), 32, (1280, 720))):
        cd = bpy.data.cameras.get('Cam_' + n) or bpy.data.cameras.new('Cam_' + n); o = bpy.data.objects.get('Cam_' + n) or bpy.data.objects.new('Cam_' + n, cd)
        if o.name not in sc.collection.objects: sc.collection.objects.link(o)
        o.location = p; o.rotation_euler = (V(mira) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lente; cd.clip_start = .01; sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = ris; sc.render.filepath = f'{QUI}/render/tondo_v002_{n}.png'; bpy.ops.render.render(write_still=True); out.append(sc.render.filepath)
    return out

def esporta():
    """Centimetri, come prepara_unreal.py. Scrive i fbx e SpineTondo.inl. La scena non cambia."""
    MOD, SRC = GIOCO + '/02_modelli/props/cactus', GIOCO + '/07_progetti/unreal/DamnCactus/Source/DamnCactus'; sc = bpy.context.scene; k = bpy.data.collections.new('Uscita'); sc.collection.children.link(k); out = {}; u = sc.unit_settings.scale_length; sc.unit_settings.scale_length = .01; m = bpy.data.materials.get('Corpo') or bpy.data.materials.new('Corpo')
    for n in ('SM_CactusTondo', 'SM_Rametto_A', 'SM_Rametto_B', 'SM_Rametto_C', 'SM_Spina_G'):
        v = bpy.data.objects[n]; o = v.copy(); o.data = v.data.copy(); o.matrix_world = Matrix(); k.objects.link(o); nome = n; v.name = n + '_'; o.name = nome; o.data.transform(Matrix.Scale(100, 4)); o.data.materials[0] = m; o.hide_render = False
        for x in sc.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=f'{MOD}/{n}.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', use_tspace=False, bake_anim=False); out[n] = [round(x, 1) for x in o.dimensions]; bpy.data.objects.remove(o); v.name = nome
    bpy.data.collections.remove(k); sc.unit_settings.scale_length = u; D = json.load(open(QUI + '/posizioni_tondo.json'))
    def righe(L): return ''.join(f"{{ {x['base'][0]*100:.3f}f, {-x['base'][1]*100:.3f}f, {x['base'][2]*100:.3f}f, {x['dir'][0]:.4f}f, {-x['dir'][1]:.4f}f, {x['dir'][2]:.4f}f, {x['lunga']*100:.2f}f, {x['giro']:.3f}f, {x['tipo']}, {x.get('taglia', 2)} }},\n" for x in L)
    with open(SRC + '/SpineTondo.inl', 'w', newline='\n') as f:
        f.write('// Scritto da 07_progetti/blender/cactus/crea_tondo.py: non si modifica a mano.\n// base (cm), direzione, lunghezza (cm), giro (rad), modello, taglia\n'); f.write('const FPosto PostiTronco[] = {\n' + righe(D['tronco']) + '};\n')
        for n, d in D['rametti'].items():
            f.write(f'const FPosto PostiRametto{n}[] = {{\n' + righe(d['spine']) + '};\n'); f.write(f'const FVector4f AsseRametto{n}[] = {{ ' + ', '.join(f'FVector4f({x*100:.2f}f, {-y*100:.2f}f, {z*100:.2f}f, {r*100:.2f}f)' for x, y, z, r in d['asse']) + ' };\n')
    return out
