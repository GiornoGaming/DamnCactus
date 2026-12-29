"""La mano che tiene le pinzette: indice (e medio dietro) sopra, pollice sotto, le punte 10 cm piu' avanti delle dita.
Usa le dita di presa_cannuccia.py. Con mano_raccolta_v005.blend:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["cerca"](seme)  poi  ns["clip"]()
Con mano_unreal_v003.blend:  ns["esporta"]()   (05_animazioni/clip/mano/A_Mano_PinzetteRegge.fbx e A_Mano_PinzetteStringe.fbx)
Le pinzette sono in millimetri veri, la mano in metri del modello: nel gioco la mano e' 1,2 volte piu' grande e le pinzette no."""
import bpy, os, json, sys, numpy as np
from math import *
from mathutils import Vector as V, Matrix
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
C = {'__file__': QUI + '/presa_cannuccia.py', '__name__': 'cannuccia'}; exec(open(QUI + '/presa_cannuccia.py', encoding='utf-8').read(), C)
A, S, PZ, PINZA, verso, Dita, REGGE_C, O = (C[k] for k in ('A', 'S', 'PZ', 'PINZA', 'verso', 'Dita', 'REGGE', 'O'))
# stazioni di pinzette/crea.py, in millimetri: quota dal tallone, distanza dal centro, larghezza, spessore
ST = np.array([(0, 20, 92, 26), (18, 20, 128, 28), (60, 20, 150, 28), (240, 21, 156, 28), (420, 38, 160, 29), (640, 76, 166, 30), (880, 116, 168, 30), (1120, 140, 158, 30), (1300, 142, 130, 29), (1460, 128, 92, 27), (1590, 104, 58, 25), (1670, 84, 34, 22), (1700, 76, 22, 19)]) / 10
PERNO, PRESA_Z = 2.0, 93.0      # dove girano i bracci; dove stanno le dita, fra le righe
CHIUSE = 2.0                    # gradi per braccio con una spina fra le punte
def telaio(x):
    """Assi delle pinzette nello spazio della mano: chiusura (verso l'indice), larghezza, punte; e il punto fra le dita"""
    d = verso(x[6], x[7]); u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u); w = np.cross(u, d); r = radians(x[10]); ex = w * cos(r) + u * sin(r); return ex, np.cross(d, ex), d, PZ + u * x[8] + w * x[9]
def ingombro(P, x, gradi):
    """Distanza con segno (mm veri) dalle pinzette, vista come un corpo solo, e le coordinate sue"""
    ex, ey, d, G = telaio(x); r = (P - G) * 1200; a, b, s = r @ ex, r @ ey, r @ d + PRESA_Z
    hx = np.interp(s, ST[:, 0], ST[:, 1] + ST[:, 3] / 2) - np.maximum(0, s - PERNO) * tan(radians(gradi)); hy = np.interp(s, ST[:, 0], ST[:, 2] / 2)
    q = np.stack([np.abs(a) - hx, np.abs(b) - hy, np.abs(s - 85) - 85]); return np.linalg.norm(np.maximum(q, 0), axis=0) + np.minimum(q.max(axis=0), 0), a, b, s, hy
def presa_di(x): s = REGGE_C.copy(); s[0], s[5], s[1], s[6], s[2], s[7] = x[:6]; return s
def giudica(D, x, gradi=0., tutto=False, st=None):
    P, B = D(presa_di(x) if st is None else st); f, a, b, s, hy = ingombro(P, x, gradi); c = 0; q = {}
    for n, lato, dove in (('index', 1, 4), ('thumb', -1, 0), ('middle', 1, -17)):
        m = D.gr[n + '_03_r']; i = np.argmin(np.where(m, f, 999)); v = float(f[i]); k = int((m & (f < .4)).sum()); q[n] = dict(mm=round(v, 2), a=round(float(a[i]), 1), largo=round(float(b[i]), 1), lungo=round(float(s[i] - PRESA_Z), 1), punti=k)
        c += 2.5 * abs(v + .6) - .04 * min(k, 40) + .5 * max(0, 4 - a[i] * lato) + (.35 if n != 'middle' else .1) * max(0, abs(b[i]) - hy[i] * .55) + (.22 if n != 'middle' else .1) * max(0, abs(s[i] - PRESA_Z - dove) - 4)
    altri = min(float(f[D.gr[n]].min()) for n in D.nomi if '_03' not in n or n[:4] in ('ring', 'pink')); c += 3.5 * max(0, .2 - altri)
    E = lambda n: (B[n][:3, 3], (B[n] @ np.array((0, O['Ossa'].data.bones[n].length, 0, 1)))[:3]); vic = 99
    for a1 in ('index_02_r', 'index_03_r', 'thumb_03_r', 'thumb_02_r'):
        for b1 in ('middle_02_r', 'middle_03_r'):
            (p, p2), (o, o2) = E(a1), E(b1); L = np.linspace(0, 1, 7)[:, None]; vic = min(vic, float(np.linalg.norm((p + (p2 - p) * L)[:, None] - (o + (o2 - o) * L)[None], axis=2).min()) * 1000)
    c += 1.2 * max(0, 22 - vic) + .03 * max(0, abs(x[6] - 125) - 8) + .04 * max(0, abs(x[7] - 5) - 10) + .02 * max(0, abs(x[10]) - 12); return (c, dict(q, altri=round(altri, 1), fra_dita=round(vic, 1))) if tutto else c
