# DamnCactus

Regole comuni in `../CLAUDE.md`, metodo in `../_docs/`. Qui solo ciò che vale per questo gioco.

Se il gioco ha un suo repository, è clonato dentro la cartella madre (`giochi`) e la versione del metodo con cui è provato sta in `METODO.txt`. Licenze, PR e bacheca pubblica: `../_docs/PUBBLICAZIONE.md`.

## Stato
In `STATO.md`: fase, ultimo passaggio approvato, prossimo, asset. La cronaca va in `DIARIO.md`. Creato: 2026-12-22.

Prima schermata della bacheca pubblica: `00_design/vetrina.json`, in parole semplici; si aggiorna quando un pezzo entra nel gioco (`../_docs/CONVENZIONI.md`, "Vetrina del gioco").

Costi e tempi per asset e passaggio: una riga in `00_design/COSTI.csv` a ogni cancello chiuso. Il file resta solo in locale: è nel `.gitignore` del gioco e non va mai nella bacheca pubblica (`../_docs/PUBBLICAZIONE.md`).

## Il gioco in due frasi
Sei condannato a togliere un milione di spine nel deserto, una alla volta, a mani nude. Le spine pagano gli attrezzi, l'acqua dei cactus ti tiene vivo, e ciò che trovi in giro racconta che cosa hai fatto a Konver.

## Cartelle
| Cartella | Contenuto |
|---|---|
| `00_design` | GDD, decisioni, lista asset, riferimenti |
| `01_concept` | Style bible, registro prompt, concept approvati |
| `02_modelli` | Modelli pubblicati, pronti per Unreal |
| `03_texture` | Texture e materiali pubblicati |
| `04_rig` | Rig e scheletri pubblicati |
| `05_animazioni` | Mocap grezzo e clip pubblicate |
| `06_audio` | Musica, effetti, voce |
| `07_progetti` | File di lavoro: Blender, Substance, Unreal |
| `08_test` | Scene e livelli di prova, esiti dei cancelli, report delle prove (`report/`) |
| `09_delivery` | Build, trailer, materiale store e stampa |
| `_inbox` | File passati in chat, con data, e il loro `INDICE.md` |
| `bacheca` | Vista d'insieme generata da `_tools/bacheca.ps1`: non si modifica a mano, non va nel repository |
| `.github` | Modelli di PR e `CODEOWNERS`, per il repository pubblico |

## Regole specifiche
- **Si vede solo la mano o l'attrezzo.** La mano è quella della scena chiave in `01_concept/_bibbia/`: manetta e corto moncone dietro, mai un braccio che continua, una manica o un corpo.
- **Tre colori con un significato:** arancio = la pena, nero = solo il venditore, strisce rosse e crema = solo Konver (`01_concept/STYLE_BIBLE.md`).
- **Il perché del delitto non si scrive da nessuna parte.** Ogni testo nuovo coincide con la tabella dei fatti di `00_design/STORIA.md`.
- **Le immagini di Drink the Ocean non si mandano ai generatori** e non entrano nel repository.
