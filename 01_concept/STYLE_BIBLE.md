# Style bible — DamnCactus

Memoria visiva del gioco. Ogni generazione di concept parte da qui (vedi `../../_docs/CONCEPT-MEMORIA.md`).

## Stile a parole
Stato: fissato dall'utente il 2026-12-22 con la scena chiave C, approvata così com'è.

- Genere visivo: cartoon nelle forme, fotorealistico in luce e materiali. Prima persona: si vede solo la mano o l'attrezzo.
- Forme: da pupazzo in stop-motion fatto a mano, volumi pieni e un po' fuori scala, pieghe scolpite, leggeri segni di attrezzo, spine lunghe e sottili.
- Palette: sabbia arancio, cactus verde petrolio, cielo blu pieno con nuvole enormi.
- Luce: un solo sole duro, rimbalzo caldo dalla sabbia, riempimento freddo dal cielo, contact shadows nette, foschia leggera.
- Spine: chiare e sottili quelle che si possono prendere, scure e grosse quelle che no. Il colore dice sempre la verità, su ogni cactus.
- Materiali: PBR. Buccia cerosa con subsurface scattering, spine traslucide, metallo graffiato, vernice impolverata.
- Ambiente (scelta dell'utente del 2026-12-30): rocce, terreno e tutto ciò che fa da sfondo sono quasi veri, con il dettaglio nitido delle scansioni e i nostri colori. Cartoon è ciò che si tocca o si muove: cactus, mano, attrezzi, macchinetta, animali, venditore. Il contrasto è voluto.
- Come si porta una scansione allo stile: il tratto che la fa riconoscere si ingrandisce (il masso in bilico quasi una volta e mezza), crepe più leggere, volumi un po' più pieni, tinta per tre quarti nostra con sopra la grana della foto. Rocce da mattone a terracotta, più rosse della sabbia; mai arancio pieno, che è la pena. Procedimento: `07_progetti/blender/rocce/nostra_roccia.py`.
- Cosa evitare: contorni neri, ombre piatte a due toni, superfici di plastica, scritte nelle immagini.

### La mano
Vale la mano della scena chiave: una sola mano che entra da destra, pelle bruna, meno arancione del disegno (scelta dell'utente del 2026-12-24), con grana leggera, graffi e pieghe, manetta di acciaio con un pezzo di catena arrugginita e un corto moncone arrotondato dietro. Mai un braccio che continua, una manica o un corpo. Con un attrezzo in uso si vede solo l'attrezzo.

### Interfaccia: lo scaffale
Scelta dell'utente del 2026-12-30: **vale per tutta l'interfaccia, quella di oggi e quella che arriverà** (menu, pausa, opzioni compresi).
- Pezzi: smalto petrolio consumato, targhette crema con le viti, vani scuri, acciaio, tasti crema. È l'interno della macchinetta portato sullo schermo.
- Un solo font: Roboto Bold Condensed, mai sotto i 20 px a 1080p. Niente scritte sospese: ogni scritta sta su una targhetta. Fanno eccezione i numeri che volano via e gli aiuti con i tasti.
- Arancio solo nella cornice del contatore della pena; nero solo dal venditore; strisce mai. Ciò che è scelto ha il bordo crema.
- Una schermata nuova si compone con i pezzi che ci sono; un pezzo nuovo entra prima in `07_progetti/ui/stile_scaffale.json` e nella tavola.

### Tre colori con un significato
| Colore | Vuol dire | Dove si usa |
|---|---|---|
| Arancio carcere | la pena | macchinette, cavigliera |
| Nero | il venditore | solo lui |
| Strisce rosse e crema | Konver | mongolfiera, stoffe, resti del circo. Il rosso pieno si può usare sugli attrezzi, ma mai insieme alla crema |

### Riferimento
Drink the Ocean (Fizzbox): camera, attrezzo in primo piano, forme e inquadratura pulita. Le sue immagini non si mandano al generatore: si descrive a parole.

## Blocco di prompt fisso
Testo incollato identico in ogni richiesta.

```
Art style: colorful first-person cartoon game world rendered like a high-end animated feature film. Shapes: handcrafted stop-motion puppet volumes, chunky and slightly oversized, sculpted creases and faint tool marks, big readable silhouettes, softly beveled edges, long thin spines. Match the style, materials, colors and light of the reference image, not its composition. Light and materials are physically accurate: waxy cactus skin with subsurface scattering, translucent spines that catch the light, real sand grain, scratched metal, dusty worn paint. Lighting: one hard desert sun as key, warm bounce light from the sand, cool sky fill, crisp contact shadows, soft ambient occlusion, light dust haze and aerial perspective in the distance. Sky: saturated deep blue with huge sculpted puffy clouds. Camera: wide first-person game camera, eye level, clean uncluttered composition with open space, natural exposure, filmic tone mapping. Palette: warm orange sand, teal-green cactus, deep blue sky, prison orange for man-made objects. No black outlines, no cel shading, no flat two-tone shadows, no plastic toy surfaces, no HDR look. No text, no labels, no user interface, no watermark.
```

## Immagini canoniche
File in `_bibbia/`. Si aggiunge solo dopo approvazione esplicita.

| File | Cosa fissa | Approvata il |
|---|---|---|
| `chiave_miniatura_it01.png` | stile generale, palette, luce, mano, primo cactus, macchinetta | 2026-12-22 |

Le otto immagini del giro 2 sono approvate come concept dei loro asset e restano nelle loro cartelle. Nella bibbia resta solo la scena chiave, perché ogni immagine messa qui viene allegata a tutte le richieste.

## Modello e impostazioni
- Modello: Nano Banana 3 (`gemini-nano-banana-3`), da `_tools/concept.py`
- Risoluzione: 2K
- Formato: 16:9; 3:4 per la macchinetta
