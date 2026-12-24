"""La mano che raccoglie le spine: sei clip separate e un'anteprima sul cactus a botte.
Nel Blender aperto, con mano_v010.blend:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"]()
CLIP (azioni sullo scheletro "Ossa", 30 fotogrammi al secondo). La posizione sulla spina la decide il gioco; la clip muove dita e polso attorno al punto della pinza.
  Mano_Attesa    2,0 s  ciclo: respira, dita socchiuse
  Mano_Prendi    0,4 s  apre, avvolge la spina, chiude
  Mano_Tira      1,0 s  NON va a tempo: il gioco la scorre con il cerchio (0 = appena presa, 1 = pieno); le altre dita si serrano, in fondo trema
  Mano_Strappa   0,5 s  la spina esce: colpo di polso, le tre dita si aprono, si assesta con la spina in mano
  Mano_Getta     0,6 s  carica, schiocca pollice e indice, torna in attesa
  Mano_Puntura   0,9 s  troppo tardi: dita spalancate, scatto indietro, tremito, torna in attesa
STATO = quanto ogni dito e' nella pinza del concept (0 = aperta, 1 = pinza), gradi di chiusura in piu', giro del polso attorno alla pinza (gradi), spostamento (cm).
Assi della mano: X verso il moncone, Y lontano da chi guarda, Z in alto."""
import bpy, os, numpy as np
from math import pi, sin, cos, exp, radians
from mathutils import Vector as V, Matrix, Quaternion, Euler
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); FPS = 30; DITA = ('index', 'thumb', 'middle', 'ring', 'pinky')
_m = {'__file__': QUI + '/crea_mano.py', '__name__': 'mano'}; exec(open(QUI + '/crea_mano.py', encoding='utf-8').read(), _m); mondo = _m['mondo']
PINZA = (mondo((102, 415, 120)) + mondo((122, 483, 120))) / 2; SCALA = 1.2
#            indice pollice medio anulare mignolo | chiusura in piu'      | polso x y z    | spostamento
S = lambda *a: np.array(a, float)
ATTESA   = S(.62, .60, .80, .77, .72,  0, 0, 0, 0, 0,        0, 0, 0,       0, 0, 0)
APERTA   = S(.34, .22, .66, .58, .50,  0, 0, 0, 0, 0,        2, -5, 0,      0, 0, 0)
PRESA    = S(1, 1, 1, 1, 1,            0, 0, 0, 0, 0,        0, 0, 0,       0, 0, 0)
TESA     = S(1.03, 1.02, 1.05, 1.07, 1.10,  3, 0, 15, 20, 25,  -4, 11, 5,   0, 0, 0)
COLPO    = S(1.02, 1.02, .62, .50, .38,  0, 0, -4, -6, -8,   -6, 20, 22,     0, 0, 0)
IN_MANO  = S(1, 1, .92, .88, .82,      0, 0, 3, 4, 5,        3, 4, 34,       0, 0, 0)
CARICA   = S(1.02, 1.02, 1, 1, 1,      8, 4, 10, 12, 14,     4, 14, 40,     .4, 0, .3)
SCHIOCCO = S(.02, .02, .42, .36, .30,  0, 0, 0, 0, 0,        -4, -15, 16,   -.8, -.3, .4)
SPALANCA = S(-.10, -.12, .12, .04, -.06,  -8, 0, -10, -10, -10,  9, -20, -10,  2.2, -2.6, -.8)
TORCI = (0, 0, 0)      # dal 2026-12-24 il pollice nasce gia' girato nella scultura (TORSIONE in crea_mano.py): qui niente torsioni
RITARDO = np.array([0, .01, .035, .06, .085])       # le dita arrivano una dopo l'altra
CLIP = {     # nome: (durata, chiavi)
    'Mano_Attesa':  (2.0, [(0, ATTESA), (2, ATTESA)]),
    'Mano_Prendi':  (.4, [(0, ATTESA), (.17, APERTA), (.36, PRESA), (.4, PRESA)]),
    'Mano_Tira':    (1.0, [(0, PRESA), (.25, PRESA * .65 + TESA * .35), (1, TESA)]),
    'Mano_Strappa': (.5, [(0, TESA), (.09, COLPO), (.27, IN_MANO * 1.25 - COLPO * .25), (.42, IN_MANO), (.5, IN_MANO)]),
    'Mano_Getta':   (.6, [(0, IN_MANO), (.16, CARICA), (.24, SCHIOCCO), (.36, SCHIOCCO * .8 + ATTESA * .2), (.52, ATTESA), (.6, ATTESA)]),
    'Mano_Puntura': (.9, [(0, TESA), (.07, SPALANCA), (.34, SPALANCA * .85 + ATTESA * .15), (.74, ATTESA), (.9, ATTESA)])}
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
def chiavi(t, ks):
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return x + (y - x) * sm((t - a) / (b - a))
    return ks[-1][1]
