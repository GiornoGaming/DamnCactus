"""Colori del sacchetto: base di Fab (Stylized Burlap Sack, Mohamed Mrigua, CC-BY), rivista per il deserto di Damn Cactus.
Schiarisce le macchie scure, scalda la iuta, impolvera il fondo d'arancio. Mappe piatte sulle UV; normali in verso DirectX.
pos.npy e' salvata da Blender dal basso in alto: qui si capovolge.
Uso: uv run --no-project --with numpy --with scipy --with pillow python veste_sacchetto.py"""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
Q = os.path.dirname(os.path.abspath(__file__)) + "/texture/"
im = lambda n: np.asarray(Image.open(Q + n).convert("RGB")).astype(np.float32) / 255
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bc, orm, no = im("T_Sacchetto_BaseColor.png"), im("T_Sacchetto_ORM.png"), im("T_Sacchetto_Normal_GL.png"); pos = np.nan_to_num(np.load(Q + "pos.npy")[::-1].astype(np.float32)); buco = np.abs(pos).sum(-1) < 1e-6
print("texel senza posizione", buco.mean()); ix = distance_transform_edt(buco, return_indices=True)[1]; pos = pos[ix[0], ix[1]]; z = pos[..., 2]
L = bc @ np.array([.3, .59, .11], np.float32); pieno = ~buco
piatta = gaussian_filter((no[..., 2] < .62).astype(np.float32), 2.5); piatta = np.clip(piatta * 2.2, 0, 1)[..., None]      # raggi finiti sul retro della stoffa: li' il rilievo si spegne
orm = orm.copy(); orm[..., 0] = np.maximum(orm[..., 0], piatta[..., 0] * .9); giusti = (pieno & (piatta[..., 0] < .1)).astype(np.float32); w = gaussian_filter(giusti, 26) + 1e-4; largo = gaussian_filter(L * giusti, 26) / w; med = np.median(L[pieno]); print("mediana", med, "scuri <.25:", (L[pieno] < .25).mean())
det = np.clip(L / np.maximum(largo, .03), .84, 1.30)      # trama della iuta, senza le macchie larghe
det = det * (1 - piatta[..., 0]) + piatta[..., 0]; largo = np.where(w > .02, largo, med)
piano = med * (largo / med) ** .20      # le macchie restano, molto piu' leggere
N = np.clip(piano * det ** .85, 0, 1); N = N * (.55 / np.median(N[pieno]))
N = N * (.55 + .45 * orm[..., 0]); f = pos * 5.; onda = sum(np.sin(f @ np.array(v, np.float32) + q) for v, q in (((1.3, 2.1, .7), 0), ((-2.2, .9, 1.9), 2), ((.8, -1.7, 2.9), 4), ((3.7, 2.9, -2.1), 1))) / 4      # variazione larga, continua tra le isole
N = N * (1 + .10 * onda); C = N[..., None] * (np.array([1.24, .97, .63], np.float32) + np.array([.05, .0, -.06], np.float32) * onda[..., None])
p = sm(.36, .0, z + .06 * onda) * .55 * (.6 + .4 * sm(.8, 1.2, det)); C = C * (1 - p[..., None]) + np.array([.70, .41, .22], np.float32) * (.55 + .8 * N[..., None]) * p[..., None]      # sabbia sul fondo
# trama grossa della iuta: fili sopra e sotto, sulle UV (densita' uguale su tutte le isole)
yy, xx = np.mgrid[0:C.shape[0], 0:C.shape[1]].astype(np.float32); PASSO = 11.; fx, fy = xx / PASSO + .22 * np.sin(yy / 37), yy / PASSO + .22 * np.sin(xx / 41); pari = (np.floor(fx) + np.floor(fy)) % 2
bx, by = np.sin(np.pi * (fx % 1)), np.sin(np.pi * (fy % 1)); alto = np.where(pari > 0, bx ** .7 * (.45 + .55 * by), by ** .7 * (.45 + .55 * bx)); trama = .72 + .42 * alto
C = C * trama[..., None]
# toppa di tela blu smorta, cucita a mano col filo chiaro
X0, Z0, LX, LZ = -.20, .36, .150, .125; a_ = np.radians(9); u, v = pos[..., 0] - X0, z - Z0; u, v = u * np.cos(a_) + v * np.sin(a_), v * np.cos(a_) - u * np.sin(a_); u, v = u + .010 * np.sin(v * 38), v + .010 * np.sin(u * 33 + 1)
fronte = pos[..., 1] < -.02; q = np.maximum(np.abs(u) / LX, np.abs(v) / LZ); toppa = (q < 1) & fronte; giro = np.where(np.abs(u) / LX > np.abs(v) / LZ, v, u); punto = (np.abs(q - .87) < .055) & ((giro * 30) % 1 < .58) & fronte; orlo = (np.abs(q - 1) < .05) & fronte
C = np.where(toppa[..., None], np.array([.40, .42, .43], np.float32) * (.62 + .75 * N[..., None]) * (.86 + .2 * alto[..., None]), C); C = np.where(orlo[..., None], C * .55, C); C = np.where(punto[..., None], np.array([.90, .82, .64], np.float32), C); print("toppa", toppa.mean())
C = np.clip(C, 30 / 255, 243 / 255); sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(Q + n)
sv(C, "T_Sacchetto_BC.png"); n = no * (1 - piatta) + np.array([.5, .5, 1], np.float32) * piatta; v = n * 2 - 1; n = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5
alza = gaussian_filter(alto + 1.2 * punto + .5 * toppa, .8); gy, gx = np.gradient(alza); n = n * 2 - 1; n[..., 0] -= gx * .75; n[..., 1] += gy * .75; n = n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5      # rilievo dei fili, prima del verso DirectX
n[..., 1] = 1 - n[..., 1]; sv(n, "T_Sacchetto_N.png"); o = orm.copy(); o[..., 1] = np.clip(o[..., 1] * .3 + .64, 0, .96); o[..., 2] = 0; sv(o, "T_Sacchetto_ORM.png"); print("fatto", C[pieno].mean(0) * 255)
