"""Mano del detenuto, manetta e catena: "argilla digitale".
Volumi morbidi (campi di distanza) fusi fra loro, poi incisi, poi trasformati in mesh con OpenVDB.
Si lancia nel Blender aperto:  ns = {"__file__": p}; exec(open(p).read(), ns); ns["scena"](); ns["mano"](4); ns["ferro"]()

MISURE: pixel del ritaglio 1080x1220 del concept (01_concept/props/mano_it01.png), y verso il basso, piu' una profondita' in pixel
(negativa = verso chi guarda). S metri per pixel: il palmo viene largo circa 9 cm.
FORME (viste nel concept):
  dita      salsicciotti gonfi, poco piu' stretti in punta, pieghe solo sul dorso delle nocche
  palmo     dorso liscio e pieno, bordo del mignolo dritto fino al polso
  moncone   rotondo alla manetta, si allarga e finisce quadrato con spigoli molto morbidi
  manetta   anello largo e spesso, bordo smussato; asse inclinato verso chi guarda
  catena    tre maglie tonde e grosse, l'ultima spezzata in basso
POSA: la mesh nasce APERTA e rilassata, con le dita staccate, per il rig. Palmo, moncone e manetta stanno dove li mostra
  il concept; lunghezze e grossezze delle dita vengono dalla pinza del concept (PINZA). posa_concept() la rifa' con le ossa.
VERSO: camera del concept lungo +Y; mano destra vista dal dorso, pollice in basso a sinistra."""
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix

QUI = os.path.dirname(os.path.abspath(__file__))
S = 0.0003
BASSO = 0.0            # angolo della manetta che guarda in basso, calcolato in ferro()
CX, CY = 540.0, 610.0
OSSO = np.float32

POLSO = (572, 628, 62)
# Articolazioni nella pinza del concept: nocca, falange, falangina, punta (px, py, profondita', raggio)
# Grossezze volute dall'utente (2026-12-23): piu' magre del concept, pollice compreso; attaccature larghe, niente pelle fra le dita.
PINZA = {
    "index":  [(340, 360, -6, 52), (184, 316, 62, 53), (122, 352, 96, 49), (102, 415, 120, 43)],
    "middle": [(395, 298, 48, 50), (278, 187, 100, 52), (198, 164, 138, 48), (138, 163, 160, 42)],
    "ring":   [(446, 264, 113, 46), (352, 143, 152, 48), (282, 124, 184, 44), (236, 122, 204, 38)],
    "pinky":  [(493, 258, 181, 42), (424, 126, 206, 43), (392, 90, 222, 40), (364, 68, 232, 35)],
    "thumb":  [(385, 592, 62, 66), (262, 566, 80, 56), (182, 530, 100, 50), (122, 483, 120, 44)],
}


def _v(p): return Vector((p[0], p[2], p[1]))              # (px, profondita', py)
AVANTI = (sum((_v(PINZA[k][0]) for k in ("index", "middle", "ring", "pinky")), Vector()) / 4 - _v(POLSO)).normalized()
LARGO = _v(PINZA["pinky"][0]) - _v(PINZA["index"][0]); LARGO = (LARGO - AVANTI * LARGO.dot(AVANTI)).normalized()   # verso il mignolo
DORSO = AVANTI.cross(LARGO); DORSO = DORSO if DORSO.y < 0 else -DORSO
APERTURA = {"index": -15, "middle": -3, "ring": 9, "pinky": 22}      # gradi fra le dita a riposo
CURVA = {"index": (6, 12, 8), "middle": (8, 13, 8), "ring": (10, 14, 9), "pinky": (12, 14, 9)}


# v010 (2026-12-24, l'utente: "alla base delle dita sembra che fuoriescano delle ossa", unghie, pollice)
RADICE = {"index": .90, "middle": .88, "ring": .92, "pinky": .98, "thumb": 1.0}      # attaccatura del dito, piu' sottile: non sporge dal dorso
TORSIONE = 42      # gradi: il pollice nasce gia' girato, polpastrello verso l'indice. Nessuna torsione della pelle nelle clip


def riposo():
    """Le stesse lunghezze della pinza, ma dita distese: {dito: ([punti], [dorso di ogni falange])}"""
    fuori = {}
    for nome, p in PINZA.items():
        lun = [(_v(b) - _v(a)).length for a, b in zip(p, p[1:])]
        if nome == "thumb":
            d = (AVANTI * 0.62 - LARGO * 0.62 - DORSO * 0.42).normalized(); su = (-LARGO * 0.62 + DORSO * 0.75 - AVANTI * 0.15); piega = (0, -8, 14); su = (su - d.normalized() * su.dot(d)).normalized(); su = Matrix.Rotation(math.radians(TORSIONE), 3, d) @ su
        else:
            t = math.radians(APERTURA[nome]); d = AVANTI * math.cos(t) + LARGO * math.sin(t); su = DORSO; piega = CURVA[nome]
        su = (su - d * su.dot(d)).normalized(); q = [_v(p[0])]; dorsi = []
        for l, g in zip(lun, piega):
            R = Matrix.Rotation(math.radians(g), 3, d.cross(-su)); d = R @ d; su = R @ su; q.append(q[-1] + d * l); dorsi.append(su.copy())
        fuori[nome] = (q, dorsi, [x[3] * (RADICE[nome] if i == 0 else 1) for i, x in enumerate(p)])
    return fuori


