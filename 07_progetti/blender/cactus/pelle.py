"""Pelle del cactus a botte: i colori di AssetFurnace, ripuliti e raddrizzati sulle nostre coste.
Uso: <python con numpy e cv2> pelle.py      (va bene quello di AssetFurnace)
Ingresso: sorgenti/pelle_furnace_svolta.npz = il modello di Furnace guardato dal suo asse, un raggio per punto (righe dal basso, colonne = angolo).
Passi: 1 segue le creste  2 toglie spine e buchi  3 toglie luce e ombre dipinte  4 raddrizza: una colonna = una posizione sulla costa  5 grana e rilievo
Esce: texture/T_CactusBotte_BC.png, _N.png (DirectX), _ORM.png e sorgenti/creste.npz (angoli delle creste, letti da crea_botte.py)"""
import numpy as np, cv2, os
Q = os.path.dirname(os.path.abspath(__file__)) + '/'
COSTE, W, HB = 17, 4096, 3136          # la buccia occupa le prime HB righe dell'atlante 4096x4096
d = np.load(Q + 'sorgenti/pelle_furnace_svolta.npz'); hit, ok, col = (d[k][::-1] for k in ('hit', 'ok', 'col')); zz = d['zz'][::-1]; rr = d['rr'][::-1]
h, w = ok.shape; r = np.hypot(hit[..., 0] + .104, hit[..., 1] - .012).astype('f4')
def giro(a, k):      # sfocatura che gira attorno al cactus
    m = 3 * k; b = np.concatenate([a[:, -m:], a, a[:, :m]], 1); return cv2.GaussianBlur(b, (0, 0), k)[:, m:-m]
def tappa(a, buchi, raggio=5):
    m = 64; b = np.concatenate([a[:, -m:], a, a[:, :m]], 1); g = np.concatenate([buchi[:, -m:], buchi, buchi[:, :m]], 1).astype('u1'); return cv2.inpaint(b, g, raggio, cv2.INPAINT_TELEA)[:, m:-m]
# fondo ondulato: ogni colonna continua con il suo ultimo colore
fine = np.array([np.nonzero(ok[:, j])[0].max() for j in range(w)]) - 40
for j in range(w): col[fine[j]:, j] = col[fine[j] - 24:fine[j], j].mean(0); r[fine[j]:, j] = r[fine[j] - 1, j]
# 1. creste
alto = giro(r, 5) - giro(r, 26); alto /= giro(np.abs(alto), 60) + 1e-5
semi = [40, 115, 180, 270, 365, 455, 545, 630, 715, 815, 900, 995, 1110, 1205, 1300, 1395, 1470]; riga0 = 700; tr = np.zeros((h, COSTE), 'f4')
for c, s in enumerate(semi):
    x = s + int(np.argmax(alto[riga0, np.arange(s - 14, s + 15) % w])) - 14
    for verso in (1, -1):
        p = float(x); vel = 0.
        for i in range(riga0, h if verso > 0 else -1, verso):
            if 130 < i < 900: f = np.arange(-7, 8); k = alto[i, (int(round(p)) + f) % w] - .05 * f ** 2; e = np.exp(3 * (k - k.max())); vel = .9 * vel + .1 * float((e * f).sum() / e.sum()); p += .35 * vel
            tr[i, c] = p
