"""La mano che tiene la cannuccia di carta: due clip in piu', nate dalla pinza delle spine (anima_raccolta.py).
Nel Blender aperto, con mano_raccolta_v003.blend:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["trova"]() poi ns["clip"]()
`cerca()` e' la prima ricerca, superata da `trova()`.
Poi con mano_unreal_v003.blend:  ns["esporta"]()   (scrive 05_animazioni/clip/mano/A_Mano_Regge.fbx e A_Mano_Infila.fbx)
Misure in metri del modello: nel gioco la mano e' 1,2 volte piu' grande e la cannuccia no, quindi qui la cannuccia e' divisa per 1,2."""
import bpy, os, json, numpy as np
from math import *
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
A = {'__file__': QUI + '/anima_raccolta.py', '__name__': 'anima'}; exec(open(QUI + '/anima_raccolta.py', encoding='utf-8').read(), A)
O = bpy.data.objects; S, PINZA = A['S'], A['PINZA']; PZ = np.array(PINZA); RAGGIO = 7.0 / 1.2      # millimetri

def metti(s):
    for n, (l, q) in A['posa'](s).items(): b = O['Ossa'].pose.bones[n]; b.rotation_mode = 'QUATERNION'; b.location, b.rotation_quaternion = l, q
    bpy.context.view_layer.update()
def pelle():
    dg = bpy.context.evaluated_depsgraph_get(); P = []; G = []
    for n in ('Mano_leggera', 'Unghie_leggera'):
        o = O[n]; e = o.evaluated_get(dg); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', a); M = np.array(e.matrix_world); P.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
        nm = [g.name.split('_')[0] for g in o.vertex_groups]; G.append(np.array([nm[max(v.groups, key=lambda x: x.weight).group] if v.groups else 'hand' for v in o.data.vertices]))
    return np.concatenate(P), np.concatenate(G)
def verso(az, el): az, el = radians(az), radians(el); return np.array((cos(el) * cos(az), cos(el) * sin(az), sin(el)))
def lati(d): u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u); return u, np.cross(u, d)
def distanze(P, G, fuori, d, a=-.15, b=.09):
    """Millimetri fra l'asse della cannuccia e ogni dito"""
    r = P - (PZ + fuori); s = r @ d; D = np.linalg.norm(r - np.outer(s, d), axis=1); D[(s < a) | (s > b)] = 9
    return {g: float(D[G == g].min() * 1000) for g in ('index', 'thumb', 'middle', 'ring', 'pinky', 'hand')}
def cerca(I=(.5, .6, .7, .8), T=(.4, .55, .7, .85), AZ=(115, 125, 135, 145), EL=(-25, -15, -5, 5), altre=(.75, .8, .85), passo=.006):
    A['prepara'](); O['Ossa'].animation_data_clear(); _, G = pelle(); res = []
    for ki in I:
        for kt in T:
            metti(S(ki, kt, *altre, *[0] * 11)); P, _ = pelle(); near = np.linalg.norm(P - PZ, axis=1) < .17; P = P[near]; g = G[near]
            for az in AZ:
                for el in EL:
                    d = verso(az, el); u, w = lati(d)
                    for i in range(-2, 3):
                        for j in range(-2, 4):
                            q = distanze(P, g, u * i * passo + w * j * passo, d); e = abs(q['index'] - RAGGIO + .3) + abs(q['thumb'] - RAGGIO + .3) + sum(max(0, RAGGIO + .3 - q[k]) * 3 for k in ('middle', 'ring', 'pinky', 'hand'))
                            res.append((round(e, 2), ki, kt, az, el, round(i * passo, 4), round(j * passo, 4), {k: round(v, 1) for k, v in q.items()}))
    res.sort(key=lambda r: r[0]); return [list(r) for r in res[:12]]