ASSE = Vector((0.77, -0.45, 0.445)).normalized()      # px, profondita', py: verso il moncone
PALMO = [  # da polso alla base delle dita (si ferma PRIMA delle nocche: e' cio' che tiene staccate le dita), raggi
    ((540, 612, 45), (372, 412, 18), 114, 64), ((548, 600, 60), (418, 358, 62), 116, 60),
    ((556, 592, 80), (464, 326, 116), 110, 56), ((562, 590, 95), (508, 318, 170), 98, 50),
    ((545, 625, 50), (385, 592, 64), 108, 68), ((384, 430, 26), (400, 575, 55), 66, 70),
    ((425, 460, 60), (435, 545, 62), 98, 108), ((478, 440, 110), (515, 540, 85), 86, 98),
]
# incisioni disegnate sul concept: (punti, raggio, profondita' di taglio)
PIEGHE = [
    ([(415, 369), (455, 390), (495, 411)], 4.5, 5), ([(481, 330), (474, 385), (460, 445)], 3.5, 4),
    ([(262, 610), (288, 604), (312, 600)], 4, 4), ([(280, 600), (292, 612), (308, 626)], 3.5, 3.5),
    ([(745, 598), (752, 640), (760, 685)], 5, 5.5), ([(808, 636), (810, 675), (806, 722)], 5, 5.5), ([(735, 620), (800, 638), (880, 666)], 3.5, 4),
    ([(918, 836), (955, 826), (998, 802)], 5, 5.5), ([(935, 832), (965, 828), (995, 818)], 3.5, 4),
]


def mondo(p):
    return Vector(((p[0] - CX) * S, p[2] * S, (CY - p[1]) * S))


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


class Campo:
    """Griglia regolare in (px, prof, py); ogni forma e' una distanza in pixel."""
    def __init__(s, passo):
        s.passo = passo
        s.min = np.array([10, -330, -110], OSSO); s.max = np.array([1100, 430, 1040], OSSO)
        n = np.ceil((s.max - s.min) / passo).astype(int) + 1
        s.x = (s.min[0] + passo * np.arange(n[0], dtype=OSSO))[:, None, None]
        s.y = (s.min[1] + passo * np.arange(n[1], dtype=OSSO))[None, :, None]
        s.z = (s.min[2] + passo * np.arange(n[2], dtype=OSSO))[None, None, :]

    def riquadro(s, punti, margine):
        """La stessa griglia, ristretta attorno ad alcuni punti (px, prof, py)."""
        p = np.array([tuple(q) for q in punti], OSSO); n = (s.x.size, s.y.size, s.z.size)
        a = np.clip(np.floor((p.min(0) - margine - s.min) / s.passo).astype(int), 0, None); b = np.minimum(np.ceil((p.max(0) + margine - s.min) / s.passo).astype(int) + 1, n)
        t = object.__new__(Campo); t.passo = s.passo; t.min, t.max = s.min, s.max
        t.x, t.y, t.z = s.x[a[0]:b[0]], s.y[:, a[1]:b[1]], s.z[:, :, a[2]:b[2]]
        return t, (slice(a[0], b[0]), slice(a[1], b[1]), slice(a[2], b[2]))

    def riquadro_di(s, sl, g, punti, margine):
        t, s2 = g.riquadro(punti, margine); rel = []
        for k, (a, b) in enumerate(zip(sl, s2)): rel.append(slice(max(b.start, a.start) - a.start, max(min(b.stop, a.stop) - a.start, 0)))
        t.x, t.y, t.z = s.x[rel[0]], s.y[:, rel[1]], s.z[:, :, rel[2]]
        return t, lambda arr: arr[rel[0], rel[1], rel[2]]

    def cono(s, a, b, ra, rb, piatto=1.0):
        a, b = (np.array((p[0], p[2], p[1]), OSSO) for p in (a, b))
        ab = b - a; q = float(ab @ ab) or 1.0
        x, y, z = s.x - a[0], s.y - a[1], s.z - a[2]
        t = np.clip((x * ab[0] + y * ab[1] + z * ab[2]) / q, 0, 1)
        x, y, z = x - t * ab[0], y - t * ab[1], z - t * ab[2]
        q = x * x + y * y + z * z
        if piatto != 1.0: q = q + (x * DORSO.x + y * DORSO.y + z * DORSO.z) ** 2 * (1 / piatto ** 2 - 1)     # palmo piu' sottile fra dorso e palma
        return np.sqrt(q) - (ra + (rb - ra) * t)

    def dito(s, q, dorsi, r):
        """Tre falangi, con i polpastrelli un po' pieni dal lato del palmo."""
        d = None
        for i in range(3):
            a, b = q[i], q[i + 1]; c = s.cono((a.x, a.z, a.y), (b.x, b.z, b.y), r[i], r[i + 1]); d = c if d is None else smin(d, c, 10)
            m = a.lerp(b, 0.5 if i < 2 else 0.62) - dorsi[i] * r[i + 1] * 0.2; k = (m.x, m.z, m.y)
            d = smin(d, s.cono(k, k, r[i + 1] * 0.93, r[i + 1] * 0.93), 16)
        return d

    def in_terna(s, centro, ex, ey, ez):
        x, y, z = s.x - centro[0], s.y - centro[2], s.z - centro[1]
        return tuple(x * float(e[0]) + y * float(e[1]) + z * float(e[2]) for e in (ex, ey, ez))

    def superficie(s, d, px, py):
        """Prima superficie incontrata guardando dalla camera (raggi paralleli)."""
        i = int(round((px - s.min[0]) / s.passo)); k = int(round((py - s.min[2]) / s.passo))
        c = d[i, :, k]; j = np.argmax(c < 0)
        if not (c < 0).any() or j == 0: return None
        f = c[j - 1] / (c[j - 1] - c[j])
        return float(s.min[1] + s.passo * (j - 1 + f))

    def mesh(s, d, nome, mat):
        import openvdb as vdb
        g = vdb.FloatGrid(float(s.passo * 4)); g.copyFromArray(np.clip(d, -4 * s.passo, 4 * s.passo).astype(np.float32))
        v, q = g.convertToQuads()
        v = v * s.passo + s.min
        co = np.empty_like(v); co[:, 0] = (v[:, 0] - CX) * S; co[:, 1] = v[:, 1] * S; co[:, 2] = (CY - v[:, 2]) * S
        return oggetto(nome, co, q, mat)


