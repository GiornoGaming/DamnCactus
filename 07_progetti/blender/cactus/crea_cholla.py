"""Cholla di Damn Cactus (zona 3), dal disegno 01_concept/props/cactus_famiglia_it03.png. Ogni braccio e' un oggetto suo e si stacca: alla base ha gia' il taglio verde, nascosto finche' resta attaccato.
Nel Blender aperto, su un file vuoto:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"]()   poi ns["foto"]()   poi ns["esporta"]()
Set, spine e materiali vengono da crea_botte.py; la forma da forma_cholla.py; la pelle da pelle_cholla.py.
PEZZI
  SM_Cholla_Tronco                fusto con dieci coste
  SM_Cholla_Lungo/Medio/Corto     bracci: origine = attacco, partono lungo +Z e piegano verso +X
  SM_Cholla_Ferita                il segno verde che resta dove si e' staccato un braccio: origine sulla buccia, +Z in fuori
  SM_Ciuffo_A/B/C                 quattro spine sottili in un oggetto solo: si toglie intero e conta quattro. Perno alla base, +Z in fuori, la piu' lunga 10 cm
  posizioni_cholla.json           ciuffi di ogni pezzo (nello spazio del pezzo) e tre piante: tipo, padre, posizione, quaternione, scala, ciuffi coperti da un altro braccio, posto della ferita"""
import bpy, json, os, sys, numpy as np
from math import pi, cos, sin, radians
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/')
sys.path.insert(0, QUI); import importlib, forma_cholla as FC; importlib.reload(FC); F, TAU = FC.F, 2 * pi
B = {'__file__': QUI + '/crea_botte.py', '__name__': 'botte'}; exec(open(QUI + '/crea_botte.py', encoding='utf-8').read(), B)
X0, Y0, RP = FC.POLPA; AX, AY = 2688, 3288      # centro del taglio e delle areole nell'atlante: crea_saguaro.py li cambia con i suoi
def tappo(vs, fs, uv, pre, c, g, giu, anelli, verso):
    """Taglio verde tondo: dal giro di vertici 'pre' verso il centro. giu = direzione in cui sporge."""
    m = len(pre); an = np.arange(m) / m * TAU; pu = lambda s: [((X0 + RP * s * cos(a)) / 4096, 1 - (Y0 + RP * s * sin(a)) / 4096) for a in an]; pv = pu(1); metti = lambda f, u: (fs.append(f if verso else f[::-1]), uv.extend(u if verso else u[::-1]))
    for s, h in anelli:
        b = len(vs); vs += (c + g * s + giu * h).tolist(); nv = pu(s)
        for j in range(m): q = (j + 1) % m; metti([pre[j], pre[q], b + q, b + j], [pv[j], pv[q], nv[q], nv[j]])
        pre, pv = [b + j for j in range(m)], nv
    vs.append((c + giu * (anelli[-1][1] * 1.02)).tolist())
    for j in range(m): q = (j + 1) % m; metti([pre[j], pre[q], len(vs) - 1], [pv[j], pv[q], (X0 / 4096, 1 - Y0 / 4096)])
def areole(vs, fs, uv, posti, r=.0042, l=8):
    vs, fs, uv = [tuple(x) for x in vs], list(fs), [tuple(x) for x in uv]; rn = np.random.default_rng(3); uva = lambda a, b: ((AX + 100 * a) / 4096, 1 - (AY + 100 * b) / 4096)
    for p, n in posti:
        p, n = V(p), V(n); a = n.orthogonal().normalized(); e = n.cross(a); q = r * rn.uniform(.85, 1.2); k = len(vs); vs += [tuple(p + (a * cos(TAU * i / l) + e * sin(TAU * i / l)) * q * w + n * q * h) for w, h in ((1, -.35), (.72, .34)) for i in range(l)] + [tuple(p + n * q * .52)]
        for i in range(l): j = (i + 1) % l; o = [(cos(TAU * x / l), sin(TAU * x / l)) for x in (i, i + 1)]; fs += [[k + i, k + j, k + l + j, k + l + i], [k + l + i, k + l + j, k + 2 * l]]; uv += [uva(*o[0]), uva(*o[1]), uva(o[1][0] * .72, o[1][1] * .72), uva(o[0][0] * .72, o[0][1] * .72), uva(o[0][0] * .72, o[0][1] * .72), uva(o[1][0] * .72, o[1][1] * .72), uva(0, 0)]
    return vs, fs, uv
