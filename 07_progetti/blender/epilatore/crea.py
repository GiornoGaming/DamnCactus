"""Epilatore anni Ottanta tenuto insieme col nastro, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 13,6 cm, a misura della mano del gioco (22 cm). In piedi: fondo a z = 0, testina in alto, davanti verso -Y.
Parte mobile: la testina, che gira sul suo asse."""
from mathutils import noise
CR, RS, VI, TE, AC, NA, SC = (MAT[k] for k in ("Crema", "Rosa", "Viola", "Testina", "Acciaio", "Nastro", "Scuro"))
HH, WW, DD = 1360, 482, 200
def Q(x, a, z): return P(x, a, Y0 - z)
def fianco(z):
    """Mezza larghezza del corpo alla quota z."""
    if z < 560: return WW * math.sqrt(max(0, 1 - ((560 - z) / 560) ** 2.25))
    w = WW - 46 * ((z - 560) / (HH - 560)) ** 1.6; q = z - (HH - 165); return w - (165 - math.sqrt(max(0, 165 ** 2 - q * q)) if q > 0 else 0)
ZS = [.4] + [560 * (1 - cos(pi / 2 * i / 12)) for i in range(1, 13)] + [700, 860, 1020, 1130, 1195] + [1195 + 165 * sin(pi / 2 * i / 6) for i in range(1, 7)]
BASE_ = [(fianco(z), z) for z in ZS]; BASE_ += [(-x, z) for x, z in reversed(BASE_)]; _c = {}
def contorno(d):
    """Contorno del corpo (destra dal basso in alto, poi sinistra) rientrato di d lungo la normale."""
    if d not in _c:
        o = []; n = len(BASE_)
        for i, (x, z) in enumerate(BASE_):
            a, b = Vector(BASE_[i - 1]), Vector(BASE_[(i + 1) % n]); p = Vector((x, z)); t = ((p - a).normalized() + (b - p).normalized()).normalized(); o.append((x - t.y * d, z + t.x * d))
        _c[d] = o
    return _c[d]
def mezza(z, d=0):
    c = contorno(d)[:len(ZS)]; k = max(0, min(len(c) - 2, next((i for i in range(len(c) - 1) if c[i + 1][1] >= z), len(c) - 2))); (x0, z0), (x1, z1) = c[k], c[k + 1]; return x0 + (x1 - x0) * max(0, min(1, (z - z0) / (z1 - z0)))
STA = [(92, -196), (46, -186), (16, -158), (3, -110), (0, -50), (0, 40), (4, 105), (18, 156), (48, 186), (96, 200)]      # rientro, avanti
def corpo():
    k = len(contorno(0)); R = []
    for d, a in STA: c = contorno(d); assert len(c) == k, (d, len(c), k); R.append([Q(x, a, z) for x, z in c])
    c = giri("corpo", R, CR, micro=1, ang=40); scava(c, [[Q(x, a, z) for x, z in smussa([(-228, HH - 142, 26), (228, HH - 142, 26), (228, HH + 60, 0), (-228, HH + 60, 0)], 3)] for a in (300, -300)])
    scava(c, [[Q(x, 34 + a, z) for x, a in smussa([(-62, -26, 24), (62, -26, 24), (62, 26, 24), (-62, 26, 24)], 3)] for z in (-30, 75)])
    giri("presa", [[Q(x, 34 + a, z) for x, a in smussa([(-60, -24, 22), (60, -24, 22), (60, 24, 22), (-60, 24, 22)], 3)] for z in (48, 74)], SC, micro=1)
    giri("mezzaluna", [[Q(x * k_, a, 1066 + (z - 30) * k_ + 30) for x, z in [(-146, 0), (146, 0)] + [(146 * cos(t), -58 * sin(t) ** .8) for t in [pi * i / 12 for i in range(1, 12)]]] for k_, a in ((1, 188), (1, 209), (.93, 217))], RS, micro=2)
    tornio("anello", [(152, -9), (152, 6), (144, 13), (130, 13), (118, 6), (116, -9)], Q(0, 200, 892), AV, CR, seg=36, micro=1); tornio("pulsante", [(113, -5), (113, 7), (94, 5), (50, 3), (0, 2.5)], Q(0, 200, 892), AV, VI, seg=32, micro=.6)
    tornio("perno", [(20, -12), (20, 14), (26, 20), (27, 32), (20, 42), (0, 45)], Q(mezza(1010) - 2, 0, 1010), X, RS, seg=14, micro=1)