def oggetto(nome, v, f, mat):
    o = bpy.data.objects.get(nome)
    me = bpy.data.meshes.new(nome)
    me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist() if not isinstance(f, list) else f); me.update()
    if o: vecchia = o.data; o.data = me; bpy.data.meshes.remove(vecchia)
    else: o = bpy.data.objects.new(nome, me); bpy.data.collections["Mano"].objects.link(o)
    import bmesh
    b = bmesh.new(); b.from_mesh(me)
    if len(b.faces) > 20000:                                   # schegge della griglia: resta solo il pezzo grande (le unghie sono cinque)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-6)
        visti, isole = set(), []
        for v0 in b.verts:
            if v0 in visti: continue
            pila, isola = [v0], []; visti.add(v0)
            while pila:
                x = pila.pop(); isola.append(x)
                for e in x.link_edges:
                    y = e.other_vert(x)
                    if y not in visti: visti.add(y); pila.append(y)
            isole.append(isola)
        m = max(map(len, isole)); bmesh.ops.delete(b, geom=[x for i in isole if len(i) < m * 0.2 for x in i], context='VERTS')
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.clear(); me.materials.append(mat); me.update()
    return o


def materiale(nome, colore, ruvido, metallo=0.0, sotto=0.0):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*colore, 1); b.inputs["Roughness"].default_value = ruvido; b.inputs["Metallic"].default_value = metallo
    b.inputs["Subsurface Weight"].default_value = sotto; b.inputs["Subsurface Radius"].default_value = (1, 0.3, 0.15); b.inputs["Subsurface Scale"].default_value = 0.012
    m.diffuse_color = (*colore, 1); m.metallic = metallo; m.roughness = ruvido
    return m


