"""La sega nuova appesa nella vetrina al posto di quella vecchia. blender -b ../macchinetta/macchinetta_v002_uv.blend -P vetrina_sega.py (non salva; stampa dove va messa)"""
import bpy, os, math, sys, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
Q = os.path.dirname(os.path.abspath(__file__)); SC = .72; vecchi = ("manico", "ceppo", "lama", "rivetti")
with bpy.data.libraries.load(os.path.join(Q, "../sega/sega_v001.blend")) as (a, b): b.objects = ["sega"]
s = b.objects[0]; bpy.context.scene.collection.objects.link(s); me = s.data
t = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons]); buco = [(y / 500, z / 500) for y in range(-60, 60) for z in range(-60, 60) if t.ray_cast(Vector((1, y / 500, z / 500)), Vector((-1, 0, 0)))[0] is None]
ys = max(me.vertices, key=lambda v: v.co.y).co.y; semi = {(round(y * 500), round(z * 500)) for y, z in buco}; bordo = {q for q in semi if q[0] in (-60, 59) or q[1] in (-60, 59)}; coda = list(bordo)
while coda:      # via cio' che sta fuori: resta il foro dell'impugnatura
    y, z = coda.pop()
    for q in ((y + 1, z), (y - 1, z), (y, z + 1), (y, z - 1)):
        if q in semi and q not in bordo: bordo.add(q); coda.append(q)
foro = semi - bordo; cima = max(y for y, z in foro); zc = sorted(z for y, z in foro if y >= cima - 1); zc = zc[len(zc) // 2]; gancio = Vector((0, cima / 500, zc / 500))
punto = Vector((.119, -(.434 - .048), 1.330)); R = Matrix.Rotation(math.radians(1), 4, "Y") @ Matrix.Rotation(math.radians(VERSO := 90), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
s.matrix_world = Matrix.Translation(punto) @ R @ Matrix.Scale(SC, 4) @ Matrix.Translation(-gancio)
bpy.context.view_layer.update(); p = [s.matrix_world @ v.co for v in me.vertices]; print("SEGA_VETRINA", {"foro_celle": len(foro), "ingombro": [[round(f(q[i] for q in p), 3) for i in range(3)] for f in (min, max)], "matrice": [[round(x, 5) for x in r] for r in s.matrix_world]})
for n in vecchi: bpy.data.objects[n].hide_render = True
fermi = [o for o in bpy.data.collections["Macchinetta"].objects if o.name not in vecchi]; V, F, chi = [], [], []
for o in fermi:
    k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]
    for f in o.data.polygons: F.append([k + i for i in f.vertices]); chi.append(o.name)
tocca = {chi[j] for i, j in BVHTree.FromPolygons(p, [q.vertices for q in me.polygons]).overlap(BVHTree.FromPolygons(V, F))}; print("TOCCA", sorted(tocca))
B = os.path.normpath(os.path.join(Q, "../macchinetta")).replace("\\", "/"); A = json.load(open(B + "/asset.json", encoding="utf-8"))
exec(compile(open((__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"../_tools/forme_dure/rendi.py"), encoding="utf-8").read(), "rendi.py", "exec"))
scatta(Q + "/controlli/vetrina.png", (-1.0, -4.2, 1.25), (-.08, -.4, 1.1), lente=125, nascondi=("vetro",))
