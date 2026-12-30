"""Tutto il resto dell'interfaccia nello stile A: contatore, da spendere, premio, rametto, avvisi, inviti, aiuti, svenimento.  python resto.py"""
import costruisci as K, cv2, numpy as np
from costruisci import *
PREMIO = STILE["colori"]["premio"]
def larga(t, px): return F(px).getlength(t)
from PIL import ImageFont
def F(px): return ImageFont.truetype(str(GIOCO.parent / "_libreria/font/Roboto-BoldCondensed.ttf"), px)
def contatore(dx, y, n="999.873", spendi="162"):     # i rulli della macchinetta dentro una cornice arancio: arancio e' la pena
    n = n.replace(".", "").rjust(7, "0"); w = 7 * 32 + 2 * 8 + 28; x = dx - w; s = P("arancio", x, y, w, 72, 12, 0, .4) + R(x + 11, y + 11, w - 22, 50, "#1b1614", 6, "box-shadow:inset 0 3px 6px #000"); X = x + 14
    for i, c in enumerate(n): s += R(X, y + 13, 30, 46, "linear-gradient(#a99f8a,#f3ead6 28%,#f3ead6 70%,#978c77)", 3) + T(X + 15, y + 18, c, 38, INCH, "c"); X += 32 + (8 if i in (0, 3) else 0)
    s += P("crema", dx - 176, y + 78, 176, 32, 5, 0, .05) + T(dx - 88, y + 83, "ALLA LIBERTÀ", 23, INCH, "c")
    if spendi: s += P("crema", dx - 236, y + 118, 236, 42, 6, 0, .08) + T(dx - 224, y + 128, "DA SPENDERE", 23, INCH) + T(dx - 38, y + 123, spendi, 31, INCH, "r") + spina(dx - 34, y + 124, 30)
    return s
def premio(dx, y, k=3, piene=2):
    w = 264; s = P("petrolio", dx - w, y, w, 68, 10, 0, .4) + T(dx - w + 16, y + 17, f"PREMIO ×{k}", 34, PREMIO)
    for i in range(3): s += R(dx - 76 + i * 22, y + 25, 17, 17, PREMIO if i < piene else "#152c2b", 9, f"border:3px solid #0f2322;" + (f"box-shadow:0 0 10px {PREMIO};" if i < piene else ""))
    return s
def nella_mano(dx, y, n=2): return P("crema", dx - 292, y, 292, 46, 8, 0, .08) + T(dx - 278, y + 11, f"SPINE NELLA MANO {n}", 25, ROSSO) + TASTO(dx - 42, y + 8, "Q", 28)
def dove(x, y, t, rest, tot):
    w = int(larga(t, 26) + larga(f"restano {rest}", 26) + 74); return P("crema", x, y, w, 62, 8, 0, .1) + T(x + 18, y + 9, t, 26, INCH) + T(x + w - 18, y + 9, f"restano {rest}", 26, ROSSO, "r") + SEG(x + 18, y + 40, w - 36, 13, 1 - rest / tot, 16, "#79c2ac")
def aiuti(x, y, voci):
    s = ""
    for i, (tt, t) in enumerate(voci):
        X = x
        for c in tt: s += TASTO(X, y + i * 38, c, 28); X += max(28, larga(c, 20) + 12.4) + 7
        s += T(X + 5, y + i * 38 + 3, t, 24)
    return s
