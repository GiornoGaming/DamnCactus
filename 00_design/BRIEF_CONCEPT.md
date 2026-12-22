# Brief dei concept — DamnCactus

Approvato dall'utente il 2026-12-22. Cosa è stato generato davvero sta in `../01_concept/PROMPT_LOG.md`.

Funzionano con `_tools/concept.py` o incollati a mano in diretta: prima il blocco fisso, poi il prompt.

## Blocco fisso (copia di `../01_concept/STYLE_BIBLE.md`, che comanda)
```
Art style: colorful first-person cartoon game world rendered like a high-end animated feature film. Shapes: handcrafted stop-motion puppet volumes, chunky and slightly oversized, sculpted creases and faint tool marks, big readable silhouettes, softly beveled edges, long thin spines. Match the style, materials, colors and light of the reference image, not its composition. Light and materials are physically accurate: waxy cactus skin with subsurface scattering, translucent spines that catch the light, real sand grain, scratched metal, dusty worn paint. Lighting: one hard desert sun as key, warm bounce light from the sand, cool sky fill, crisp contact shadows, soft ambient occlusion, light dust haze and aerial perspective in the distance. Sky: saturated deep blue with huge sculpted puffy clouds. Camera: wide first-person game camera, eye level, clean uncluttered composition with open space, natural exposure, filmic tone mapping. Palette: warm orange sand, teal-green cactus, deep blue sky, prison orange for man-made objects. No black outlines, no cel shading, no flat two-tone shadows, no plastic toy surfaces, no HDR look. No text, no labels, no user interface, no watermark.
```

## Giro 1: scena chiave, tre gradi di cartoon
Stessa scena, luce e camera: cambiano solo le forme, come un lookdev a una variabile. 16:9, 2K.
```
First-person game view in an open desert. The only part of the player that is visible is one floating cartoon hand: it enters from the lower right corner, large in the frame and strongly foreshortened, and it ends cleanly at a heavy steel handcuff with three links of broken chain. No arm, no sleeve, no body. Thumb and forefinger pinch one single spine and pull it out of a round, waist-high cactus in the center of the frame. Half of the cactus is already bare and smooth, with tiny dots where the spines were; the other half is still covered in spines. A plain yellow paper straw is stuck into a small cut arm of the cactus, one drop of clear water at its tip. A small pile of plucked spines lies on the sand. In the middle distance stands one lonely orange vending machine. Far on the horizon rises one gigantic saguaro cactus as big as a mountain. The upper left and upper right corners are clean open sky. Mid-morning sun from the left. Funny and lonely mood. Shape language: <VARIANTE>
```
- **A, essenziale** (`chiave_essenziale`), la più vicina a Drink the Ocean: `extremely simplified, almost primitive volumes, balloon-like fingers, a perfectly round cactus with about forty fat cone-shaped spines.`
- **B, bitorzoluto** (`chiave_bitorzoluto`): `chunky but lumpy and crooked volumes, thick fingers with big knuckles and bitten nails, a leaning pear-shaped cactus with deep ribs and spines of mixed length.`
- **C, miniatura** (`chiave_miniatura`): `handcrafted stop-motion puppet volumes, oversized hand with sculpted creases and faint tool marks, a squat cactus with uneven rows of long thin spines.`

## Esito del giro 1
L'utente ha scelto la C, miniatura, così com'è (2026-12-22). È in `../01_concept/_bibbia/` e va allegata a ogni prompt. La mano è quella dell'immagine, con il moncone dietro la manetta.

## Giro 2: dopo la tua scelta
La vincente entra in `_bibbia/` e la sua riga di forme sostituisce quella del blocco fisso.