def usura(m, macchia, soglia, scala, rilievo, graffi=False, ruv=(0.3, 0.7)):
    """Macchie, rilievo fine e graffi sopra il colore base del materiale."""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for n in [n for n in nt.nodes if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL')]: nt.nodes.remove(n)
    N = nt.nodes.new; L = nt.links.new; co = N('ShaderNodeTexCoord').outputs['Object']; base = tuple(b.inputs['Base Color'].default_value)
    def rumore(sc, det):
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L(co, n.inputs['Vector']); return n.outputs[0]
    def rampa(v, a, c, da=0.0, ad=1.0):
        n = N('ShaderNodeMapRange'); L(v, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = c; n.inputs[3].default_value = da; n.inputs[4].default_value = ad; return n.outputs[0]
    mac = rampa(rumore(scala, 6), soglia, soglia + 0.12)
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mac, mx.inputs[0]); mx.inputs[6].default_value = base; mx.inputs[7].default_value = (*macchia, 1); L(mx.outputs[2], b.inputs['Base Color'])
    ro = N('ShaderNodeMath'); ro.operation = 'ADD'; L(rampa(rumore(scala * 2.5, 5), 0.35, 0.65, *ruv), ro.inputs[0]); L(rampa(mac, 0, 1, 0, 0.15), ro.inputs[1]); L(ro.outputs[0], b.inputs['Roughness'])
    if b.inputs['Metallic'].default_value > 0: L(rampa(mac, 0, 1, b.inputs['Metallic'].default_value, 0.45), b.inputs['Metallic'])
    h = rampa(rumore(scala * 6, 8), 0, 1)
    if graffi:
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (30, 400, 90); mp.inputs['Rotation'].default_value = (0.4, 0.9, 0.3); L(co, mp.inputs[0])
        g = N('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 1; g.inputs['Detail'].default_value = 2; L(mp.outputs[0], g.inputs['Vector'])
        so = N('ShaderNodeMath'); so.operation = 'SUBTRACT'; L(h, so.inputs[0]); L(rampa(g.outputs[0], 0.62, 0.7, 0, 0.5), so.inputs[1]); h = so.outputs[0]
    bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = rilievo; bu.inputs['Distance'].default_value = 0.0008; L(h, bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])


def scena():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    c = bpy.data.collections.get("Mano") or bpy.data.collections.new("Mano")
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    sc = bpy.context.scene; sc.unit_settings.length_unit = 'CENTIMETERS'
    cam = bpy.data.objects.new("Camera_concept", bpy.data.cameras.new("Camera_concept")); sc.collection.objects.link(cam)
    dist = 1.3; cam.location = (0, -dist, 0); cam.rotation_euler = (math.pi / 2, 0, 0)
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; cam.data.lens = 24 * dist / (1220 * S); cam.data.clip_start = 0.01
    im = bpy.data.images.load(os.path.normpath(os.path.join(QUI, "../../../01_concept/props/mano_it01.png")), check_existing=True)
    cam.data.show_background_images = True; bg = cam.data.background_images.new(); bg.image = im; bg.alpha = 0.5; bg.display_depth = 'BACK'
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1080, 1220
    e = bpy.data.objects.new("Riferimento", None); e.empty_display_type = 'IMAGE'; e.data = im; e.empty_display_size = 1220 * S; e.empty_image_depth = 'BACK'
    e.location = (-0.36, 0.1, 0); e.rotation_euler = (math.pi / 2, 0, 0); c.objects.link(e)
    for nome, rot, en, col, ang in (("Sole", (math.radians(48), math.radians(-12), math.radians(-28)), 4.0, (1, 0.93, 0.82), 1), ("Rimbalzo", (math.radians(150), 0, math.radians(20)), 1.0, (1, 0.62, 0.33), 60)):
        l = bpy.data.lights.new(nome, 'SUN'); l.energy = en; l.color = col; l.angle = math.radians(ang)
        lo = bpy.data.objects.new(nome, l); lo.rotation_euler = rot; sc.collection.objects.link(lo)
    w = sc.world or bpy.data.worlds.new("Cielo"); sc.world = w; w.use_nodes = True
    n = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if n:
        nt = w.node_tree; g = nt.nodes.new('ShaderNodeTexGradient'); m = nt.nodes.new('ShaderNodeMapping'); t = nt.nodes.new('ShaderNodeTexCoord'); c2 = nt.nodes.new('ShaderNodeValToRGB')
        m.inputs['Rotation'].default_value = (0, math.radians(90), 0); m.inputs['Location'].default_value = (0.5, 0, 0); m.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
        r_ = c2.color_ramp; r_.elements[0].position = 0.46; r_.elements[0].color = (0.75, 0.33, 0.1, 1); r_.elements[1].position = 0.54; r_.elements[1].color = (0.12, 0.3, 0.85, 1)
        nt.links.new(t.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], c2.inputs[0]); nt.links.new(c2.outputs[0], n.inputs[0]); n.inputs[1].default_value = 0.8
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else sc.render.engine
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    for a in bpy.context.window_manager.windows[0].screen.areas:
        if a.type == 'VIEW_3D':
            v = a.spaces[0]; v.shading.type = 'MATERIAL'; v.shading.use_scene_lights = True; v.shading.use_scene_world = True; v.overlay.show_floor = False; v.overlay.show_axis_x = v.overlay.show_axis_y = False
            v.clip_start = 0.001; r = v.region_3d; r.view_perspective = 'PERSP'; r.view_location = (-0.13, 0, 0); r.view_distance = 0.75
            r.view_rotation = (Matrix.Rotation(math.radians(8), 3, 'Z') @ Matrix.Rotation(math.radians(82), 3, 'X')).to_quaternion()


