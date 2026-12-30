"""Borraccia di metallo ammaccata, dal disegno 01_concept/ui/macchinetta_vetrina_it01.png. Misure in mm: 205 col tappo.
Cercata prima in Fab (elenchi in locale), librerie CC0, SimReady e online (2026-12-29): solo modelli a pagamento o senza licenza chiara.

PARTE      FORMA VISTA                                                     STRUMENTO
corpo      fiasco schiacciato, fianchi dritti, spalle tonde, fondo tondo    giri di sezioni ovali
cucitura   cordolo di latta a mezza altezza                                 anello ovale
collo      cilindro corto con labbro                                        tornito
tappo      tappo a vite rigato (anello e catenella tolti dall'utente)       tornito
"""
LT, TP = (MAT[k] for k in ("Latta", "Tappo"))
Q = lambda x, a, z: P(x, a, Y0 - z)
def ovale(w, d, z, n=28):      # sezione a fagiolo: piu' piatta davanti, appena scavata dietro
    n = lati(n); o = []
    for k in range(n):
        t = 2 * pi * k / n; c, s = cos(t), sin(t); x = w / 2 * math.copysign(abs(c) ** .72, c); a = d / 2 * math.copysign(abs(s) ** .80, s); o.append(Q(x, a - 9 * (1 - (2 * x / w) ** 2) * (1 if s < 0 else .35) * -1, z))
    return o
def colpo(p, c, r, k): d = (p - c).length; return 0 if d > r else k * (1 - (d / r) ** 2) ** 2
def tutto():
    st = [(74, 34, 0), (98, 48, 3), (112, 57, 11), (120, 61, 24), (124, 63, 42), (126, 64, 66), (127, 64, 88), (126, 64, 108), (122, 62, 124), (112, 58, 138), (94, 51, 149), (70, 43, 156), (48, 38, 160)]
    R = [ovale(*s) for s in st]
    for g in R:
        for p in g:
            q = p.copy(); 
            for c, r, k, v in ((Q(-24, 34, 58), 30, 8, (0, 1, 0)), (Q(34, 32, 98), 24, 6, (0, 1, 0)), (Q(66, 0, 40), 30, 7, (-1, 0, 0)), (Q(-60, 6, 112), 26, 5, (1, 0, 0))): p += Vector(v) * colpo(q, c, r, k)
    giri("corpo", R, LT, micro=1, ang=50)
    c0, c1 = ovale(129, 66, 104), ovale(129, 66, 109); giri("cucitura", [ovale(122, 60, 103), ovale(130.5, 67.5, 104.5), ovale(130.5, 67.5, 108.5), ovale(122, 60, 110)], LT, tappi=False, micro=.6)
    o = Q(0, 2, 0); tornio("collo", smussa([(17, 156, 0), (17, 172, 2), (19.5, 173, 1), (19.5, 176, 1), (15, 177, 0)], 3, False), o, SU, LT, seg=24, micro=.5)
    n = 24; g = [[o + Vector((cos(2 * pi * k / (2 * n)) * r_, sin(2 * pi * k / (2 * n)) * r_, 0)) + SU * z for k in range(2 * n) for r_ in (r - (dr if k % 2 else 0),)] for r, dr, z in ((20, 0, 177), (22.5, 0, 178), (22.5, 1.7, 180), (22.5, 1.7, 196), (22.5, 0, 198), (19, 0, 201.5), (10, 0, 203))]
    giri("tappo", g, TP, micro=.3)
