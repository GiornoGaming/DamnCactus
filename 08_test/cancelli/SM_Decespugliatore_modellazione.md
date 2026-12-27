# Esito del cancello: SM_Decespugliatore, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 18:29.

| | |
|---|---|
| **Asset** | SM_Decespugliatore |
| **Passaggio** | modellazione |
| **Data** | 2026-12-26 |
| **Esito** | verde sui controlli eseguiti; 6 voci non verificate, elencate sotto; 4 avvisi |
| **Giri di correzione** | 1 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Decespugliatore.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Decespugliatore.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/decespugliatore/SM_Decespugliatore.fbx | script (cancello.ps1) | 871420 byte, 2026-12-26 18:29 | sì |
| Nome senza spazi, accenti, caratteri speciali: decespugliatore_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): decespugliatore_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/decespugliatore/decespugliatore_v001_uv.blend | script (cancello.ps1) | 839103 byte, 2026-12-26 18:28 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 18:29, blend 2026-12-26 18:28 | sì |
| Quota di facce a quad (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0.8585 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 33966 (soglia: <= 33966) | sì |
| Oggetti con scala diversa da 1 (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 1.0759 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (decespugliatore_v001_uv.blend) | script (controlli/mesh.py) | 54 (soglia: origine: base, entro 0.005 m) [carter, campana, prese_aria, avviamento, ...] | no (avviso) |
| Quota di facce a quad (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0.8616 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 29366 (soglia: <= 33966) | sì |
| Oggetti con scala diversa da 1 (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Decespugliatore] | no (avviso) |
| Lato maggiore (m) (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 1.0004 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Decespugliatore.fbx) | script (controlli/mesh.py) | 1 (soglia: origine: base, entro 0.005 m) [SM_Decespugliatore] | no (avviso) |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Decespugliatore_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Decespugliatore_modellazione_mesh_fbx.json`
