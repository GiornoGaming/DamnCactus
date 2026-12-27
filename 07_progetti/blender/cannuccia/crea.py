"""Cannuccia di carta pieghevole, dal disegno attrezzi_fila_it01. Misure in decimi di millimetro; 28 cm, a misura della mano del gioco (22 cm).
Base cercata e scartata (Fab, Drinking Straw): tubo a otto lati con le pieghe solo nella normal map. In piedi su z = 0: e' il capo che entra nel cactus."""
CA = MAT["Carta"]; R0, SP, SEG = 70, 8, 16
def Q(x, a, z): return P(x, a, Y0 - z)
def percorso():
    """(centro, tangente, raggio, schiacciamento) lungo la cannuccia: tratto dritto un po' storto, soffietto a sette pieghe che gira di 48 gradi, beccuccio."""
    out = []; Z1, G, RC = 1950, math.radians(48), 300
    storto = lambda z: 9 * sin(z / 330 + .4) * sin(pi * z / Z1) ** .5 if z > 0 else 0
    ammacco = lambda z: .10 * math.exp(-((z - 640) / 110) ** 2) + .07 * math.exp(-((z - 1330) / 90) ** 2)      # due punti dove la carta ha ceduto
    zz = [0, 60, 200, 380, 520, 600, 660, 740, 880, 1060, 1230, 1310, 1370, 1460, 1640, 1820, 1930]
    for z in zz: out.append((Vector((storto(z), 0, z)), Vector((0, 0, 1)), R0 * (1 + .015 * sin(z / 210)), ammacco(z)))
    c = Vector((RC, 0, Z1)); n = 7 * 4
    for k in range(n + 1):
        t = G * k / n; r = (71, 79, 79, 71)[k % 4] if k < n else 71
        out.append((c + Vector((-cos(t), 0, sin(t))) * RC, Vector((sin(t), 0, cos(t))), r, 0))
    p, d = out[-1][:2]
    for s, r in ((25, 69), (150, 69.5), (330, 70), (520, 69), (640, 70)): out.append((p + d * s, d, r, .03 * sin(s / 90)))
    return out
def giro_(q, dr):
    c, t, r, s = q; u = Vector((0, 1, 0)); w = t.cross(u); r += dr
    return [Q(p.x, -p.y, p.z) for j in range(SEG) for p in [c + w * (cos(2 * pi * j / SEG) * r * (1 + s)) + u * (sin(2 * pi * j / SEG) * r * (1 - s))]]
def tutto():
    q = percorso(); fuori = [giro_(x, 0) for x in q]
    piega = range(17, 17 + 29); dentro = [giro_((c, t, min(r, 71), s), -SP) for i, (c, t, r, s) in reversed(list(enumerate(q))) if i not in piega or (i - 17) % 4 == 0]
    giri("cannuccia", fuori + dentro, CA, chiuso=True, micro=1.6, ang=62)
