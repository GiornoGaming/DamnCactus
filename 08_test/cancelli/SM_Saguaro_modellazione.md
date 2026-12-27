# Esito del cancello: SM_Saguaro, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 19:06.

| | |
|---|---|
| **Asset** | SM_Saguaro |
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
| Nome senza spazi, accenti, caratteri speciali: SM_Saguaro_Ceppo.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Saguaro_Ceppo.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Saguaro_Ceppo.fbx | script (cancello.ps1) | 189580 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Saguaro_Ferita.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Saguaro_Ferita.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Saguaro_Ferita.fbx | script (cancello.ps1) | 23820 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Saguaro_Fusto.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Saguaro_Fusto.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Saguaro_Fusto.fbx | script (cancello.ps1) | 997100 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Saguaro_Grande.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Saguaro_Grande.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Saguaro_Grande.fbx | script (cancello.ps1) | 445676 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Saguaro_Medio.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Saguaro_Medio.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Saguaro_Medio.fbx | script (cancello.ps1) | 358220 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Saguaro_Piccolo.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Saguaro_Piccolo.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Saguaro_Piccolo.fbx | script (cancello.ps1) | 303580 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Ciuffo12_A.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Ciuffo12_A.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Ciuffo12_A.fbx | script (cancello.ps1) | 20620 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Ciuffo12_B.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Ciuffo12_B.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Ciuffo12_B.fbx | script (cancello.ps1) | 20620 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Ciuffo12_C.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Ciuffo12_C.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/cactus/SM_Ciuffo12_C.fbx | script (cancello.ps1) | 20604 byte, 2026-12-26 19:05 | sì |
| Nome senza spazi, accenti, caratteri speciali: cactus_saguaro_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): cactus_saguaro_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 07_progetti/blender/cactus/cactus_saguaro_v001.blend | script (cancello.ps1) | 4344390 byte, 2026-12-26 19:05 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 19:05, blend 2026-12-26 19:05 | sì |
| Quota di facce a quad (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0.8084 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 4200 (soglia: 0) [A_fusto] | no (avviso) |
| Spigoli sciolti (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 39648 (soglia: <= 39648) | sì |
| Oggetti con scala diversa da 1 (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 2.6357 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (cactus_saguaro_v001.blend) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Quota di facce a quad (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0.8274 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 664 (soglia: 0) [SM_Saguaro_Ceppo] | no (avviso) |
| Spigoli sciolti (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 7032 (soglia: <= 39648) | sì |
| Oggetti con scala diversa da 1 (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Saguaro_Ceppo] | no (avviso) |
| Lato maggiore (m) (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0.54 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Saguaro_Ceppo.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: libera, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Saguaro_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Saguaro_modellazione_mesh_fbx.json`
