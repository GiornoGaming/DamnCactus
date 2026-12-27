"""Saguaro di Damn Cactus (zona 5), dal saguaro del teaser portato sul disegno 01_concept/props/cactus_famiglia_it03.png.
Nel Blender aperto, su un file vuoto:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"]()   poi ns["foto"](), e ns["esporta"]() dopo l'ok dell'utente
Forma da forma_saguaro.py, pelle da pelle_saguaro.py; set, taglio, areole e tinta delle spine da crea_botte.py e crea_cholla.py.
PEZZI
  SM_Saguaro_Ceppo                    quello che resta a terra: origine a terra
  SM_Saguaro_Fusto                    la parte che cade con la motosega: origine al centro del taglio, a 42 cm. Uniti, il taglio non si vede (stesso giro di punti, stesse normali)
  SM_Saguaro_Grande/Medio/Piccolo     bracci: origine = attacco, escono lungo +Z e girano verso +X; alla base hanno gia' il taglio verde
  SM_Saguaro_Ferita                   segno verde che resta sul fusto dove si e' tolto un braccio
  SM_Ciuffo12_A/B/C                   dodici spine in un oggetto solo: una lunga, tre medie, otto a raggiera. Si toglie intero e conta dodici
  posizioni_saguaro.json              ciuffi di ogni pezzo e tre piante da tre bracci (stesso formato della cholla)"""
import bpy, json, os, sys, numpy as np
from math import pi, cos, sin, radians
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/')
sys.path.insert(0, QUI); import importlib, forma_saguaro as FS; importlib.reload(FS); F, TAU = FS.F, 2 * pi
C = {'__file__': QUI + '/crea_cholla.py', '__name__': 'cholla'}; exec(open(QUI + '/crea_cholla.py', encoding='utf-8').read(), C); B = C['B']; C['X0'], C['Y0'], C['RP'] = FS.POLPA; C['AX'], C['AY'] = FS.AREOLA; tappo, areole = C['tappo'], C['areole']
SF = FS.ASSI['Fusto']; ST = float(np.interp(FS.TAGLIO, SF['z'], SF['l'])); KT = ST / FS.LF; CT = FS.punto('Fusto', np.arange(84) / 84, KT).mean(0)      # dove passa la motosega
def uv_di(tipo, j, s, alto):
    """u, v nell'atlante per la colonna j (0..m) e la lunghezza s"""
    t = FS.TIPI[tipo]; meta = t['m'] * t['giro'] // t['coste']; fusto = tipo == 'Fusto'; x, y, w, h = FS.STRISCE['braccio' if not fusto else 'alto' if alto else 'basso']; f = ((FS.LF if alto else FS.LF / 2) - s) / (FS.LF / 2) if fusto else (FS.ASSI[tipo]['l'][-1] - s) / FS.LB
    return lambda d: ((x + w * (j % meta + d) / meta) / 4096, 1 - (y + h * f) / 4096)
