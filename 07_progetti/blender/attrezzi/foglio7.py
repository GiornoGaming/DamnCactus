"""Bocca dell'aspiraspine accanto allo zaino e alla mano, poi vista da chi gioca, chiusa e allungata. blender -b --factory-startup -P foglio7.py -> controlli/telo7*.png"""
import os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foglio3.py"), encoding="utf-8").read()
i, j, k = s.index('posa(prendi("epilatore'), s.index("era = set("), s.index('foto("telo3_vicino"')
s = s[:i] + '''posa(prendi("aspiraspine/aspiraspine_v001_uv.blend"), T((-.50, -.20, 0)) @ R(-90, "X"))
boc = prendi("aspiraspine_bocca/bocca_v001_uv.blend"); CANNA = "canna_dentro collo_bocca anello_bocca imbuto denti ribattini griglia nastro_bocca spine".split(); canna = [o for o in boc if o.name.split(".")[0] in CANNA]; assert len(canna) == 9, [o.name for o in boc]
posa(boc, T((-.17, -.34, 0)) @ R(-90, "X"))
''' + s[j:k] + '''foto("telo7", (-.17, -1.05, 1.55), (-.17, -.02, 0), 62, (1500, 1150))
for o in boc: o.matrix_world = T((0, 0, .30)) @ o.matrix_world
foto("telo7_gioco", (-.23, -.42, .62), (-.17, .30, .34), 30, (1100, 1000))
for o in canna: o.matrix_world = T((0, .20, 0)) @ o.matrix_world
foto("telo7_lunga", (-.23, -.42, .62), (-.17, .30, .34), 30, (1100, 1000))
'''
exec(compile(s, __file__, "exec"))
