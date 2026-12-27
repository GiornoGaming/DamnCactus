# Esito del cancello: SM_Pinza, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 14:19.

| | |
|---|---|
| **Asset** | SM_Pinza |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Pinza.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Pinza.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/pinza/SM_Pinza.fbx | script (cancello.ps1) | 27212 byte, 2026-12-26 14:18 | sì |
| Nome senza spazi, accenti, caratteri speciali: pinza_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): pinza_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/pinza/pinza_v001_uv.blend | script (cancello.ps1) | 200916 byte, 2026-12-26 14:01 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 14:18, blend 2026-12-26 14:01 | sì |
| Quota di facce a quad (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0.915 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (pinza_v001_uv.blend) | script (controlli/mesh.py) | 4868 (soglia: <= 4868) | sì |
| Oggetti con scala diversa da 1 (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (pinza_v001_uv.blend) | script (controlli/mesh.py) | 0.3002 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (pinza_v001_uv.blend) | script (controlli/mesh.py) | 8 (soglia: origine: base, entro 0.005 m) [braccio_dx, guancia_dx, rivetto_dx_1, rivetto_dx_2, ...] | no (avviso) |
| Quota di facce a quad (SM_Pinza.fbx) | script (controlli/mesh.py) | 0.9452 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Pinza.fbx) | script (controlli/mesh.py) | 284 (soglia: <= 4868) | sì |
| Oggetti con scala diversa da 1 (SM_Pinza.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Pinza] | no (avviso) |
| Lato maggiore (m) (SM_Pinza.fbx) | script (controlli/mesh.py) | 0.0376 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Pinza.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |
| Tre FBX rimontati | a mano | scarto 0 mm | sì |
| Bracci che si chiudono senza urti | a mano | 3,4 gradi l'uno | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Pinza_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Pinza_modellazione_mesh_fbx.json`