def pezzo(nome, tipo, da, a, mat, coll):
    t, A = FS.TIPI[tipo], FS.ASSI[tipo]; m = t['m']; L = A['l'][-1]; kc = A['corpo'] / L; k = np.r_[np.linspace(0, kc, t['n']), kc + (1 - kc) * np.array([.12, .24, .36, .48, .60, .72, .83, .92, .97])]
    if tipo == 'Fusto': k = np.unique(np.r_[k[np.abs(k - KT) > .003], KT]); k = np.unique(np.r_[k[np.abs(k - .5) > .003], .5])
    P = FS.punto(tipo, (np.arange(m) / m)[None], k[:, None]); N = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12; sel = np.nonzero((k >= da - 1e-9) & (k <= a + 1e-9))[0]; P, N, k = P[sel], N[sel], k[sel]; n = len(k); vs = P.reshape(-1, 3).tolist(); fs, uv = [], []
    for i in range(n - 1):
        alto = k[i] >= .5 - 1e-9
        for j in range(m): q = (j + 1) % m; g0, g1 = uv_di(tipo, j, k[i] * L, alto), uv_di(tipo, j, k[i + 1] * L, alto); fs.append([i * m + j, i * m + q, (i + 1) * m + q, (i + 1) * m + j]); uv += [g0(0), g0(1), g1(1), g1(0)]
    def chiudi(riga, su, anelli): b = len(vs); vs.extend(P[riga].tolist()); c = P[riga].mean(0); tappo(vs, fs, uv, list(range(b, b + m)), c, P[riga] - c, np.array([0, 0, 1. if su else -1.]), anelli, su)
    dentro = [(.985, -.0010), (.90, -.0030), (.70, -.0060), (.42, -.0080), (.16, -.0085)]
    if a >= 1:
        e = len(vs); vs.append(FS.punto(tipo, 0, 1).tolist()); b = (n - 1) * m
        for j in range(m): g0, g1 = uv_di(tipo, j, k[-1] * L, True), uv_di(tipo, j, L, True); fs.append([b + j, b + (j + 1) % m, e]); uv += [g0(0), g0(1), g1(.5)]
    else: chiudi(-1, True, dentro)
    if tipo == 'Fusto' and da == 0:      # sotto la sabbia
        b = len(vs); vs += (P[0] - [0, 0, .12]).tolist(); vs.append([0, 0, -.12])
        for j in range(m): q = (j + 1) % m; g = uv_di(tipo, j, 0, False); fs += [[b + j, b + q, q, j], [b + q, b + j, b + m]]; uv += [g(0), g(1), g(1), g(0), g(1), g(0), g(.5)]
    elif tipo == 'Fusto': chiudi(0, False, dentro)
    else: r = t['R'] * .86; chiudi(0, False, [(.98, r * .05), (.91, r * .13), (.70, r * .22), (.42, r * .28), (.16, r * .30)])
    Z = FS.CIUFFI[tipo]; posti = [(p, x) for p, x, (_, kk) in zip(Z['p'], Z['n'], Z['uk']) if da <= kk <= a]; vs, fs, uv = areole(vs, fs, uv, posti, .0085); vs = np.array(vs); nv = np.zeros_like(vs); nv[:n * m] = N.reshape(-1, 3)
    if tipo == 'Fusto' and da > 0: vs = vs - CT
    o = B['mesh'](nome, vs, fs, uv, mat, coll); o.data.normals_split_custom_set_from_vertices(nv.tolist()); return o
def ferita(mat, coll):
    m = 32; an = np.arange(m) / m * TAU; g = np.stack([np.cos(an), np.sin(an), 0 * an], 1) * .096 * (1 + .03 * np.sin(3 * an))[:, None]; vs = (g * 1.02 + [0, 0, -.075]).tolist(); fs, uv = [], []
    tappo(vs, fs, uv, list(range(m)), np.zeros(3), g, np.array([0, 0, 1.]), [(1, -.016), (.955, .0020), (.85, .0070), (.62, .0060), (.36, .0035), (.15, .002)], True); return B['mesh']('SM_Saguaro_Ferita', vs, fs, uv, mat, coll)
def ciuffo(nome, seme, mat, coll):
    r = np.random.default_rng(seme + 20); vs, fs, uv = [], [], []; vq = lambda h: .01 + .98 * max(h, 0)
    L12 = [(.100, r.uniform(3, 10), r.uniform(0, 360), .0044, 6)] + [(r.uniform(.044, .056), r.uniform(26, 38), 120 * i + r.uniform(-14, 14) + 40 * seme, .0021, 4) for i in range(3)] + [(r.uniform(.022, .031), r.uniform(56, 70), 45 * i + r.uniform(-9, 9), .0014, 4) for i in range(8)]
    for x, (L, ap, az, g, l) in enumerate(L12):
        ap, az = radians(ap), radians(az); d = V((sin(ap) * cos(az), sin(ap) * sin(az), cos(ap))); a = d.orthogonal().normalized(); e = d.cross(a); cu = r.uniform(-.05, .05) * L; base = V((d.x, d.y, 0)) * .0038 + V((0, 0, .001)); k = len(vs); q = [(-.03, .9), (.07, 1.0), (.45, .70), (.80, .32)] if x == 0 else [(-.05, 1.0), (.50, .66)]
        for h, w in q: vs += [tuple(base + d * L * h + a * cu * h * h + (a * cos(TAU * j / l) + e * sin(TAU * j / l)) * g * w) for j in range(l)]
        vs.append(tuple(base + d * L + a * cu)); z = len(q) - 1
        for y in range(z):
            for j in range(l): o = (j + 1) % l; fs.append([k + y * l + j, k + y * l + o, k + (y + 1) * l + o, k + (y + 1) * l + j]); uv += [(j / l, vq(q[y][0])), ((j + 1) / l, vq(q[y][0])), ((j + 1) / l, vq(q[y + 1][0])), (j / l, vq(q[y + 1][0]))]
        for j in range(l): fs.append([k + z * l + j, k + z * l + (j + 1) % l, k + (z + 1) * l]); uv += [(j / l, vq(q[-1][0])), ((j + 1) / l, vq(q[-1][0])), ((j + .5) / l, .995)]
    return B['mesh'](nome, vs, fs, uv, mat, coll)
