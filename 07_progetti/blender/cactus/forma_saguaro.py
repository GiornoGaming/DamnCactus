"""Forma del saguaro, solo numpy: la usano crea_saguaro.py e pelle_saguaro.py. Nata dal saguaro del teaser (../teaser/scene.py), portata sulle misure del disegno 01_concept/props/cactus_famiglia_it03.png.
Fusto dritto con 14 coste, bracci con 10: escono lungo +Z e girano di 90 gradi verso +X. Metri, prima dell'ingrandimento del gioco (come gli altri cactus).
Pelle: il disegno si ripete ogni 7 coste sul fusto e ogni 5 sui bracci, e i tre bracci usano la stessa striscia misurata dalla punta: cosi' la texture resta fitta anche su un cactus di tre metri."""
import numpy as np
pi, TAU = np.pi, 2 * np.pi
sm = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
F = 1.30 / 1077 * 2 / 1.5      # metri per pixel del ritaglio 1098x2070 (render/saguaro_disegno.png); terra a y = 2000, fusto a x = 535
# L asse, R raggio, s0 tratto dritto prima della curva, rc raggio della curva, m e n griglia, giro = quante coste prima che la pelle si ripeta
TIPI = {
 'Fusto':   dict(L=3.05, R=.190, coste=14, giro=7, m=84, n=176, da=.10, seme=1),
 'Grande':  dict(L=1.50, R=.116, s0=.07, rc=.34, coste=10, giro=5, m=60, n=88, seme=2),
 'Medio':   dict(L=1.13, R=.116, s0=.08, rc=.40, coste=10, giro=5, m=60, n=68, seme=3),
 'Piccolo': dict(L=.92, R=.108, s0=.06, rc=.31, coste=10, giro=5, m=60, n=56, seme=4)}
PASSO, TAGLIO = .074, .42      # distanza fra i ciuffi lungo la costa; quota del taglio della motosega
STRISCE = {'basso': (16, 16, 1370, 3380), 'alto': (1410, 16, 1370, 3380), 'braccio': (2804, 16, 1276, 3380)}; POLPA = (344, 3752, 318); AREOLA = (928, 3580)
def _asse(t):
    L, R = t['L'], t['R']; alto = 1.40 if 's0' not in t else 1.12; s = np.linspace(0, L - R * .92 * alto, 1200); h = s / s[-1]
    if 's0' in t: a = np.interp(s, [0, t['s0'], t['s0'] + t['rc'] * pi / 2, L], [0, 0, pi / 2, pi / 2]); a = np.convolve(np.pad(a, 120, 'edge'), np.hanning(241) / np.hanning(241).sum(), 'valid'); r = R * np.interp(h, [0, .06, .22, .5, .85, 1], [.86, .90, 1.0, 1.03, 1.0, .97])
    else: a = 0 * s; r = R * np.interp(s, [0, .3, 1.0, 1.8, 2.5, 2.9], [.93, .98, 1.08, 1.02, .97, .92])
    r = np.convolve(np.pad(r, 100, 'edge'), np.hanning(201) / np.hanning(201).sum(), 'valid'); d = s[1]; x = np.r_[0, np.cumsum(np.sin(a))[:-1] * d]; z = np.r_[0, np.cumsum(np.cos(a))[:-1] * d]
    f = np.linspace(0, pi / 2, 160)[1:]; x = np.r_[x, x[-1] + np.sin(a[-1]) * np.sin(f) * r[-1] * alto]; z = np.r_[z, z[-1] + np.cos(a[-1]) * np.sin(f) * r[-1] * alto]; a = np.r_[a, 0 * f + a[-1]]; p = np.r_[0 * s + 1, np.cos(f) ** .5]; r = np.r_[r, r[-1] * np.cos(f) ** .92]
    l = np.r_[0, np.cumsum(np.hypot(np.hypot(np.diff(x), np.diff(z)), np.diff(r)))]; return dict(l=l, x=x, z=z, a=a, r=r, p=p, corpo=l[len(s) - 1])