def stato(nome, t):
    """Lo stato della clip al tempo t, con dita in ritardo e movimenti piccoli."""
    dur, ks = CLIP[nome]; s = np.array(chiavi(t, ks), float); fine = sm((dur - t) / .10)
    if nome not in ('Mano_Attesa', 'Mano_Tira'):
        for i in range(5): r = chiavi(t - RITARDO[i] * fine, ks); s[i], s[5 + i] = r[i], r[5 + i]
    if nome == 'Mano_Attesa':
        a = 2 * pi * t / dur; s[:5] += [.035 * sin(a - .5 * i) for i in range(5)] - np.array([.035 * sin(-.5 * i) for i in range(5)]); s[10:13] += [.8 * sin(a), 1.3 * sin(a), 0]; s[15] += .25 * sin(a)
    if nome == 'Mano_Tira': k = sm((t - .35) / .65) ; s[10:13] += np.array([sin(t * 83), .9 * sin(t * 71 + 1), .7 * sin(t * 97)]) * .75 * k; s[7:10] += 1.6 * k * sin(t * 77)
    if nome == 'Mano_Puntura': k = exp(-6 * t) * sm(t / .05) * sm((.8 - t) / .2); s[10:13] += np.array([7 * sin(t * 48), 5 * sin(t * 41 + 1), 9 * sin(t * 53)]) * k; s[13:16] += np.array([.5 * sin(t * 50), 0, .5 * sin(t * 44)]) * k
    return s

O = bpy.data.objects
def prepara():
    """Le due pose di partenza vengono da crea_mano.py: aperta (riposo) e pinza del concept."""
    global RIP
    os_ = O['Ossa']; _m['posa']('pinza'); RIP = {}
    for b in os_.pose.bones: b.rotation_mode = 'QUATERNION'; l, q, _ = b.matrix_basis.decompose(); ax, an = q.to_axis_angle(); an = an - 2 * pi if an > pi else an; RIP[b.name] = (l.copy(), ax.copy(), an)
def giro(s): return Matrix.Translation(PINZA + V(s[13:16]) * .01) @ Euler([radians(x) for x in s[10:13]]).to_matrix().to_4x4() @ Matrix.Translation(-PINZA)
def posa(s):
    """stato -> {osso: (posizione, rotazione)} rispetto al riposo"""
    out = {}
    for i, d in enumerate(DITA):
        for k in (1, 2, 3):
            n = f'{d}_0{k}_r'; l, ax, an = RIP[n]; q = Quaternion(ax, an * s[i]) @ Quaternion((1, 0, 0), radians(-s[5 + i] * (.6, 1, .7)[k - 1])); q = q @ Quaternion((0, 1, 0), radians(TORCI[k - 1])) if d == 'thumb' else q; out[n] = (l * s[i], q)
    r = O['Ossa'].data.bones['hand_r'].matrix_local; m = r.inverted() @ giro(s) @ r; out['hand_r'] = (m.translation.copy(), m.to_quaternion()); return out
