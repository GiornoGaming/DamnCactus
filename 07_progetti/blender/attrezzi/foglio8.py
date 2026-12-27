"""Decespugliatore fra motosega e bocca dell'aspiraspine (zona 5) con la mano, poi visto da chi gioca. blender -b --factory-startup -P foglio8.py -> controlli/telo8*.png"""
import os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foglio3.py"), encoding="utf-8").read()
i, j, k = s.index('posa(prendi("epilatore'), s.index("era = set("), s.index('foto("telo3_vicino"')
s = s[:i] + '''posa(prendi("motosega/motosega_v001_uv.blend"), T((-.95, -.42, 0)) @ R(-90, "X"))
dec = prendi("decespugliatore/decespugliatore_v001_uv.blend"); posa(dec, T((-.50, -.62, 0)) @ R(-90, "X"))
posa(prendi("aspiraspine_bocca/bocca_v001_uv.blend"), T((-.12, -.42, 0)) @ R(-90, "X"))
''' + s[j:k] + '''foto("telo8", (-.36, -1.45, 2.15), (-.36, -.08, 0), 58, (1700, 1250))
for o in dec: o.matrix_world = T((.50, 0, .45)) @ R(0, "X") @ o.matrix_world
for o in sc.objects:
    if o.type == "MESH" and o not in dec and o.name != "Plane": o.hide_render = True
foto("telo8_gioco", (-.12, -.42, 1.02), (0, .42, .46), 27, (1300, 1000))
'''
exec(compile(s, __file__, "exec"))
