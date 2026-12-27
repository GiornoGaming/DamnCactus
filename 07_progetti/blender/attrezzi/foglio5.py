"""Motosega e tutta la fila degli attrezzi stesi sul telo, con la mano del gioco. blender -b --factory-startup -P foglio5.py -> controlli/telo5*.png"""
import os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foglio3.py"), encoding="utf-8").read()
i, j, k = s.index('posa(prendi("epilatore'), s.index("era = set("), s.index('foto("telo3_vicino"')
fila = [("cannuccia", -1.30, 1), ("pinzette", -1.17, 1), ("pettine", -1.03, 1), ("nastro", -.85, 1), ("pinza", -.66, 1), ("rullo", -.44, 1), ("rasoio", -.20, 1), ("epilatore", -.04, 1), ("aspiraspine", .22, 1)]
s = s[:i] + "".join(f'posa(prendi("{n}/" + next(f for f in sorted(os.listdir(os.path.join(Q, "..", "{n}"))) if f.endswith("_uv.blend"))), T(({x}, -.15, 0)) @ R(-90, "X"))\n' for n, x, _ in fila) + '''posa(prendi("motosega/motosega_v001_uv.blend"), T((.62, -.30, 0)) @ R(-90, "X"))
''' + s[j:k].replace("T((.24, -.02, 0))", "T((.98, -.02, 0))") + '''foto("telo5_vicino", (.62, -.75, 1.25), (.62, .04, 0), 60, (900, 1100))
foto("telo5", (-.14, -1.9, 2.5), (-.14, .06, 0), 41, (2800, 760))
'''
exec(compile(s, __file__, "exec"))
