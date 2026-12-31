"""Da un modello H3.5 di Tripo a un oggetto da gioco: pezzi saldati, parti mobili staccate e tappate, versione leggera, UV e mappe per il pittore.
blender -b --factory-startup -P da_tripo.py -- <secchio|tanica|cisterna|scarpe_clown> [ris=4096]
Scrive 07_progetti/blender/<nome>/<nome>_v001.blend e texture/cotte.npz (classe, posizione, normale, curvatura, occlusione); i colori li mette dipingi_tripo.py.
I pezzi di "Generate in Parts" combaciano entro 0,0001: saldarli chiude da soli i buchi del corpo. Restano da tappare solo i tagli delle parti mobili."""
import bpy, bmesh, sys, os, math, time, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
arg = sys.argv[sys.argv.index("--") + 1:]; N = arg[0]; K = dict(x.split("=") for x in arg[1:]); RIS = int(K.get("ris", 4096)); t0 = time.time()
QUI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); TR = QUI.split("/blender/")[0] + "/tripo/"; D = f"{QUI}/../{N}/"; os.makedirs(D + "texture", exist_ok=True); dico = lambda *x: print("DT", N, round(time.time() - t0), "s", *x, flush=True)
# ---- ricette: gruppi di pezzi di Tripo -> oggetto, classe di colore di ogni pezzo, scala dalla capienza vera, triangoli
R = {
 "secchio": dict(file="secchio/secchio_h35.glb", litri=11.0, ris_vol="tronco", tri={"Secchio": 11000, "Manico": 2600}, mobili={"Manico": [4, 5, 11]}, classi={5: 1, 4: 2, 11: 2, 6: 3, 8: 3, 7: 4, **{k: 3 for k in range(12, 26)}}, base=0),
 "tanica": dict(file="tanica/tanica_h35.glb", litri=42.0, ris_vol="pieno", tri={"Tanica": 11000, "Tappo": 1800, "Catenella": 2400}, mobili={"Tappo": [5, 14, 12], "Catenella": [8, 13, 10]}, classi={5: 1, 14: 1, 12: 1, 8: 1, 13: 1, 10: 1, 6: 2}, base=0),
 "cisterna": dict(file="cisterna/cisterna_h35.glb", litri=215.0, ris_vol="cilindro", tri={"Cisterna": 20000, "Volantino": 1800, "Manopola": 1200, "Vetro": 500}, mobili={"Volantino": [10], "Vetro": [16, 17]}, classi={1: 1, 2: 1, 3: 1, 6: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 1, 13: 1, 14: 1, 7: 2, 15: 3, 16: 5, 17: 5}, base=0),
 "scarpe_clown": dict(file="scarpe/scarpe_sep.blend", lung=.42, tri={"ScarpaSx": 10000, "ScarpaDx": 10000}, base=0)}[N]
sc = None
def leggi(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3)
def nuovo(nome, b): m = bpy.data.meshes.new(nome); b.to_mesh(m); b.free(); o = bpy.data.objects.new(nome, m); sc.collection.objects.link(o); return o
def tappa(b, quali=None):
    """chiude ogni anello aperto con un ventaglio dal centro; restituisce le facce nuove"""
    vis = set(); nuove = []
    for e0 in [e for e in b.edges if e.is_boundary]:
        if e0 in vis: continue
        s = [e0]; vis.add(e0)
        for x in s:
            for v in x.verts:
                for y in v.link_edges:
                    if y.is_boundary and y not in vis: vis.add(y); s.append(y)
        if len(s) < 3 or (quali and not quali(s)): continue
        c = b.verts.new(sum((v.co for e in s for v in e.verts), Vector()) / (2 * len(s))); fs = []
        for e in s:
            l = e.link_loops[0]; fs.append(b.faces.new((l.link_loop_next.vert, l.vert, c)))
        nuove.append((c, fs))
    return nuove
