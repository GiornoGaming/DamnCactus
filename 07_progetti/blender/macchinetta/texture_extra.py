"""Ritocchi della macchinetta dentro dipingi.py: vernice scrostata agli angoli, cifre su tasti e rulli, celle del pannello, giri del nastro, vene del legno. Tutto dalla posizione sul modello."""
from PIL import ImageDraw, ImageFont
mm = pos * 1000; MX, MA, MZ = mm[:, 0], -mm[:, 1] - 434, mm[:, 2]      # x, davanti allo sportello, altezza
K = lambda n: cl == classe(n)
O = lambda *n: np.isin(ob, [nomi.index(q) for q in n])
def tinta(m, c, t): C[m] = mix(C[m], lin(np.array(c, float)), np.broadcast_to(t, len(m))[m].astype(np.float32))
# ---------- arancio: come nel disegno. Vernice liscia con toni larghi, bordi e angoli consumati con passaggio morbido, pochi colpi scuri
ar = K("Arancio"); g1, g2, g3 = fbm(pos, 3.2, 71, 3), fbm(pos, 9, 73, 4), fbm(pos, 48, 77, 4)
C[ar] = lin(BASE)[cl][ar] * (1 + .10 * (g1[ar] - .5) + .05 * (medio[ar] - .5))[:, None]
tinta(ar, (196, 78, 38), sm(.48, .74, g1) * .55); tinta(ar, (240, 140, 66), sm(.50, .76, fbm(pos, 4.5, 79, 3)) * .40)
lx = np.minimum(617 - np.abs(MX), 400); la = np.minimum(np.abs(MA), np.abs(MA + 868)); alto = 1750 - MZ; ord_ = np.sort(np.stack([lx, la, np.minimum(MZ, alto)], 1), 1)
bordo_, ang = ord_[:, 1], ord_[:, 2]      # distanza dallo spigolo piu' vicino e dall'angolo piu' vicino
q = .66 * np.exp(-ang / 150) + .46 * np.exp(-bordo_ / 17) + .34 * np.exp(-MZ / 95) * (np.abs(nor[:, 2]) < .7)
cons = g2 * .80 + q * .74 + (g3 - .5) * .16
alone = sm(.60, .78, cons) * ar; nuda = sm(.70, .785, cons) * ar
tinta(ar, (204, 128, 92), alone * .60); tinta(ar, (176, 140, 136), sm(.60, .80, fbm(pos, 6.5, 141, 4)) * (np.abs(nor[:, 0]) > .7) * .55); tinta(ar, (172, 146, 134), nuda * .92); tinta(ar, (112, 82, 70), nuda * sm(.50, .70, g3) * .45)
rug = sm(.785, .83, fbm(pos, 21, 83, 5) + .05 * np.exp(-bordo_ / 90)) * ar * (1 - nuda); tinta(ar, (112, 60, 42), rug * .75)      # pochi colpi
tinta(ar, (150, 78, 46), sm(.62, .82, fbm(pos * [1, 1, .09], 40, 87, 3)) * sm(.45, .62, g2) * (np.abs(nor[:, 2]) < .5) * .22)      # colature
def riga_(m, a, b, w, c, t):      # graffio lungo: punti (posizione, altezza) sul piano di m
    pu_, pv_ = m[1], m[2]; d = np.array(b, float) - a; L = np.hypot(*d); d /= L; s_ = (pu_ - a[0]) * d[0] + (pv_ - a[1]) * d[1]; e_ = np.abs((pu_ - a[0]) * -d[1] + (pv_ - a[1]) * d[0] + 2.2 * np.sin(s_ / 23.)); l_ = w * (1 - np.abs(2 * s_ / L - 1) ** 2) * (.5 + medio); tinta(ar & m[0], c, sm(.5, -.5, e_ - l_) * (s_ > 0) * (s_ < L) * t)
