# DamnCactus — Game Design Document

Titolo di lavoro: DAMN CACTUS. I numeri sono valori di partenza: si correggono con il prototipo.

## Idea in due frasi
Sei condannato a togliere un milione di spine nel deserto, una alla volta, a mani nude. Le spine pagano gli attrezzi, l'acqua dei cactus ti tiene vivo, e ciò che trovi in giro racconta che cosa hai fatto a Konver.

## Pilastri (massimo 3)
1. **Il gesto.** Togliere una spina deve dare soddisfazione alla prima e alla milionesima.
2. **Da ridicolo a esagerato.** Si parte con due dita e si finisce con un aspiraspine a zaino e una motosega. Prima le dita, poi gli attrezzi a mano, poi quelli a motore: mai un attrezzo a mano dopo uno a motore.
3. **Il cactus è tutto.** Lavoro, moneta, acqua, ombra e indizi vengono dallo stesso oggetto.

## Giocatore
- Giocatore singolo, prima persona. Si vede solo la mano con la manetta, oppure solo l'attrezzo.
- Vuole vedere il deserto che si spoglia e capire cosa è successo. Condanna completa: circa 5 ore.

## Ciclo di gioco
- **Ogni 30 secondi:** spini, tagli le parti già spinate, bevi con la cannuccia.
- **Ogni 5 minuti:** depositi le spine alla macchinetta, compri, cerchi ombra o il venditore.
- **Ogni ora circa:** apri una zona nuova con cactus più grandi e altri cinque ritrovamenti.

## Regole e sistemi
- **Spine = moneta e pena.** Ogni spina depositata scala la condanna, anche se poi la spendi. Per la pena una spina vale sempre uno; grandezza, serie di perfette e pinzetta d'oro valgono solo monete.
- **Acqua = vita e baratto.** Il corpo ne tiene poca; il di più va nella riserva, che serve per il venditore. Vedi "Acqua e riserva".
- **Cannuccia.** È il primo acquisto, e fa da tutorial. Senza, l'acqua dei cactus non si beve. Infilata in un rametto pulito dà un sorso; infilata nel pezzo tagliato ne dà il doppio o più.
- **Tutto si consuma.** Ogni attrezzo ha una barra accanto, come i punti vita: a zero si rompe e si ricompra. Vedi "Attrezzi che si consumano".
- **Taglio.** Si tagliano solo le parti già spinate, e i rami tagliati compaiono solo con un attrezzo da taglio. Più grande è il pezzo, più acqua dà.
- **Ombra.** Un cactus intero ripara dal sole. Tagliare il fusto toglie l'ombra per sempre.
- **Togliere una spina.** Tieni premuto e rilascia al momento giusto: vedi sotto.
- **Aprire una zona.** Niente muri: i cactus di una zona nuova hanno solo spine scure finché non hai il suo primo attrezzo. Quando lo compri, diventano chiare.
- **Pungersi.** Se strappi, le spine restano nella mano e rallentano. Si tolgono con lo stesso gesto, in qualsiasi momento, anche esplorando. Ogni puntura lascia un graffio e fa perdere spine per circa 25 secondi di lavoro (oggi, a mani nude, dieci spine). Con gli attrezzi a motore l'errore li inceppa, non punge.
- **Svenire.** Si perdono le spine non depositate e ci si risveglia all'ultima macchinetta.

### Togliere una spina
È la difficoltà del gioco. Da provare nel prototipo prima di tutto il resto.

**Deciso dall'utente (2026-12-22)**
1. Si seleziona il cactus e la camera va da sola in una sua zona. Quante e quali zone dipende dalla grandezza del cactus.
2. A mani nude si lavora solo sui rami piccoli: il tronco ha spine troppo grosse. Le spine chiare si prendono, quelle scure no: sono scure quelle del tronco e quelle basse, finte, piccole e sottili.
3. Si tiene premuto il tasto sinistro del mouse: a schermo un cerchio si riempie. Va rilasciato al momento giusto.
4. Velocità di riempimento o grandezza del cerchio cambiano con la grandezza della spina.
5. Ogni attrezzo avrà un gesto suo, simile a questo.
6. Riferimento: i giochi di pesca.

