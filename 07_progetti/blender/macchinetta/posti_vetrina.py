"""Posti della vetrina: unica fonte per crea.py, texture_extra.py e vetrina_piena.py (che scrive posti.json per Unreal). Misure in mm.
Dal 2026-12-30 cinque ripiani (richiesta dell'utente: oggetti piu' larghi), divisi per uso e, dentro ogni gruppo, dal meno caro al piu' caro."""
VX0, VX1, CART = -519, 219, 43      # bordi interni della vetrina, spazio di un cartello verticale
# altezza del ripiano, gruppi: (scritta grande, scritta piccola, oggetti). Un gruppo senza scritte continua quello del ripiano sopra: il cartello diventa alto due ripiani
PASSO = 190
RIPIANI = [(1467, [("BERE", "", ["cannuccia", "borraccia"]), ("RACCOGLIERE", "", ["sacchetto", "setaccio", "rastrello"])]),
           (1277, [("SPINARE", "A MANO", ["pinzette", "pettine", "nastro"])]),
           (1087, [("", "", ["pinza", "rullo", "rasoio"])]),
           (897, [("SPINARE", "A MOTORE", ["epilatore", "decespugliatore", "aspiraspine"])]),
           (707, [("TAGLIARE", "", ["coltellino", "sega", "motosega"])])]
POSTI, CARTELLI, DIVISORI, NOMI = [], [], [], []      # POSTI: (x, z, passo); CARTELLI: (x, centro z, altezza, grande, piccola); DIVISORI: (x, z)
for _z, _gr in RIPIANI:
    _p = (VX1 - VX0 - CART * len(_gr)) / sum(len(g[2]) for g in _gr); _x = VX0
    for _g, _s, _o in _gr:
        if _g: CARTELLI.append((_x + CART / 2, _z + 23, 150, _g, _s))
        else: _c = CARTELLI[-1]; CARTELLI[-1] = (_c[0], _c[1] - PASSO / 2, _c[2] + PASSO, *_c[3:])
        _x += CART; DIVISORI.append((_x, _z))
        for _n in _o: POSTI.append((round(_x + _p / 2, 1), _z, round(_p, 1))); NOMI.append(_n); _x += _p; DIVISORI.append((_x, _z))
def largo(p): return min(p, 182)      # la targhetta non segue il posto oltre questa misura
def grande(p): return p > 150      # spirale piu' larga, prezzo piu' a destra
SPINA_X = lambda p: 32 if grande(p) else 25
LUC_X = lambda p: largo(p) / 2 - (6 if p < 120 else 11)      # dal centro del posto al lucchetto: non copre il simbolo della spina
LAMPADA_X = CARTELLI[1][0]      # la lampadina sta dietro il secondo cartello: non finisce dietro un oggetto
CAMPIONE = NOMI.index("aspiraspine"); LUC = (POSTI[CAMPIONE][0] + LUC_X(POSTI[CAMPIONE][2]), POSTI[CAMPIONE][1] - 56)      # dove nasce il lucchetto; gli altri sono copie
