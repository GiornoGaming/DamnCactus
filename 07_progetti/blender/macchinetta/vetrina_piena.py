"""La vetrina con dentro i diciassette oggetti veri, piccoli, e le scritte che poi fara' il gioco. Serve a giudicarla accanto al disegno: non salva nulla nel .blend.
blender macchinetta_v005_uv.blend -P vetrina_piena.py -- [bozza]   -> controlli_texture/vetrina_menu.png, vetrina_intera.png; posti e grandezze in posti.json, che legge anche Unreal"""
import sys, os, math, json, bpy, traceback
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
C = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); DAV = .434
sys.path.insert(0, os.path.abspath(C + "/../../../../_tools/forme_dure")); import passi
exec(compile(open(C + "/posti_vetrina.py", encoding="utf-8").read(), "posti_vetrina.py", "exec"))      # POSTI, NOMI, LUC
# oggetto, nome, prezzo da nuovo, sbloccato all'inizio, giro attorno a z, quanto pende a destra, altezza in vetrina (mm)
MERCE = [("cannuccia", "CANNUCCE", 10, 1, 25, 20, 126), ("borraccia", "BORRACCIA", 60, 1, 12, 5, 118), ("sacchetto", "SACCHETTO", 50, 1, 0, 0, 116), ("setaccio", "SETACCIO", 600, 1, 22, 14, 126), ("rastrello", "RASTRELLO", 3000, 1, 0, 0, 113),
         ("pinzette", "PINZETTE", 150, 1, 20, 48, 126), ("pettine", "PETTINE", 800, 0, 0, 44, 126), ("nastro", "NASTRO", 1700, 0, 30, 0, 104), ("pinza", "PINZA", 3500, 0, 20, 50, 126), ("rullo", "RULLO", 9000, 0, 25, 40, 128), ("rasoio", "RASOIO", 22000, 0, 25, 46, 128),
         ("epilatore", "EPILATORE", 46000, 0, 22, 24, 124), ("decespugliatore", "DECESPUGLIATORE", 97000, 0, 35, 56, 128), ("aspiraspine", "ASPIRASPINE", 232000, 0, 25, 0, 128),
         ("coltellino", "COLTELLINO", 50, 1, 15, 60, 122), ("sega", "SEGA", 1200, 0, 0, 24, 124), ("motosega", "MOTOSEGA", 32000, 0, 30, 62, 126)]
MERCE = [next(m for m in MERCE if m[0] == n) for n in NOMI]      # nell'ordine dei posti
SCELTO = NOMI.index("pinzette"); sc = bpy.context.scene; Q = lambda x, a, z: Vector((x, -(DAV * 1000 + a), z)) / 1000
migliaia = lambda n: f"{n:,}".replace(",", ".")

def oggetto_(n):
    d = f"{C}/../{n}/"; f = [x for x in sorted(os.listdir(d)) if x.endswith("_uv.blend")] or [x for x in sorted(os.listdir(d)) if x.endswith(".blend")]
    with bpy.data.libraries.load(d + f[-1], link=False) as (a, b): b.objects = [o for o in a.objects]
    tutti = [o for o in b.objects if o and o.type == "MESH"]; obs = [o for o in tutti if o.name.startswith("SM_")] or [o for o in tutti if not o.hide_render]
    for o in obs: sc.collection.objects.link(o); o.hide_render = o.hide_viewport = False
    for i in bpy.data.images:
        if i.filepath.startswith("//") and not i.has_data and os.path.exists(d + i.filepath[2:]): i.filepath = d + i.filepath[2:]
    bpy.context.view_layer.update(); return obs