**Dai giochi di pesca**
- Stardew Valley: tieni premuto e la barra sale, rilasci e scende. La zona utile si allarga con l'esperienza e ogni pesce si muove a modo suo.
- DREDGE: più minigiochi con lo stesso tasto (indicatore che gira, palline, rombi, pendolo); quale esce dipende dal pesce.
- Cosa prendiamo: un tasto solo, un gesto diverso per attrezzo, i potenziamenti che allargano la zona utile.

**Proposte di Claude, da provare**
- Rilascio giusto: la spina esce intera. Troppo presto: resta lì. Troppo tardi: si strappa e ti pungi.
- Spina piccola: cerchio veloce, vale poco. Spina grande: cerchio lento, zona utile stretta, vale di più.
- Rilasci perfetti di fila: ritmo più veloce. I calli allargano la zona utile.
- Da un attrezzo all'altro cresce il numero di spine per gesto, non il numero di gesti: un milione di cerchi stancherebbe.

| # | Attrezzo | Come va | Variante del gesto |
|---|---|---|---|
| 1 | Mani nude | dita | Un cerchio, una spina |
| 2 | Pinzette | a mano | Stesso cerchio, zona utile più larga; prendono anche le spine scure del tronco |
| 3 | Pettine di metallo | a mano | Più cerchi in fila, uno per dente: un rilascio a ritmo per ognuno |
| 4 | Nastro adesivo | a mano | Tieni premuto per farlo aderire, rilascio secco per strappare tutto insieme |
| 5 | Pinza da barbecue | a mano | La cholla si muove: si tiene la presa dentro una zona che scappa |
| 6 | Rullo con la colla | a mano | Si guida: scegli il percorso e rilasci prima che la colla si secchi |
| 7 | Rasoio | a mano | Una passata lunga lungo la costa del cactus: si resta sulla linea e si rilascia in fondo |
| 8 | Epilatore | a motore | Va da solo: si dosa la pressione, poca non prende, troppa lo inceppa |
| 9 | Decespugliatore | a motore | Oscilla come un pendolo: si rilascia alla fine di ogni falciata |
| 10 | Aspiraspine a zaino | a motore | Prende tutto intorno; la pressione sale e si scarica prima che si intasi |

| Attrezzo da taglio | Zone | Gesto (da provare) |
|---|---|---|
| Coltellino | 1 e 2, rametti e pale | Un taglio solo, seguendo il segno |
| Sega | 3 e 4, bracci e fusti | Avanti e indietro a ritmo |
| Motosega | 5, saguari | Si tiene premuto e si regge la spinta finché il fusto cade |

### Raccolta e capienza
**Deciso dall'utente (2026-12-30).** Nel prototipo c'è; i numeri sono di Claude, da provare.
1. Le spine tolte cadono a terra e non contano finché non si raccolgono. Lo farà anche l'aiutante armadillo.
2. Si raccolgono guardandole e tenendo premuto il tasto sinistro. Prima a mani nude, poi con tre attrezzi venduti dalla macchinetta: sacchetto, setaccio, rastrello.
3. Addosso ce ne sta un massimo, come l'acqua. Per portarne di più si comprano dal venditore, con l'acqua, gilet, marsupio, zaino e zaino grande. Si vedono solo nell'interfaccia: non si modellano.

| Per raccogliere | Spine per manciata | Prezzo in spine | Ricambio | Dura |
|---|---|---|---|---|
| Mani nude | 4 | — | — | sempre |
| Sacchetto | 12 | 50 | 10 | 200 manciate |
| Setaccio | 50 | 600 | 60 | 200 manciate |
| Rastrello | 250 | 3.000 | 250 | 200 manciate |

| Contenitore | Spine addosso | Prezzo in acqua |
|---|---|---|
| Tasche | 60 | — |
| Gilet | 250 | 1 l |
| Marsupio | 1.200 | 4 l |
| Zaino | 6.000 | 12 l |
| Zaino grande | 50.000 | 25 l |

