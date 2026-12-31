"""I pezzi dello scaffale per Unreal: una PNG per pezzo, con l'ombra gia' dentro (M px di aria tutt'attorno), e le due tabelle che legge il C++.
python pezzi_gioco.py   -> 03_texture/interfaccia/pezzi/T_Ui_*.png, 03_texture/interfaccia/T_Icona_*.png mancanti, 07_progetti/unreal/.../Pezzi.inl e TestiOggetti.inl (con --qui li scrive in questa cartella)
Stile e misure: ../stile_scaffale.json. Il disegno delle lastre e' quello approvato: ../concept/pezzi.py."""
import sys, json, subprocess
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageEnhance
QUI = Path(__file__).resolve().parent; sys.path.insert(0, str(QUI.parent / "concept"))
import pezzi; from pezzi import lastra, STILE
G = QUI.parents[2]; FUORI = G / "03_texture/interfaccia/pezzi"; CPP = QUI if "--qui" in sys.argv else G / "07_progetti/unreal/DamnCactus/Source/DamnCactus"; M = 14
C = STILE["colori"]; CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
# nome: tipo, larghezza, altezza, raggio, viti, usura, seme
L = {"Barra": ("petrolio", 680, 168, 14, 0, .5), "Posto": ("vano", 126, 106, 8), "TargaPosto": ("crema", 122, 38, 6, 0, .05), "Acqua": ("petrolio", 372, 174, 14, 4, .5), "VanoGoccia": ("vano", 112, 114, 12), "TargaAcqua": ("crema", 112, 32, 5, 0, .05),
     "Contatore": ("arancio", 268, 72, 12, 0, .4), "TargaLiberta": ("crema", 176, 32, 5, 0, .05), "Premio": ("petrolio", 264, 68, 10, 0, .4), "Cartello": ("crema", 578, 208, 10, 4, .15, 3), "Svenuto": ("crema", 800, 210, 12, 4, .25),
     "Cornice": ("acciaio", 1520, 770, 40, 0, .35), "Fondo": ("petrolio_scuro", 1468, 718, 22, 0, .25), "Gruppo": ("crema", 38, 212, 6, 0, .2), "Scheda": ("crema", 392, 144, 10, 4, .2),
     "Vano5": ("vano", 258, 152, 8), "Vano6": ("vano", 223, 152, 8), "Vano33": ("vano", 214, 152, 8), "Targa5": ("crema", 250, 54, 6, 2, .15), "Targa6": ("crema", 215, 54, 6, 2, .15), "Targa33": ("crema", 206, 54, 6, 2, .15),
     "Nero": ("nero", 824, 966, 18, 4, .45), "NeroTitolo": ("crema", 400, 92, 8, 4, .2), "NeroVano": ("nero_vano", 362, 176, 10), "NeroTarga": ("crema", 350, 72, 8, 2, .15), "NeroPiccolo": ("nero_vano", 176, 96, 10), "NeroMerce": ("nero_vano", 176, 136, 10), "NeroNome": ("crema", 176, 74, 8, 0, .15), "Acciaio": ("acciaio", 736, 96, 12, 4, .4)}
# strisce: stessa altezza, piu' larghezze; il gioco prende la piu' vicina e la adatta di poco
S = {"Avviso": ("crema", 64, 9, 2, .15, (300, 420, 560, 740, 940, 1150)), "Avviso2": ("crema", 104, 9, 4, .15, (420, 578, 760)), "Invito": ("petrolio", 54, 9, 0, .25, (180, 250, 340, 450, 600)), "Spendere": ("crema", 42, 6, 0, .08, (236, 290)),
     "Zona": ("crema", 62, 8, 0, .1, (300, 380, 470)), "Mano": ("crema", 46, 8, 0, .08, (292,)), "Cartellino": ("crema", 34, 6, 0, .05, (110, 150, 210, 290, 390))}
def ombra(i, giu=5, sfuma=5, forza=.6):
    t = Image.new("RGBA", (i.width + 2 * M, i.height + 2 * M)); a = Image.new("L", t.size); a.paste(i.getchannel("A"), (M, M + giu)); a = a.filter(ImageFilter.GaussianBlur(sfuma)).point(lambda v: int(v * forza)); t.putalpha(a); t.alpha_composite(i, (M, M)); return t
def pieno(i):     # sotto l'alfa zero il colore resta quello del bordo: niente aloni quando il motore sfuma
    a = np.asarray(i).copy(); v = a[..., 3] == 0; a[v, :3] = 0; return Image.fromarray(a)
def scrivi(nome, i, om): pieno(ombra(i) if om else i).save(FUORI / f"T_Ui_{nome}.png")
righe = []
for n, v in L.items():
    i = Image.open(pezzi.FUORI / lastra(*v)).convert("RGBA"); om = "vano" not in v[0]; scrivi(n, i, om); righe.append((n, v[1], v[2], M if om else 0, ""))
for n, (t, h, r, viti, us, larghe) in S.items():
    for w in larghe: c = f"{n}_{'L' if w > 1000 else ''}{w}"; scrivi(c, Image.open(pezzi.FUORI / lastra(t, w, h, r, viti, us)).convert("RGBA"), True); righe.append((c, w, h, M, n))   # "_1150" in fondo al nome, per Unreal, e' una tessera UDIM: si mette la L
