"""Pinzette d'acciaio, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 17 cm, a misura della mano del gioco (22 cm). In piedi: tallone a z = 0, punte in alto.
Due bracci (parti mobili: si stringono di 2,4 gradi l'uno) e un'anima che li tiene al tallone. Le pinzette scaricate da Fab non sono usate."""
AC, AN = MAT["Acciaio"], MAT["Anima"]
def Q(x, a, z): return P(x, a, Y0 - z)
# z, distanza dal centro, larghezza, spessore
STAZ = [(0, 20, 92, 26), (18, 20, 128, 28), (60, 20, 150, 28), (240, 21, 156, 28), (420, 38, 160, 29), (640, 76, 166, 30), (880, 116, 168, 30), (1120, 140, 158, 30), (1300, 142, 130, 29), (1460, 128, 92, 27), (1590, 104, 58, 25), (1670, 84, 34, 22), (1700, 76, 22, 19)]
RIGHE = (720, 1190, 47)      # da, a, passo
def a_quota(z):
    """Catmull-Rom sulle stazioni, un valore per colonna."""
    k = max(0, min(len(STAZ) - 2, next((i for i in range(len(STAZ) - 1) if STAZ[i + 1][0] >= z), len(STAZ) - 2))); p = [STAZ[max(0, min(len(STAZ) - 1, i))] for i in (k - 1, k, k + 1, k + 2)]; h = p[2][0] - p[1][0]; t = (z - p[1][0]) / h; o = []
    for j in (1, 2, 3):
        m1 = (p[2][j] - p[0][j]) / max(1e-6, p[2][0] - p[0][0]) * h; m2 = (p[3][j] - p[1][j]) / max(1e-6, p[3][0] - p[1][0]) * h
        o.append((2 * t ** 3 - 3 * t * t + 1) * p[1][j] + (t ** 3 - 2 * t * t + t) * m1 + (-2 * t ** 3 + 3 * t * t) * p[2][j] + (t ** 3 - t * t) * m2)
    return o
def braccio(nome, s):
    quote = {float(z): 0 for z in (0, 6, 18, 36, 60, 130, 240, 330, 420, 500, 580, 660, 1240, 1300, 1380, 1460, 1530, 1590, 1635, 1670, 1700)}; z = RIGHE[0]
    while z < RIGHE[1]: quote.update({z: 0, z + 5: 9, z + 19: 9, z + 24: 0}); z += RIGHE[2]      # solchi della presa, solo sulla faccia esterna
    R = []
    for z in sorted(quote):
        x, w, sp = a_quota(z); x1, x0 = a_quota(min(1700, z + 4))[0], a_quota(max(0, z - 4))[0]; t = Vector((x1 - x0, 0, min(1700, z + 4) - max(0, z - 4))).normalized(); n = Vector((t.z, 0, -t.x)); c = Vector((x, 0, z)); g = quote[z]; q = min(5, w * .18)
        sez = [(-sp / 2, -w / 2 + q), (-sp / 2, w / 2 - q), (-sp / 2 + q, w / 2), (sp / 2 - q - g, w / 2), (sp / 2 - g, w / 2 - q), (sp / 2 - g, -w / 2 + q), (sp / 2 - q - g, -w / 2), (-sp / 2 + q, -w / 2)]
        R.append([Q(s * p.x, v, p.z) for u, v in sez for p in [c + n * u]])
    return giri(nome, R, AC, micro=2.2, ang=28)
def tutto():
    braccio("braccio_dx", 1); braccio("braccio_sx", -1)
    giri("anima", [[Q(x, a, z) for x, a in ((-6, -w), (6, -w), (6, w), (-6, w))] for z, w in ((10, 48), (24, 62), (60, 70), (215, 72), (228, 66))], AN, micro=1.5)
