# DamnCactus — Stato

Aggiornato: 2026-12-24

Una pagina sola: dove siamo. Si aggiorna quando un cancello si chiude, non a fine chat. La storia va in `DIARIO.md`, i motivi in `00_design/DECISIONI.md`.

| | |
|---|---|
| **Fase** | Prototipo, con i primi due pezzi veri: cactus a uovo e mano |
| **Ultimo approvato** | cactus a botte (forma e colori) e mano (forma), il 2026-12-24 |
| **Prossimo** | giudizio dell'utente giocando sulle seconde correzioni del 2026-12-24 (forma, grandezza, spine chiare e scure, mano, catena); poi la cannuccia |
| **In corso** | cactus a uovo e mano rimodellata nel gioco, da giudicare; quindici pezzi gratuiti scaricati in `_inbox/scaricati/`, da adattare |

## Da qui si riparte
1. **Mano** (`07_progetti/blender/mano/`): scultura `mano_v010.blend` (nocche che nascono dal dorso, unghie rifatte, pollice già girato nel modello), gesti in `mano_raccolta_v003.blend` (`anima_raccolta.py`), pelle e graffi da `pelle_mano.py`, versione per il gioco in `mano_unreal_v003.blend`: 52.878 triangoli, sei gesti (attesa, prende, tira, strappa, getta, si punge). Nel gioco la mano resta dritta: gira (fino a 48 gradi nelle prove, sulle spine del lato sinistro) e scivola verso la punta della spina solo se entrerebbe nel cactus o nella sabbia (`Scansa`). Nelle prove il punto peggiore entra ancora di 1,5 cm, e qualche punta di spina spunta dalle dita. La catena è calcolata nel codice (`MuoviCatena`): lenta, poca ampiezza, si ferma presto. Mancano le prese per gli attrezzi (manico, pugno).
2. **Venditore** (`07_progetti/blender/venditore/venditore_leggero.blend`): modello e texture fatti in Blender da script più Sculpt, 47.800 triangoli. Mani approvate dall'utente il 2026-12-24. Prima del rig: ok sul modello intero e controllo di mesh, mai lanciato.
3. **Pezzi scaricati** (`_inbox/scaricati/`, solo sul disco): adattare per primi sabbia, cannuccia e pinzette.
4. **Cactus** (`07_progetti/blender/cactus/`). Nel primo livello c'è quello a uovo (`crea_tondo.py`, `cactus_tondo_v002.blend`): forma del primo prototipo, si spina un rametto alla volta. Le spine chiare si prendono, quelle scure no (`M_SpinaDura`). Quello a botte (`crea_botte.py`) è pronto e resta per i livelli successivi: nel codice si sceglie con `Tipo`. Mancano le versioni leggere per la distanza.
5. **Da fare noi:** gli altri tre cactus della famiglia, macchinetta, pettine, rasoio, phon, epilatore, aspiraspine.
6. **Dune** scolpite in Unreal.
7. **Cannuccia**: primo oggetto della sopravvivenza, prossimo passo di gioco.

## Aspettano l'utente
- Giocare con il cactus a uovo e la mano rimodellata: forma, grandezza, spine chiare e scure, unghie, catena vanno bene?
- Guardare il venditore intero: modello e colori vanno bene?
- Comprare o no Stylized Desert Oasis su Fab.
- Due domande per la chat: cactus guardiani e nomi (`00_design/VOTO_CHAT.md`).

## Provvisorio
Cose accettate per andare avanti, da sostituire prima della qualità finale.

- Macchinetta e deserto del prototipo: forme semplici.
- Suoni del prototipo: sintetizzati da `07_progetti/unreal/script/suoni_segnaposto.py`.

## Asset

| Asset | Livello | Passaggio | Stato |
|---|---|---|---|
| `AMB_Deserto` Deserto, scena chiave | principale | concept | approvato |
| `SM_Mano` Mano, manetta e catena | principale | animazione | in attesa di ok |
| `SM_Cactus` Famiglia dei cactus | principale | texture | in lavoro |
| `SM_Macchinetta` Macchinetta | principale | concept | approvato |
| `SK_Venditore` Venditore | principale | texture | in attesa di ok |
| `SM_Attrezzi` Attrezzi | principale | concept | approvato |
| `SM_Ritrovamenti` Ritrovamenti di Konver | in serie | concept | approvato |
| `SK_Aiutanti` Aiutanti | principale | concept | approvato |
| `SK_Pericoli` Pericoli | principale | concept | approvato |
| `AMB_Finale` Finale con la mongolfiera | principale | concept | approvato |

Asset: il codice di `00_design/ASSET_LIST.md` tra apici inversi, poi il nome, es. `` `SM_Sedia` Sedia ``: la bacheca unisce le due liste su quel codice. Livello: contorno, principale, in serie. Passaggio: quello della catena in `../_docs/PIPELINE.md`. Stato: in lavoro, in attesa di ok, approvato, provvisorio, bocciato, superato (sostituito da un'altra versione: si dice da quale).

## Come si prova
`_tools\prova-gioco.ps1 -Gioco DamnCactus`

Comandi: WASD e mouse per girare, clic sul cactus, poi tieni premuto e rilascia nella zona chiara. A/D cambia rametto, Q la mano (anche esplorando), tasto destro esci, R fa ricrescere le spine, Tab apre i numeri del gesto e li salva.

Il progetto è in C++: alla prima apertura Unreal chiede di compilarlo, serve Visual Studio con gli strumenti per i giochi in C++.

Prova automatica: aggiungere `-Extra '-ProvaAuto'` (con `-ProvaBassa` in più, cactus nani per controllare la sabbia); esito e foto in `08_test/screenshot/prototipo_spina/`. Il livello si rifà con `07_progetti/unreal/script/crea_prototipo.py`; cactus e mano si riportano dentro con `importa_cactus_mano.py`, dopo i `prepara_unreal.py` delle cartelle Blender `cactus` e `mano`.
