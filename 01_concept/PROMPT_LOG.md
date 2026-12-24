# Registro prompt — DamnCactus

Una voce per generazione tenuta, la più recente in alto. Serve a rifare o variare un'immagine mesi dopo.

## Modello di voce
```
### AAAA-MM-GG — <file prodotto>
- Modello:
- Riferimenti inviati:
- Prompt:
- Esito: approvato / scartato / da rifare — nota
```

### 2026-12-24 — personaggi/venditore_tavola_destra_it02.png e venditore_tavola_sinistra_it03.png
- Modello: nessuno, ritocco locale (`_sandbox/AssetFurnaceProva/ritocca_lato.py`, `prepara_viste.py`)
- Riferimenti inviati: nessuno
- Prompt: nessuno. Da destra_it01 tolti i fantasmi; sinistra_it03 e' il lato destro specchiato con la fascia della cintura di sinistra_it02; stessa altezza del fronte
- Esito: in prova

### 2026-12-24 — personaggi/venditore_tavola_sinistra_it02.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: ../../_sandbox/AssetFurnaceProva/ingresso/v_specchio.png
- Prompt: Small local edit of this exact image, a strict side profile. Change only the objects on the belt: replace the golden tweezers at the front of the waist with a thin bent silver drinking straw seen from the side, and add a second identical corked glass jar right behind the first one, partly behind the thumb, with a small matte red ball touching it. Everything else stays pixel-identical: the camera stays exactly at 90 degrees, the hood opening points to the left edge and its inside stays hidden, only one arm is visible, same silhouette, same feet, same size, same position, same light, same flat grey background.
- Esito: superato da it03. Profilo giusto; cannuccia troppo alta e pallina troppo grande

### 2026-12-24 — personaggi/venditore_tavola_sinistra_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: ../../_sandbox/AssetFurnaceProva/ingresso/v_specchio.png, personaggi/venditore_tavola_fronte_it01.png
- Prompt: Edit the first reference image. It is the left side profile of a character, facing the left edge of the picture. Keep the figure, silhouette, pose, hood, cloak, hand, feet, size, position, light and flat grey background exactly as they are. Change only the goods hanging from the belt on this hip: instead of one jar and the golden tweezers, there are two corked glass jars side by side with a small red ball touching the rear jar, and at the very front of the belt the bent silver straw. The second reference image shows the front of the same character and how these goods look.
- Esito: scartato. E' un tre quarti, non un profilo: due riferimenti insieme fanno girare la figura

### 2026-12-24 — personaggi/venditore_tavola_retro_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: personaggi/venditore_tavola_fronte_it01.png
- Prompt: The same subject as in the reference image, seen from directly behind: the camera has moved 180 degrees around it. Same A-pose, same proportions, same size and same position in the frame. The outline matches the reference mirrored: the same width at every height, both arms at the same angle with the hands at the same height. The torn cloak hangs straight down and covers the back, the back of the hood is one closed rounded cloth. Keep the colours, materials and design consistent with the reference. Soft flat even lighting, plain light grey background.
- Esito: in prova. Combacia con il fronte (scarto di scala 1%)

### 2026-12-24 — personaggi/venditore_tavola_destra_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: personaggi/venditore_tavola_fronte_it01.png
- Prompt: The side view from a turnaround sheet of the same subject as in the reference image: seen exactly from its right side, in strict orthographic profile, its front pointing to the right edge of the picture and its back to the left edge, nothing of its front turned to the camera. Same A-pose: the near arm hangs in the plane of the body, seen from the side, the hand at the same height as in the reference. Same proportions, same size, hood top and feet at the same heights in the frame. The hood opening faces right, the cloak hangs straight down behind the back on the left. On the near hip hangs one corked glass jar, with the golden tweezers just in front of it. Keep the colours, materials and design consistent with the reference. Soft flat even lighting, plain light grey background.
- Esito: superato da it02. Profilo giusto, ma restano i fantasmi delle braccia frontali