def pezzo(tipo, mat, coll):
    t, A = FC.TIPI[tipo], FC.ASSI[tipo]; m, n = t['m'], t['n']; kc = A['corpo'] / A['l'][-1]; k = np.r_[np.linspace(0, kc, n - 7), kc + (1 - kc) * np.array([.18, .36, .53, .69, .83, .94])]; P = FC.punto(tipo, (np.arange(m) / m)[None], k[:, None]); n = len(k)
    x0, y0, w, h = t['rett']; U = np.stack(np.broadcast_arrays((x0 + w * np.arange(m + 1) / m) / 4096, 1 - (y0 + h * (1 - k[:, None])) / 4096), -1)
    if tipo == 'Tronco': P = np.concatenate([P[:1] + [0, 0, -.06], P]); U = np.concatenate([U[:1], U]); n += 1
    fs, uv = B['griglia'](P, U); fs = [f[::-1] for f in fs]; uv = [x for i in range(0, len(uv), 4) for x in uv[i:i + 4][::-1]]; vs = P.reshape(-1, 3).tolist(); e = len(vs); vs.append(FC.punto(tipo, 0, 1).tolist()); a = (n - 1) * m
    for j in range(m): q = (j + 1) % m; fs.append([a + j, a + q, e]); uv += [U[-1, j], U[-1, j + 1], (.5 * (U[-1, j] + U[-1, j + 1])[0], 1 - y0 / 4096)]
    c = P[0].mean(0); g = P[0] - c
    if tipo == 'Tronco':
        b = len(vs); vs.append(c.tolist())
        for j in range(m): q = (j + 1) % m; fs.append([q, j, b]); uv += [U[0, j + 1], U[0, j], U[0, j]]
    else: r = t['R'] * .74; tappo(vs, fs, uv, list(range(m)), c, g, np.array([0, 0, -1.]), [(.975, r * .10), (.90, r * .24), (.70, r * .40), (.42, r * .50), (.16, r * .54)], False)
    Z = FC.CIUFFI[tipo]; return B['mesh']('SM_Cholla_' + tipo, *areole(vs, fs, uv, list(zip(Z['p'], Z['n']))), mat, coll)
def ferita(mat, coll):
    m = 24; an = np.arange(m) / m * TAU; g = np.stack([np.cos(an), np.sin(an), 0 * an], 1) * .037 * (1 + .04 * np.sin(3 * an))[:, None]; vs = (g * 1.02 + [0, 0, -.034]).tolist(); fs, uv = [], []
    tappo(vs, fs, uv, list(range(m)), np.zeros(3), g, np.array([0, 0, 1.]), [(1, -.008), (.95, .0014), (.84, .0040), (.62, .0022), (.36, .0008), (.15, 0)], True); return B['mesh']('SM_Cholla_Ferita', vs, fs, uv, mat, coll)
