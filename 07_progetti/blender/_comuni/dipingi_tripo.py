"""Colora un oggetto preparato da da_tripo.py: ogni texel conosce il suo punto, la sua sporgenza e la sua classe. Niente disegno proiettato, niente luce dipinta.
uv run --no-project --with numpy --with scipy --with pillow python dipingi_tripo.py <secchio|tanica|cisterna|scarpe_clown> [ris]
Esce in ../<nome>/texture/: T_<Nome>_BC, _ORM, _N (DirectX, per Unreal), _N_GL (per Blender)."""
import sys, os, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, distance_transform_edt
N = sys.argv[1]; NOME = {"secchio": "Secchio", "tanica": "Tanica", "cisterna": "Cisterna", "scarpe_clown": "ScarpeClown"}[N]; D = os.path.dirname(os.path.abspath(__file__)) + f"/../{N}/texture/"; Z = np.load(D + "cotte.npz"); S = float(Z["scala"]); RIS = int(sys.argv[2]) if len(sys.argv) > 2 else {"cisterna": 4096}.get(N, 2048)      # la cisterna e' lunga un metro e venti: a 2048 era sfocata
cl = Z["classe"].astype(np.float32); f = max(1, cl.shape[0] // RIS); RES = cl.shape[0] // f; ok = cl > -.5
def giu(a):      # media dei soli texel pieni
    a = a.astype(np.float32); a = a[..., None] if a.ndim == 2 else a; m = ok[..., None]; s = (a * m).reshape(RES, f, RES, f, -1).sum((1, 3)); n = m.reshape(RES, f, RES, f, 1).sum((1, 3)); return s / np.maximum(n, 1), n[..., 0]
pos, n = giu(Z["pos"]); val = n > 0; P = (pos[val] - 5) * S; NW = giu(Z["nws"])[0][val] * 2 - 1; NW /= np.linalg.norm(NW, axis=1, keepdims=True) + 1e-6; C2 = giu(Z["cur"])[0][val] - [5, 5, 0]; C2 = C2.astype(np.float32); P0 = P.copy(); AO = np.clip(giu(Z["ao"])[0][val][:, 0], 0, 1); nor = giu(Z["nor"])[0]
W = np.stack([giu((np.abs(cl - k) < .5).astype(np.float32))[0][val][:, 0] for k in range(7)], 1); W /= W.sum(1, keepdims=True) + 1e-6; M = len(P)
fino, largo_c = (C2[:, k] / np.percentile(np.abs(C2[:, k]), 97) for k in (0, 1))      # sporgenze: 1 = spigolo netto, -1 = solco
rng = np.random.default_rng(7); G = rng.random((64, 64, 64), np.float32)
def rum(p, fq, s): return map_coordinates(G, (p * fq + s * 7.31).T % 64, order=1, mode="grid-wrap")
def fbm(p, fq, s, n=4): t = sum(rum(p, fq * 2 ** k, s + k) * .55 ** k for k in range(n)) / sum(.55 ** k for k in range(n)); return np.clip((t - .5) * (1.25 if n > 1 else 1) * 1.5 + .5, 0, 1)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda c: (lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))(np.asarray(c, np.float32) / 255); srgb = lambda c: 255 * np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
mix = lambda a, b, t: a * (1 - t[:, None]) + b * t[:, None]
class Strato:      # colore, ruvidezza, metallo di una classe; si copre con mani successive
    def __init__(s, c, r, m): s.c = np.tile(lin(c), (M, 1)); s.r = np.full(M, r, np.float32); s.m = np.full(M, m, np.float32); s.h = np.zeros(M, np.float32)      # h: rilievo in millimetri, finisce nelle normali
    def tono(s, x): s.c = s.c * x[:, None]; return s
    def rilievo(s, x): s.h = s.h + x; return s
    def mano(s, t, c, r=None, m=None):
        s.c = mix(s.c, lin(c), t)
        if r is not None: s.r = s.r * (1 - t) + r * t
        if m is not None: s.m = s.m * (1 - t) + m * t
        return s
