"""Bozze dell'interfaccia: tre direzioni (A scaffale, B targhette, C cassetta) per HUD, stati, inventario, venditore.
python costruisci.py [A_hud B_ven ...]     scrive html/ e fotografa con Chrome in 01_concept/ui/interfaccia/"""
import sys, subprocess, concurrent.futures as cf
from pathlib import Path
from pezzi import lastra, stoffa, STILE
QUI = Path(__file__).resolve().parent; GIOCO = QUI.parents[2]; FUORI = GIOCO / "01_concept/ui/interfaccia"; HT = QUI / "html"; HT.mkdir(exist_ok=True); FUORI.mkdir(exist_ok=True)
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
CREMA, INCH, ROSSO, ACQ, VERDE, GIALLO, SETE = (STILE["colori"][k] for k in ("crema", "inchiostro", "non_basta", "acqua", "durata_alta", "durata_media", "allarme"))
CSS = f"""@font-face{{font-family:R;src:url(../../../../../_libreria/font/Roboto-BoldCondensed.ttf)}}
*{{box-sizing:border-box;margin:0}}body{{width:1920px;height:VHpx;position:relative;overflow:hidden;font-family:R;background:#111}}div,img,svg{{position:absolute}}
.t{{white-space:nowrap;line-height:1}}.l{{white-space:normal;line-height:1.18}}.om{{filter:drop-shadow(0 5px 6px #0009)}}.ch{{text-shadow:0 1px 2px #000b,0 0 8px #0007}}"""
n_id = [0]
def P(tipo, x, y, w, h, r=10, viti=0, usura=None, seme=None, st="", ombra=True): return f'<img class="{"om" if ombra and "vano" not in tipo else ""}" src="../pezzi/{lastra(tipo, w, h, r, viti, usura, seme)}" style="left:{x}px;top:{y}px;{st}">'
def T(x, y, s, px, col=CREMA, al="l", st="", ch=None):
    tr = {"l": "", "c": "transform:translateX(-50%);", "r": "transform:translateX(-100%);"}[al]; ch = col in (CREMA, ACQ, SETE, GIALLO, VERDE) if ch is None else ch
    return f'<div class="t {"ch" if ch else ""}" style="left:{x}px;top:{y}px;font-size:{px}px;color:{col};{tr}{st}">{s}</div>'
def L(x, y, w, s, px, col=CREMA, st=""): return f'<div class="l" style="left:{x}px;top:{y}px;width:{w}px;font-size:{px}px;color:{col};{st}">{s}</div>'
ICONE = ("tasche", "gilet", "marsupio", "zaino", "zaino_grande")
def I(x, y, l, n, op=1., st="", spento=False):
    f = f"../../../../03_texture/interfaccia/T_Icona_{n}.png" if n in ICONE else f"../../icone/{n}.png"
    fil = "filter:brightness(0) opacity(.42);" if spento else "filter:drop-shadow(0 4px 4px #000a);"
    return f'<img src="{f}" width={l} height={l} style="left:{x}px;top:{y}px;opacity:{op};{fil}{st}">'
def V(x, y, w, h, s, st=""): return f'<svg style="left:{x}px;top:{y}px;{st}" width={w} height={h} viewBox="0 0 {w} {h}">{s}</svg>'
def R(x, y, w, h, col, r=0, st=""): return f'<div style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{col};border-radius:{r}px;{st}"></div>'
GOC = "M50 2 C58 26 88 52 88 82 A38 38 0 0 1 12 82 C12 52 42 26 50 2Z"
def goccia(x, y, h, lv, bordo=CREMA, sete=False, resta=None, tacca=True):
    n_id[0] += 1; i = n_id[0]; w = h * 100 / 122; top = 120 - 114 * lv; c = ACQ if not sete else "#59a8e0"
    onda = f'<path d="M0 {top+3} Q25 {top-4} 50 {top+2} T100 {top+2} V124 H0Z" fill="{c}"/><path d="M0 {top+3} Q25 {top-4} 50 {top+2} T100 {top+2}" stroke="#d9f2ff" stroke-width="2.5" fill="none"/>' if lv > 0 else ""
    b = SETE if sete else bordo; t = '<path d="M14 92 h15" stroke="#fff" stroke-width="3" opacity=".9"/>' if tacca else ""
    giro = "" if resta is None else f'<circle cx="50" cy="66" r="62" fill="none" stroke="#0b1a1c" stroke-width="10" opacity=".75"/><circle cx="50" cy="66" r="62" fill="none" stroke="{SETE}" stroke-width="7" stroke-dasharray="{389.6*resta} 400" transform="rotate(-90 50 66)"/>'
    return f'<svg style="left:{x}px;top:{y}px;overflow:visible" class="om" width={w:.0f} height={h} viewBox="0 0 100 122"><defs><clipPath id="g{i}"><path d="{GOC}"/></clipPath></defs>{giro}<path d="{GOC}" fill="#0c2226" stroke="{b}" stroke-width="9"/><g clip-path="url(#g{i})">{onda}<path d="M26 84 q2 18 14 24" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".55"/></g>{t}</svg>'
def SEG(x, y, w, h, q, n=10, col=None, fondo="#0d1f20"):
    col = col or (VERDE if q > .5 else GIALLO if q > .2 else SETE); k = round(q * n) if q > 0 else 0; k = max(1, k) if q > 0 else 0; g = 2; a = (w - 4 - g * (n - 1)) / n
    return R(x, y, w, h, fondo, 3, "box-shadow:0 1px 0 #fff3") + "".join(R(round(x + 2 + i * (a + g), 1), y + 2, round(a, 1), h - 4, col if i < k else "#ffffff16", 1, "box-shadow:inset 0 2px 0 #ffffff55" if i < k else "") for i in range(n))
