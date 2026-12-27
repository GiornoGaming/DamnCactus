"""Sega di libreria a misura della mano del gioco (x1,2), con i colori di colora.py. blender -b --factory-startup -P crea_sega.py -> sega_v001.blend. Origine nell'impugnatura, punta verso -Y."""
import bpy, os
from mathutils import Matrix
Q = os.path.dirname(os.path.abspath(__file__)); K = 1.2
bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.normpath(os.path.join(Q, "../../../_inbox/scaricati/sega_handsaw_wood/handsaw_wood_2k.gltf")))
o = next(o for o in bpy.data.objects if o.type == "MESH"); me = o.data; me.transform(Matrix.Scale(K, 4) @ o.matrix_world); o.matrix_world = Matrix(); o.parent = None; o.name = me.name = "sega"
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
m = bpy.data.materials.new("M_Sega"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); L = nt.links.new; im = {}
for k in ("BC", "ORM", "N_gl"):
    n = im[k] = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(Q, "texture", f"T_Sega_{k}.png")); n.image.colorspace_settings.name = "sRGB" if k == "BC" else "Non-Color"
s = nt.nodes.new("ShaderNodeSeparateColor"); nm = nt.nodes.new("ShaderNodeNormalMap"); L(im["BC"].outputs[0], b.inputs["Base Color"]); L(im["ORM"].outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs["Roughness"]); L(s.outputs[2], b.inputs["Metallic"]); L(im["N_gl"].outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
me.materials.clear(); me.materials.append(m); me.calc_loop_triangles(); bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(Q, "sega_v001.blend"), relative_remap=True)
print("SEGA", len(me.loop_triangles), "misure", [round(x, 3) for x in o.dimensions])
