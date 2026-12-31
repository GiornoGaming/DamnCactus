"""Pubblica un modello di Tripo finito (dopo dipingi_tripo.py): un FBX in centimetri per pezzo, con l'origine nel suo perno, piu' parti.json e texture. Poi controlla che i pezzi mobili non attraversino il corpo.
blender -b ../<nome>/<nome>_v001.blend --python pubblica_tripo.py -- <nome>      (non salva il .blend)"""
import bpy, os, sys, json, math, shutil
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
N = sys.argv[sys.argv.index("--") + 1]; C = N.capitalize(); Q = os.path.dirname(os.path.abspath(__file__)); G = os.path.abspath(Q + "/../../.."); f, t = f"{G}/02_modelli/props/{N}", f"{G}/03_texture/asset/{N}"; os.makedirs(f, exist_ok=True); os.makedirs(t, exist_ok=True)
sc = bpy.context.scene; O = [o for o in sc.objects if o.type == "MESH"]; corpo = next(o for o in O if not o.parent); O = [corpo] + sorted([o for o in O if o is not corpo], key=lambda o: o.parent is not corpo); dove = {o: o.matrix_world.translation.copy() for o in O}; nome = lambda o: f"SM_{C}" + ("" if o is corpo else "_" + o.name)
# corsa in Blender: gradi attorno a un asse, centimetri a fondo corsa
CORSE = {"Manico": [((1, 0, 0), -128, (0, 0, 0))], "Tappo": [(tuple(O[[o.name for o in O].index("Tappo")].get("asse")), g, tuple(Vector(O[[o.name for o in O].index("Tappo")]["asse"]) * 7.5)) for g in (0, 25, 50, -25)] if N == "tanica" else [], "Manopola": [((0, 0, 1), 90, (0, 0, 0))], "Volantino": [((0, 0, 1), 360, (0, 0, 0))]}
def albero(o, M=Matrix()): return BVHTree.FromPolygons([M @ (o.matrix_world @ v.co) for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
A = albero(corpo)
for o in O:
    for asse, g, cm in CORSE.get(o.name, []):
        c = dove[o]; r = []
        for k in range(0, 11, 2): M = Matrix.Translation(c + Vector(cm) / 100 * k / 10) @ Matrix.Rotation(math.radians(g * k / 10), 4, Vector(asse)) @ Matrix.Translation(-c); r.append(sum(len(A.overlap(albero(x, M))) for x in O if x is o or x.parent is o))
        print("ESITO corsa", o.name, g, "gradi: triangoli che si toccano lungo la corsa", r)
P = {}
for o in O:
    M = o.matrix_world.copy(); M.translation -= dove[o] if o is not corpo else Vector((0, 0, 0)); o["_M"] = 1; o.data.transform(Matrix.Scale(100, 4) @ M); d = o.data; mod = any(len(p.vertices) > 3 for p in d.polygons)
    if mod: m = o.modifiers.new("Triangola", "TRIANGULATE"); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    P[nome(o)] = {"triangoli": len(d.polygons), "materiali": ["Vetro" if "Vetro" in m.name else "Corpo" for m in d.materials]}
    if o is not corpo: r = (dove[o] - (dove[o.parent] if o.parent is not corpo else Vector((0, 0, 0)))) * 100; P[nome(o)].update(padre=nome(o.parent), posizione_cm=[round(x, 3) for x in (r.x, -r.y, r.z)])
nomi = {o: nome(o) for o in O}
for m in bpy.data.materials:
    if m.users: m.name = "Vetro" if "Vetro" in m.name else "Corpo"
sc.unit_settings.scale_length = .01
for o in O: o.parent = None; o.matrix_world = Matrix(); o.name = o.data.name = nomi[o]
bpy.context.view_layer.update()
for o in O:
    for k in sc.objects: k.select_set(k is o)
    bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=f"{f}/{o.name}.fbx", use_selection=True, object_types={"MESH"}, axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="FACE", use_tspace=False, bake_anim=False)
    v = [p.co for p in o.data.vertices]; print("ESITO", o.name, len(o.data.polygons), [round(min(p[k] for p in v), 2) for k in range(3)], [round(max(p[k] for p in v), 2) for k in range(3)])
json.dump({"nota": "posizione_cm: in Unreal, dal padre (Y gia' cambiata di segno). Come si muovono: MOTI in oggetti_dati.py.", "pezzi": P}, open(f + "/parti.json", "w", encoding="utf-8"), indent=1)
for n in ("BC", "N", "ORM"): shutil.copyfile(f"{Q}/../{N}/texture/T_{C}_{n}.png", f"{t}/T_{C}_{n}.png")
