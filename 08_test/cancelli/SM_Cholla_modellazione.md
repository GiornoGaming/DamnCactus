# Esito del cancello: SM_Cholla, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 18:46.

| | |
|---|---|
| **Asset** | SM_Cholla |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Cholla_Tronco.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Cholla_Tronco.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Cholla_Tronco.fbx | script (cancello.ps1) | 463772 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Cholla_Lungo.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Cholla_Lungo.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Cholla_Lungo.fbx | script (cancello.ps1) | 286716 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Cholla_Medio.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Cholla_Medio.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Cholla_Medio.fbx | script (cancello.ps1) | 214892 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Cholla_Corto.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Cholla_Corto.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Cholla_Corto.fbx | script (cancello.ps1) | 159900 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Cholla_Ferita.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Cholla_Ferita.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Cholla_Ferita.fbx | script (cancello.ps1) | 21596 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Ciuffo_A.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Ciuffo_A.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Ciuffo_A.fbx | script (cancello.ps1) | 19036 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Ciuffo_B.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Ciuffo_B.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Ciuffo_B.fbx | script (cancello.ps1) | 19036 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Ciuffo_C.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Ciuffo_C.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Ciuffo_C.fbx | script (cancello.ps1) | 19020 byte, 2026-12-26 18:46 | sì |
| Nome senza spazi, accenti, caratteri speciali: cactus_cholla_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): cactus_cholla_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 07_progetti/blender/cactus/cactus_cholla_v001.blend | script (cancello.ps1) | 3199992 byte, 2026-12-26 18:44 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 18:46, blend 2026-12-26 18:44 | sì |
| Quota di facce a quad (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0.8315 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 1664 (soglia: 0) [A_t] | no (avviso) |
| Spigoli sciolti (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 19392 (soglia: <= 19392) | sì |
| Oggetti con scala diversa da 1 (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0.9852 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (cactus_cholla_v001.blend) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Quota di facce a quad (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0.8315 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 1664 (soglia: 0) [SM_Cholla_Tronco] | no (avviso) |
| Spigoli sciolti (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 19392 (soglia: <= 19392) | sì |
| Oggetti con scala diversa da 1 (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Cholla_Tronco] | no (avviso) |
| Lato maggiore (m) (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0.9852 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Cholla_Tronco.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Cholla_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Cholla_modellazione_mesh_fbx.json`