SX, FR = (nor[:, 0] < -.7, -MA, MZ), ((nor[:, 1] < -.7) & (MA > -30), MX, MZ)
for a, b, w in (((250, 1190), (400, 1030), 2.6), ((290, 1130), (410, 1140), 2.2), ((330, 1160), (360, 1010), 1.8), ((640, 640), (560, 470), 2.4), ((600, 660), (590, 500), 2.), ((720, 1420), (650, 1250), 2.2), ((430, 860), (380, 700), 2.6), ((400, 850), (372, 720), 1.8), ((250, 420), (330, 300), 2.4), ((560, 1500), (500, 1440), 2.2), ((760, 900), (800, 760), 2.)): riga_(SX, a, b, w, (92, 52, 40), .85)
for a, b, w in (((330, 1690), (420, 1560), 3.), ((350, 1700), (400, 1600), 2.), ((-520, 330), (-455, 300), 2.2), ((-470, 120), (-380, 200), 2.4), ((-450, 200), (-400, 110), 2.4), ((-430, 215), (-420, 105), 1.8)): riga_(FR, a, b, w, (92, 52, 40), .85)
sporco = np.where(ar, np.clip(sporco * .55 + nuda * .15, 0, .8), sporco); usura = np.where(ar, nuda * .35, usura)
# ---------- ferro: bruno caldo e liscio, chiaro dove si tocca, scuro nei solchi
fe = K("Ferro") | K("FerroScuro") | K("Lamiera"); C[fe] = lin(BASE)[cl][fe] * (1 + .30 * (largo[fe] - .5) + .16 * (medio[fe] - .5))[:, None]
tinta(fe, (124, 80, 58), sm(.46, .74, fbm(pos, 14, 91, 4)) * .62); tinta(fe, (208, 194, 178), sm(.55, .80, fbm(pos, 26, 95, 3)) * .30); tinta(fe, (66, 44, 34), sm(.15, .70, 1 - ao) * .85)
la_ = K("Lamiera"); rr_ = np.hypot(MX - 846, MA + 330); tinta(la_, (214, 188, 154), sm(166, 176, rr_) * .8); tinta(la_, (150, 108, 76), sm(.50, .80, fbm(pos * [1, 1, .35], 12, 97)) * .35)
# ---------- cifre: disegnate con un carattere, posate per posizione
F1 = lambda s: ImageFont.truetype("arialbd.ttf", s); F2 = lambda s: ImageFont.truetype(QUI + "../../../../_libreria/font/Roboto-BoldCondensed.ttf", s)
def scritta(t, px_, wh, fin=None):      # fin: lato in texel sul modello, per bordi sfumati di un texel
    im = Image.new("L", wh, 0); ImageDraw.Draw(im).text((wh[0] / 2, wh[1] / 2), t, 255, F1(px_), anchor="mm"); return np.asarray(im.resize((fin, fin), Image.LANCZOS) if fin else im, np.float32) / 255
def posa(m, img, u, v):      # u, v in 0..1 sulle facce di m; bilineare, senno' i bordi delle cifre vengono a gradini
    o = np.zeros(N, np.float32); i = np.flatnonzero(m); i = i[(u[i] >= 0) & (u[i] < 1) & (v[i] >= 0) & (v[i] < 1)]; H_, W_ = img.shape
    x, y = np.clip(u[i] * W_ - .5, 0, W_ - 1.001), np.clip((1 - v[i]) * H_ - .5, 0, H_ - 1.001); a, b = x.astype(int), y.astype(int); fx, fy = x - a, y - b
    o[i] = (img[b, a] * (1 - fx) + img[b, a + 1] * fx) * (1 - fy) + (img[b + 1, a] * (1 - fx) + img[b + 1, a + 1] * fx) * fy; return o
ta = K("Tasti"); front = ta & (nor[:, 1] < -.6)
for i, t in enumerate(["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#", "A", "B", "C"]):
    cx_, cz_ = 372 + i % 3 * 40, 963 - i // 3 * 45; vic = (np.abs(MX - cx_) < 19) & (np.abs(MZ - cz_) < 21)
    if i == 11: tinta(ta & vic, (196, 44, 34), np.ones(N) * .92)
    tinta(ta, (54, 42, 34), posa(front & vic, scritta(t, 340, (400, 400), 150), (MX - cx_) / 30 + .5, (MZ - cz_) / 30 + .5) * (.6 + .5 * medio))
tinta(ta, (120, 92, 66), sm(.5, .75, fbm(pos, 90, 101)) * .5)
ru = K("Rulli"); an = np.degrees(np.arctan2(MZ - 1135, MA - 34)); RUL = [294 + 15.5 + i * 32 + 8 * ((i > 0) + (i > 3)) for i in range(7)]      # 0 davanti, positivo in su
for i in range(7):      # rulli uguali, da 0 a 9: a riposo segnano 0 000 000 (cifra centrata a 8 gradi, dove cade lo sguardo); una cifra = 36 gradi attorno a X
    mio = ru & (ob == nomi.index(f"rullo_{i + 1}")) & (np.abs(nor[:, 0]) < .7)
    for c_ in range(10):
        da_ = (an - (8 - 36 * c_) + 180) % 360 - 180; tinta(ru, (52, 40, 34), posa(mio & (np.abs(da_) < 18), scritta(str(c_), 700, (600, 600), 200), (MX - RUL[i]) / 28 + .5, da_ / 38 + .5) * (.72 + .3 * medio))