def TASTO(x, y, c, l=30, st=""): return f'<div style="left:{x}px;top:{y}px;min-width:{l}px;height:{l}px;padding:0 {l*.22:.0f}px;border-radius:6px;background:linear-gradient(#fbf3e2,#d8c9a9);box-shadow:0 3px 0 #7c6a50,0 5px 7px #0008;color:{INCH};font-size:{l*.7:.0f}px;line-height:{l}px;text-align:center;{st}">{c}</div>'
def spina(x, y, h, col="#efe3c4"): return V(x, y, h * .6, h, f'<path d="M{h*.12} {h*.96} Q{h*.1} {h*.35} {h*.55} {h*.04} Q{h*.42} {h*.55} {h*.26} {h*.98}Z" fill="{col}" stroke="{INCH}" stroke-width="1.6"/>')
def recipiente(x, y, l, n):     # quelli non ancora modellati: disegni semplici
    if n == "borraccia": return I(x, y, l, n)
    s = {"secchio": '<path d="M20 34 L30 90 H70 L80 34Z" fill="#9aa3a6" stroke="#3b2a22" stroke-width="4"/><ellipse cx="50" cy="34" rx="30" ry="8" fill="#5f6a6e" stroke="#3b2a22" stroke-width="4"/><path d="M20 33 Q50 -14 80 33" fill="none" stroke="#3b2a22" stroke-width="4"/>',
         "tanica": '<path d="M22 28 h34 l8 -14 h12 v14 l4 6 v56 h-58z" fill="#7f8f6a" stroke="#3b2a22" stroke-width="4" stroke-linejoin="round"/><path d="M34 40 L68 78 M68 40 L34 78" stroke="#3b2a22" stroke-width="4"/><path d="M28 28 v-10 h22 v10" fill="none" stroke="#3b2a22" stroke-width="5"/>',
         "cisterna": '<rect x="8" y="26" width="84" height="50" rx="25" fill="#a9a294" stroke="#3b2a22" stroke-width="4"/><path d="M32 26 v50 M68 26 v50" stroke="#3b2a22" stroke-width="3"/><path d="M24 76 v14 M76 76 v14" stroke="#3b2a22" stroke-width="6"/><rect x="42" y="16" width="16" height="10" fill="#6d675c" stroke="#3b2a22" stroke-width="3"/>'}[n]
    return f'<svg class="om" style="left:{x}px;top:{y}px" width={l} height={l} viewBox="0 0 100 100">{s}</svg>'
def tubo(x, y, w, h, lv, sete=False, tacche=(), segno=None):     # il vetro di livello delle vecchie caldaie
    n_id[0] += 1; i = n_id[0]; top = h - 6 - (h - 12) * lv; b = SETE if sete else "#d9cdb4"; r = min(w / 2 - 3, 38)
    s = f'<defs><clipPath id="v{i}"><rect x="5" y="5" width="{w-10}" height="{h-10}" rx="{r-2}"/></clipPath><linearGradient id="a{i}"><stop offset="0" stop-color="#1f7fc4"/><stop offset=".45" stop-color="#6cc8ff"/><stop offset="1" stop-color="#1b6fb0"/></linearGradient></defs><rect x="3" y="3" width="{w-6}" height="{h-6}" rx="{r}" fill="#0b2226e8" stroke="{b}" stroke-width="5"/><g clip-path="url(#v{i})">'
    if lv > 0: s += f'<rect x="0" y="{top}" width="{w}" height="{h}" fill="url(#a{i})"/><rect x="0" y="{top}" width="{w}" height="4" fill="#e2f6ff"/>'
    s += f'</g><rect x="{w*.24}" y="14" width="{max(4,w*.10)}" height="{h-28}" rx="3" fill="#fff" opacity=".28"/>'
    for t in tacche: ty = h - 6 - (h - 12) * t; s += f'<path d="M{w-20} {ty} h14" stroke="#fff" stroke-width="3"/>'
    if segno is not None: ty = h - 6 - (h - 12) * segno; s += f'<path d="M0 {ty} h{w}" stroke="{SETE}" stroke-width="4" stroke-dasharray="9 5"/>'
    return f'<svg class="om" style="left:{x}px;top:{y}px;overflow:visible" width={w} height={h}>{s}</svg>'
