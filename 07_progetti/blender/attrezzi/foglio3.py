"""Epilatore, rullo e rasoio stesi sul telo, al sole, con la mano del gioco per la scala. blender -b --factory-startup -P foglio3.py -> controlli/telo3*.png"""
import bpy, os, math
from mathutils import Vector, Matrix
Q = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_homefile(use_empty=True); sc = bpy.context.scene
def prendi(f, coll=None, nomi=None):
    with bpy.data.libraries.load(os.path.normpath(os.path.join(Q, "..", f))) as (a, b): b.objects = nomi or [n for n in a.objects]
    r = [o for o in b.objects if o and o.type == "MESH"]
    for o in r: sc.collection.objects.link(o)
    return r
def posa(obs, M):
    for o in obs: o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update(); z = min((o.matrix_world @ v.co).z for o in obs for v in o.data.vertices)
    for o in obs: o.matrix_world = Matrix.Translation((0, 0, -z)) @ o.matrix_world
R = lambda g, a: Matrix.Rotation(math.radians(g), 4, a); T = Matrix.Translation
posa(prendi("epilatore/epilatore_v001_uv.blend"), T((-.27, -.13, 0)) @ R(-3, "Z") @ R(-90, "X"))
posa(prendi("rullo/rullo_v001_uv.blend"), T((-.04, -.15, 0)) @ R(-3, "Z") @ R(-90, "X"))
ras = prendi("rasoio/rasoio_v001_uv.blend"); posa(ras, T((-.42, -.15, 0)) @ R(14, "Z") @ R(-90, "X"))
era = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.normpath(os.path.join(Q, "../../../02_modelli/props/mano/SK_Mano.fbx"))); mano = [o for o in bpy.data.objects if o not in era and o.type == "MESH"]
def mat(n, c, r): m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return m
pelle = mat("ManoScala", (.62, .36, .24), .6)
for o in mano:
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.materials.clear(); o.data.materials.append(pelle)
    for g in o.modifiers: g.show_render = g.show_viewport = False
d = Vector((-.55, .08, .83)).normalized(); n = d.cross(Vector((.57, .54, .60))).normalized(); lato = d.cross(n).normalized()      # dita, palmo: la mano stesa col dorso in su
posa(mano, T((.24, -.02, 0)) @ Matrix((lato, d, -n if lato.cross(d).dot(-n) > 0 else n)).to_4x4() @ T((-.09, .02, -.03)))
bpy.ops.mesh.primitive_plane_add(size=16); bpy.context.object.data.materials.append(mat("Telo", (.42, .33, .235), .9))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.50, .58, .78, 1); bg.inputs[1].default_value = .75
l = bpy.data.objects.new("Sole", bpy.data.lights.new("Sole", "SUN")); l.data.energy = 3.6; l.data.color = (1, .88, .70); l.data.angle = .01; l.rotation_euler = Vector((-.55, .35, -.75)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 64; l.data.use_shadow_jitter = True; sc.view_settings.view_transform = "Standard"
def foto(n, occhio, mira, lente, res):
    c = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.location = occhio; c.rotation_euler = (Vector(mira) - Vector(occhio)).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lente; c.data.clip_start = .01
    sc.camera = c; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = os.path.join(Q, "controlli", n + ".png"); bpy.ops.render.render(write_still=True)
foto("telo3_vicino", (-.13, -.62, .92), (-.125, -.015, 0), 84, (1500, 1100))
foto("telo3_rasoio", (-.455, -.36, .50), (-.455, -.02, 0), 72, (900, 1100))
foto("telo3", (-.09, -.95, 1.42), (-.09, 0, 0), 66, (1700, 1000))