tinta(ru, (150, 118, 86), sm(.45, .75, fbm(pos, 40, 103)) * .35)
# ---------- pannello solare: coordinate sue
import math as _m
t_, g_ = _m.radians(45.6), _m.radians(.75); p0 = np.array([-.222, -.434 + .086, 1.766]); ux = np.array([_m.cos(g_), _m.sin(g_), 0]); uy = np.array([-_m.sin(g_) * _m.cos(t_), _m.cos(g_) * _m.cos(t_), _m.sin(t_)])
ce = K("Celle"); pu, pv = ((pos - p0) @ ux) * 1000 - 21, ((pos - p0) @ uy) * 1000 - 21; cu, cv = 692 / 6, 454 / 4; fu, fv = np.abs((pu / cu) % 1 - .5) * cu, np.abs((pv / cv) % 1 - .5) * cv
riga = np.maximum(sm(cu / 2 - 2.6, cu / 2 - 1.4, fu), sm(cv / 2 - 2.6, cv / 2 - 1.4, fv)); angolo = sm(cu / 2 + cv / 2 - 17, cu / 2 + cv / 2 - 15.5, fu + fv)
tinta(ce, (40, 52, 92), sm(.4, .6, fbm(np.floor(np.stack([pu / cu, pv / cv, pv * 0], 1)) + .5, 3.7, 105, 1)) * .6); tinta(ce, (112, 126, 160), np.maximum(sm(.9, .5, np.abs(fu - cu / 6)), sm(.6, .3, np.abs((pv / 5.6) % 1 - .5) * 5.6) * .35) * .55); tinta(ce, (206, 210, 216), np.maximum(riga, angolo) * .9)
polv = sm(.40, .80, fbm(pos, 9, 107, 5) + .16 * np.exp(-np.minimum(pv, 454 - pv) / 40) + .10 * np.exp(-pv / 90)) * ce; tinta(ce, (176, 140, 104), np.clip(polv * .62 + .14, 0, 1)); sporco = np.where(ce, polv * .8, sporco)
# ---------- nastro, cartone, legno, interno, lama, spine
# ---------- scritte fisse e simbolo della spina. Nomi, prezzi e soldi li scrive il gioco
def testo_(m, t, cx, cz, h, col, forza=.92, ppm=5.):      # h: altezza delle maiuscole in mm; ppm: punti per mm, vicino ai texel veri
    f = F2(400); b = f.getbbox(t); q = f.getbbox("H"); k = (q[3] - q[1]) / h; W_, H_ = b[2] - b[0] + 80, q[3] - q[1] + 240; im = Image.new("L", (W_, H_), 0); ImageDraw.Draw(im).text((40 - b[0], 120 - q[1]), t, 255, f)
    im = im.resize((max(2, int(W_ / k * ppm)), max(2, int(H_ / k * ppm))), Image.LANCZOS); tinta(m, col, posa(m & (nor[:, 1] < -.6), np.asarray(im, np.float32) / 255, (MX - cx) / (W_ / k) + .5, (MZ - cz) / (H_ / k) + .5) * forza * (.86 + .2 * medio))
def spina_(m, cx, cz, h, ppm=6.):      # una spina vera: base tonda, punta sottile, storta di 35 gradi; crema col contorno scuro
    for gr, col in ((.115, (62, 40, 28)), (0, (246, 226, 168))):
        im = Image.new("L", (400, 400), 0); d = ImageDraw.Draw(im); a = np.radians(35); u = np.array([np.sin(a), -np.cos(a)]); w = np.array([u[1], -u[0]]); P0 = np.array([200, 200]) - u * 150
        for t in np.linspace(0, 1, 90): r = max(1, 34 * (1 - t) ** .8 + 400 * gr * .5); c_ = P0 + u * 300 * t + w * 26 * np.sin(np.pi * t); d.ellipse([*(c_ - r), *(c_ + r)], 255)
        n_ = max(4, int(h * ppm)); tinta(m, col, posa(m & (nor[:, 1] < -.6), np.asarray(im.resize((n_, n_), Image.LANCZOS), np.float32) / 255, (MX - cx) / h + .5, (MZ - cz) / h + .5))
