# DamnCactus — Diario

Cosa è successo, in ordine di data, la più recente in alto. Qui va la cronaca; lo stato di oggi sta in `STATO.md`, i motivi delle scelte in `00_design/DECISIONI.md`. Non si legge di default. Crediti e soldi spesi vanno solo in `00_design/COSTI.csv`, mai qui: il diario è pubblico (`../_docs/PUBBLICAZIONE.md`).

## 2026-12-24
- Primo teaser di prova, 22 secondi in Full HD: `09_delivery/trailer/teaser_prova_v001.mp4`. Scena scritta tutta in codice in Blender (`07_progetti/blender/teaser/`) seguendo le istruzioni della skill gratuita nano-code2video di NVIDIA, consultata e non installata. La mano è quella vera (versione 9, solo letta); cactus, macchinetta e deserto sono comparse del teaser, non asset del gioco. Dal provino al film: tre giri di correzioni. All'utente è piaciuto, soprattutto il finale; da rifare le prime scritte e il ritmo dell'inizio.
- Teaser, versione 2: `09_delivery/trailer/teaser_prova_v002.mp4`, 19 secondi e mezzo. Scritte solide nella scena, nello stile del titolo; prima del finale otto inquadrature a tempo di musica al posto di quattro. Finale invariato. Giudizio dell'utente: buon punto di partenza, soddisfatto; ci si rilavora quando il gioco è più avanti.
- Teaser in verticale: `09_delivery/trailer/teaser_prova_v002_9x16.mp4`, 1080x1920, stessi tempi e inquadrature rifatte (`render_9x16.sh`). Copia leggera di quello orizzontale per Discord: `teaser_prova_v002_discord.mp4`.
- Venditore modellato in Blender da quattro disegni, da script e poi con i pennelli dello Sculpt; mani rifatte su indicazione dell'utente e approvate. Versione leggera con texture in `07_progetti/blender/venditore/`. Tripo non è servito.
- Terza diretta. Primo cactus vero, quello a botte: forma dal codice del teaser, pelle presa dal modello di AssetFurnace e stesa sulle nostre UV, 378 spine staccate una per una. Mano approvata e animata: sei gesti. L'utente ha visto forma e colori accanto al disegno e ha chiesto di portare tutto in Unreal, pulizia dopo.
- Cactus e mano nel gioco al posto di quelli semplici. Prova automatica a schermo: 66 controlli su 66, un cactus intero ripulito. Le foto della prima prova hanno mostrato quello che i controlli non vedevano: mano grigia (materiali non agganciati) e catena fuori posto. Corretti.
- L'utente ha giocato e corretto: nel primo livello ora c'è un cactus tondo e basso di cui si spinano solo i rametti; quello a botte resta per dopo. Pollice raddrizzato, pelle meno arancione con la grana, graffi dopo le punture, mano più in alto, catena più pesante, spine dalla mano anche esplorando, vista più bassa e stretta. Prova automatica a schermo: 32 righe, 0 errori, 696 spine contate; una seconda prova con cactus nani per la sabbia, 0 errori. La catena nella prima versione restava indietro come un nastro: ora viaggia con il corpo.
- Secondo giro di correzioni dell'utente. Mano rimodellata: le nocche nascono dal dorso invece di sembrare ossa appoggiate, unghie più pulite, pollice girato nel modello. Cactus riportato all'uovo del primo prototipo e ingrandito fino a 1,9 metri; le spine che si prendono sono chiare, le altre scure. La mano resta dritta e gira solo per non entrare nel cactus o nella sabbia; catena più lenta e pesante.
- Prova automatica a schermo: 33 controlli, 0 errori, 960 spine contate; con cactus nani 0 errori. Al primo giro il cactus nuovo non si poteva scegliere: la distanza si misurava dal centro, ora dalla buccia. All'esportazione stava per uscire il tronco vecchio, rimasto nella scena con lo stesso nome: se ne è accorto il controllo delle misure.
- Fine della terza diretta.

## 2026-12-23
- Cercata una base per il gesto della spina: su Fab ci sono solo giochi di tempismo del tipo "premi al momento giusto", nessuno "tieni e rilascia".
- Primo prototipo a blocchi grigi in Unreal: deserto, tre cactus, camera che va da sola su un ramo, cerchio da rilasciare al momento giusto, tre grandezze di spina, punture nella mano, contatore verso il milione, suoni segnaposto.
- Prova automatica: 14 controlli riusciti su 14, un cactus intero ripulito. Al primo giro la spina nella mano non si poteva togliere: corretto. Provati anche i comandi con mouse e tastiera veri.
- Primo giro di prova dell'utente: il cerchio si tagliava sulle spine in alto, bonus e malus si sentivano poco. Ora la camera scorre con la mano e il cerchio resta sempre intero; il premio sale da x2 a x5 con le perfette, una puntura fa perdere 10 spine, azzera la serie, restringe la zona buona e fa tremare la mano. Prova automatica: 23 controlli su 23.
- Cercate le basi per 44 pezzi del gioco: 8 pronti, 22 da modificare, 14 da fare noi (cactus, macchinetta, manetta, quattro attrezzi, venditore, picchio e il suono dello strappo). Niente ancora scaricato.
- Scelte dell'utente sui pezzi: mano, manetta e catena da fare noi; animali definitivi (picchio, armadillo, cinghiale; serpente, scorpione, formiche) e venditore con Tripo; sega e motosega anche come attrezzi di gioco.
- Mano modellata in diretta in Blender, otto versioni. La prima era già chiusa a pinza: rifatta aperta, perché dovrà cambiare presa. Poi, su indicazione della community, dita staccate fino al palmo, più magre, unghie nette. La presa del disegno ora si ottiene muovendo le ossa. Controllo di mesh verde.
- Il clic non rispondeva finché c'era una scritta a schermo: erano due pause volute, tolte. Prova automatica: 25 controlli su 25.
- Scaricati quindici pezzi gratuiti (nove modelli, la sabbia, cinque suoni), fonti e licenze in `00_design/TERZI.md`. I modelli si aprono tutti in Blender; vanno adattati al nostro stile. Il rasoio no: Sketchfab chiede l'accesso.
- Guardata la libreria pubblica di Tripo per venditore e animali: niente nello stile dei nostri disegni, e i modelli più vicini sono di autori a pagamento, quindi non utilizzabili.
- Fine della seconda diretta.

## 2026-12-22
- Gioco creato dal template.
- Idea definita con l'utente e la community: `GDD.md`, `STORIA.md` (25 ritrovamenti), `DECISIONI.md`.
- Giro 1 dei concept con Nano Banana Pro: tre scene chiave, cambiano solo le forme. Tutte e tre mostrano un pezzo di avambraccio oltre la manetta, che non vogliamo. La B è uscita con i contorni disegnati. Correzioni sulla scelta, non su tutte.
- Scelta la scena chiave C, così com'è: è il riferimento dello stile.
- Giro 2 dei concept: otto immagini. Corrette la famiglia dei cactus (due volte: prima lo stile, poi le spine perse dai tre piccoli) e il gioco avanzato (il rasoio sbucciava il cactus).
- Approvati tutti e otto i concept. Il venditore avrà scarpe da clown sotto gli stracci.
- Nuova meccanica dall'utente: la spina si toglie tenendo premuto e rilasciando al momento giusto, con una variante per ogni attrezzo.
- Repository del gioco creato e reso pubblico su richiesta dell'utente. Pagina del gioco pronta per il sito, in attesa di pubblicazione.
- Su Discord: annuncio del gioco, sette disegni (il finale no, per non rovinarlo) e due domande alla community, nomi e cactus guardiani.