def freccia(x, y, r=1.): return V(x, y, 40, 50, '<path d="M4 3 L4 38 L13 30 L20 46 L27 43 L20 27 L33 27Z" fill="#fff" stroke="#111" stroke-width="3" stroke-linejoin="round"/>')
def fondo(n, st=""): return f'<img src="../sfondi/{n}.png" width=1920 height=1080 style="left:0;top:0;{st}">'
VELO = R(0, 0, 1920, 1080, "radial-gradient(#0a14148c,#050a0ad0)")
def pena(): return T(1824, 54, "1.000.000", 50, "#ff9a2e", "r", ch=True) + T(1824, 108, "spine alla libertà", 22, al="r")       # resta com'è oggi
# ---- i dati, uguali per tutte e tre: metà partita
BARRA = [("cannuccia", 8, .6), ("pinzette", 3, .72), ("pettine", 2, .45), ("coltellino", 1, .16), ("setaccio", 2, .9)]
GRUPPI = [("BERE", ["cannuccia", "borraccia"]), ("RACCOGLIERE", ["sacchetto", "setaccio", "rastrello"]), ("SPINARE A MANO", ["pinzette", "pettine", "nastro", "pinza", "rullo", "rasoio"]), ("A MOTORE", ["epilatore", "decespugliatore", "aspiraspine"]), ("TAGLIARE", ["coltellino", "sega", "motosega"])]
HO = {"cannuccia": (8, .6), "borraccia": (1, None), "sacchetto": (1, .35), "setaccio": (2, .9), "pinzette": (3, .72), "pettine": (2, .45), "nastro": (2, 1.), "coltellino": (1, .16), "sega": (1, .8)}
NELLA = {b[0]: i + 1 for i, b in enumerate(BARRA) if i != 2}     # il terzo posto è vuoto nell'inventario: ci si trascina il nastro
CARICO = [("gilet", "GILET", "250", "1", 1.), ("marsupio", "MARSUPIO", "1.200", "4", 4.), ("zaino", "ZAINO", "6.000", "12", 12.), ("zaino_grande", "ZAINO GRANDE", "50.000", "25", 25.)]
AIUTO = "Trascina sulla barra, oppure punta e premi 1-5"

# ================================================================= A, lo scaffale
def A_posto(X, y, i, n, q, d, uso=False, vuoto=False, sopra=False, lampo=False):
    s = P("vano", X, y + 12, 126, 106, 8)
    if uso or vuoto or sopra: s += R(X, y + 12, 126, 106, "radial-gradient(#ffe9b066,#ffe9b010)" if uso else "#ffffff2e" if sopra else "#ffffff14", 8, f"border:4px {'solid' if uso or sopra else 'dashed'} {CREMA};")
    if n and not vuoto: s += I(X + 15, y + 14, 98, n, 1 if q else .3) + T(X + 119, y + 90, f"×{q}", 25, CREMA if q else SETE, "r")
    s += P("crema", X + 2, y + 122, 122, 38, 6, 0, .05) + T(X + 13, y + 129, str(i + 1), 26, INCH)
    if n and not vuoto: s += SEG(X + 34, y + 133, 80, 16, 0 if lampo else d, 8)
    return s
def A_barra(x, y, inv=False):
    s = P("petrolio", x, y, 680, 168, 14, 0, .5)
    for i, (n, q, d) in enumerate(BARRA): s += A_posto(x + 14 + i * 131, y, i, n, q, d, i == 1 and not inv, inv and i == 2, inv and i == 2)
    return s
def A_piccola(k=.85): return fondo("cactus") + pena() + (f'<div style="left:96px;top:{1026-174}px;width:372px;height:174px;transform:scale({k});transform-origin:0 100%">{A_acqua(0, 0, .62)}</div><div style="left:620px;top:{1026-168}px;width:680px;height:168px;transform:scale({k});transform-origin:50% 100%">{A_barra(0, 0)}</div>').replace("font-size:20px", "font-size:24px")
def A_hud(): return fondo("cactus") + pena() + A_acqua(96, 852, .62) + A_barra(620, 858)
def A_acqua(x, y, lv, ris=1.4, mx=2, rec="borraccia", spine="840", tot="1.200", sete=False, resta=None, nome="ACQUA"):
    s = P("petrolio", x, y, 372, 174, 14, 4, .5) + P("vano", x + 22, y + 14, 112, 114, 12) + goccia(x + 36 + 3, y + 20, 100, lv, sete=sete)
    s += P("crema" , x + 22, y + 132, 112, 32, 5, 0, .05) + T(x + 78, y + 137, nome, 23, ROSSO if sete else INCH, "c")
    if resta is not None:    # il minuto che resta: dodici lampadine attorno alla targa
        for k in range(12): s += R(x + 24 + k * 29.5, y - 17, 17, 17, SETE if k < round(12 * resta) else "#2a1512", 9, f"border:3px solid #1b2b2b;box-shadow:0 0 {12 if k < round(12*resta) else 0}px {SETE};")
    s += I(x + 144, y + 14, 64, "marsupio") + T(x + 214, y + 18, f"{spine} <span style='font-size:20px;opacity:.75'>/ {tot}</span>", 28) + SEG(x + 214, y + 52, 134, 16, .7, 10, CREMA)
    s += recipiente(x + 144, y + 88, 64, rec) + T(x + 214, y + 92, f"{ris} <span style='font-size:20px;opacity:.75'>/ {mx} l</span>".replace(".", ","), 28, ACQ) + SEG(x + 214, y + 126, 134, 16, ris / mx, 10, ACQ) + TASTO(x + 318, y + 88, "F", 28)
    return s