tr = np.stack([np.convolve(np.pad(tr[:, c], 60, 'edge'), np.hanning(121) / np.hanning(121).sum(), 'valid') for c in range(COSTE)], 1)
# 2. macchie delle spine: tutto cio' che non e' verde come il suo intorno, piu' l'attacco del braccio
c8 = cv2.GaussianBlur(col, (0, 0), 1); lab = cv2.cvtColor(c8, cv2.COLOR_RGB2LAB).astype('f4'); med = cv2.medianBlur(np.concatenate([c8[:, -80:], c8, c8[:, :80]], 1), 61)[:, 80:-80]; lm = cv2.cvtColor(med, cv2.COLOR_RGB2LAB).astype('f4')
dl = lab - lm; mac = (dl[..., 1] > 5) | (dl[..., 0] > 26) | (dl[..., 0] < -30) | ~ok & (np.arange(h)[:, None] < fine[None] - 2)
mac = cv2.dilate(mac.astype('u1'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); mac[:130] = cv2.dilate(mac[:130], np.ones((9, 9), 'u1'))
pul = tappa(col, mac)
# 3. luce dipinta: resta il disegno delle coste, il fondo prende il colore del lato illuminato
lin = (pul.astype('f4') / 255) ** 2.2; basso = np.stack([giro(lin[..., k], 70) for k in range(3)], -1); buono = np.r_[0:660, 1230:1536]
meta = np.median(basso[:, buono], 1); meta = np.stack([np.convolve(np.pad(meta[:, k], 90, 'edge'), np.hanning(181) / np.hanning(181).sum(), 'valid') for k in range(3)], 1)
verde = np.median(meta[180:480], 0) * np.array([.78, 1.02, .98]);      # un filo piu' carico, come nel disegno
meta = meta * .35 + verde * .65                         # in basso un po' piu' spento, come nel disegno
lin = lin / basso * (basso ** .12 * meta[:, None] ** .88)
# 4. raddrizza: u = costa + posizione fra due creste (la cresta sta a u intero); v = lunghezza lungo il profilo
def arco(z, q): s = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(q)))]; return s / s[-1]
nuova = int(np.argmin(np.abs(zz - -.42))); riga = np.interp(np.linspace(0, 1, HB), arco(zz[:nuova], rr[:nuova]), np.arange(nuova)); ug = np.arange(W) / W * COSTE; c0 = ug.astype(int)
T = np.concatenate([tr, tr[:, :1] + w], 1); Ti = np.stack([np.interp(riga, np.arange(h), T[:, c]) for c in range(COSTE + 1)], 1)
mx = (Ti[:, c0] * (1 - (ug - c0)) + Ti[:, c0 + 1] * (ug - c0)).astype('f4'); my = np.repeat(riga[:, None], W, 1).astype('f4')
B = np.concatenate([lin, lin], 1).astype('f4'); pelle = cv2.remap(B, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
# dove Furnace aveva fuso il braccio: tre coste buone prese dall'altro lato, con il bordo sfumato
k = W // COSTE; toppa = np.roll(pelle, 4 * k, 1); rh = [int(np.argmin(np.abs(riga - x))) for x in (500, 700)]; ms = np.zeros((HB, W), 'f4'); ms[rh[0]:rh[1], int(14.6 * k):int(16.9 * k)] = 1; ms = cv2.GaussianBlur(ms, (0, 0), 45)[..., None]; pelle = pelle * (1 - ms) + toppa * ms
cucito = np.linspace(0, 1, 60)[None, :, None]; pelle[:, -60:] = pelle[:, -60:] * (1 - cucito) + pelle[:, :1] * cucito      # la cucitura cade su una cresta
np.savez(Q + 'sorgenti/creste.npz', angoli=(Ti + .5) / w * 2 * np.pi)
# 5. grana: chiazze, pori e un filo chiaro sulle creste; il rilievo nasce dalle stesse mappe
rng = np.random.default_rng(3)
def rumore(hh, ww, passo):
    a = rng.normal(0, 1, (hh // passo + 3, ww // passo)).astype('f4'); a = np.concatenate([a, a[:, :2]], 1); a = cv2.resize(a, None, fx=passo, fy=passo, interpolation=cv2.INTER_CUBIC)[:hh, passo // 2:passo // 2 + ww]; return a / a.std()
n = {p: rumore(HB, W, p) for p in (4, 8, 20, 56, 150)}
t = np.abs((ug + .5) % 1 - .5) * 2                                                           # 0 sulla cresta, 1 nel solco
chiaz = .45 * n[150] + .35 * n[56] + .2 * n[20]; pori = 0 * n[8]
val = 1 + .035 * chiaz + .014 * n[4] - .10 * pori + .10 * np.exp(-(t / .10) ** 2)[None] - .10 * np.clip((t - .72) / .28, 0, 1)[None] ** 1.5
giallo = np.clip(.5 + .5 * n[150], 0, 1)[..., None] * .10; pelle = pelle * val[..., None] * (1 - giallo) + pelle * val[..., None] * np.array([1.22, 1.06, .78]) * giallo
A = np.zeros((4096, 4096, 3), 'f4'); H = np.zeros((4096, 4096), 'f4'); R = np.full((4096, 4096), .45, 'f4'); A[:HB] = pelle
H[:HB] = 2.6 * n[150] + .55 * n[56] + .20 * n[20] + .03 * n[8]; R[:HB] = np.clip(.43 + .035 * n[56] + .02 * n[8] + .10 * pori + .10 * np.clip((t - .7) / .3, 0, 1)[None], .25, .8)
# braccio: la stessa buccia (9 coste prese dal lato buono), piu' calda nei solchi come nel disegno
y0 = HB + 24; ha, wa = 900, 1480; k9 = W // COSTE * 9; x9 = W // COSTE * 13; pz = np.concatenate([pelle, pelle], 1)[700:1700, x9:x9 + k9]; hz = np.concatenate([H[:HB]] * 2, 1)[700:1700, x9:x9 + k9]
pz = cv2.resize(pz, (wa, ha), interpolation=cv2.INTER_AREA); u9 = np.arange(wa) / wa * 9; t9 = np.abs((u9 + .5) % 1 - .5) * 2; lunghe = cv2.GaussianBlur(rumore(ha, wa, 70), (0, 0), sigmaX=6, sigmaY=130); lunghe /= lunghe.std(); caldo = (np.clip((t9 - .25) / .75, 0, 1)[None] * np.clip(.6 + .3 * lunghe, 0, 1))[..., None] * .5
f = np.linspace(0, 1, 40)[None, :, None]; pz[:, -40:] = pz[:, -40:] * (1 - f) + pz[:, :1] * f
A[y0:y0 + ha, 24:24 + wa] = pz * (1 - caldo) + pz * np.array([1.75, 1.02, .55]) * caldo; H[y0:y0 + ha, 24:24 + wa] = cv2.resize(hz, (wa, ha)) * .3
# taglio: orlo verde vivo, polpa chiara bagnata, anello di vasi
cxp, cyp, rag = 2000, y0 + 450, 440; yy, xx = np.mgrid[-450:450, -450:450].astype('f4'); an = np.arctan2(yy, xx); q = np.hypot(xx, yy) / rag; mos = 1 + .05 * np.sin(3 * an + .6) + .03 * np.sin(7 * an); q2 = q * mos
nn = rumore(900, 900, 30) * .5 + rumore(900, 900, 90) * .5; lerp = lambda a, b, k: a + (b - a) * k[..., None]; ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
srgb = lambda *c: (np.array(c, 'f4') / 255) ** 2.2
cut = lerp(np.broadcast_to(srgb(232, 240, 196), (900, 900, 3)), srgb(206, 224, 142), ss(.30, .66, q2 + .05 * nn)); cut = lerp(cut, srgb(132, 184, 44), ss(.68, .84, q2 + .03 * nn)); cut = lerp(cut, srgb(92, 142, 40), ss(.90, .98, q2))
raggi = np.sin(an * 46 + 3 * nn) * ss(.2, .5, q2) * (1 - ss(.75, .9, q2)); cut = cut * (1 + .05 * raggi + .03 * nn)[..., None]; vasi = np.exp(-((q2 - .56) / .022) ** 2) * (np.sin(an * 17) > .35); cut = lerp(cut, srgb(150, 186, 74), vasi * .7)
A[y0:y0 + 900, cxp - 450:cxp + 450] = cut; H[y0:y0 + 900, cxp - 450:cxp + 450] = nn * .7 + raggi * .8 - vasi * 2; R[y0:y0 + 900, cxp - 450:cxp + 450] = .22 + .06 * nn
A[y0:y0 + 256, 2560:2816] = srgb(236, 214, 158) * (1 + .05 * rumore(256, 256, 32))[..., None]; H[y0:y0 + 256, 2560:2816] = rumore(256, 256, 64); R[y0:y0 + 256, 2560:2816] = .8      # areole
vuoto = A.sum(-1) == 0; A[vuoto] = srgb(96, 140, 112)
bc = np.clip(np.clip(A, 0, 1) ** (1 / 2.2) * 255, 30, 243).astype('u1'); cv2.imwrite(Q + 'texture/T_CactusBotte_BC.png', bc[..., ::-1])
H = cv2.GaussianBlur(H, (0, 0), 1.2); gx = np.roll(H, -1, 1) - np.roll(H, 1, 1); gy = np.roll(H, -1, 0) - np.roll(H, 1, 0); K = .9; N = np.stack([-gx * K, -gy * K, np.ones_like(H)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)      # y verso il basso = DirectX
cv2.imwrite(Q + 'texture/T_CactusBotte_N.png', ((N * .5 + .5) * 255).round().astype('u1')[..., ::-1])
cv2.imwrite(Q + 'texture/T_CactusBotte_ORM.png', (np.stack([np.ones_like(R), np.clip(R, .1, 1), np.zeros_like(R)], -1) * 255).astype('u1')[..., ::-1])
# spina: base brunita, corpo crema, punta rosata (colori del disegno)
v = np.linspace(0, 1, 512)[:, None]; g = np.zeros((512, 128, 3), 'f4') + srgb(236, 214, 176); g = lerp(g, srgb(226, 192, 176), np.repeat(ss(.0, .35, 1 - v), 128, 1) * 0 + np.repeat(ss(.62, 1, v), 128, 1) * .8); g = lerp(g, srgb(188, 142, 92), np.repeat(1 - ss(0, .22, v), 128, 1) * .85); g *= (1 + .05 * cv2.GaussianBlur(rng.normal(0, 1, (512, 128)).astype('f4'), (0, 0), sigmaX=1.2, sigmaY=40) * 8)[..., None]
cv2.imwrite(Q + 'texture/T_Spina_BC.png', np.clip(np.clip(g, 0, 1) ** (1 / 2.2) * 255, 30, 243).astype('u1')[::-1, :, ::-1])      # base in basso
# foglio di controllo
prov = col.copy(); [cv2.circle(prov, (int(tr[i, c]) % w, i), 1, (255, 60, 0), -1) for c in range(COSTE) for i in range(0, h, 4)]
cv2.imwrite(os.environ.get('CONTROLLO', Q + 'sorgenti/controllo_pelle.png'), np.concatenate([prov, pul, cv2.resize(bc, (1024, 1024), interpolation=cv2.INTER_AREA)], 1)[..., ::-1])