### 2026-12-24 — personaggi/venditore_tavola_fronte_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: personaggi/venditore_it01.png
- Prompt: Edit the reference character into a model sheet front view for 3D modelling. Keep the same character: same chunky stylised proportions, same deep hood with an empty dark hollow and no face, same layered torn cloth on the shoulders, same wrapped torso, torn skirt, bandaged arms, legs and feet, same goods hanging from the belt (three corked glass jars, golden tweezers, bent silver straw, small red ball). Change only this: strict orthographic front view at chest height, perfectly symmetrical relaxed A-pose, both arms straight and angled down about 45 degrees, clearly separated from the body and from the cloak, both hands empty and open with fingers slightly spread, feet at shoulder width and pointing at the camera. The cloak hangs straight down behind the back, still, narrow enough that the arms and hands are fully visible against the background. The cloth is charcoal grey-black, light enough that every fold and bandage is readable. Soft even studio lighting without coloured light, no rim light, no cast shadow, no glow. Plain flat light grey background, whole figure from hood to feet inside the frame, filling 85 percent of the height. No lantern, no text.
- Esito: in prova. Posa ad A, luce piatta, identita' tenuta; palmi verso il corpo, non in basso

### 2026-12-22 — props/cactus_famiglia_it03.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png, props/cactus_famiglia_it02.png
- Prompt: Edit the second image. Keep everything exactly as it is: composition, bucket, sand, sky, the shapes, color and skin of all five cacti, and the two largest cacti on the right with their spines. Change only the three smaller cacti on the left (the small round one, the prickly pear with flat pads, the branching cholla): they are missing their spines. Add spines to the right half of each of these three, in the same ivory translucent material as the spines on the two large cacti. The small round cactus gets about twenty thin medium-length spines on its right half. The prickly pear gets a few short thick spines on its right-hand pads. The cholla gets a very dense coat of fine spines on its right-hand branches and on the loose segments on the ground. The left half of each stays plucked and smooth with tiny pale dots.
- Esito: approvato dall'utente (2026-12-22). Cinque sagome e cinque tipi di spina distinti. I tre piccoli hanno spine su entrambi i lati

### 2026-12-22 — ambienti/gioco_avanzato_it02.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png, ambienti/gioco_avanzato_it01.png
- Prompt: Edit the second image. Keep its composition, the animals, their poses, the saguaro, the flying spines and the giant razor coming from the lower right corner with no hand. Change three things. First, the razor removes only the spines and never the skin: the wide shaved stripe on the saguaro is smooth intact teal-green skin with tiny pale dots where the spines were, no pale flesh, no peeled bark. Second, all surfaces match the first image: handcrafted stop-motion puppet look, matte and dusty, sculpted creases and faint tool marks, long ivory translucent spines, the razor in scratched worn steel instead of shiny chrome. Third, the bare cacti in the background are smooth teal-green, not dry wood.
- Esito: approvato dall'utente (2026-12-22). Pelle intatta e acciaio consumato. La striscia ha ancora un bordo rialzato; animali piu' lucidi della scena chiave

### 2026-12-22 — props/cactus_famiglia_it02.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png, props/cactus_famiglia_it01.png
- Prompt: Edit the second image. Keep its composition, the five cactus species, their order and size, the bucket, the sand and the sky. Change only how the cacti are made: rebuild them in the exact style of the cactus in the first image, as handcrafted stop-motion puppet cacti with smooth waxy teal-green skin, soft sculpted ribs, and far fewer, long, thick, ivory translucent spines that can be counted one by one. Remove every carved wound in the skin. Instead, on each cactus the left half is plucked: smooth intact teal-green skin with only tiny pale dots where the spines were. The right half still has its spines. Each cactus has exactly one small arm or pad cut clean at the tip, showing wet pale green flesh.
- Esito: superato da it03. Stile giusto, ma i tre cactus piccoli hanno perso le spine

### 2026-12-22 — ambienti/pericoli_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: First-person game view, looking down at the shade of a half-plucked cactus. The same floating hand with steel handcuff as in the reference image pulls back in the lower right corner, three spines stuck in its fingers. A chunky coiled rattlesnake with an annoyed face raises its head next to a dropped bucket of spines, a glossy scorpion lifts its tail, a line of ants carries away single spines like spears. The shadow of a circling vulture falls on the sand. Harsh noon light, tense but funny.
- Esito: approvato dall'utente (2026-12-22). Serpente, scorpione, formiche e avvoltoio ci sono. L'ombra dell'avvoltoio e' confusa; il secchio e' in piedi e non rovesciato

