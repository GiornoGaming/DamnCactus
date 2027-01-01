# DamnCactus: a che punto siamo e cosa puoi fare tu

Aggiornata: 2027-01-01. Si aggiorna a fine diretta.

Qui trovi tre cose: la strada che seguo io in diretta, i pezzi liberi che puoi prendere tu, e quelli che devono ancora aspettare. I pezzi liberi sono scelti apposta fuori dalla mia strada: puoi lavorarci mentre io vado avanti, senza che ci pestiamo i piedi.

## Come si prende un pezzo
1. Scegli un pezzo dalla tabella "Pezzi liberi". Uno alla volta.
2. Apri una **issue** con il titolo `Prendo in carico: <codice>`, per esempio `Prendo in carico: S1`. Se la issue c'è già, commenta lì. Da quel momento il pezzo è tuo.
3. Lavora sul tuo fork e mostra presto una prima prova nella issue: una bozza si corregge più facilmente di un lavoro finito.
4. Quando è pronto apri la **pull request** e collegala alla issue. La guardo io.

La issue dice "ci lavoro io", la pull request dice "ecco il lavoro". Se per due settimane non ci sono novità, il pezzo torna libero: nessun problema, basta dirlo.

I passaggi tecnici (fork, firma dei commit, licenze) sono in [CONTRIBUTING.md](CONTRIBUTING.md).

## Quanto ci abbiamo messo finora
Dal 22 al 29 dicembre 2026: cinque dirette più il lavoro fuori onda, circa 22 ore in tutto.

| Cosa | Tempo |
|---|---|
| Idea del gioco e otto disegni | la prima diretta |
| Primo prototipo del gesto e mano modellata | la seconda diretta |
| Primo cactus vero e mano animata, dentro al gioco | la terza diretta, circa 3 ore |
| Macchinetta, attrezzi e tre cactus nuovi | un pomeriggio, in media 20 minuti a modello |
| Il picchio, dal disegno al gioco | poco più di 3 ore |
| Sete e cannuccia | circa un'ora |
| Barra degli oggetti e pinzette | circa 2 ore |

Sono tempi miei, con Claude che lavora insieme a me. Non sono il metro per il tuo pezzo: prenditi il tempo che ti serve.

## La mia strada
Conto in dirette da circa due ore, non in date. Le prime due tappe sono abbastanza affidabili; dalla terza in poi sono stime larghe, da correggere quando avremo finito la zona 2 e sapremo quanto costa davvero una zona.

| Tappa | Cosa c'è dentro | Dirette |
|---|---|---|
| **1. Il prototipo completo** (siamo qui) | Già nel gioco, da provare bene: la sete fino allo svenimento, le spine da raccogliere da terra, la borraccia e la riserva d'acqua, la schermata del venditore. Manca il coltellino per tagliare i rametti | 3-4, contando la sesta del 30 dicembre |
| **Prova** | Domanda sola: togliere spine diverte per dieci minuti? Se la risposta è no, ci si ferma e si corregge prima di andare avanti | |
| **2. La zona 1 finita** | Il deserto vero, l'ombra, i suoni definitivi, le barre della condanna, il salvataggio, i primi ritrovamenti | 4-5 |
| **3. La zona 2** | Fichi d'India, pettine e nastro, il cinghiale che riempie i recipienti, le formiche ladre | 4-6 |
| **4. Le zone 3, 4 e 5** | Cholla, cactus a botte e saguari, con i loro attrezzi, aiutanti e pericoli | 10-16 |
| **5. Il gioco intero** | Finale, modalità Recidivo, menu e opzioni, prove, pagina del negozio | 5-7 |

**File su cui lavoro io.** Finché non è finita la tappa 1, niente pull request su questi: li cambio quasi a ogni diretta e il tuo lavoro andrebbe perso.
- In `07_progetti/unreal/DamnCactus/Source/DamnCactus/`: `Detenuto`, `Commercio`, `Bottega`, `Raccolta`, `Sete`, `Cannuccia`, `Pinzette`, `Macchinetta`, `Interfaccia`, `Scaffale`, `Inventario`, `Trucchi`, `ParametriSpina`.
- La mano, il venditore, la macchinetta e il deserto (sabbia, rocce, dune).

Hai trovato un errore lì dentro? Apri una issue e descrivilo: lo sistemo io.

