"""Fico d'India di Damn Cactus (zona 2), dal disegno 01_concept/props/cactus_famiglia_it03.png. Pale intere, ognuna un oggetto suo: con il coltellino si taglia quella che si vuole.
Nel Blender aperto, su un file vuoto:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"]()   poi ns["foto"]()   poi ns["esporta"]()
Set, spine, areole e materiali vengono da crea_botte.py e crea_tondo.py; la forma da forma_fico.py; la pelle da pelle_fico.py.
PEZZI
  SM_Fico_Base          la pala che esce dalla sabbia
  SM_Fico_Grande/Media/Piccola   origine = attacco, +Z verso la punta
  SM_Fico_Tagliata      quello che resta di una pala dopo il taglio
  posizioni_fico.json   spine di ogni pala (nello spazio della pala) e tre piante: tipo, padre, posizione, quaternione e scala di ogni pala; "coperte" = spine da saltare perche' ci cresce sopra un'altra pala
COLORE: tutte chiare come nel disegno; finche' la zona e' chiusa il gioco le mette scure (M_SpinaDura)."""
import bpy, json, os, sys, numpy as np
from math import pi, cos, sin, radians
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/')
sys.path.insert(0, QUI); import importlib, forma_fico as FF; importlib.reload(FF); F, TAU = FF.F, 2 * pi
T = {'__file__': QUI + '/crea_tondo.py', '__name__': 'tondo'}; exec(open(QUI + '/crea_tondo.py', encoding='utf-8').read(), T); B = T['B']
def pala(tipo, mat, coll):
    t = FF.TIPI[tipo]; m, n = t['m'], t['n']; u = np.arange(m) / m; tag = 'taglio' in t; k = np.linspace(0, 1, n) if tag else 1 - (1 - np.linspace(0, 1, n)) ** 1.12; k = k if tag else k[:-1]; P = FF.punto(tipo, u[None], k[:, None])
    x0, y0, w, h = t['rett']; U = np.stack(np.broadcast_arrays((x0 + w * np.arange(m + 1) / m) / 4096, 1 - (y0 + h * (1 - k[:, None])) / 4096), -1); n = len(P)
    if tipo == 'Base': P = np.concatenate([P[:1] * [.96, .96, 0] + [0, 0, -.05], P]); U = np.concatenate([U[:1], U]); n += 1
    c = P.mean(1); vol = sum(np.dot(P[i, j] - c[i], np.cross(P[i, (j + 1) % m] - P[i, j], P[i + 1, j] - P[i, j])) for i in range(n // 3, n // 2) for j in range(0, m, 5))
    if vol < 0: P, U = P[:, ::-1], U[:, ::-1]
    fs, uv = B['griglia'](P, U); fs = [f[::-1] for f in fs]; uv = [x for i in range(0, len(uv), 4) for x in uv[i:i + 4][::-1]]; vs = P.reshape(-1, 3).tolist(); b0 = len(vs); vs.append(P[0].mean(0).tolist())
    for j in range(m): q = (j + 1) % m; fs.append([q, j, b0]); uv += [U[0, j + 1], U[0, j], U[0, j]]
    if not tag:
        e = len(vs); vs.append(FF.punto(tipo, 0, 1).tolist()); a = (n - 1) * m
        for j in range(m): q = (j + 1) % m; fs.append([a + j, a + q, e]); uv += [U[-1, j], U[-1, j + 1], (.5 * (U[-1, j] + U[-1, j + 1])[0], 1 - y0 / 4096)]
    else:      # taglio: orlo tondo, poi la polpa un po' incavata
        cc, nn = P[-1].mean(0), np.array([-t['taglio'][1], -t['taglio'][2], 1.]); nn /= np.linalg.norm(nn); g = P[-1] - cc; X, Y, r = FF.POLPA; an = np.arctan2(g[:, 1] / (t['W'] * t['S']), g[:, 0] / t['W']); pu = lambda s: [((X + r * s * cos(a)) / 4096, 1 - (Y + r * s * sin(a)) / 4096) for a in an]; pre = [(n - 1) * m + j for j in range(m)]; pv = pu(1)
        for s, giu in ((.988, .0024), (.95, .0034), (.86, .0012), (.70, -.0035), (.45, -.0065), (.2, -.0070)):
            b = len(vs); vs += (cc + g * s + nn * giu * (1 + .3 * np.sin(3 * an))[:, None]).tolist(); nv = pu(s)
            for j in range(m): q = (j + 1) % m; fs.append([pre[j], pre[q], b + q, b + j]); uv += [pv[j], pv[q], nv[q], nv[j]]
            pre, pv = [b + j for j in range(m)], nv
        vs.append((cc - nn * .007).tolist())
        for j in range(m): q = (j + 1) % m; fs.append([pre[j], pre[q], len(vs) - 1]); uv += [pv[j], pv[q], (X / 4096, 1 - Y / 4096)]
    A = FF.AREOLE[tipo]; posti = [(V(FF.punto(tipo, u_, k_)), V(x)) for (u_, k_, _), x in zip(A['uk'], A['n'])]; return B['mesh']('SM_Fico_' + tipo, *B['con_areole'](vs, fs, uv, posti, .0056), mat, coll)
def spine_di(tipo):
    A = FF.AREOLE[tipo]; r = np.random.default_rng(40 + FF.TIPI[tipo]['seme']); out = []
    for (u, k, bordo), n in zip(A['uk'], A['n']):
        p = FF.punto(tipo, u, k); d = V(n) + V((0, 0, .16 if bordo else .30)) + V(r.normal(0, .09, 3)); d.normalize(); x = r.random()
        l = r.uniform(.078, .100) if bordo else r.uniform(.050, .062) if x < .62 else r.uniform(.066, .078)
        out.append(dict(base=[round(float(x), 5) for x in p], dir=[round(x, 5) for x in d], lunga=round(float(l), 4), giro=round(float(r.uniform(0, TAU)), 3), tipo=int(r.integers(3)), taglia=2 if l > .08 else 1 if l > .064 else 0, bordo=int(bordo)))
    return out
# Piante: (nome, tipo, padre, attacco e punta in pixel del disegno, giro sul proprio asse, quanto si sporge verso chi guarda, scala). La A e' quella del disegno
PIANTE = {
 'A': [('a', 'Grande', 'base', (572, 742), (305, 430), 14, 0, 1), ('b', 'Media', 'a', (412, 415), (440, 115), -8, 0, 1), ('c', 'Piccola', 'a', (270, 560), (78, 492), 10, .05, 1.02), ('d', 'Media', 'base', (690, 692), (700, 310), 48, .04, 1.24), ('e', 'Piccola', 'd', (775, 400), (918, 285), -14, .02, 1.0), ('f', 'Tagliata', 'base', (806, 790), (985, 552), -12, .10, 1)],
 'B': [('a', 'Grande', 'base', (775, 745), (1010, 445), -16, .12, 1), ('b', 'Media', 'a', (960, 440), (1040, 160), 26, 0, 1.04), ('c', 'Media', 'base', (575, 745), (400, 450), 34, -.14, 1.10), ('d', 'Piccola', 'c', (420, 455), (290, 300), -10, 0, 1.06), ('e', 'Piccola', 'base', (672, 692), (650, 500), 40, .12, 1.1), ('f', 'Media', 'base', (505, 900), (330, 800), 8, .16, .82)],
 'C': [('a', 'Grande', 'base', (668, 692), (700, 285), 32, 0, 1.02), ('b', 'Media', 'a', (580, 480), (400, 250), -12, .10, 1), ('c', 'Media', 'a', (730, 290), (800, 0), 10, -.06, .98), ('d', 'Piccola', 'b', (430, 240), (430, 50), 28, 0, 1), ('e', 'Media', 'base', (830, 860), (1010, 640), 22, -.12, .96), ('f', 'Piccola', 'e', (1010, 700), (1160, 610), 0, .06, .98)]}
qui = lambda p: V(((p[0] - 668) * F, 0, (1192 - p[1]) * F))
def monta(P):
    """Matrici delle pale: ogni attacco va sul punto piu' vicino del bordo del padre, poco sotto la buccia."""
    M = {'base': ('Base', Matrix())}
    for n, tipo, padre, a, b, gira, sporge, sc in P:
        tp, W = M[padre]; bordo = [W @ V(FF.punto(tp, u, k, False)) for u in (0, .5) for k in np.linspace(.25, 1, 90)]; q = min(bordo, key=lambda x: ((x - qui(a)) * V((1, .25, 1))).length); d = (qui(b) - qui(a)).normalized() + V((0, -sporge * 2, 0)); d.normalize()
        x = V((0, 1, 0)).cross(d).normalized(); y = d.cross(x); R = Matrix((x, y, d)).transposed().to_4x4(); c = W @ V((0, 0, FF.TIPI[tp]['L'] * .55)); M[n] = (tipo, Matrix.Translation(q + (c - q).normalized() * .012 - d * .010) @ R @ Matrix.Rotation(radians(gira), 4, 'Z') @ Matrix.Scale(sc, 4))
    return M
def coperte(M, SP):
    """Spine che nascono dentro un'altra pala o ci passano attraverso."""
    pr = {}
    for n, (tp, W) in M.items(): g = FF.punto(tp, np.linspace(0, 1, 40, endpoint=False)[None], np.linspace(0, 1, 26)[:, None], False); pr[n] = (W, W.inverted(), tp, g)
    def dentro(n, p, m=.006):
        W, I, tp, g = pr[n]; q = np.array(I @ p); L = FF.TIPI[tp]['L']
        if q[2] < -.01 or q[2] > g[..., 2].max() + m: return False
        r = g[int(np.argmin(np.abs(g[:, :, 2].mean(1) - q[2])))]; c = r.mean(0); v = q[:2] - c[:2]; w, s = np.ptp(r[:, 0]) / 2 + m, np.ptp(r[:, 1]) / 2 + m; return (v[0] / w) ** 2 + (v[1] / s) ** 2 < 1
    out = {}
    for n, (tp, W) in M.items():
        out[n] = [i for i, x in enumerate(SP[tp]) if any(dentro(k, W @ (V(x['base']) + V(x['dir']) * x['lunga'] * t)) for k in M if k != n for t in (.02, .35, .7, 1))]
    return out
def tutto():
    k = B['cassetto']('Cactus_fico'); mc = B['materiale']('M_CactusFico', 'T_CactusFico_BC.png', 'T_CactusFico_N.png', 'T_CactusFico_ORM.png'); ms = B['materiale']('M_Spina', 'T_Spina_BC.png', ruv=.35, sss=.35, raggio=(1, .7, .4), scala=.004); mod = B['cassetto']('Modelli', k)
    tipi = [B['spina']('SM_Spina_' + n, cu, g, ms, mod) for n, cu, g in (('A', .002, .0043), ('B', .005, .0040), ('C', -.003, .0046))]; O = {t: pala(t, mc, mod) for t in FF.TIPI}; SP = {t: spine_di(t) for t in FF.TIPI}; dati = dict(unita='metri; ogni pala nel suo spazio, z verso la punta; quaternione wxyz', spine=SP, piante={}); es = {}
    for i, (nome, P) in enumerate(PIANTE.items()):
        M = monta(P); cop = coperte(M, SP); cl = B['cassetto']('Pianta_' + nome, k); sp = B['cassetto']('Spine_' + nome, cl); [bpy.data.objects.remove(o) for c in (cl, sp) for o in list(c.objects)]; dati['piante'][nome] = []; S = Matrix.Translation((2.2 * i, 0, 0))
        for n, (tp, W) in M.items():
            o = bpy.data.objects.new(f'{nome}_{n}', O[tp].data); cl.objects.link(o); o.matrix_world = S @ W; L = [x for j, x in enumerate(SP[tp]) if j not in cop[n]]; c, q, s = W.decompose()
            for x in L:
                b = S @ W @ V(x['base']); d = (W.to_3x3() @ V(x['dir'])).normalized(); g = x['lunga'] / .1; e = bpy.data.objects.new('Spina', tipi[x['tipo']].data); sp.objects.link(e); e.rotation_mode = 'QUATERNION'; e.location = b; e.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), x['giro']); w = .80 + .45 * g; e.scale = (w, w, g)
            dati['piante'][nome].append(dict(nome=n, tipo=tp, padre=next((p[2] for p in P if p[0] == n), None), posizione=[round(x, 5) for x in c], quaternione=[round(x, 6) for x in q], scala=round(s.x, 4), coperte=cop[n]))
        es[nome] = dict(pale=len(M), spine=sum(len(SP[tp]) - len(cop[n]) for n, (tp, _) in M.items()), alta=round(max((W @ V(p)).z for tp, W in M.values() for p in FF.punto(tp, np.linspace(0, 1, 24)[None], np.linspace(0, 1, 24)[:, None], False).reshape(-1, 3)), 3))
    json.dump(dati, open(QUI + '/posizioni_fico.json', 'w'), indent=0); B['set_'](); mod.hide_viewport = True
    for o in mod.objects: o.hide_render = True
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); return dict(piante=es, triangoli={t: tri(o) for t, o in O.items()}, spine={t: len(s) for t, s in SP.items()})
def foto(quali=('disegno', 'vicino', 'dietro', 'B', 'C')):
    sc = bpy.context.scene; out = []; alto = 1280 * F
    for n, p, mira, lente, ris in (('disegno', None, None, 0, (1120, 1280)), ('vicino', (.10, -1.15, .95), (-.12, 0, .72), 40, (1100, 1000)), ('dietro', (1.5, 2.5, 1.0), (0, 0, .62), 50, (1000, 1100)), ('B', (2.35, -3.2, .75), (2.2, 0, .62), 50, (1000, 1100)), ('C', (4.55, -3.2, .75), (4.45, 0, .70), 50, (1000, 1100))):
        if n not in quali: continue
        cd = bpy.data.cameras.get('Fico_' + n) or bpy.data.cameras.new('Fico_' + n); o = bpy.data.objects.get('Fico_' + n) or bpy.data.objects.new('Fico_' + n, cd); o.name in sc.collection.objects or sc.collection.objects.link(o); cd.clip_start = .01
        if p: o.location = p; o.rotation_euler = (V(mira) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lente
        else: o.location = ((560 - 668) * F, -5, .33); o.rotation_euler = (pi / 2, 0, 0); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 24 * 5 / alto; cd.shift_y = ((1192 - 640) * F - .33) / alto
        sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = ris; sc.render.filepath = f'{QUI}/render/fico_v001_{n}.png'; bpy.ops.render.render(write_still=True); out.append(n)
    return out
def esporta():
    """Centimetri, come crea_tondo.py: cinque fbx, le tre texture e posizioni_fico.json accanto ai modelli. Le spine sono SM_Spina_A/B/C, gia' pubblicate con la botte. La scena non cambia."""
    import shutil
    MOD, TEX = GIOCO + '/02_modelli/props/cactus', GIOCO + '/03_texture/asset/cactus'; sc = bpy.context.scene; k = bpy.data.collections.new('Uscita'); sc.collection.children.link(k); u = sc.unit_settings.scale_length; sc.unit_settings.scale_length = .01; m = bpy.data.materials.get('Corpo') or bpy.data.materials.new('Corpo'); out = {}
    try:
        for t in FF.TIPI:
            n = 'SM_Fico_' + t; v = bpy.data.objects[n]; o = v.copy(); o.data = v.data.copy(); o.matrix_world = Matrix(); k.objects.link(o); v.name = n + '_'; o.name = n; o.data.transform(Matrix.Scale(100, 4)); o.data.materials[0] = m; o.hide_render = False
            for x in sc.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f'{MOD}/{n}.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', use_tspace=False, bake_anim=False); out[n] = [round(x, 1) for x in o.dimensions]; d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); v.name = n
    finally: bpy.data.collections.remove(k); sc.unit_settings.scale_length = u
    for n in ('BC', 'N', 'ORM'): shutil.copyfile(f'{QUI}/texture/T_CactusFico_{n}.png', f'{TEX}/T_CactusFico_{n}.png')
    shutil.copyfile(QUI + '/posizioni_fico.json', MOD + '/posizioni_fico.json'); return out
