"""La mano quando non lavora: riposo, passo e due giochetti da fermo (moneta sulle nocche, dita che tamburellano).
Lancio della moneta, sgranchirsi e guardarsi la mano: fatti e tolti dall'utente il 2026-12-28; restano qui in SCARTATE, non vanno nel gioco.
La posa delle spine (Mano_Attesa) resta per quando si lavora sul cactus.
Nel Blender aperto, con mano_raccolta_v005.blend:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["tutto"]()
Poi con mano_unreal_v003.blend (anche in background):  esporta()   -> 05_animazioni/clip/mano/A_Mano_*.fbx, 02_modelli/props/moneta/, MonetaPosti.inl
STATO: un vettore di gradi rispetto alla mano aperta (posa di riposo delle ossa). Dita: nocca, seconda, ultima falange (positivo = chiude), apertura (positivo = verso il mignolo).
Pollice: chiude, seconda, ultima, apertura, giro. Polso: piega (positivo = su), giro (positivo = mostra il palmo), lato; poi spostamento in cm (destra, avanti, su di chi guarda).
Le dita sono nostre: le attese degli attori di Epic sono servite solo per misurare quanto si muove una mano rilassata (non si possono ridistribuire)."""
import bpy, os, sys, json, numpy as np
from math import *
from mathutils import Vector as V, Matrix, Quaternion
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = QUI.split('/07_progetti')[0]
sys.path.insert(0, QUI + '/../_comuni'); import importlib, naturale as na; importlib.reload(na)
FPS = 60; SCALA = 1.2; O = bpy.data.objects; PINZA = V((-.1284, .036, .0483)); PZ = np.array(PINZA)
DITA = ('index', 'middle', 'ring', 'pinky', 'thumb'); NOMI = ['hand_r'] + [f'{d}_0{k}_r' for d in DITA for k in (1, 2, 3)]
IND, MED, ANU, MIG, POL, GIR, SPO = slice(0, 4), slice(4, 8), slice(8, 12), slice(12, 16), slice(16, 21), slice(21, 24), slice(24, 27); NC = 27

# ---------- dove sta la mano nello schermo quando si passeggia (spazio di chi guarda in Blender: X destra, Y avanti, Z su; centimetri del gioco)
DOVE = V((12.5, 55, -13)); PUNTA = V((-.45, .55, .62)); DORSO = V((.10, -.80, .60))     # dove vanno le dita, da che parte sta il dorso
def base():
    """Rotazione che porta la mano dal modello allo schermo"""
    b = O['Ossa'].data.bones['hand_r'].matrix_local.to_3x3(); f = PUNTA.normalized(); d = (DORSO - f * DORSO.dot(f)).normalized(); x = f.cross(d); return Matrix((x, f, d)).transposed() @ b.transposed()
def per_unreal():
    """La stessa cosa per Detenuto.cpp: posizione e quaternione negli assi di Unreal (X avanti, Y destra, Z su)"""
    q = base().to_quaternion(); return dict(dove=[DOVE.y, DOVE.x, DOVE.z], giro_xyzw=[round(-q.y, 5), round(-q.x, 5), round(-q.z, 5), round(q.w, 5)])

def S(indice=(0, 0, 0, 0), medio=(0, 0, 0, 0), anulare=(0, 0, 0, 0), mignolo=(0, 0, 0, 0), pollice=(0, 0, 0, 0, 0), giro=(0, 0, 0), sposta=(0, 0, 0)): return np.array([*indice, *medio, *anulare, *mignolo, *pollice, *giro, *sposta], float)
MOLLE  = S((16, 24, 12, 0), (25, 31, 15, 0), (31, 37, 18, -2), (34, 38, 18, -5), (18, 14, 14, 6, 0))                      # rilassata: ogni dito un poco piu' chiuso di quello prima
PUGNO  = S((68, 84, 50, 3), (72, 88, 52, 0), (74, 88, 52, -3), (74, 84, 50, -7), (30, 30, 42, 16, 0))
VENTAGLIO = S((-14, -6, -4, -9), (-15, -8, -5, -2), (-13, -8, -5, 5), (-12, -8, -4, 13), (-14, -8, -14, -14, 0))
NOCCHE = S((10, 74, 34, 1), (11, 76, 34, 0), (12, 76, 34, 0), (14, 72, 30, 0), (20, 20, 18, 8, 0), (-6, -14, 0), (-8, -7, 3))   # il piano su cui cammina la moneta

def posa(s):
    """stato -> {osso: (posizione, rotazione)} rispetto al riposo, per i pose bone"""
    out = {}; r = radians
    for i, d in enumerate(DITA[:4]):
        a = s[4 * i:4 * i + 4]
        out[d + '_01_r'] = Quaternion((0, 0, 1), r(-a[3])) @ Quaternion((1, 0, 0), r(-a[0])); out[d + '_02_r'] = Quaternion((1, 0, 0), r(-a[1])); out[d + '_03_r'] = Quaternion((1, 0, 0), r(-a[2]))
    p = s[POL]; out['thumb_01_r'] = Quaternion((0, 0, 1), r(-p[3])) @ Quaternion((1, 0, 0), r(-p[0])) @ Quaternion((0, 1, 0), r(p[4])); out['thumb_02_r'] = Quaternion((1, 0, 0), r(-p[1])); out['thumb_03_r'] = Quaternion((1, 0, 0), r(-p[2]))
    out = {n: (V(), q) for n, q in out.items()}
    m = O['Ossa'].data.bones['hand_r'].matrix_local; k = m.translation.length / .0217 if False else UNITA; perno = Matrix.Translation(V((0, -.07 * k, 0))); g = s[GIR]
    q = Quaternion((0, 0, 1), r(-g[2])) @ Quaternion((1, 0, 0), r(g[0])) @ Quaternion((0, 1, 0), r(g[1])); t = base().transposed() @ V(s[SPO]) * (.01 / SCALA) * k
    x = perno @ q.to_matrix().to_4x4() @ perno.inverted(); x.translation += m.to_3x3().transposed() @ t; out['hand_r'] = (x.translation.copy(), x.to_quaternion()); return out
UNITA = 1.0      # 100 nel file per Unreal, che e' in centimetri