ASSI = {n: _asse(t) for n, t in TIPI.items()}; LB = max(ASSI[n]['l'][-1] for n in ('Grande', 'Medio', 'Piccolo')); LF = ASSI['Fusto']['l'][-1]
def coste(gruppo, q, s):
    """q = coste contate (intero = cresta), s = metri dalla base (fusto) o dalla punta (bracci) -> distanza dalla cresta 0..1, fase del ciuffo (intera = ciuffo)"""
    c = np.round(q); i = c.astype(int) % gruppo; return np.abs(q - c) * 2, s / PASSO + .5 * (i % 2) + .13 * np.sin(i * 2.4 + gruppo)
def _s(tipo, s): return s if tipo == 'Fusto' else ASSI[tipo]['l'][-1] - s
def punto(tipo, u, k):
    t, A = TIPI[tipo], ASSI[tipo]; u, k = np.broadcast_arrays(np.asarray(u, float), np.clip(np.asarray(k, float), 0, 1)); s = k * A['l'][-1]; x, z, a, r, p = (np.interp(s, A['l'], A[n]) for n in 'xzarp'); e = t['seme']; th = u * TAU; d, f = coste(t['giro'], u * t['coste'], _s(tipo, s))
    fuori = p * sm(0, .06, s); forma = .5 * (1 - np.cos(d * pi / 2)) ** 1.15 + .5 * (.5 - .5 * np.cos(d * pi)); c = np.round(u * t['coste'])
    sag = 1 - (.165 if tipo == 'Fusto' else .150) * p * forma + .020 * fuori * np.exp(-(d / .42) ** 2) * (.5 + .5 * np.cos(TAU * f)) ** 3
    sag = sag * (1 + p * (.012 * np.sin(2 * th + 3.1 * s + e) + .010 * np.sin(3 * th - 5 * s + 2 * e) + .009 * np.sin(c * 2.4 + 15 * s) * np.exp(-(d / .8) ** 2))); r = r * sag; o = .012 * np.sin(2.1 * s + e) * sm(0, .5, s); v = .010 * np.sin(1.7 * s + 2 * e) * sm(0, .5, s)
    return np.stack([x + r * np.cos(th) * np.cos(a) + (o if tipo == 'Fusto' else 0), v + r * np.sin(th), z - r * np.cos(th) * np.sin(a)], -1)
def asse(tipo, n=60):
    k = np.linspace(0, 1, n); g = punto(tipo, np.linspace(0, 1, 28, endpoint=False)[None], k[:, None]); return g.mean(1), np.linalg.norm(g - g.mean(1)[:, None], axis=-1).mean(1), k
def normale(tipo, u, k, e=.003):
    a = punto(tipo, u, min(k + e, 1)) - punto(tipo, u, max(k - e, 0)); b = punto(tipo, u + .012, k) - punto(tipo, u - .012, k); n = np.cross(b, a); n /= np.linalg.norm(n); c = punto(tipo, np.arange(10) / 10, k).mean(0); return n if n @ (punto(tipo, u, k) - c) > 0 else -n
def ciuffi(tipo):
    """Uno per rigonfio sulla cresta; in cima solo quelli lontani almeno 4,5 cm. Niente dove passa il taglio e niente all'attacco dei bracci."""
    t, A = TIPI[tipo], ASSI[tipo]; L = A['l'][-1]; out = []
    for c in range(t['coste']):
        i = c % t['giro']; f0 = .5 * (i % 2) + .13 * np.sin(i * 2.4 + t['giro'])
        for j in range(60):
            s = _s(tipo, (j - f0) * PASSO); lib = (t['da'] < s < L - .012 and abs(s - TAGLIO) > .012) if tipo == 'Fusto' else .05 < s < L - .012
            if lib: out.append((c / t['coste'], s / L))
    out.sort(key=lambda x: x[1]); P = np.array([punto(tipo, *x) for x in out]); tieni = []
    for i in range(len(out)):
        if out[i][1] * L < A['corpo'] or all(np.linalg.norm(P[i] - P[j]) > .045 for j in tieni): tieni.append(i)
    return dict(uk=[out[i] for i in tieni], p=P[tieni], n=np.array([normale(tipo, *out[i]) for i in tieni]))
CIUFFI = {n: ciuffi(n) for n in TIPI}
