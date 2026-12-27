# Esito del cancello: SM_Coltellino, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 18:04.

| | |
|---|---|
| **Asset** | SM_Coltellino |
| **Passaggio** | modellazione |
| **Data** | 2026-12-26 |
| **Esito** | verde sui controlli eseguiti; 6 voci non verificate, elencate sotto; 3 avvisi |
| **Giri di correzione** | 2 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Coltellino.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Coltellino.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/coltellino/SM_Coltellino.fbx | script (cancello.ps1) | 235292 byte, 2026-12-26 18:04 | sì |
| Nome senza spazi, accenti, caratteri speciali: coltellino_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): coltellino_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/coltellino/coltellino_v001_uv.blend | script (cancello.ps1) | 312945 byte, 2026-12-26 18:02 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 18:04, blend 2026-12-26 18:02 | sì |
| Quota di facce a quad (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0.7417 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 9130 (soglia: <= 9130) | sì |
| Oggetti con scala diversa da 1 (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 0.2499 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (coltellino_v001_uv.blend) | script (controlli/mesh.py) | 7 (soglia: origine: base, entro 0.005 m) [guancia_dav, ghiera_dav, rivetto_dav, guancia_die, ...] | no (avviso) |
| Quota di facce a quad (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0.7384 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Coltellino.fbx) | script (controlli/mesh.py) | 7736 (soglia: <= 9130) | sì |
| Oggetti con scala diversa da 1 (SM_Coltellino.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Coltellino] | no (avviso) |
| Lato maggiore (m) (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0.137 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Coltellino.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Coltellino_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Coltellino_modellazione_mesh_fbx.json`