def A_inv():
    x, y = 200, 54; s = fondo("cactus", "filter:blur(7px);") + VELO + P("acciaio", x, y, 1520, 770, 40, 0, .35) + P("petrolio_scuro", x + 26, y + 26, 1468, 718, 22, 0, .25)
    righe = [[GRUPPI[0], GRUPPI[1]], [GRUPPI[2]], [GRUPPI[3], GRUPPI[4]]]
    for j, riga in enumerate(righe):
        Y = y + 42 + j * 230; X = x + 44; n = sum(len(g[1]) for g in riga); posto = (1432 - 46 * len(riga) - (10 if len(riga) > 1 else 0)) / n; s += R(x + 38, Y + 218, 1444, 6, "#0b1d1d", 0, "box-shadow:0 -2px 0 #6f9c96")
        for g, ogg in riga:
            s += P("crema", X, Y, 38, 212, 6, 0, .2) + f'<div style="left:{X+19}px;top:{Y+106}px;color:{INCH};font-size:{24 if len(g)<13 else 23}px;white-space:nowrap;transform:translate(-50%,-50%) rotate(-90deg);line-height:1">{g}</div>'; X += 46
            for o in ogg:
                w = posto - 8; ho = o in HO; s += P("vano", round(X), Y, round(w), 152, 8)
                l = 138; s += I(X + w / 2 - l / 2, Y + 7, l, o, spento=not ho, op=.25 if o == "nastro" else 1)
                if o == "nastro": s += R(round(X), Y, round(w), 152, "none", 8, f"border:4px solid {CREMA};background:#fff1")
                if ho:
                    q, d = HO[o]; s += P("crema", round(X + 4), Y + 158, round(w - 8), 54, 6, 2, .15) + T(X + w / 2, Y + 163, o.upper(), 22, INCH, "c")
                    if d is None: s += T(X + w / 2, Y + 188, "1,4 di 2 litri", 19, "#1b5f93", "c")
                    else: s += SEG(X + w / 2 - 48, Y + 190, 96, 14, d, 10)
                    if q > 1: s += T(X + w - 10, Y + 120, f"×{q}", 28, al="r")
                    if o in NELLA: s += TASTO(X + 8, Y + 8, NELLA[o], 30)
                else: s += T(X + w / 2, Y + 172, o.upper(), 20, "#8fb0aa", "c", ch=False)
                X += posto
            X += 10
    s += A_barra(620, 846, True) + P("crema", 200, 858, 392, 144, 10, 4, .2) + T(396, 874, "NASTRO", 34, INCH, "c") + T(396, 914, "2 rotoli, 170 strappi l'uno", 23, INCH, "c") + L(228, 946, 336, AIUTO, 21, ROSSO, "text-align:center")
    s += P("crema", 1328, 858, 392, 144, 10, 4, .2) + I(1344, 872, 112, "marsupio") + T(1470, 882, "ADDOSSO", 23, ROSSO) + T(1470, 910, "840 / 1.200", 34, INCH) + T(1470, 952, "spine nel marsupio", 22, INCH)
    s += I(930, 740, 130, "nastro", st="transform:rotate(8deg);") + freccia(1012, 842) + TASTO(1560, 1022, "I", 32) + T(1604, 1027, "chiudi", 24) ; return s
