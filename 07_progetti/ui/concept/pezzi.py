"""Pezzi dell'interfaccia disegnati a misura: smalto petrolio, targhetta crema, acciaio, nero del venditore, vano, stoffa.
lastra(tipo, w, h, r) scrive un PNG in pezzi/ e ne ridà il nome."""
import cv2, numpy as np, hashlib, json
from pathlib import Path
QUI = Path(__file__).resolve().parent; FUORI = QUI / "pezzi"
TIPI = {  # colore, cosa si vede sotto le scheggiature, spessore del bordo, quanta usura
    "petrolio": ((40, 80, 77), (62, 44, 36), 5, .55), "petrolio_scuro": ((27, 58, 57), (66, 46, 36), 4, .4),
    "crema": ((226, 214, 190), (150, 120, 92), 3, .28), "arancio": ((204, 96, 40), (92, 62, 46), 5, .5), "acciaio": ((126, 124, 120), (92, 62, 44), 5, .5),
    "nero": ((20, 20, 22), (70, 66, 62), 5, .4), "nero_vano": ((9, 9, 10), (30, 30, 32), 4, .1),
    "vano": ((20, 44, 44), (20, 34, 33), 4, .1), "scuro": ((34, 28, 25), (90, 74, 62), 3, .2), "cartone": ((176, 142, 100), (130, 98, 66), 2, .1)}
STILE = json.loads((QUI.parent / "stile_scaffale.json").read_text(encoding="utf-8"))
for k, v in STILE["materiali"].items(): TIPI[k] = (tuple(v),) + TIPI[k][1:]
def rumore(h, w, passo, seme, ottave=3):
    g = np.random.default_rng(seme); s = np.zeros((h, w), np.float32); a = 1.; t = 0
    for _ in range(ottave):
        n = g.random((int(h / passo) + 3, int(w / passo) + 3)).astype(np.float32); s += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5; passo = max(1.2, passo / 2.1)
    return s / t
