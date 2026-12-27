"""Forma della cholla, solo numpy: la usano crea_cholla.py (mesh) e pelle_cholla.py (texture dipinta sulla forma). Tubi curvi con coste un po' girate e un bernoccolo sotto ogni ciuffo.
Ogni braccio nel suo spazio: origine = attacco, parte lungo +Z e piega verso +X. Metri, prima dell'ingrandimento del gioco (come gli altri cactus)."""
import numpy as np
pi, TAU = np.pi, 2 * np.pi
sm = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
F = 1.30 / 1077 * 2 / 3      # metri per pixel del ritaglio 1620x1950 del disegno (render/cholla_disegno.png); terra a y = 1810, tronco a x = 845. Stessa scala del fico d'India
# L lunghezza dell'asse, R raggio, piega in gradi, coste, passo fra i ciuffi, giro delle coste in gradi, m e n griglia, rett nell'atlante 4096, da = primo ciuffo
TIPI = {
 'Tronco': dict(L=.930, R=.063, piega=0, coste=10, passo=.040, giro=70, m=60, n=120, rett=(16, 16, 1552, 3700), da=.10, seme=1),
 'Lungo':  dict(L=.560, R=.0530, piega=58, coste=8, passo=.031, giro=40, m=48, n=82, rett=(1600, 16, 1290, 2060), da=.066, seme=2),
 'Medio':  dict(L=.390, R=.0520, piega=24, coste=8, passo=.031, giro=-34, m=48, n=60, rett=(2916, 16, 1160, 1480), da=.058, seme=3),
 'Corto':  dict(L=.265, R=.0460, piega=20, coste=8, passo=.030, giro=26, m=48, n=44, rett=(2916, 1520, 1160, 1060), da=.052, seme=4)}
POLPA = (1950, 2480, 300)
def _asse(t):
    L, R = t['L'], t['R']; s = np.linspace(0, L - R, 700); h = s / (L - R); a = np.radians(t['piega']) * (sm(.05, .85, h) if t['piega'] else 0 * h)
    if not t['piega']: r = R * np.interp(h, [0, .06, .2, .6, 1], [1.16, 1.10, 1.02, .98, .92])      # il tronco si allarga al piede
    else: r = R * np.interp(h, [0, .05, .16, .34, .75, 1], [.74, .78, .90, 1.0, 1.04, 1.0]); r = np.convolve(np.pad(r, 40, 'edge'), np.ones(81) / 81, 'valid')
    d = s[1]; x = np.r_[0, np.cumsum(np.sin(a))[:-1] * d]; z = np.r_[0, np.cumsum(np.cos(a))[:-1] * d]
    f = np.linspace(0, pi / 2, 120)[1:]; x = np.r_[x, x[-1] + np.sin(a[-1]) * np.sin(f) * r[-1]]; z = np.r_[z, z[-1] + np.cos(a[-1]) * np.sin(f) * r[-1]]; a = np.r_[a, 0 * f + a[-1]]; fine = r[-1]; r = np.r_[r, fine * np.cos(f)]; pieno = np.r_[0 * s + 1, np.cos(f) ** .6]
    l = np.r_[0, np.cumsum(np.hypot(np.hypot(np.diff(x), np.diff(z)), np.diff(r)))]; return dict(l=l, x=x, z=z, a=a, r=r, p=pieno, corpo=l[len(s) - 1])
ASSI = {n: _asse(t) for n, t in TIPI.items()}
def _coste(tipo, u, s):
    """u attorno 0..1, s metri lungo la pelle -> costa piu' vicina, distanza dalla cresta (0..1), fase del ciuffo (intera = ciuffo)"""
    t = TIPI[tipo]; q = u * t['coste']; c = np.round(q); return c.astype(int) % t['coste'], np.abs(q - c) * 2, (s - t['da']) / t['passo'] + .5 * (c.astype(int) % 2) + .10 * np.sin(c % t['coste'] * 2.4 + t['seme'])
def punto(tipo, u, k):
    t, A = TIPI[tipo], ASSI[tipo]; u, k = np.broadcast_arrays(np.asarray(u, float), np.clip(np.asarray(k, float), 0, 1)); s = k * A['l'][-1]; x, z, a, r, p = (np.interp(s, A['l'], A[n]) for n in 'xzarp'); e = t['seme']; h = s / A['l'][-1]
    th = u * TAU + np.radians(t['giro']) * h + .10 * np.sin(5 * h + e); c, d, f = _coste(tipo, u, s); fuori = p * sm(0, .05, s)
    sag = 1 - .150 * p * (1 - np.cos(d * pi / 2)) ** 1.1 + .070 * fuori * np.exp(-(d / .55) ** 2) * (.5 + .5 * np.cos(TAU * f)) ** 1.4 - .020 * fuori * np.exp(-(d / .5) ** 2)
    sag = sag * (1 + p * (.022 * np.sin(2 * th + 9 * h + e) + .016 * np.sin(3 * th - 14 * h + 2 * e))); r = r * sag; w = .010 * np.sin(6.5 * h + e) * sm(0, .25, h) * (1 if t['piega'] else 1.6)
    return np.stack([x + r * np.cos(th) * np.cos(a) + (0 if t['piega'] else .012 * np.sin(4.2 * h + .6) * sm(0, .3, h)), w + r * np.sin(th), z - r * np.cos(th) * np.sin(a)], -1)
def asse(tipo, n=40):
    k = np.linspace(0, 1, n); g = punto(tipo, np.linspace(0, 1, 24, endpoint=False)[None], k[:, None]); return g.mean(1), np.linalg.norm(g - g.mean(1)[:, None], axis=-1).mean(1), k
def normale(tipo, u, k, e=.004):
    a = punto(tipo, u, min(k + e, 1)) - punto(tipo, u, max(k - e, 0)); b = punto(tipo, u + .02, k) - punto(tipo, u - .02, k); n = np.cross(b, a); n /= np.linalg.norm(n); c = punto(tipo, np.arange(8) / 8, k).mean(0); return n if n @ (punto(tipo, u, k) - c) > 0 else -n
def ciuffi(tipo):
    """Un ciuffo per bernoccolo; in cima solo quelli lontani almeno 2,6 cm dagli altri."""
    t, A = TIPI[tipo], ASSI[tipo]; out = []
    for c in range(t['coste']):
        f0 = .5 * (c % 2) + .10 * np.sin(c * 2.4 + t['seme'])
        for i in range(60):
            s = t['da'] + (i - f0) * t['passo']
            if t['da'] - .001 <= s < A['l'][-1] - .012: out.append((c / t['coste'], s / A['l'][-1]))
    out.sort(key=lambda x: x[1]); P = np.array([punto(tipo, *x) for x in out]); tieni = []
    for i in range(len(out)):
        if all(np.linalg.norm(P[i] - P[j]) > .026 for j in tieni): tieni.append(i)
    return dict(uk=[out[i] for i in tieni], p=P[tieni], n=np.array([normale(tipo, *out[i]) for i in tieni]))
CIUFFI = {n: ciuffi(n) for n in TIPI}
