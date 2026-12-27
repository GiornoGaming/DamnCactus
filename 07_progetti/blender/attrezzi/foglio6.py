"""Coltellino fra cannuccia, pinzette e sega, con la mano del gioco: la fila dei tagli. blender -b --factory-startup -P foglio6.py -> controlli/telo6*.png"""
import os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foglio3.py"), encoding="utf-8").read()
i, j, k = s.index('posa(prendi("epilatore'), s.index("era = set("), s.index('foto("telo3_vicino"')
s = s[:i] + '''posa(prendi("cannuccia/cannuccia_v001_uv.blend"), T((-.56, -.15, 0)) @ R(-90, "X"))
posa(prendi("pinzette/pinzette_v001_uv.blend"), T((-.42, -.15, 0)) @ R(-90, "X"))
posa(prendi("coltellino/coltellino_v001_uv.blend"), T((-.27, -.15, 0)) @ R(-90, "X"))
sg = prendi("sega/sega_v001.blend"); posa(sg, Matrix()); bpy.context.view_layer.update()
q = [o.matrix_world @ v.co for o in sg for v in o.data.vertices]; e = [max(p[a] for p in q) - min(p[a] for p in q) for a in range(3)]; print("SEGA", e)
lungo, corto = e.index(max(e)), e.index(min(e))
if corto != 2: posa(sg, R(90, "XYZ"[3 - corto - 2] if corto < 2 else "X"))
q = [o.matrix_world @ v.co for o in sg for v in o.data.vertices]; e = [max(p[a] for p in q) - min(p[a] for p in q) for a in range(3)]
if e[0] > e[1]: posa(sg, R(90, "Z"))
q = [o.matrix_world @ v.co for o in sg for v in o.data.vertices]; m = [(max(p[a] for p in q) + min(p[a] for p in q)) / 2 for a in range(3)]; posa(sg, T((.00 - m[0], .05 - m[1], 0)))
''' + s[j:k] + '''foto("telo6_vicino", (-.27, -.42, .62), (-.27, -.02, 0), 70, (900, 1000))
foto("telo6", (-.14, -.95, 1.65), (-.14, .03, 0), 62, (1700, 1150))
'''
exec(compile(s, __file__, "exec"))
