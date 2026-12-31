"""Raddrizza un modello di Pixal3D (nasce inclinato come la camera del disegno) sulla posa e misura di quello di Tripo e ne conta le isole.
blender -b --factory-startup -P allinea.py -- <oggetto> <file pixal.glb> <uscita.glb>"""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector, Matrix, kdtree
N, f, u = sys.argv[sys.argv.index("--") + 1:]; Q = os.path.dirname(os.path.abspath(__file__)); V = {"secchio": (-38, 22), "tanica": (-32, 16), "cisterna": (-32, 14)}[N]; LARGO = {"secchio": .359, "tanica": .436, "cisterna": 1.21}[N]; rng = np.random.default_rng(1)
def carica(p):
    prima = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(p)); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in prima and o.type == "MESH"]
def punti(ms, n):
    r = []; ar = []
    for o in ms:
        o.data.calc_loop_triangles(); T = np.empty(len(o.data.loop_triangles) * 3, np.int64); o.data.loop_triangles.foreach_get("vertices", T); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = v[T.reshape(-1, 3)]; r.append(t); ar.append(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1))
    t = np.concatenate(r); a = np.concatenate(ar); t = t[rng.choice(len(t), n, p=a / a.sum())]; w = rng.dirichlet((1, 1, 1), n); return (t * w[:, :, None]).sum(1)
def albero(p):
    k = kdtree.KDTree(len(p)); [k.insert(x, i) for i, x in enumerate(p)]; k.balance(); return k
bpy.ops.wm.read_factory_settings(use_empty=True); tr = carica(f"{Q}/../tripo/{N}/{N}_h35.glb"); A = punti(tr, 30000); lo, hi = A.min(0), A.max(0); s = LARGO / (hi[0] - lo[0]); C = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]); A = (A - C) * s
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
px = carica(f); B = punti(px, 6000); R = np.array(Matrix.Rotation(math.radians(V[0]), 3, "Z") @ Matrix.Rotation(math.radians(-V[1]), 3, "X")); X = B @ R.T; k = np.linalg.norm(A.std(0)) / np.linalg.norm(X.std(0)); T = A.mean(0) - X.mean(0) * k; ka = albero(A); R0 = R
for g in range(60):
    X = k * B @ R.T + T; r = [ka.find(x) for x in X]; Y = np.array([a[0] for a in r]); d = np.array([a[2] for a in r]); q = d < np.quantile(d, .85); a, b = B[q], Y[q]; a0, b0 = a.mean(0), b.mean(0); U, S, Vt = np.linalg.svd((b - b0).T @ (a - a0)); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); R = U @ D @ Vt; k = (S * np.diag(D)).sum() / ((a - a0) ** 2).sum(); T = b0 - k * R @ a0
M = Matrix.Identity(4)
for i in range(3):
    for j in range(3): M[i][j] = k * R[i, j]
    M[i][3] = T[i]
gradi = math.degrees(math.acos(max(-1, min(1, (np.trace(R @ R0.T) - 1) / 2)))); P = punti(px, 30000); P = k * P @ R.T + T
kp = albero(P); d2 = np.array([kp.find(x)[2] for x in A[::5]]); X = k * B @ R.T + T; d1 = np.array([ka.find(x)[2] for x in X])
for o in px: w = o.matrix_world.copy(); o.parent = None; o.data.transform(M @ w); o.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update(); lo, hi = P.min(0), P.max(0)
# isole (vertici saldati)
import bmesh
b = bmesh.new(); [b.from_mesh(o.data) for o in px]; bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); aperti = sum(e.is_boundary for e in b.edges); vis = set(); isole = []
for v in b.verts:
    if v in vis: continue
    p = [v]; vis.add(v); n = 0
    for x in p:
        n += 1
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in vis: vis.add(y); p.append(y)
    isole.append(n)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(u), export_format="GLB")
print("ALL", N, json.dumps({"giro_corretto_gradi": round(gradi, 1), "scarto_medio_mm": round((d1.mean() + d2.mean()) * 500, 1), "cm": [round(x * 100, 1) for x in hi - lo], "tri": sum(len(o.data.loop_triangles) for o in px), "isole": sorted(isole, reverse=True)[:8], "n_isole": len(isole), "bordi_aperti": aperti}), flush=True)
