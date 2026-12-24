# DamnCactus — Game Design Document

Titolo di lavoro: DAMN CACTUS. I numeri sono valori di partenza: si correggono con il prototipo.

## Idea in due frasi
Sei condannato a togliere un milione di spine nel deserto, una alla volta, a mani nude. Le spine pagano gli attrezzi, l'acqua dei cactus ti tiene vivo, e ciò che trovi in giro racconta che cosa hai fatto a Konver.

## Pilastri (massimo 3)
1. **Il gesto.** Togliere una spina deve dare soddisfazione alla prima e alla milionesima.
2. **Da ridicolo a esagerato.** Si parte con due dita e si finisce con un phon a reazione.
3. **Il cactus è tutto.** Lavoro, moneta, acqua, ombra e indizi vengono dallo stesso oggetto.

## Giocatore
- Giocatore singolo, prima persona. Si vede solo la mano con la manetta, oppure solo l'attrezzo.
- Vuole vedere il deserto che si spoglia e capire cosa è successo. Condanna completa: circa 5 ore.

## Ciclo di gioco
- **Ogni 30 secondi:** spini, tagli le parti già spinate, bevi con la cannuccia.
- **Ogni 5 minuti:** depositi le spine alla macchinetta, compri, cerchi ombra o il venditore.
- **Ogni partita:** apri una zona nuova con cactus più grandi e altri cinque ritrovamenti.

## Regole e sistemi
- **Spine = moneta e pena.** Ogni spina depositata scala la condanna, anche se poi la spendi.
- **Acqua = vita e baratto.** Il venditore vuole acqua: bere o comprare è una scelta.
- **Cannuccia.** È il primo oggetto che serve per sopravvivere: senza, l'acqua dei cactus non si beve.
- **Taglio.** Si tagliano solo le parti già spinate, e i rami tagliati compaiono solo con un attrezzo da taglio. Più grande è il pezzo, più acqua dà.
- **Ombra.** Un cactus intero ripara dal sole. Tagliare il fusto toglie l'ombra per sempre.
- **Togliere una spina.** Tieni premuto e rilascia al momento giusto: vedi sotto.
- **Pungersi.** Se strappi, le spine restano nella mano e rallentano. Si tolgono con lo stesso gesto, in qualsiasi momento, anche esplorando. Ogni puntura lascia un graffio.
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
- Rilasci perfetti di fila: ritmo più veloce. Calli e forza dello strappo allargano la zona utile.
- Da un attrezzo all'altro cresce il numero di spine per gesto, non il numero di gesti: un milione di cerchi stancherebbe.

| Attrezzo | Variante del gesto |
|---|---|
| Mani nude | Un cerchio, una spina |
| Pinzette | Stesso cerchio, zona utile più larga |
| Pettine di metallo | Più cerchi in fila, uno per dente: un rilascio a ritmo per ognuno |
| Nastro adesivo | Tieni premuto per farlo aderire, rilascio secco per strappare tutto insieme |
| Pinza da barbecue | La cholla si muove: si tiene la presa dentro una zona che scappa |
| Epilatore | Si dosa la pressione: poca non prende, troppa lo inceppa |
| Rullo con la colla | Si tiene premuto mentre rotola e si rilascia prima che la colla si secchi |
| Aspiraspine a zaino | La pressione sale: si scarica prima che si intasi |
| Rasoio | Una passata lunga: si resta sulla linea e si rilascia in fondo |
| Phon a reazione | Si carica e si rilascia al massimo, senza surriscaldarlo |

### Zone
| Zona | Cactus | Attrezzi per spinare | Per tagliare | Acqua |
|---|---|---|---|---|
| 1 | Tondi e bassi | Mani nude, pinzette | Sega | 1 sorso a rametto |
| 2 | Fichi d'India | Pettine di metallo, nastro adesivo | Sega | 3 a pala |
| 3 | Cholla, che ti si attaccano addosso | Pinza da barbecue, epilatore | Sega | 5 a braccio |
| 4 | A botte | Rullo con la colla, aspiraspine a zaino | Sega | 12 a fusto |
| 5 | Saguari, poi il Grande Saguaro | Rasoio lungo come una tavola da surf, phon a reazione | Motosega | 30 a fusto |

### Potenziamenti
Tre famiglie; il prossimo passo di ognuna è sempre in vendita.
- **Tu:** sacca, forza dello strappo, calli, cannuccia (carta, pieghevole, tubo da giardino, pompa), borraccia.
- **Attrezzi:** i dieci della tabella. Ognuno rende circa il doppio del precedente.
- **Aiutanti:** picchio (becca le spine), armadillo (le raccoglie), cinghiale (mangia le pale). Ogni specie raddoppia a 10 e a 25.

