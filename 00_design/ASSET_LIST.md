# Lista asset — DamnCactus

Ogni asset entra qui prima di essere prodotto. I cancelli (`../../_docs/harness/CANCELLI.md`) leggono queste colonne.

| Asset | Cartella | Concept | Categoria | Livello | Scopo nel gioco | Budget (tris / texture) | Superficie | Base cercata | Metodo | Passaggio | Ok dell'utente |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AMB_Deserto | `deserto` | `chiave` | ambiente | principale | scena chiave: il deserto, il primo cactus, la macchinetta | da decidere dopo il prototipo | texture | cercata il 2026-12-23: sabbia (Megascans Golden Desert Sand) e rocce (GF Stylized) pronte e gratuite; dune e cielo da fare con gli strumenti di Unreal; dune scolpite in Unreal | da decidere | concept | concept |
| SM_Mano | `mano` | `chiave` | personaggio | principale | la mano del detenuto con manetta e catena spezzata, sempre in vista | 52.878 / 4096 pelle, 2048 ferro | texture | cercata il 2026-12-23: mani pronte scartate dall'utente, da fare noi sul concept | da script (campi di distanza), ossa con i nomi del manichino | animazione | concept, forma |
| SM_Cactus | `cactus` | `cactus_famiglia` | prop | principale | le cinque famiglie di cactus, una per zona | a uovo: 42.400 più rametti da circa 10.300; a botte: 59.300 più 378 spine da 84 / 4096 | texture | cercata il 2026-12-23 su Fab, librerie CC0 e Sketchfab: nessuno dichiara le spine separate, per la cholla niente; da fare noi | da script, pelle da AssetFurnace (fatti tondo e a botte) | texture | concept; a botte: forma e colori |
| SM_Macchinetta | `macchinetta` | `macchinetta` | prop | principale | negozio e contatore della pena | da decidere dopo il prototipo | texture | cercata il 2026-12-23: solo riferimenti, da fare noi | da decidere | concept | concept |
| SK_Venditore | `venditore` | `venditore` | personaggio | principale | venditore muto che arriva una volta al giorno | da decidere dopo il prototipo | texture | cercata il 2026-12-23: solo mantelli; una prova con Tripo | da decidere | concept | concept |
| SM_Attrezzi | `attrezzi` | `attrezzi_fila` | prop | principale | cannuccia e attrezzi per spinare | da decidere dopo il prototipo | texture | cercata il 2026-12-23: basi gratuite per cannuccia, pinzette, nastro, pinza, rullo, sega e motosega; da fare noi pettine, epilatore, aspiraspine e phon; rasoio da vedere | da decidere | concept | concept |
| SM_Ritrovamenti | `ritrovamenti` | `ritrovamenti_konver` | prop | in serie | foglietti, documenti, giornali, mangianastri | da decidere dopo il prototipo | texture | cercata il 2026-12-23: mangianastri pronto (Poly Haven), fogli da adattare, giornale da fare noi | da decidere | concept | concept |
| SK_Aiutanti | `aiutanti` | `gioco_avanzato` | personaggio | principale | picchio, armadillo, cinghiale: spinano, raccolgono, mangiano le pale | da decidere dopo il prototipo | texture | cercata il 2026-12-23: le basi di Fab non soddisfano l'utente; Tripo | da decidere | concept | concept |
| SK_Pericoli | `pericoli` | `pericoli` | personaggio | principale | serpente, scorpione, formiche | da decidere dopo il prototipo | texture | cercata il 2026-12-23: le basi di Fab non soddisfano l'utente; Tripo | da decidere | concept | concept |
| AMB_Finale | `finale` | `finale_mongolfiera` | ambiente | principale | Grande Saguaro aperto e mongolfiera | da decidere dopo il prototipo | texture | cercata il 2026-12-23: mongolfiera da fare noi | da decidere | concept | concept |

- **Livello:** decide quanti stop ha l'utente e quando. Se manca vale "contorno".
- **Ok dell'utente:** senza "approvato" niente rig e niente Unreal (regola 16).
- **Base cercata:** obbligatoria prima di costruire da zero.
- **Cartella e Concept:** dicono alla bacheca dove trovare le immagini dell'asset (`_docs/CONVENZIONI.md`, "Immagini di un asset per la bacheca").
