# Esito del cancello: SM_Sacchetto, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-30 21:19.

| | |
|---|---|
| **Asset** | SM_Sacchetto |
| **Passaggio** | modellazione |
| **Data** | 2026-12-30 |
| **Esito** | verde sui controlli eseguiti; 6 voci non verificate, elencate sotto; 1 avvisi |
| **Giri di correzione** | 1 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Sacchetto.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Sacchetto.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/sacchetto/SM_Sacchetto.fbx | script (cancello.ps1) | 468108 byte, 2026-12-30 21:16 | sì |
| Nome senza spazi, accenti, caratteri speciali: sacchetto_leggero_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): sacchetto_leggero_v001.blend | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 07_progetti/blender/sacchetto/sacchetto_leggero_v001.blend | script (cancello.ps1) | 46984475 byte, 2026-12-30 20:39 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-30 21:16, blend 2026-12-30 20:39 | sì |
| Quota di facce a quad (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0.0 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 12000 (soglia: <= 12000) | sì |
| Oggetti con scala diversa da 1 (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 1.1582 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (sacchetto_leggero_v001.blend) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Quota di facce a quad (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0.0 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 12000 (soglia: <= 12000) | sì |
| Oggetti con scala diversa da 1 (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Sacchetto] | no (avviso) |
| Lato maggiore (m) (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0.3477 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Sacchetto.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Sacchetto_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Sacchetto_modellazione_mesh_fbx.json`

## Note
ok dell utente su modello e texture il 2026-12-30
