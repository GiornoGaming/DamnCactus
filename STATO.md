# DamnCactus — Stato

Aggiornato: 2026-12-22

Una pagina sola: dove siamo. Si aggiorna quando un cancello si chiude, non a fine chat. La storia va in `DIARIO.md`, i motivi in `00_design/DECISIONI.md`.

| | |
|---|---|
| **Fase** | Concept |
| **Ultimo approvato** | tutti i concept: scena chiave C e le otto immagini del giro 2 |
| **Prossimo** | prototipo a blocchi grigi in una chat separata: provare il gesto della spina (`00_design/GDD.md`, "Togliere una spina") |
| **In corso** | niente |

## Aspettano l'utente
- Avviare la chat del prototipo.
- Due domande per la chat: cactus guardiani e nomi (`00_design/VOTO_CHAT.md`).

## Provvisorio
Cose accettate per andare avanti, da sostituire prima della qualità finale.

_niente_

## Asset

| Asset | Livello | Passaggio | Stato |
|---|---|---|---|
| `AMB_Deserto` Deserto, scena chiave | principale | concept | approvato |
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