def riga_merce(k): return ("addosso", .55) if k == 0 else ("", 1.) if k == 1 else ("chiuso", .45)
LUCC = lambda x, y, l: V(x, y, l, l * 1.2, f'<g transform="scale({l/40})"><path d="M10 22 V14 a10 10 0 0 1 20 0 V22" fill="none" stroke="#b9b2a4" stroke-width="5"/><rect x="4" y="20" width="32" height="25" rx="4" fill="#8b7f6c" stroke="#2a211b" stroke-width="2.5"/><circle cx="20" cy="31" r="4" fill="#2a211b"/></g>', "filter:drop-shadow(0 3px 3px #000a);")
def A_ven():
    x, y = 1000, 60; s = fondo("venditore_libero") + P("nero", x, y, 824, 966, 18, 4, .45) + P("crema", x + 44, y + 28, 400, 92, 8, 4, .2) + T(x + 244, y + 38, "IL VENDITORE", 42, INCH, "c") + T(x + 244, y + 84, "SI PAGA IN ACQUA", 23, "#1b5f93", "c")
    s += recipiente(x + 470, y + 26, 92, "secchio") + T(x + 572, y + 32, "7,5 <span style='font-size:26px;opacity:.75'>/ 10 l</span>", 44, ACQ) + SEG(x + 572, y + 86, 208, 22, .75, 20, ACQ)
    for k, (n, d, sp, lt, _) in enumerate(CARICO):
        X, Y = x + 44 + (k % 2) * 374, y + 142 + (k // 2) * 270; st, ch = riga_merce(k); s += P("nero_vano", X, Y, 362, 176, 10)
        if k == 1: s += R(X, Y, 362, 176, "radial-gradient(#ffe9b030,#ffe9b000)", 10, f"border:4px solid {CREMA};")
        s += I(X + 101, Y + 8, 160, n, .5 if k > 1 else 1) + P("crema", X + 6, Y + 182, 350, 72, 8, 2, .15) + T(X + 34, Y + 190, d, 28, INCH) + T(X + 34, Y + 222, f"porta {sp} spine", 21, INCH)
        s += T(X + 328, Y + 200, "ADDOSSO" if k == 0 else f"{lt} l", 24 if k == 0 else 38, "#4c6b3a" if k == 0 else "#1b5f93" if k == 1 else ROSSO, "r")
        if k > 1: s += LUCC(X + 306, Y + 12, 40)
    s += T(x + 44, y + 688, "CHIAMARE", 24) + T(x + 418, y + 688, "TENERE LONTANO", 24)
    for k in range(4): X = x + 44 + k * 185 + (4 if k > 1 else 0); s += P("nero_vano", X, y + 718, 176, 96, 10) + T(X + 88, y + 750, "?", 40, "#7d7a74", "c", ch=False)
    s += P("acciaio", x + 44, y + 836, 736, 96, 12, 4, .4) + T(x + 84, y + 852, "MARSUPIO", 32, "#1d1a18", ch=False) + T(x + 84, y + 890, "poi ti restano 3,5 litri", 24, "#1d1a18", ch=False)
    s += f'<div style="left:{x+540}px;top:{y+852}px;width:206px;height:62px;border-radius:9px;background:linear-gradient(#f6ecd6,#cbbb98);box-shadow:0 4px 0 #6e5e47,0 7px 10px #000a;color:{INCH};font-size:38px;line-height:62px;text-align:center">COMPRA</div>' + TASTO(x + 498, y + 866, "E", 32); return s

# ================================================================= B, le targhette
def B_barra(x, y, inv=False):
    s = ""
    for i, (n, q, d) in enumerate(BARRA):
        X = x + i * 100; uso = i == 1 and not inv; vuoto = inv and i == 2; Y = y - (14 if uso else 0)
        s += R(X, Y, 90, 90, "#12302fd0", 12, f"border:3px {'dashed' if vuoto else 'solid'} {CREMA if uso or vuoto else '#e6dcc64d'};box-shadow:0 4px 10px #0006;")
        if not vuoto: s += I(X + 9, Y + 6, 74, n) + T(X + 84, Y + 64, str(q), 24, al="r")
        s += f'<div style="left:{X-3}px;top:{Y-3}px;width:27px;height:27px;border-radius:12px 0 10px 0;background:#efe3ca;color:{INCH};font-size:21px;line-height:27px;text-align:center">{i+1}</div>'
        if not vuoto and (uso or d <= .2 or inv): s += R(X, Y + 95, 90, 9, "#0c1f20", 5) + R(X + 2, Y + 97, 86 * d, 5, VERDE if d > .5 else GIALLO if d > .2 else SETE, 3)
    return s
def etichetta(x, y, w, icona, testo, q, col, tasto=None):
    s = P("crema", x, y, w, 46, 8, 0, 0) + R(x + 4, y + 4, 52, 38, "#1d4442", 6, "box-shadow:inset 0 2px 4px #0008") + icona + T(x + 62, y + 8, testo, 25, INCH) + R(x + 62, y + 35, w - 76, 5, "#33241d38", 3) + R(x + 62, y + 35, round((w - 76) * q), 5, col, 3)
    return s + (TASTO(x + w + 10, y + 8, tasto, 28) if tasto else "")
def B_acqua(x, y, lv, ris=1.4, mx=2, rec="borraccia", sete=False, resta=None, nome=None):
    s = goccia(x + 8, y, 124, lv, sete=sete, resta=resta)
    if nome: s += T(x + 59, y + 140, nome, 26, SETE, "c")
    s += etichetta(x + 140, y + 14, 196, I(x + 147, y + 11, 48, "marsupio"), "840 / 1.200", .7, INCH) + etichetta(x + 140, y + 70, 196, recipiente(x + 149, y + 71, 43, rec), f"{ris} / {mx} litri".replace(".", ","), ris / mx, "#1f86c9", "F"); return s
def B_hud(): return fondo("cactus") + pena() + B_acqua(96, 890, .62) + B_barra(715, 922)
def B_inv():
    s = fondo("cactus") + R(0, 380, 1920, 700, "linear-gradient(#0a141400,#0a1414b0 35%,#0a1414d0)") + pena(); x, y = 420, 548; s += R(x, y, 1080, 344, "#12302feb", 18, f"border:3px solid #e6dcc680;box-shadow:0 10px 30px #0008;")
    pos = {0: (0, 0), 1: (2.35, 0), 4: (5.7, 0), 2: (0, 1), 3: (6.35, 1)}
    for g, (nome, ogg) in enumerate(GRUPPI):
        cx, r = pos[g]; X = x + 30 + cx * 110; Y = y + 20 + r * 164; s += T(X, Y, nome, 22, "#efe3ca") + R(X, Y + 26, len(ogg) * 110 - 10, 2, "#efe3ca55")
        for o in ogg:
            ho = o in HO; s += R(X, Y + 36, 100, 100, "#0c2322" if ho else "#0c232266", 12, f"border:3px solid {CREMA if o=='nastro' else '#e6dcc640' if ho else '#e6dcc61c'};") + I(X + 10, Y + 44, 80, o, spento=not ho, op=.25 if o == "nastro" else 1)
            if ho:
                q, d = HO[o]
                if q > 1: s += T(X + 92, Y + 106, q, 24, al="r")
                if d is not None: s += R(X + 8, Y + 141, 84, 7, "#0008", 4) + R(X + 8, Y + 141, 84 * d, 7, VERDE if d > .5 else GIALLO if d > .2 else SETE, 4)
                if o in NELLA: s += f'<div style="left:{X}px;top:{Y+36}px;width:27px;height:27px;border-radius:12px 0 10px 0;background:#efe3ca;color:{INCH};font-size:21px;line-height:27px;text-align:center">{NELLA[o]}</div>'
            X += 110
    s += P("crema", 1524, 548, 300, 200, 10, 4, .15) + T(1674, 570, "NASTRO", 36, INCH, "c") + T(1674, 614, "2 rotoli", 25, INCH, "c") + T(1674, 644, "170 strappi l'uno", 25, INCH, "c") + L(1552, 682, 244, AIUTO, 21, ROSSO, "text-align:center")
    s += B_acqua(96, 890, .62) + B_barra(715, 922, True) + I(914, 838, 104, "nastro", st="transform:rotate(8deg);") + freccia(978, 910) + TASTO(1660, 990, "I", 32) + T(1704, 995, "chiudi", 24); return s
def CATEG(x, y, destra=False):     # aiutanti e pericoli arrivano dopo: hanno già il loro posto
    v = f'<span style="color:{INCH};background:#efe3ca;border-radius:6px;padding:3px 10px;text-shadow:none">PORTARE</span><span style="padding:0 16px">CHIAMARE</span><span>TENERE LONTANO</span>'
    return T(x, y, v, 24, CREMA, "r" if destra else "l")
def B_ven():
    s = fondo("venditore_libero") + R(0, 560, 1920, 520, "linear-gradient(#00000000,#000000d8 55%)"); x, y = 96, 760
    s += T(96, 700, "IL VENDITORE", 44) + T(356, 714, "si paga in acqua", 26, ACQ) + recipiente(1470, 672, 78, "secchio") + T(1560, 676, "7,5 / 10 litri", 34, ACQ) + R(1560, 718, 264, 14, "#04121a", 7) + R(1560, 718, 198, 14, "#72cbff55", 7) + R(1560, 718, 92, 14, ACQ, 7)
    for k, (n, d, sp, lt, _) in enumerate(CARICO):
        X = x + k * 438; Y = y - (18 if k == 1 else 0); s += R(X, Y, 414, 176, "#0b0b0ce8", 14, f"border:{4 if k==1 else 2}px solid {CREMA if k==1 else '#e6dcc640'};") + I(X + 14, Y + 16, 144, n, .4 if k > 1 else 1)
        c = CREMA if k < 2 else "#a39d92"; s += T(X + 172, Y + 26, d, 32, c, ch=False) + T(X + 172, Y + 66, f"porta {sp} spine", 23, c, ch=False) + (T(X + 172, Y + 116, "ce l'hai addosso", 25, "#a9c98f", ch=False) if k == 0 else P("crema", X + 170, Y + 106, 118, 50, 8, 0, 0) + T(X + 229, Y + 115, f"{lt} litri", 30, "#1b5f93" if k == 1 else ROSSO, "c") + (T(X + 300, Y + 118, "", 20) if k == 1 else LUCC(X + 356, Y + 108, 36)))
    s += TASTO(842, 962, "E", 34) + T(888, 966, "compra: ti restano 3,5 litri", 28) + CATEG(1824, 966, True); return s

# ================================================================= C, la cassetta degli attrezzi
def C_acqua(x, y, lv, ris=1.4, mx=2, rec="borraccia", sete=False, resta=None, nome="TU", lr=78, bag=True):
    h = 190; s = V(x + 40, y + h - 46, 96, 50, '<path d="M4 25 H92" stroke="#2b2624" stroke-width="20"/><path d="M4 25 H92" stroke="#9b8f7c" stroke-width="13"/><path d="M4 21 H92" stroke="#d6c9ae" stroke-width="3"/>', "filter:drop-shadow(0 4px 4px #0009);")
    s += tubo(x, y, 60, h, lv, sete, (.25,)) + tubo(x + 122, y, lr, h, ris / mx) + TASTO(x + 72, y + h - 40, "F", 36)
    s += P("crema", x - 6, y + h + 6, 72, 32, 5, 0, 0) + T(x + 30, y + h + 11, nome, 21, ROSSO if sete else INCH, "c") + P("crema", x + 116, y + h + 6, lr + 12, 32, 5, 0, 0) + T(x + 122 + lr / 2, y + h + 11, f"{ris} l".replace(".", ","), 23, "#1b5f93", "c")
    s += recipiente(x + 122 + lr / 2 - 26, y + 14, 52, rec)
    if resta is not None: s += R(x - 20, y, 12, h, "#140b0a", 6, "border:2px solid #d9cdb4") + R(x - 18, round(y + 2 + (h - 4) * (1 - resta)), 8, round((h - 4) * resta), SETE, 4, f"box-shadow:0 0 12px {SETE}")
    if bag: s += I(x + 216, y + h - 84, 92, "marsupio") + P("crema", x + 212, y + h + 6, 102, 32, 5, 0, 0) + T(x + 263, y + h + 11, "840", 23, INCH, "c")
    return s
def C_barra(x, y, inv=False):
    s = P("acciaio", x, y, 650, 132, 20, 0, .45)
    for i, (n, q, d) in enumerate(BARRA):
        X = x + 14 + i * 125; uso = i == 1 and not inv; vuoto = inv and i == 2; s += P("vano", X, y + 12, 120, 108, 22)
        if uso or vuoto: s += R(X, y + 12, 120, 108, "#ffe9b02e" if uso else "none", 22, f"border:4px {'solid' if uso else 'dashed'} {CREMA};")
        if not vuoto:
            up = 26 if uso else 0; s += I(X + 4, y + 14 - up, 96 + (14 if uso else 0), n) + T(X + 100, y + 90, f"×{q}", 24, al="r"); H = 84; s += R(X + 104, y + 24, 10, H, "#0a1a1a", 5, "border:1px solid #fff3") + R(X + 105, round(y + 25 + (H - 2) * (1 - d)), 8, round((H - 2) * d), VERDE if d > .5 else GIALLO if d > .2 else SETE, 4)
        s += f'<div style="left:{X+44}px;top:{y+108}px;width:32px;height:32px;border-radius:16px;background:radial-gradient(#fbf3e2,#cbbb98);border:2px solid {INCH};color:{INCH};font-size:23px;line-height:28px;text-align:center;box-shadow:0 3px 5px #0008">{i+1}</div>'
    return s
def C_hud(): return fondo("cactus") + pena() + C_acqua(112, 788, .62) + C_barra(635, 876)
def C_inv():
    s = fondo("cactus", "filter:blur(7px);") + VELO; x = 330     # coperchio in alto, vassoio in basso
    s += P("petrolio", x + 20, 40, 1220, 300, 30, 4, .7) + P("petrolio_scuro", x + 56, 72, 1148, 236, 16, 0, .15)
    for i, (n, q, d) in enumerate(BARRA):
        X = x + 74 + i * 224; vuoto = i == 2; s += P("vano", X, 86, 214, 168, 14)
        if vuoto: s += R(X, 86, 214, 168, "#fff1", 14, f"border:4px dashed {CREMA};")
        else: s += I(X + 26, 84, 162, n) + R(X - 2, 206, 218, 24, "linear-gradient(#6b4a33,#4a3222)", 4, "box-shadow:0 4px 6px #0009,inset 0 2px 0 #a57a56;border-top:1px dashed #d8b58a;border-bottom:1px dashed #d8b58a") + T(X + 204, 170, f"×{q}", 30, al="r") + SEG(X + 56, 268, 150, 18, d, 10)
        s += f'<div style="left:{X+6}px;top:256px;width:42px;height:42px;border-radius:21px;background:radial-gradient(#fbf3e2,#cbbb98);border:2px solid {INCH};color:{INCH};font-size:30px;line-height:38px;text-align:center">{i+1}</div>'
    s += P("acciaio", x + 200, 334, 160, 34, 6, 2, .5) + P("acciaio", x + 900, 334, 160, 34, 6, 2, .5) + P("petrolio", x, 358, 1260, 640, 26, 4, .7) + P("petrolio_scuro", x + 30, 388, 1200, 580, 14, 0, .15)
    file = [[GRUPPI[0], GRUPPI[1]], [GRUPPI[2]], [GRUPPI[3], GRUPPI[4]]]
    for j, riga in enumerate(file):
        X = x + 44; Y = 400 + j * 188; n = sum(len(g[1]) for g in riga); posto = (1172 - 10 * (len(riga) - 1)) / n
        for g, ogg in riga:
            W = posto * len(ogg) - 8; s += P("vano", round(X), Y, round(W), 178, 16) + P("crema", round(X + 12), Y - 8, 26 + len(g) * 11, 30, 5, 0, .15) + T(X + 25 + len(g) * 5.5, Y - 3, g, 21, INCH, "c")
            for o in ogg:
                ho = o in HO; w = posto - 8; l = 136; s += I(X + w / 2 - l / 2, Y + 20, l, o, spento=not ho, op=.25 if o == "nastro" else 1)
                if ho:
                    q, d = HO[o]
                    if q > 1: s += T(X + w - 14, Y + 122, f"×{q}", 28, al="r")
                    if d is not None: s += SEG(X + w / 2 - 45, Y + 156, 90, 14, d, 10)
                    if o in NELLA: s += TASTO(X + w - 44, Y + 26, NELLA[o], 28)
                X += posto
            X += 10
    s += P("crema", 34, 400, 270, 224, 10, 4, .2) + T(169, 424, "NASTRO", 38, INCH, "c") + T(169, 470, "2 rotoli", 26, INCH, "c") + T(169, 502, "170 strappi l'uno", 26, INCH, "c") + L(56, 546, 226, AIUTO, 22, ROSSO, "text-align:center")
    s += I(1640, 420, 200, "marsupio") + P("crema", 1622, 592, 236, 74, 8, 2, .15) + T(1740, 602, "840 / 1.200", 30, INCH, "c") + T(1740, 636, "spine addosso", 21, INCH, "c") + I(1640, 700, 200, "borraccia") + P("crema", 1622, 908, 236, 74, 8, 2, .15) + T(1740, 918, "1,4 / 2 litri", 30, "#1b5f93", "c") + T(1740, 952, "riserva", 21, INCH, "c")
    s += I(830, 110, 156, "nastro", st="transform:rotate(8deg);") + freccia(930, 216) + TASTO(900, 1022, "I", 32) + T(944, 1027, "chiudi", 24); return s
def spilla(x, y): return V(x, y, 60, 30, '<path d="M8 20 H48 M8 20 a6 6 0 1 1 5 -8 L46 8 a7 7 0 1 1 4 12" fill="none" stroke="#d6d2c8" stroke-width="3.5" stroke-linecap="round"/>')
def C_ven():
    s = fondo("venditore_libero") + f'<img class="om" src="../pezzi/{stoffa(930, 1060)}" style="left:984px;top:4px">' + T(1070, 66, "IL VENDITORE", 46) + T(1072, 118, "si paga in acqua", 26, ACQ)
    for k, (n, d, sp, lt, _) in enumerate(CARICO):
        X, Y = 1066 + (k % 2) * 300, 176 + (k // 2) * 370; g = (-3, 2, 2, -2)[k]
        if k == 1: s += R(X - 8, Y - 4, 280, 350, "radial-gradient(#ffe9b03a,#ffe9b000 70%)", 20)
        s += I(X + 22, Y + 8, 220, n, .45 if k > 1 else 1) + spilla(X + 102, Y + 8) + V(X + 100, Y + 196, 70, 40, '<path d="M32 0 Q28 20 36 38" stroke="#c9b48c" stroke-width="3" fill="none"/>')
        tag = P("cartone", 0, 0, 250, 112, 8, 0, .1, st="left:0;top:0;") + T(125, 10, d, 27, INCH, "c") + (T(125, 42, f"{sp} spine", 22, INCH, "c") if k else T(125, 44, "250 spine, addosso", 22, INCH, "c")) + (T(125, 70, f"{lt} litri", 32, "#134f7d" if k == 1 else "#8c1f12", "c") if k else "")
        s += f'<div style="left:{X+8}px;top:{Y+226}px;width:250px;height:112px;transform:rotate({g}deg);{"outline:4px solid "+CREMA+";outline-offset:3px;border-radius:8px;" if k==1 else ""}">{tag}</div>'
        if k > 1: s += LUCC(X + 214, Y + 160, 38)
    s += tubo(1686, 176, 118, 620, .75, segno=.35) + recipiente(1702, 800, 86, "secchio") + T(1745, 350, "7,5 l", 36, "#fff", "c", ch=True) + T(1745, 584, "3,5 l", 30, "#fff", "c", ch=True) + T(1745, 616, "dopo", 22, "#fff", "c", ch=True)
    s += TASTO(1072, 922, "E", 36) + T(1122, 926, "prendi il marsupio, 4 litri", 30) + CATEG(1420, 78); return s

# ================================================================= gli stati della sete e i recipienti
def stati(acq):
    s = fondo("sabbia", "filter:blur(18px) brightness(.93);object-fit:cover;height:560px;"); casi = [("Sto bene", .62, False, None), ("Sotto un quarto: respiro pesante", .2, True, None), ("A secco: resta un minuto scarso", 0, True, .6)]
    for i, (t, lv, se, re) in enumerate(casi): s += T(60 + i * 470, 28, f"{i+1}. {t}", 30) + acq(60 + i * 470, 0, lv, se, re)
    s += R(1450, 70, 410, 230, "radial-gradient(ellipse,#0000 25%,#000 78%)", 12, "background-color:#c49a5c;border:3px solid #111;overflow:hidden") + T(1450, 28, "4. Svenimento: si chiudono gli occhi", 30) + R(1453, 73, 404, 70, "linear-gradient(#000 60%,#0000)", 9) + R(1453, 227, 404, 70, "linear-gradient(#0000,#000 40%)", 9)
    return s
REC = [("borraccia", 1.4, 2), ("secchio", 7.5, 10), ("tanica", 22, 40), ("cisterna", 130, 200)]
def A_stati():
    s = stati(lambda x, _, lv, se, re: A_acqua(x, 104, lv, sete=se, resta=re, nome="ACQUA" if not se else "SETE" if re is None else "A SECCO")) + T(60, 330, "La riserva cresce con il recipiente", 30)
    for i, (n, r, m) in enumerate(REC): X = 60 + i * 460; s += P("petrolio", X, 380, 420, 130, 14, 4, .5) + recipiente(X + 26, 390, 108, n) + T(X + 150, 398, n.upper(), 27) + T(X + 150, 430, f"{r} <span style='font-size:22px;opacity:.75'>/ {m} litri</span>".replace(".", ","), 34, ACQ) + SEG(X + 150, 474, 236, 20, r / m, 16, ACQ)
    return s
def B_stati():
    s = stati(lambda x, _, lv, se, re: B_acqua(x + 14, 110, lv, sete=se, resta=re, nome=None if not se else "Hai sete" if re is None else "Gola secca")) + T(60, 330, "La riserva cresce con il recipiente", 30)
    for i, (n, r, m) in enumerate(REC): X = 60 + i * 460; s += etichetta(X, 410, 260, recipiente(X + 8, 411, 43, n), f"{r} / {m} litri".replace(".", ","), r / m, "#1f86c9", "F")
    return s
def C_stati():
    s = stati(lambda x, _, lv, se, re: C_acqua(x + 26, 82, lv, sete=se, resta=re, nome="TU" if not se else "SETE" if re is None else "SECCO")) + T(60, 330, "Il tubo si allarga con il recipiente", 30)
    for i, (n, r, m) in enumerate(REC): X = 90 + i * 460; w = (60, 100, 150, 220)[i]; s += tubo(X, 374, w, 130, r / m) + recipiente(X + w + 14, 384, 84, n) + T(X + w + 106, 400, n.upper(), 25) + T(X + w + 106, 432, f"{r} l".replace(".", ","), 32, ACQ)
    return s
SCENE = {f"{d}_{n}": (globals()[f"{d}_{n}"], 560 if n == "stati" else 1080) for d in "ABC" for n in ("hud", "stati", "inv", "ven")}
SCENE["A_piccola"] = (A_piccola, 1080)
def scatta(n):
    f, h = SCENE[n]; (HT / f"{n}.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS.replace("VH", str(h))}</style><body>{f()}', encoding="utf-8"); u = FUORI / f"interfaccia_{n}_it01.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={Path.home()}/AppData/Local/Temp/ui_{n}", "--allow-file-access-from-files", "--hide-scrollbars", f"--window-size=1920,{h}", "--virtual-time-budget=4000", f"--screenshot={u}", (HT / f"{n}.html").as_uri()], capture_output=True, timeout=90); return n, u.exists()
if __name__ == "__main__":
    q = sys.argv[1:] or list(SCENE)
    with cf.ThreadPoolExecutor(4) as e: print(*e.map(scatta, q))