SCURO = (62, 42, 32)
testo_(O("insegna"), "DAMN CACTUS", -222, 1698, 44, (122, 34, 18)); testo_(O("targa_soldi"), "DA SPENDERE", 412, 1616, 19, SCURO); testo_(O("scheda"), "DURATA", 412 - 125 + 34, 1392, 13, (44, 38, 34)); testo_(O("targa_liberta"), "ALLA LIBERTÀ", 412, 1048, 15, (44, 38, 34)); testo_(O("pulsante"), "COMPRA", 412, 1262, 36, (250, 226, 196))
spina_(O("targa_soldi"), 412 + 62, 1576, 36); spina_(O("scheda"), 412 + 62, 1434, 36)
PV = {}; exec(compile(open(QUI + "posti_vetrina.py", encoding="utf-8").read(), "posti_vetrina.py", "exec"), PV)
for x_, z_, p_ in PV["POSTI"]: spina_(O("targhette"), x_ + PV["SPINA_X"](p_), z_ - 38.5, 21 if PV["grande"](p_) else 19)
ct_ = O("cartelli"); C = np.where(ct_[:, None], lin(np.array([[232, 218, 186.]])) * (.88 + .24 * medio)[:, None], C)      # smalto crema, scritta petrolio, in verticale: stacca dal fondo e non si confonde con i prezzi
def verticale_(m, t, cx, cz, h, col, forza=.94, ppm=5.):      # come testo_, ma si legge dal basso in alto
    f = F2(400); b = f.getbbox(t); q = f.getbbox("H"); k = (q[3] - q[1]) / h; W_, H_ = b[2] - b[0] + 80, q[3] - q[1] + 240; im = Image.new("L", (W_, H_), 0); ImageDraw.Draw(im).text((40 - b[0], 120 - q[1]), t, 255, f)
    im = im.resize((max(2, int(W_ / k * ppm)), max(2, int(H_ / k * ppm))), Image.LANCZOS); tinta(m, col, posa(m & (nor[:, 1] < -.6), np.asarray(im, np.float32) / 255, (MZ - cz) / (W_ / k) + .5, -(MX - cx) / (H_ / k) + .5) * forza * (.86 + .2 * medio))
PT_ = (12, 44, 44)
for x_, z_, h_, g_t, p_t in PV["CARTELLI"]:
    if p_t and h_ > 200: verticale_(ct_, f"{g_t} {p_t}", x_, z_, 20, PT_, .97)
    elif p_t: verticale_(ct_, g_t, x_ - 7, z_, 14.5, PT_, .97); verticale_(ct_, p_t, x_ + 9.5, z_, 12.5, PT_, .97)
    else: verticale_(ct_, g_t, x_, z_, 18 if len(g_t) < 9 else 17, PT_, .97)
sml = K("Smalto"); tinta(sml, (150, 104, 70), sm(.60, .80, fbm(pos, 30, 151, 4)) * .45)
lu_ = O("lucchetto") & (nor[:, 1] < -.6); tinta(lu_, (30, 22, 18), np.maximum(sm(4.6, 3.8, np.hypot(MX - PV['LUC'][0], MZ - PV['LUC'][1] - 2)), ((np.abs(MX - PV['LUC'][0]) < 1.8) & (MZ < PV['LUC'][1] + 2) & (MZ > PV['LUC'][1] - 9)) * 1.))
for x0, z0, n_ in ((-520, 522, 5), (-430, 527, 5), (-340, 520, 5), (-545, 450, 5), (-250, 526, 3), (110, 525, 5), (196, 519, 4)):      # i giorni contati sulla vernice
    for k_ in range(min(n_, 4)): riga_(FR, (x0 + 15 * k_ + k_ % 2 * 2, z0 + 48 + k_ % 3 * 3), (x0 + 15 * k_ - 3, z0 + k_ % 2 * 4), 2.6, (92, 52, 40), .9)
    if n_ == 5: riga_(FR, (x0 - 14, z0 + 8), (x0 + 62, z0 + 42), 2.6, (92, 52, 40), .9)