## Pezzi liberi
Grandezza indicativa: **piccolo** una sera, **medio** un fine settimana, **grande** più settimane nel tempo libero.

| Codice | Pezzo | Per chi | Grandezza | Serve Unreal? | Serve per la tappa |
|---|---|---|---|---|---|
| **T1** | Installare il gioco da zero e dirci dove ti blocchi | chiunque | piccolo | sì | 1 |
| **T2** | Giocare 20 minuti e rispondere a cinque domande | chiunque | piccolo | sì | 1 |
| **S1** | Suoni del gesto della spina | suono | medio | no | 2 |
| **S2** | Suoni dell'acqua e della macchinetta | suono | medio | no | 2 |
| **S3** | Il vento del deserto | suono | piccolo | no | 2 |
| **S4** | Le voci degli animali | suono | medio | no | 3 |
| **D1** | Disegno di menu iniziale, pausa e opzioni | grafica | medio | no | 5 |
| **M4-M7** | Cannuccia pieghevole, cannuccia di metallo, tubo da giardino, pompa | 3D | medio, uno a testa | no | 3, 4 e 5 |
| **N1** | I conti degli aiutanti a tempo | numeri, Python | medio | no | 3 |
| **C1** | Il fico d'India montato in Unreal | C++ | grande | sì | 3 |
| **C2** | La cholla montata in Unreal | C++ | grande | sì | 4 |

**Non sai da dove partire?** T1 se vuoi solo dare una mano, S3 se fai suoni, M4 se modelli, C1 se programmi.

**Già fatti, non prenderli:** l'inventario (D2), il secchio, la tanica e la cisterna (M1, M2, M3). Sono nel gioco dalla fine di dicembre.

### T1. Installare il gioco da zero
Segui il [README](README.md) su un PC dove il gioco non c'è mai stato. Il progetto è in C++, quindi oltre a Unreal serve Visual Studio con gli strumenti per i giochi in C++.
**È finito quando:** nella issue ci sono i passaggi in cui ti sei bloccato, il messaggio d'errore e, se l'hai trovata, la soluzione. Può prenderlo più di una persona: PC diversi, problemi diversi.

### T2. Giocare e rispondere
Venti minuti nel livello di prova, poi cinque risposte nella issue:
1. La camera al cactus ti dà fastidio o mal di mare?
2. Il cerchio si legge bene mentre giochi?
3. L'acqua finisce troppo presto, troppo tardi o va bene?
4. Le pinzette costano poco, troppo o il giusto?
5. In quale momento ti sei annoiato?

**È finito quando:** ci sono le cinque risposte e la tua scheda video. Può prenderlo più di una persona.

