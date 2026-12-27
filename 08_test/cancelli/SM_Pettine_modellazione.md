# Esito del cancello: SM_Pettine, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 14:19.

| | |
|---|---|
| **Asset** | SM_Pettine |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Pettine.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Pettine.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/pettine/SM_Pettine.fbx | script (cancello.ps1) | 109836 byte, 2026-12-26 14:18 | sì |
| Nome senza spazi, accenti, caratteri speciali: pettine_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): pettine_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/pettine/pettine_v001_uv.blend | script (cancello.ps1) | 169891 byte, 2026-12-26 14:01 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 14:18, blend 2026-12-26 14:01 | sì |
| Quota di facce a quad (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0.5825 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (pettine_v001_uv.blend) | script (controlli/mesh.py) | 2820 (soglia: <= 2820) | sì |
| Oggetti con scala diversa da 1 (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0.1996 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (pettine_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Quota di facce a quad (SM_Pettine.fbx) | script (controlli/mesh.py) | 0.5825 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Pettine.fbx) | script (controlli/mesh.py) | 2820 (soglia: <= 2820) | sì |
| Oggetti con scala diversa da 1 (SM_Pettine.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Pettine] | no (avviso) |
| Lato maggiore (m) (SM_Pettine.fbx) | script (controlli/mesh.py) | 0.1996 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Pettine.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Pettine_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Pettine_modellazione_mesh_fbx.json`