def posa_merce():
    esito = []
    for (x, z, p), (n, nome, prezzo, libero, giro, storto, alto) in zip(POSTI, MERCE):
        obs = oggetto_(n); P = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]; mn = Vector(map(min, zip(*P))); mx = Vector(map(max, zip(*P))); d = mx - mn; c = (mn + mx) / 2
        R = Matrix.Rotation(math.radians(storto), 3, "Y") @ Matrix.Rotation(math.radians(-giro - (0 if d.x >= d.y else 90)), 3, "Z"); 
        if n == "rastrello": R = Matrix.Rotation(math.radians(9), 3, "Z") @ Matrix.Rotation(math.radians(90 - 19), 3, "X")      # di lungo nella spirale: testa davanti, denti in giu', manico che sale verso il fondo
        G = [R @ (q - c) for q in P]
        lo = Vector(map(min, zip(*G))); hi = Vector(map(max, zip(*G))); s = min(alto / 1000 / (hi.z - lo.z), (p - 12) / 1000 / (hi.x - lo.x), .085 / (hi.y - lo.y) if n in ("nastro", "borraccia", "sacchetto") else 9, 1)
        
        if n == "rastrello": s = alto / 1000 / (hi.x - lo.x)      # qui "alto" e' la larghezza della testa
        t = Q(x + 4, -132, z + 5); t.z -= lo.z * s; t.x -= (lo.x + hi.x) / 2 * s; t.y -= (lo.y + hi.y) / 2 * s if n != "rastrello" else lo.y * s + .036; M = Matrix.Translation(t) @ (R * s).to_4x4() @ Matrix.Translation(-c)
        for o in obs: w = o.matrix_world.copy(); o.parent = None; o.matrix_world = M @ w
        loc, q, sca = M.decompose(); esito.append({"oggetto": n, "nome": nome, "prezzo": prezzo, "libero": bool(libero), "posto_mm": [round(x, 1), z, p], "posizione_cm": [round(v * 100, 3) for v in (loc.x, -loc.y, loc.z)], "quaternione_xyzw": [round(v, 6) for v in (-q.x, q.y, -q.z, q.w)], "scala": round(sca.x, 4), "misura_vera_cm": [round(v * 100, 1) for v in d]})
    json.dump(esito, open(C + "/posti.json", "w", encoding="utf-8"), indent=1); return esito
FONT = bpy.data.fonts.load(os.path.abspath(C + "/../../../../_libreria/font/Roboto-BoldCondensed.ttf")); MT = {}
def tinta(n, col, em=0):
    if n not in MT: m = MT[n] = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = .6; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = em
    return MT[n]
def scrivi(t, x, a, z, h, mat, allinea="CENTER", largo=None):      # h: altezza delle maiuscole in mm
    c = bpy.data.curves.new("t", "FONT"); c.body = t; c.font = FONT; c.size = h / 711 ; c.align_x = allinea; c.align_y = "CENTER"; o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); o.location = Q(x, a, z); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(mat); bpy.context.view_layer.update()
    if largo and o.dimensions.x > largo / 1000: o.scale.x = largo / 1000 / o.dimensions.x
def copia(nomi, spost, scala=1, perno=None):
    for n in nomi:
        o = bpy.data.objects[n]; k = o.copy(); sc.collection.objects.link(k); T = Matrix.Translation(spost)
        if scala != 1: T = T @ Matrix.Translation(perno) @ Matrix.Scale(scala, 4) @ Matrix.Translation(-perno)
        k.matrix_world = T @ o.matrix_world
