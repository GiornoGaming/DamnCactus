"""Pelle della cholla: T_CactusCholla_BC, _N (DirectX), _ORM. Come pelle_fico.py: per ogni pixel il punto vero sulla forma, quindi niente cuciture.
uv run --no-project --with numpy --with scipy --with opencv-python-headless python pelle_cholla.py [1024 per la prova]"""
import sys, os, numpy as np, cv2
from scipy.ndimage import map_coordinates
from concurrent.futures import ThreadPoolExecutor
Q = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, Q)
import forma_cholla as FC
from forma_cholla import sm
RIS = int(sys.argv[1]) if len(sys.argv) > 1 else 4096; SC = RIS / 4096
srgb = lambda *c: (np.array(c, 'f4') / 255) ** 2.2
GR = {s: np.random.default_rng(s).random((48, 48, 48), 'f4') for s in range(1, 15)}
def fbm(p, fr, s, ott=3):
    o = 0; a = 1; t = 0
    for i in range(ott): q = p * fr * 2 ** i + 7.3 * i; j = np.floor(q); f = q - j; q = j + f * f * (3 - 2 * f); o = o + a * map_coordinates(GR[s], [q[..., 0], q[..., 1], q[..., 2]], order=1, mode='grid-wrap'); t += a; a *= .5
    return (o / t).astype('f4')
A = np.zeros((RIS, RIS, 3), 'f4') + srgb(88, 138, 110); N = np.zeros((RIS, RIS, 3), 'f4') + np.array([0, 0, 1], 'f4'); R = np.full((RIS, RIS), .5, 'f4'); mix = lambda C, c, t: C + (srgb(*c) - C) * np.clip(t, 0, 1)[..., None]
def pezzo(nome):
    t = FC.TIPI[nome]; x0, y0, w, h = (int(round(v * SC)) for v in t['rett']); b = max(3, int(10 * SC)); u = ((np.arange(-b, w + b) + .5) / w)[None]; k = (1 - (np.arange(-b, h + b) + .5) / h)[:, None]
    P = FC.punto(nome, u % 1, k).astype('f4'); s = np.clip(k, 0, 1) * FC.ASSI[nome]['l'][-1]; u, s = np.broadcast_arrays(u % 1, s); c, d, f = FC._coste(nome, u, s); p = P + np.array([2.3, 4.1, 1.9], 'f4') * t['seme']; z = P[..., 2]
    da = np.hypot((f - np.round(f)) * t['passo'], d * .5 * FC.TAU * t['R'] / t['coste']); fuori = s < t['da'] - .4 * t['passo']; da = np.where(fuori, 1, da)      # metri dal ciuffo piu' vicino
    g1, g2, g3 = fbm(p, 10, 1), fbm(p, 38, 2), fbm(p, 160, 3); fine = fbm(p, 640, 4, 2); solco = sm(.45, 1, d); cresta = sm(.45, 0, d)
    C = np.broadcast_to(srgb(98, 146, 100), P.shape) * (.90 + .20 * g2 + .06 * (fine - .5))[..., None]
    C = mix(C, (72, 122, 88), sm(.44, .66, g1) * .50); C = mix(C, (128, 164, 104), sm(.50, .72, fbm(p, 15, 6)) * .45); C = mix(C, (56, 98, 68), solco * .55); C = mix(C, (142, 178, 118), cresta * sm(.3, .62, g2) * .45)
    C = mix(C, (150, 164, 104), sm(.06, 0, s) * .5)
    sug = sm(.70, .76, fbm(p, 66, 8, 2)) * sm(.48, .62, g1) * .8
    if nome == 'Tronco': sug = np.maximum(sug, sm(.44, .60, g2 * .5 + g3 * .25 + .30 * sm(.13, .0, z)) * sm(.18, .04, z)); C = mix(C, (186, 128, 78), sm(.10, .0, z) * .30)      # piede legnoso e sabbia
    C = mix(C, (146, 120, 78), sug * .62); C = mix(C, (100, 82, 60), sug * sm(.5, .7, g3) * .5); C = mix(C, (150, 184, 136), sm(.016, .008, da) * .45); C = mix(C, (70, 104, 70), sm(.0085, .0058, da) * .5)
    H = .00060 * fbm(p, 100, 9, 2) + .00022 * g3 + .00008 * fine + .00060 * sug * (.5 + g3) + .00050 * fbm(p * np.array([1, 1, .25], 'f4'), 130, 5, 2) * (.4 + solco)
    du = np.gradient(P, axis=1); dv = -np.gradient(P, axis=0); lu, lv = np.linalg.norm(du, axis=-1).clip(1e-6), np.linalg.norm(dv, axis=-1).clip(1e-6); H = cv2.GaussianBlur(H.astype('f4'), (0, 0), max(.6, 1.1 * SC)); gx = (np.gradient(H, axis=1) / lu).clip(-.6, .6); gy = (np.gradient(H, axis=0) / lv).clip(-.6, .6)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Y, X = slice(max(y0 - b, 0), y0 + h + b), slice(max(x0 - b, 0), x0 + w + b); A[Y, X] = C; N[Y, X] = n; R[Y, X] = .46 + .10 * (g2 - .5) + .06 * (fine - .5) + .25 * sug + .06 * solco; return nome