def avviso(cx, y, t):
    w = int(larga(t, 32) + 92); return P("crema", cx - w // 2, y, w, 64, 9, 2, .15) + T(cx, y + 16, t, 32, INCH, "c")
def invito(cx, y, tasto, t):
    k = max(34, larga(tasto, 24) + 15); w = int(k + larga(t, 28) + 44); x = cx - w // 2; return P("petrolio", x, y, w, 54, 9, 0, .25) + TASTO(x + 13, y + 10, tasto, 34) + T(x + k + 27, y + 13, t, 28)
def volante(cx, y, t, px, col): return T(cx, y, t, px, col, "c", "-webkit-text-stroke:7px #1c1512;paint-order:stroke fill;")
def a_terra(x, y, n): t = f"A TERRA {n}"; w = int(larga(t, 23) + 26); return P("crema", x, y, w, 34, 6, 0, .05) + T(x + 13, y + 6, t, 23, INCH)
def basso(k=.85, uso=True, **a):
    acq = A_acqua(0, 0, **a) if a else A_acqua(0, 0, .62)
    if a.get("spine") == "1.200": acq = acq.replace(f"color:{CREMA};\">1.200", f"color:{SETE};\">1.200") + SEG(214, 52, 134, 16, 1, 10, SETE)
    bar = P("petrolio", 0, 0, 680, 168, 14, 0, .5) + "".join(A_posto(14 + i * 131, 0, i, *b, uso=(i == uso_i)) for uso_i in [1 if uso else 4] for i, b in enumerate(BARRA))
    return (f'<div style="left:96px;top:{1026-174}px;width:372px;height:174px;transform:scale({k});transform-origin:0 100%">{acq}</div><div style="left:620px;top:{1026-168}px;width:680px;height:168px;transform:scale({k});transform-origin:50% 100%">{bar}</div>').replace("font-size:20px", "font-size:24px")
def gioco():
    return fondo("cactus") + contatore(1824, 54) + premio(1824, 226) + dove(96, 54, "TRONCO, LATO 1 DI 3", 44, 60) + aiuti(96, 134, [(["A", "D"], "cambia lato"), (["1-5"], "attrezzi"), (["Q"], "la tua mano"), (["I"], "inventario")]) + basso() + a_terra(96, 838, 8) + volante(700, 250, "PERFETTA +3", 46, VERDE)
def avvisi():
    prima = K.BARRA[4]; K.BARRA[4] = ("rastrello", 1, 1.); s = fondo("sabbia") + contatore(1824, 54) + nella_mano(1824, 226) + avviso(960, 150, "Si è rotto il rastrello! Questo è l'ultimo") + aiuti(96, 54, [(["WASD"], "cammina"), (["Clic"], "raccogli"), (["F"], "bevi dalla riserva"), (["I"], "inventario")]) + invito(960, 588, "Clic", "tieni premuto per raccogliere") + basso(uso=False, lv=.2, sete=True, nome="SETE") + a_terra(96, 838, 250) + volante(960, 430, "+250", 60, VERDE); K.BARRA[4] = prima; return s
def fisso(): return fondo("cactus") + contatore(1824, 54) + dove(96, 54, "TRONCO, LATO 1 DI 3", 44, 60) + basso()
def svenuto():
    return R(0, 0, 1920, 1080, "#040404") + P("crema", 560, 420, 800, 210, 12, 4, .25) + T(960, 452, "SEI SVENUTO", 74, INCH, "c") + T(960, 548, "Hai perso le 37 spine che avevi addosso", 34, ROSSO, "c")
K.SCENE.update({"A_fisso": (fisso, 1080), "A_gioco": (gioco, 1080), "A_avvisi": (avvisi, 1080), "A_svenuto": (svenuto, 1080)})
if __name__ == "__main__":
    print(*[K.scatta(n) for n in ("A_gioco", "A_avvisi", "A_svenuto", "A_fisso")])
    for n, f in (("A_fisso", "cactus"), ("A_gioco", "cactus"), ("A_avvisi", "sabbia")):
        a = cv2.imread(str(QUI / f"sfondi/{f}.png")).astype(int); b = cv2.imdecode(np.fromfile(str(FUORI / f"interfaccia_{n}_it01.png"), np.uint8), 1).astype(int)
        m = cv2.morphologyEx((np.abs(a - b).max(2) > 12).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); print(n, "copre %.1f%%" % (m.mean() * 100))
