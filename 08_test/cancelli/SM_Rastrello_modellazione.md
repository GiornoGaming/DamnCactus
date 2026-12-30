# Esito del cancello: SM_Rastrello, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-30 21:20.

| | |
|---|---|
| **Asset** | SM_Rastrello |
| **Passaggio** | modellazione |
| **Data** | 2026-12-30 |
| **Esito** | verde sui controlli eseguiti; 6 voci non verificate, elencate sotto; 3 avvisi |
| **Giri di correzione** | 2 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Rastrello.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Rastrello.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/rastrello/SM_Rastrello.fbx | script (cancello.ps1) | 304348 byte, 2026-12-30 21:16 | sì |
| Nome senza spazi, accenti, caratteri speciali: rastrello_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): rastrello_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/rastrello/rastrello_v001_uv.blend | script (cancello.ps1) | 313316 byte, 2026-12-30 21:02 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-30 21:16, blend 2026-12-30 21:02 | sì |
| Quota di facce a quad (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0.8701 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 8836 (soglia: <= 8900) | sì |
| Oggetti con scala diversa da 1 (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 1.363 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (rastrello_v001_uv.blend) | script (controlli/mesh.py) | 20 (soglia: origine: base, entro 0.005 m) [manico_alto, nastro_0, nastro_1, nastro_2, ...] | no (avviso) |
| Quota di facce a quad (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0.8701 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Rastrello.fbx) | script (controlli/mesh.py) | 8836 (soglia: <= 8900) | sì |
| Oggetti con scala diversa da 1 (SM_Rastrello.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Rastrello] | no (avviso) |
| Lato maggiore (m) (SM_Rastrello.fbx) | script (controlli/mesh.py) | 1.363 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Rastrello.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Rastrello_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Rastrello_modellazione_mesh_fbx.json`

## Note
ok dell utente su modello e texture il 2026-12-30; giro 1 rosso perche guardava una bozza