def mano(passo=4, dettagli=True):
    g = Campo(passo)
    # palmo: metacarpi appiattiti, fusi larghi
    palmo = None
    for a, b, ra, rb in PALMO:
        c = g.cono(a, b, ra, rb, 0.8); palmo = c if palmo is None else smin(palmo, c, 52)
    # moncone: sezione che passa da tonda a quadrata lungo l'asse
    ax = np.array((ASSE.x, ASSE.y, ASSE.z)); eu = np.array((ASSE.z, 0, -ASSE.x)); eu /= np.linalg.norm(eu); ev = np.cross(ax, eu)
    a, u, v = g.in_terna(POLSO, ax, eu, ev)
    t = np.clip((a - 130) / 330, 0, 1); ru = 137 + 60 * t; rv = 122 + 54 * t; n = 2.1 + 1.8 * t
    sez = ((np.abs(u / ru) ** n + np.abs(v / rv) ** n + 1e-6) ** (1 / n) - 1) * np.minimum(ru, rv)
    del t, ru, rv, n
    moncone = smax(smax(sez, a - 464 + 9 * ((u / 190) ** 2 + (v / 170) ** 2), 78), -a - 60, 60); del sez, a, u, v
    base = smin(palmo, moncone, 60); del palmo, moncone
    # ogni dito continua sotto la pelle del dorso e affonda piano verso il polso: la nocca nasce dal palmo, non ci sta appoggiata sopra
    for nome, (q, dorsi, rr) in riposo().items():
        if nome == "thumb": continue
        ind = (q[0] - _v(POLSO)).normalized(); a = q[0] - ind * 26 - DORSO * 3; b = q[0] - ind * 190 - DORSO * 40; t, sl = g.riquadro([a, b], 170)
        base[sl] = smin(base[sl], t.cono((a.x, a.z, a.y), (b.x, b.z, b.y), rr[0] * .97, rr[0] * .72), 46)
    # dita: ognuna morbida verso il palmo, ma netta contro la vicina
    d = base.copy(); pelle = materiale("Pelle", (0.78, 0.17, 0.035), 0.45, 0, 0.2); dita = riposo(); campi = {}; usura(pelle, (0.66, 0.10, 0.03), 0.5, 11, 0.10, False, (0.4, 0.52))
    for nome, (q, dorsi, rr) in dita.items():
        t, sl = g.riquadro(q, 150); f = t.dito(q, dorsi, rr); campi[nome] = (t, sl, f)
        k = 62
        if nome != "thumb":
            # l'attaccatura e' morbida sopra e sotto, netto solo di lato, contro le dita vicine
            a0 = (q[1] - q[0]).normalized(); lat = np.abs(t.in_terna((q[0].x, q[0].z, q[0].y), a0.cross(dorsi[0]).normalized(), a0, dorsi[0])[0]); w = np.clip((lat / rr[0] - .35) / .65, 0, 1); w = w * w * (3 - 2 * w); k = 44 - 20 * w
        d[sl] = np.minimum(d[sl], smin(base[sl], f, k))
    del base
    # un passaggio di "pennello liscia" sulle attaccature, solo dal lato del dorso
    def sfuma(a, sig):
        n = max(1, int(round(3 * sig / passo))); w = np.exp(-.5 * (np.arange(-n, n + 1) * passo / sig) ** 2).astype(OSSO); w /= w.sum()
        for ax_ in range(3):
            p = np.pad(a, [(n, n) if i == ax_ else (0, 0) for i in range(3)], mode='edge'); fuori = np.zeros_like(a)
            for i, x in enumerate(w): fuori += x * np.take(p, range(i, i + a.shape[ax_]), axis=ax_)
            a = fuori
        return a
    for nome, (q, dorsi, rr) in dita.items():
        if nome == "thumb": continue
        ind = (q[0] - _v(POLSO)).normalized(); c = q[0] - ind * 24 + DORSO * rr[0] * .95; t, sl = g.riquadro([c], 95)
        w = np.clip(1 - np.sqrt((t.x - c.x) ** 2 + (t.y - c.y) ** 2 + (t.z - c.z) ** 2) / 88, 0, 1); w = np.clip(w * 1.7, 0, 1); w = w * w * (3 - 2 * w); loc = d[sl].copy(); d[sl] = loc + (sfuma(loc, 17) - loc) * w
    if dettagli:
        lisc = d.copy(); ung = np.full_like(d, 50)
        for nome, (q, dorsi, rr) in dita.items():
            t, sl, f = campi[nome]; loc = d[sl]; dir3 = (q[3] - q[2]).normalized(); n3 = dorsi[2]
            # unghia: incassata sul dorso della punta
            la = rr[3] * 0.62; lu = rr[3] * (1.00 if nome == "thumb" else 0.90)
            c = q[3] + dir3 * rr[3] * 0.10 + n3 * rr[3] * 0.92; nn = (n3 * 0.97 + dir3 * 0.24).normalized(); vv = (dir3 - nn * nn.dot(dir3)).normalized(); ll = nn.cross(vv)
            a, b, h = t.in_terna((c.x, c.z, c.y), vv, ll, nn)
            largo = la * (1 + 0.10 * np.clip(a / lu, -1, 1))            # un po' piu' stretta alla radice
            s_ = np.maximum(((np.abs(a / lu) ** 3 + np.abs(b / largo) ** 3 + 1e-6) ** (1 / 3) - 1) * la, np.abs(h) - 0.8 * rr[3])
            loc = smax(loc, -np.maximum(s_ - 1.5, -(f + 4.5)), 5); ung[sl] = np.minimum(ung[sl], smax(f - 0.6, s_, 6))      # incassata appena, bordo morbido: niente solco nero attorno
            # pieghe: due archi sul dorso della nocca, uno sull'ultima; solchi dal lato palmo dove il dito si piega
            for i, archi in (((2, ((-7, 34, 4, 3.6), (8, 24, 3.2, 2.8))),) if nome == "thumb" else ((1, ((-8, 26, 3.6, 3), (7, 38, 4.4, 4))), (2, ((0, 28, 3.4, 3),)))):
                u = (q[i] - q[i - 1]).normalized() + (q[i + 1] - q[i]).normalized(); u.normalize(); su = (dorsi[i - 1] + dorsi[i]).normalized(); lat = u.cross(su)
                for off, amp, rg, giu in archi + ((0, -48, 4.5, 4),):
                    verso = 1 if amp > 0 else -1; pt = []
                    for w in range(7):
                        an = math.radians(abs(amp) * (w / 3 - 1)); pt.append(q[i] + u * (off + (4 if off < 0 else -4) * (w / 3 - 1) ** 2 * (verso > 0)) + (su * verso * math.cos(an) + lat * math.sin(an)) * (rr[i] * (1.0 if verso > 0 else 1.12) + rg - giu))
                    t2, s2 = t.riquadro_di(sl, g, pt, 30); solco = None
                    for w in range(6):
                        a, b = pt[w], pt[w + 1]; ra, rb = (rg * (0.35 + 0.65 * math.sin(math.pi * k / 6)) for k in (w, w + 1))
                        c = t2.cono((a.x, a.z, a.y), (b.x, b.z, b.y), ra, rb); solco = c if solco is None else np.minimum(solco, c)
                    loc2 = s2(loc); loc2[...] = smax(loc2, -solco, 7)
            d[sl] = loc
        for punti, rg, giu in PIEGHE:
            tre = []
            fitti = []
            for (x0, y0), (x1, y1) in zip(punti, punti[1:]):
                m = max(1, int(math.hypot(x1 - x0, y1 - y0) / 10)); fitti += [(x0 + (x1 - x0) * k / m, y0 + (y1 - y0) * k / m) for k in range(m)]
            for px, py in fitti + [punti[-1]]:
                y = g.superficie(lisc, px, py)
                if y is not None: tre.append((px, py, y - rg + giu))
            if len(tre) < 2: continue
            t, sl = g.riquadro([(p[0], p[2], p[1]) for p in tre], 30); solco = None
            for i, (p, q) in enumerate(zip(tre, tre[1:])):
                ra, rb = (rg * (0.3 + 0.7 * math.sin(math.pi * k / (len(tre) - 1)) ** 0.6) for k in (i, i + 1))
                c = t.cono(p, q, ra, rb); solco = c if solco is None else np.minimum(solco, c)
            d[sl] = smax(d[sl], -solco, 6)
        g.mesh(ung, "Unghie", materiale("Unghia", (0.78, 0.33, 0.17), 0.33, 0, 0.15))
    o = g.mesh(d, "Mano", pelle)
    for x in ("Mano", "Unghie"):
        x = bpy.data.objects.get(x)
        if x and not x.modifiers: s = x.modifiers.new("Liscia", 'SMOOTH'); s.factor = 0.5; s.iterations = 2
    return len(o.data.polygons)


