"""Rotolo di nastro telato con le spine incollate, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 13,5 cm di diametro, 4,8 di larghezza.
In piedi, asse lungo Y. Pezzi: nastro, anima di cartone, lembo staccato, spine (parte a se': il nastro nuovo non ne ha)."""
import random
NA, CT, SPI = MAT["Nastro"], MAT["Cartone"], MAT["Spina"]; rn = random.Random(11)
ZC, RE, RI, RA, LA, SEG = 675, 672, 432, 398, 240, 64
def Q(x, a, z): return P(x, a, Y0 - z)
def polo(r, g, a): return Q(r * cos(g), a, ZC + r * sin(g))
def anello(nome, prof, fasce, mat, ovale=0, **k):
    """Giro completo di un profilo chiuso [(raggio, avanti)]; fasce: per ogni lato ("piana" | "tubo"). I tubi si dividono in due isole, le facce piane restano anelli interi."""
    m = len(prof); v = [polo(r * (1 + ovale * sin(2 * g + .6) + ovale * .6 * sin(5 * g)), g, a) for i in range(SEG) for g in [2 * pi * i / SEG] for r, a in prof]; f, iso = [], []; lab = {}
    for j in range(m):
        if j == 0 or fasce[j] != fasce[j - 1]: lab[j] = 10 * (j + 1)
        else: lab[j] = lab[j - 1]
    for i in range(SEG):
        for j in range(m):
            f.append((i * m + j, i * m + (j + 1) % m, (i + 1) % SEG * m + (j + 1) % m, (i + 1) % SEG * m + j)); iso.append((lab[j] + (1 if fasce[j][0] == "t" and i >= SEG // 2 else 0), 0))
    return oggetto(nome, v, f, mat, isole=iso, **k)
def lembo():
    """Ultimo giro che si stacca in alto e va verso +X, con una piega e l'orlo strappato."""
    nv = 12; sp = 7; g0, g1 = math.radians(128), math.radians(97); PT = []      # (punto x, z, normale)
    for k in range(6):
        g = g0 + (g1 - g0) * k / 5; r = RE - 5 + 11 * min(1, k / 2); PT.append((r * cos(g), ZC + r * sin(g), Vector((cos(g), sin(g)))))
    x, z, _ = PT[-1]; d = g1 - pi / 2      # direzione: tangente, poi si alza piano
    for s, dg in ((70, 2), (90, 3), (90, 3), (80, 3), (55, 4), (16, 34), (16, -52), (18, 26), (60, 4), (80, 5), (70, 6), (50, 6)):
        d += math.radians(dg); x += s * cos(d); z += s * sin(d); PT.append((x, z, Vector((-sin(d), cos(d)))))
    strappo = [rn.uniform(-26, 10) + 26 * sin(j * .9) * .5 for j in range(nv + 1)]; n = len(PT); alto, basso = [], []
    for k, (x, z, no) in enumerate(PT):
        for j in range(nv + 1):
            t = 2 * j / nv - 1; e = strappo[j] if k == n - 1 else strappo[j] * .3 if k == n - 2 else 0; tv = Vector((no.y, -no.x)); onda = (5 * sin(k * .8 + 2 * t) + 9 * t * t) * min(1, max(0, k - 6) / 5); w = LA - 3 - (10 if k in (11, 12) else 0)
            c = Vector((x, z)) + tv * e + no * onda; alto.append(Q(c.x, w * t, c.y)); q = c - no * sp; basso.append(Q(q.x, w * t, q.y))
    m = nv + 1; T = n * m; f, iso = [], []; I = lambda k, j, b=0: k * m + j + b * T
    for k in range(n - 1):
        for j in range(nv): f += [(I(k, j), I(k, j + 1), I(k + 1, j + 1), I(k + 1, j)), (I(k, j, 1), I(k + 1, j, 1), I(k + 1, j + 1, 1), I(k, j + 1, 1))]; iso += [(1, 0), (2, 0)]
        for j, l in ((0, 3), (nv, 4)): f.append((I(k, j), I(k + 1, j), I(k + 1, j, 1), I(k, j, 1))); iso.append((l, 0))
    for j in range(nv):
        for k, l in ((0, 5), (n - 1, 6)): f.append((I(k, j), I(k, j + 1), I(k, j + 1, 1), I(k, j, 1))); iso.append((l, 0))
    oggetto("lembo", alto + basso, f, NA, isole=iso, micro=.8, ang=50)
def spine():
    v, f, iso = [], [], []; NL = 6
    def spina(o, d, L, r, lab):
        d = d.normalized(); u = d.orthogonal().normalized(); w = d.cross(u); piega = u * rn.uniform(-.05, .05) + w * rn.uniform(-.05, .05); b = len(v)
        for t, q in ((0, .75), (.10, 1), (.55, .58)):
            c = o + d * L * t + piega * L * t * t; v.extend(c + (u * cos(2 * pi * i / NL) + w * sin(2 * pi * i / NL)) * r * q for i in range(NL))
        v.append(o + d * L + piega * L); f.append(tuple(b + i for i in range(NL))); iso.append((2 * lab + 1, 0))
        for k in range(2):
            for i in range(NL): f.append((b + k * NL + i, b + k * NL + (i + 1) % NL, b + (k + 1) * NL + (i + 1) % NL, b + (k + 1) * NL + i)); iso.append((2 * lab, 1 if i == 0 else 2 if i == NL - 1 else 0))
        for i in range(NL): f.append((b + 2 * NL + i, b + 2 * NL + (i + 1) % NL, b + 3 * NL)); iso.append((2 * lab, 1 if i == 0 else 2 if i == NL - 1 else 0))
    lab = 1; N = 34
    for k in range(N):      # sul bordo esterno, per tutto il giro tranne dove sta il lembo
        g = math.radians(145 + 300 * (k + rn.uniform(.15, .85)) / N); a = rn.uniform(-200, 200); fu = polo(1, g, 0) - polo(0, g, 0); tn = Vector((-fu.z, 0, fu.x))
        spina(polo(RE - 7, g, a), fu + tn * rn.gauss(0, .30) + AV * rn.gauss(0, .30), rn.uniform(120, 250), rn.uniform(7.5, 11), lab); lab += 1
    for g, s in ((205, 1), (232, 1), (28, 1), (300, 1), (160, -1), (330, -1), (250, -1)):      # poche infilate di piatto sui fianchi
        q = math.radians(g + rn.uniform(-6, 6)); fu = polo(1, q, 0) - polo(0, q, 0); tn = Vector((-fu.z, 0, fu.x))
        spina(polo(rn.uniform(520, 600), q, s * (LA - 4)), fu * .9 + tn * rn.uniform(-.5, .5) + AV * s * .42, rn.uniform(130, 190), rn.uniform(7, 9), lab); lab += 1
    oggetto("spine", v, f, SPI, isole=iso, micro=.01, ang=100)
def tutto():
    # fianchi appena mossi: gli strati non sono mai a filo
    st = [(RI - 6, LA - 5), (470, LA - 1), (520, LA - 5), (575, LA), (625, LA - 4), (RE - 5, LA - 1)]; sd = [(r, -a - rn.uniform(-2, 2)) for r, a in reversed(st)]; prof = st + [(RE, LA - 7), (RE, -LA + 7)] + sd
    m = len(st); fa = ["pa"] * (m - 1) + ["tf", "tf", "tf"] + ["pb"] * (m - 1) + ["ti"]
    anello("nastro", prof, fa, NA, ovale=.0025, micro=1, ang=50)
    c = LA + 4; anello("anima", [(RA, c - 3), (RA + 4, c), (RI, c), (RI, -c), (RA + 4, -c), (RA, -c + 3)], ["pa", "pa", "te", "pb", "pb", "ti"], CT, micro=1, ang=50)
    lembo(); spine()