def ciuffi_di():
    out = {}
    for tipo in FS.TIPI:
        Z = FS.CIUFFI[tipo]; r = np.random.default_rng(80 + FS.TIPI[tipo]['seme'])
        for p, n, (_, k) in zip(Z['p'], Z['n'], Z['uk']):
            pz = tipo if tipo != 'Fusto' else 'Ceppo' if k < KT else 'Fusto'; p = p - CT if pz == 'Fusto' else p; d = (V(n) + V((0, 0, .12 if tipo == 'Fusto' else 0)) + V(r.normal(0, .07, 3))).normalized()
            out.setdefault(pz, []).append(dict(base=[round(float(x), 5) for x in p], dir=[round(x, 5) for x in d], lunga=round(float(r.uniform(.120, .158)), 4), giro=round(float(r.uniform(0, TAU)), 3), tipo=int(r.integers(3)), spine=12))
    return out
# Piante: grandezza, poi (nome, braccio, quota sul fusto, direzione in gradi: 0 = destra, 90 = dietro, 180 = sinistra, quanto sale). La A e' quella del disegno, con il terzo braccio dietro
PIANTE = {'A': (1.0, [('a', 'Medio', 1.40, 184, 0), ('b', 'Grande', 1.09, -3, -4), ('c', 'Piccolo', 1.62, 78, 4)]), 'B': (.84, [('a', 'Medio', 1.62, 12, 2), ('b', 'Piccolo', 1.22, 196, 0), ('c', 'Piccolo', 1.50, 285, 4)]), 'C': (1.10, [('a', 'Grande', 1.24, 176, 0), ('b', 'Piccolo', 1.72, -18, 6), ('c', 'Medio', 1.05, 300, -2)])}
AX_, RX_, KX_ = FS.asse('Fusto', 90); ASSE = {t: FS.asse(t)[:2] for t in ('Grande', 'Medio', 'Piccolo')}; ASSE['Ceppo'] = (AX_[KX_ <= KT], RX_[KX_ <= KT]); ASSE['Fusto'] = (AX_[KX_ > KT] - CT, RX_[KX_ > KT])
def mondo(tp, W): A, R = ASSE[tp]; return np.array([W @ V(c) for c in A]), R * W.to_scale().x
def monta(sc, P):
    S = Matrix.Scale(sc, 4); M = {'ceppo': ('Ceppo', S, None, None), 'fusto': ('Fusto', S @ Matrix.Translation(V(CT)), 'ceppo', None)}
    for n, tp, z, az, sale in P:
        i = int(np.argmin(np.abs(AX_[:, 2] - z))); a, q = radians(az), radians(sale); e = V((cos(a) * cos(q), sin(a) * cos(q), sin(q))); su = V((-cos(a) * sin(q), -sin(a) * sin(q), cos(q))); R = Matrix((su, e.cross(su), e)).transposed().to_4x4(); h = V((cos(a), sin(a), 0)); M[n] = (tp, S @ Matrix.Translation(V(AX_[i]) + e * RX_[i] * .72) @ R, 'fusto', ((V(AX_[i]) + h * RX_[i] * 1.04) * sc, h))
    return M
def coperti(M, SP):
    ax = {n: mondo(*x[:2]) for n, x in M.items()}; out = {}
    for n, x in M.items():
        W = x[1]; out[n] = []
        for i, c in enumerate(SP[x[0]]):
            b = W @ V(c['base']); e = b + (W.to_3x3() @ V(c['dir'])).normalized() * c['lunga'] * .6
            if any((np.linalg.norm(A - np.array(p), axis=1) - R).min() < g for k, (A, R) in ax.items() if k != n and {k, n} != {'ceppo', 'fusto'} for p, g in ((b, .012), (e, -.004))): out[n].append(i)
    br = [n for n in M if n not in ('ceppo', 'fusto')]; d = lambda a, b, i=0: round(float((np.linalg.norm(ax[a][0][i:, None] - ax[b][0][None], axis=-1) - ax[a][1][i:, None] - ax[b][1][None]).min()) * 100, 1); return out, {**{a + b: d(a, b) for a in br for b in br if a < b}, **{a + '-fusto': d(a, 'fusto', 28) for a in br}}
