# Esito del cancello: SM_Pinzette, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 13:50.

| | |
|---|---|
| **Asset** | SM_Pinzette |
| **Passaggio** | modellazione |
| **Data** | 2026-12-26 |
| **Esito** | verde sui controlli eseguiti; 6 voci non verificate, elencate sotto; 2 avvisi |
| **Giri di correzione** | 1 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Pinzette.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Pinzette.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/pinzette/SM_Pinzette.fbx | script (cancello.ps1) | 22764 byte, 2026-12-26 13:50 | sì |
| Nome senza spazi, accenti, caratteri speciali: pinzette_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): pinzette_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/pinzette/pinzette_v001_uv.blend | script (cancello.ps1) | 217740 byte, 2026-12-26 13:43 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 13:50, blend 2026-12-26 13:43 | sì |
| Quota di facce a quad (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0.7528 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 5020 (soglia: <= 5020) | sì |
| Oggetti con scala diversa da 1 (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0.1702 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (pinzette_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Quota di facce a quad (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0.7857 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Pinzette.fbx) | script (controlli/mesh.py) | 100 (soglia: <= 5020) | sì |
| Oggetti con scala diversa da 1 (SM_Pinzette.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Pinzette] | no (avviso) |
| Lato maggiore (m) (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0.0218 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Pinzette.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |
| Tre FBX rimontati | a mano | scarto 0 mm | sì |
| Bracci che si chiudono senza urti | a mano | 2,4 gradi l'uno | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Pinzette_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Pinzette_modellazione_mesh_fbx.json`
