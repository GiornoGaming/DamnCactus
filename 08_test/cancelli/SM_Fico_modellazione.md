# Esito del cancello: SM_Fico, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 18:38.

| | |
|---|---|
| **Asset** | SM_Fico |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Fico_Base.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Fico_Base.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Fico_Base.fbx | script (cancello.ps1) | 414924 byte, 2026-12-26 18:37 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Fico_Grande.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Fico_Grande.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Fico_Grande.fbx | script (cancello.ps1) | 306124 byte, 2026-12-26 18:37 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Fico_Media.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Fico_Media.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Fico_Media.fbx | script (cancello.ps1) | 202236 byte, 2026-12-26 18:37 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Fico_Piccola.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Fico_Piccola.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Fico_Piccola.fbx | script (cancello.ps1) | 107836 byte, 2026-12-26 18:37 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Fico_Tagliata.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Fico_Tagliata.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Fico_Tagliata.fbx | script (cancello.ps1) | 169900 byte, 2026-12-26 18:37 | sì |
| Nome senza spazi, accenti, caratteri speciali: cactus_fico_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): cactus_fico_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 07_progetti/blender/cactus/cactus_fico_v001.blend | script (cancello.ps1) | 3043956 byte, 2026-12-26 18:35 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 18:37, blend 2026-12-26 18:35 | sì |
| Quota di facce a quad (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0.8269 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (cactus_fico_v001.blend) | script (controlli/mesh.py) | 1440 (soglia: 0) [A_base] | no (avviso) |
| Spigoli sciolti (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (cactus_fico_v001.blend) | script (controlli/mesh.py) | 17056 (soglia: <= 17056) | sì |
| Oggetti con scala diversa da 1 (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0.6682 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (cactus_fico_v001.blend) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Quota di facce a quad (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0.8269 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 1440 (soglia: 0) [SM_Fico_Base] | no (avviso) |
| Spigoli sciolti (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 17056 (soglia: <= 17056) | sì |
| Oggetti con scala diversa da 1 (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Fico_Base] | no (avviso) |
| Lato maggiore (m) (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0.6682 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Fico_Base.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Fico_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Fico_modellazione_mesh_fbx.json`
