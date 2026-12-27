# Esito del cancello: SM_Sega, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 13:50.

| | |
|---|---|
| **Asset** | SM_Sega |
| **Passaggio** | modellazione |
| **Data** | 2026-12-26 |
| **Esito** | verde sui controlli eseguiti; 6 voci non verificate, elencate sotto; 3 avvisi |
| **Giri di correzione** | 1 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Sega.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Sega.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/sega/SM_Sega.fbx | script (cancello.ps1) | 128412 byte, 2026-12-26 13:49 | sì |
| Nome senza spazi, accenti, caratteri speciali: sega_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): sega_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 07_progetti/blender/sega/sega_v001.blend | script (cancello.ps1) | 197701 byte, 2026-12-26 13:43 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 13:49, blend 2026-12-26 13:43 | sì |
| Quota di facce a quad (sega_v001.blend) | script (controlli/mesh.py) | 0.0 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (sega_v001.blend) | script (controlli/mesh.py) | 1724 (soglia: 0) [sega] | no (avviso) |
| Spigoli sciolti (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (sega_v001.blend) | script (controlli/mesh.py) | 2548 (soglia: <= 2548) | sì |
| Oggetti con scala diversa da 1 (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (sega_v001.blend) | script (controlli/mesh.py) | 0.7596 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (sega_v001.blend) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Quota di facce a quad (SM_Sega.fbx) | script (controlli/mesh.py) | 0.0 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Sega.fbx) | script (controlli/mesh.py) | 1724 (soglia: 0) [SM_Sega] | no (avviso) |
| Spigoli sciolti (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Sega.fbx) | script (controlli/mesh.py) | 2548 (soglia: <= 2548) | sì |
| Oggetti con scala diversa da 1 (SM_Sega.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Sega] | no (avviso) |
| Lato maggiore (m) (SM_Sega.fbx) | script (controlli/mesh.py) | 0.7596 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Sega.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Sega_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Sega_modellazione_mesh_fbx.json`
