"""Sega di libreria (Handsaw Wood, Konrad Szalankiewicz, Poly Haven, CC0): stessi disegni, colori piu' caldi e un po' piu' accesi, vicini agli attrezzi del disegno. uv run --no-project --with numpy --with pillow python colora.py"""
import os, numpy as np
from PIL import Image
Q = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(Q, "../../../_inbox/scaricati/sega_handsaw_wood/textures/handsaw_wood_")
a = lambda n: np.asarray(Image.open(S + n + "_2k.jpg").convert("RGB"), np.float32) / 255
bc, arm, nor = a("diff"), a("arm"), a("nor_gl"); lin = bc ** 2.2; me = arm[..., 2:3]; g = lin.mean(-1, keepdims=True)
ruggine = np.clip((lin[..., :1] - lin[..., 2:]) / (g + .01) - .35, 0, 1) * me
legno = (g + (lin - g) * 1.18) * [1.42, 1.06, .74]; ferro = (g + (lin - g) * 1.25) * ([1.50, 1.36, 1.20] + ruggine * np.array([.25, -.08, -.30]))
o = np.clip(legno * (1 - me) + ferro * me, 0, 1) ** (1 / 2.2); im = lambda v, n: Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(Q, "texture", n))
im(np.clip(o, 30 / 255, 243 / 255), "T_Sega_BC.png"); im(arm, "T_Sega_ORM.png"); im(nor, "T_Sega_N_gl.png")
print("medie sRGB prima/dopo", [[int(x * 255) for x in v[(me[..., 0] > .5) == k].mean(0)] for k in (False, True) for v in (bc, o)])
