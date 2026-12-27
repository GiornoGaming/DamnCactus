"""Forma delle pale del fico d'India, solo numpy: la usano crea_fico.py (mesh) e pelle_fico.py (texture dipinta punto per punto sulla forma, senza cuciture).
Ogni pala nel suo spazio: origine = attacco, +Z verso la punta, X = larghezza, -Y = faccia davanti. Metri, prima dell'ingrandimento del gioco (come il cactus a uovo)."""
import numpy as np
pi, TAU = np.pi, 2 * np.pi
sm = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
F = 1.30 / 1077      # metri per pixel del ritaglio 1120x1280 del disegno (render/fico_disegno.png), terra a y = 1192
# L lunghezza, W larghezza, S spessore/larghezza, m e n griglia, rett = (x, y, w, h) nell'atlante 4096; collo = quanto e' stretto l'attacco
TIPI = {
 'Base':      dict(L=.612, W=.418, S=.27, m=88, n=56, rett=(16, 16, 2536, 1732), collo=.50, piega=.02, storta=.0, seme=1),
 'Grande':    dict(L=.500, W=.335, S=.24, m=80, n=50, rett=(16, 1792, 2200, 1500), collo=.27, piega=.09, storta=.03, seme=2),
 'Media':     dict(L=.366, W=.252, S=.25, m=64, n=42, rett=(2592, 936, 1480, 1060), collo=.30, piega=-.06, storta=-.02, seme=3),
 'Piccola':   dict(L=.236, W=.170, S=.30, m=44, n=30, rett=(2912, 2032, 1000, 700), collo=.32, piega=.05, storta=.02, seme=4),
 'Tagliata':  dict(L=.420, W=.262, S=.33, m=64, n=34, rett=(2592, 16, 1480, 890), collo=.36, piega=.04, storta=.02, seme=5, taglio=(.262, -.42, 1.15))}
POLPA = (2580, 2320, 280)      # centro e raggio del taglio nell'atlante
def _prof(t):
    q = np.array([(0, t['collo'], t['collo'] / t['S'] * .80), (.05, t['collo'] * 1.02, t['collo'] / t['S'] * .72), (.18, .62 if t['collo'] < .45 else .72, .92), (.38, .88, 1.0), (.60, 1.0, 1.0), (.77, .95, .93), (.89, .74, .78), (.96, .46, .52), (1, 0, 0)])
    z, w, s = q[:, 0] * t['L'], q[:, 1] * t['W'] / 2, np.minimum(q[:, 2], 1.15) * t['W'] * t['S'] / 2; l = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(w)))]; u = np.linspace(0, l[-1], 1200)
    lis = lambda y: np.convolve(np.pad(np.interp(u, l, y), 110, 'reflect', reflect_type='odd'), np.hanning(221) / np.hanning(221).sum(), 'valid')
    z, w, s = lis(z), lis(w).clip(0), lis(s).clip(0); d = np.sqrt(np.clip(1 - ((u / u[-1] - .93) / .07).clip(0, 1) ** 2, 0, 1)); w *= .25 + .75 * d; s *= .25 + .75 * d; w[-1] = s[-1] = 0
    l = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(w)))]; return l / l[-1], z, w, s