def scrivi(s, f):
    for n, (l, q) in posa(s).items():
        b = O['Ossa'].pose.bones[n]
        if b.get('ult') is not None and Quaternion(b['ult']).dot(q) < 0: q = -q
        b['ult'] = list(q); b.location, b.rotation_quaternion = l, q; b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_quaternion', frame=f)
def nuova(nome):
    a = bpy.data.actions.get(nome)
    if a: bpy.data.actions.remove(a)
    os_ = O['Ossa']; os_.animation_data_create(); a = bpy.data.actions.new(nome); a.use_fake_user = True; os_.animation_data.action = a
    for b in os_.pose.bones: b.pop('ult', None)
    return a
def clip():
    for n, (dur, _) in CLIP.items():
        a = nuova(n); N = round(dur * FPS)
        for f in range(N + 1): scrivi(stato(n, f / FPS), f + 1)
        a.use_frame_range = True; a.frame_start, a.frame_end = 1, N + 1; a.use_cyclic = n == 'Mano_Attesa'

def leggera():
    """Copia da circa 45 mila triangoli per lavorare e far scorrere l'animazione: la scultura resta intatta e nascosta."""
    for n, k in (('Mano', .042), ('Unghie', .10)):
        if O.get(n + '_leggera'): continue
        o = O[n]; c = o.copy(); c.data = o.data.copy(); c.name = c.data.name = n + '_leggera'; o.users_collection[0].objects.link(c); c.modifiers.clear(); d = c.modifiers.new('d', 'DECIMATE'); d.ratio = k
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); c.modifiers.clear(); c.data = me; me.name = n + '_leggera'
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); c.modifiers.new('Ossa', 'ARMATURE').object = O['Ossa']; o.hide_set(True); o.hide_render = True
    return {n: len(O[n].data.polygons) for n in ('Mano_leggera', 'Unghie_leggera')}

# ---------- anteprima: tre spine, le prime due bene, la terza troppo tardi
FI = radians(-72); F = Matrix.Rotation(FI, 3, 'Z'); GRIP = .052
def scegli():
    """Tre spine vicine sulla stessa zona, rivolte verso la mano come nel gioco."""
    L = [o for o in bpy.data.collections['Spine'].objects]; D = lambda o: o.rotation_quaternion @ V((0, 0, 1)); v = F @ V((cos(radians(-38)), sin(radians(-38)), .12)); v.normalize()
    c = sorted((o for o in L if .54 < o.location.z < .74), key=lambda o: -D(o).normalized().dot(v))[:9]; c.sort(key=lambda o: -o.location.z); a = c[0]; b = min(c[1:], key=lambda o: abs((o.location - a.location).length - .06)); d = min((o for o in c if o not in (a, b)), key=lambda o: abs((o.location - b.location).length - .06)); return [a, b, d]
INIZI = (.5, 3.0, 5.3); TIRO = (1.0, .75, 1.25); FINE = 8.6
def fasi(i): t0 = INIZI[i]; a = t0 + .45; b = a + .4; c = b + TIRO[i]; return t0, a, b, c          # parte, prende, tira, strappa
def in_che_clip(t):
    for i in range(3):
        t0, a, b, c = fasi(i)
        if a <= t < b: return 'Mano_Prendi', t - a
        if b <= t < c: return 'Mano_Tira', (t - b) / TIRO[i]
        if i < 2 and c <= t < c + .5: return 'Mano_Strappa', t - c
        if i < 2 and c + .5 <= t < c + 1.1: return 'Mano_Getta', t - c - .5
        if i == 2 and c <= t < c + .9: return 'Mano_Puntura', t - c
    return 'Mano_Attesa', None