def testina():
    z, a = HH - 62, 75; prof = [(0, -214), (66, -214), (72, -208)]; g = [-150, -50, 50, 150]
    for x in g: prof += [(74, x - 32), (68, x - 28), (46, x - 26), (46, x + 26), (68, x + 28), (74, x + 32)]
    tornio("rulli", prof + [(72, 208), (66, 214), (0, 214)], Q(0, a, z), X, TE, seg=28, micro=1.2); dd = []
    for x in g:
        for s in (-13, 0, 13):      # pinzette a disco dentata
            n = 24; R = []
            for q in (-2.6, 2.6): R.append([Q(x + s + q, a + r * sin(t), z + r * cos(t)) for i in range(n) for t in [2 * pi * i / n] for r in [78 if i % 4 < 2 else 64]])
            dd.append(giri(f"dk_{len(dd)}", R, AC, micro=.8))
    fondi("pinzette", dd); tornio("asse", [(20, -236), (20, 236)], Q(0, a, z), X, AC, seg=12, micro=1)
def banda(nome, zc, pend, larg, su, seme):
    """Nastro telato attorno al corpo, su un piano inclinato: z = zc + pend * x."""
    def giro_(z_di):      # punti del contorno orizzontale, davanti -> destra -> dietro -> sinistra
        o = []
        for i in range(9): o.append((lambda z, t=2 * i / 8 - 1: (t * mezza(z, STA[-1][0]), STA[-1][1]), 0))
        for d, a in reversed(STA[1:-1]): o.append((lambda z, d=d, a=a: (mezza(z, d), a), 0))
        for i in range(9): o.append((lambda z, t=1 - 2 * i / 8: (t * mezza(z, STA[0][0]), STA[0][1]), 0))
        for d, a in STA[1:-1]: o.append((lambda z, d=d, a=a: (-mezza(z, d), a), 0))
        return [f for f, _ in o]
    F = giro_(0); n = len(F); R = []; fo = -4 - su * .4; righe = [(0, fo), (0, su), (.17, su + 1), (.34, su), (.5, su + 1), (.66, su), (.83, su + 1), (1, su), (1, fo)]
    def punto(i, t):
        z = zc
        for _ in range(4): x, a = F[i](z); z = zc + pend * x + larg * (t - .5)
        return (*F[i](z), z)
    for i in range(n):
        r = []
        for t, o in righe:
            x, a, z = punto(i, t); x0, a0, _ = punto((i - 1) % n, t); x1, a1, _ = punto((i + 1) % n, t); tx, ta = x1 - x0, a1 - a0; l = math.hypot(tx, ta) or 1; e = o + (3.5 * noise.noise(Vector((x / 130, a / 130 + seme, z / 55))) if o > 0 else 0); r.append(Q(x - ta / l * e, a + tx / l * e, z))
        R.append(r)
    m = len(righe); v = [p for r in R for p in r]; f, iso = [], []
    for i in range(n):
        for j in range(m): f.append((i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j)); iso.append(((1 if i < n // 2 else 2) if j < m - 1 else 3, 0))
    oggetto(nome, v, f, NA, isole=iso, micro=.8, ang=60)
def tutto():
    corpo(); testina(); banda("nastro_sotto", 690, .30, 235, 7, 2); banda("nastro_sopra", 690, -.31, 235, 15, 7)