def salda(b, d=1.5e-4): bmesh.ops.remove_doubles(b, verts=[v for v in b.verts if v.is_boundary], dist=d)      # solo sui bordi: dentro la superficie i vertici vicini sono veri
def sana(b):
    """toglie le facce attorno agli spigoli con piu' di due facce e richiude i forellini rimasti"""
    for _ in range(4):
        k = [e for e in b.edges if len(e.link_faces) > 2]
        if k: bmesh.ops.delete(b, geom=list({f for e in k for v in e.verts for f in v.link_faces}), context="FACES")
        bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS"); lay = b.faces.layers.int.get("classe"); r = tappa(b, lambda s: len(s) < 26)
        if lay: [f.__setitem__(lay, max((g[lay] for e in f.edges for g in e.link_faces), default=0)) for c, fs in r for f in fs]
        if not k: break
ALTE = {}       # nome -> oggetto denso con attributo "classe"
PERNI = {}
if N == "scarpe_clown":
    bpy.ops.wm.open_mainfile(filepath=TR + R["file"]); sc = bpy.context.scene; S = R["lung"] / .753
    for a, n in (("Scarpa_B", "ScarpaSx"), ("Scarpa_A", "ScarpaDx")): o = bpy.data.objects[a]; o.name = n; o.data.name = n + "_alta"; o.location = (0, 0, 0); ALTE[n] = o
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=TR + R["file"]); bpy.context.view_layer.update()
    pz = {int(o.name.split("_")[-1]): o for o in sc.objects if o.type == "MESH"}; dove = {k: n for n, l in R["mobili"].items() for k in l}; corpo = next(iter(R["tri"])); gr = {}
    for k, o in pz.items():
        b = gr.setdefault(dove.get(k, corpo), bmesh.new()); lay = b.faces.layers.int.get("classe") or b.faces.layers.int.new("classe"); n0 = len(b.faces); o.data.transform(o.matrix_world); b.from_mesh(o.data); b.faces.ensure_lookup_table()
        for f in b.faces[n0:]: f[lay] = R["classi"].get(k, R["base"])
    for o in list(sc.objects): bpy.data.objects.remove(o)
    if N == "cisterna":      # la manopola del rubinetto si stacca con un taglio sul gambo
        b = gr[corpo]; salda(b); lay = b.faces.layers.int["classe"]; fs = [f for f in b.faces if f[lay] == 2 and f.calc_center_median().z > .24]
        ge = list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}) + fs; r = bmesh.ops.bisect_plane(b, geom=ge, plane_co=(0, 0, .261), plane_no=(0, 0, 1)); ta = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]; bmesh.ops.split_edges(b, edges=ta)
        su = [f for f in b.faces if f[lay] == 2 and f.calc_center_median().z > .261]; q = bmesh.new(); l2 = q.faces.layers.int.new("classe"); mp = {}
        for f in su:
            g = q.faces.new([mp.setdefault(v, None) or mp.__setitem__(v, q.verts.new(v.co)) or mp[v] for v in f.verts]); g[l2] = 2
        gr["Manopola"] = q; bmesh.ops.delete(b, geom=su, context="FACES")
    for n, b in gr.items():
        salda(b); lay = b.faces.layers.int["classe"]
        sana(b)
        if N == "cisterna" and n == corpo:      # bordo degli oblo': rientra, cosi' lo spessore si vede; il resto si tappa
            for lato in (-1, 1):
                es = [e for e in b.edges if e.is_boundary and e.verts[0].co.y * lato > .2 and abs(e.verts[0].co.x - .075) < .08 and .27 < e.verts[0].co.z < .42]
                ex = bmesh.ops.extrude_edge_only(b, edges=es); vv = [v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)]; PERNI["ob%d" % lato] = [round(x, 4) for x in np.mean([v.co for v in vv], 0)]
                for v in vv: v.co.y -= lato * .03
                for f in ex["geom"]:
                    if isinstance(f, bmesh.types.BMFace): f[lay] = 1
            tappa(b, lambda s: abs(np.mean([e.verts[0].co.y for e in s])) < .19)
        elif n == "Vetro": pass
        else:
            for c, fs in tappa(b):
                if N == "tanica" and n == corpo and len(fs) > 100:      # la bocca sotto il tappo: un pozzo scuro, non un coperchio
                    no = sum((f.normal * f.calc_area() for f in fs), Vector()); [f.normal_update() for f in fs]; no = sum((f.normal * f.calc_area() for f in fs), Vector()).normalized(); PERNI["bocca"] = [list(c.co), list(no)]
                    q = bmesh.ops.inset_region(b, faces=fs, thickness=.006, use_even_offset=False); r = bmesh.ops.extrude_face_region(b, geom=fs); vv = [v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.delete(b, geom=[f for f in fs if f.is_valid], context="FACES_ONLY")
                    for v in vv: v.co -= no * .07
                    for v in vv:
                        for f in v.link_faces: f[lay] = 3
                    for f in q["faces"]: f[lay] = 1
                else:
                    for f in fs: f[lay] = max((g[lay] for e in f.edges for g in e.link_faces), default=0)
        bmesh.ops.recalc_face_normals(b, faces=b.faces) if n != "Vetro" else None; bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
        vol = b.calc_volume(); dico(n, "tri", len(b.faces), "bordi", sum(e.is_boundary for e in b.edges), "non piani", sum(len(e.link_faces) > 2 for e in b.edges), "volume", round(vol, 5))
        if vol < 0 and n != "Vetro": bmesh.ops.reverse_faces(b, faces=b.faces)
        if n == corpo: vol_corpo = abs(vol)
        ALTE[n] = nuovo(n, b)
    V = {"tronco": .55 * math.pi / 3 * (.41 ** 2 + .33 ** 2 + .41 * .33), "pieno": vol_corpo, "cilindro": math.pi * .235 ** 2 * .70}[R["ris_vol"]]; S = (R["litri"] / 1000 / V) ** (1 / 3)
dico("scala", round(S, 4))
# ---- classi delle scarpe: suola dal gradino del guardolo, lacci dallo spessore tondo, punta dalla cucitura
def curva(o):
    """sporgenza (+) o rientro (-) di ogni vertice a due scale, in unita' del modello"""
    v = leggi(o); e = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); 
    q = np.empty(len(v) * 3, np.float32); o.data.vertex_normals.foreach_get("vector", q); n = q.reshape(-1, 3); g = np.bincount(e.ravel(), minlength=len(v)).clip(1); p = v.astype(np.float64); out = []
    for giri in (6, 45):
        for _ in range(giri):
            p = np.stack([np.bincount(e[:, 0], p[e[:, 1], k], len(v)) + np.bincount(e[:, 1], p[e[:, 0], k], len(v)) for k in range(3)], 1) / g[:, None] * .6 + p * .4
        out.append(((v - p) * n).sum(1))
    return v, n, e, out, p
