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
- **Acqua = vita e baratto.** Il venditore vuole acqua: bere o comprare è una scelta.
- **Cannuccia.** È il primo oggetto che serve per sopravvivere: senza, l'acqua dei cactus non si beve. Da sola, infilata in un punto spinato, dà un sorso piccolo: per averne di più bisogna tagliare.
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

### Zone
Ogni zona ha sempre le stesse cose: un cactus, due attrezzi per spinare, uno da taglio, una cannuccia o borraccia migliore, cinque ritrovamenti e una macchinetta. Dalla seconda in poi anche un aiutante e un pericolo nuovi.

| Zona | Dura | Cactus | Per spinare | Per tagliare | Acqua | Per bere | Aiutante | Pericolo |
|---|---|---|---|---|---|---|---|---|
| 1 | 35 min | Tondi e bassi | Mani nude, pinzette | Coltellino | 1 sorso a rametto | Cannuccia di carta | — | Solo la sete |
| 2 | 50 min | Fichi d'India | Pettine di metallo, nastro adesivo | Coltellino | 3 a pala | Cannuccia pieghevole | Picchio | Formiche |
| 3 | 65 min | Cholla, che ti si attaccano addosso | Pinza da barbecue, rullo con la colla | Sega | 5 a braccio | Borraccia | Armadillo | Scorpione |
| 4 | 70 min | A botte, con le coste dritte | Rasoio, epilatore | Sega | 12 a fusto | Tubo da giardino | Cinghiale | Serpente |
| 5 | 80 min | Saguari, poi il Grande Saguaro | Decespugliatore, aspiraspine a zaino | Motosega | 30 a fusto | Pompa | Tutti e tre | Tutti e tre |

- **Perché quel cactus.** Il nastro vuole una pala piatta; la cholla si stacca e si attacca, quindi pinza e colla; il rasoio segue le coste della botte; ai saguari, altissimi, si arriva solo con un'asta o un tubo lungo.
- **Sete.** Cresce con la zona, così un pezzo tagliato basta per 2 minuti all'inizio e per 5 alla fine, e l'acqua resta utile fino in fondo.
- **Ciuffi.** Dalla cholla in poi le spine crescono a ciuffi e si contano tutte: 4 per ciuffo sulla cholla, 12 su botte e saguari. Bastano circa cento cactus in tutto il gioco.
- **Finale.** Il Grande Saguaro porta le ultime 100.000 spine, circa sette minuti. La milionesima si toglie a mani nude, con il gesto dell'inizio.

### Potenziamenti
Tre famiglie; il prossimo passo di ognuna è sempre in vendita. Gli aiutanti partono dalla zona 2: nella 1 il loro posto cambia ogni giorno come gli altri.
- **Tu:** sacca (tiene sempre circa 5 minuti di lavoro), calli (allargano la zona utile di ogni attrezzo), cannuccia e borraccia (carta, pieghevole, borraccia, tubo da giardino, pompa).
- **Attrezzi:** una fila sola, da spinare e da taglio insieme: pinzette, coltellino, pettine, nastro, pinza, sega, rullo, rasoio, epilatore, decespugliatore, motosega, aspiraspine. Ogni attrezzo per spinare rende il doppio del precedente.
- **Aiutanti:** picchio (becca le spine), armadillo (le porta alla macchinetta al posto tuo), cinghiale (mangia i cactus rimasti nelle zone già passate, pale e spine comprese). Ogni specie raddoppia a 10 e a 25.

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
Una all'inizio, poi una per zona. Pagamento in spine. Un rimedio è in vendita solo dalla zona in cui compare il suo pericolo. Sei posti: 3 fissi (prossimo passo di Tu, Attrezzi, Aiutanti) e 3 che cambiano ogni giorno di gioco, circa 10 minuti. Probabilità dei posti che cambiano, in percentuale:

| Rarità | Contenuto | Zona 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Comune | Crema solare, acqua di cactus in lattina, cerotti | 80 | 65 | 50 | 35 | 20 |
| Non comune | Siero, radio (ritmo +30%), polvere per formiche | 20 | 30 | 38 | 45 | 50 |
| Raro | Fischietto del secondino, specchietto contro i serpenti, cappello di paglia | 0 | 5 | 12 | 20 | 30 |

Garanzie: mai un oggetto già al massimo, mai tre posti inutili insieme, un raro sicuro dopo 4 giorni senza.

### Venditore
Muto e cupo: cappuccio scuro, nessun viso, stracci neri. Sotto gli stracci ha scarpe da clown, mai spiegate (nel concept approvato ha ancora i piedi fasciati: si cambiano nel modello). Arriva una volta per giorno di gioco, in un punto casuale, e resta tra 60 e 120 secondi. Non cammina mai: lo si trova già lì, fermo, e segue con lo sguardo chi si avvicina. Si compra con E, da vicino. Non ha musica: il vento si ferma, tutto tace, e all'orizzonte c'è una sagoma nera, senza luci. Non ha nessuna lanterna. Pagamento in acqua. Quattro posti:
- raro permanente: pinzetta d'oro (una spina su 50 vale 25 monete, ma conta 1 per la pena), cannuccia d'argento, mappa del prossimo arrivo;
- un consumabile forte;
- un naso rosso da clown per gli aiutanti, da collezione;
- un ritrovamento di Konver che manca.

### Fascicolo Konver
Raccoglie i 25 ritrovamenti (`STORIA.md`, che non è nel repository per non rovinare la sorpresa). Una zona completa dà un piccolo bonus permanente.

### Barra della pena
I tre rulli della macchinetta contano le migliaia di spine che mancano; nelle ultime mille contano le spine una a una. Due barre: la condanna intera e la zona, che si riempie in circa un'ora. Senza la seconda la prima sembra ferma: dopo un'ora e mezza è sotto l'1%. Paragoni, uno per zona: un quinto di riccio (1.000 spine), un riccio (5.000), un istrice (30.000), sei istrici (200.000), tutto il deserto (1.000.000).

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