### 2026-12-22 — ambienti/finale_mongolfiera_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: Wide first-person game view of the end of the desert. A saguaro cactus as big as a mountain, completely bare and smooth, has split open from top to bottom like a flower. From inside rises an old hot air balloon with a patched red and cream striped envelope and an empty wicker basket, a cut rope hanging below it. Golden hour, volumetric light pouring out of the opening, dust and a few last spines floating in the air, strong aerial perspective, immense scale. Hopeful, with something not quite right.
- Esito: approvato dall'utente (2026-12-22). Apertura e mongolfiera funzionano. Il saguaro non sembra grande come una montagna; verde meno turchese della scena chiave

### 2026-12-22 — props/ritrovamenti_konver_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: First-person game view, close to a large cactus at sunset. A yellowed, torn official document is skewered on several long spines; one spine has pierced the page exactly where a word is missing. The same floating hand with steel handcuff as in the reference image carefully pulls the spine that holds the paper. On the sand below: crumpled handwritten notes, a ripped newspaper page with a blurred photo of a smiling clown, an old cassette recorder half buried, a scrap of red and cream striped fabric. Writing is only unreadable scribbles. Long warm light, melancholic and mysterious mood.
- Esito: approvato dall'utente (2026-12-22). Foglio infilzato, mangianastri, giornale e stoffa a strisce leggibili. Scritte finte da rifare con i testi di STORIA.md

### 2026-12-22 — ambienti/gioco_avanzato_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: First-person game view, late in the game. Only the tool is visible: a giant safety razor as long as a surfboard enters from the lower right corner, strongly foreshortened, with no hand and no arm, shaving a wide clean stripe down a tall saguaro while hundreds of spines fly off. Around it a busy crew of chunky animals with big expressive eyes works with enthusiasm: woodpeckers pulling spines, armadillos carrying them on their backs, a peccary chewing a cactus pad, a circus elephant drinking from a cut trunk with a red clown nose on. Many bare cacti in the background. Bright midday light, joyful chaos.
- Esito: superato da it02. Il rasoio sbucciava il cactus; cactus sullo sfondo secchi

### 2026-12-22 — props/attrezzi_fila_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: Ten chunky tools laid out in a row on a worn canvas cloth on the sand, from humble to absurd, clear silhouettes, even spacing: a plain yellow paper straw, small tweezers, a metal comb, a roll of tape covered in spines, barbecue tongs, a 1980s electric epilator repaired with tape, a paint roller dripping with glue, a home-made backpack vacuum full of spines, a safety razor as long as a surfboard, a small jet engine turned into a hair dryer. Every tool is used, repaired and dusty.
- Esito: approvato dall'utente (2026-12-22). Ci sono tutti e dieci. Il rasoio sembra di misura normale, non lungo come una tavola da surf

### 2026-12-22 — props/macchinetta_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: A lonely chunky vending machine half sunk in the desert sand, three-quarter view, full object visible. Dented sheet metal, sun-bleached orange paint, sand piled against one side. Behind the cracked glass hang tweezers, a metal comb, a roll of tape and a pocket knife on spiral hooks. Instead of a coin slot it has a wide metal funnel overflowing with cactus spines, and a mechanical counter with blank rolling drums. A small solar panel is tied on top with wire. Late morning light, long contact shadow.
- Esito: approvato dall'utente (2026-12-22). Le spine escono dal fondo dell'imbuto invece di entrare nella macchina; cifre sul contatore

### 2026-12-22 — personaggi/venditore_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: First-person game view. A tall, silent, sinister merchant stands motionless on an empty dune, a few steps away. He is wrapped from head to ground in layers of torn black rags and wears a deep dark hood; inside the hood there is only blackness, no face, no eyes. One hand wrapped in black cloth holds a dim lantern. Under his half-open cloak, strange goods hang from strings in the shadow: golden tweezers, glass jars of water, a silver straw, one small red clown nose. He is the only black shape in a warm colorful world. Dusk, low sun behind him, thin rim light on the edges of the rags, no wind, dust hanging still in the air. Dark, quiet, unsettling mood.
- Esito: approvato dall'utente (2026-12-22). Nessun volto, unica figura nera. Gambe e piedi fasciati in vista; il naso rosso e' appoggiato a un barattolo

