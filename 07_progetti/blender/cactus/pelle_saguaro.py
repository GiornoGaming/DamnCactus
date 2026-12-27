"""Pelle del saguaro: T_CactusSaguaro_BC, _N (DirectX), _ORM. Tre strisce (fusto basso, fusto alto, bracci) che si ripetono attorno senza cuciture, piu' taglio e areole.
uv run --no-project --with numpy --with scipy --with opencv-python-headless python pelle_saguaro.py [1024 per la prova]"""
import sys, os, numpy as np, cv2
from scipy.ndimage import map_coordinates
from concurrent.futures import ThreadPoolExecutor
Q = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, Q)
import forma_saguaro as FS
from forma_saguaro import sm, TAU
RIS = int(sys.argv[1]) if len(sys.argv) > 1 else 4096; SC = RIS / 4096
srgb = lambda *c: (np.array(c, 'f4') / 255) ** 2.2
GR = {s: np.random.default_rng(s).random((48, 48, 48), 'f4') for s in range(1, 15)}
def fbm(p, fr, s, ott=3):
    o = 0; a = 1; t = 0
    for i in range(ott): q = p * fr * 2 ** i + 7.3 * i; j = np.floor(q); f = q - j; q = j + f * f * (3 - 2 * f); o = o + a * map_coordinates(GR[s], [q[..., 0], q[..., 1], q[..., 2]], order=1, mode='grid-wrap'); t += a; a *= .5
    return (o / t).astype('f4')
A = np.zeros((RIS, RIS, 3), 'f4') + srgb(88, 138, 114); N = np.zeros((RIS, RIS, 3), 'f4') + np.array([0, 0, 1], 'f4'); R = np.full((RIS, RIS), .5, 'f4'); mix = lambda C, c, t: C + (srgb(*c) - C) * np.clip(t, 0, 1)[..., None]
def striscia(nome):
    x0, y0, w, h = (int(round(v * SC)) for v in FS.STRISCE[nome]); b = max(3, int(14 * SC)); fusto = nome != 'braccio'; t = FS.TIPI['Fusto' if fusto else 'Grande']; lungo = FS.LF / 2 if fusto else FS.LB; giro = t['giro']; meta = TAU * t['R'] / 2
    q = ((np.arange(-b, w + b) + .5) / w * giro)[None]; y = (np.arange(-b, h + b) + .5) / h; s = ((FS.LF if nome == 'alto' else lungo) - y * lungo if fusto else y * lungo)[:, None]; q, s = np.broadcast_arrays(q, s); d, f = FS.coste(giro, q, s)
    th = q / giro * TAU; ra = meta / TAU; P = np.stack([ra * np.cos(th), ra * np.sin(th), s], -1).astype('f4'); p = P + np.array([2.3, 4.1, 1.9], 'f4') * (1 if fusto else 3); da = np.hypot((f - np.round(f)) * FS.PASSO, d * .5 * meta / giro); i = np.round(q) % giro
    g1, g2, g3 = fbm(p, 7, 1), fbm(p, 30, 2), fbm(p, 130, 3); fine = fbm(p, 560, 4, 2); lun = fbm(p * np.array([1, 1, .18], 'f4'), 45, 5); solco = sm(.45, 1, d); cresta = sm(.42, 0, d)
    C = np.broadcast_to(srgb(100, 148, 104), P.shape) * (.90 + .20 * g2 + .06 * (fine - .5))[..., None] * (1 + .05 * np.sin(i * 2.4 + 1))[..., None]
    C = mix(C, (74, 126, 94), sm(.44, .66, g1) * .50); C = mix(C, (126, 166, 110), sm(.50, .72, fbm(p, 11, 6)) * .42); C = mix(C, (58, 100, 72), solco * .55 + sm(.5, .75, lun) * .18); C = mix(C, (144, 184, 128), cresta * sm(.30, .62, g2) * .45); C = mix(C, (150, 160, 104), cresta * sm(.52, .74, fbm(p, 17, 7)) * .30)
    sug = sm(.70, .76, fbm(p, 58, 8, 2)) * sm(.48, .62, g1) * .8
    if fusto: sug = np.maximum(sug, sm(.46, .60, g2 * .5 + g3 * .25 + .32 * sm(.30, .0, s)) * sm(.42, .10, s)); C = mix(C, (186, 128, 78), sm(.16, .0, s) * .30)
    graffio = sm(.80, .86, fbm(p * np.array([1, 1, .10], 'f4'), 150, 9, 1)) * sm(.55, .7, g1) * cresta; sug = np.maximum(sug, graffio * .7)
    C = mix(C, (150, 124, 86), sug * .66); C = mix(C, (100, 82, 60), sug * sm(.5, .7, g3) * .45); tf = np.round(f) - (f - s / FS.PASSO); c0 = (tf * FS.PASSO > FS.TIPI['Fusto']['da']) if fusto else 1.0      # niente alone dove il ciuffo non c'e'
    C = mix(C, (158, 190, 146), sm(.030, .015, da) * .45 * c0); C = mix(C, (74, 106, 74), sm(.0165, .0115, da) * .5 * c0)
    H = .0009 * fbm(p, 80, 10, 2) + .00035 * g3 + .00012 * fine + .0008 * sug * (.5 + g3) + .0007 * lun * (.4 + solco); H = cv2.GaussianBlur(H.astype('f4'), (0, 0), max(.6, 1.1 * SC)); gx = (np.gradient(H, axis=1) / (meta / w)).clip(-.6, .6); gy = (np.gradient(H, axis=0) / (lungo / h)).clip(-.6, .6)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Y, X = slice(max(y0 - b, 0), y0 + h + b), slice(max(x0 - b, 0), x0 + w + b); A[Y, X] = C; N[Y, X] = n; R[Y, X] = .44 + .10 * (g2 - .5) + .06 * (fine - .5) + .25 * sug + .06 * solco; return nome
