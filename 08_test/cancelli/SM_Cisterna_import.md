# Esito del cancello: SM_Cisterna, import

Scritto da `_tools/cancello.ps1` il 2026-12-31 13:37.

| | |
|---|---|
| **Asset** | SM_Cisterna |
| **Passaggio** | import |
| **Data** | 2026-12-31 |
| **Esito** | verde sui controlli eseguiti; 5 voci non verificate, elencate sotto |
| **Giri di correzione** | 1 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Cisterna.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Cisterna.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cisterna/SM_Cisterna.fbx | script (cancello.ps1) | 897356 byte, 2026-12-31 13:26 | sì |
| Misure in Unreal uguali a Blender | a mano | coincidono al millimetro | sì |
| Ok dell utente su modello e texture | a mano | 2026-12-31 | sì |
| Colori sotto la luce del gioco | a mano | metallo schiarito nel materiale, foglio recipienti_nel_gioco.jpg | sì |
| Urti | a mano | un guscio semplice sul corpo, pezzi mobili liberi | sì |
| Parti mobili nel gioco | a mano | viste muoversi, nessuna compenetrazione misurata | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Asset segnato approvato in ASSET_LIST.md: nessuno script, e non registrato con -AMano.
- Dimensioni contro Blender: nessuno script, e non registrato con -AMano.
- Materiali assegnati: nessuno script, e non registrato con -AMano.
- Collisioni: nessuno script, e non registrato con -AMano.

## Allegati
Nessuno.

## Note
nel livello L_Vetrina
