"""La macchinetta aperta, direzione A: cartellino con due righe sull'oggetto scelto, sopra la barra.  python macchinetta.py
La vetrina riempie l'altezza dello schermo: per non coprire l'ultimo ripiano l'inquadratura si sposta di SPOSTA px, e cartellino e barra stanno nella colonna libera."""
import cv2, numpy as np, json, sys
import costruisci as K
from costruisci import *
from PIL import ImageFont
SPOSTA = 340; FOTO = GIOCO / "07_progetti/blender/macchinetta/controlli_texture/vetrina_menu.png"
TX = json.loads((GIOCO / "00_design/testi_oggetti.json").read_text(encoding="utf-8"))["testi"]
def sfondo():
    leggi = lambda f: cv2.imdecode(np.fromfile(str(f), np.uint8), 1).astype(np.float32)
    v, d = leggi(FOTO), leggi(QUI / "sfondi/venditore_libero.png"); b = np.zeros_like(v); x0 = 355
    fuori = lambda col, larg, sf: np.clip((np.linalg.norm(v - np.array(col, np.float32), axis=2) - larg) / sf, 0, 1)
    m = np.minimum(fuori(v[300, 60], 26, 22), fuori(v[900, 60], 16, 16)); m[:, :1545] = 1; m[:, :x0] = 0; m = cv2.GaussianBlur(m, (0, 0), .7)[..., None]
    b[:, :] = np.concatenate([d[:, 1060:1920], d[:, 1060:1920][:, ::-1], d[:, 1060:1260]], 1); t = v.copy()
    a = np.zeros_like(m); a[:, SPOSTA:] = m[:, :-SPOSTA]; p = np.zeros_like(v); p[:, SPOSTA:] = t[:, :-SPOSTA]
    o = np.clip(1 - .35 * np.exp(-np.abs(np.arange(1920) - (x0 + SPOSTA)) / 26), 0, 1)[None, :, None]; r = b * o * (1 - a) + p * a
    cv2.imencode(".png", np.clip(r, 0, 255).astype(np.uint8))[1].tofile(str(QUI / "sfondi/macchinetta.png"))
    q = r.copy().astype(np.uint8); z = np.zeros(q.shape[:2], np.uint8); X = SPOSTA; reg = q[160:262, 1290 + X:1465 + X]; med = cv2.medianBlur(reg, 41); z[160:262, 1290 + X:1465 + X] = cv2.dilate(((np.abs(reg.astype(int) - med).max(2) > 16) * 255).astype(np.uint8), np.ones((9, 9), np.uint8))
    q = cv2.inpaint(q, z, 7, cv2.INPAINT_TELEA); cv2.imencode(".png", q)[1].tofile(str(QUI / "sfondi/macchinetta_vuota.png"))     # targa senza nome, per gli altri oggetti
def cartello(x, y, o, stato, w=578):
    h = 208; a, b = TX[o]; s = P("crema", x, y, w, h, 10, 4, .15, seme=3) + T(x + 34, y + 22, o.upper(), 38, INCH) + T(x + 34, y + 72, a, 28, INCH) + T(x + 34, y + 106, b, 28, INCH) + R(x + 34, y + 148, w - 68, 2, "#33241d55")
    return s + {"compra": TASTO(x + 34, y + 160, "E", 30) + T(x + 76, y + 163, "compra", 26, "#3f6b2c"), "chiuso": LUCC(x + 34, y + 156, 28) + T(x + 76, y + 163, "Col lucchetto: si sblocca più avanti", 26, ROSSO), "poco": spina(x + 34, y + 160, 30) + T(x + 76, y + 163, "Te ne mancano 38", 26, ROSSO)}[stato]
def barra(): return f'<div style="left:96px;top:{1026-168}px;width:680px;height:168px;transform:scale(.85);transform-origin:0 100%">{P("petrolio", 0, 0, 680, 168, 14, 0, .5)}{"".join(A_posto(14 + i * 131, 0, i, *(b if i != 2 else (None, 0, 0))) for i, b in enumerate(BARRA))}</div>'
def scena(o, stato, box, nome=None, prezzo=None):
    x, y, w, h = box; x += SPOSTA; s = f'<img src="../sfondi/macchinetta{"_vuota" if nome else ""}.png" style="left:0;top:0">' + R(x, y, w, h, "radial-gradient(#ffe9b03d,#ffe9b000 72%)", 10, f"border:4px solid {CREMA};box-shadow:0 0 14px #ffe9b088")
    if nome: s += T(1377 + SPOSTA, 166, nome, 40, "#2b2624", "c", ch=False) + T(1377 + SPOSTA, 220, prezzo, 34, "#2b2624", "c", ch=False)
    return s + cartello(96, 657, o, stato) + barra() + T(96, 54, "Clic o WASD scegli", 24) + T(96, 86, "Tasto destro esci", 24)
K.SCENE["A_macchinetta_compra"] = (lambda: scena("pinzette", "compra", (500, 284, 226, 172)), 1080)
K.SCENE["A_macchinetta_lucchetto"] = (lambda: scena("pettine", "chiuso", (730, 284, 216, 172), "PETTINE", "800"), 1080)
def testi():
    s = R(0, 0, 1920, 1560, "#17302f"); st = {"cannuccia": "compra", "borraccia": "compra", "sacchetto": "compra", "pinzette": "compra", "coltellino": "compra", "setaccio": "poco", "rastrello": "poco"}
    for i, o in enumerate(TX): s += cartello(48 + i % 3 * 612, 40 + i // 3 * 248, o, st.get(o, "chiuso"))
    return s
K.SCENE["A_testi"] = (testi, 1540)
if __name__ == "__main__":
    f = ImageFont.truetype(str(GIOCO.parent / "_libreria/font/Roboto-BoldCondensed.ttf"), 28)
    for o, r in TX.items():
        for t in r:
            if len(t) > 40 or f.getlength(t) > 510: print("LUNGA", o, len(t), round(f.getlength(t)), t)
    print("righe", sum(len(r) for r in TX.values()), "oggetti", len(TX), "la più larga", round(max(f.getlength(t) for r in TX.values() for t in r)), "px su 510")
    sfondo(); print(*[K.scatta(n) for n in ("A_macchinetta_compra", "A_macchinetta_lucchetto", "A_testi")])
