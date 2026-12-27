# Esito del cancello: SM_Epilatore, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 16:22.

| | |
|---|---|
| **Asset** | SM_Epilatore |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Epilatore.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Epilatore.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/epilatore/SM_Epilatore.fbx | script (cancello.ps1) | 162028 byte, 2026-12-26 16:22 | sì |
| Nome senza spazi, accenti, caratteri speciali: epilatore_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): epilatore_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/epilatore/epilatore_v001_uv.blend | script (cancello.ps1) | 324558 byte, 2026-12-26 14:36 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 16:22, blend 2026-12-26 14:36 | sì |
| Quota di facce a quad (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0.7779 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 10372 (soglia: <= 10372) | sì |
| Oggetti con scala diversa da 1 (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 0.1376 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (epilatore_v001_uv.blend) | script (controlli/mesh.py) | 9 (soglia: origine: base, entro 0.005 m) [mezzaluna, anello, pulsante, perno, ...] | no (avviso) |
| Quota di facce a quad (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0.8435 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Epilatore.fbx) | script (controlli/mesh.py) | 4760 (soglia: <= 10372) | sì |
| Oggetti con scala diversa da 1 (SM_Epilatore.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Epilatore] | no (avviso) |
| Lato maggiore (m) (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0.136 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Epilatore.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat, per il momento | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Epilatore_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Epilatore_modellazione_mesh_fbx.json`
