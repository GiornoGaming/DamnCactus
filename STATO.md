# DamnCactus — Stato

Aggiornato: 2026-12-23

Una pagina sola: dove siamo. Si aggiorna quando un cancello si chiude, non a fine chat. La storia va in `DIARIO.md`, i motivi in `00_design/DECISIONI.md`.

| | |
|---|---|
| **Fase** | Prototipo a blocchi grigi |
| **Ultimo approvato** | tutti i concept: scena chiave C e le otto immagini del giro 2 |
| **Prossimo** | ok sulla forma della mano; poi versione leggera, texture e presa definitiva |
| **In corso** | mano, manetta e catena (versione 9); quindici pezzi gratuiti scaricati in `_inbox/scaricati/`, da adattare |

## Da qui si riparte
1. **Mano** (`07_progetti/blender/mano/mano_v009.blend`, script `crea_mano.py`): scultura con ossa e tre prese di prova (pinza, manico, pugno), controllo di mesh verde. Dopo l'ok sulla forma: versione leggera, texture, presa definitiva, poi Unreal al posto della mano a blocchi.
2. **Venditore:** preparare il disegno per Tripo e il conto dei crediti, chiedere l'ok all'utente, poi una sola prova. Se regge lo stile, stessa strada per i sei animali.
3. **Pezzi scaricati** (`_inbox/scaricati/`, solo sul disco): adattare per primi sabbia, cannuccia e pinzette.
4. **Da fare noi:** cactus tondo con le spine separate, macchinetta, pettine, rasoio, phon, epilatore, aspiraspine.
5. **Dune** scolpite in Unreal.

## Aspettano l'utente
- Guardare la mano: la forma va bene?
- Rigiocare la prova della spina con il clic sempre pronto.
- Comprare o no Stylized Desert Oasis su Fab.
- Due domande per la chat: cactus guardiani e nomi (`00_design/VOTO_CHAT.md`).

## Provvisorio
Cose accettate per andare avanti, da sostituire prima della qualità finale.

- Mano, cactus, macchinetta e deserto del prototipo: forme semplici.
- Suoni del prototipo: sintetizzati da `07_progetti/unreal/script/suoni_segnaposto.py`.

## Asset

| Asset | Livello | Passaggio | Stato |
|---|---|---|---|
| `AMB_Deserto` Deserto, scena chiave | principale | concept | approvato |
| `SM_Mano` Mano, manetta e catena | principale | modellazione | in attesa di ok |
| `SM_Cactus` Famiglia dei cactus | principale | concept | approvato |
| `SM_Macchinetta` Macchinetta | principale | concept | approvato |
| `SK_Venditore` Venditore | principale | concept | approvato |
| `SM_Attrezzi` Attrezzi | principale | concept | approvato |
| `SM_Ritrovamenti` Ritrovamenti di Konver | in serie | concept | approvato |
| `SK_Aiutanti` Aiutanti | principale | concept | approvato |
| `SK_Pericoli` Pericoli | principale | concept | approvato |
| `AMB_Finale` Finale con la mongolfiera | principale | concept | approvato |

Asset: il codice di `00_design/ASSET_LIST.md` tra apici inversi, poi il nome, es. `` `SM_Sedia` Sedia ``: la bacheca unisce le due liste su quel codice. Livello: contorno, principale, in serie. Passaggio: quello della catena in `../_docs/PIPELINE.md`. Stato: in lavoro, in attesa di ok, approvato, provvisorio, bocciato, superato (sostituito da un'altra versione: si dice da quale).

## Come si prova
`_tools\prova-gioco.ps1 -Gioco DamnCactus`

Comandi: WASD e mouse per girare, clic sul cactus, poi tieni premuto e rilascia nella zona chiara. A/D cambia ramo, Q la mano, tasto destro esci, R fa ricrescere le spine, Tab apre i numeri del gesto e li salva.

Il progetto è in C++: alla prima apertura Unreal chiede di compilarlo, serve Visual Studio con gli strumenti per i giochi in C++.

Prova automatica: aggiungere `-Extra '-ProvaAuto'`; esito e foto in `08_test/screenshot/prototipo_spina/`. Il livello si rifà con `07_progetti/unreal/script/crea_prototipo.py`.
