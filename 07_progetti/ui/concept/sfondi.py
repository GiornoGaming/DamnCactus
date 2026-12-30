"""Foto vere del gioco senza l'interfaccia di oggi: servono da fondo alle bozze.
python sfondi.py            (legge 08_test/screenshot, scrive sfondi/)"""
import cv2, numpy as np
from pathlib import Path
QUI = Path(__file__).resolve().parent; FOTO = QUI.parents[2] / "08_test/screenshot"; FUORI = QUI / "sfondi"
# foto: rettangoli da ripulire (x0, y0, x1, y1 su 1600 x 900); "t" = solo le scritte chiare, "p" = tutto
CHI = {
 "cactus": ("pinzette_in_gioco.png", [("t", 20, 25, 410, 62), ("t", 1290, 15, 1590, 225), ("t", 690, 160, 920, 200), ("p", 30, 740, 110, 875), ("p", 128, 760, 360, 846), ("b", 0, 0, 0, 0), ("p", 598, 748, 690, 850), ("t", 260, 852, 1400, 884)]),
 "sabbia": ("raccolta/rastrello_05.png", [("t", 1290, 15, 1590, 235), ("t", 540, 155, 1070, 205), ("t", 700, 300, 860, 350), ("p", 30, 740, 110, 875), ("p", 128, 750, 360, 846), ("b", 0, 0, 0, 0), ("p", 598, 750, 690, 850), ("t", 260, 852, 1400, 884)]),
 "venditore": ("raccolta/05_bottega.png", [("p", 180, 35, 700, 72), ("t", 1290, 15, 1590, 130), ("p", 25, 740, 125, 885), ("p", 132, 710, 356, 846), ("t", 560, 852, 1100, 884), ("p", 766, 684, 797, 716)]),
}
for n, (f, zone) in CHI.items():
    a = cv2.imdecode(np.fromfile(str(FOTO / f), np.uint8), 1); m = np.zeros(a.shape[:2], np.uint8)
    for t, x0, y0, x1, y1 in zone:
        if t == "b":    # i posti vuoti della barra sono un velo scuro al 34%: si toglie il velo e restano da ritoccare solo i bordi e il numero
            for i in range(5):
                x = 609 + i * 78; s = a[774:844, x:x + 70].astype(np.float32); a[774:844, x:x + 70] = np.clip((s - 2) / .66, 0, 255).astype(np.uint8)
                cv2.rectangle(m, (x - 1, 773), (x + 70, 844), 255, 3); m[776:796, x + 3:x + 20] = 255
            continue
        if t == "p": m[y0:y1, x0:x1] = 255; continue
        z = a[y0:y1, x0:x1].astype(np.float32); fondo = cv2.medianBlur(a[y0:y1, x0:x1], 31).astype(np.float32)
        d = (np.abs(z - fondo).max(2) > 14).astype(np.uint8) * 255; m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], cv2.dilate(d, np.ones((7, 7), np.uint8)))
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    # la grana che il ritocco si mangia
    g = np.random.default_rng(1).normal(0, 2.2, a.shape[:2])[..., None] * (m[..., None] > 0); a = np.clip(a + g, 0, 255).astype(np.uint8)
    a = cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_CUBIC); cv2.imencode(".png", a)[1].tofile(str(FUORI / f"{n}.png"))
    if n == "venditore":    # senza la schermata di oggi: al suo posto il deserto che sta a sinistra di lui
        b = a.copy(); pezzo = cv2.GaussianBlur(cv2.resize(a[:, 5:316][:, ::-1], (882, 1080), interpolation=cv2.INTER_CUBIC), (0, 0), 2).astype(np.float32); u = np.arange(882)[None, :, None]
        salto = cv2.GaussianBlur((a[:, 1038:1048].astype(np.float32).mean(1, keepdims=True) - pezzo[:, :10].mean(1, keepdims=True)), (1, 0), sigmaX=.1, sigmaY=3); pezzo += salto * np.exp(-u / 260)     # il cielo si raccorda
        k = np.clip(u / 10, 0, 1); b[:, 1038:] = np.clip(a[:, 1038:] * (1 - k) + pezzo * k, 0, 255).astype(np.uint8); cv2.imencode(".png", b)[1].tofile(str(FUORI / "venditore_libero.png"))