CURVE = {}
for n, o in ALTE.items(): CURVE[n] = curva(o)[:4]
if N == "scarpe_clown":
    for n, o in ALTE.items():
        v, nn, e, (cf, cw) = CURVE[n]; liscia = curva(o)[4]; x, y, z = v.T; cl = np.zeros(len(v), np.int32)
        # suola
        th = np.arctan2(x, -(y)); ax = (np.abs(x) / .17) ** 2 + (y / .375) ** 2; m = (nn[:, 2] > .55) & (z > .075) & (z < .15) & (ax > .80); bi = ((th + math.pi) / (2 * math.pi) * 90).astype(int) % 90; hh = np.array([np.median(z[m & (bi == k)]) if (m & (bi == k)).sum() > 20 else np.nan for k in range(90)]); hh = np.where(np.isnan(hh), np.nanmedian(hh), hh); hh = np.median(np.stack([np.roll(hh, k) for k in range(-3, 4)]), 0); suola = z < hh[bi] + .0035; dico(n, "guardolo", hh.min().round(3), hh.max().round(3))
        # lacci: un cilindro ha la corda a 45 gradi piu' corta, una pelle no
        q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); md = q.modifiers.new("d", "DECIMATE"); md.ratio = .16; bpy.context.view_layer.update(); qe = q.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = qe.to_mesh(); pv = np.array([k.co for k in me.vertices]); pn = np.array([k.vector for k in me.vertex_normals]); tr = BVHTree.FromPolygons([tuple(k) for k in pv], [tuple(f.vertices) for f in me.polygons]); pe = np.array([tuple(k.vertices) for k in me.edges]); qe.to_mesh_clear(); bpy.data.objects.remove(q)
        zona = (pv[:, 2] > .2) & (pv[:, 1] < .17) & (pv[:, 1] > -.16); tondo = np.zeros(len(pv))
        for i in np.flatnonzero(zona):
            a = Vector(pn[i]); p = Vector(pv[i]) - a * 2e-4; h = tr.ray_cast(p, -a, .05)
            if h[0] is None or h[3] > .022: continue
            u = a.orthogonal().normalized(); w = a.cross(u); best = 9
            for k in range(8): d = (u * math.cos(k * .7854) + w * math.sin(k * .7854) - a).normalized(); r = tr.ray_cast(p, d, .1); best = min(best, r[3] if r[0] is not None else .1)
            tondo[i] = float(best < 1.0 * h[3] and h[3] > .004)
        gg = np.bincount(pe.ravel(), minlength=len(pv)).clip(1)
        for _ in range(10): tondo = (np.bincount(pe[:, 0], tondo[pe[:, 1]], len(pv)) + np.bincount(pe[:, 1], tondo[pe[:, 0]], len(pv))) / gg * .6 + tondo * .4
        from mathutils.kdtree import KDTree
        kd = KDTree(len(pv)); [kd.insert(p, i) for i, p in enumerate(pv)]; kd.balance(); iz = np.flatnonzero((z > .2) & (y < .17) & (y > -.16)); lac = np.zeros(len(v)); lac[iz] = [tondo[kd.find(p)[1]] for p in v[iz]]
        lac[(z > .408) & (np.abs(x) < .045)] = 0; ago = (lac > .3) & (cw > np.percentile(cw[lac > .36], 97))      # i peli dei lacci, alleggeriti, diventano spine: si spianano
        for _ in range(4): ago[e[ago[e[:, 0]], 1]] = True; ago[e[ago[e[:, 1]], 0]] = True
        ago &= lac > .1; v = np.where(ago[:, None], liscia, v).astype(np.float32); o.data.vertices.foreach_set("co", v.ravel()); o.data.update(); x, y, z = v.T; dico(n, "peli spianati", int(ago.sum()))
        # punta: il piano della cucitura e' quello dove la superficie e' piu' increspata
        f = (z > .13) & (y < -.1) & (y > -.23) & ~suola; best = (0,)
        for a in np.arange(-.20, -.13, .003):
            for bb in np.arange(-.1, .45, .05):
                for cc in (-.6, -.3, 0, .3, .6): d = y[f] - (a + bb * (z[f] - .1) + cc * x[f] ** 2); s = np.abs(cf[f][np.abs(d) < .004]); best = max(best, (s.mean() if len(s) > 200 else 0, a, bb, cc))
        _, a, bb, cc = best; dico(n, "cucitura punta", [round(float(k), 3) for k in best]); punta = (y < a + bb * (z - .1) + cc * x ** 2 - .004) & ~suola
        # tallone: ellisse, cercata allo stesso modo
        f = (z > .13) & (y > .15) & ~suola & (np.abs(x) > .06); best = (0,)
        for ry in np.arange(.12, .20, .005):
            for rz in np.arange(.11, .20, .005): d = np.sqrt(((y[f] - .37) / ry) ** 2 + ((z[f] - .1) / rz) ** 2) - 1; s = np.abs(cf[f][np.abs(d) < .025]); best = max(best, (s.mean() if len(s) > 200 else 0, ry, rz))
        _, ry, rz = best; dico(n, "tallone", [round(float(k), 4) for k in best]); tal = (((y - .37) / ry) ** 2 + ((z - .1) / rz) ** 2 < .97) & ~suola
        # interno: guarda verso l'asse del gambale
        c = v[z > z.max() - .05][:, :2].mean(0); r = v[:, :2] - c; dentro = ((nn[:, :2] * r).sum(1) / (np.linalg.norm(r, axis=1) + 1e-6) < -.25) & (z > .11) & (np.linalg.norm(r / [.115, .15], axis=1) < 1.02) | ((nn[:, 2] > .6) & (z < .3) & (z > .08) & (np.linalg.norm(r / [.09, .12], axis=1) < 1)); dentro &= (y > -.02); libero = np.zeros(len(pv), bool)      # dentro davvero: da li' l'asse del gambale si vede (una piega fuori no)
        for i in np.flatnonzero(pv[:, 1] > -.06): a = Vector((c[0] - pv[i, 0], c[1] - pv[i, 1], 0)); libero[i] = a.length < .02 or tr.ray_cast(Vector(pv[i]) + Vector(pn[i]) * .003, a.normalized(), min(a.length, .06))[0] is None
        di = np.flatnonzero(dentro); dentro[di] = [libero[kd.find(k)[1]] for k in v[di]]
        cl[punta] = 1; cl[tal] = 5; cl[dentro] = 4; cl[lac > .36] = 3
        fv = np.empty(len(o.data.polygons) * 3, np.int32); o.data.polygons.foreach_get("vertices", fv)
        for sg in (-1, 1):      # l'occhiello vuoto in cima e' di metallo, il resto lassu' e' pelle
            m = (cl == 3) & (z > .395) & (x * sg > .045); g = m & (cf > np.percentile(cf[m], 60)) if m.sum() > 50 else m; cl[m] = 0
            if g.sum() > 50: ce = np.median(v[g], 0); cl[(np.linalg.norm(v - ce, axis=1) < .0165) & (nn[:, 0] * sg > -.5)] = 6; dico(n, "occhiello", ce.round(3))
        cl[suola] = 2; w = cl[fv.reshape(-1, 3)]; fc = np.where(w[:, 1] == w[:, 2], w[:, 1], w[:, 0]); at = o.data.attributes.new("classe", "INT", "FACE"); at.data.foreach_set("value", fc.astype(np.int32)); dico(n, "classi", np.bincount(fc, minlength=7).tolist())
