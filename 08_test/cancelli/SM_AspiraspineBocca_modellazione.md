# Esito del cancello: SM_AspiraspineBocca, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 18:14.

| | |
|---|---|
| **Asset** | SM_AspiraspineBocca |
| **Passaggio** | modellazione |
| **Data** | 2026-12-26 |
| **Esito** | verde sui controlli eseguiti; 6 voci non verificate, elencate sotto; 5 avvisi |
| **Giri di correzione** | 2 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_AspiraspineBocca.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_AspiraspineBocca.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/aspiraspine_bocca/SM_AspiraspineBocca.fbx | script (cancello.ps1) | 498076 byte, 2026-12-26 18:13 | sì |
| Nome senza spazi, accenti, caratteri speciali: bocca_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): bocca_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/aspiraspine_bocca/bocca_v001_uv.blend | script (cancello.ps1) | 675554 byte, 2026-12-26 18:14 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 18:13, blend 2026-12-26 18:14 | no (avviso) |
| Quota di facce a quad (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0.8452 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (bocca_v001_uv.blend) | script (controlli/mesh.py) | 26204 (soglia: <= 26204) | sì |
| Oggetti con scala diversa da 1 (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (bocca_v001_uv.blend) | script (controlli/mesh.py) | 0.6173 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (bocca_v001_uv.blend) | script (controlli/mesh.py) | 31 (soglia: origine: base, entro 0.005 m) [tubo, attacco, anello_attacco, collo, ...] | no (avviso) |
| Quota di facce a quad (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0.8679 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 16600 (soglia: <= 26204) | sì |
| Oggetti con scala diversa da 1 (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_AspiraspineBocca] | no (avviso) |
| Lato maggiore (m) (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 0.4205 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_AspiraspineBocca.fbx) | script (controlli/mesh.py) | 1 (soglia: origine: base, entro 0.005 m) [SM_AspiraspineBocca] | no (avviso) |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_AspiraspineBocca_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_AspiraspineBocca_modellazione_mesh_fbx.json`