def ciuffo(nome, seme, mat, coll):
    """Quattro spine: una lunga quasi dritta e tre aperte attorno, un filo incurvate."""
    r = np.random.default_rng(seme); vs, fs, uv = [], [], []; l = 5
    for i in range(4):
        L = .100 if i == 0 else r.uniform(.060, .078); az = r.uniform(0, TAU) if i == 0 else TAU * (i / 3 + r.uniform(-.07, .07)) + seme; ap = radians(r.uniform(4, 12) if i == 0 else r.uniform(34, 50)); d = V((sin(ap) * cos(az), sin(ap) * sin(az), cos(ap))); a = d.orthogonal().normalized(); e = d.cross(a); cu = r.uniform(-.006, .006); g = .00225 if i == 0 else .00190; base = V((d.x, d.y, 0)) * .0022; k = len(vs); q = [(-.03, .9), (.08, 1.0), (.42, .74), (.78, .36)]
        for h, w in q: vs += [tuple(base + d * L * h + a * cu * h * h + (a * cos(TAU * j / l) + e * sin(TAU * j / l)) * g * w) for j in range(l)]
        vs.append(tuple(base + d * L + a * cu)); vq = lambda h: .01 + .98 * max(h, 0)
        for x in range(3):
            for j in range(l): o = (j + 1) % l; fs.append([k + x * l + j, k + x * l + o, k + (x + 1) * l + o, k + (x + 1) * l + j]); uv += [(j / l, vq(q[x][0])), ((j + 1) / l, vq(q[x][0])), ((j + 1) / l, vq(q[x + 1][0])), (j / l, vq(q[x + 1][0]))]
        for j in range(l): fs.append([k + 3 * l + j, k + 3 * l + (j + 1) % l, k + 4 * l]); uv += [(j / l, vq(.78)), ((j + 1) / l, vq(.78)), ((j + .5) / l, .995)]
    return B['mesh'](nome, vs, fs, uv, mat, coll)
def spine_calde():
    """Le spine della cholla sono piu' dorate: stessa texture, moltiplicata. In Unreal un'istanza di M_Spina con lo stesso colore."""
    m = B['materiale']('M_SpinaCholla', 'T_Spina_BC.png', ruv=.35, sss=.30, raggio=(1, .7, .4), scala=.003); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (1, .86, .60, 1); nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], b.inputs['Base Color']); return m
def ciuffi_di(tipo):
    Z = FC.CIUFFI[tipo]; r = np.random.default_rng(60 + FC.TIPI[tipo]['seme']); out = []
    for p, n in zip(Z['p'], Z['n']): d = (V(n) + V(r.normal(0, .10, 3))).normalized(); l = r.uniform(.072, .100); out.append(dict(base=[round(float(x), 5) for x in p], dir=[round(x, 5) for x in d], lunga=round(float(l), 4), giro=round(float(r.uniform(0, TAU)), 3), tipo=int(r.integers(3)), spine=4))
    return out
# Piante: (nome, tipo, padre, attacco, meta', punta in pixel del disegno, quanto si sporge la punta: negativo = verso chi guarda). La A e' quella del disegno; padre None = a terra
PIANTE = {
 'A': [('a', 'Lungo', 't', (830, 850), (600, 590), (530, 215), .02), ('b', 'Corto', 'a', (560, 520), (380, 540), (205, 470), -.03), ('c', 'Lungo', 't', (835, 1330), (560, 1010), (512, 612), -.13), ('d', 'Corto', 'c', (535, 1010), (350, 960), (190, 840), .02), ('e', 'Medio', 't', (830, 700), (850, 480), (735, 245), -.21),
       ('f', 'Medio', 't', (835, 690), (905, 420), (895, 140), .20), ('g', 'Lungo', 't', (840, 1080), (1060, 800), (1115, 390), -.10), ('h', 'Corto', 'g', (1085, 600), (1190, 430), (1185, 235), .15), ('i', 'Corto', 'g', (1085, 740), (1270, 690), (1450, 560), .02), ('j', 'Lungo', 't', (845, 1470), (1120, 1130), (1300, 790), .03), ('k', 'Corto', 'j', (1130, 1120), (1320, 1170), (1490, 1110), -.05), ('l', 'Corto', 't', (825, 1040), (690, 930), (610, 800), .27),
       ('m', 'Medio', None, (590, 1770), (350, 1740), (110, 1700), -.10), ('n', 'Medio', None, (985, 1790), (1230, 1760), (1460, 1700), -.16)],
 'B': [('a', 'Lungo', 't', (840, 1250), (1080, 960), (1140, 590), -.14), ('b', 'Medio', 'a', (1085, 850), (1260, 760), (1420, 560), .08), ('c', 'Lungo', 't', (830, 930), (600, 660), (560, 290), .10), ('d', 'Corto', 'c', (640, 640), (480, 650), (330, 560), -.08), ('e', 'Medio', 't', (835, 690), (880, 460), (960, 190), -.06), ('f', 'Medio', 't', (835, 1450), (620, 1260), (480, 1010), -.10), ('g', 'Corto', 'f', (600, 1200), (450, 1260), (300, 1200), .06), ('h', 'Corto', 't', (835, 900), (990, 820), (1040, 680), .26), ('i', 'Corto', 'c', (570, 420), (690, 330), (740, 160), -.05), ('j', 'Medio', None, (1050, 1790), (1300, 1760), (1530, 1720), .20)],
 'C': [('a', 'Lungo', 't', (840, 1000), (1090, 760), (1190, 380), .08), ('b', 'Lungo', 't', (830, 1180), (590, 900), (500, 520), -.10), ('c', 'Medio', 't', (835, 690), (770, 480), (690, 190), .10), ('d', 'Corto', 't', (840, 780), (960, 640), (1000, 470), -.16), ('e', 'Corto', 'a', (1110, 700), (1280, 720), (1450, 640), -.06), ('f', 'Corto', 'b', (560, 850), (400, 880), (250, 790), .06), ('g', 'Medio', 't', (840, 1440), (1070, 1290), (1230, 1060), -.12), ('h', 'Corto', 'g', (1080, 1240), (1220, 1290), (1370, 1250), .10), ('i', 'Corto', 'b', (510, 650), (610, 520), (640, 350), -.12), ('j', 'Medio', 't', (835, 1100), (850, 900), (830, 720), -.30)]}