with ThreadPoolExecutor(3) as e: print(list(e.map(striscia, FS.STRISCE)))
# taglio: orlo verde, polpa chiara, un anello di fibre legnose come nel saguaro vero
cx, cy, rg = (v * SC for v in FS.POLPA); m = int(rg * 1.05); yy, xx = np.mgrid[-m:m, -m:m].astype('f4'); an = np.arctan2(yy, xx); q = np.hypot(xx, yy) / rg; p3 = np.stack([xx / rg * .13, yy / rg * .13, 0 * xx], -1) + 9; nn, nf = fbm(p3, 30, 11), fbm(p3, 120, 12); q2 = q * (1 + .03 * np.sin(5 * an + .6)) + .10 * (nn - .5)
C = np.broadcast_to(srgb(212, 224, 142), xx.shape + (3,)); C = mix(C, (180, 208, 92), sm(.34, .66, q2 + .2 * (nf - .5))); C = mix(C, (136, 186, 50), sm(.70, .86, q2)); C = mix(C, (88, 140, 44), sm(.90, .98, q)); vasi = np.exp(-((q2 - .50) / .030) ** 2) * sm(.1, .5, np.sin(an * 14)); C = mix(C, (176, 150, 92), vasi * .85); raggi = np.sin(an * 56 + 3 * nn) * sm(.2, .4, q2) * sm(.85, .7, q2); C = C * (1 + .05 * raggi)[..., None]
Y, X = slice(int(cy) - m, int(cy) + m), slice(int(cx) - m, int(cx) + m); A[Y, X] = C; R[Y, X] = .34 + .12 * nn + .2 * vasi; h = nf * 3 + vasi * 2; n = np.stack([-np.gradient(h, axis=1), -np.gradient(h, axis=0), np.ones_like(h)], -1); N[Y, X] = n / np.linalg.norm(n, axis=-1, keepdims=True)
k = int(128 * SC); ax, ay = (int(v * SC) for v in FS.AREOLA); f = np.random.default_rng(2).normal(0, 1, (2 * k, 2 * k)).astype('f4'); f = cv2.GaussianBlur(f, (0, 0), 14 * SC); f /= f.std(); A[ay - k:ay + k, ax - k:ax + k] = srgb(222, 194, 134) * (1 + .06 * f)[..., None]; R[ay - k:ay + k, ax - k:ax + k] = .8
w = lambda n, a: cv2.imwrite(f'{Q}texture/T_CactusSaguaro_{n}.png', a[..., ::-1]); w('BC', np.clip(np.clip(A, 0, 1) ** (1 / 2.2) * 255, 30, 243).round().astype('u1')); w('N', ((N * .5 + .5) * 255).round().astype('u1')); w('ORM', (np.stack([np.ones_like(R), np.clip(R, .1, 1), np.zeros_like(R)], -1) * 255).astype('u1'))
