"""Foto della macchinetta con sole e sabbia, per confrontarla col disegno a parita' di luce. Non salva nulla nel .blend.
blender -b macchinetta_v002_uv.blend -P foto_sole.py     -> controlli_texture/sole_concept.png, sole_aperto.png"""
import sys, os, math, bpy
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../..").replace("\\", "/") + "/_tools/forme_dure"); import passi
from mathutils import Vector, Matrix, noise
C = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); ns = passi._ns(C); passi._es(ns, "rendi.py"); passi._es(ns, "parti.py"); sc = bpy.context.scene
w = bpy.data.worlds.new("Sole"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.42, .47, .60, 1); b.inputs[1].default_value = .62
l = bpy.data.lights.new("Sole", "SUN"); l.energy = 4.2; l.color = (1, .90, .76); l.angle = .01; o = bpy.data.objects.new("Sole", l); sc.collection.objects.link(o); o.rotation_euler = Vector((.42, .80, -.62)).to_track_quat("-Z", "Y").to_euler()
n = 160; L = 16; v = [((i / n - .5) * L, (j / n - .5) * L) for j in range(n + 1) for i in range(n + 1)]
def z(x, y):
    d = max(abs(x + .1) - .9, abs(y) - .7, 0); fronte = 1 if y < 0 else .4
    cumulo = .42 * math.exp(-((x + 1.05) ** 2 / .22 + (y - .25) ** 2 / .5)) if x < -.60 or y > .43 else 0
    return .02 + cumulo + .10 * min(d, 3) * noise.noise(Vector((x * .5, y * .5, 2))) + .008 * noise.noise(Vector((x * 5, y * 5, 0)))
me = bpy.data.meshes.new("Sabbia"); me.from_pydata([(x, y, z(x, y)) for x, y in v], [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); me.shade_smooth()
s = bpy.data.objects.new("Sabbia", me); sc.collection.objects.link(s); m = bpy.data.materials.new("Sabbia"); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (.80, .27, .05, 1); p.inputs["Roughness"].default_value = .95; me.materials.append(m)
nt = w.node_tree; cielo = nt.nodes.new("ShaderNodeBackground"); cielo.inputs[0].default_value = (.03, .11, .50, 1); lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader"); ou = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
for a, c in ((lp.outputs["Is Camera Ray"], mx.inputs[0]), (b.outputs[0], mx.inputs[1]), (cielo.outputs[0], mx.inputs[2]), (mx.outputs[0], ou.inputs[0])): nt.links.new(a, c)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.use_raytracing = True; sc.eevee.taa_render_samples = 48; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = .25
def foto(nome, occhio, rot, lente, res):
    c = bpy.data.cameras.new("c"); k = bpy.data.objects.new("c", c); sc.collection.objects.link(k); k.location = occhio; k.rotation_euler = rot; c.lens = lente; c.sensor_width = 36; sc.camera = k; sc.render.resolution_x = sc.render.resolution_y = res; sc.render.filepath = f"{C}/controlli_texture/{nome}.png"; bpy.ops.render.render(write_still=True)
y, q, d, tx, tz, f = ns["CAM"]; nn = Vector((math.sin(y) * math.cos(q), -math.cos(y) * math.cos(q), math.sin(q))); r = Vector((math.cos(y), math.sin(y), 0))
ns["posa"]({}); foto("sole_concept", Vector((tx, 0, tz)) + nn * d, Matrix((r, nn.cross(r), nn)).transposed().to_euler(), f / ns["PX"] * 36, 1400)
F = ns["A"]["foto_parti"][0]; ns["posa"](F["angoli"]); e = Vector(F["occhio"]); foto("sole_aperto", e, (Vector(F["mira"]) - e).to_track_quat("-Z", "Y").to_euler(), F["lente"], 1100)
