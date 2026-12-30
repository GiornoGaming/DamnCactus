"""Tavola dei pezzi della direzione A: ogni pezzo con i suoi stati.  python tavola.py"""
import costruisci as K
from costruisci import *
H = 2130
def titolo(y, s, nota=""): return R(60, y + 44, 1800, 2, "#efe3ca44") + T(60, y, s, 34) + T(1860, y + 9, nota, 22, "#b9cfca", "r", ch=False)
def sotto(x, y, s, w=150): return L(x, y, w, s, 21, "#dfe9e6", "text-align:center")
def tavola():
    s = R(0, 0, 1920, H, "linear-gradient(#17302f,#122524)") + T(60, 36, "Lo scaffale: i pezzi e i loro stati", 54)
    y = 124; s += titolo(y, "Un posto della barra", "126 x 106 px, targhetta 122 x 38")
    casi = [("pinzette", 3, .72, {}, "normale"), ("pinzette", 3, .72, {"uso": 1}, "in mano"), ("pettine", 2, .45, {}, "metà durata"), ("coltellino", 1, .16, {}, "sta per rompersi: acceso"), ("coltellino", 1, .16, {"lampo": 1}, "e spento, lampeggia"), ("coltellino", 0, 0, {}, "finito: tiene il posto"), (None, 0, 0, {}, "vuoto"), (None, 0, 0, {"vuoto": 1}, "vuoto, mentre sposti"), (None, 0, 0, {"vuoto": 1, "sopra": 1}, "ci stai sopra"), ("sega", 1, .8, {"sopra": 1}, "occupato: si scambiano")]
    for i, (n, q, d, k, t) in enumerate(casi): X = 60 + i * 183; s += R(X - 8, y + 66, 142, 170, "#28504d", 10) + A_posto(X, y + 64, i % 5, n, q, d, **k) + sotto(X - 16, y + 246, t, 160)
    y = 452; s += titolo(y, "Un posto dell'inventario", "alto 152 px, targhetta alta 54")
    casi = [("nastro", 2, 1., "ce l'hai", {}), ("nastro", 2, 1., "ci passi sopra", {"p": 1}), ("pinzette", 3, .72, "è nella barra, posto 2", {"b": 2}), ("nastro", 2, 1., "lo stai spostando", {"m": 1, "p": 1}), ("coltellino", 0, 0, "finito: si ricompra", {}), ("rasoio", None, 0, "mai comprato", {})]
    for i, (n, q, d, t, k) in enumerate(casi):
        X = 60 + i * 305; w = 270; Y = y + 66; s += P("vano", X, Y, w, 152, 8) + I(X + w / 2 - 69, Y + 7, 138, n, .25 if k.get("m") else .35 if q == 0 else 1, spento=q is None)
        if k.get("p"): s += R(X, Y, w, 152, "#fff1", 8, f"border:4px solid {CREMA};")
        if k.get("b"): s += TASTO(X + 8, Y + 8, k["b"], 30)
        if q is not None: s += P("crema", X + 4, Y + 158, w - 8, 54, 6, 2, .15, seme=i) + T(X + w / 2, Y + 163, n.upper(), 22, INCH, "c") + SEG(X + w / 2 - 48, Y + 190, 96, 14, d, 10) + T(X + w - 10, Y + 120, f"×{q}", 28, CREMA if q else SETE, "r")
        else: s += T(X + w / 2, Y + 172, n.upper(), 20, "#8fb0aa", "c", ch=False)
        s += sotto(X, Y + 220, t, w)
    y = 800; s += titolo(y, "Acqua, riserva e spine addosso", "372 x 174 px")
    casi = [(dict(lv=.62), "sto bene"), (dict(lv=.2, sete=True, nome="SETE"), "sotto un quarto: la goccia batte"), (dict(lv=0, sete=True, nome="A SECCO", resta=.6), "a secco: le lampadine sono il minuto che resta"), (dict(lv=.62, spine="1.200"), "marsupio pieno")]
    for i, (k, t) in enumerate(casi):
        X = 60 + i * 474; a = A_acqua(X, y + 92, **k)
        if i == 3: a = a.replace(f"color:{CREMA};\">1.200", f"color:{SETE};\">1.200") + SEG(X + 214, y + 144, 134, 16, 1, 10, SETE)
        s += a + sotto(X, y + 276, t, 372)
    y = 1150; s += titolo(y, "Un posto del venditore", "362 x 176 px, nero solo qui")
    casi = [("gilet", "GILET", "250", "ADDOSSO", "#4c6b3a", 0, "ce l'hai"), ("marsupio", "MARSUPIO", "1.200", "4 l", "#1b5f93", 0, "te lo puoi permettere"), ("marsupio", "MARSUPIO", "1.200", "4 l", "#1b5f93", 1, "scelto"), ("marsupio", "MARSUPIO", "1.200", "4 l", ROSSO, 0, "ti manca acqua"), ("zaino", "ZAINO", "6.000", "12 l", ROSSO, 2, "chiuso: prima il marsupio")]
    s += R(44, y + 58, 1832, 262, "#141416", 12)
    for i, (n, d, sp, pr, col, st, t) in enumerate(casi):
        X = 60 + i * 362; w = 346; Y = y + 70; s += P("nero_vano", X, Y, w, 150, 10) + (R(X, Y, w, 150, "radial-gradient(#ffe9b030,#ffe9b000)", 10, f"border:4px solid {CREMA};") if st == 1 else "") + I(X + w / 2 - 68, Y + 7, 136, n, .5 if st == 2 else 1)
        s += P("crema", X + 4, Y + 156, w - 8, 72, 8, 2, .15, seme=i) + T(X + 32, Y + 164, d, 28, INCH) + T(X + 32, Y + 196, f"porta {sp} spine", 21, INCH) + T(X + w - 32, Y + 174, pr, 24 if i == 0 else 38, col, "r") + (LUCC(X + w - 54, Y + 10, 40) if st == 2 else "") + sotto(X, y + 328, t, w)
    y = 1540; s += titolo(y, "Il tasto COMPRA", "206 x 62 px")
    B = lambda X, Y, bg, om, col, op=1: f'<div style="left:{X}px;top:{Y}px;width:206px;height:62px;border-radius:9px;background:{bg};box-shadow:{om};color:{col};font-size:38px;line-height:62px;text-align:center;opacity:{op}">COMPRA</div>'
    ch = "linear-gradient(#f6ecd6,#cbbb98)"
    s += P("acciaio", 60, y + 64, 1080, 96, 12, 4, .4) + B(94, y + 80, ch, "0 4px 0 #6e5e47,0 7px 10px #000a", INCH) + B(362, y + 80, "linear-gradient(#fffaf0,#e2d3b0)", f"0 4px 0 #6e5e47,0 0 0 4px {CREMA},0 0 18px #ffe9b0", INCH) + B(630, y + 84, "linear-gradient(#cbbb98,#e4d6b6)", "inset 0 4px 6px #0007", INCH) + B(898, y + 80, "#8c8982", "none", "#4f4b45")
    for i, t in enumerate(("normale", "ci passi sopra", "premuto", "non puoi: sotto c'è scritto perché")): s += sotto(60 + i * 268, y + 172, t, 274)
    s += T(1200, y + 70, "Durata", 26) + SEG(1300, y + 74, 150, 20, 1) + SEG(1470, y + 74, 150, 20, .45) + SEG(1640, y + 74, 150, 20, .16) + T(1200, y + 122, "Tasti", 26) + "".join(TASTO(1300 + i * 48, y + 116, c, 34) for i, c in enumerate("12345FEI"))
    y = 1778; s += titolo(y, "Colori e scritte", "Roboto Bold Condensed, mai sotto i 20 px")
    for i, (n, c) in enumerate(STILE["colori"].items()): X = 60 + i * 181; s += R(X, y + 64, 165, 64, c, 8, "border:2px solid #fff3") + T(X, y + 138, n.replace("_", " "), 21, "#dfe9e6", ch=False)
    for i, (n, px) in enumerate(STILE["testi_px"].items()): s += T((60, 420, 700, 960, 1260)[i], y + 238 - px, f"{n} {px}".replace("quantita", "quantità"), px)
    s += T(1860, y + 270, "Arancio resta solo alla pena, nero solo al venditore", 26, al="r"); return s
K.SCENE["A_tavola"] = (tavola, H); print(K.scatta("A_tavola"))