def lastra(tipo, w, h, r=10, viti=0, usura=None, seme=None):
    w, h = int(w), int(h); chiave = f"{tipo}_{w}x{h}_{r}_{viti}_{usura}_{seme}"; f = FUORI / f"{tipo}_{w}x{h}_{hashlib.md5(chiave.encode()).hexdigest()[:5]}.png"
    if f.exists(): return f.name
    col, sotto, bordo, us = TIPI[tipo]; us = us if usura is None else usura; s = int(hashlib.md5((chiave).encode()).hexdigest()[:6], 16)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); qx = np.abs(x - (w - 1) / 2) - (w / 2 - r); qy = np.abs(y - (h - 1) / 2) - (h / 2 - r)
    d = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r) + (rumore(h, w, 30, s + 9) - .5) * 2.2     # bordo mai dritto
    c = np.ones((h, w, 3), np.float32) * np.array(col, np.float32)
    c *= (1 + (rumore(h, w, max(40, w / 4), s) - .5) * .34)[..., None]; c *= (1 + (rumore(h, w, 3, s + 1, 2) - .5) * .10)[..., None]
    if tipo == "acciaio": c *= (1 + (cv2.resize(np.random.default_rng(s).random((h, 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR) - .5) * .16)[..., None]
    sporco = np.exp(-np.maximum(d, 0) / 16) * .30 + np.clip(rumore(h, w, 46, s + 2) - .58, 0, 1) * .9; c = c * (1 - sporco[..., None] * .55) + np.array((70, 50, 34)) * sporco[..., None] * .20
    # scheggiature: soprattutto lungo i bordi
    n = rumore(h, w, 11, s + 3) + .42 * np.exp(-np.maximum(d, 0) / 7) + .10 * np.exp(-np.maximum(d, 0) / 40); soglia = 1.02 - .20 * us; m = np.clip((n - soglia) * 22, 0, 1) * (us > 0); orlo = np.clip((n - soglia + .035) * 22, 0, 1) * (1 - m) * (us > 0)
    c = c * (1 + orlo[..., None] * .22); ruggine = np.array(sotto, np.float32) * (1 + (rumore(h, w, 4, s + 4) - .5) * .7)[..., None]; c = c * (1 - m[..., None]) + ruggine * m[..., None]
    g = np.random.default_rng(s + 5)
    for _ in range(int(w * h / 26000 * us * 2) + 0):     # graffi
        a0 = g.uniform(-.5, .5); L = g.uniform(14, 60); p = (int(g.uniform(0, w)), int(g.uniform(0, h))); q = (int(p[0] + L * np.cos(a0)), int(p[1] + L * np.sin(a0))); v = np.zeros((h, w), np.float32); cv2.line(v, p, q, 1., 1, cv2.LINE_AA); c = c * (1 + v[..., None] * .35)
    # rilievo: luce dall'alto a sinistra; i vani sono incassati
    alto = np.clip(d / bordo, 0, 1); alto = alto * alto * (3 - 2 * alto) * bordo; gy, gx = np.gradient(cv2.GaussianBlur(alto - m * .8, (0, 0), .8)); luce = -(gx * .45 + gy * .85)
    inc = tipo in ("vano", "nero_vano"); luce = luce if inc else -luce; c = c * (1 + np.clip(luce, -1, 1) * .55)[..., None] + np.clip(luce, 0, 1)[..., None] * 26
    if inc: c *= (1 - .55 * np.exp(-y / 14) - .25 * np.exp(-x / 9))[..., None]
    else: c *= (1.07 - .16 * y / h)[..., None]
    al = np.clip(d + .5, 0, 1) * 255
    def vite(cx, cy, R=5.2):
        nonlocal c
        q = np.hypot(x - cx, y - cy); k = np.clip(R - q + .5, 0, 1)[..., None]; om = np.clip(R + 2.5 - q, 0, 1)[..., None] * .5; c = c * (1 - om); a0 = g.uniform(0, 3.1); t = np.abs((x - cx) * np.sin(a0) - (y - cy) * np.cos(a0)); b = 128 + 60 * np.clip(-((x - cx) * .5 + (y - cy) * .8) / R, -1, 1) - 70 * (t < 1.1); c = c * (1 - k) + (b[..., None] * np.array((1., .95, .88))) * k
    e = min(13, h * .24)
    if viti >= 2: vite(e, h / 2 if viti == 2 else e); vite(w - 1 - e, h / 2 if viti == 2 else e)
    if viti >= 4: vite(e, h - 1 - e); vite(w - 1 - e, h - 1 - e)
    cv2.imencode(".png", np.dstack([np.clip(c[..., ::-1], 0, 255), al]).astype(np.uint8))[1].tofile(str(f)); return f.name
def stoffa(w, h):
    """Il lembo del mantello aperto: nero, con le pieghe, bordo strappato in basso"""
    f = FUORI / f"stoffa_{w}x{h}.png"; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = x / w
    on = rumore(h, w, 160, 5, 2) - .5; pieghe = .5 + .5 * np.sin((u * 7.5 + on * .7 + y / h * .25) * 2 * np.pi); fini = rumore(h, w, 2.2, 3, 1); trama = .5 + .5 * np.sin(x * 1.6) * np.sin(y * 1.6)
    c = 12 + 13 * pieghe ** 3 + 5 * fini + 4 * trama; c = c[..., None] * np.array((1., 1., 1.06))
    sx = 34 + 26 * np.sin(y / 150) + 16 * (rumore(h, w, 60, 8) - .5); dx = w - 26 - 14 * np.sin(y / 190 + 1); su = 18 + 16 * np.sin(u * 5) + 10 * (rumore(h, w, 80, 2) - .5); giu = h - 40 - 34 * np.abs(np.sin(u * 11 + 1)) - 26 * (rumore(h, w, 16, 12))
    d = np.minimum(np.minimum(x - sx, dx - x), np.minimum(y - su, giu - y)); c *= (.55 + .45 * np.clip(d / 26, 0, 1))[..., None]; c += (np.exp(-((d - 5) / 2.2) ** 2) * 26)[..., None]
    cuci = (np.abs(d - 20) < 1.1) & (((x + y) % 15) < 9); c[cuci] = (92, 90, 86)
    cv2.imencode(".png", np.dstack([np.clip(c[..., ::-1], 0, 255), np.clip(d + .5, 0, 1) * 255]).astype(np.uint8))[1].tofile(str(f)); return f.name