for io, (n, o) in enumerate(ALTE.items()):      # la mappa di classe e curvatura viaggia come colore
    v, nn, e, (cf, cw) = CURVE[n]; at = o.data.attributes.new("cur", "FLOAT_COLOR", "POINT"); q = np.ones((len(v), 4), np.float32); q[:, 0] = cf * 100 + 5; q[:, 1] = cw * 30 + 5; q[:, 2] = io; at.data.foreach_set("color", q.ravel()); o.data.shade_smooth()
# ---- interno della cisterna, visibile dagli oblo'
if N == "cisterna":
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.212, depth=.60, location=(.08, 0, .34), rotation=(0, math.pi / 2, 0)); a = bpy.context.object; ob = [PERNI["ob-1"], PERNI["ob1"]]; dico("oblo'", ob)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.0625, depth=.456, location=((ob[0][0] + ob[1][0]) / 2, 0, (ob[0][2] + ob[1][2]) / 2), rotation=(math.pi / 2, 0, 0)); t = bpy.context.object; m = a.modifiers.new("u", "BOOLEAN"); m.operation = "UNION"; m.solver = "EXACT"; m.object = t; bpy.context.view_layer.objects.active = a; bpy.ops.object.modifier_apply(modifier="u"); bpy.data.objects.remove(t)
    for w in (a,): w.data.transform(w.matrix_world); w.matrix_world = Matrix()
    b = bmesh.new(); b.from_mesh(a.data); bpy.data.objects.remove(a); bmesh.ops.delete(b, geom=[f for f in b.faces if abs(f.calc_center_median().y) > .2275 and abs(f.normal.y) > .9], context="FACES"); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.recalc_face_normals(b, faces=b.faces); fuori = sum((f.calc_center_median() - Vector((.08, 0, .34))).dot(f.normal) for f in b.faces) > 0
    if fuori: bmesh.ops.reverse_faces(b, faces=b.faces)
    lay = b.faces.layers.int.new("classe"); [f.__setitem__(lay, 4) for f in b.faces]; o = nuovo("Interno", b); ALTE["Interno"] = o; R["tri"]["Interno"] = 10 ** 6; a = o.data.attributes.new("cur", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.full(len(o.data.vertices) * 4, 5, np.float32))
