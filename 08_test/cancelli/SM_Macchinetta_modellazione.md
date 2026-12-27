# Esito del cancello: SM_Macchinetta, modellazione

Scritto da `_tools/cancello.ps1` il 2026-12-26 13:36.

| | |
|---|---|
| **Asset** | SM_Macchinetta |
| **Passaggio** | modellazione |
| **Data** | 2026-12-26 |
| **Esito** | verde sui controlli eseguiti; 5 voci non verificate, elencate sotto; 3 avvisi |
| **Giri di correzione** | 1 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | 34 |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: SM_Macchinetta.fbx | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): SM_Macchinetta.fbx | script (controlli/nomi.ps1) | a posto | sì |
| File su disco: 02_modelli/props/macchinetta/SM_Macchinetta.fbx | script (cancello.ps1) | 544028 byte, 2026-12-26 13:36 | sì |
| Salvato dopo l'apertura del passaggio (2026-12-26 13:02): SM_Macchinetta.fbx | script (cancello.ps1) | 2026-12-26 13:36 | sì |
| Nome senza spazi, accenti, caratteri speciali: macchinetta_v002_uv.blend | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (lavoro): macchinetta_v002_uv.blend | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 07_progetti/blender/macchinetta/macchinetta_v002_uv.blend | script (cancello.ps1) | 1182327 byte, 2026-12-26 13:35 | sì |
| Salvato dopo l'apertura del passaggio (2026-12-26 13:02): macchinetta_v002_uv.blend | script (cancello.ps1) | 2026-12-26 13:35 | sì |
| Pubblicato non piu' vecchio del file di lavoro | script (cancello.ps1) | fbx 2026-12-26 13:36, blend 2026-12-26 13:35 | sì |
| Quota di facce a quad (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0.8115 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 42754 (soglia: <= 42754) | sì |
| Oggetti con scala diversa da 1 (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 0 (soglia: scala 1 su tutti gli oggetti) | sì |
| Lato maggiore (m) (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 2.1602 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (macchinetta_v002_uv.blend) | script (controlli/mesh.py) | 60 (soglia: origine: base, entro 0.005 m) [sportello, gomma, interno, fondo_cassetto, ...] | no (avviso) |
| Quota di facce a quad (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0.8691 (soglia: >= 0.0) | sì |
| Facce con piu' di quattro lati (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli con piu' di due facce (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli di bordo aperti (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Spigoli sciolti (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Vertici sciolti (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce doppie (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Facce ad area zero (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Normali incoerenti (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: 0) | sì |
| Triangoli contro il budget (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 18050 (soglia: <= 42754) | sì |
| Oggetti con scala diversa da 1 (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 1 (soglia: scala 1 su tutti gli oggetti) [SM_Macchinetta] | no (avviso) |
| Lato maggiore (m) (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 2.1577 (soglia: lato maggiore tra 0.01 e 100.0 m) | sì |
| Oggetti con origine fuori posto (SM_Macchinetta.fbx) | script (controlli/mesh.py) | 0 (soglia: origine: base, entro 0.005 m) | sì |
| Ok dell'utente su modello e colori | a mano | 2026-12-26, in chat | sì |
| Quindici FBX reimportati e rimontati | a mano | scarto 0 mm, 42.754 triangoli | sì |
| Parti mobili senza urti | a mano | sportello: solo gancio (da alzare) e spine a terra | sì |
| Cifre e tasti da meno di un metro | a mano | bordi puliti | sì |

## Non verificato
- Mesh, pezzi volanti: mesh.py non lo misura.
- Mesh, compenetrazioni: mesh.py non lo misura.
- Misure contro la tavola: nessuno script, e non registrato con -AMano.
- Controllo in grigio da 8 direzioni per 3 altezze: nessuno script, e non registrato con -AMano.
- Imperfezioni (regola 19): nessuno script, e non registrato con -AMano.

## Allegati
- `08_test/cancelli/SM_Macchinetta_modellazione_mesh_blend.json`
- `08_test/cancelli/SM_Macchinetta_modellazione_mesh_fbx.json`