P = P + np.round(C2[:, 2:3]) * np.array([[1.7, .9, .4]], np.float32) * (N == "scarpe_clown")      # ogni scarpa si consuma a modo suo
G1, G2, G3 = fbm(P, 9, 1), fbm(P, 40, 11), fbm(P, 210, 21, 3); G4 = rum(P, 850, 91) * .6 + rum(P, 1500, 97) * .4; cavo = sm(.12, .62, 1 - AO); solco = np.maximum(sm(.35, 1.3, -largo_c), .85 * sm(.35, 1.0, -fino)); spig = np.maximum(largo_c, .8 * fino); orlo = lambda a, b: sm(a + .3 * (b - a), b - .3 * (b - a), spig + .8 * (G2 - .5) + .5 * (G3 - .5) + .45 * (G4 - .5)); cola = fbm(P * [1, 1, .10], 55, 31); vert = sm(.75, .35, np.abs(NW[:, 2]))
RUG, RUGS = (92, 58, 36), (62, 42, 30)
ALB = cKDTree(P)
def graffi(quanti, lungo, largo):      # tratti veri posati sulla superficie, a gruppi quasi paralleli
    o = np.zeros(M, np.float32)
    for _ in range(quanti):
        k = rng.integers(M); nn = NW[k]; u = np.cross(nn, [0, 0, 1.] if abs(nn[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u) + 1e-9; w = np.cross(nn, u); a0 = rng.uniform(0, np.pi)
        for _ in range(rng.integers(1, 4)):
            a = a0 + rng.normal(0, .15); curvo = rng.normal(0, .35); d = u * np.cos(a) + w * np.sin(a); l = lungo * rng.uniform(.3, 1); c = P[k] + (u * rng.normal() + w * rng.normal()) * lungo * .15; i = np.array(ALB.query_ball_point(c, l / 2 + largo * 2))
            if not len(i): continue
            i = i[NW[i] @ nn > .5]; q = P[i] - c; t = q @ d; lato = np.cross(nn, d); q = q - ((t / l) ** 2 * l * curvo)[:, None] * lato; e = q - t[:, None] * d; e = e - (e @ nn)[:, None] * nn; la = largo * rng.uniform(.5, 1) * (1 - .85 * np.abs(2 * t / l) ** 2); o[i] = np.maximum(o[i], sm(.00035, -.00035, np.linalg.norm(e, axis=1) - la) * (np.abs(t) < l / 2) * sm(.25, .6, G4[i] * .6 + G3[i] * .5))
    return o
def legno(chiaro, scuro, asse, fq=1.):
    q = P.copy(); q[:, asse] *= .07; v = fbm(q, 260 * fq, 71, 3); vena = fbm(q, 900 * fq, 77, 3); s = Strato(chiaro, .68, 0); s.mano(sm(.42, .72, v) * .55, scuro); s.mano(sm(.52, .70, vena) * .75, scuro); s.rilievo(-.22 * sm(.5, .72, vena)); s.mano(cavo * .7 + solco * .4, (48, 34, 24)); return s.tono(.82 + .36 * G2)
def ferro(c, r=.5, rug=.6):
    s = Strato(c, r, 1).tono(.75 + .5 * G2); s.mano(sm(.50, .74, G2 * .6 + G1 * .4) * rug, RUG, .82, .15); s.mano(np.clip(cavo * .8 + solco * .6, 0, 1) * (.35 + .65 * G2) * min(1, rug * 1.5), RUGS, .88, .05); s.mano(sm(.56, .74, G3 * .55 + G4 * .45) * .35 * rug, (112, 66, 38), .85, .1); s.mano(orlo(.75, 1.5) * .7, (178, 172, 164), .36, 1); s.rilievo(.10 * (G3 - .5) + .06 * (G4 - .5)); return s.tono(.86 + .28 * G4)
s = {}
if N == "secchio":
    fiore = map_coordinates(G, (P * 75 + (G2[:, None] - .5) * .6).T % 64, order=0, mode="grid-wrap")      # cristalli dello zinco
    def zinco(b):
        z = Strato((b, b + 2, b + 3), .42, 1).tono(.78 + .34 * G1 + .16 * (fiore - .5) + .12 * (G3 - .5)); z.r += .18 * (G2 - .5) + .10 * (fiore - .5); z.mano(sm(.55, .8, fbm(P, 22, 5)) * .5, (172, 174, 172), .55, .9)
        z.mano(sm(.62, .85, cola) * vert * .35, (104, 96, 88), .7, .5); z.mano(np.clip(cavo * .8 + solco * .85, 0, 1) * (.65 + .35 * G2), (58, 47, 38), .8, .25); z.mano(sm(.70, .90, fbm(P, 30, 61)) * .5, (98, 78, 62), .85, .1); z.tono(.80 + .40 * G4); z.r += .16 * (G4 - .5); z.mano(sm(.60, .72, G3 * .6 + G4 * .4) * .4, (86, 78, 70), .7, .5); z.rilievo(.05 * (G4 - .5) + .05 * (fiore - .5)); z.mano(orlo(.9, 1.7) * .7, (206, 208, 208), .3, 1); z.mano(graffi(60, .035, .00035) * .45, (178, 178, 176), .34, 1); return z
    s = {0: zinco(122), 1: legno((116, 84, 56), (68, 47, 32), 0), 2: ferro((132, 130, 128), .42, .35), 3: zinco(114), 4: zinco(132)}
if N == "tanica":
    v = Strato((74, 106, 105), .55, 0).tono(.80 + .26 * G1 + .16 * G2); v.r += .16 * (G2 - .5); v.mano(sm(.55, .8, fbm(P, 7, 5)) * .35, (98, 128, 124)); alone = sm(.52, .72, fbm(P, 14, 8)); v.mano(alone * .28, (104, 90, 72), .75, 0)
    v.mano(sm(.62, .95, cola) * vert * .42, (96, 76, 58), .8, 0); v.mano(np.clip(cavo * .8 + solco * .95, 0, 1) * (.4 + .6 * G2), (76, 58, 44), .85, 0); u = orlo(.58, 1.02); v.mano(orlo(.32, .85) * .75, (92, 72, 56), .8, .1); sp = sm(.42, .78, spig + .35 * (G3 - .5) + .3 * (G4 - .5)); u = np.maximum(u, sp); v.mano(u * .92, (158, 153, 146), .42, .95); v.rilievo(-.28 * u + .05 * (G4 - .5)); v.mano(u * sm(.5, .66, G3 * .5 + G4 * .5) * .6, (112, 72, 46), .8, .2); v.mano(graffi(90, .07, .0005) * .75, (140, 142, 136), .5, .6); sc = sm(.86, .91, fbm(P, 42, 15) + .25 * (G3 - .5)); v.mano(sc * .9, (112, 84, 64), .7, .4); v.rilievo(-.25 * sc); v.tono(.88 + .24 * G4)
    piega = rum(P * [1, 1, 1], 900, 3); t = Strato((126, 127, 128), .46, .25).tono(.86 + .2 * G2 + .12 * piega); t.mano(sm(.3, .9, largo_c) * .5, (182, 183, 185), .38, .3); t.mano(np.clip(cavo + solco * .7, 0, 1) * .55, (86, 80, 74), .7, 0); t.mano(sm(.6, .8, G1 * .5 + G2 * .5) * .4, (108, 98, 88), .7, 0)
    s = {0: v, 1: ferro((104, 102, 98), .46, .7), 2: t, 3: Strato((34, 30, 28), .9, .2)}
if N == "cisterna":
    v = Strato((196, 189, 170), .55, 0).tono(.86 + .16 * G1 + .10 * G2); v.r += .14 * (G2 - .5); v.mano(sm(.45, .75, fbm(P, 5, 5)) * .4, (172, 156, 130)); v.mano(sm(.52, .80, cola) * vert * .60, (148, 92, 54), .75, 0); alone = np.clip(cavo * 1.3 + solco, 0, 1); v.mano(sm(.05, .6, alone) * (.35 + .4 * G2), (150, 100, 62), .8, 0); v.mano(alone * (.45 + .55 * G2), (92, 62, 42), .85, 0)
    ch = fbm(P, 7, 15, 5) + .05 * (G4 - .5) + .10 * (fbm(P, 60, 18) - .5); a = sm(.700, .713, ch); bordo = sm(.655, .70, ch); v.mano(bordo * .6, (150, 112, 78), .8, 0); v.mano(a, (126, 125, 123), .5, .9); v.mano(a * sm(.5, .75, G2) * .7, (110, 74, 50), .85, .1); v.mano(a * sm(.722, .708, ch) * .8, (92, 62, 44), .85, 0); pic = sm(.835, .855, fbm(P, 45, 28)); v.mano(pic * .8, (120, 84, 60), .7, .3); v.rilievo(-.45 * a - .4 * pic + .06 * (G4 - .5)); v.mano(sm(.60, .70, G3 * .55 + G4 * .45) * .35, (150, 122, 92), .75, 0); v.tono(.90 + .20 * G4); v.mano(orlo(.62, 1.05) * .85, (128, 114, 102), .55, .7); v.mano(graffi(70, .14, .0008) * .6, (112, 92, 74), .7, .1)
    o = Strato((126, 98, 60), .47, 1).tono(.75 + .4 * G2); o.mano(sm(.45, .75, G1 * .4 + G2 * .6) * .55, (92, 68, 40), .55, .9); o.mano(np.clip(cavo * .8 + solco * .6, 0, 1), (64, 52, 34), .75, .4); o.mano(sm(.70, .82, fbm(P, 60, 33)) * .5, (92, 118, 96), .8, .1); o.mano(orlo(.6, 1.3) * .75, (166, 134, 84), .36, 1)
    s = {0: v, 1: ferro((132, 122, 113), .48, .6), 2: o, 3: legno((134, 98, 64), (84, 58, 38), 0, .6), 4: Strato((74, 62, 52), .85, .1).tono(.6 + .8 * G2)}
if N == "scarpe_clown":
    LP = P / S; z = LP[:, 2]; punto = sm(.55, 1.3, fino) * sm(-.6, .2, largo_c)      # cuciture e coste, in rilievo sulla scala fine
    def pelle(c, usura, cu, forza): p = Strato(c, .46, 0).tono(.72 + .4 * G2 + .2 * G1); p.r += .2 * (G2 - .5); grana = np.abs(rum(P, 700, 61) - .5) + .6 * np.abs(rum(P, 1100, 63) - .5); p.rilievo(.16 * sm(0, .3, grana)); p.tono(.78 + .5 * sm(0, .45, grana)); p.mano(sm(.52, .74, .55 * G2 + .45 * G1 + .10 * largo_c + .16 * (G3 - .5)) * usura, cu, .74, 0); p.mano(orlo(.55, 1.4) * forza, cu, .7, 0); p.mano(np.clip(cavo * .7 + solco * .5, 0, 1) * .7, (30, 26, 24), .8, 0); return p
    nera = pelle((41, 37, 35), .5, (98, 76, 56), .6); nera.mano(punto * .55, (124, 98, 70), .8, 0)
    rossa = pelle((116, 20, 23), .10, (116, 60, 48), .35); sc = fbm(P, 24, 44, 5); rossa.mano(sm(.56, .66, sc) * .5, (96, 48, 42), .75, 0); rossa.mano(graffi(50, .05, .0005) * .8, (96, 72, 58), .7, 0); abr = sm(.64, .72, sc + .34 * (G3 - .5) + .34 * (G4 - .5)); rossa.rilievo(-.2 * abr); rossa.mano(abr * .9, (112, 95, 76), .85, 0); rossa.mano(sm(.66, .80, fbm(P, 90, 47)) * .45, (104, 84, 68), .8, 0); rossa.mano(sm(.45, .8, fbm(P, 16, 9)) * .4, (78, 18, 21)); rossa.r -= .05
    q = LP.copy(); q[:, :2] *= .12; strati = fbm(q, 150, 71, 3); suola = Strato((90, 69, 51), .8, 0).tono(.72 + .5 * G2); suola.rilievo(.35 * strati); suola.mano(sm(.48, .62, strati) * .75, (56, 43, 34)); suola.mano(np.clip(cavo * .9 + solco * .6, 0, 1) * .8, (42, 33, 27), .9, 0); suola.mano(orlo(.5, 1.3) * .5, (124, 99, 73), .8, 0); suola.mano(sm(.5, .7, G1) * .3, (58, 50, 44))
    k = 2 * np.pi / .0034; tre = .5 + .5 * np.sin(k * (P[:, 0] + P[:, 2])) * np.sin(k * (P[:, 1] - P[:, 2] + .5 * P[:, 0])); lacci = Strato((138, 120, 95), .88, 0).tono(.62 + .5 * tre + .16 * G2); lacci.rilievo(.35 * tre); lacci.mano(np.clip(cavo + solco * .5, 0, 1) * .55, (82, 66, 50))
    dentro = pelle((44, 40, 38), .3, (92, 70, 52), .4); dentro.mano(sm(.40, .37, z), (112, 74, 44), .92, 0); dentro.tono(.85 + .3 * G2)
    tal = pelle((50, 34, 34), .4, (104, 74, 56), .55); tal.mano(sm(.16, .50, fbm(P, 15, 52)) * sm(.26, .13, z) * .7, (96, 26, 28), .5, 0); tal.mano(punto * .5, (124, 98, 70), .8, 0); s = {0: nera, 1: rossa, 2: suola, 3: lacci, 4: dentro, 5: tal, 6: ferro((128, 108, 80), .42, .3)}
C = sum(s[k].c * W[:, k:k + 1] for k in s); R = sum(s[k].r * W[:, k] for k in s); Me = sum(s[k].m * W[:, k] for k in s); H = sum(s[k].h * W[:, k] for k in s); resto = 1 - sum(W[:, k] for k in s); C += resto[:, None] * lin((90, 90, 90)); R += resto * .6
ix = distance_transform_edt(~val, return_indices=True)[1]
def salva(v, nome): a = np.zeros((RES, RES, 3), np.float32); a[val] = v; Image.fromarray(np.clip(a[ix[0], ix[1]] + .5, 0, 255).astype(np.uint8)).save(D + f"T_{NOME}_{nome}.png")
bc = srgb(C); salva(np.clip(bc, 30, 243), "BC"); salva(np.stack([.25 + .75 * AO, np.clip(R, .12, .97), np.clip(Me, 0, 1)], 1) * 255, "ORM"); hh = np.zeros((RES, RES), np.float32); hh[val] = H; hh = hh[ix[0], ix[1]]; passo = {"secchio": .476, "tanica": .566, "cisterna": 1.319, "scarpe_clown": .732}[N] * 2048 / RES      # millimetri per texel, da passo_mm.py
gy, gx = np.gradient(hh); v = nor[val] * 2 - 1; v[:, 0] -= gx[val] / passo; v[:, 1] += gy[val] / passo      # la riga cresce verso il basso, la V verso l'alto
v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-6; v = v * .5 + .5; salva(v * 255, "N_GL"); v[:, 1] = 1 - v[:, 1]; salva(v * 255, "N")
print("DIP", N, RES, "texel", f"{M / RES ** 2:.0%}", "classi", (W > .5).mean(0).round(3).tolist(), "fuori 30-243", f"{((bc < 30) | (bc > 243)).any(1).mean():.1%}", "texel/cm", round((M / 1e4) ** .5, 1))