- I contenitori si comprano in ordine. La borraccia tiene 2 litri, quindi da sola arriva al gilet: per gli altri serve un recipiente più grande, che si compra dallo stesso venditore.
- Gli attrezzi per raccogliere occupano un posto solo nella barra ed escono da soli: si usa sempre il migliore che si possiede, qualunque cosa si trascini nella barra.
- Il premio delle perfette resta attaccato alla spina: a terra vale già quanto varrà in tasca. La capienza conta le spine, non il valore.
- Pungendosi si perdono prima le spine addosso, poi quelle a terra. Svenendo si perdono solo quelle addosso.

### Acqua e riserva
**Deciso dall'utente (2026-12-29)**
1. Il corpo ha un minimo e un massimo. Ciò che si beve oltre il massimo va nella riserva.
2. La riserva cresce con i recipienti, in quest'ordine: borraccia, secchio, tanica, cisterna. La borraccia si compra alla macchinetta, in spine; gli altri tre dal venditore, in acqua (cambiato il 2026-12-31: prima erano tutti alla macchinetta).
3. La riserva paga i potenziamenti del venditore.
4. La cannuccia si infila nel rametto pulito oppure nel pezzo tagliato, che dà di più.

**Proposte di Claude, da provare.** Conti in `economia.py`.
- Il corpo tiene 1 litro. Senza recipiente, ciò che avanza si perde: è il motivo per comprare la borraccia.
- Cala prima il corpo. Dalla riserva si beve solo premendo un tasto: così la sete non consuma di nascosto ciò che si mette via per il venditore.
- Il venditore prende solo dalla riserva, mai dal corpo: comprare non fa svenire.
- Ogni recipiente costa quanto tiene quello prima, pieno. Con i contenitori per le spine fa una scala sola: 1, 2, 4, 10, 12, 25 e 40 litri. La schermata del venditore si apre sul prossimo meno caro.
- Dai conti, con il venditore ogni dieci minuti e chi gioca normalmente: gilet al minuto 20, secchio 30, marsupio 40, tanica 60, zaino 70, zaino grande 90, cisterna 120. Poi, senza richiami e trappole, il venditore non ha più niente da vendere.
- I recipienti non si rompono: perdere l'acqua messa via sarebbe frustrante.
- A mani nude un rametto chiede due minuti e mezzo e l'acqua basta appena. Con il coltellino si comincia ad accumulare.

| Zona | Sete, litri al minuto | Pezzo attaccato | Pezzo tagliato | Recipiente | Tiene | Prezzo |
|---|---|---|---|---|---|---|
| 1 | 0,15 | 0,3 l | 0,6 l | Borraccia | 2 l | 60 spine |
| 2 | 0,2 | 0,4 l | 0,8 l | Secchio | 10 l | 2 l |
| 3 | 0,25 | 1,5 l | 4 l | Tanica | 40 l | 10 l |
| 4 | 0,3 | 5 l | 15 l | Cisterna | 200 l | 40 l |
| 5 | 0,4 | 8 l | 30 l | Cisterna | 200 l | — |

### Sete e svenimento
Decisi dall'utente i malus fino allo svenimento (2026-12-29) e i tre gradini (2026-12-30). Nel prototipo ci sono; i numeri si cambiano con Tab.

| Acqua | Cosa succede |
|---|---|
| Sotto un quarto | Respiro pesante e colori che si spengono: è solo un avviso, la mano è ferma |
| A zero | La mano trema, il cerchio corre irregolare e ogni tanto fa sbagliare, la zona buona si stringe al 70%, i bordi dello schermo si chiudono e si riaprono con il respiro. Attorno alla goccia un anello rosso si accorcia |
| A zero da un minuto | Si sviene: buio, si perdono le spine in tasca, ci si risveglia alla macchinetta più vicina con mezza acqua |

