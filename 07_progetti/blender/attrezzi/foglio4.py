"""Aspiraspine steso sul telo, al sole, con rullo, pinza e mano del gioco per la scala. blender -b --factory-startup -P foglio4.py -> controlli/telo4*.png"""
import os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foglio3.py"), encoding="utf-8").read()
i, j, k = s.index('posa(prendi("epilatore'), s.index("era = set("), s.index('foto("telo3_vicino"')
s = s[:i] + '''posa(prendi("aspiraspine/aspiraspine_v001_uv.blend"), T((-.13, -.16, 0)) @ R(-90, "X"))
posa(prendi("rullo/rullo_v001_uv.blend"), T((-.44, -.15, 0)) @ R(-3, "Z") @ R(-90, "X"))
''' + s[j:k] + '''foto("telo4_vicino", (-.13, -.60, .74), (-.13, -.015, 0), 92, (1000, 1180))
foto("telo4", (-.09, -.95, 1.42), (-.09, 0, 0), 66, (1700, 1000))
'''
exec(compile(s, __file__, "exec"))