# i disegni: goccia, lucchetto, spina, freccia, alone, pulsante. Il doppio della misura
GOC = "M50 2 C58 26 88 52 88 82 A38 38 0 0 1 12 82 C12 52 42 26 50 2Z"
def goccia(bordo): return f'<path d="{GOC}" fill="#0c2226" stroke="{bordo}" stroke-width="9"/>'
D = {"GocciaVuota": (120, 142, f'<g transform="translate(10 10)">{goccia(C["crema"])}</g>'), "GocciaSete": (120, 142, f'<g transform="translate(10 10)">{goccia(C["allarme"])}</g>'),
     "GocciaPiena": (120, 142, f'<g transform="translate(10 10)"><path d="{GOC}" fill="{C["acqua"]}" transform="translate(3 4.6) scale(.94)"/></g>'),
     "GocciaLuce": (120, 142, '<g transform="translate(10 10)"><path d="M26 84 q2 18 14 24" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".55"/><path d="M14 92 h15" stroke="#fff" stroke-width="3" opacity=".9"/></g>'),
     "Lucchetto": (40, 48, '<path d="M10 22 V14 a10 10 0 0 1 20 0 V22" fill="none" stroke="#b9b2a4" stroke-width="5"/><rect x="4" y="20" width="32" height="25" rx="4" fill="#8b7f6c" stroke="#2a211b" stroke-width="2.5"/><circle cx="20" cy="31" r="4" fill="#2a211b"/>'),
     "Spina": (18, 30, f'<path d="M3.6 28.8 Q3 10.5 16.5 1.2 Q12.6 16.5 7.8 29.4Z" fill="#efe3c4" stroke="{C["inchiostro"]}" stroke-width="1.6"/>'),
     "Freccia": (40, 50, '<path d="M4 3 L4 38 L13 30 L20 46 L27 43 L20 27 L33 27Z" fill="#fff" stroke="#111" stroke-width="3" stroke-linejoin="round"/>'),
     "Alone": (128, 128, '<defs><radialGradient id="a"><stop offset="0" stop-color="#ffe9b0" stop-opacity=".5"/><stop offset="1" stop-color="#ffe9b0" stop-opacity=".06"/></radialGradient></defs><rect width="128" height="128" fill="url(#a)"/>'),
     "Luce": (64, 64, '<defs><radialGradient id="a"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><circle cx="32" cy="32" r="32" fill="url(#a)"/>'),
     "Rullo": (30, 46, '<defs><linearGradient id="a" x2="0" y2="1"><stop offset="0" stop-color="#a99f8a"/><stop offset=".28" stop-color="#f3ead6"/><stop offset=".7" stop-color="#f3ead6"/><stop offset="1" stop-color="#978c77"/></linearGradient></defs><rect width="30" height="46" rx="3" fill="url(#a)"/>'),
     "Compra": (222, 82, '<defs><linearGradient id="a" x2="0" y2="1"><stop offset="0" stop-color="#f6ecd6"/><stop offset="1" stop-color="#cbbb98"/></linearGradient></defs><rect x="8" y="12" width="206" height="62" rx="9" fill="#6e5e47"/><rect x="8" y="8" width="206" height="62" rx="9" fill="url(#a)"/>')}
for n, (w, h, s) in D.items():
    f = QUI / f"_{n}.html"; f.write_text(f'<style>*{{margin:0}}body{{background:transparent;overflow:hidden}}</style><svg width="{2*w}" height="{2*h}" viewBox="0 0 {w} {h}">{s}</svg>', encoding="utf-8"); o = QUI / f"_{n}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", f"--window-size={max(2*w,500)},{max(2*h,400)}", f"--screenshot={o}", f.as_uri()], capture_output=True, timeout=60)
    pieno(Image.open(o).convert("RGBA").crop((0, 0, 2 * w, 2 * h))).save(FUORI / f"T_Ui_{n}.png"); f.unlink(); o.unlink(); righe.append((n, w, h, 0, ""))
# figurine che al gioco mancano: gli oggetti veri fotografati da ../icone.py, un po' piu' chiari come quelle che ci sono gia'
for n in ("aspiraspine", "borraccia", "coltellino", "decespugliatore", "epilatore", "motosega", "nastro", "pettine", "pinza", "rasoio", "rullo", "sega"):
    i = Image.open(QUI.parent / f"icone/{n}.png").convert("RGBA").resize((256, 256), Image.LANCZOS); a = i.getchannel("A"); i = ImageEnhance.Brightness(i.convert("RGB")).enhance(1.22).convert("RGBA"); i.putalpha(a); pieno(i).save(FUORI.parent / f"T_Icona_{n}.png")
(CPP / "Pezzi.inl").write_text("// Scritto da 07_progetti/ui/gioco/pezzi_gioco.py: nome, larghezza, altezza (px a 1080p), aria per l'ombra, famiglia di strisce\n" + "\n".join(f'{{ TEXT("{n}"), {w}.f, {h}.f, {m}.f, TEXT("{s}") }},' for n, w, h, m, s in righe) + "\n", encoding="utf-8-sig", newline="\n")
T = json.loads((G / "00_design/testi_oggetti.json").read_text(encoding="utf-8"))["testi"]
assert all(len(r) <= 40 for v in T.values() for r in v)
(CPP / "TestiOggetti.inl").write_text("// Scritto da 07_progetti/ui/gioco/pezzi_gioco.py da 00_design/testi_oggetti.json: i testi si cambiano la'\n" + "\n".join(f'{{ TEXT("{k}"), TEXT("{a}"), TEXT("{b}") }},' for k, (a, b) in T.items()) + "\n", encoding="utf-8-sig", newline="\n")
print(len(righe), "pezzi,", len(T), "testi;", round(sum(f.stat().st_size for f in FUORI.glob("*.png")) / 1e6, 1), "MB di PNG")
