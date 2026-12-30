# Concept dell'interfaccia (2026-12-30)
Bozze gratuite in HTML sopra foto vere del gioco. Nessun generatore, nessun credito.
- `sfondi.py`: foto di `08_test/screenshot` senza l'interfaccia di oggi, in `sfondi/`.
- `pezzi.py`: smalto petrolio, targhetta crema, acciaio, nero, vano, stoffa, a misura, in `pezzi/`.
- `costruisci.py [A_hud B_ven ...]`: le dodici schermate a 1920 x 1080, in `01_concept/ui/interfaccia/`.
- `foglio.py`: il foglio unico `foglio_interfaccia_it01.jpg`.
Ordine: sfondi, costruisci, foglio. Un nuovo giro cambia `it01` in `it02`.

**Scelta dell'utente, 2026-12-30: A, lo scaffale.** Colori e misure in `../stile_scaffale.json`; `tavola.py` disegna i pezzi con i loro stati (`interfaccia_A_tavola_it01.png`). `costruisci.py A_piccola` è la versione in gioco all'85%.
- `macchinetta.py`: macchinetta aperta con il cartellino (testi da `00_design/testi_oggetti.json`), misura delle righe e foglio dei 17 testi.
- `resto.py`: contatore, da spendere, premio, rametto, avvisi, inviti, aiuti, svenimento; stampa quanto schermo è coperto.
