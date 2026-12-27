"""Pettine d'acciaio arrugginito, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 20 cm, a misura della mano del gioco (22 cm).
Un pezzo solo: il contorno, venti denti compresi, spesso 7 mm sulla costa e 2,6 sulle punte (due facce piane a cuneo). In piedi: manico a z = 0, denti verso -X."""
import random
AC = MAT["Acciaio"]; rn = random.Random(5)
def Q(x, a, z): return P(x, a, Y0 - z)
def curva(pp, n=4):
    """Catmull-Rom aperta tra i punti (x, z)."""
    q = [pp[0]] + pp + [pp[-1]]; out = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * q[i][j] + (q[i + 1][j] - q[i - 1][j]) * t + (2 * q[i - 1][j] - 5 * q[i][j] + 4 * q[i + 1][j] - q[i + 2][j]) * t * t + (-q[i - 1][j] + 3 * q[i][j] - 3 * q[i + 1][j] + q[i + 2][j]) * t ** 3) for j in (0, 1)))
    return out + [pp[-1]]
Z0, Z1, NG = 1040, 1905, 20      # il pettine: dal primo vano all'ultimo
radice = lambda z: 34 + 62 * (z - Z0) / (Z1 - Z0); punta = lambda z: -322 + 92 * (z - Z0) / (Z1 - Z0)
def contorno():
    """[(x, z, isola)] in senso orario visto da davanti, partendo dal fondo del manico."""
    out = []; isola = [2]
    def metti(pp, nuova=True):
        if nuova: isola[0] += 1
        out.extend((x, z, isola[0]) for x, z in pp)
    metti(curva([(92, 0), (45, 6), (0, 28), (-46, 84), (-72, 200), (-62, 330), (-30, 490), (4, 640), (24, 780), (22, 868), (-14, 930), (-90, 962), (-205, 976)], 3))      # manico, lato dei denti
    metti([(punta(Z0) + 14, 990), (punta(Z0), 998), (punta(Z0) + 2, 1012), (punta(Z0) + 22, 1024)])
    passo = (Z1 - Z0) / NG; vano = 14
    for k in range(NG):
        a, b = Z0 + k * passo - 8, Z0 + k * passo - 8 + vano; r = radice(a); j = rn.uniform(-7, 7); s = rn.uniform(-1.6, 1.6)      # vano k: dentro lungo il dente di sotto, fondo tondo, fuori lungo quello di sopra
        c = b + (passo - vano) / 2 + s; t = punta(c) + j
        metti([(r - 60, a + 1), (r - 7, a), (r, a + 7), (r - 7, b), (r - 60, b - 1), (t + 90, c - 12.5), (t + 24, c - 10), (t, c - 3.5), (t, c + 3.5), (t + 24, c + 10), (t + 90, c + 12.5)] if k < NG - 1 else
              [(r - 60, a + 1), (r - 7, a), (r, a + 7), (r - 7, b), (r - 60, b - 1), (punta(Z1) + 30, 1908), (punta(Z1) + 4, 1914), (punta(Z1) + 2, 1926), (punta(Z1) + 26, 1938)])
    metti(curva([(-120, 1962), (20, 1984), (150, 1996), (222, 1990), (262, 1958), (276, 1900)], 3))
    metti(curva([(284, 1780), (291, 1600), (288, 1420), (274, 1230), (252, 1020), (232, 820), (222, 640), (228, 480), (240, 330), (238, 200), (218, 108), (184, 46), (140, 9)], 3))
    return out
def tutto():
    c = contorno(); n = len(c); spesso = lambda x: 13 + 22 * (x + 325) / 610      # mezzo spessore, lineare: le facce restano piane
    v = [Q(x, s * spesso(x), z) for s in (1, -1) for x, z, _ in c]; f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    oggetto("pettine", v, f, AC, micro=2.8, ang=50, isole=[(1, 0), (2, 0)] + [(q[2], 0) for q in c])