FERITE = {'A': [((838, 1235), (.35, -1, .10))], 'B': [((845, 1130), (-.5, -1, .1))], 'C': []}      # dove prima c'era un braccio che ora e' a terra
qui = lambda p, y=0: V(((p[0] - 845) * F, y, (1810 - p[1]) * F)); ASSE = {t: FC.asse(t) for t in FC.TIPI}
def mondo(tp, W): C, R, _ = ASSE[tp]; return [W @ V(c) for c in C], [float(r) * W.to_scale().x for r in R]
def monta(P):
    M = {'t': ('Tronco', Matrix(), None)}
    for n, tp, padre, a, me, b, fuori in P:
        C = ASSE[tp][0]; pt = V(FC.punto(tp, 0, 1)); cl = pt.length; ez = pt.normalized(); ex = V((-ez.z, 0, ez.x)).normalized(); fer = None
        if padre:
            ax, rr = mondo(*M[padre][:2]); y0 = 0; i = min(range(1, len(ax) - 5), key=lambda i: ((ax[i] - qui(a, ax[i].y)).length)); q = ax[i]; tg = (ax[i + 1] - ax[i - 1]).normalized(); punta = qui(b, q.y + fuori); meta = qui(me, q.y + fuori * .5); v = meta - q; pe = v - tg * v.dot(tg); pe = pe.normalized() if pe.length > .01 else V((0, -1, 0)); ang = (punta - q).normalized().cross(tg).length; st = q + pe * rr[i] * .66 * min(1, ang * 1.15) ** 1.5; fer = (q + pe * rr[i] * 1.10, pe)      # chi continua il tronco parte dal suo centro
        else: st = qui(a, fuori - .17); st.z = .060; punta = qui(b, fuori + .08); punta.z = .058; meta = (st + punta) / 2 + V((0, -.03, 0))
        d = punta - st; s = max(.80, min(1.18, d.length / cl)); d.normalize(); w = meta - (st + punta) / 2; w -= d * w.dot(d); w = w.normalized() if w.length > .004 else (V((0, 0, -1)) - d * -d.z).normalized()
        L = Matrix((ex, ez.cross(ex), ez)).transposed(); G = Matrix((w, d.cross(w), d)).transposed(); M[n] = (tp, Matrix.Translation(st) @ (G @ L.transposed()).to_4x4() @ Matrix.Scale(s, 4), padre, fer)
    return M