# ---------- la presa scelta con trova(1900, 5), 2026-12-28: pollice, indice e medio premono la carta di 0,7 mm; anulare e mignolo raccolti (chiesto dall'utente: la prima versione somigliava alla posa delle spine e l'indice non toccava)
AZ, EL, SU, GIU = 121.71, 11.78, .0181, .0181; PRESO = 13.5      # PRESO: a quanti centimetri dal capo che entra nel cactus la stringono le dita
#          indice pollice medio anulare mignolo | chiusura in piu' | polso x y z | spostamento
REGGE  = S(.6356, .9362, 1.2931, 1.05, 1.08,  13.97, 15.28, 30.26, 48, 62,   0, 0, 0,    0, 0, 0)
SPINGE = S(.6356, .9362, 1.2931, 1.08, 1.12,  13.97, 15.28, 30.26, 58, 74,   -.6, .6, 1,   0, 0, 0)
DURATE = {'Mano_Regge': 2.0, 'Mano_Infila': 1.0}
def stato(nome, t):
    if nome == 'Mano_Regge':      # respira: le tre dita che tengono restano ferme
        a = 2 * pi * t / 2; s = REGGE.copy(); s[8:10] += [3 * (sin(a - .5 * i) + sin(.5 * i)) for i in (1, 2)]; return s
    # segue il cerchio: la buccia resiste fino a meta', cede, poi si va in fondo
    k = A['sm'](t / .45) - .45 * A['sm']((t - .45) / .12) + .45 * A['sm']((t - .62) / .38); s = REGGE + (SPINGE - REGGE) * k; tr = A['sm']((t - .15) / .3) * (1 - .8 * A['sm']((t - .45) / .1)) + .8 * A['sm']((t - .8) / .2)
    s[10:13] += np.array([sin(t * 83), .9 * sin(t * 71 + 1), .7 * sin(t * 97)]) * .2 * tr; return s