def anteprima():
    sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, round(FINE * FPS); SP = scegli(); DI = [(o.rotation_quaternion @ V((0, 0, 1))).normalized() for o in SP]; BA = [o.location.copy() for o in SP]; R0 = [o.matrix_world.copy() for o in SP]
    M = O.get('MANO') or O.new('MANO', None); M.name in sc.collection.objects or sc.collection.objects.link(M); M.rotation_mode = 'QUATERNION'; O['Ossa'].parent = M
    ferri = [n for n in ('Manetta', 'Cerniera', 'Occhiello')]; bm = O['Ossa'].data.bones['hand_r']
    for n in ferri: x = O[n]; x.parent = O['Ossa']; x.parent_type = 'BONE'; x.parent_bone = 'hand_r'; x.matrix_parent_inverse = (bm.matrix_local @ Matrix.Translation((0, bm.length, 0))).inverted()
    perni = []      # la catena pende da sola: un perno per maglia (in Unreal lo fara' la fisica)
    for n in ('Maglia_1', 'Maglia_2', 'Maglia_3'):
        x = O[n]; bb = [V(c) for c in x.bound_box]; c = sum(bb, V()) / 8; c.z = max(q.z for q in bb) - .006; e = O.get('P' + n) or O.new('P' + n, None); e.name in sc.collection.objects or sc.collection.objects.link(e); e.empty_display_size = .01; e.rotation_mode = 'QUATERNION'
        if perni: e.parent = perni[-1][0]; e.location = c - perni[-1][1]
        else: e.scale = (SCALA,) * 3
        x.parent = e; x.matrix_parent_inverse = Matrix(); x.location = -c; perni.append((e, c))
    # la buccia si tende attorno a ogni spina tirata
    co = O['SM_CactusBotte']; co.shape_key_clear(); co.shape_key_add(name='Base'); P = np.empty(len(co.data.vertices) * 3, 'f4'); co.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); SK = []
    for i in range(3): k = co.shape_key_add(name=f'Tira_{i}'); k.data.foreach_set('co', (P + np.exp(-(np.linalg.norm(P - np.array(BA[i]), axis=1) / .017) ** 2)[:, None] * .011 * np.array(DI[i])).astype('f4').ravel()); SK.append(k)
    nuova('Anteprima_raccolta'); lontano = lambda i: F @ V((.030, -.026, .004)); riposo = BA[1] + F @ V((.17, -.12, -.09)); ang, vel = [0, 0, 0], [0, 0, 0]; px = vx = None; lascio = {}
    def tesa(i, t): t0, a, b, c = fasi(i); return sm((t - b) / TIRO[i]) ** 1.3 * (1 + .10 * sin(t * 80) * sm((t - b) / TIRO[i])) if b <= t < c else 0
    def dove(t):
        p = riposo + F @ V((0, 0, .003 * sin(t * 3)))
        for i in range(3):
            t0, a, b, c = fasi(i); g = BA[i] + DI[i] * GRIP
            if t >= t0: p = p.lerp(g + lontano(i), sm((t - t0) / .45))
            if t >= a + .12: p = p.lerp(g, sm((t - a - .12) / .22))
            if b <= t < c: p = g + DI[i] * .013 * tesa(i, t)
            if t >= c:
                u = t - c; via = g + DI[i] * .013
                if i < 2: fuori = g + DI[i] * .100 + F @ V((.010, -.015, -.012)); p = via.lerp(fuori, 1 - exp(-26 * u) * cos(15 * u)) + F @ V((.03, -.005, -.025)) * sm((u - .30) / .6)
                else: p = via.lerp(g + F @ V((.10, -.09, .05)), 1 - exp(-20 * u)).lerp(riposo, sm((u - .55) / .8))
        return p
    for f in range(1, sc.frame_end + 1):
        t = (f - 1) / FPS; n, u = in_che_clip(t); s = stato(n, u if u is not None else (t % 2)); scrivi(s, f)
        W = Matrix.Translation(dove(t)) @ F.to_4x4() @ Matrix.Scale(SCALA, 4) @ Matrix.Translation(-PINZA); M.matrix_world = W; [M.keyframe_insert(c, frame=f) for c in ('location', 'rotation_quaternion', 'scale')]
        X = W @ giro(s)
        for i, o in enumerate(SP):
            t0, a, b, c = fasi(i); o.rotation_mode = 'QUATERNION'; SK[i].value = max(0, tesa(i, t) if t < c else .8 * exp(-13 * (t - c)) * cos(44 * (t - c))); SK[i].slider_min = -1; SK[i].keyframe_insert('value', frame=f)
            if t < b: m = R0[i]
            elif t < c: m = Matrix.Translation(DI[i] * .013 * tesa(i, t)) @ R0[i]
            elif i < 2 and t < c + .72: m = X @ lascio.setdefault(i, ((Matrix.Translation(BA[i] + DI[i] * (GRIP + .013)) @ F.to_4x4() @ Matrix.Scale(SCALA, 4) @ Matrix.Translation(-PINZA) @ giro(TESA)).inverted() @ Matrix.Translation(DI[i] * .013) @ R0[i]))
            elif i < 2:
                if (i, 'v') not in lascio: lascio[i, 'v'] = (t, X @ lascio[i])
                t1, m1 = lascio[i, 'v']; d = t - t1; ce = m1 @ V((0, 0, .05)); m = Matrix.Translation(ce + F @ V((.75, -.35, .95)) * d + V((0, 0, -4.9 * d * d))) @ Quaternion(F @ V((.3, 1, .2)), 17 * d).to_matrix().to_4x4() @ Matrix.Translation(-ce) @ m1
            else: q = Quaternion(F @ V((0, 1, 0)), radians(16) * exp(-7 * (t - c)) * cos(46 * (t - c))); m = Matrix.Translation(BA[i]) @ q.to_matrix().to_4x4() @ Matrix.Translation(-BA[i]) @ R0[i]
            o.matrix_world = m; [o.keyframe_insert(c_, frame=f) for c_ in ('location', 'rotation_quaternion')]
        p = X @ perni[0][1]; x = (F.transposed() @ p).x; v = 0 if px is None else (x - px) * FPS; ac = 0 if vx is None else (v - vx) * FPS; px, vx = x, v; perni[0][0].location = p; perni[0][0].keyframe_insert('location', frame=f)
        for i, (e, _) in enumerate(perni):
            for _s in range(4): vel[i] += (-(60 + 25 * i) * ang[i] - 3.4 * vel[i] - np.clip(ac, -22, 22) * (1.3 + .5 * i)) / FPS / 4; ang[i] += vel[i] / FPS / 4
            q = Euler((0, float(np.clip(-ang[i], -.6, .6)), 0)).to_quaternion(); e.rotation_quaternion = (F.to_quaternion() @ q) if i == 0 else q; e.keyframe_insert('rotation_quaternion', frame=f)
    # camera all'altezza degli occhi di chi gioca, piegato sul cactus
    cd = bpy.data.cameras.get('Cam_raccolta') or bpy.data.cameras.new('Cam_raccolta'); cam = O.get('Cam_raccolta') or O.new('Cam_raccolta', cd); cam.name in sc.collection.objects or sc.collection.objects.link(cam); C = (BA[0] + BA[1] + BA[2]) / 3; pos = C + F @ V((.12, -.80, .15)); cam.location = pos; cam.rotation_euler = ((C + F @ V((.080, 0, .012))) - pos).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 42; cd.clip_start = .01; sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; return dict(spine=[o.name for o in SP], z=[round(o.location.z, 3) for o in SP])
def tutto():
    for n in ('Riferimento', 'Sole', 'Rimbalzo'):
        if O.get(n): bpy.data.objects.remove(O[n])
    c = QUI + '/../cactus/cactus_botte_v001.blend'
    if 'Cactus_botte' not in bpy.data.collections:
        with bpy.data.libraries.load(c) as (da, a): a.collections = ['Cactus_botte', 'Set']; a.worlds = ['Cielo_set']
        for k in a.collections: bpy.context.scene.collection.children.link(k)
        bpy.context.scene.world = a.worlds[0]
    s = O['Sole_set']; s.rotation_quaternion = (F @ V((.55, -.50, .72))).to_track_quat('Z', 'Y'); r = leggera(); prepara(); clip(); r.update(anteprima()); r['clip'] = [a.name for a in bpy.data.actions]; return r