with ThreadPoolExecutor(4) as e: print(list(e.map(pezzo, FC.TIPI)))
cx, cy, rg = (v * SC for v in FC.POLPA); m = int(rg * 1.08); yy, xx = np.mgrid[-m:m, -m:m].astype('f4'); an = np.arctan2(yy, xx); q = np.hypot(xx, yy) / rg; p3 = np.stack([xx / rg * .13, yy / rg * .13, 0 * xx], -1) + 9; nn, nf = fbm(p3, 30, 11), fbm(p3, 110, 12); q2 = q * (1 + .04 * np.sin(5 * an + .6)) + .12 * (nn - .5)
C = np.broadcast_to(srgb(206, 220, 132), xx.shape + (3,)); C = mix(C, (168, 204, 76), sm(.15, .50, q2 + .2 * (nf - .5))); C = mix(C, (118, 172, 44), sm(.45, .78, q2)); C = mix(C, (84, 138, 42), sm(.86, .97, q)); C = mix(C, (226, 234, 168), np.exp(-((q2 - .42) / .05) ** 2) * sm(.4, .6, nf) * .7)      # piu' verde del fico, come nel disegno
Y, X = slice(int(cy) - m, int(cy) + m), slice(int(cx) - m, int(cx) + m); A[Y, X] = C; R[Y, X] = .34 + .12 * nn; h = nf * 3; n = np.stack([-np.gradient(h, axis=1), -np.gradient(h, axis=0), np.ones_like(h)], -1); N[Y, X] = n / np.linalg.norm(n, axis=-1, keepdims=True)
s = lambda v: int(v * SC); f = np.random.default_rng(2).normal(0, 1, (s(256) + 1, s(256) + 1)).astype('f4'); f = cv2.GaussianBlur(f, (0, 0), 14 * SC); f /= f.std(); A[s(3160):s(3160) + f.shape[0], s(2560):s(2560) + f.shape[1]] = srgb(226, 202, 146) * (1 + .06 * f)[..., None]; R[s(3160):s(3416), s(2560):s(2816)] = .8      # areole, dove le cerca crea_botte.py
w = lambda n, a: cv2.imwrite(f'{Q}texture/T_CactusCholla_{n}.png', a[..., ::-1]); w('BC', np.clip(np.clip(A, 0, 1) ** (1 / 2.2) * 255, 30, 243).round().astype('u1')); w('N', ((N * .5 + .5) * 255).round().astype('u1')); w('ORM', (np.stack([np.ones_like(R), np.clip(R, .1, 1), np.zeros_like(R)], -1) * 255).astype('u1'))
