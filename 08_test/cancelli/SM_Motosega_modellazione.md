# Esito del cancello: SM_Motosega, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 17:55.

| | |
|---|---|
| **Asset** | SM_Motosega |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Motosega.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Motosega.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/motosega/SM_Motosega.fbx | script (cancello.ps1) | 633340 byte, 2026-12-26 17:55 | sì |
| Nome senza spazi, accenti, caratteri speciali: motosega_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): motosega_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/motosega/motosega_v001_uv.blend | script (cancello.ps1) | 756366 byte, 2026-12-26 17:55 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 17:55, blend 2026-12-26 17:55 | sì |
| Quota di facce a quad (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0.734 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (motosega_v001_uv.blend) | script (controlli/mesh.py) | 29958 (soglia: <= 29958) | sì |
| Oggetti con scala diversa da 1 (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (motosega_v001_uv.blend) | script (controlli/mesh.py) | 0.7016 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (motosega_v001_uv.blend) | script (controlli/mesh.py) | 25 (soglia: origine: base, entro 0.005 m) [scocca, carter, fianco, viti_dietro, ...] | no (avviso) |
| Quota di facce a quad (SM_Motosega.fbx) | script (controlli/mesh.py) | 0.8122 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Motosega.fbx) | script (controlli/mesh.py) | 21562 (soglia: <= 29958) | sì |
| Oggetti con scala diversa da 1 (SM_Motosega.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Motosega] | no (avviso) |
| Lato maggiore (m) (SM_Motosega.fbx) | script (controlli/mesh.py) | 0.69 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Motosega.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Motosega_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Motosega_modellazione_mesh_fbx.json`