le = K("Legno"); vena = .5 + .5 * np.sin(MX * .55 + 9 * fbm(pos * [3, 3, .35], 22, 109)); tinta(le, (74, 38, 24), vena * .55); tinta(le, (164, 108, 72), sm(.58, .7, fbm(pos * [1, 1, .3], 60, 111)) * .5)
tinta(K("Interno"), (120, 88, 60), sm(.45, .75, fbm(pos, 7, 113)) * .45 + sm(.6, 1, nor[:, 2]) * .4); ac = K("Acciaio"); tinta(ac, (108, 70, 48), sm(.62, .74, fbm(pos, 55, 115, 5)) * .7)
sp = K("Spine"); tinta(sp, (196, 158, 92), sm(.4, .7, fbm(pos * [1, 1, .4], 18, 117)) * .55); tinta(sp, (240, 230, 190), sm(.5, .75, fbm(pos, 26, 119)) * .5)
E[:] = 0; E[K("Luce")] = lin(np.array([255, 206, 122.]))

sporco = np.where(fe, sporco * .45, sporco)
sp_ = O("spirale"); tinta(sp_, (58, 48, 44), np.ones(N) * .82); sporco = np.where(sp_, .75, sporco)      # le spirali restano indietro rispetto alla merce
pe = K("Petrolio"); C[pe] = lin(BASE)[cl][pe] * (1 + .16 * (largo[pe] - .5) + .10 * (medio[pe] - .5))[:, None]; tinta(pe, (38, 70, 70), sm(.50, .78, fbm(pos, 6, 161, 4)) * .55); tinta(pe & O("ripiani", "divisori"), (54, 86, 84), np.ones(N) * .45)      # smalto petrolio (scelta dell'utente, 2026-12-30): il fondo un filo piu' chiaro dei ripiani
tinta(pe, (120, 92, 74), sm(.70, .78, fbm(pos, 20, 163, 5) + .10 * np.exp(-np.clip(MA + 73, 0, 99) / 6) * O("ripiani")) * .8); sporco = np.where(pe, sporco * .35, sporco)
# ---------- vetro: polvere negli angoli e in basso, centro pulito, crepe sui punti misurati nel disegno
ve = K("Vetro"); ix_ = np.flatnonzero(ve); vx, vz = MX[ix_], MZ[ix_]; U_, V_ = (vx + 150) / 731, (vz - 1120) / 975      # -0,5..0,5
b_ = np.minimum(.5 - np.abs(U_), (.5 - np.abs(V_)) * 1.35); n1, n2 = fbm(pos[ix_], 5, 131, 6), fbm(pos[ix_], 60, 137, 4)
p_ = n1 + .30 * np.exp(-np.clip(b_, 0, 1) / .10) + .20 * sm(.0, -.42, V_) - .13 * np.exp(-(U_ ** 2 / .07 + (V_ - .06) ** 2 / .05)); velo = sm(.70, 1.2, p_ + .16 * (n2 - .5))      # e' anche il menu: la polvere resta negli angoli
c_v = np.array([196, 154, 106.]) + (n2[:, None] - .5) * 46; op = .03 + .34 * velo
CREPE = [[[36,1607],[62,1592],[84,1590]],[[215,1572],[176,1590],[150,1607]],[[215,780],[150,732],[112,698],[60,680]],[[112,698],[88,706]],[[150,732],[168,710],[215,702]],[[-515,1540],[-470,1572],[-440,1607]]]
dc = np.full(len(ix_), 99., np.float32); rc = np.random.default_rng(1)
for c0 in CREPE:
    pt = []
    for (x0, z0), (x1, z1) in zip(c0, c0[1:]): k_ = max(3, int(np.hypot(x1 - x0, z1 - z0) / 24)); pt += [(x0 + (x1 - x0) * t / k_ + rc.normal(0, 2.4), z0 + (z1 - z0) * t / k_ + rc.normal(0, 2.4)) for t in range(k_)]
    pt.append(c0[-1])
    for (x0, z0), (x1, z1) in zip(pt, pt[1:]):
        dx, dz = x1 - x0, z1 - z0; t = np.clip(((vx - x0) * dx + (vz - z0) * dz) / (dx * dx + dz * dz), 0, 1); w_ = rc.uniform(.5, 1.3); dc = np.minimum(dc, np.hypot(vx - x0 - t * dx, vz - z0 - t * dz) - w_)
lin_, omb = sm(.6, -.3, dc) * (.25 + .75 * sm(.40, .58, fbm(pos[ix_], 24, 149, 2))), sm(6, 0, dc); c_v = c_v * (1 - .5 * omb[:, None]) * (1 - lin_[:, None]) + np.array([236, 222, 200.]) * lin_[:, None]
C[ix_] = lin(np.clip(c_v, 32, 240)); OP[ix_] = np.maximum(np.maximum(op, omb * .35), lin_ * .9); sporco[ix_] = velo * .6