IN = 12      # incroci fra bracci: non si guarda il primo terzo, dove escono vicini dal tronco
def coperti(M, SP):
    ax = {n: (np.array(mondo(*x[:2])[0]), np.array(mondo(*x[:2])[1])) for n, x in M.items()}; out = {}
    for n, x in M.items():
        W = x[1]; out[n] = []
        for i, c in enumerate(SP[x[0]]):
            b = W @ V(c['base']); e = b + (W.to_3x3() @ V(c['dir'])).normalized() * c['lunga'] * .55
            if any((np.linalg.norm(A - np.array(p), axis=1) - R).min() < g for k, (A, R) in ax.items() if k != n for p, g in ((b, .005), (e, -.004))): out[n].append(i)
    urti = [(a, b, round(float((np.linalg.norm(ax[a][0][IN:, None] - ax[b][0][None, IN:], axis=-1) - ax[a][1][IN:, None] - ax[b][1][None, IN:]).min()) * 100, 1)) for a in M for b in M if a < b and M[a][2] != b and M[b][2] != a]; return out, [u for u in urti if u[2] < 0]
def tutto():
    k = B['cassetto']('Cactus_cholla'); mc = B['materiale']('M_CactusCholla', 'T_CactusCholla_BC.png', 'T_CactusCholla_N.png', 'T_CactusCholla_ORM.png'); ms = spine_calde(); mod = B['cassetto']('Modelli', k)
    tipi = [ciuffo('SM_Ciuffo_' + n, i + 1, ms, mod) for i, n in enumerate('ABC')]; O = {t: pezzo(t, mc, mod) for t in FC.TIPI}; fe = ferita(mc, mod); SP = {t: ciuffi_di(t) for t in FC.TIPI}; dati = dict(unita='metri; ogni pezzo nel suo spazio; quaternione wxyz', ciuffi=SP, piante={}); es = {}
    for i, (nome, P) in enumerate(PIANTE.items()):
        M = monta(P); cop, urti = coperti(M, SP); cl = B['cassetto']('Pianta_' + nome, k); sp = B['cassetto']('Ciuffi_' + nome, cl); [bpy.data.objects.remove(o) for c in (cl, sp) for o in list(c.objects)]; S = Matrix.Translation((2.0 * i, 0, 0)); L = []
        for n, x in M.items():
            tp, W = x[:2]; o = bpy.data.objects.new(f'{nome}_{n}', O[tp].data); cl.objects.link(o); o.matrix_world = S @ W; c, q, s = W.decompose()
            for j, y in enumerate(SP[tp]):
                if j in cop[n]: continue
                e = bpy.data.objects.new('Ciuffo', tipi[y['tipo']].data); sp.objects.link(e); e.rotation_mode = 'QUATERNION'; e.location = S @ W @ V(y['base']); e.rotation_quaternion = (W.to_3x3() @ V(y['dir'])).normalized().to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), y['giro']); g = y['lunga'] / .1; e.scale = (g, g, g)
            r = dict(nome=n, tipo=tp, padre=x[2], posizione=[round(v, 5) for v in c], quaternione=[round(v, 6) for v in q], scala=round(s.x, 4), coperti=cop[n])
            if len(x) > 3 and x[3]: r['ferita'] = dict(posizione=[round(v, 5) for v in x[3][0]], verso=[round(v, 5) for v in x[3][1]])
            L.append(r)
        ax, rr = mondo('Tronco', Matrix())
        for a, v in FERITE[nome]: j = min(range(len(ax)), key=lambda j: abs(ax[j].z - qui(a).z)); v = V(v).normalized(); o = bpy.data.objects.new(f'{nome}_ferita', fe.data); cl.objects.link(o); o.matrix_world = S @ Matrix.Translation(ax[j] + v * rr[j] * 1.10) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4(); [bpy.data.objects.remove(e) for e in list(sp.objects) if (e.location - o.matrix_world.translation).length < .040]
        dati['piante'][nome] = L; u = len(sp.objects); es[nome] = dict(bracci=len(M) - 1, ciuffi=u, spine=4 * u, scale=[r['scala'] for r in L], urti_cm=urti)
    json.dump(dati, open(QUI + '/posizioni_cholla.json', 'w'), indent=0); B['set_'](); mod.hide_viewport = True
    for o in mod.objects: o.hide_render = True
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); return dict(piante=es, triangoli={o.name: tri(o) for o in mod.objects}, ciuffi={t: len(s) for t, s in SP.items()})
def foto(quali=('disegno', 'vicino', 'dietro', 'B', 'C', 'terra')):
    sc = bpy.context.scene; out = []; alto = 1950 * F
    for n, p, mira, lente, ris in (('disegno', None, None, 0, (1080, 1300)), ('vicino', (.18, -1.05, 1.05), (.10, 0, .86), 38, (1100, 1000)), ('dietro', (1.6, 2.6, 1.1), (0, 0, .62), 50, (1000, 1100)), ('B', (2.15, -3.2, .85), (2.02, 0, .62), 50, (1000, 1100)), ('C', (4.1, -3.2, .85), (4.0, 0, .62), 50, (1000, 1100)), ('terra', (.10, -.95, .48), (.24, -.2, .08), 42, (1100, 800))):
        if n not in quali: continue
        cd = bpy.data.cameras.get('Cholla_' + n) or bpy.data.cameras.new('Cholla_' + n); o = bpy.data.objects.get('Cholla_' + n) or bpy.data.objects.new('Cholla_' + n, cd); o.name in sc.collection.objects or sc.collection.objects.link(o); cd.clip_start = .01
        if p: o.location = p; o.rotation_euler = (V(mira) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lente
        else: o.location = ((810 - 845) * F, -5, .33); o.rotation_euler = (pi / 2, 0, 0); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 24 * 5 / alto; cd.shift_y = ((1810 - 975) * F - .33) / alto
        sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = ris; sc.render.filepath = f'{QUI}/render/cholla_v001_{n}.png'; bpy.ops.render.render(write_still=True); out.append(n)
    return out
PEZZI = ['SM_Cholla_' + t for t in (*FC.TIPI, 'Ferita')] + ['SM_Ciuffo_' + n for n in 'ABC']
def esporta():
    """Centimetri, come crea_fico.py: otto fbx, le tre texture e posizioni_cholla.json accanto ai modelli. I ciuffi usano T_Spina_BC, gia' pubblicata, moltiplicata per (1, .86, .60). La scena non cambia."""
    import shutil
    MOD, TEX = GIOCO + '/02_modelli/props/cactus', GIOCO + '/03_texture/asset/cactus'; sc = bpy.context.scene; k = bpy.data.collections.new('Uscita'); sc.collection.children.link(k); u = sc.unit_settings.scale_length; sc.unit_settings.scale_length = .01; m = bpy.data.materials.get('Corpo') or bpy.data.materials.new('Corpo'); out = {}
    try:
        for n in PEZZI:
            v = bpy.data.objects[n]; o = v.copy(); o.data = v.data.copy(); o.matrix_world = Matrix(); k.objects.link(o); v.name = n + '_'; o.name = n; o.data.transform(Matrix.Scale(100, 4)); o.data.materials[0] = m; o.hide_render = False
            for x in sc.objects: x.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=f'{MOD}/{n}.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', use_tspace=False, bake_anim=False); out[n] = [round(x, 1) for x in o.dimensions]; d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); v.name = n
    finally: bpy.data.collections.remove(k); sc.unit_settings.scale_length = u
    for n in ('BC', 'N', 'ORM'): shutil.copyfile(f'{QUI}/texture/T_CactusCholla_{n}.png', f'{TEX}/T_CactusCholla_{n}.png')
    shutil.copyfile(QUI + '/posizioni_cholla.json', MOD + '/posizioni_cholla.json'); return out