def scena():
    M = posa_merce(); scuro, rosso, nero = tinta("scuro", (.05, .025, .015)), tinta("rosso", (.28, .035, .02)), tinta("nero", (.025, .02, .018)); x0, z0, _ = POSTI[0]; xl, zl = LUC
    for i, ((x, z, p), m) in enumerate(zip(POSTI, M)):
        k = 1.18 if grande(p) else 1; w = largo(p)
        if i: copia(["spirale"], Vector((x - x0, 0, z - z0)) / 1000, k, Q(x0, -139, z0))
        G = grande(p); scrivi(m["nome"], x, -49.2, z - 18.5, 16.5 if G else 13.5, scuro, largo=w - 34); scrivi(migliaia(m["prezzo"]), x + (20 if G else 13), -49.2, z - 38.5, 16 if G else 14, rosso, "RIGHT")
        if not m["libero"]: copia(["lucchetto", "arco"], Vector((x + LUC_X(p) - xl, -2, z - 60 - zl)) / 1000, .82, Q(xl, -38, zl))
    x, z, p = POSTI[SCELTO]; l = bpy.data.lights.new("s", "AREA"); l.energy = 2.2; l.color = (1, .78, .42); l.size = .11; o = bpy.data.objects.new("s", l); sc.collection.objects.link(o); o.location = Q(x, -30, z + 122); o.rotation_euler = (math.radians(38), 0, 0); 
    m = MERCE[SCELTO]; scrivi(m[1], 412, 13.5, 1484, 34, nero, largo=230); scrivi(migliaia(m[2]), 412 + 38, 13.5, 1434, 28, nero, "RIGHT"); scrivi("162", 412 + 38, 11.5, 1576, 28, scuro, "RIGHT")
    for k in range(1, 11): copia(["tacca"], Vector((.022 * k, 0, 0)))
    cifre = "0999838"; 
    for i, c in enumerate(cifre):
        o = bpy.data.objects[f"rullo_{i + 1}"]; k = Q(0, 34, 1135); o.matrix_world = Matrix.Translation(k) @ Matrix.Rotation(math.radians(SEGNO * 36 * int(c)), 4, "X") @ Matrix.Translation(-k) @ o.matrix_world
    for n in ("lucchetto", "arco"): bpy.data.objects[n].hide_render = True      # l'originale resta fuori dalla foto: si vedono le copie
    # luce: sole e cielo del gioco, lampadina accesa
    w = bpy.data.worlds.new("Sole"); sc.world = w; w.use_nodes = True; nt = w.node_tree; b = next(n for n in nt.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.42, .47, .60, 1); b.inputs[1].default_value = .75
    cielo = nt.nodes.new("ShaderNodeBackground"); cielo.inputs[0].default_value = (.03, .11, .50, 1); lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader"); ou = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    for a, q in ((lp.outputs["Is Camera Ray"], mix.inputs[0]), (b.outputs[0], mix.inputs[1]), (cielo.outputs[0], mix.inputs[2]), (mix.outputs[0], ou.inputs[0])): nt.links.new(a, q)
    l = bpy.data.lights.new("Sole", "SUN"); l.energy = 4; l.color = (1, .90, .76); l.angle = .01; o = bpy.data.objects.new("Sole", l); sc.collection.objects.link(o); o.rotation_euler = Vector((.42, .80, -.62)).to_track_quat("-Z", "Y").to_euler()
    for (x, a, z), en in (((LAMPADA_X, -190, 1500), 3.5), *(((x_, -92, z_ + 118), .75) for z_, _ in RIPIANI for x_ in (-330, 30))): l = bpy.data.lights.new("L", "POINT"); l.energy = en; l.color = (1, .87, .70); l.shadow_soft_size = .03; o = bpy.data.objects.new("L", l); sc.collection.objects.link(o); o.location = Q(x, a, z)
    bpy.ops.mesh.primitive_plane_add(size=30); s = bpy.context.object; s.data.materials.append(tinta("sabbia", (.62, .24, .06)))
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.use_raytracing = True; sc.eevee.taa_render_samples = 64; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -.1
def foto(nome, occhio, mira, lente, res):
    c = bpy.data.cameras.new("c"); k = bpy.data.objects.new("c", c); sc.collection.objects.link(k); k.location = occhio; k.rotation_euler = (Vector(mira) - Vector(occhio)).to_track_quat("-Z", "Y").to_euler(); c.lens = lente; c.sensor_width = 36; sc.camera = k; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.render.filepath = f"{C}/{'controlli_bozza' if 'bozza' in sys.argv else 'controlli_texture'}/{nome}.png"; bpy.ops.render.render(write_still=True)
SEGNO = -1
def vai():
    try:
        BOZZA = "bozza" in sys.argv; ns = passi._ns(C, BOZZA=BOZZA); passi._aperto(ns, "uv"); passi._es(ns, "rendi.py"); ns["tutte"] = lambda o: None; passi._es(ns, "materiale.py"); os.makedirs(C + "/controlli_texture", exist_ok=True)
        scena(); foto("vetrina_menu", (.0, -2.05, 1.135), (.0, -.434, 1.135), 30.5, (1920, 1080)); foto("vetrina_intera", (1.75, -4.3, 1.62), (.12, -.3, .98), 46, (1400, 1300)); foto("vetrina_tubo", (1.75, -1.35, 1.25), (.76, -.1, .98), 70, (1400, 1100)); foto("vetrina_tubo_sotto", (1.45, -1.05, .62), (.74, -.1, .93), 70, (1400, 1100)); e = {"ok": True}
    except Exception: e = {"errore": traceback.format_exc()}
    json.dump(e, open(C + "/_esito.json", "w"), indent=1)
bpy.app.timers.register(vai, first_interval=1.5)
