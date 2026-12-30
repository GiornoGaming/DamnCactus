# Asset di terzi fuori dal repository — DamnCactus

Asset che il gioco usa ma che **non si possono ridistribuire** in un repository pubblico: Fab con licenza Standard (anche gratuiti), Megascans, Starter Content e Mannequin di Epic (`_docs/PUBBLICAZIONE.md`, 3). Non sono in questo repository: chi clona li scarica a parte, nella cartella indicata, con il proprio account.

Ogni cartella della colonna "Cartella" ha la sua riga nel `.gitignore` del gioco, sotto "Contenuti di terzi". Un asset di terzi modificato si salva in `Content/DamnCactus/`, ma se la base è Fab Standard resta fuori dal repository come l'originale.

| Asset | Fonte (link) | Licenza | Versione o data | Cartella in `Content/` | Usato da |
|---|---|---|---|---|---|
| Golden Desert Sand (Quixel Megascans) | https://www.fab.com/listings/481b19dc-a183-41fb-894e-045356d53a50 | Fab Standard | 2K, scaricato il 2026-12-23 | non ancora importato | da definire |
| Desert Western Formation Layered XL 02 (Quixel Megascans) | https://www.fab.com/listings/bcf7656d-216c-4a79-8624-5a8e91669da4 | Fab Standard | FBX livello alto, scaricato il 2026-12-30 | `07_progetti/unreal/DamnCactus/Content/DamnCactus/Rocce/` (forma e texture modificate da noi, stessa licenza: fuori dal repository) | roccia in bilico, `L_Vetrina` |
| Desert Sand (Quixel Megascans) | https://www.fab.com/listings/64196161-f490-42af-b8fe-795a55df04ca | Fab Standard | 2K, scaricato il 2026-12-30 | non importato | solo nella scena di prova in Blender |
| Realistic Tweezers (Kollapse3D) | https://www.fab.com/listings/d074c9ec-960e-4c88-8343-579fbeeacbd9 | Fab Standard; "Allows usage with AI: No" | OBJ, scaricato il 2026-12-23 | non importato | scartato il 2026-12-26, pinzette fatte da noi |
| Duct Tape (Kami Rapacz) | https://www.fab.com/listings/4d83a578-ba0c-43d8-a1f9-8da65b62f535 | CC-BY | FBX, scaricato il 2026-12-23 | non importato | scartato il 2026-12-26, nastro fatto da noi |
| Roller Paint Red (Quixel Megascans) | https://www.fab.com/listings/1995f0b9-f44e-42a1-a6aa-db6a655f1f59 | Fab Standard | FBX livello basso, scaricato il 2026-12-23 | non importato | scartato il 2026-12-26, rullo fatto da noi |
| Mini Chainsaw scan LOWPOLY (sixonetwo) | https://www.fab.com/listings/72c721bd-fca6-4c69-b5c6-ffbbf7f3f3a0 | CC-BY | glTF, scaricato il 2026-12-23 | non importato | guida per forme e misure della motosega fatta da noi (mesh e texture non usate); si cita l'autore |
| Stylized Burlap Sack – Tier I (Mohamed Mrigua) | https://www.fab.com/listings/9687c451-7bae-46b7-be4a-2b26229f5543 | CC-BY: si cita l'autore, si può ridistribuire modificato | glTF, scaricato il 2026-12-30 | `DamnCactus/Oggetti/sacchetto/` (alleggerito e ricolorato da noi) | sacchetto per raccogliere le spine |
| Drinking Straw (plaggy) | https://www.fab.com/listings/44ed793c-f0ed-493d-aa35-4b14cd637f90 | CC-BY (campo licenza di Fab; la descrizione dice CC0) | FBX, scaricato il 2026-12-23 | non importato | scartato il 2026-12-26, cannuccia fatta da noi |
| Historic Miscellaneous Tong Metal Rusty 01 (Quixel Megascans) | https://www.fab.com/listings/42154543-fb40-4911-86cf-9f38431d6d7d | Fab Standard | FBX livello basso, scaricato il 2026-12-23 | non importato | scartato il 2026-12-26, pinza fatta da noi |
| Handsaw Wood (Konrad Szałankiewicz) | https://polyhaven.com/a/handsaw_wood | CC0 | glTF 2K, scaricato il 2026-12-23 | non ancora importato | da definire |
| Lantern_01 (Rajil Jose Macatangay) | https://polyhaven.com/a/Lantern_01 | CC0 | glTF 2K, scaricato il 2026-12-23 | non più importata | tolta il 2026-12-27: il venditore non ha la lanterna |
| Namaqualand Boulder 02 (Rico Cilliers, Greg Zaal) | https://polyhaven.com/a/namaqualand_boulder_02 | CC0 | glTF 2K, scaricato il 2026-12-23 | non ancora importato | da definire |
| Vento fra le spine (felix.blume) | https://freesound.org/s/156414/ | CC0 | anteprima HQ MP3, scaricato il 2026-12-23 | non ancora importato | da definire |
| Passi su sabbia (felix.blume) | https://freesound.org/s/705748/ | CC0 | anteprima HQ MP3, scaricato il 2026-12-23 | non ancora importato | da definire |
| Gettone nella macchinetta (Krokulator) | https://freesound.org/s/696745/ | CC0 | anteprima HQ MP3, scaricato il 2026-12-23 | non ancora importato | da definire |
| Dolore 1 (SuddenDice) | https://freesound.org/s/622359/ | CC0 | anteprima HQ MP3, scaricato il 2026-12-23 | non ancora importato | da definire |
| Dolore 2 (hfornazari) | https://freesound.org/s/628183/ | CC0 | anteprima HQ MP3, scaricato il 2026-12-23 | non ancora importato | da definire |
| Game Animation Sample (Epic Games) | https://fab.com/s/46a85e1ef0c5 | contenuto di Epic, solo per prodotti in Unreal | catture esportate il 2026-12-27 | `DamnCactus/Venditore/A_Venditore_*`; sorgenti in `05_animazioni/mocap/` | attesa del venditore e corpo durante la vendita |
| Motifect, Daily Life | Fab, già scaricato per un'altra prova | Fab, gratis anche per uso commerciale; i file non si ridistribuiscono | cattura esportata il 2026-12-27 | sorgenti in `05_animazioni/mocap/motifect/` | ritmo delle mani che si strofinano, nell'attesa del venditore |
| Mixamo (Adobe), `look_around_idle` | https://opengame.io/gcd (originale: https://www.mixamo.com) | Adobe, gratis anche per uso commerciale; i file non si ridistribuiscono. Da riscaricare da mixamo.com prima di pubblicare | scaricato il 2026-12-29 | sorgente in `05_animazioni/mocap/npz/`, prova in `07_progetti/blender/venditore/prove/` | tempi e giro di busto e testa quando il venditore si guarda intorno, nell'attesa (nella clip `A_Venditore_attesa`) |

## Come si scaricano
Doppio clic su `PREPARA.bat` nella cartella del gioco. Il comando legge `00_design/da_scaricare.json`, copia da Unreal i contenuti di Epic, apre una pagina con anteprima e link dei pacchetti Fab che mancano e, quando ci sono, rifà da solo le nostre modifiche (ricette). Si può rilanciare quante volte si vuole: alla fine dice "Tutto pronto" oppure che cosa manca ancora.