1. **Famiglia dei cactus** (`cactus_famiglia`, 16:9)
```
Lineup of five desert cacti side by side on orange sand, from smallest to largest, full bodies visible, midday light: a small round pincushion cactus, a prickly pear with flat pads, a bristly cholla with loose segments on the ground, a thick ribbed barrel cactus, a tall saguaro with three arms. Each one has a clearly different spine size and density. On each cactus one part is already plucked bare and one small arm is cut, showing wet translucent flesh. A steel bucket next to the smallest one gives the scale.
```
2. **Macchinetta** (`macchinetta`, 3:4)
```
A lonely chunky vending machine half sunk in the desert sand, three-quarter view, full object visible. Dented sheet metal, sun-bleached orange paint, sand piled against one side. Behind the cracked glass hang tweezers, a metal comb, a roll of tape and a pocket knife on spiral hooks. Instead of a coin slot it has a wide metal funnel overflowing with cactus spines, and a mechanical counter with blank rolling drums. A small solar panel is tied on top with wire. Late morning light, long contact shadow.
```
3. **Venditore** (`venditore`, 16:9)
```
First-person game view. A tall, silent, sinister merchant stands motionless on an empty dune, a few steps away. He is wrapped from head to ground in layers of torn black rags and wears a deep dark hood; inside the hood there is only blackness, no face, no eyes. One hand wrapped in black cloth holds a dim lantern. Under his half-open cloak, strange goods hang from strings in the shadow: golden tweezers, glass jars of water, a silver straw, one small red clown nose. He is the only black shape in a warm colorful world. Dusk, low sun behind him, thin rim light on the edges of the rags, no wind, dust hanging still in the air. Dark, quiet, unsettling mood.
```
4. **Attrezzi** (`attrezzi_fila`, 16:9)
```
Ten chunky tools laid out in a row on a worn canvas cloth on the sand, from humble to absurd, clear silhouettes, even spacing: a plain yellow paper straw, small tweezers, a metal comb, a roll of tape covered in spines, barbecue tongs, a 1980s electric epilator repaired with tape, a paint roller dripping with glue, a home-made backpack vacuum full of spines, a safety razor as long as a surfboard, a small jet engine turned into a hair dryer. Every tool is used, repaired and dusty.
```
5. **Gioco avanzato** (`gioco_avanzato`, 16:9): l'attrezzo da solo e l'escalation
```
First-person game view, late in the game. Only the tool is visible: a giant safety razor as long as a surfboard enters from the lower right corner, strongly foreshortened, with no hand and no arm, shaving a wide clean stripe down a tall saguaro while hundreds of spines fly off. Around it a busy crew of chunky animals with big expressive eyes works with enthusiasm: woodpeckers pulling spines, armadillos carrying them on their backs, a peccary chewing a cactus pad, a circus elephant drinking from a cut trunk with a red clown nose on. Many bare cacti in the background. Bright midday light, joyful chaos.
```
6. **Pericoli** (`pericoli`, 16:9)
```
First-person game view, looking down at the shade of a half-plucked cactus. The same floating hand with steel handcuff as in the reference image pulls back in the lower right corner, three spines stuck in its fingers. A chunky coiled rattlesnake with an annoyed face raises its head next to a dropped bucket of spines, a glossy scorpion lifts its tail, a line of ants carries away single spines like spears. The shadow of a circling vulture falls on the sand. Harsh noon light, tense but funny.
```
7. **Ritrovamenti di Konver** (`ritrovamenti_konver`, 16:9)
```
First-person game view, close to a large cactus at sunset. A yellowed, torn official document is skewered on several long spines; one spine has pierced the page exactly where a word is missing. The same floating hand with steel handcuff as in the reference image carefully pulls the spine that holds the paper. On the sand below: crumpled handwritten notes, a ripped newspaper page with a blurred photo of a smiling clown, an old cassette recorder half buried, a scrap of red and cream striped fabric. Writing is only unreadable scribbles. Long warm light, melancholic and mysterious mood.
```
8. **Finale** (`finale_mongolfiera`, 16:9)
```
Wide first-person game view of the end of the desert. A saguaro cactus as big as a mountain, completely bare and smooth, has split open from top to bottom like a flower. From inside rises an old hot air balloon with a patched red and cream striped envelope and an empty wicker basket, a cut rope hanging below it. Golden hour, volumetric light pouring out of the opening, dust and a few last spines floating in the air, strong aerial perspective, immense scale. Hopeful, with something not quite right.
```
