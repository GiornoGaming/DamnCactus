"""Foglio unico: tre direzioni in colonna, cinque elementi in riga. python foglio.py"""
import subprocess
from pathlib import Path
QUI = Path(__file__).resolve().parent; D = QUI.parents[2] / "01_concept/ui/interfaccia"
TESTI = {"A": ("Lo scaffale", "Un pezzo della macchinetta avvitato allo schermo. È la più vicina al gioco, ma in gioco è la più ingombrante.", "copre il 9%"),
 "B": ("Le targhette", "Solo cartellini crema e caselle scure. In gioco copre quanto oggi. L'inventario sale dalla barra e il deserto resta in vista.", "copre il 4%, come oggi"),
 "C": ("La cassetta degli attrezzi", "L'acqua sta in due tubi di vetro collegati: F la passa dalla riserva a te. L'inventario è una cassetta aperta, la barra è il coperchio.", "copre il 7%")}
RIGHE = [("hud", "In gioco: sete, riserva, barra", 523), ("stati", "I gradini della sete e i recipienti", 271), ("inv", "Inventario: il nastro va dalla scorta al posto 3", 523), ("ven", "Il venditore: contenitori pagati in acqua", 523)]
h = f"""<!DOCTYPE html><meta charset=utf-8><style>@font-face{{font-family:R;src:url(../../../../../_libreria/font/Roboto-BoldCondensed.ttf)}}*{{margin:0;box-sizing:border-box}}
body{{width:2910px;background:#12201f;font-family:R;color:#f2e6cf;padding:36px 30px;display:grid;grid-template-columns:repeat(3,930px);column-gap:30px;align-content:start}}
.c{{height:150px}}.c b{{font-size:58px;line-height:1}}.c i{{font-style:normal;float:right;font-size:28px;margin-top:20px;color:#72cbff}}.c p{{font-size:28px;line-height:1.25;margin-top:12px}}.r{{grid-column:1/4;font-size:32px;padding:22px 0 10px;color:#efe3ca}}img{{width:930px;display:block;border-radius:6px}}</style>"""
h += "".join(f'<div class=c><b>{k}. {n}</b><i>{c}</i><p>{t}</p></div>' for k, (n, t, c) in TESTI.items())
for r, nome, _ in RIGHE: h += f'<div class=r>{nome}</div>' + "".join(f'<img src="{(D / f"interfaccia_{k}_{r}_it01.png").as_uri()}">' for k in "ABC")
(QUI / "html/foglio.html").write_text(h, encoding="utf-8"); alto = 72 + 150 + sum(a for *_, a in RIGHE) + 4 * 70; u = QUI / "foglio.png"
subprocess.run(["C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", f"--user-data-dir={Path.home()}/AppData/Local/Temp/ui_foglio", "--allow-file-access-from-files", "--hide-scrollbars", f"--window-size=2910,{alto}", "--virtual-time-budget=6000", f"--screenshot={u}", (QUI / "html/foglio.html").as_uri()], capture_output=True, timeout=90)
from PIL import Image
Image.open(u).convert("RGB").save(D / "foglio_interfaccia_it01.jpg", quality=92); u.unlink(); print(alto)
