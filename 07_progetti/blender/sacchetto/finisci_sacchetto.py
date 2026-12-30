"""Sacchetto a misura (30 cm), materiale con le tre mappe. Uso: blender -b sacchetto_leggero_v001.blend --python finisci_sacchetto.py"""
import bpy, os
from mathutils import Matrix
Q = os.path.dirname(os.path.abspath(__file__)); o = next(x for x in bpy.data.objects if x.type == "MESH"); o.name = o.data.name = "SM_Sacchetto"
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
k = .30 / o.dimensions.z; o.data.transform(Matrix.Scale(k, 4) @ o.matrix_world); o.matrix_world = Matrix(); z0 = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, -z0)))
m = bpy.data.materials.new("Sacchetto"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; o.data.materials.clear(); o.data.materials.append(m)
def img(n, dati):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{Q}/texture/T_Sacchetto_{n}.png"); t.image.colorspace_settings.name = "Non-Color" if dati else "sRGB"; return t
nt.links.new(img("BC", 0).outputs[0], b.inputs["Base Color"]); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(img("ORM", 1).outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs["Roughness"])
c = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(img("N", 1).outputs[0], c.inputs[0]); i = nt.nodes.new("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1; nt.links.new(c.outputs[1], i.inputs[1])
j = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(c.outputs[0], j.inputs[0]); nt.links.new(i.outputs[0], j.inputs[1]); nt.links.new(c.outputs[2], j.inputs[2]); n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(j.outputs[0], n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
bpy.ops.wm.save_as_mainfile(filepath=Q + "/sacchetto_v001_uv.blend"); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(); print("MISURE", [round(x, 3) for x in o.dimensions], len(o.data.polygons))
