# L'interfaccia nel gioco: lo scaffale, versione compatta (2026-12-30)
1. `pezzi_gioco.py` disegna i pezzi (65) e le figurine degli attrezzi (12) in `03_texture/interfaccia/`, e scrive `Pezzi.inl` e `TestiOggetti.inl` fra i sorgenti del gioco. I testi vengono da `00_design/testi_oggetti.json`. Con `--qui` li scrive in questa cartella.
2. `07_progetti/unreal/script/lancia_editor.ps1 -Script importa_interfaccia.py` porta le immagini in `/Game/DamnCactus/Interfaccia` (`-Solo NeroNome,secchio` per portarne solo alcune).
3. Si compila. Nei sorgenti: `Scaffale.cpp` disegna, `Inventario.cpp` è l'inventario (tasto I) con la prova, `Commercio.cpp` dà la riga di stato del cartellino, `Bottega.cpp` il venditore.
4. `_tools/prova-gioco.ps1 -Gioco DamnCactus -Risoluzione 1920x1080 -Extra '-ProvaInterfaccia'` passa per tutte le schermate: foto ed esito in `08_test/screenshot/interfaccia/`.

- Misure in punti su 1080 di altezza; i gruppi fissi sono all'85% (`Scaffale::Piccola`).
- Il carattere è Roboto Bold Condensed, già dentro Unreal: nel gioco non c'è nessun file di carattere.
- Mai un nome che finisce con quattro cifre (`_1150`): Unreal lo legge come tessera UDIM e lo taglia.
- `figurine_raccolta.py` ridisegna la borraccia piatta: dopo averlo lanciato si rilancia `pezzi_gioco.py`.