Curva: da una spina ogni 2-3 secondi a circa 370 al secondo. Gli attrezzi fanno ×512, aiutanti e bonus il resto.

### Pericoli
| Chi | Effetto |
|---|---|
| Serpente | Sete doppia finché non bevi o usi il siero |
| Scorpione | Mano bloccata per 20 secondi |
| Formiche | Rubano spine dalla sacca lasciata a terra |

### Macchinette
Una all'inizio, poi una per zona. Pagamento in spine. Sei posti: 3 fissi (prossimo passo di Tu, Attrezzi, Aiutanti) e 3 che cambiano ogni giorno di gioco, circa 10 minuti. Probabilità dei posti che cambiano, in percentuale:

| Rarità | Contenuto | Zona 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Comune | Crema solare, bibita, cerotti | 80 | 65 | 50 | 35 | 20 |
| Non comune | Siero, radio (ritmo +30%), ombrellone, polvere per formiche | 20 | 30 | 38 | 45 | 50 |
| Raro | Fischietto del secondino, specchietto contro i serpenti, cappello di paglia | 0 | 5 | 12 | 20 | 30 |

Garanzie: mai un oggetto già al massimo, mai tre posti inutili insieme, un raro sicuro dopo 4 giorni senza.

### Venditore
Muto e cupo: cappuccio scuro, nessun viso, stracci neri. Sotto gli stracci ha scarpe da clown, mai spiegate (nel concept approvato ha ancora i piedi fasciati: si cambiano nel modello). Arriva una volta per giorno di gioco, in un punto casuale, e resta tra 60 e 120 secondi. Non ha musica: il vento si ferma, tutto tace, e all'orizzonte c'è una sagoma nera con una lanterna. Pagamento in acqua. Quattro posti:
- raro permanente: pinzetta d'oro (una spina su 50 vale 25 monete, ma conta 1 per la pena), cannuccia d'argento, mappa del prossimo arrivo;
- un consumabile forte;
- un naso rosso da clown per gli aiutanti, da collezione;
- un ritrovamento di Konver che manca.

### Fascicolo Konver
Raccoglie i 25 ritrovamenti (`STORIA.md`, che non è nel repository per non rovinare la sorpresa). Una zona completa dà un piccolo bonus permanente.

### Barra della pena
Mostra quanto manca con paragoni: un riccio (5.000 spine), un istrice (30.000).

### Recidivo, la modalità senza fine
New game plus in stile souls-like, dopo il finale.
- Si tengono attrezzi, aiutanti, bonus permanenti e fascicolo. Si perdono acqua, consumabili e spine.
- La pena si moltiplica per 3 a ogni ciclo. Il primo dura circa 2 ore.
- Se svieni le spine restano a terra: si recuperano, ma se svieni di nuovo prima sono perse. Vale solo qui.
- Una regola in più per ciclo, fino a +7: le spine ricrescono dopo un giorno; l'ombra dura la metà; i serpenti arrivano in coppia; il venditore resta 30 secondi; di notte fa freddo; le punture non guariscono da sole; le macchinette cambiano posto ogni giorno.
- Un ritrovamento nuovo per ciclo.
- Classifiche: ciclo più alto e fuga più veloce.

## Mondo e tono
Deserto fuori da Secca Vecchia, dal 1987 in poi. Buffo nei gesti, solitario nel paesaggio, cupo quando arriva il venditore. Il Grande Saguaro si vede da ogni punto. Look in `../01_concept/STYLE_BIBLE.md`.

## Perimetro della prima versione
- **Dentro:** la condanna con le cinque zone, il finale, Recidivo, i 25 ritrovamenti, classifiche locali.
- **Fuori:** co-op (deciso: giocatore singolo), Ergastolo, Cactus del giorno.
- **Prototipo:** un cactus con rami piccoli e un fusto, la mano, il cerchio da rilasciare al momento giusto, le pinzette, la cannuccia, la sete, una macchinetta. Domanda: spinare diverte per dieci minuti?

## Piattaforma e requisiti tecnici
PC, Unreal 5.9. Le classifiche online richiedono la pagina Steam del gioco.

## Rischi
- **Il gesto stanca.** Per questo il prototipo viene prima degli asset. Con il cerchio va misurato quante spine al minuto si tolgono: la curva parte da una ogni 2-3 secondi.
- **Troppe spine a schermo.** Solo il cactus davanti al giocatore ha spine singole; gli altri usano istanze.
- **Sete fastidiosa.** Si parte larga e si stringe solo in Recidivo.
- **Troppo simile a Drink the Ocean.** Ci separano sopravvivenza, storia di Konver, tono e luce.
- **Nome.** "Damn Cactus" non risulta su Steam, ma esiste "That Damn Grass". Verifica sui marchi prima di pubblicare.
