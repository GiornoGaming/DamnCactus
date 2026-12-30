"""Pubblica il sacchetto: FBX in centimetri come fa passi.py, texture in 03_texture/asset/sacchetto. blender -b sacchetto_v001_uv.blend --python pubblica_sacchetto.py   (non salva il .blend)"""
import bpy, os, shutil
from mathutils import Matrix
Q = os.path.dirname(os.path.abspath(__file__)); G = os.path.abspath(Q + "/../../.."); f, t = G + "/02_modelli/props/sacchetto", G + "/03_texture/asset/sacchetto"; os.makedirs(f, exist_ok=True); os.makedirs(t, exist_ok=True)
o = bpy.data.objects["SM_Sacchetto"]; m = o.modifiers.new("Triangola", "TRIANGULATE"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=m.name)
o.data.transform(Matrix.Scale(100, 4)); o.data.materials[0].name = "Corpo"; bpy.context.scene.unit_settings.scale_length = .01
for k in bpy.context.scene.objects: k.select_set(k is o)
bpy.ops.export_scene.fbx(filepath=f + "/SM_Sacchetto.fbx", use_selection=True, object_types={"MESH"}, axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="FACE", use_tspace=False, bake_anim=False)
for n in ("BC", "N", "ORM"): shutil.copyfile(f"{Q}/texture/T_Sacchetto_{n}.png", f"{t}/T_Sacchetto_{n}.png")
import numpy as np; v = np.array([p.co[:] for p in o.data.vertices]); a = v[(v[:, 2] > 25)]; print("ESITO sacchetto", len(o.data.polygons), v.min(0), v.max(0), "bocca", a.mean(0))