def anello_catena(nome, centro, largo, alto, filo, giro, aperto=False, mat=None):
    """Maglia: percorso a stadio con filo tondo; aperto = spezzata in basso."""
    r = largo / 2 - filo; h = alto / 2 - filo - r; p = []
    for i in range(17): t = math.pi * i / 16; p.append((math.cos(t) * r, h + math.sin(t) * r))
    for i in range(17): t = math.pi + math.pi * i / 16; p.append((math.cos(t) * r, -h + math.sin(t) * r))
    if aperto: p = p[21 + 8:] + p[:21]                        # manca il fondo
    c = bpy.data.curves.new(nome, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = filo * S; c.bevel_resolution = 5; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(p) - 1); s.use_cyclic_u = not aperto
    R = Matrix.Rotation(math.radians(giro), 3, 'Z')
    for q, (x, z) in zip(s.points, p): q.co = (*(mondo(centro) + R @ Vector((x * S, 0, z * S))), 1)
    for (x, z) in ((-r, -h * 0.35), (r, h * 0.3)):             # saldature: un cordone sul filo
        w = c.splines.new('POLY'); w.points.add(4)
        for q, (dz, k) in zip(w.points, ((-8, 0.95), (-4, 1.07), (0, 1.11), (4, 1.07), (8, 0.95))): q.co = (*(mondo(centro) + R @ Vector((x * S, 0, (z + dz) * S))), 1); q.radius = k
    c.materials.append(mat); o = bpy.data.objects.get(nome)
    if o: bpy.data.objects.remove(o)
    o = bpy.data.objects.new(nome, c); bpy.data.collections["Mano"].objects.link(o)
    return o