### S1. Suoni del gesto della spina
Oggi sono suoni segnaposto fatti al computer. Servono quelli veri: `tensione` (mentre tieni premuto, un secondo che si ripete senza stacchi), `giusta`, `perfetta`, `presto` (hai lasciato troppo presto), `strappo` (troppo tardi, ti pungi), `pulito` (rametto finito), `serie` (il premio sale). È il suono che chi gioca sentirà di più in assoluto: deve restare piacevole anche dopo mille volte.
**Cosa consegni:** file WAV in `06_audio/sfx/` con gli stessi nomi dei segnaposto (`S_giusta.wav` e così via), 48 kHz e 24 bit, più una riga per file con fonte e licenza in `06_audio/FONTI_LICENZE.md` (se non c'è ancora, crealo). Per i suoni non tuoi va bene solo CC0 o CC BY.
**È finito quando:** ci sono tutti e sette. Nel gioco li metto io.

### S2. Suoni dell'acqua e della macchinetta
Stesse regole di S1. Servono `buca` (la cannuccia entra), `piega` (la cannuccia si piega), `sorso`, `vuoto` (il rametto è asciutto), `versa` (le spine nell'imbuto), `macchina` (compri e la spirale gira), `scegli`, `rotta` (l'oggetto si rompe).

### S3. Il vento del deserto
Due versioni di un minuto o più che si ripetono senza stacchi: una calma e una più forte. Oggi nel gioco non c'è nessun suono d'ambiente. Il vento conta: quando arriva il venditore si ferma, e tutto tace.

### S4. Le voci degli animali
Picchio, armadillo, cinghiale, serpente a sonagli, scorpione, formiche. Per ognuno due o tre versi o rumori brevi. I movimenti ci sono già: guardali nel livello `L_Vetrina` o sulla [bacheca](https://game.giornogaming.it/damncactus/).

### D1. Menu iniziale, pausa e opzioni
Oggi il gioco parte direttamente nel deserto. Serve un'idea disegnata, con lo strumento che vuoi, anche a mano. Lo stile c'è già e vale per tutte le schermate: si chiama «lo scaffale», smalto petrolio e targhette crema, come l'interno della macchinetta. Guarda [com'è l'inventario](web/01_concept/ui/interfaccia/interfaccia_A_inv_it01.jpg) e [la tavola dei pezzi](web/01_concept/ui/interfaccia/interfaccia_A_tavola_it01.jpg), poi leggi [lo stile del gioco](01_concept/STYLE_BIBLE.md): tre colori hanno un significato preciso e non si usano a caso (arancio la condanna, nero il venditore, strisce rosse e crema Konver).
**È finito quando:** ci sono le tre schermate in 16:9. Quale va nel gioco si sceglie con la chat.

### M4-M7. Cannucce, tubo e pompa
| Codice | Oggetto | A cosa serve | Zona |
|---|---|---|---|
| M4 | Cannuccia pieghevole | bere, 10 usi | 2 |
| M5 | Cannuccia di metallo | bere, 20 usi | 3 |
| M6 | Tubo da giardino | bere, 20 usi | 4 |
| M7 | Pompa | bere, 40 usi | 5 |

Si va in due tempi: **prima un disegno, poi il modello**. Non cominciare a modellare finché non c'è il mio ok sul disegno, così non butti via lavoro. Come riferimento per stile e peso guarda la borraccia (`02_modelli/props/borraccia/`) e la cannuccia di carta.
**È finito quando:** ci sono il file di Blender, l'FBX e le texture a 2048. I controlli della [scheda sulle forme dure](https://github.com/GiornoGaming/giochi/blob/main/_docs/metodo/13_forme_dure.md) li rifacciamo insieme nella pull request.

### N1. I conti degli aiutanti a tempo
Prima gli aiutanti erano per sempre, ora si chiamano per qualche minuto: i conti di `00_design/curva_spine.py` non tornano più. C'è anche da capire se il premio per le spine perfette, che oggi arriva a ×5, fa finire il gioco troppo in fretta a chi è bravo. Punto fermo: la condanna completa deve durare circa cinque ore.
**È finito quando:** lo script aggiornato gira e la pull request spiega in poche righe i numeri che proponi. I valori finali li decido io dopo averli provati.

### C1 e C2. Fico d'India e cholla in Unreal
I modelli sono pronti e approvati, con un file che dice dove va ogni pala, ogni braccio e ogni spina (`posizioni_fico.json` e `posizioni_cholla.json` in `02_modelli/props/cactus/`). Va scritto il codice che li monta in Unreal, disegnando le spine a gruppi per non appesantire il gioco. Per il saguaro è già fatto: parti da `Saguaro.cpp` e `script/saguaro_posti.py`.
**Dove lavori:** solo file nuovi (`Fico.cpp` o `Cholla.cpp`, il loro script) e un livello di prova tutto tuo.
**È finito quando:** le tre piante si vedono intere, ogni spina si può togliere da codice e la pull request ha una foto e i millisecondi a fotogramma. Raccolta e taglio vengono dopo, li collego io.

## Non ancora
Questi pezzi piacciono a tutti, ma oggi non si possono fare bene: manca qualcosa prima.

| Pezzo | Cosa manca |
|---|---|
| I gesti degli altri attrezzi (pettine, nastro, rullo…) | che la tappa 1 sia finita: usano tutti il codice che sto cambiando |
| Le regole di serpente, scorpione e formiche | che la sete e lo svenimento, appena entrati nel gioco, siano provati e confermati |
| Musica | decidere se il gioco la vuole: se ne parla con la chat |
| Nomi del circo e del paese, cactus guardiani | il voto della chat ([VOTO_CHAT.md](00_design/VOTO_CHAT.md)) |
| Testi e indizi della storia | niente: la storia la tengo io, per non rovinarla a chi gioca |

## Hai un'idea che non è in elenco?
Scrivila su Discord prima di costruirla. Se va d'accordo con [il documento del gioco](00_design/GDD.md) diventa un pezzo con il suo codice, e il primo a poterlo prendere sei tu.