def dentro_al_palmo():
    """Millimetri massimi di cui le tre dita raccolte entrano nel palmo o nel pollice"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); o = O['Mano_leggera']; e = o.evaluated_get(dg); m = e.to_mesh(); nm = [g.name for g in o.vertex_groups]; gr = [nm[max(v.groups, key=lambda x: x.weight).group] if v.groups else 'hand_r' for v in o.data.vertices]
    co = [e.matrix_world @ v.co for v in m.vertices]; palmo = lambda n: n.startswith(('hand', 'thumb')); t = BVHTree.FromPolygons(co, [list(f.vertices) for f in m.polygons if all(palmo(gr[i]) for i in f.vertices)]); r = {}
    for k in ('middle', 'ring', 'pinky'):
        w = 0
        for i, n in enumerate(gr):
            if n.startswith((k + '_02', k + '_03')):
                h = t.find_nearest(co[i], .02)
                if h[0] is not None and (co[i] - h[0]).dot(h[1]) < 0: w = max(w, (co[i] - h[0]).length * 1000)
        r[k] = round(w, 1)
    e.to_mesh_clear(); return r
def cannuccia():
    """Il modello del gioco fra le dita, per guardare le clip"""
    c = O.get('Cannuccia')
    if not c:
        with bpy.data.libraries.load(QUI + '/../cannuccia/cannuccia_v001_gioco.blend') as (da, a): a.objects = [n for n in da.objects]
        c = [o for o in a.objects if o and o.type == 'MESH'][0]; c.name = 'Cannuccia'; bpy.context.scene.collection.objects.link(c)
    d = verso(AZ, EL); u, w = lati(d); d = V(d); z = -d; x = V((0, -1, .3)); x = (x - z * x.dot(z)).normalized(); R = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    c.parent = None; c.matrix_world = Matrix.Translation(PINZA + V(u * SU + w * GIU) + d * (PRESO * .01 / 1.2)) @ R @ Matrix.Scale(1 / 1.2, 4)
    # per il gioco: spazio della mano di Unreal, centimetri (X avanti, Y destra, Z su)
    f = lambda v, k=1: [round(v.y * k, 4), round(v.x * k, 4), round(v.z * k, 4)]; return dict(verso=f(d), punto=f(V(u * SU + w * GIU), 120), piega=f(x))
def clip():
    r = cannuccia(); D = Dita(); mis = {}
    for n, dur in DURATE.items():
        a = A['nuova'](n); N = round(dur * 30); m = []
        for f in range(N + 1):
            s = stato(n, f / 30); A['scrivi'](s, f + 1); x = (s[0], s[5], s[1], s[6], s[2], s[7], AZ, EL, SU, GIU); m.append(giudica(D, x, True, s)[1])
        a.use_frame_range = True; a.frame_start, a.frame_end = 1, N + 1; a.use_cyclic = n == 'Mano_Regge'; mis[n] = {k: [min(q[k]['mm'] for q in m), max(q[k]['mm'] for q in m)] for k in ('index', 'thumb', 'middle')} | {'resto': min(q['resto'] for q in m)}
    r['polpastrelli dalla carta, mm'] = mis; return r
def esporta():
    """In mano_unreal_v003.blend (centimetri): prende le due azioni da mano_raccolta_v004 e scrive gli FBX come prepara_unreal.py"""
    P = {'__file__': QUI + '/prepara_unreal.py', '__name__': 'pu'}; exec(open(QUI + '/prepara_unreal.py', encoding='utf-8').read(), P); sc = bpy.context.scene; os_ = O['Ossa']; os_.animation_data_create(); out = {}
    with bpy.data.libraries.load(QUI + '/mano_raccolta_v004.blend') as (da, a): a.actions = list(DURATE)
    for n, dur in DURATE.items():
        a = [x for x in bpy.data.actions if x.name.startswith(n)][-1]
        for la in a.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path.endswith('location'):
                            for k in fc.keyframe_points: k.co.y *= 100; k.handle_left.y *= 100; k.handle_right.y *= 100
        os_.animation_data.action = a; os_.animation_data.action_slot = a.slots[0]; sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, round(dur * 30) + 1; sc.frame_set(1); P['solo'](os_); f = f"{P['ANI']}/A_{n}.fbx"
        bpy.ops.export_scene.fbx(filepath=f, object_types={'ARMATURE'}, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0, use_selection=True, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', use_tspace=False, primary_bone_axis='Y', secondary_bone_axis='X'); out[n] = os.path.getsize(f)
    return out

# ---------- le dita che toccano davvero (2026-12-28): si misurano i polpastrelli, falange per falange. La prima ricerca guardava tutto il dito e l'indice "toccava" con la base
class Dita:
    """La pelle delle dita mossa con numpy: migliaia di prese al minuto invece di quindici al secondo"""
    def __init__(s):
        A['prepara'](); os_ = O['Ossa']; b = os_.data.bones; s.nomi = ['hand_r'] + [f'{d}_0{k}_r' for d in A['DITA'] for k in (1, 2, 3)]; s.rip = {n: np.array(b[n].matrix_local) for n in s.nomi}; s.inv = {n: np.linalg.inv(m) for n, m in s.rip.items()}; s.su = {n: b[n].parent.name if b[n].parent else None for n in s.nomi}
        X = []; W = []; g = []
        for ob in ('Mano_leggera', 'Unghie_leggera'):
            o = O[ob]; nm = [v.name for v in o.vertex_groups]; M = np.array(o.matrix_world)
            for v in o.data.vertices:
                w = {nm[q.group]: q.weight for q in v.groups if nm[q.group] in s.nomi and q.weight > .001}
                if not w: continue
                X.append((*(M[:3, :3] @ np.array(v.co) + M[:3, 3]), 1)); t = sum(w.values()); W.append([w.get(n, 0) / t for n in s.nomi]); g.append(max(w, key=w.get))
        s.X, s.W, s.g = np.array(X), np.array(W), np.array(g); s.gr = {n: s.g == n for n in s.nomi}
        q = np.linalg.norm(s.X[:, :3] - PZ, axis=1) < .2; s.X, s.W, s.g = s.X[q], s.W[q], s.g[q]; s.gr = {n: s.g == n for n in s.nomi}
    def __call__(s, st):
        P = {}; B = A['posa'](st)
        for n in s.nomi:
            m = Matrix.LocRotScale(*B[n], None); p = s.su[n]; P[n] = (P[p] @ s.inv[p] @ s.rip[n] if p in P else s.rip[n]) @ np.array(m)
        return sum((s.X @ (P[n] @ s.inv[n]).T)[:, :3] * s.W[:, [i]] for i, n in enumerate(s.nomi)), P
PARAM = ('k indice', 'chiude indice', 'k pollice', 'chiude pollice', 'k medio', 'chiude medio', 'azimut', 'altezza', 'su', 'giu')
def presa_di(x): s = REGGE.copy(); s[0], s[5], s[1], s[6], s[2], s[7] = x[:6]; return s
def giudica(D, x, tutto=False, s=None):
    P, B = D(presa_di(x) if s is None else s); d = verso(x[6], x[7]); u, w = lati(d); r = P - (PZ + u * x[8] + w * x[9]); t = r @ d; dist = np.linalg.norm(r - np.outer(t, d), axis=1) * 1000; dist[(t < -.13) | (t > .09)] = 99; C = 0; q = {}; ang = {}
    for f in ('index', 'thumb', 'middle'):
        m = D.gr[f + '_03_r']; i = np.argmin(np.where(m, dist, 999)); v = float(dist[i]); a = degrees(atan2(r[i] @ w, r[i] @ u)); n = int((m & (dist < RAGGIO + .3)).sum()); q[f] = dict(mm=round(v - RAGGIO, 2), lungo=round(float(t[i]) * 1000), angolo=round(a), punti=n); ang[f] = a
        C += 3 * abs(v - RAGGIO + .7) - .03 * min(n, 40) + (.25 * max(0, abs(t[i] * 1000) - (8 if f != 'middle' else 24)))
    op = abs((ang['index'] - ang['thumb'] + 180) % 360 - 180); C += .06 * max(0, 135 - op)
    altri = min(float(dist[D.gr[n]].min()) for n in D.nomi if '_03' not in n); C += 4 * max(0, RAGGIO + .3 - altri)
    # il medio sta accanto all'indice, non dentro: distanza fra gli assi delle falangi
    E = lambda n: (B[n][:3, 3], (B[n] @ np.array((0, O['Ossa'].data.bones[n].length, 0, 1)))[:3]); vic = 99
    for a in ('index_02_r', 'index_03_r', 'thumb_03_r', 'thumb_02_r'):
        for b in ('middle_02_r', 'middle_03_r'):
            (p, p2), (o, o2) = E(a), E(b); L = np.linspace(0, 1, 7)[:, None]; vic = min(vic, float(np.linalg.norm((p + (p2 - p) * L)[:, None] - (o + (o2 - o) * L)[None], axis=2).min()) * 1000)
    C += 1.2 * max(0, 23 - vic) + .02 * abs(x[6] - 130) + .02 * abs(x[7] + 14)
    return (C, dict(q, opposte=round(op), resto=round(altri - RAGGIO, 1), fra_dita=round(vic, 1))) if tutto else C
def trova(giri=2600, seme=1, base=(.8, 0, .85, 0, 1.1, 35, 130, -14, .002, .006)):
    D = Dita(); r = np.random.default_rng(seme); amp = np.array((.12, 9, .12, 9, .15, 14, 9, 9, .005, .005)); lo = np.array((.3, -30, .3, -30, .2, -20, 105, -45, -.02, -.02)); hi = np.array((1.3, 60, 1.4, 60, 1.6, 90, 160, 20, .02, .02)); x = np.array(base, float); c = giudica(D, x)
    for g in range(giri):
        y = np.clip(x + r.normal(size=10) * amp * (r.random(10) < .4) * (1 - .93 * g / giri), lo, hi); k = giudica(D, y)
        if k < c: x, c = y, k
    return [round(float(v), 4) for v in x], round(float(c), 2), giudica(D, x, True)[1]
if bpy.app.background and 'mano_unreal' in bpy.data.filepath: print('ESPORTATE', esporta())
