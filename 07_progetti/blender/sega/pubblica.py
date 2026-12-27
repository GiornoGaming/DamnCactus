"""Esporta SM_Sega in centimetri e le sue texture (normal in DirectX). blender -b sega_v001.blend -P pubblica.py"""
import bpy, os, shutil, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); G = os.path.normpath(os.path.join(Q, "../../..")); f, t = G + "/02_modelli/props/sega", G + "/03_texture/asset/sega"
for d in (f, t): os.makedirs(d, exist_ok=True)
from mathutils import Matrix
o = bpy.data.objects["sega"]; o.data.transform(Matrix.Scale(100, 4)); o.name = o.data.name = "SM_Sega"; o.data.materials[0].name = "Corpo"; bpy.context.scene.unit_settings.scale_length = .01
for k in bpy.context.scene.objects: k.select_set(k is o)
bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.fbx(filepath=f + "/SM_Sega.fbx", use_selection=True, object_types={"MESH"}, axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="FACE", use_tspace=False, bake_anim=False)
for k in ("BC", "ORM"): shutil.copyfile(f"{Q}/texture/T_Sega_{k}.png", f"{t}/T_Sega_{k}.png")