- Il clic risponde sempre, fino allo svenimento. La camera non ondeggia, per chi ha il mal di mare.
- **Cerchio irregolare** (richiesta dell'utente, 2026-12-30): rallenta e accelera, trema con la mano e sulle spine medie e grandi ha un singhiozzo all'inizio. In media dura come sempre. L'effetto cresce avvicinandosi allo svenimento. Quando si beve è dimezzato; sulla propria mano non c'è.
- **Ogni puntura toglie acqua** (richiesta dell'utente, 2026-12-30): 4%, circa 16 secondi. A secco non accorcia il tempo che resta.
- Non si sviene mai a metà di un gesto, mentre si beve o davanti alla vetrina: lì il tempo si ferma o aspetta.
- Restano le spine già versate, le monete, gli attrezzi, le cannucce e le spine piantate nella mano.

### Attrezzi che si consumano
**Deciso dall'utente (2026-12-29)**
1. La durata si vede accanto all'oggetto in uso, con una barra come i punti vita.
2. A zero l'oggetto si rompe e non si usa più, un po' come quando la mano è piena di spine.
3. La prima cannuccia vale un solo uso.
4. Gli oggetti base si ricomprano alla macchinetta. Non deve pesare: deve esserci quasi abbondanza.

**Proposte di Claude, da provare**
- Un attrezzo si paga intero la prima volta. Dopo c'è il **ricambio**, che costa circa 20 secondi di lavoro e dura circa 12 minuti. I ricambi sono sempre in vendita, in un posto fisso.
- Se ne tengono fino a tre in tasca. Si cambia sul posto, senza tornare alla macchinetta.
- Ogni gesto consuma uno, una perfetta la metà. L'errore non consuma di più: costa già spine.
- Non si rompe mai a metà gesto. Sotto il 20% la barra lampeggia.
- Le mani non si rompono: con cinque spine si ha sempre una cannuccia, quindi non si resta mai bloccati.
- Le spine spese contano comunque per la pena: ricomprare non la allunga.
- La cannuccia d'argento del venditore non si rompe mai.

| Oggetto | Zona | Quanto dura | Ricambio in spine |
|---|---|---|---|
| Cannuccia di carta | 1 | 1 uso | 5 la prima, poi 10 per cinque |
| Cannuccia pieghevole | 2 | 10 usi | 40 |
| Cannuccia di metallo | 3 | 20 usi | 250 |
| Tubo da giardino | 4 | 20 usi | 1.500 |
| Pompa | 5 | 40 usi | 6.000 |
| Pinzette | 1 | 250 gesti | 20 |
| Pettine | 2 | 170 gesti | 40 |
| Nastro | 2 | 170 gesti | 80 |
| Pinza | 3 | 125 gesti | 170 |
| Rullo | 3 | 100 gesti | 350 |
| Rasoio | 4 | 100 gesti | 750 |
| Epilatore | 4 | 100 gesti | 1.500 |
| Decespugliatore | 5 | 85 gesti | 3.300 |
| Aspiraspine | 5 | 65 gesti | 7.000 |
| Coltellino | 1 e 2 | 25 tagli | 20 |
| Sega | 3 e 4 | 15 tagli | 200 |
| Motosega | 5 | 20 tagli | 5.000 |

**Quanto pesa ricomprare**, sul guadagno: al massimo il 12% per chi è alle prime armi, il 7% per chi gioca normalmente, il 5% per chi è bravo. Con borraccia e lame nuove si arriva al 23, 15 e 11%. Il 60% resta per il prossimo attrezzo: i prezzi degli attrezzi nuovi e le cinque ore non cambiano.

**I primi minuti, che insegnano il giro**
1. Si tolgono cinque spine a mani nude e si depositano.
2. Si compra la prima cannuccia, l'unica cosa che ci si può permettere.
3. Si finisce il rametto, si beve, la cannuccia si rompe.
4. Alla macchinetta ora c'è la confezione da cinque. Poi pinzette, coltellino e borraccia.

### Appunti della quinta diretta
**Deciso dall'utente (2026-12-29).** Dove il resto del documento dice altro, vale questo elenco.
1. Gli attrezzi si comprano solo alla macchinetta.
2. Il venditore vende due cose: ciò che chiama un aiutante per qualche minuto (un fischietto per il picchio, un cibo per il cinghiale) e ciò che tiene lontani i pericoli (trappola per serpenti, DDT per le formiche). Questi oggetti non si modellano e non si prendono in mano: si scelgono nella sua schermata e si usano da soli. *Dal 2026-12-30 vende anche i contenitori per le spine, e la schermata c'è:* vedi "Raccolta e capienza".
3. La sete ha i suoi malus, fino allo svenimento. *Nel prototipo c'è:* vedi "Sete e svenimento".
4. Al cactus, se il mouse resta fermo, si passa da soli alla spina sotto, lungo la costa; finita una costa si va a quella accanto. Se si muove il mouse la spina si sceglie a mano. Vale anche sul tronco, dove le spine più basse, vicino a terra, non si prendono.
5. In basso c'è una barra con cinque posti, tasti da 1 a 5, con la durata sopra ogni oggetto. Poi un inventario intero. *Nel prototipo la barra c'è:* gli oggetti prendono i posti nell'ordine in cui si comprano, lo stesso numero premuto di nuovo torna a mani nude, la cannuccia esce da sola. *Dal 2026-12-30 c'è anche l'inventario*, tasto I: si trascina un oggetto sulla barra, o lo si punta e si preme da 1 a 5. Ciò che si toglie dalla barra non ci torna da solo.
6. Bonus e malus vanno resi più chiari.
7. L'aiutante per l'acqua è il cinghiale: strappa le foglie del cactus, le spacca e le mette nei nostri recipienti, che così si riempiono. Non mangia più i cactus rimasti. Arriva nella zona 2, dove ci sono i fichi d'India con le foglie e il secchio; il picchio passa alla 4. Si costruisce quando il giro di gioco arriva lì.

**Da chiarire**
- Una spina scura del tronco vale 5 monete, come le spine grandi: con le pinzette sono 10 a gesto, più il premio. Il ricambio costa 20. È troppo generoso? I conti della curva contavano solo il numero di spine.
- Pinzetta d'oro e cannuccia d'argento del venditore sono attrezzi: passano alla macchinetta o escono?
- Radio, siero, polvere per formiche, fischietto e specchietto oggi stanno alla macchinetta: passano al venditore?
- Aiutanti a tempo invece che per sempre: i conti della curva (aiutanti e bonus ×1,6) sono da rifare.
- Manca il rimedio per lo scorpione.

### Zone
Ogni zona ha sempre le stesse cose: un cactus, due attrezzi per spinare, uno da taglio, un modo migliore per bere, cinque ritrovamenti e una macchinetta. Fino alla quarta anche un recipiente più grande. Dalla seconda in poi anche un aiutante e un pericolo nuovi.

| Zona | Dura | Cactus | Per spinare | Per tagliare | Per bere | Riserva | Aiutante | Pericolo |
|---|---|---|---|---|---|---|---|---|
| 1 | 35 min | Tondi e bassi | Mani nude, pinzette | Coltellino | Cannuccia di carta | Borraccia | — | Solo la sete |
| 2 | 50 min | Fichi d'India | Pettine di metallo, nastro adesivo | Coltellino | Cannuccia pieghevole | Secchio | Cinghiale | Formiche |
| 3 | 65 min | Cholla, che ti si attaccano addosso | Pinza da barbecue, rullo con la colla | Sega | Cannuccia di metallo | Tanica | Armadillo | Scorpione |
| 4 | 70 min | A botte, con le coste dritte | Rasoio, epilatore | Sega | Tubo da giardino | Cisterna | Picchio | Serpente |
| 5 | 80 min | Saguari, poi il Grande Saguaro | Decespugliatore, aspiraspine a zaino | Motosega | Pompa | Cisterna | Tutti e tre | Tutti e tre |

- **Perché quel cactus.** Il nastro vuole una pala piatta; la cholla si stacca e si attacca, quindi pinza e colla; il rasoio segue le coste della botte; ai saguari, altissimi, si arriva solo con un'asta o un tubo lungo.
- **Sete.** Nella prima ora è un problema da risolvere; dopo l'acqua diventa soprattutto denaro per il venditore.
- **Ciuffi.** Dalla cholla in poi le spine crescono a ciuffi e si contano tutte: 4 per ciuffo sulla cholla, 12 su botte e saguari. Bastano circa cento cactus in tutto il gioco.
- **Finale.** Il Grande Saguaro porta le ultime 100.000 spine, circa sette minuti. La milionesima si toglie a mani nude, con il gesto dell'inizio.

### Potenziamenti
Tre famiglie; il prossimo passo di ognuna è sempre in vendita. Gli aiutanti partono dalla zona 2: nella 1 il loro posto cambia ogni giorno come gli altri.
- **Tu:** contenitore per le spine (gilet, marsupio, zaino, zaino grande: vedi "Raccolta e capienza"), calli (allargano la zona utile di ogni attrezzo), cannucce (carta, pieghevole, metallo, tubo da giardino, pompa) e recipienti (borraccia, secchio, tanica, cisterna).
- **Attrezzi:** una fila sola, da spinare e da taglio insieme: pinzette, coltellino, pettine, nastro, pinza, sega, rullo, rasoio, epilatore, decespugliatore, motosega, aspiraspine. Ogni attrezzo per spinare rende il doppio del precedente.
- **Aiutanti:** picchio (becca le spine), armadillo (le porta alla macchinetta al posto tuo), cinghiale (strappa le foglie, le spacca e le mette nei recipienti). Ogni specie raddoppia a 10 e a 25.

**Curva**, dai conti di `curva_spine.py`: cinque ore, da una spina ogni 2-3 secondi a circa 320 al secondo. Gli attrezzi fanno ×512, aiutanti e bonus ×1,6.

| Attrezzo | Zona | Dura (min) | Spine al secondo | Spine per gesto | Pena scontata alla fine | Prezzo in spine |
|---|---|---|---|---|---|---|
| Mani nude | 1 | 10 | 0,4 | 1 | 0,02% | — |
| Pinzette | 1 | 25 | 0,8 | 2 | 0,1% | 150 |
| Pettine | 2 | 25 | 1,8 | 5 | 0,3% | 800 |
| Nastro | 2 | 25 | 3,7 | 11 | 0,7% | 1.700 |
| Pinza | 3 | 30 | 7,8 | 31 | 1,7% | 3.500 |
| Rullo | 3 | 35 | 17 | 80 | 4% | 9.000 |
| Rasoio | 4 | 35 | 35 | 170 | 9% | 22.000 |
| Epilatore | 4 | 35 | 73 | 370 | 20% | 46.000 |
| Decespugliatore | 5 | 40 | 154 | 920 | 46% | 97.000 |
| Aspiraspine | 5 | 40 | 323 | 2.600 | 100% | 230.000 |

- Un attrezzo da taglio costa circa un terzo di quello per spinare che lo precede nella fila.
- Lattine, sieri e altri consumabili non hanno un prezzo fisso: costano minuti di lavoro. Comune 1, non comune 3, raro 10.
- Il premio delle perfette oggi arriva a ×5: con i conti chi è bravissimo finisce in meno di 2 ore. Con un tetto di ×2 ne servono 3. Da provare.

### Pericoli
| Chi | Effetto |
|---|---|
| Serpente | Sete doppia finché non bevi o usi il siero |
| Scorpione | Mano bloccata per 20 secondi |
| Formiche | Rubano spine dalla sacca lasciata a terra |

### Macchinette
Una all'inizio, poi una per zona. Pagamento in spine. Un rimedio è in vendita solo dalla zona in cui compare il suo pericolo. Sette posti: 4 fissi (prossimo passo di Tu, Attrezzi, Aiutanti, più i ricambi) e 3 che cambiano ogni giorno di gioco, circa 10 minuti. Probabilità dei posti che cambiano, in percentuale:

| Rarità | Contenuto | Zona 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Comune | Crema solare, acqua di cactus in lattina, cerotti | 80 | 65 | 50 | 35 | 20 |
| Non comune | Siero, radio (ritmo +30%), polvere per formiche | 20 | 30 | 38 | 45 | 50 |
| Raro | Fischietto del secondino, specchietto contro i serpenti, cappello di paglia | 0 | 5 | 12 | 20 | 30 |

Garanzie: mai un oggetto già al massimo, mai tre posti inutili insieme, un raro sicuro dopo 4 giorni senza.

### Venditore
Muto e cupo: cappuccio scuro, nessun viso, stracci neri. Sotto gli stracci ha scarpe da clown, mai spiegate (nel concept approvato ha ancora i piedi fasciati: si cambiano nel modello). Arriva una volta per giorno di gioco, in un punto casuale, e resta tra 60 e 120 secondi. Non cammina mai: lo si trova già lì, fermo, e segue con lo sguardo chi si avvicina. Si compra con E, da vicino. Non ha musica: il vento si ferma, tutto tace, e all'orizzonte c'è una sagoma nera, senza luci. Non ha nessuna lanterna. Pagamento in acqua, solo dalla riserva. Prezzi in litri, da provare (oggetto piccolo, forte, raro): zona 1: 0,5, 1, 2; zona 2: 2, 4, 8; zona 3: 6, 12, 30; zona 4: 12, 25, 60; zona 5: 50, 100, 200. Un raro chiede da una a tre visite di risparmio. Quattro posti:
- raro permanente: pinzetta d'oro (una spina su 50 vale 25 monete, ma conta 1 per la pena), cannuccia d'argento, mappa del prossimo arrivo;
- un consumabile forte;
- un naso rosso da clown per gli aiutanti, da collezione;
- un ritrovamento di Konver che manca.

### Fascicolo Konver
Raccoglie i 25 ritrovamenti (`STORIA.md`, che non è nel repository per non rovinare la sorpresa). Una zona completa dà un piccolo bonus permanente.

### Barra della pena
I sette rulli della macchinetta contano tutte le spine che mancano, una a una. Due barre: la condanna intera e la zona, che si riempie in circa un'ora. Senza la seconda la prima sembra ferma: dopo un'ora e mezza è sotto l'1%. Paragoni, uno per zona: un quinto di riccio (1.000 spine), un riccio (5.000), un istrice (30.000), sei istrici (200.000), tutto il deserto (1.000.000).

### Recidivo, la modalità senza fine
New game plus in stile souls-like, dopo il finale.
- Si tengono attrezzi, aiutanti, bonus permanenti e fascicolo. Si perdono acqua, consumabili e spine.
- La pena raddoppia a ogni ciclo e tu diventi più veloce del 60%: il primo dura circa 1 ora e mezza, il settimo 6. Con la pena triplicata il settimo ne durerebbe 2.700.
- Se svieni le spine restano a terra: si recuperano, ma se svieni di nuovo prima sono perse. Vale solo qui.
- Una regola in più per ciclo, fino a +7: le spine ricrescono dopo un giorno; l'ombra dura la metà; i serpenti arrivano in coppia; il venditore resta 30 secondi; di notte fa freddo; le punture non guariscono da sole; le macchinette cambiano posto ogni giorno.
- Un ritrovamento nuovo per ciclo.
- Classifiche: ciclo più alto e fuga più veloce.

## Mondo e tono
Deserto fuori da Secca Vecchia, dal 1987 in poi. Buffo nei gesti, solitario nel paesaggio, cupo quando arriva il venditore. Il Grande Saguaro si vede da ogni punto. Look in `../01_concept/STYLE_BIBLE.md`.

## Perimetro della prima versione
- **Dentro:** la condanna con le cinque zone, il finale, Recidivo, i 25 ritrovamenti, classifiche locali.
- **Fuori:** co-op (deciso: giocatore singolo), Ergastolo, Cactus del giorno.
- **Prototipo:** un cactus con rami piccoli e un fusto, la mano, il cerchio da rilasciare al momento giusto, le pinzette, la cannuccia, il coltellino, la sete, una macchinetta. Domanda: spinare diverte per dieci minuti?

## Piattaforma e requisiti tecnici
PC, Unreal 5.9. Le classifiche online richiedono la pagina Steam del gioco.

## Rischi
- **Il gesto stanca.** Per questo il prototipo viene prima degli asset. Con il cerchio va misurato quante spine al minuto si tolgono: la curva parte da una ogni 2-3 secondi.
- **Troppe spine a schermo.** Solo il cactus davanti al giocatore ha spine singole; gli altri usano istanze.
- **Sete fastidiosa.** Si parte larga e si stringe solo in Recidivo.
- **Troppo simile a Drink the Ocean.** Ci separano sopravvivenza, storia di Konver, tono e luce.
- **Nome.** "Damn Cactus" non risulta su Steam, ma esiste "That Damn Grass". Verifica sui marchi prima di pubblicare.