# ---------- la pelle mossa con numpy, per misurare contatti e compenetrazioni
class Pelle:
    def __init__(s):
        b = O['Ossa'].data.bones; s.rip = {n: np.array(b[n].matrix_local) for n in NOMI}; s.inv = {n: np.linalg.inv(m) for n, m in s.rip.items()}; s.su = {n: b[n].parent.name if b[n].parent else None for n in NOMI}; s.lungo = {n: b[n].length for n in NOMI}; X = []; W = []
        for ob in ('Mano_leggera', 'Unghie_leggera'):
            o = O[ob]; nm = [v.name for v in o.vertex_groups]; M = np.array(o.matrix_world)
            for v in o.data.vertices:
                w = {nm[q.group]: q.weight for q in v.groups if nm[q.group] in NOMI and q.weight > .001}
                if w: X.append((*(M[:3, :3] @ np.array(v.co) + M[:3, 3]), 1)); t = sum(w.values()); W.append([w.get(n, 0) / t for n in NOMI])
        s.X, s.W = np.array(X), np.array(W); s.chi = np.argmax(s.W, 1); q = np.linalg.norm(s.X[:, :3] - PZ, axis=1) < .2; s.X, s.W, s.chi = s.X[q], s.W[q], s.chi[q]
    def ossa(s, st):
        P = {}; B = posa(st)
        for n in NOMI: m = np.array(Matrix.LocRotScale(*B[n], None)); p = s.su[n]; P[n] = (P[p] @ s.inv[p] @ s.rip[n] if p in P else s.rip[n]) @ m
        return P
    def __call__(s, st, P=None): P = P or s.ossa(st); return sum((s.X @ (P[n] @ s.inv[n]).T)[:, :3] * s.W[:, [i]] for i, n in enumerate(NOMI))

# ---------- guardare
def metti(s):
    for n, (l, q) in posa(s).items(): b = O['Ossa'].pose.bones[n]; b.rotation_mode = 'QUATERNION'; b.location, b.rotation_quaternion = l, q
def occhio():
    """La camera del gioco (74 gradi), rispetto alla mano ferma"""
    c = O.get('Occhio') or O.new('Occhio', bpy.data.cameras.new('Occhio')); c.name in bpy.context.scene.collection.objects or bpy.context.scene.collection.objects.link(c)
    R = base().transposed(); c.matrix_world = Matrix.Translation(PINZA + R @ (-DOVE) * (.01 / SCALA)) @ (R @ Matrix.Rotation(radians(90), 3, 'X')).to_4x4(); c.data.angle = radians(74); c.data.clip_start = .005; bpy.context.scene.camera = c; sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100; return c
def ferri():
    """Manetta e prima maglia seguono il polso nell'anteprima; la catena vera la muove il gioco"""
    os_ = O['Ossa']; os_.data.pose_position = 'REST'; bpy.context.view_layer.update(); bm = os_.data.bones['hand_r']
    for n in ('Manetta', 'Cerniera', 'Occhiello', 'Maglia_1', 'Maglia_2', 'Maglia_3'):
        x = O.get(n)
        if x and x.parent != os_: x.parent = os_; x.parent_type = 'BONE'; x.parent_bone = 'hand_r'; x.matrix_parent_inverse = (bm.matrix_local @ Matrix.Translation((0, bm.length, 0))).inverted()
    os_.data.pose_position = 'POSE'
    for n in ('Riferimento', 'Cannuccia'):
        if O.get(n): O[n].hide_render = True; O[n].hide_set(True)