def tutto():
    k = B['cassetto']('Cactus_saguaro'); mc = B['materiale']('M_CactusSaguaro', 'T_CactusSaguaro_BC.png', 'T_CactusSaguaro_N.png', 'T_CactusSaguaro_ORM.png'); ms = C['spine_calde'](); mod = B['cassetto']('Modelli', k); tipi = [ciuffo('SM_Ciuffo12_' + n, i + 1, ms, mod) for i, n in enumerate('ABC')]
    O = {'Ceppo': pezzo('SM_Saguaro_Ceppo', 'Fusto', 0, KT, mc, mod), 'Fusto': pezzo('SM_Saguaro_Fusto', 'Fusto', KT, 1, mc, mod), **{t: pezzo('SM_Saguaro_' + t, t, 0, 1, mc, mod) for t in ('Grande', 'Medio', 'Piccolo')}}; fe = ferita(mc, mod); SP = ciuffi_di(); dati = dict(unita='metri; ogni pezzo nel suo spazio; quaternione wxyz', taglio=[round(float(x), 5) for x in CT], ciuffi=SP, piante={}); es = {}
    def posa(nome, M, S, cop):
        cl = B['cassetto']('Pianta_' + nome, k); sp = B['cassetto']('Ciuffi_' + nome, cl); [bpy.data.objects.remove(o) for c in (cl, sp) for o in list(c.objects)]
        for n, x in M.items():
            W = S @ x[1]; o = bpy.data.objects.new(f'{nome}_{n}', O[x[0]].data); cl.objects.link(o); o.matrix_world = W; g0 = W.to_scale().x
            for j, y in enumerate(SP[x[0]]):
                if j in cop[n]: continue
                e = bpy.data.objects.new('Ciuffo', tipi[y['tipo']].data); sp.objects.link(e); e.rotation_mode = 'QUATERNION'; e.location = W @ V(y['base']); e.rotation_quaternion = (W.to_3x3() @ V(y['dir'])).normalized().to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), y['giro']); g = y['lunga'] / .1 * g0; e.scale = (g, g, g)
        return cl, sp
    for i, (nome, (sc, P)) in enumerate(PIANTE.items()):
        M = monta(sc, P); cop, luce = coperti(M, SP); cl, sp = posa(nome, M, Matrix.Translation((3.2 * i, 0, 0)), cop); L = []
        for n, x in M.items():
            c, q, s = x[1].decompose(); r = dict(nome=n, tipo=x[0], padre=x[2], posizione=[round(v, 5) for v in c], quaternione=[round(v, 6) for v in q], scala=round(s.x, 4), coperti=cop[n])
            if x[3]: r['ferita'] = dict(posizione=[round(v, 5) for v in x[3][0]], verso=[round(v, 5) for v in x[3][1]])
            L.append(r)
        dati['piante'][nome] = L; u = len(sp.objects); es[nome] = dict(ciuffi=u, spine=12 * u, luce_cm=luce, alta=round(sc * 3.05, 2))
    json.dump(dati, open(QUI + '/posizioni_saguaro.json', 'w'), indent=0)
    # prova del taglio, solo per la foto: ceppo, fusto e un braccio a terra
    giu = Matrix.Rotation(radians(24), 4, 'Z') @ Matrix.Rotation(radians(90), 4, 'Y'); T = {'ceppo': ('Ceppo', Matrix()), 'fusto': ('Fusto', Matrix.Translation((.42, .12, .19)) @ giu), 'braccio': ('Piccolo', Matrix.Translation((.05, -.80, .105)) @ Matrix.Rotation(radians(-12), 4, 'Z') @ Matrix.Rotation(radians(90), 4, 'Y') @ Matrix.Rotation(radians(90), 4, 'Z'))}
    cl, sp = posa('Tagliata', T, Matrix.Translation((-5, 0, 0)), {n: [] for n in T}); p, h = V(AX_[int(np.argmin(np.abs(AX_[:, 2] - 1.0)))]), V((-1, 0, 0)); o = bpy.data.objects.new('Tagliata_ferita', fe.data); cl.objects.link(o); W = Matrix.Translation((-5, 0, 0)) @ T['fusto'][1] @ Matrix.Translation(-V(CT)); o.matrix_world = W @ Matrix.Translation(p + h * RX_[30] * 1.04) @ h.to_track_quat('Z', 'Y').to_matrix().to_4x4(); [bpy.data.objects.remove(e) for e in list(sp.objects) if (e.location - o.matrix_world.translation).length < .115]
    B['set_'](); mod.hide_viewport = True
    for o in mod.objects: o.hide_render = True
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); return dict(piante=es, triangoli={o.name: tri(o) for o in mod.objects}, ciuffi={t: len(s) for t, s in SP.items()})
def foto(quali=('disegno', 'vicino', 'dietro', 'B', 'C', 'taglio')):
    sc = bpy.context.scene; out = []; alto = 2070 * F
    for n, p, mira, lente, ris in (('disegno', None, None, 0, (798, 1500)), ('vicino', (.75, -1.9, 1.75), (.22, 0, 1.72), 36, (1000, 1100)), ('dietro', (2.6, 6.4, 1.6), (0, 0, 1.50), 48, (800, 1200)), ('B', (3.4, -7.2, 1.5), (3.2, 0, 1.45), 50, (800, 1200)), ('C', (6.6, -7.2, 1.5), (6.4, 0, 1.60), 50, (800, 1200)), ('taglio', (-5.75, -1.75, 1.25), (-4.72, 0, .22), 30, (1300, 900))):
        if n not in quali: continue
        cd = bpy.data.cameras.get('Saguaro_' + n) or bpy.data.cameras.new('Saguaro_' + n); o = bpy.data.objects.get('Saguaro_' + n) or bpy.data.objects.new('Saguaro_' + n, cd); o.name in sc.collection.objects or sc.collection.objects.link(o); cd.clip_start = .01
        if p: o.location = p; o.rotation_euler = (V(mira) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lente
        else: o.location = ((549 - 535) * F, -9, .5); o.rotation_euler = (pi / 2, 0, 0); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 24 * 9 / alto; cd.shift_y = ((2000 - 1035) * F - .5) / alto
        sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = ris; sc.render.filepath = f'{QUI}/render/saguaro_v001_{n}.png'; bpy.ops.render.render(write_still=True); out.append(n)
    return out
PEZZI = ['SM_Saguaro_' + t for t in ('Ceppo', 'Fusto', 'Grande', 'Medio', 'Piccolo', 'Ferita')] + ['SM_Ciuffo12_' + n for n in 'ABC']
def esporta():
    """Centimetri, come crea_cholla.py: nove fbx, le tre texture e posizioni_saguaro.json accanto ai modelli. I ciuffi usano T_Spina_BC, gia' pubblicata, moltiplicata per (1, .86, .60). La scena non cambia."""
    import shutil
    MOD, TEX = GIOCO + '/02_modelli/props/cactus', GIOCO + '/03_texture/asset/cactus'; sc = bpy.context.scene; k = bpy.data.collections.new('Uscita'); sc.collection.children.link(k); u = sc.unit_settings.scale_length; sc.unit_settings.scale_length = .01; m = bpy.data.materials.get('Corpo') or bpy.data.materials.new('Corpo'); out = {}
    try:
        for n in PEZZI:
            v = bpy.data.objects[n]; o = v.copy(); o.data = v.data.copy(); o.matrix_world = Matrix(); k.objects.link(o); v.name = n + '_'; o.name = n; o.data.transform(Matrix.Scale(100, 4)); o.data.materials[0] = m; o.hide_render = False
            for x in sc.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f'{MOD}/{n}.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', use_tspace=False, bake_anim=False); out[n] = [round(x, 1) for x in o.dimensions]; d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); v.name = n
    finally: bpy.data.collections.remove(k); sc.unit_settings.scale_length = u
    for n in ('BC', 'N', 'ORM'): shutil.copyfile(f'{QUI}/texture/T_CactusSaguaro_{n}.png', f'{TEX}/T_CactusSaguaro_{n}.png')
    shutil.copyfile(QUI + '/posizioni_saguaro.json', MOD + '/posizioni_saguaro.json'); return out
