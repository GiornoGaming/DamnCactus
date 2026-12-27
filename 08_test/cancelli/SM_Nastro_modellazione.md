# Esito del cancello: SM_Nastro, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 14:19.

| | |
|---|---|
| **Asset** | SM_Nastro |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Nastro.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Nastro.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/nastro/SM_Nastro.fbx | script (cancello.ps1) | 117292 byte, 2026-12-26 14:18 | sì |
| Nome senza spazi, accenti, caratteri speciali: nastro_v001_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): nastro_v001_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/nastro/nastro_v001_uv.blend | script (cancello.ps1) | 254125 byte, 2026-12-26 14:01 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 14:18, blend 2026-12-26 14:01 | sì |
| Quota di facce a quad (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0.8653 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (nastro_v001_uv.blend) | script (controlli/mesh.py) | 6232 (soglia: <= 6232) | sì |
| Oggetti con scala diversa da 1 (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (nastro_v001_uv.blend) | script (controlli/mesh.py) | 0.1795 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (nastro_v001_uv.blend) | script (controlli/mesh.py) | 3 (soglia: origine: base, entro 0.005 m) [anima, lembo, spine] | no (avviso) |
| Quota di facce a quad (SM_Nastro.fbx) | script (controlli/mesh.py) | 1.0 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Nastro.fbx) | script (controlli/mesh.py) | 3584 (soglia: <= 6232) | sì |
| Oggetti con scala diversa da 1 (SM_Nastro.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Nastro] | no (avviso) |
| Lato maggiore (m) (SM_Nastro.fbx) | script (controlli/mesh.py) | 0.1346 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Nastro.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |
| Tre FBX rimontati | a mano | scarto 0 mm | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Nastro_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Nastro_modellazione_mesh_fbx.json`