def foglio(nome, stati, colonne=4, monete=None, cartella='controlli_riposo'):
    """Un foglio di pose viste da chi gioca"""
    sc = bpy.context.scene; d = f'{QUI}/render/{cartella}'; os.makedirs(d, exist_ok=True); occhio(); O['Ossa'].animation_data_create(); O['Ossa'].animation_data.action = None; L = []; m = O.get('Moneta')
    for i, s in enumerate(stati):
        metti(s)
        if m: m.hide_render = monete is None or monete[i] is None; m.hide_set(m.hide_render)
        if m and monete is not None and monete[i] is not None: m.matrix_world = Matrix(monete[i])
        sc.render.filepath = f'{d}/_q.png'; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(d + '/_q.png'); a = np.empty(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a); L.append(a.reshape(im.size[1], im.size[0], 4)); bpy.data.images.remove(im)
    os.remove(d + '/_q.png'); r = ceil(len(L) / colonne); h, w = L[0].shape[:2]; F = np.ones((r * h, colonne * w, 4), 'f4')
    for i, a in enumerate(L): y = (r - 1 - i // colonne) * h; F[y:y + h, i % colonne * w:(i % colonne + 1) * w] = a
    im = bpy.data.images.new('_f', colonne * w, r * h); im.pixels.foreach_set(F.ravel()); im.filepath_raw = f'{d}/{nome}.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); return f'{d}/{nome}.png'

# ---------- la moneta: vecchia, d'argento sporco; da una parte un saguaro, dall'altra una spina in un cerchio di puntini
RM, TM = .0172, .0030       # raggio e spessore nel modello (nel gioco 4,1 cm di diametro: grossa come lo spazio fra due nocche)
def moneta():
    import bmesh
    from mathutils import noise
    o = O.get('Moneta')
    if o: bpy.data.objects.remove(o)
    n, giri = 96, 40; R = RM; h = TM / 2; bm = bmesh.new(); st = bm.loops.layers.color.new('Col')
    def cap(x, y, a, b, r): a, b = np.array(a), np.array(b); p = np.array((x, y)); t = np.clip(((p - a) @ (b - a)) / max(1e-9, (b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - t * (b - a)) - r
    def rilievo(x, y, lato):
        x, y = x / R, y / R
        if lato > 0: d = min(cap(x, y, (0, -.56), (0, .50), .115), cap(x, y, (-.10, -.12), (-.34, -.12), .075), cap(x, y, (-.34, -.12), (-.34, .20), .075), cap(x, y, (.10, .02), (.33, .02), .070), cap(x, y, (.33, .02), (.33, .30), .070), cap(x, y, (-.5, -.60), (.5, -.60), .035))
        else: r_ = .115 * (1 - (y + .52) / 1.06); d = max(abs(x) - max(0, r_), abs(y) - .53); a = atan2(y, x); k = round(a / (2 * pi / 20)) * 2 * pi / 20; d = min(d, hypot(x - .72 * cos(k), y - .72 * sin(k)) - .045)
        return min(1, max(0, .5 - d / .05))
    def quota(x, y, lato):
        r = hypot(x, y) / R; z = h * (.62 + .22 * rilievo(x, y, lato)); orlo = min(1, max(0, (r - .84) / .04)); z = z * (1 - orlo) + h * orlo; z -= h * max(0, (r - .955) / .045) ** 2 * .35
        return z + h * .035 * noise.noise(V((x, y, lato * .01)) * 900)
    facce = []
    for lato in (1, -1):
        c = bm.verts.new((0, 0, lato * quota(0, 0, lato))); prima = [c] * n
        for g in range(1, giri + 1):
            r = R * g / giri; ora = [bm.verts.new((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), lato * quota(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), lato))) for i in range(n)]
            for i in range(n):
                j = (i + 1) % n; f = [prima[i], ora[i], ora[j]] + ([prima[j]] if g > 1 else []); bm.faces.new(f if lato > 0 else f[::-1])
            prima = ora
        facce.append(prima)
    for i in range(n): j = (i + 1) % n; bm.faces.new((facce[1][i], facce[1][j], facce[0][j], facce[0][i]))
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:       # nei punti bassi lo sporco, sui rilievi e sull'orlo il metallo consumato
            x, y, z = l.vert.co; r = hypot(x, y) / R; k = min(1, max(0, (abs(z) / h - .62) / .30)); k = max(k, min(1, max(0, (r - .97) / .03))); k *= .82 + .3 * noise.noise(V((x, y, z)) * 420); l[st] = (*[a + (b - a) * min(1, max(0, k)) for a, b in zip((.36, .29, .20), (.84, .79, .66))], 1)
    me = bpy.data.meshes.new('Moneta'); bm.to_mesh(me); bm.free(); o = O.new('Moneta', me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.get('Moneta_slot') or bpy.data.materials.new('Moneta_slot'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Metallic'].default_value = .55; b.inputs['Roughness'].default_value = .42; nt.links.new(b.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); me.materials.append(m); o.rotation_mode = 'QUATERNION'; return len(me.polygons)

# ---------- la moneta che cammina sulle nocche
N3 = lambda v: v / np.linalg.norm(v); DOVE_S = .60      # a che punto della prima falange cammina
class Nocche:
    def __init__(s, p):
        s.p = p; s.alto = {}
        for d in DITA[:4]:
            n = d + '_01_r'; q = (s.p.X @ s.p.inv[n].T)[:, :3]; m = (s.p.W[:, NOMI.index(n)] > .5) & (abs(q[:, 1] - DOVE_S * s.p.lungo[n]) < .004) & (abs(q[:, 0]) < .003); s.alto[d] = (float(q[m, 2].max()), float(-q[m, 2].min()))
    def cima(s, P, i):
        d = DITA[i]; B = P[d + '_01_r']; X, Y, Z = (B[:3, k] for k in range(3)); return B[:3, 3] + Y * DOVE_S * s.p.lungo[d + '_01_r'] + Z * s.alto[d][0], X, Y, Z
    def telaio(s, P, i, j): a, _, y1, z1 = s.cima(P, i); b, _, y2, z2 = s.cima(P, j); return a, b, N3(b - a), N3(y1 + y2), z1, z2
def matrice(c, n, y): n = N3(n); y = N3(y - n * (y @ n)); M = np.eye(4); M[:3, 0] = np.cross(y, n); M[:3, 1] = y; M[:3, 2] = n; M[:3, 3] = c; return M
def gira(P, K, i, j, u, giu=.005):
    """La moneta si ribalta dalla nocca i alla nocca j: 0 = sdraiata su i, 0,5 = in piedi fra le due, 1 = sdraiata su j"""
    a, b, x, y, z1, z2 = K.telaio(P, i, j); z = N3(z1 * (1 - u) + z2 * u); x = N3(x - z * (x @ z)); d = np.linalg.norm(b - a) / 2; t = pi * u; n = z * cos(t) + x * sin(t); c = (a + b) / 2 + (a - b) / 2 * cos(t) + z * (sin(t) * (RM - giu) + TM / 2 * abs(cos(t))); return matrice(c, n, y)
def tocca(Pt, M, stretto=.0004):
    """Millimetri di cui la pelle entra nella moneta"""
    q = (Pt - M[:3, 3]) @ M[:3, :3]; r = np.hypot(q[:, 0], q[:, 1]); m = r < RM - stretto; return float(max(0, (np.minimum(TM / 2 - abs(q[:, 2]), RM - r) * m).max()) * 1000)

# ---------- i movimenti: ogni funzione da' (stati [fotogrammi, 27], matrici della moneta o None)
def tr(K): return na.filo([(t * FPS, v) for t, v in K], round(K[-1][0] * FPS))
def ritardi(X, t=(0, .03, .06, .085, .02)):
    """Le dita non partono insieme: ognuna in ritardo sulla precedente, senza spostare inizio e fine"""
    Y = X.copy(); f = np.arange(len(X)); m = np.minimum(1, np.minimum(f, f[::-1]) / 20)
    for c, d in zip((IND, MED, ANU, MIG, POL), t):
        for k in range(c.start, c.stop): Y[:, k] = np.interp(f - d * FPS * m, f, X[:, k])
    return Y
def vivo(N, seme, forza=1, ciclo=True):
    """Il tremolio lento di una mano ferma. Misure delle attese degli attori: dita 5-7 gradi, sotto i 10 al secondo; polso 1 grado"""
    r = na.rumore(N, .35, seme, 8, ciclo) if N > 400 else na.rumore(max(N, 60), .8, seme, 8, ciclo)[:N + 1]; r = r if r.shape[0] == N + 1 else r.T; X = np.zeros((N + 1, NC)); tutte = r[:, 0]
    for i, c in enumerate((IND, MED, ANU, MIG)): v = .65 * tutte + .5 * r[:, 1 + i]; X[:, c.start] = 4.5 * v; X[:, c.start + 1] = 6 * v; X[:, c.start + 2] = 3 * v
    X[:, POL.start] = 2.5 * r[:, 5]; X[:, POL.start + 1] = 2 * r[:, 5]; X[:, GIR.start] = 1.0 * r[:, 6]; X[:, GIR.start + 1] = 1.4 * r[:, 7]; X[:, GIR.start + 2] = .7 * r[:, 5]; return X * forza
def cresta(N, K):
    """Una spinta passeggera: chiavi (secondi, valore), zero fuori"""
    K = [(max(0, t), v) for t, v in K]; K = ([(0, 0)] if K[0][0] > 0 else []) + K + ([(N / FPS, 0)] if K[-1][0] < N / FPS else []); return na.filo([(t * FPS, v) for t, v in K], N)[:N + 1, 0]

def riposo():
    T = 16; N = T * FPS; X = MOLLE + vivo(N, 11); re = na.respiro(N, 5, 4); X[:, SPO.start + 2] += .55 * re; X[:, GIR.start] += 1.1 * re
    # il pollice si sfrega sull'indice
    sf = cresta(N, [(4.2, 0), (4.9, 1), (6.6, 1), (7.5, 0)]); on = np.sin(2 * pi * 1.5 * np.arange(N + 1) / FPS); X[:, POL.start] += sf * (13 + 3.5 * on); X[:, POL.start + 1] += sf * (9 - 7 * on); X[:, POL.start + 3] += sf * 5; X[:, 0] += sf * 11; X[:, 1] += sf * (15 + 3 * on); X[:, 2] += sf * 8
    # si sciolgono le dita
    for i, c in enumerate((MIG, ANU, MED, IND)): b = cresta(N, [(11.0 + .1 * i, 0), (11.5 + .1 * i, 1), (12.1 + .1 * i, -.35), (13.2 + .1 * i, 0)]); X[:, c.start] -= 13 * b; X[:, c.start + 1] -= 20 * b; X[:, c.start + 2] -= 8 * b
    X[:, GIR.start + 1] += 7 * cresta(N, [(11.1, 0), (11.9, 1), (13.6, 0)]); return X, None
def passo():
    """Otto passi, quattro falcate diverse: il gioco la scorre con la strada fatta. Il braccio va e viene una volta ogni due passi, il piede a terra da' un colpetto a ogni passo e le dita lo sentono dopo"""
    N = round(4.8 * FPS); f = np.arange(N + 1) / N * 4; X = MOLLE + vivo(N, 23, .5); r = np.random.default_rng(5); amp = np.r_[r.uniform(.8, 1.2, 4)]; amp = np.r_[amp, amp[0]]; a = np.interp(f, range(5), amp); fase = 2 * pi * (f + .035 * np.sin(2 * pi * f / 4)); av = np.sin(fase) * a; colpo = (np.exp(-((2 * f) % 1) * 5) * (1 - np.exp(-((2 * f) % 1) * 22))) * np.interp(2 * f, range(9), np.r_[(q := r.uniform(.8, 1.2, 8)), q[0]])
    colpo = colpo / colpo.max(); X[:, SPO.start + 1] += 2.3 * av; X[:, SPO.start] += -.9 * av + .4 * np.sin(fase - .6); X[:, SPO.start + 2] += .7 * np.cos(2 * fase + .5) * a * .6 - 1.0 * colpo + .5 * av
    X[:, GIR.start] += 2.6 * np.sin(fase - .5) * a - 1.2 * colpo; X[:, GIR.start + 1] += 3.2 * np.sin(fase - .9) * a; X[:, GIR.start + 2] += 1.3 * np.sin(fase - .3) * a; dito = np.stack([colpo * 5 + 3 * np.sin(fase - 1.2 - .25 * i) * a for i in range(4)], 1)
    for i, c in enumerate((IND, MED, ANU, MIG)): X[:, c.start] += dito[:, i]; X[:, c.start + 1] += 1.3 * dito[:, i]; X[:, c.start + 2] += .6 * dito[:, i]
    X[:, POL.start] += 1.5 * np.sin(fase - 1.4) + 2 * colpo; return na.molla(X, 7, .75, True), None

def sgranchisce():
    A = VENTAGLIO + S(giro=(9, 14, -3), sposta=(-3, -4, 4)); B = PUGNO + S(giro=(-5, -14, 4), sposta=(-3, -6, 3)); X = tr([(0, MOLLE), (.28, MOLLE + S((7, 10, 4, 0), (7, 10, 4, 0), (7, 10, 4, 0), (7, 10, 4, 0), giro=(-3, -3, 0))), (.95, A * .97 + MOLLE * .03), (1.65, A), (2.25, B), (2.85, B + S(giro=(-3, -5, 2))), (3.6, MOLLE + S(giro=(1, 2, 0), sposta=(-.5, -.5, -.6))), (4.3, MOLLE)])
    N = len(X) - 1; X = ritardi(X, (.075, .05, .025, 0, .03)); t = np.arange(N + 1) / FPS; tre = np.clip((t - .9) / .3, 0, 1) * np.clip((1.75 - t) / .15, 0, 1) + .8 * np.clip((t - 2.2) / .2, 0, 1) * np.clip((2.95 - t) / .15, 0, 1); r = na.rumore(N, 11, 3, 6, False); r = r if len(r) == N + 1 else r.T
    for i, c in enumerate((IND, MED, ANU, MIG, POL)): X[:, c.start] += .8 * tre * r[:, i]
    X[:, GIR.start] += .4 * tre * r[:, 5]; return X, None
def tamburella():
    T = 3.9; N = round(T * FPS); K0 = MOLLE + S((2, -6, 0, 0), (0, -9, 0, 0), (-3, -10, 0, 0), (-4, -9, 0, 0), giro=(3, -8, 0), sposta=(-3, -3, 2.5)); X = tr([(0, MOLLE), (.45, K0), (3.2, K0), (T, MOLLE)]); giri = [(.50, .085), (1.12, .080), (1.70, .072), (2.42, .105)]
    for g, (t0, d) in enumerate(giri):
        for i, c in enumerate((MIG, ANU, MED, IND)):
            t = t0 + i * d; b = cresta(N, [(t - .17, 0), (t - .03, -1), (t + .055, .85), (t + .13, .55), (t + .34, 0)]); X[:, c.start] += (17, 19, 20, 21)[i] * b * (1.15 if g == 3 else 1); X[:, c.start + 1] += 9 * b; X[:, GIR.start] -= .7 * np.clip(b, 0, 1); X[:, SPO.start + 2] -= .16 * np.clip(b, 0, 1); X[:, GIR.start + 1] += (-1.2, -.4, .4, 1.2)[i] * np.clip(b, 0, 1)
    return X, None
def guarda():
    P1 = MOLLE * .55 + S(giro=(8, 122, -4), sposta=(-8, -8, 4.5)); P2 = MOLLE * 1.7 + S((8, 20, 8, 0), (8, 18, 8, 0), (6, 14, 8, 0), (4, 12, 8, 0), giro=(10, 130, -2), sposta=(-8, -9, 5)); D1 = MOLLE * .35 + S(giro=(4, -16, 2), sposta=(-7, -8, 5))
    X = tr([(0, MOLLE), (.25, MOLLE + S(giro=(-3, -5, 0), sposta=(.4, 0, -.5))), (1.15, P1), (1.7, P1 + S(giro=(1, 3, 0))), (2.2, P2), (2.75, P1 * .9 + P2 * .1 + S(giro=(1, 9, 0))), (3.25, P1 + S(giro=(0, 4, 0))), (4.15, D1), (4.75, D1 + S(giro=(-2, -5, 1))), (5.95, MOLLE + S(giro=(0, 0, 0), sposta=(-3, -4, 1.5))), (6.6, MOLLE)]); X = ritardi(X); N = len(X) - 1; t = np.arange(N + 1) / FPS
    sc = np.clip((t - 4.85) / .12, 0, 1) * np.clip((5.75 - t) / .45, 0, 1); q = np.sin(2 * pi * 4.6 * (t - 4.85)); X[:, GIR.start + 1] += 13 * sc * q; X[:, SPO.start] += .7 * sc * np.sin(2 * pi * 4.6 * (t - 4.88)); X[:, SPO.start + 2] += .5 * sc * np.sin(2 * pi * 9.2 * (t - 4.85))      # scrolla la manetta: la catena la segue nel gioco
    for i, c in enumerate((IND, MED, ANU, MIG)): X[:, c.start] += 5 * sc * np.sin(2 * pi * 4.6 * (t - 4.93 - .012 * i)); X[:, c.start + 1] += 6 * sc * np.sin(2 * pi * 4.6 * (t - 4.96 - .012 * i))
    return X, None

# ---------- moneta: il pollice trova da solo dove premere
def pollice(P0, st, M, fuori, x0, giri=900, seme=2):
    """Gli angoli del pollice che portano il polpastrello sulla moneta, dalla parte 'fuori'"""
    r = np.random.default_rng(seme); lo, hi = np.array((-25, -20, -25, -35, -35)), np.array((62, 70, 75, 45, 35)); L = P0.lungo['thumb_03_r']; B = O['Ossa'].data.bones; c = M[:3, 3] + fuori * (TM / 2)
    H = P0.ossa(st)['hand_r']; R1, R2, R3 = (P0.rip[f'thumb_0{k}_r'] for k in (1, 2, 3)); rel = np.linalg.inv(P0.rip['hand_r'])
    def dove(x):
        s = np.array(st); s[POL] = x; q = posa(s); A = H @ rel @ R1 @ np.array(q['thumb_01_r'][1].to_matrix().to_4x4()); A = A @ np.linalg.inv(R1) @ R2 @ np.array(q['thumb_02_r'][1].to_matrix().to_4x4()); A = A @ np.linalg.inv(R2) @ R3 @ np.array(q['thumb_03_r'][1].to_matrix().to_4x4()); return A[:3, 3] + A[:3, 1] * L * .62 - A[:3, 2] * .0125, -A[:3, 2]
    def costo(x): p, n = dove(x); return np.linalg.norm(p - c) * 1000 + 3 * (1 + n @ fuori) + .02 * np.abs(x - x0).sum()
    x = np.array(x0, float); k = costo(x)
    for g in range(giri):
        y = np.clip(x + r.normal(size=5) * 14 * (1 - .93 * g / giri) * (r.random(5) < .5), lo, hi); q = costo(y)
        if q < k: x, k = y, q
    return x, float(np.linalg.norm(dove(x)[0] - c) * 1000)
def liscia(M, k=5):
    """Matrici della moneta appena ammorbidite nelle giunte"""
    M = np.array(M); w = np.hanning(k + 2)[1:-1]; w /= w.sum(); Q = np.pad(M, ((k // 2, k // 2), (0, 0), (0, 0)), 'edge'); Y = sum(w[i] * Q[i:len(M) + i] for i in range(k)); Y[:, :3, :3] = na.raddrizza(Y[:, :3, :3]); return Y
def al_lato(P, K, v):
    """La moneta sul fianco dell'indice (v=0, tenuta dal pollice) che sale fin sopra la nocca (v=1)"""
    c, X, Y, Z = K.cima(P, 0); a = v * pi / 2; w = .0150; t = 1.5 * pi + a; return matrice(c - X * (w + TM / 2) * cos(a) + Z * (TM / 2 - .62 * RM * cos(a)) + (Z - X) * .0035 * sin(2 * a), Z * cos(t) + X * sin(t), Y)
def sotto(P, K, w, A):
    """Sotto le dita, dove non si vede: dallo spazio fra anulare e mignolo al fianco dell'indice. A = da dove parte, rispetto alla mano"""
    H = P['hand_r']; c2, X2, Y2, Z2 = K.cima(P, 2); c0, X0, Y0, Z0 = K.cima(P, 0); E = al_lato(P, K, 0); A = H @ A; h2, h0 = sum(K.alto['ring']), sum(K.alto['index']); p = [(0, A[:3, 3]), (.30, A[:3, 3] - Z2 * (RM * 1.9)), (.55, c2 - Z2 * (h2 + .010)), (.80, c0 - Z0 * (h0 + .008) - X0 * .004), (1, E[:3, 3])]
    pos = na.filo([(a * 100, v) for a, v in p], 100); q = w * 100; i = min(99, int(q)); c = pos[i] + (pos[i + 1] - pos[i]) * (q - i); t = np.interp(w, (0, .30, .55, .80, 1), (.5 * pi, .56 * pi, pi, 1.08 * pi, 1.5 * pi)); u = min(1, max(0, (w - .3) / .5)); X = N3(X2 * (1 - u) + X0 * u); Z = N3(Z2 * (1 - u) + Z0 * u); return matrice(c, Z * cos(t) + X * sin(t), Y2 * (1 - u) + Y0 * u)
def rolla():
    sm = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x))); fasi = []; t = .75; giri = [(.40, .72), (.33, .60), (.28, .54)]      # comincia piano e prende la mano
    fasi.append(('lato', 0, t, 0)); fasi.append(('sale', t, t + .34, 0)); t += .44
    for g, (d, rit) in enumerate(giri + [(.34, .5)]):
        for i in (0, 1): fasi.append(('gira', t, t + d, i)); t += d + (.05 if g else .09)
        fasi.append(('gap', t, t + d * .62, 2)); t += d * .62; fasi.append(('sotto', t, t + rit, 0)); t += rit
        if g < 3: fasi.append(('sale', t, t + .26, 0)); t += .26 + (.04 if g else .08)
    fine = t; T = fine + .75; N = round(T * FPS); X = np.repeat(NOCCHE[None], N + 1, 0) + vivo(N, 7, .25, False); X[:, POL] = NOCCHE[POL]
    for tipo, a, b, i in fasi:       # il dito che riceve si alza ad agganciare il bordo, poi preme; quello che lascia fa il contrario
        if tipo in ('gira', 'gap'):
            du = (b - a) / (.62 if tipo == 'gap' else 1); j = (i + 1) * 4; X[:, j] += cresta(N, [(a - .12, 0), (a + .06, -11), (a + .55 * du, 5), (a + du + .10, 0)]); X[:, j + 1] += cresta(N, [(a - .12, 0), (a + .06, -7), (a + .6 * du, 4), (a + du + .1, 0)]); X[:, i * 4] += cresta(N, [(a - .06, 0), (a + .10, 4), (a + .55 * du, -7), (a + du + .12, 0)])
            X[:, GIR.start + 1] += cresta(N, [(a - .1, 0), (a + .5 * du, (-2.6, -1, 1)[i]), (a + du + .15, 0)]); X[:, SPO.start + 2] += cresta(N, [(a - .1, 0), (a + .45 * du, .35), (a + du + .15, 0)])
        if tipo == 'gap': X[:, MIG.start + 3] += cresta(N, [(a - .1, 0), (b - .02, 6), (b + .22, 6), (b + .4, 0)]); X[:, ANU.start + 3] -= cresta(N, [(a - .1, 0), (b, 2), (b + .22, 2), (b + .4, 0)])
        if tipo == 'sale': X[:, 0] += cresta(N, [(a - .1, 0), (a + .1, 5), (b, -3), (b + .15, 0)]); X[:, GIR.start + 1] += cresta(N, [(a - .15, 0), (.5 * (a + b), 3), (b + .1, 0)])
    u = np.array([sm((f / FPS - fine + .12) / .45) for f in range(N + 1)])[:, None]; X = X * (1 - u) + (PUGNO + S(giro=NOCCHE[GIR] * .4, sposta=NOCCHE[SPO])) * u
    # il pollice: segue la moneta dove ci arriva
    P = D.ossa(NOCCHE); HI = np.linalg.inv(P['hand_r']); A = HI @ gira(P, K, 2, 3, .5); lat = al_lato(P, K, 0); met = al_lato(P, K, .55); _, X0, Y0, Z0 = K.cima(P, 0); s1 = sotto(P, K, .55, A); s2 = sotto(P, K, .80, A); r0 = NOCCHE[POL]; sol = {}
    for n, M, fu in (('lato', lat, -X0), ('mezzo', met, N3(-X0 - Z0 * .4)), ('ind', s2, -Z0), ('anu', s1, -Z0)): sol[n], e = pollice(D, NOCCHE, M, fu, r0); MIS[n] = round(e, 1)
    kp = [(0, sol['lato'])]
    for tipo, a, b, i in fasi:
        if tipo == 'sale': kp += [(a, sol['lato']), (a + (b - a) * .6, sol['mezzo']), (b + .12, r0)]
        if tipo == 'sotto': kp += [(a - .05, r0 * .6 + sol['anu'] * .4), (a + .5 * (b - a), sol['anu']), (a + .8 * (b - a), sol['ind'])]
    kp = [k for i, k in enumerate(kp) if i == 0 or k[0] > kp[i - 1][0] + .02]; kp.append((T, kp[-1][1])); X[:, POL] = tr(kp)[:N + 1] * (1 - u) + PUGNO[POL] * u; X = na.molla(X, 11, 1.0)
    MO = []; su = np.zeros(N + 1); PT = []
    for f in range(N + 1):
        q = f / FPS; P = D.ossa(X[f]); k = [z for z in fasi if z[1] <= q] or fasi[:1]; tipo, a, b, i = k[-1]; v = sm((q - a) / (b - a)); H = P['hand_r']
        M = {'lato': lambda: al_lato(P, K, 0), 'sale': lambda: al_lato(P, K, v), 'gira': lambda: gira(P, K, i, i + 1, v), 'gap': lambda: gira(P, K, 2, 3, .5 * v), 'sotto': lambda: sotto(P, K, v * (.72 if q > fine - .55 else 1), A)}[tipo](); MO.append(M); PT.append(P)
        if tipo in ('gira', 'gap', 'sale') and tocca(Pt := D(X[f], P), M) > .7:      # tocca appena, non entra: si alza quanto serve
            Z = K.cima(P, min(i, 3))[3]
            for h in np.arange(.0005, .0075, .0005):
                M2 = M.copy(); M2[:3, 3] += Z * h
                if tocca(Pt, M2) <= .7: break
            su[f] = h
    w = np.hanning(13)[1:-1]; su = np.convolve(np.pad(su, 5, 'edge'), w / w.sum(), 'valid')
    for f in range(N + 1): MO[f][:3, 3] += K.cima(PT[f], 1)[3] * su[f]
    MO = liscia(MO, 5); dentro = [tocca(D(X[f], PT[f]), MO[f]) for f in range(0, N + 1, 3) if any(z[0] in ('gira', 'gap', 'sale') and z[1] <= f / FPS <= z[2] for z in fasi)]; MIS['moneta entra nelle dita, mm: massimo e medio'] = [round(max(dentro), 1), round(float(np.mean(dentro)), 2)]; return X, MO
MIS = {}

FLICK = S((34, 76, 40, 0), (56, 82, 46, 0), (62, 82, 46, 0), (64, 78, 44, -3), (26, 34, 40, 0, 0), (12, 44, 0), (-8, -6, 0)); PALMO = S((24, 26, 16, -2), (24, 28, 16, 0), (26, 30, 18, 1), (30, 34, 20, 3), (0, 6, 8, -8, 0), (6, 128, -4), (-8, -8, 3)); CHIUSO = S((76, 78, 44, 1), (80, 82, 46, 0), (82, 82, 46, -2), (82, 78, 44, -4), (28, 22, 34, 14, 0), (4, 124, -2), (-8, -8, 2))
def lancia():
    """La moneta schizza dal pollice, gira in aria, ricade nel palmo; si guarda che faccia e' uscita e si richiude il pugno"""
    VIA, VOLO = .95, .53; PRESA = VIA + VOLO; T = 4.1; N = round(T * FPS)
    X = tr([(0, FLICK), (.55, FLICK), (.82, FLICK + S(pollice=(9, 12, 10, 0, 0), giro=(-6, 0, 0), sposta=(0, 0, -1.8))), (VIA + .05, FLICK + S(pollice=(-34, -36, -48, -12, 0), giro=(7, 2, 0), sposta=(0, 0, 1.6))), (VIA + .36, PALMO * 1.0 + S((-10, -12, -6, 0), (-10, -12, -6, 0), (-10, -12, -6, 0), (-10, -12, -6, 0), sposta=(0, 0, 1.0))), (PRESA, PALMO + S(sposta=(0, 0, .6))), (PRESA + .13, CHIUSO * .8 + PALMO * .2 + S(giro=(-5, 0, 0), sposta=(0, 0, -2.2))), (PRESA + .5, CHIUSO), (PRESA + .72, CHIUSO + S(giro=(2, 2, 0))), (PRESA + 1.15, PALMO + S((-10, -14, -8, 0), (-10, -14, -8, 0), (-10, -14, -8, 0), (-10, -14, -8, 0), giro=(2, 2, 0))), (PRESA + 1.75, PALMO + S((-9, -13, -7, 0), (-10, -14, -8, 0), (-10, -14, -8, 0), (-11, -15, -8, 0), giro=(3, 0, 0))), (PRESA + 2.2, CHIUSO), (T, CHIUSO + S(giro=(-2, -4, 0)))])
    X = X + vivo(N, 31, .25, False); X = na.molla(X, 14, 1.0); f0, f1 = round(VIA * FPS), round(PRESA * FPS); PS = [D.ossa(x) for x in X]
    # dove poggia: sull'unghia del pollice contro l'indice, poi in mezzo al palmo
    def unghia(P):      # sdraiata sul fianco dell'indice, con il bordo che sporge sopra il pollice
        B = P['index_02_r']; X_, Y_, Z_ = (B[:3, k] for k in range(3)); return matrice(B[:3, 3] + Y_ * D.lungo['index_02_r'] * .45 - X_ * (.0125 + alza + TM / 2) - Z_ * .004, N3(-X_ + .25 * Z_), Y_)
    alza = 0; P0 = D(X[0], PS[0])
    while tocca(P0, unghia(PS[0])) > .4 and alza < .02: alza += .0005      # appoggiata, non affondata
    MIS['moneta sul pollice, mm: alzata e quanto entra'] = [round(alza * 1000, 1), round(tocca(P0, unghia(PS[0])), 2)]
    H = PS[f1 + 60]['hand_r']; Pt = D(X[f1 + 60], PS[f1 + 60]); L = (np.c_[Pt, np.ones(len(Pt))] @ np.linalg.inv(H).T)[:, :3]; b = O['Ossa'].data.bones; me = np.mean([(np.linalg.inv(D.rip['hand_r']) @ D.rip[d + '_01_r'])[:3, 3] for d in ('index', 'middle', 'ring')], 0); cen = me * .90 + np.array((0, 0, 0)); m = (np.hypot(L[:, 0] - cen[0], L[:, 1] - cen[1]) < RM * .8) & (L[:, 2] < cen[2]) & (np.isin(D.chi, [0])); cen[2] = L[m, 2].min() - TM / 2 - .0002
    palmo = matrice(cen, np.array((0, 0, 1.)), np.array((0, 1., 0))); B = np.array(base().transposed()); su = B @ np.array((0, 0, 1.)); MO = []; A, Z = unghia(PS[f0]), PS[f1]['hand_r'] @ palmo; v0 = (Z[:3, 3] - A[:3, 3]) / VOLO; g = 7.0 / SCALA; asse = A[:3, 0]
    import mathutils as mu
    qa, qz = Matrix(A.tolist()).to_quaternion(), Matrix(Z.tolist()).to_quaternion(); giri = 5
    for f in range(N + 1):
        if f <= f0: MO.append(unghia(PS[f])); continue
        if f >= f1: MO.append(PS[f]['hand_r'] @ palmo); continue
        t = (f - f0) / FPS; u = (f - f0) / (f1 - f0); q = Quaternion(V(asse), 2 * pi * giri * u) @ qa; q = q.slerp(qz, na_s((u - .82) / .18)) if u > .82 else q; M = np.eye(4); M[:3, :3] = np.array(q.to_matrix()); M[:3, 3] = A[:3, 3] + v0 * t + su * (.5 * g * t * (VOLO - t)); MO.append(M)
    MIS['lancio, cm sopra la mano nel gioco'] = round(.125 * g * VOLO ** 2 * SCALA * 100, 1); return X, np.array(MO)
def na_s(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

CLIP = {'Mano_Riposo': riposo, 'Mano_Passo': passo, 'Mano_Tamburella': tamburella, 'Mano_Moneta': rolla}
SCARTATE = {'Mano_Sgranchisce': sgranchisce, 'Mano_Guarda': guarda, 'Mano_Lancia': lancia}
FATTE = {}
def calcola(*nomi):
    global D, K; D = globals().get('D') or Pelle(); K = globals().get('K') or Nocche(D)
    for n in nomi or CLIP: FATTE[n] = CLIP[n]()
    return {n: round((len(x) - 1) / FPS, 2) for n, (x, _) in FATTE.items()} | MIS
def guarda_clip(n, da=0, a=None, quante=16, colonne=4):
    X, M = FATTE[n]; a = a or (len(X) - 1) / FPS; q = [min(len(X) - 1, round((da + (a - da) * i / (quante - 1)) * FPS)) for i in range(quante)]; return foglio(n, [X[f] for f in q], colonne, None if M is None else [M[f].tolist() for f in q])

# ---------- dal calcolo ai file
MANO_UE = GIOCO + '/07_progetti/unreal/DamnCactus/Source/DamnCactus/MonetaPosti.inl'
def scrivi_azione(n, X):
    a = bpy.data.actions.get(n)
    if a: bpy.data.actions.remove(a)
    a = bpy.data.actions.new(n); a.use_fake_user = True; os_ = O['Ossa']; ad = os_.animation_data or os_.animation_data_create(); ad.action = a; Q = {o: ([], []) for o in NOMI}; f = np.arange(1, len(X) + 1, dtype='f4')
    for s in X:
        for o, (l, q) in posa(s).items():
            L, R = Q[o]
            if R and q.dot(R[-1]) < 0: q = -q
            L.append(l); R.append(q)
    for o, (L, R) in Q.items():
        for via, D_, k in (('location', L, 3), ('rotation_quaternion', R, 4)):
            if via == 'location' and o != 'hand_r': continue
            for i in range(k):
                fc = a.fcurve_ensure_for_datablock(os_, f'pose.bones["{o}"].{via}', index=i); fc.keyframe_points.add(len(X)); fc.keyframe_points.foreach_set('co', np.stack([f, np.array([v[i] for v in D_], 'f4')], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * len(X)); fc.update()
    a.use_frame_range = True; a.frame_start, a.frame_end = 1, len(X); a.use_cyclic = n in ('Mano_Riposo', 'Mano_Passo'); return len(X)
def posti_moneta():
    """Dove sta la moneta a ogni fotogramma, nello spazio di SK_Mano in Unreal (centimetri; x, -y, z del modello rispetto alla pinza)"""
    r = ['// Scritto da 07_progetti/blender/mano/riposo.py: dove sta la moneta, 60 fotogrammi al secondo, nello spazio di SK_Mano. Posizione (cm) e rotazione.', '// Non si modifica a mano.']
    for n in ('Moneta',):
        r.append(f'static const float Posti{n}[][7] = {{'); prima = None
        for M in FATTE['Mano_' + n][1]:
            M = np.array(M); p = (M[:3, 3] - PZ) * 100; q = Matrix(M.tolist()).to_quaternion()
            if prima and q.dot(prima) < 0: q = -q
            prima = q; r.append('\t{ ' + ', '.join(f'{v:.4f}f' for v in (p[0], -p[1], p[2], -q.x, q.y, -q.z, q.w)) + ' },')
        r.append('};')
    open(MANO_UE, 'w', encoding='utf-8', newline='\n').write('\n'.join(r) + '\n'); return len(r)
def tutto():
    """In mano_raccolta_v005.blend: calcola, scrive le azioni e la tabella della moneta, salva"""
    d = calcola(); bpy.context.scene.render.fps = FPS; d['fotogrammi'] = {n: scrivi_azione(n, X) for n, (X, _) in FATTE.items()}; d['righe moneta'] = posti_moneta(); d['unreal'] = per_unreal(); os_ = O['Ossa']; os_.animation_data.action = bpy.data.actions['Mano_Riposo']; bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 16 * FPS + 1; O['Moneta'].hide_render = True; O['Moneta'].hide_set(True); bpy.ops.wm.save_mainfile(); return d
def esporta():
    """In mano_unreal_v003.blend (centimetri): le azioni vengono da mano_raccolta_v005"""
    P = {'__file__': QUI + '/prepara_unreal.py', '__name__': 'pu'}; exec(open(QUI + '/prepara_unreal.py', encoding='utf-8').read(), P); sc = bpy.context.scene; os_ = O['Ossa']; os_.animation_data_create(); out = {}; sc.render.fps = FPS
    base_ = dict(use_selection=True, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', use_tspace=False, primary_bone_axis='Y', secondary_bone_axis='X')
    with bpy.data.libraries.load(QUI + '/mano_raccolta_v005.blend') as (da, a): a.actions = list(CLIP)
    for n in CLIP:
        a = [x for x in bpy.data.actions if x.name.startswith(n)][-1]
        for la in a.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path.endswith('location'):
                            for k in fc.keyframe_points: k.co.y *= 100; k.handle_left.y *= 100; k.handle_right.y *= 100
        for b in os_.pose.bones: b.matrix_basis = Matrix(); b.rotation_mode = 'QUATERNION'
        os_.animation_data.action = a; os_.animation_data.action_slot = a.slots[0]; sc.frame_start, sc.frame_end = 1, round(a.frame_end); sc.frame_set(1); P['solo'](os_); f = f"{P['ANI']}/A_{n}.fbx"
        bpy.ops.export_scene.fbx(filepath=f, object_types={'ARMATURE'}, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0, **base_); out[n] = os.path.getsize(f)
    moneta(); m = O['Moneta']; m.name = m.data.name = 'SM_Moneta'; uv = m.data.uv_layers.new(name='UVMap')
    for l in m.data.loops: c = m.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (.5 + c.x / RM * .5, .5 + c.y / RM * .5)
    m.data.transform(Matrix.Scale(100, 4)); P['solo'](m); d = GIOCO + '/02_modelli/props/moneta'; os.makedirs(d, exist_ok=True); bpy.ops.export_scene.fbx(filepath=d + '/SM_Moneta.fbx', object_types={'MESH'}, bake_anim=False, colors_type='SRGB', **base_); out['SM_Moneta'] = [round(x, 3) for x in m.dimensions]; return out
if bpy.app.background and 'mano_unreal' in bpy.data.filepath: print('ESPORTATE', json.dumps(esporta()))