PROF = {n: _prof(t) for n, t in TIPI.items()}
_t = np.linspace(-pi, pi, 4001); ESP = .74      # facce piu' piatte di un'ellisse, bordo tondo e pieno
_sez = lambda th, w, s: (w * np.cos(th), s * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** ESP)
_a = np.r_[0, np.cumsum(np.hypot(*[np.diff(v) for v in _sez(_t, 1, .25)]))]; _a /= _a[-1]
giro = lambda u: np.interp(np.asarray(u, float) % 1, _a, _t)      # u 0..1 attorno alla pala -> angolo; la cucitura sta sul bordo sinistro
giro_inv = lambda th: np.interp((np.asarray(th, float) + pi) % TAU - pi, _t, _a)
AREOLE = {n: None for n in TIPI}
def punto(tipo, u, k, gobbe=True):
    """Superficie: u attorno, k dalla base alla punta (o al taglio)."""
    t = TIPI[tipo]; K, Z, W, S = PROF[tipo]; u, k = np.broadcast_arrays(np.asarray(u, float), np.clip(np.asarray(k, float), 0, 1)); th = giro(u); L, s = t['L'], t['seme']
    if 'taglio' in t:
        zc, pend, incl = t['taglio']; kk = np.full(k.shape, np.interp(zc, Z, K))
        for _ in range(24): a_, b_ = _sez(th, np.interp(kk, K, W), np.interp(kk, K, S)); kk = .5 * kk + .5 * np.interp(zc + pend * a_ + incl * b_, Z, K)      # il taglio guarda un po' in avanti, come nel disegno
        k = k * kk
    z, w, sp = (np.interp(k, K, y) for y in (Z, W, S)); h = z / L; on = 1 + .020 * np.sin(2 * th + 7 * h + s) + .013 * np.sin(3 * th - 11 * h + 2 * s)
    x, y = _sez(th, w * on, sp * (1 + .05 * np.sin(4 * h * pi + s))); f = x / (t['W'] / 2)
    y = y + t['piega'] * L * h ** 2 + .022 * t['W'] * np.sin(4.2 * h + 1.7 * s) * f + .020 * t['W'] * np.sin(2.6 * f + 3 * h + s) * sm(0, .3, h); x = x + t['storta'] * L * np.sin(pi * h)
    P = np.stack([x, y, z + .012 * L * np.sin(3 * f + s) * sm(.25, .8, h)], -1)
    if gobbe and AREOLE[tipo] is not None:      # ogni areola su un piccolo rigonfio
        A, N = AREOLE[tipo]['p'], AREOLE[tipo]['n']; q = P.reshape(-1, 3).astype('f4')
        for a, n in zip(A.astype('f4'), N.astype('f4')):
            v = q - a; d = (v * v).sum(-1); m = d < .0016
            if m.any(): m[m] = v[m] @ n > -.012; q[m] += .0030 * np.exp(-d[m] / .000170)[:, None] * n
        P = q.reshape(P.shape).astype(float)
    return P
def normale(tipo, u, k, e=.004):
    a = punto(tipo, u, min(k + e, 1), False) - punto(tipo, u, max(k - e, 0), False); b = punto(tipo, u + e, k, False) - punto(tipo, u - e, k, False); n = np.cross(b, a); n /= np.linalg.norm(n)
    c = punto(tipo, np.array([0., .25, .5, .75]), k, False).mean(0); return n if n @ (punto(tipo, u, k, False) - c) > 0 else -n
def areole(tipo, passo=.060):
    """Posti delle spine: file in diagonale sulle due facce, piu' un giro sul bordo."""
    t = TIPI[tipo]; r = np.random.default_rng(10 + t['seme']); K, Z, W, S = PROF[tipo]; out = []; passo = {'Piccola': .047, 'Media': .055, 'Tagliata': .058}.get(tipo, passo); zmax = t['taglio'][0] if 'taglio' in t else t['L']; giu = .075 if tipo == 'Base' else .16 * t['L']
    kc = np.interp(zmax, Z, K) if 'taglio' in t else 1
    for faccia in (-1, 1):
        for i, z in enumerate(np.arange(giu + (.4 * passo if faccia > 0 else 0), zmax - .03, passo * .80)):
            w = np.interp(np.interp(z, Z, K), K, W)
            for x in np.arange(-6, 7) * passo + (.5 * passo if i % 2 else 0):
                x += r.normal(0, .0055); z_ = z + r.normal(0, .0055) + .25 * x * faccia
                if z_ < giu * .8 or z_ > zmax - .025 + (t['taglio'][1] * x + t['taglio'][2] * faccia * .036 if 'taglio' in t else 0): continue
                w = np.interp(np.interp(z_, Z, K), K, W)
                if abs(x) < w - .032: out.append((float(giro_inv(faccia * np.arccos(x / w))), float(np.interp(z_, Z, K) / kc), 0))
    bordo = [np.array([punto(tipo, giro_inv(a), k, False) for k in np.linspace(0, 1, 200)]) for a in (0, pi - 1e-6)]
    for a, b in zip((0, pi - 1e-6), bordo):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]; g = np.arange(max(giu, .06) + .02 * (a > 0), l[-1] - (.03 if a or 'taglio' in t else 0), passo * 1.15)
        for s in g: out.append((float(giro_inv(a)), float(np.interp(s + r.normal(0, .004), l, np.linspace(0, 1, 200))), 1))
    p = np.array([punto(tipo, u, k, False) for u, k, _ in out]); n = np.array([normale(tipo, u, k) for u, k, _ in out]); tieni = []
    for i in sorted(range(len(out)), key=lambda i: -out[i][2]):      # il bordo ha la precedenza; mai due spine a meno di 3,2 cm
        if all(np.linalg.norm(p[i] - p[j]) > .032 for j in tieni): tieni.append(i)
    tieni.sort(); return dict(uk=[out[i] for i in tieni], p=p[tieni], n=n[tieni])
for _n in TIPI: AREOLE[_n] = areole(_n)
