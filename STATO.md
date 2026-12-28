# DamnCactus — Stato

Aggiornato: 2026-12-28

Una pagina sola: dove siamo. Si aggiorna quando un cancello si chiude, non a fine chat. La storia va in `DIARIO.md`, i motivi in `00_design/DECISIONI.md`.

| | |
|---|---|
| **Fase** | Prototipo, con i primi due pezzi veri: cactus a uovo e mano |
| **Ultimo approvato** | presa della mano sulla cannuccia e camera mentre si beve, il 2026-12-28 |
| **Prossimo** | giudizio dell'utente giocando sulle seconde correzioni del 2026-12-24 (forma, grandezza, spine chiare e scure, mano, catena); poi la macchinetta, proposta da Claude: comprare gli attrezzi con le spine, dalla cannuccia al coltellino |
| **In corso** | tutti i modelli insieme nel livello `L_Vetrina`, da girare a piedi: gli animali sono approvati, i ritrovamenti ancora da giudicare; cactus a uovo e mano rimodellata nel gioco, da giudicare |

## Da qui si riparte
1. **Mano** (`07_progetti/blender/mano/`): scultura `mano_v010.blend` (nocche che nascono dal dorso, unghie rifatte, pollice già girato nel modello), gesti in `mano_raccolta_v003.blend` (`anima_raccolta.py`), pelle e graffi da `pelle_mano.py`, versione per il gioco in `mano_unreal_v003.blend`: 52.878 triangoli, sei gesti (attesa, prende, tira, strappa, getta, si punge). Dal 2026-12-28 sulle spine di lato e in alto gira la camera attorno al rametto e la mano resta dritta: `Veduta` sceglie per ogni spina la vista da cui la mano ci arriva senza toccare niente (424 spine su 424 nelle prove, `08_test/screenshot/prototipo_spina/vedute.csv`), e il mouse scorre sul rametto steso come un foglio (`Mappa`). Il polso si corregge ancora un poco (`Scansa`, fino a 13 gradi; 27 con i cactus nani). Nelle prove il punto peggiore entra di 0,5 cm. La catena è calcolata nel codice (`MuoviCatena`): lenta, poca ampiezza, si ferma presto. Dal 2026-12-28 c'è la presa a tre dita per la cannuccia (`presa_cannuccia.py`, `mano_raccolta_v004.blend`, gesti `Regge` e `Infila`). Mancano le prese per gli altri attrezzi (manico, pugno).
2. **Venditore** (`07_progetti/blender/venditore/`): 47.800 triangoli, texture 2048, mani approvate il 2026-12-24. Dal 2026-12-27 ha uno scheletro con i nomi del manichino (71 ossa, `rig_venditore.py`) e due movimenti (`anima_venditore.py`), rifatti lo stesso giorno: attesa di 37 secondi con le mani raccolte che ogni tanto si strofinano, e vendita di 8,7 secondi in cui fruga dietro il fianco e porge il palmo. Niente lanterna, per scelta dell'utente; i file di prima stanno in `_vecchi/`. Compenetrazioni misurate con `_comuni/compenetra.py`: nessuna mano nel corpo o nell'altra mano; l'avambraccio sfiora il mantello mentre fruga e, nell'attesa, la mano sinistra tocca per pochi istanti il barattolo con la pallina. Non cammina mai: compare già fermo, segue con lo sguardo chi si avvicina e, con E da meno di tre metri, vende (scelta dell'utente del 2026-12-27). L'invito e il gesto ci sono, l'acquisto vero no. In Unreal in `L_ProvaAnimali` e `L_Vetrina`, prova del tasto con `prova_compra.sh`. Da confermare. Ha ancora i piedi fasciati: le scarpe decise il 2026-12-22 non ci sono.
3. **Pezzi scaricati** (`_inbox/scaricati/`, solo sul disco): adattare per primi sabbia, cannuccia e pinzette.
4. **Cactus** (`07_progetti/blender/cactus/`). Nel primo livello c'è quello a uovo (`crea_tondo.py`, `cactus_tondo_v002.blend`): forma del primo prototipo, si spina un rametto alla volta. Le spine chiare si prendono, quelle scure no (`M_SpinaDura`). Quello a botte (`crea_botte.py`) è pronto e resta per i livelli successivi: nel codice si sceglie con `Tipo`. Il fico d'India (`crea_fico.py`, `cactus_fico_v001.blend`) è modellato e colorato: cinque pale staccate, una delle quali già tagliata, montate in tre piante da circa 360 spine. Ok dell'utente il 2026-12-26, esportato in `02_modelli/props/cactus/` (`SM_Fico_*.fbx`) con `posizioni_fico.json`, che dice dove vanno pale e spine; in Unreal resta da montarlo. La cholla (`crea_cholla.py`, `cactus_cholla_v001.blend`) è modellata e colorata: tronco, tre bracci che si staccano col taglio verde già alla base, ciuffi da quattro spine in un pezzo solo, segno sul tronco dove manca un braccio; tre piante, da 930 a 1.310 ciuffi. Ok dell'utente il 2026-12-26, esportata (`SM_Cholla_*.fbx`, `SM_Ciuffo_*.fbx`, `posizioni_cholla.json`); in Unreal resta da montarla, con le spine tinte per (1, 0,86, 0,60).
5. **Macchinetta** (`07_progetti/blender/macchinetta/`, file `macchinetta_v002_uv.blend`): modello e texture fatti in Blender da script, 42.754 triangoli, vetro trasparente a parte. Quattordici parti separate con il loro perno (`parti` in `asset.json`): sportello, tre rulli da 0 a 9, manovella, sportellino, gancio, spine, merce in vetrina. In gioco il gancio di filo si alza prima di aprire lo sportello. Approvata dall'utente il 2026-12-26 ed esportata in quindici FBX (`02_modelli/props/macchinetta/`, posizioni e perni in `parti.json`). In Unreal dal 2026-12-27, con attrezzi e cactus (`importa_oggetti.py`): materiali, vetro e parti mobili si vedono nella vetrina.
6. **Attrezzi della prima zona** (`07_progetti/blender/cannuccia/`, `pinzette/`, `sega/`), a misura della mano: cannuccia 28 cm e pinzette 17 cm fatte da noi, sega di libreria CC0 ingrandita di 1,2 (76 cm) con colori più caldi. Le pinzette hanno due bracci che si stringono. Ok dell'utente il 2026-12-26, esportati in `02_modelli/props/`. Nella vetrina va `SM_Sega` in scala 0,72: posizione in `macchinetta/parti.json`, voce `usa`.
   **Secondo gruppo** (`pettine/`, `nastro/`, `pinza/`): 20, 13,5 e 30 cm, fatti da noi. La pinza si chiude, le spine e il lembo del nastro sono pezzi a parte. Ok dell'utente il 2026-12-26, esportati.
   **Terzo gruppo** (`rullo/`, `rasoio/`, `epilatore/`): 26, 27 e 13,6 cm, fatti da noi. Il rullo gira e la colla si toglie, la testina dell'epilatore gira. Ok dell'utente il 2026-12-26 ("per il momento sì"), esportati.
   **Aspiraspine a zaino** (`aspiraspine/`): 32 cm, 32.194 triangoli, fatto da noi. Le spine dentro sono un pezzo a parte (vuoto o pieno). Ok dell'utente il 2026-12-26, esportato. In prima persona si vede la sua bocca, lo zaino sta sulla schiena.
   **Bocca dell'aspiraspine** (`aspiraspine_bocca/`): 63 cm, 83 allungata, 26.204 triangoli, fatta da noi con le forme dello zaino, senza un disegno. Si muovono la canna, la leva e la lancetta della pressione; le spine nella griglia si tolgono. Ok dell'utente il 2026-12-26, esportata.
   **Decespugliatore** (`decespugliatore/`): 1,13 m, 33.966 triangoli, fatto da noi senza un disegno. Motore a scoppio giallo, asta spezzata e steccata con legno e nastro, mezzo coperchio di bidone come riparo. Si muovono la testina coi fili, il grilletto e la maniglia dell'avviamento; le spine sul riparo si tolgono. Ok dell'utente il 2026-12-26, esportato.
   **Motosega** (`motosega/`): 61 cm più il filo, 29.958 triangoli, fatta da noi sulle forme della base scaricata, rossa per scelta dell'utente. Catena a maglie uguali e grilletto a parte. Approvata il 2026-12-26, esportata.
   **Coltellino** (`coltellino/`): 25 cm aperto, 9.130 triangoli, fatto da noi sul disegno della macchinetta. La lama è un pezzo a parte e si chiude di 180 gradi. Ok dell'utente il 2026-12-26, esportato. Da decidere se torna in vetrina al posto della sega.
   **Saguaro** (`crea_saguaro.py`, `cactus_saguaro_v001.blend`): modellato e colorato. Ok dell'utente il 2026-12-26, esportato (`SM_Saguaro_*.fbx`, `SM_Ciuffo12_*.fbx`, `posizioni_saguaro.json`). Alto 3 metri, 14 coste dritte, tre bracci che si staccano, fusto in due pezzi per il taglio della motosega a 42 cm, ciuffi da dodici spine in un pezzo solo. Tre piante, da 945 a 1.023 ciuffi. Il terzo braccio non si vede nel disegno: messo dietro. In Unreal una pianta è montata nel livello di prova del picchio (`ASaguaro`, `Saguaro.cpp`: ciuffi disegnati a gruppi, si tolgono uno per uno); mancano la raccolta da parte di chi gioca, il distacco dei bracci, la caduta del fusto e le versioni leggere. **La famiglia dei cactus è completa.**
   **Versioni leggere di cholla e saguaro** (`crea_leggeri.py`, `cactus_leggeri_v001.blend`), fatte il 2026-12-26 ed esportate in `02_modelli/props/cactus/leggeri/`: `_LOD1` da 6 metri e `_LOD2` da 12, pezzo per pezzo, così si vedono ancora ciuffi e bracci tolti; `_Lontano` da 25 metri, pianta intera in un oggetto solo, solo per le piante intatte. Le distanze sono in `livelli_cactus.json` e valgono per la pianta in scala 1. Una pianta passa da 230.000-320.000 triangoli a circa 50.000, 15.000 e 5.000. Confrontate in Blender, da provare in Unreal, dove i ciuffi vanno disegnati a gruppi e non uno per componente come le spine di oggi.
   Il phon è uscito dal gioco.
   **Picchio** (`07_progetti/blender/picchio/`), primo animale: vista di fronte approvata il 2026-12-26 (`picchio_tavola_fronte_it02.png`; lati e retro rifiutati da Nano Banana). Tre prove in locale affiancate in `render/foglio_picchio_scelta.jpg`: Blender (`forma_picchio.py`, `picchio_blocco_v001.blend`), Turbo e Pixal3D (`_sandbox/Gara3D/uscita/`). Scelta la versione Blender, rifinita: `crea_picchio.py`, `picchio_v002.blend`, foglio `render/foglio_picchio.jpg`. Pelle unica più occhi, becco, piume e zampe a parte. Versione leggera con texture 4K dipinte da script: `leggero.py`, `dipingi_picchio.py`, `vesti.py`, `picchio_leggero_v001.blend` (circa 42.000 triangoli), foglio `render/foglio_picchio_texture.jpg`. Texture approvate il 2026-12-26. Scheletro da 48 ossa (`rig_picchio.py`, `picchio_rig_v001.blend`) e cinque animazioni a 60 fps (`pose_picchio.py`, `anima_picchio.py`, `picchio_anim_v001.blend`): volo, posa, attesa, beccata, decollo; punto di aggancio al cactus in `animazioni.json`; filmato `render/film/picchio_animazioni.mp4`. Movimenti approvati dall'utente il 2026-12-26. **In Unreal** dallo stesso giorno, nel livello a parte `L_ProvaPicchio` (`APicchio`, `Picchio.cpp`; import con `importa_picchio.py`): alto 45 cm, vola al saguaro, si aggrappa a due coste, dà tre colpi, strappa un ciuffo e lo lascia cadere lontano; pulisce dal basso verso l'alto, poi le spine ricrescono. Prova a schermo con `-ProvaPicchio`, misure in `08_test/report/picchio_in_gioco.txt`: becco a 0,3 cm dal ciuffo in sei colpi su sei, nessun ciuffo dentro il corpo, nessun salto tra un movimento e l'altro. Dopo l'ok ritoccate solo le dita in volo e in atterraggio: un artiglio entrava nella pancia. **Da affinare più avanti:** una piega tra coscia e pancia che fa una macchiolina scura per un fotogramma alla partenza; suoni, palpebre, spine contate nel punteggio, fichi d'India della zona 2 al posto del saguaro, fluidità mai misurata. Ok dell'utente il 2026-12-26: per il momento resta così.
   **Armadillo** (`07_progetti/blender/armadillo/`): vista di fronte approvata il 2026-12-26 (`armadillo_tavola_fronte_it01.png`), profilo `armadillo_lato_pro_it01.png`. Tre prove in locale affiancate in `render/foglio_armadillo_scelta.jpg`: Blender (`forma_armadillo.py`, `monta_armadillo.py`, `armadillo_blocco_v001.blend`), Turbo e Pixal3D (`_sandbox/Gara3D/uscita/`). Scelta dell'utente del 2026-12-26: corpo e corazza della prova Blender, muso, orecchie e texture della prova Pixal3D. Unione in `unisci.py` e `monta_unito.py` (foglio `render/foglio_armadillo_unito.jpg`), ok dell'utente il 2026-12-26. Poi collo e testa fusi, versione leggera (`leggero.py`, `armadillo_leggero_v001.blend`, circa 67.000 triangoli) e texture 4K dipinte da script (`dipingi_armadillo.py`, `vesti.py`), foglio `render/foglio_armadillo_texture.jpg`: ok dell'utente il 2026-12-27, bocca chiusa. Scheletro (`rig_armadillo.py`, 35 ossa) e cinque animazioni (`anima_armadillo.py`: attesa, camminata, trotto, raccolta, scarico), filmato `render/film/armadillo_animazioni.mp4`: ok dell'utente il 2026-12-27. Si rifanno con `film.sh`. Si rifà tutto con `rifai.sh`.
   **Cinghiale** (`07_progetti/blender/cinghiale/`), **serpente**, **scorpione** e **formiche** (cartelle con lo stesso nome), fatti il 2026-12-27, ok dell'utente il 2026-12-28. Il cinghiale parte da un generatore in locale, gli altri tre da script in Blender. Triangoli: 31.632, 28.632, 17.384 e 4.860. Movimenti: il cinghiale aspetta, cammina, trotta e mangia una pala di fico in tre morsi; il serpente aspetta arrotolato, attacca, si srotola, striscia e si riarrotola; lo scorpione aspetta, cammina e punge; le formiche vanno in fila, ognuna con una spina. Filmati in `render/film/` di ogni cartella; la base comune degli script è in `07_progetti/blender/_comuni/`.
   **In Unreal** gli animali e il venditore usano tutti `AAnimale` (`Animale.cpp`): una fila di azioni scritta in `07_progetti/unreal/script/animali.json`, che si importa con `importa_animali.py`. Livello `L_ProvaAnimali`, prova a schermo con `prova_animale.sh <Nome>`, misure in `08_test/report/<nome>_in_gioco.txt`. Mancano le regole di gioco: per ora nessun animale fa qualcosa a chi gioca.
   **Movimenti rifatti il 2026-12-27**, perché all'utente sembravano «ingessati»: armadillo, cinghiale, serpente, scorpione, formiche e venditore. Il picchio è rimasto com'era. Attrezzi comuni `_comuni/peso.py` e `naturale.py`; ogni clip ha la velocità fotogramma per fotogramma (`passi_v`), il corpo si piega nelle curve, i giri si chiudono con `percorsi.py` (da rilanciare se si cambia `animali.json`). I filmati in `render/film/` delle cartelle sono quelli vecchi; quelli giusti sono in `08_test/screenshot/<nome>/`. Ok dell'utente il 2026-12-28 a cinghiale, serpente, scorpione e formiche, visti in video.
   **Ritrovamenti di Konver** (`07_progetti/blender/ritrovamenti/`, `mangianastri/`), fatti il 2026-12-27 e da confermare: 21 fogli con i testi copiati da `STORIA.md` (`genera_fogli.py`), i sei documenti anche strappati, cinque forme di carta e il mangianastri con bobine e tasto che si muovono.
   **Vetrina** (`L_Vetrina`, `vetrina.py`): tutti i modelli in un livello solo, da girare a piedi. Le parti mobili si muovono da sole (`AMontato`, `Montato.cpp`; perni e tempi in `oggetti_dati.py`). Il giro di camera si rifà con `prova_vetrina.sh`, il video da condividere con `07_progetti/video/monta_modelli.py`. Il finale non c'è: è ancora da decidere.
7. **Dune** scolpite in Unreal.
8. **Sete e cannuccia** (2026-12-28, `Cannuccia.cpp`): presa e camera mentre si beve approvate dall'utente lo stesso giorno; durata dell'acqua e grandezza del sorso si regolano giocando. L'acqua è una goccia in basso a sinistra: piena dura 5 minuti; a secco la zona buona delle spine si stringe, non si sviene. Quando un rametto è pulito la mano tira fuori la cannuccia da sola: si sceglie il punto con il mouse, si tiene premuto e si rilascia. La buccia resiste, cede, poi si entra. Troppo presto si riprova, giusta un sorso (30%), perfetta 36%, troppo tardi metà. Poi il rametto ingiallisce ed è asciutto. Numeri nel pannello Tab. Per ora la cannuccia si ha dall'inizio: comprarla alla macchinetta viene dopo. Import con `importa_cannuccia.py`.

## Aspettano l'utente
- Giocare con il cactus a uovo e la mano rimodellata: forma, grandezza, spine chiare e scure, unghie, catena vanno bene?
- La camera che gira attorno al rametto: va bene?
- La sete: 5 minuti di acqua e un sorso del 30% vanno bene? Si capisce giocando a lungo.
- Girare la vetrina a piedi: i ritrovamenti vanno bene?
- I fogli dei ritrovamenti contengono i testi della storia: per ora restano fuori dal repository e dal sito. Si pubblicano o no?
- Comprare o no Stylized Desert Oasis su Fab.
- Due domande per la chat: cactus guardiani e nomi (`00_design/VOTO_CHAT.md`).

## Provvisorio
Cose accettate per andare avanti, da sostituire prima della qualità finale.

- Macchinetta e deserto del prototipo: forme semplici.
- Suoni del prototipo: sintetizzati da `07_progetti/unreal/script/suoni_segnaposto.py`.

## Asset

| Asset | Livello | Passaggio | Stato |
|---|---|---|---|
| `AMB_Deserto` Deserto, scena chiave | principale | concept | approvato |
| `SM_Mano` Mano, manetta e catena | principale | animazione | approvato |
| `SM_Cactus` Famiglia dei cactus | principale | texture | in lavoro |
| `SM_Fico` Fico d'India | principale | texture | approvato |
| `SM_Cholla` Cholla | principale | texture | approvato |
| `SM_Saguaro` Saguaro | principale | texture | approvato |
| `SM_Macchinetta` Macchinetta | principale | texture | approvato |
| `SK_Venditore` Venditore | principale | animazione | approvato |
| `SM_Attrezzi` Attrezzi | principale | concept | approvato |
| `SM_Cannuccia` Cannuccia | principale | texture | approvato |
| `SM_Pinzette` Pinzette | principale | texture | approvato |
| `SM_Coltellino` Coltellino | principale | texture | approvato |
| `SM_Sega` Sega | principale | texture | approvato |
| `SM_Pettine` Pettine | principale | texture | approvato |
| `SM_Nastro` Nastro | principale | texture | approvato |
| `SM_Pinza` Pinza | principale | texture | approvato |
| `SM_Rullo` Rullo con la colla | principale | texture | approvato |
| `SM_Rasoio` Rasoio | principale | texture | approvato |
| `SM_Epilatore` Epilatore | principale | texture | approvato |
| `SM_Aspiraspine` Aspiraspine a zaino | principale | texture | approvato |
| `SM_AspiraspineBocca` Bocca dell'aspiraspine | principale | texture | approvato |
| `SM_Decespugliatore` Decespugliatore | principale | texture | approvato |
| `SM_Motosega` Motosega | principale | texture | approvato |
| `SM_Ritrovamenti` Ritrovamenti di Konver | in serie | texture | in attesa di ok |
| `SK_Picchio` Picchio | principale | animazione | approvato |
| `SK_Armadillo` Armadillo | principale | animazione | approvato |
| `SK_Aiutanti` Aiutanti | principale | concept | approvato |
| `SK_Cinghiale` Cinghiale | principale | animazione | approvato |
| `SK_Pericoli` Pericoli | principale | concept | approvato |
| `SK_Serpente` Serpente a sonagli | principale | animazione | approvato |
| `SK_Scorpione` Scorpione | principale | animazione | approvato |
| `SK_Formica` Formiche | principale | animazione | approvato |
| `AMB_Finale` Finale con la mongolfiera | principale | concept | approvato |

Asset: il codice di `00_design/ASSET_LIST.md` tra apici inversi, poi il nome, es. `` `SM_Sedia` Sedia ``: la bacheca unisce le due liste su quel codice. Livello: contorno, principale, in serie. Passaggio: quello della catena in `../_docs/PIPELINE.md`. Stato: in lavoro, in attesa di ok, approvato, provvisorio, bocciato, superato (sostituito da un'altra versione: si dice da quale).

## Come si prova
`_tools\prova-gioco.ps1 -Gioco DamnCactus`

Comandi: WASD e mouse per girare, clic sul cactus, poi tieni premuto e rilascia nella zona chiara. A/D cambia rametto, Q la mano (anche esplorando), tasto destro esci, R fa ricrescere le spine, T pulisce subito il rametto (solo per provare la cannuccia), Tab apre i numeri del gesto e li salva.

Il progetto è in C++: alla prima apertura Unreal chiede di compilarlo, serve Visual Studio con gli strumenti per i giochi in C++.

Prova automatica: aggiungere `-Extra '-ProvaAuto'` (con `-ProvaBassa` in più, cactus nani per controllare la sabbia); esito e foto in `08_test/screenshot/prototipo_spina/`. Il livello si rifà con `07_progetti/unreal/script/crea_prototipo.py`; cactus e mano si riportano dentro con `importa_cactus_mano.py`, dopo i `prepara_unreal.py` delle cartelle Blender `cactus` e `mano`.