def cerca(seme=1, giri=3000):
    D = Dita(); r = np.random.default_rng(seme); x = np.array((.7, 10, .9, 10, 1.1, 25, 125, 5, .012, .012, 0), float); amp = np.array((.14, 10, .14, 10, .16, 14, 9, 9, .006, .006, 14)); lo = np.array((.2, -30, .2, -30, .2, -20, 100, -30, -.03, -.03, -60)); hi = np.array((1.4, 60, 1.5, 60, 1.6, 90, 160, 30, .04, .04, 60)); c = giudica(D, x)
    for g in range(giri):
        y = np.clip(x + r.normal(size=11) * amp * (r.random(11) < .4) * (1 - .93 * g / giri), lo, hi); k = giudica(D, y)
        if k < c: x, c = y, k
    # chiuse: le pinzette restano ferme nella mano, si muovono solo le tre dita
    z = x.copy(); f = lambda y: giudica(D, y, CHIUSE) + .02 * np.abs((y - x)[:6] / amp[:6]).sum(); cz = f(z)
    for g in range(giri // 3):
        y = z.copy(); y[:6] += r.normal(size=6) * amp[:6] * .4 * (r.random(6) < .5) * (1 - .9 * g / (giri / 3))
        k = f(y)
        if k < cz: z, cz = y, k
    return dict(seme=seme, costo=round(float(c), 2), aperta=[round(float(v), 4) for v in x], esito=giudica(D, x, 0, True)[1], costo_chiusa=round(float(cz), 2), chiusa=[round(float(v), 4) for v in z[:6]], esito_chiusa=giudica(D, z, CHIUSE, True)[1])
# ---------- la presa scelta con cerca(1), 2026-12-29: indice e medio sopra, pollice sotto, ognuno preme l'acciaio di 0,6 mm; il resto della mano non lo tocca
X = (.5733, 10.0, .7393, 10.0314, 1.4422, 29.9345, 118.7554, 10.0738, .016, .0226, -1.9528)
CHIUSA = (.6365, 8.6377, .732, 13.7681, 1.6106, 28.3434)
DURATE = {'Mano_PinzetteRegge': 2.0, 'Mano_PinzetteStringe': 1.0}
def stato(nome, t):
    a = presa_di(X)
    if nome == 'Mano_PinzetteRegge': s = a.copy(); q = pi * t; s[8:10] += [3 * (sin(q - .5 * i) + sin(.5 * i)) for i in (1, 2)]; return s
    # 0-0,5 si stringono (il gioco muove i bracci insieme); 0,5-1 si tira: anulare e mignolo si serrano
    b = presa_di((*CHIUSA, *X[6:])); s = a + (b - a) * min(1, t / .5); k = A['sm']((t - .5) / .5); s[3:5] += .05 * k; s[8:10] += np.array((9, 11)) * k; return s
def pinzette(gradi=0.):
    """Il modello del gioco fra le dita, per guardare le clip"""
    if not O.get('Pinzette'):
        with bpy.data.libraries.load(QUI + '/../pinzette/pinzette_v001_gioco.blend') as (da, a): a.objects = list(da.objects)
        e = bpy.data.objects.new('Pinzette', None); bpy.context.scene.collection.objects.link(e)
        for o in a.objects:
            if o and o.type == 'MESH': bpy.context.scene.collection.objects.link(o); w = o.matrix_world.copy(); o.parent = None; o['casa'] = [v for r in w for v in r]; o['pinz'] = 1
    ex, ey, d, G = telaio(X); R = Matrix(np.stack([ex, ey, d], 1).tolist()).to_4x4(); M = Matrix.Translation(V(G) - V(d) * PRESA_Z * .001 / 1.2) @ R @ Matrix.Scale(1 / 1.2, 4)
    for o in O:
        if not o.get('pinz'): continue
        w = Matrix([o['casa'][i:i + 4] for i in (0, 4, 8, 12)]); s = 1 if 'dx' in o.name.lower() else -1 if 'sx' in o.name.lower() else 0; p = Matrix.Translation((s * .002, 0, .002)); o.matrix_world = M @ p @ Matrix.Rotation(radians(-s * gradi), 4, 'Y') @ p.inverted() @ w
    f = lambda v, k=1: [round(float(v[1]) * k, 4), round(float(v[0]) * k, 4), round(float(v[2]) * k, 4)]
    # per il gioco: spazio della mano di Unreal, centimetri (X avanti, Y destra, Z su)
    return dict(asse=f(d), chiude=f(ex), tallone=f((G - PZ) * 1.2 - d * PRESA_Z * .001, 100), punta=f((G - PZ) * 1.2 + d * (170 - PRESA_Z) * .001, 100), oggetti=[o.name for o in O if o.get('pinz')])
def clip():
    r = pinzette(); D = Dita(); mis = {}
    for n, dur in DURATE.items():
        A['nuova'](n); a = bpy.data.actions[n]; N = round(dur * 30); m = []
        for f in range(N + 1):
            t = f / 30; s = stato(n, t); A['scrivi'](s, f + 1); g = 0 if n.endswith('Regge') else CHIUSE * min(1, t / .5); m.append(giudica(D, X, g, True, s)[1])
        a.use_frame_range = True; a.frame_start, a.frame_end = 1, N + 1; a.use_cyclic = n.endswith('Regge'); mis[n] = {k: [min(q[k]['mm'] for q in m), max(q[k]['mm'] for q in m)] for k in ('index', 'thumb', 'middle')} | {'altri': min(q['altri'] for q in m)}
    r['millimetri dall acciaio'] = mis; return r
def esporta():
    """In mano_unreal_v003.blend: come presa_cannuccia.py, dalle azioni di mano_raccolta_v006.blend"""
    P = {'__file__': QUI + '/prepara_unreal.py', '__name__': 'pu'}; exec(open(QUI + '/prepara_unreal.py', encoding='utf-8').read(), P); sc = bpy.context.scene; os_ = O['Ossa']; os_.animation_data_create(); out = {}
    with bpy.data.libraries.load(QUI + '/mano_raccolta_v006.blend') as (da, a): a.actions = list(DURATE)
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
def foto(cartella):
    """Quattro viste, aperte e chiuse: come la vede chi gioca, da sopra, dal pollice, da davanti"""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.render.resolution_x = sc.render.resolution_y = 700; os.makedirs(cartella, exist_ok=True)
    tieni = {'Mano_leggera', 'Unghie_leggera', 'Manetta', 'Manetta_leggera'}
    for o in O:
        if o.type in ('MESH', 'EMPTY', 'ARMATURE', 'CURVE'): o.hide_render = not (o.name in tieni or o.get('pinz'))
    c = bpy.data.objects.new('CamPinz', bpy.data.cameras.new('CamPinz')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 60; c.data.clip_start = .01; cen = PINZA + V((.0, .02, 0))
    O['Ossa'].animation_data.action = bpy.data.actions['Mano_PinzetteStringe']; O['Ossa'].animation_data.action_slot = bpy.data.actions['Mano_PinzetteStringe'].slots[0]
    for st, fr, g in (('aperte', 1, 0), ('chiuse', 16, CHIUSE)):
        sc.frame_set(fr); pinzette(g)
        for n, v in (('gioco', (0, -1, .12)), ('sopra', (.05, -.25, 1)), ('pollice', (-1, -.2, -.1)), ('sotto', (-.3, -.5, -1))):
            c.location = cen + V(v).normalized() * .5; c.rotation_euler = (cen - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{cartella}/{st}_{n}.png'; bpy.ops.render.render(write_still=True)
if '--cerca' in sys.argv: print('PRESA ' + json.dumps(cerca(int(sys.argv[-1]))))
if '--clip' in sys.argv: print('CLIP ' + json.dumps(clip())); bpy.ops.wm.save_as_mainfile(filepath=QUI + '/mano_raccolta_v006.blend'); foto(QUI + '/render/controlli_pinzette')
if '--esporta' in sys.argv: print('ESPORTATE', esporta())