# ---- versioni leggere
BASSE = {}
for n, o in ALTE.items():
    b = o.copy(); b.data = o.data.copy(); b.name = n + "_L"; sc.collection.objects.link(b); bpy.ops.object.select_all(action="DESELECT"); b.select_set(True); bpy.context.view_layer.objects.active = b; b.data.materials.clear()
    q = min(1, R["tri"][n] / len(b.data.polygons))
    if q < 1: m = b.modifiers.new("d", "DECIMATE"); m.ratio = q; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
    g = bmesh.new(); g.from_mesh(b.data); bmesh.ops.dissolve_degenerate(g, dist=1e-5, edges=g.edges); bmesh.ops.triangulate(g, faces=g.faces); vis = set(); via = []
    for f0 in g.faces:      # niente briciole staccate
        if f0 in vis: continue
        p = [f0]; vis.add(f0)
        for f in p:
            for e in f.edges:
                for h in e.link_faces:
                    if h not in vis: vis.add(h); p.append(h)
        if len(p) < 12: via += p
    bmesh.ops.delete(g, geom=via, context="FACES"); sana(g) if n not in ("Vetro", "Interno") else None; dico(n, "leggera", len(g.faces), "bordi", sum(e.is_boundary for e in g.edges), "non piani", sum(len(e.link_faces) > 2 for e in g.edges)); g.to_mesh(b.data); g.free(); b.data.shade_smooth()
    while b.data.uv_layers: b.data.uv_layers.remove(b.data.uv_layers[0])
    b.data.uv_layers.new(name="UVMap"); BASSE[n] = b
