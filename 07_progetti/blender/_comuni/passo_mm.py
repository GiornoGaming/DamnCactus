"""Quanti millimetri misura un texel di ogni oggetto: blender -b <nome>_v001.blend -P passo_mm.py"""
import bpy, numpy as np
for o in bpy.data.objects:
    if o.type == "MESH" and o.name != "Vetro":
        u = o.data.uv_layers[0].data; a = b = 0
        for p in o.data.polygons: q = [u[i].uv for i in p.loop_indices]; a += abs((q[1] - q[0]).cross(q[2] - q[0])) / 2; b += p.area
        print("PASSO", o.name, round((b / a) ** .5 * 1000 / 2048, 3), "area cm2", round(b * 1e4))
