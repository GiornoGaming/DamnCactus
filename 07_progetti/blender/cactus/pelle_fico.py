"""Pelle del fico d'India: T_CactusFico_BC, _N (DirectX), _ORM. Dipinta in 3D: per ogni pixel si calcola il punto della pala e da li' il colore, cosi' non ci sono cuciture. Stessi verdi del cactus a botte.
uv run --no-project --with numpy --with scipy --with opencv-python-headless python pelle_fico.py [1024 per la prova]"""
import sys, os, numpy as np, cv2
from scipy.ndimage import map_coordinates
from concurrent.futures import ThreadPoolExecutor
Q = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, Q)
import forma_fico as FF
from forma_fico import sm
RIS = int(sys.argv[1]) if len(sys.argv) > 1 else 4096; SC = RIS / 4096
srgb = lambda *c: (np.array(c, 'f4') / 255) ** 2.2
def reticolo(s): return np.random.default_rng(s).random((48, 48, 48), 'f4')
def fbm(p, fr, s, ott=3):
    G = reticolo(s); o = 0; a = 1; t = 0
    for i in range(ott): q = p * fr * 2 ** i + 7.3 * i; j = np.floor(q); f = q - j; q = j + f * f * (3 - 2 * f); o = o + a * map_coordinates(G, [q[..., 0], q[..., 1], q[..., 2]], order=1, mode='grid-wrap'); t += a; a *= .5
    return (o / t).astype('f4')
A = np.zeros((RIS, RIS, 3), 'f4') + srgb(96, 146, 120); N = np.zeros((RIS, RIS, 3), 'f4') + np.array([0, 0, 1], 'f4'); R = np.full((RIS, RIS), .45, 'f4'); mix = lambda C, c, t: C + (srgb(*c) - C) * np.clip(t, 0, 1)[..., None]
def pala(nome):
    t = FF.TIPI[nome]; x0, y0, w, h = (int(round(v * SC)) for v in t['rett']); b = max(3, int(12 * SC)); u = (np.arange(-b, w + b) + .5) / w; k = 1 - (np.arange(-b, h + b) + .5) / h
    P = FF.punto(nome, u[None], k[:, None], False).astype('f4'); off = np.array([3.1, 1.7, 5.3], 'f4') * t['seme']; p = P + off; z = P[..., 2]; zz = z / t['L']; th = FF.giro(u)[None]; bordo = np.abs(np.cos(th)) ** 9 * np.ones_like(z)
    g1, g2, g3 = fbm(p, 9, 1), fbm(p, 34, 2), fbm(p, 150, 3); fine = fbm(p, 620, 4, 2); lun = fbm(p * np.array([1, 1, .22], 'f4'), 60, 5)
    C = np.broadcast_to(srgb(104, 156, 116), P.shape) * (.90 + .20 * g2 + .05 * (fine - .5))[..., None]
    C = mix(C, (78, 134, 108), sm(.44, .66, g1) * .55); C = mix(C, (128, 172, 122), sm(.50, .70, fbm(p, 14, 6)) * .45); C = mix(C, (152, 172, 102), sm(.50, .74, fbm(p, 11, 7)) * .30 + bordo * .16)
    C = mix(C, (72, 118, 90), sm(.55, .72, lun) * .22); C = mix(C, (144, 190, 144), bordo * sm(.35, .62, g2) * .35)
    C = mix(C, (134, 156, 104), sm(.16, .02, zz) * .5); C = mix(C, (112, 98, 62), sm(.07, .0, zz) * .40)      # il collo e' piu' vecchio
    sug = sm(.735, .775, fbm(p, 62, 8, 2)) * sm(.45, .6, g1)
    if nome == 'Base': sug = np.maximum(sug, sm(.46, .60, g2 * .55 + g3 * .25 + .32 * sm(.15, .0, z)) * sm(.20, .05, z)); C = mix(C, (186, 128, 78), sm(.12, .0, z) * .22)      # sughero e sabbia ai piedi
    C = mix(C, (158, 122, 80), sug * .75); C = mix(C, (104, 84, 62), sug * sm(.5, .7, g3) * .5)
    H = .00070 * fbm(p, 95, 9, 2) + .00022 * g3 + .00008 * fine + .00050 * sug * (.5 + g3) + .0006 * sm(.14, .03, zz) * fbm(p * np.array([.35, .35, 1.6], 'f4'), 120, 13, 2)
    a = FF.AREOLE[nome]; q = P.reshape(-1, 3); d = np.full(len(q), 1., 'f4')
    for c in a['p'].astype('f4'):
        r = np.abs(q - c).max(-1) < .03; d[r] = np.minimum(d[r], np.linalg.norm(q[r] - c, axis=-1))
    d = d.reshape(z.shape); C = mix(C, (150, 186, 140), sm(.020, .009, d) * .40); C = mix(C, (74, 112, 88), sm(.0105, .0070, d) * .45)      # alone chiaro e orlo scuro attorno a ogni areola
    du = np.gradient(P, axis=1); dv = -np.gradient(P, axis=0); lu, lv = np.linalg.norm(du, axis=-1).clip(1e-6), np.linalg.norm(dv, axis=-1).clip(1e-6); H = cv2.GaussianBlur(H.astype('f4'), (0, 0), max(.6, 1.1 * SC)); gx = (np.gradient(H, axis=1) / lu).clip(-.6, .6); gy = (np.gradient(H, axis=0) / lv).clip(-.6, .6)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Y, X = slice(y0 - b, y0 + h + b), slice(x0 - b, x0 + w + b); A[Y, X] = C; N[Y, X] = n; R[Y, X] = .40 + .10 * (g2 - .5) + .06 * (fine - .5) + .25 * sug + .10 * sm(.1, 0, zz); return nome