def uv(lista, marg):
    bpy.ops.object.select_all(action="DESELECT"); [b.select_set(True) for b in lista]; bpy.context.view_layer.objects.active = lista[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(68), island_margin=0, area_weight=.3); bpy.ops.uv.average_islands_scale()
    if BASSE.get("Interno") in lista:      # si intravede appena: gli basta un terzo della densita'
        bpy.ops.object.mode_set(mode="OBJECT"); l = BASSE["Interno"].data.uv_layers[0].data; q = np.empty(len(l) * 2, np.float32); l.foreach_get("uv", q); l.foreach_set("uv", q * .35); bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(rotate=True, shape_method="CONCAVE", margin_method="FRACTION", margin=marg); bpy.ops.object.mode_set(mode="OBJECT")
uv([b for n, b in BASSE.items() if n != "Vetro"], .0016)
if "Vetro" in BASSE: uv([BASSE["Vetro"]], .01)
dico("uv fatte")
# ---- cotture: una per oggetto, dal suo denso; niente margine, i bordi li allarga il pittore
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; sc.cycles.device = "GPU"; bk = sc.render.bake; bk.margin = 0; bk.use_clear = False; bk.cage_extrusion = .006; bk.max_ray_distance = .02; sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.light_settings.distance = .14
def mat(nome, attr=None):
    m = bpy.data.materials.new(nome); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new("ShaderNodeOutputMaterial"); e = t.nodes.new("ShaderNodeEmission"); t.links.new(e.outputs[0], out.inputs[0])
    if attr in ("classe", "cur"): a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = attr; t.links.new(a.outputs["Color"], e.inputs[0])
    if attr == "pos": g = t.nodes.new("ShaderNodeNewGeometry"); a = t.nodes.new("ShaderNodeVectorMath"); a.operation = "ADD"; a.inputs[1].default_value = (5, 5, 5); t.links.new(g.outputs["Position"], a.inputs[0]); t.links.new(a.outputs[0], e.inputs[0])      # +5: un colore emesso non puo' essere negativo
    if attr == "nws":      # normale nel mondo, portata a 0..1
        g = t.nodes.new("ShaderNodeNewGeometry"); a = t.nodes.new("ShaderNodeVectorMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); t.links.new(g.outputs["Normal"], a.inputs[0]); t.links.new(a.outputs[0], e.inputs[0])
    return m
diffuso = bpy.data.materials.new("diff"); BERS = bpy.data.materials.new("M_" + N); BERS.use_nodes = True; nt = BERS.node_tree; ESITO = {}
for b in BASSE.values(): b.data.materials.clear(); b.data.materials.append(BERS)
def cuoci(nome, tipo, m, camp=1):
    im = bpy.data.images.new("c_" + nome, RIS, RIS, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"; q = np.full(RIS * RIS * 4, -9, np.float32); im.pixels.foreach_set(q); nd = nt.nodes.new("ShaderNodeTexImage"); nd.image = im; nt.nodes.active = nd; sc.cycles.samples = camp
    for n, b in BASSE.items():
        if n == "Vetro": continue
        for k, o in ALTE.items(): o.hide_render = k != n; BASSE[k].hide_render = k != n
        o = ALTE[n]; o.data.materials.clear(); o.data.materials.append(m); auto = n == "Interno"; bpy.ops.object.select_all(action="DESELECT"); b.select_set(True); bpy.context.view_layer.objects.active = b; bk.use_selected_to_active = True; o.hide_render = False; o.select_set(True); bpy.ops.object.bake(type=tipo, use_clear=False, **({"normal_space": "TANGENT"} if tipo == "NORMAL" else {}))
    im.pixels.foreach_get(q); nt.nodes.remove(nd); q = q.reshape(RIS, RIS, 4)[::-1, :, :3]; bpy.data.images.remove(im); dico("cotta", nome, "vuoti", round(float((q[..., 0] < -8).mean()), 3)); return q
ESITO["classe"] = cuoci("classe", "EMIT", mat("m1", "classe"))[..., 0].astype(np.float16); q = cuoci("cur", "EMIT", mat("m2", "cur")); ESITO["cur"] = q.astype(np.float16); ESITO["pos"] = cuoci("pos", "EMIT", mat("m3", "pos")).astype(np.float32); ESITO["nws"] = cuoci("nws", "EMIT", mat("m4", "nws")).astype(np.float16); ESITO["nor"] = cuoci("nor", "NORMAL", diffuso).astype(np.float16); ESITO["ao"] = cuoci("ao", "AO", diffuso, 24)[..., 0].astype(np.float16)
# ---- misure vere, perni, salvataggio
for n in list(ALTE): bpy.data.objects.remove(ALTE[n]); BASSE[n].hide_render = False
perno = {"Manico": lambda v: (0, .016, .641), "Volantino": lambda v: (*v[:, :2].mean(0) * 0 + (v[:, :2].min(0) + v[:, :2].max(0)) / 2, v[:, 2].min()), "Manopola": lambda v: (*v[v[:, 2] < v[:, 2].min() + .012][:, :2].mean(0), v[:, 2].min())}
tutti = np.concatenate([leggi(b) for b in BASSE.values()]); giu = tutti[:, 2].min()
for n, b in BASSE.items():
    v = leggi(b); b.name = n; b.data.name = n; p = np.array(perno[n](v) if n in perno else (PERNI["bocca"][0] if n in ("Tappo", "Catenella") else (0, 0, giu)), float); b.data.transform(Matrix.Scale(S, 4) @ Matrix.Translation(Vector(-p))); b.rotation_mode = "XYZ"; b.location = Vector((p - [0, 0, giu]) * S)
    if N == "scarpe_clown": b.location.x += (-.085 if n == "ScarpaDx" else .085)
corpo = next(iter(R["tri"]))
if N != "scarpe_clown":
    for n, b in BASSE.items():
        if n != corpo: b.parent = BASSE["Tappo"] if n == "Catenella" else BASSE[corpo]; b.matrix_parent_inverse = b.parent.matrix_basis.inverted();
    if N == "tanica": BASSE["Tappo"]["asse"] = PERNI["bocca"][1]
for m in list(bpy.data.materials):
    if m is not BERS: bpy.data.materials.remove(m)
bpy.ops.outliner.orphans_purge(do_recursive=True); np.savez(D + "texture/cotte.npz", scala=S, **ESITO); bpy.ops.wm.save_as_mainfile(filepath=D + f"{N}_v001.blend"); bpy.context.view_layer.update()
pt = np.array([b.matrix_world @ Vector(c) for b in BASSE.values() for c in b.bound_box]); dico("FATTO misure cm", ((pt.max(0) - pt.min(0)) * 100).round(1).tolist(), "triangoli", {n: len(b.data.polygons) for n, b in BASSE.items()}, "perni", {n: [round(x, 3) for x in b.location] for n, b in BASSE.items()})