### 2026-12-22 — props/cactus_famiglia_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: _bibbia/chiave_miniatura_it01.png
- Prompt: Lineup of five desert cacti side by side on orange sand, from smallest to largest, full bodies visible, midday light: a small round pincushion cactus, a prickly pear with flat pads, a bristly cholla with loose segments on the ground, a thick ribbed barrel cactus, a tall saguaro with three arms. Each one has a clearly different spine size and density. On each cactus one part is already plucked bare and one small arm is cut, showing wet translucent flesh. A steel bucket next to the smallest one gives the scale.
- Esito: superato da it02. Cactus realistici, lontani dalla scena chiave; ferite scavate nella pelle

### 2026-12-22 — esplorazione/chiave_miniatura_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: nessuno
- Prompt: First-person game view in an open desert. The only part of the player that is visible is one floating cartoon hand: it enters from the lower right corner, large in the frame and strongly foreshortened, and it ends cleanly at a heavy steel handcuff with three links of broken chain. No arm, no sleeve, no body. Thumb and forefinger pinch one single spine and pull it out of a round, waist-high cactus in the center of the frame. Half of the cactus is already bare and smooth, with tiny dots where the spines were; the other half is still covered in spines. A plain yellow paper straw is stuck into a small cut arm of the cactus, one drop of clear water at its tip. A small pile of plucked spines lies on the sand. In the middle distance stands one lonely orange vending machine. Far on the horizon rises one gigantic saguaro cactus as big as a mountain. The upper left and upper right corners are clean open sky. Mid-morning sun from the left. Funny and lonely mood. Shape language: handcrafted stop-motion puppet volumes, oversized hand with sculpted creases and faint tool marks, a squat cactus with uneven rows of long thin spines.
- Esito: approvato dall'utente così com'è (2026-12-22). Unica con la spina davvero in mano mentre esce dal cactus; materiali giusti. Da correggere: moncone di avambraccio oltre la manetta; mano arancione; spine su entrambi i lati invece che su meta'; braccio della cannuccia non tagliato

### 2026-12-22 — esplorazione/chiave_bitorzoluto_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: nessuno
- Prompt: First-person game view in an open desert. The only part of the player that is visible is one floating cartoon hand: it enters from the lower right corner, large in the frame and strongly foreshortened, and it ends cleanly at a heavy steel handcuff with three links of broken chain. No arm, no sleeve, no body. Thumb and forefinger pinch one single spine and pull it out of a round, waist-high cactus in the center of the frame. Half of the cactus is already bare and smooth, with tiny dots where the spines were; the other half is still covered in spines. A plain yellow paper straw is stuck into a small cut arm of the cactus, one drop of clear water at its tip. A small pile of plucked spines lies on the sand. In the middle distance stands one lonely orange vending machine. Far on the horizon rises one gigantic saguaro cactus as big as a mountain. The upper left and upper right corners are clean open sky. Mid-morning sun from the left. Funny and lonely mood. Shape language: chunky but lumpy and crooked volumes, thick fingers with big knuckles and bitten nails, a leaning pear-shaped cactus with deep ribs and spines of mixed length.
- Esito: scartato. Mano e cactus con piu' carattere. Fuori stile: contorni scuri e resa da illustrazione dipinta. Da correggere anche: avambraccio oltre la manetta

### 2026-12-22 — esplorazione/chiave_essenziale_it01.png
- Modello: gemini-3-pro-image
- Riferimenti inviati: nessuno
- Prompt: First-person game view in an open desert. The only part of the player that is visible is one floating cartoon hand: it enters from the lower right corner, large in the frame and strongly foreshortened, and it ends cleanly at a heavy steel handcuff with three links of broken chain. No arm, no sleeve, no body. Thumb and forefinger pinch one single spine and pull it out of a round, waist-high cactus in the center of the frame. Half of the cactus is already bare and smooth, with tiny dots where the spines were; the other half is still covered in spines. A plain yellow paper straw is stuck into a small cut arm of the cactus, one drop of clear water at its tip. A small pile of plucked spines lies on the sand. In the middle distance stands one lonely orange vending machine. Far on the horizon rises one gigantic saguaro cactus as big as a mountain. The upper left and upper right corners are clean open sky. Mid-morning sun from the left. Funny and lonely mood. Shape language: extremely simplified, almost primitive volumes, balloon-like fingers, a perfectly round cactus with about forty fat cone-shaped spines.
- Esito: scartato. Forme e materiali giusti. Da correggere: avambraccio oltre la manetta; mano arancione (colore riservato alla pena); cannuccia nel corpo e non in un braccio tagliato; spina gia' staccata; nuvole negli angoli alti