with ThreadPoolExecutor(5) as e: print(list(e.map(pala, FF.TIPI)))
# taglio: orlo verde vivo, polpa chiara bagnata, fasci di fibre
cx, cy, rg = (v * SC for v in FF.POLPA); m = int(rg * 1.08); yy, xx = np.mgrid[-m:m, -m:m].astype('f4'); an = np.arctan2(yy, xx); q = np.hypot(xx, yy) / rg; p3 = np.stack([xx / rg * .13, yy / rg * .13, 0 * xx], -1) + 9; nn, nf = fbm(p3, 30, 11), fbm(p3 * np.array([1, 3, 1], 'f4'), 90, 12); q2 = q * (1 + .03 * np.sin(3 * an + .6)) + .10 * (nn - .5)
C = np.broadcast_to(srgb(226, 234, 172), xx.shape + (3,)); C = mix(C, (194, 216, 112), sm(.25, .62, q2 + .25 * (nf - .5))); C = mix(C, (136, 186, 44), sm(.62, .84, q2 + .14 * (nf - .5))); C = mix(C, (94, 146, 42), sm(.92, .99, q)); C = mix(C, (178, 206, 104), sm(.56, .66, nf) * sm(.8, .5, q) * .55)
Y, X = slice(int(cy) - m, int(cy) + m), slice(int(cx) - m, int(cx) + m); A[Y, X] = C; R[Y, X] = .20 + .10 * nn; h = nf * 3; n = np.stack([-np.gradient(h, axis=1), -np.gradient(h, axis=0), np.ones_like(h)], -1); N[Y, X] = n / np.linalg.norm(n, axis=-1, keepdims=True)
s = lambda v: int(v * SC); f = np.random.default_rng(2).normal(0, 1, (s(256) + 1, s(256) + 1)).astype('f4'); f = cv2.GaussianBlur(f, (0, 0), 14 * SC); f /= f.std(); A[s(3160):s(3160) + f.shape[0], s(2560):s(2560) + f.shape[1]] = srgb(236, 214, 158) * (1 + .06 * f)[..., None]; R[s(3160):s(3416), s(2560):s(2816)] = .8      # areole, dove le cerca crea_botte.py
w = lambda n, a: cv2.imwrite(f'{Q}texture/T_CactusFico_{n}.png', a[..., ::-1]); w('BC', np.clip(np.clip(A, 0, 1) ** (1 / 2.2) * 255, 30, 243).round().astype('u1')); w('N', ((N * .5 + .5) * 255).round().astype('u1')); w('ORM', (np.stack([np.ones_like(R), np.clip(R, .1, 1), np.zeros_like(R)], -1) * 255).astype('u1'))