def ferro():
    acc = materiale("Acciaio", (0.33, 0.35, 0.39), 0.38, 1.0); rug = materiale("Ruggine", (0.15, 0.085, 0.07), 0.6, 0.75)
    usura(acc, (0.17, 0.10, 0.075), 0.50, 34, 0.45, True, (0.42, 0.66)); usura(rug, (0.25, 0.075, 0.03), 0.5, 45, 0.6, False, (0.45, 0.75))
    # manetta: profilo rettangolare smussato, tornito attorno all'asse del polso
    c0 = Vector(POLSO[:1] + (POLSO[2],) + (POLSO[1],))       # px, prof, py
    a = ASSE; u = Vector((a.z, 0, -a.x)).normalized(); v = a.cross(u)
    global BASSO; BASSO = max((2 * math.pi * i / 360 for i in range(360)), key=lambda t: (u * math.cos(t) + v * math.sin(t)).z)
    ri, re, l0, l1, b = 160, 204, -4, 178, 11
    prof = [(ri, l0 + b), (ri + b * .3, l0 + b * .3), (ri + b, l0), (re - b, l0), (re - b * .3, l0 + b * .3), (re, l0 + b), (re, l1 - b), (re - b * .3, l1 - b * .3), (re - b, l1), (ri + b, l1), (ri + b * .3, l1 - b * .3), (ri, l1 - b)]
    N, M = 192, len(prof); vs, fs = [], []
    colpi = [(2.2, 175, 0.10, 9), (1.75, 20, 0.07, 7), (2.75, 178, 0.06, 6), (3.6, 172, 0.08, 7), (3.1, 60, 0.12, 4), (4.3, 0, 0.09, 6)]
    for i in range(N):
        t = 2 * math.pi * i / N
        for r, l in prof:
            if r > 185: r -= sum(g_ * math.exp(-((t - t_) / w_) ** 2 - ((l - l_) / 28) ** 2) for t_, l_, w_, g_ in colpi) + 1.2 * math.sin(3 * t + 1) + 0.8 * math.sin(7 * t)
            q = c0 + a * l + u * (math.cos(t) * r) + v * (math.sin(t) * r * 0.97); vs.append(mondo((q.x, q.z, q.y)))
    for i in range(N):
        for j in range(M): fs.append([i * M + j, i * M + (j + 1) % M, ((i + 1) % N) * M + (j + 1) % M, ((i + 1) % N) * M + j])
    oggetto("Manetta", [tuple(q) for q in vs], fs, acc)
    # cerniera: due guance e un perno, sul lato basso
    def sul_bordo(t, r, l): q = c0 + a * l + u * (math.cos(t) * r) + v * (math.sin(t) * r * 0.97); return mondo((q.x, q.z, q.y))
    def filo(nome, tratti, rag):
        c = bpy.data.curves.new(nome, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = rag * S; c.bevel_resolution = 5; c.use_fill_caps = True
        for tr in tratti:
            sp = c.splines.new('POLY'); sp.points.add(len(tr) - 1)
            for q, (p, k) in zip(sp.points, tr): q.co = (*p, 1); q.radius = k
        c.materials.append(acc); x = bpy.data.objects.get(nome)
        if x: bpy.data.objects.remove(x)
        bpy.data.collections["Mano"].objects.link(bpy.data.objects.new(nome, c))
    T = BASSO + (0.62 if (v * math.cos(BASSO) - u * math.sin(BASSO)).y > 0 else -0.62)      # cerniera sul lato nascosto
    filo("Cerniera", [[(sul_bordo(T, 200, l), k) for l, k in ((la, 0.8), (la + 4, 1), (lb - 4, 1), (lb, 0.8))] for la, lb in ((12, 58), (62, 112), (116, 162))], 17)
    LC = 30
    filo("Occhiello", [[(sul_bordo(BASSO + math.cos(w) * 0.19, 190 + 46 * math.sin(w), LC), 1) for w in [math.pi * n / 14 for n in range(15)]]], 10)
    p = c0 + a * LC + u * (math.cos(BASSO) * 197) + v * (math.sin(BASSO) * 197 * 0.97)
    x, y, pr = p.x, p.z, p.y
    anello_catena("Maglia_1", (x - 2, y + 57, pr), 102, 118, 18, 8, False, rug)
    anello_catena("Maglia_2", (x - 6, y + 153, pr), 98, 190, 19, 62, False, rug)
    anello_catena("Maglia_3", (x - 4, y + 279, pr), 118, 185, 19, 10, True, rug)


def scheletro():
    """Ossa con i nomi del manichino di Unreal e pesi calcolati dalle stesse formule con cui e' nata la mano."""
    for n in ("Ossa",):
        x = bpy.data.objects.get(n)
        if x: bpy.data.objects.remove(x)
    ar = bpy.data.armatures.new("Ossa"); o = bpy.data.objects.new("Ossa", ar); bpy.data.collections["Mano"].objects.link(o); o.show_in_front = True; ar.display_type = 'STICK'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    W = lambda q: mondo((q.x, q.z, q.y)); D = lambda q: Vector((q.x, q.y, -q.z))      # punto e direzione in Blender
    h = ar.edit_bones.new("hand_r"); h.head = W(_v(POLSO)); h.tail = W(_v(POLSO) + AVANTI * 200); h.align_roll(D(DORSO)); dita = riposo()
    for nome, (q, dorsi, _) in dita.items():
        pa = h
        for i in range(3):
            b = ar.edit_bones.new(f"{nome}_0{i + 1}_r"); b.head = W(q[i]); b.tail = W(q[i + 1]); b.align_roll(D(dorsi[i])); b.parent = pa; b.use_connect = i > 0; pa = b
    bpy.ops.object.mode_set(mode='OBJECT')
    sm = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
    for nome_o in ("Mano", "Unghie"):
        x = bpy.data.objects.get(nome_o)
        if not x: continue
        n = len(x.data.vertices); co = np.empty(n * 3); x.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        P = np.stack([co[:, 0] / S + CX, co[:, 1] / S, CY - co[:, 2] / S], 1)
        dist, pesi = {}, {}
        for nome, (q, dorsi, rr) in dita.items():
            m = np.full(n, 1e9); a = []
            for i in range(3):
                A, B = np.array(q[i]), np.array(q[i + 1]); t = np.clip((P - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); m = np.minimum(m, np.linalg.norm(P - A - t[:, None] * (B - A), axis=1) - (rr[i] + (rr[i + 1] - rr[i]) * t))
                u = (q[i + 1] - q[i]).normalized() + ((q[i] - q[i - 1]).normalized() if i else (AVANTI if nome != "thumb" else (q[1] - q[0]).normalized())); u.normalize()
                l = rr[i] * ((1.15 if nome != "thumb" else 0.9) if i == 0 else 0.50); a.append(sm(((P - A) @ np.array(u) + l * (0.55 if i == 0 else 1)) / (2 * l)))
            dist[nome] = m; pesi[nome] = (a[0] * (1 - a[1]), a[0] * a[1] * (1 - a[2]), a[0] * a[1] * a[2])
        E = np.stack([np.exp(-np.clip(dist[k], -60, 400) / 9) for k in dita], 1); E /= E.sum(1, keepdims=True)
        x.vertex_groups.clear(); tot = np.zeros(n); G = {}
        for j, k in enumerate(dita):
            lontano = sm(1 - (dist[k] - 25) / 45)                 # la pelle del palmo lontana dal dito non lo segue
            for i in range(3): G[f"{k}_0{i + 1}_r"] = E[:, j] * pesi[k][i] * lontano; tot += G[f"{k}_0{i + 1}_r"]
        G["hand_r"] = 1 - tot
        # al massimo 4 ossa per vertice, come in Unreal
        nomi = list(G); M = np.stack([G[k] for k in nomi], 1); s4 = np.sort(M, 1)[:, -4:-3]; M[M < np.maximum(s4, 0.004)] = 0; M /= M.sum(1, keepdims=True)
        for j, k in enumerate(nomi):
            vg = x.vertex_groups.new(name=k); w = np.round(M[:, j], 2)
            for val in np.unique(w[w > 0]): vg.add(np.nonzero(w == val)[0].tolist(), float(val), 'REPLACE')
        md = x.modifiers.get("Ossa") or x.modifiers.new("Ossa", 'ARMATURE'); md.object = o; x.parent = o
    return n


# gradi di chiusura per falange (secondo numero: rotazione di lato); servono a collaudare le pieghe
PRESE = {
    "manico": {"index": ((52, 12), 62, 38), "middle": ((58, 3), 64, 40), "ring": ((60, -6), 64, 40), "pinky": ((62, -15), 60, 38), "thumb": ((20, -22), 22, 28)},
    "pugno": {"index": ((78, 14), 88, 55), "middle": ((80, 4), 90, 58), "ring": ((82, -7), 90, 58), "pinky": ((84, -18), 88, 55), "thumb": ((30, -32), 34, 45)},
}


def posa(nome=None):
    """None = aperta; "pinza" = la presa del concept, ricavata dai punti di PINZA."""
    o = bpy.data.objects["Ossa"]
    for b in o.pose.bones: b.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    if nome in PRESE:
        for k, g in PRESE[nome].items():
            for i, x in enumerate(g):
                gr, lato = x if isinstance(x, tuple) else (x, 0)
                b = o.pose.bones[f"{k}_0{i + 1}_r"]; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (Matrix.Rotation(math.radians(lato), 3, 'Z') @ Matrix.Rotation(math.radians(-gr), 3, 'X')).to_quaternion()
        bpy.context.view_layer.update(); return
    if nome != "pinza": return
    D = lambda q: Vector((q.x, q.y, -q.z)).normalized(); W = lambda q: mondo((q.x, q.z, q.y)); dita = riposo()
    for k, p in PINZA.items():
        q = dita[k][0]; R = Matrix.Identity(3)
        for i in range(3):
            ora = R @ D(q[i + 1] - q[i]); vuole = D(_v(p[i + 1]) - _v(p[i])); R = ora.rotation_difference(vuole).to_matrix() @ R
            b = o.pose.bones[f"{k}_0{i + 1}_r"]; m = (R @ b.bone.matrix_local.to_3x3()).to_4x4(); m.translation = W(_v(p[i])); b.matrix = m; bpy.context.view_layer.update()


def foto(nome, viste=("concept",)):
    sc = bpy.context.scene; bpy.context.view_layer.update(); cam = sc.camera; base = cam.matrix_world.copy(); lente = cam.data.lens; r = os.path.join(QUI, "render"); os.makedirs(r, exist_ok=True)
    D = lambda q: Vector((q.x, q.y, -q.z)); n, su, la = D(DORSO), D(AVANTI), D(LARGO); centro = mondo((500, 420, 60))
    G = {"dorso": n, "palmo": -n, "pollice": -la, "mignolo": la, "tre_quarti": (n - la * 0.9 + su * 0.4), "punta": (su + n * 0.15)}
    for v in viste:
        if v != "concept":
            z = G[v].normalized(); y = su if v != "punta" else n; xx = y.cross(z).normalized(); y = z.cross(xx)
            m = Matrix((xx, y, z)).transposed().to_4x4(); m.translation = centro + z * 1.3; cam.matrix_world = m; cam.data.lens = lente * 0.86
        else: cam.matrix_world = base; cam.data.lens = lente
        sc.render.filepath = os.path.join(r, f"{nome}_v_{v}.png"); bpy.ops.render.render(write_still=True)
    cam.matrix_world = base; cam.data.lens = lente
