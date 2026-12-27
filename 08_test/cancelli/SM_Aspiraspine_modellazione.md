# Esito del cancello: SM_Aspiraspine, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 17:41.

| | |
|---|---|
| **Asset** | SM_Aspiraspine |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Aspiraspine.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Aspiraspine.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/aspiraspine/SM_Aspiraspine.fbx | script (cancello.ps1) | 841164 byte, 2026-12-26 17:41 | sì |
| Nome senza spazi, accenti, caratteri speciali: aspiraspine_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): aspiraspine_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/aspiraspine/aspiraspine_v001_uv.blend | script (cancello.ps1) | 865285 byte, 2026-12-26 17:41 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 17:41, blend 2026-12-26 17:41 | sì |
| Quota di facce a quad (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0.833 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 32194 (soglia: <= 32194) | sì |
| Oggetti con scala diversa da 1 (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 0.3194 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (aspiraspine_v001_uv.blend) | script (controlli/mesh.py) | 41 (soglia: origine: base, entro 0.005 m) [cassetta, cornice, sotto_filtro, filtro, ...] | no (avviso) |
| Quota di facce a quad (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0.8483 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 26506 (soglia: <= 32194) | sì |
| Oggetti con scala diversa da 1 (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Aspiraspine] | no (avviso) |
| Lato maggiore (m) (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0.3194 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Aspiraspine.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Aspiraspine_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Aspiraspine_modellazione_mesh_fbx.json`
