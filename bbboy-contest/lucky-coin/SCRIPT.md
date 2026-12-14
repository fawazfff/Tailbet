# BB Boy: The Lucky Coin  (3D, about 90 seconds)

**Theme fit:** "Rich in luck and friends" (Open Theme / Rich in Love). BB Boy ends up rich, but not from money.
**Cast:** BB Boy, plus **Pip**, a tiny round street musician with a ukulele and a hat (the buddy).
**Look:** 3D toy style. Grey rain at the start, warming to golden light by the end. BiFu logo top-left throughout.

---

## Narrator lines to record
Record each line as its own file (`vo01.wav` … `vo08.wav`). Use a warm, slightly amused storyteller voice,
like a bedtime story. Leave half a second of silence at each end. The times are when each line starts;
a line can run a bit short or long and I'll fit the edit to your recording.

| File | Starts | Line |
|---|---|---|
| vo01 | 0:01 | This is BB Boy. Rent is due, the fridge is empty… and his wallet is mostly air. |
| vo02 | 0:11 | Then, one rainy morning, luck rolled right up to his sneakers. One gold coin. |
| vo03 | 0:21 | He had big plans. Designer sneakers. A five-star dinner. A shiny new car. |
| vo04 | 0:33 | Turns out… one coin doesn't go very far. |
| vo05 | 0:39 | Then he heard it. A tiny musician, playing his heart out… to absolutely no one. |
| vo06 | 0:50 | BB Boy looked at his coin. Then at the empty hat. And he let it go. |
| vo07 | 0:59 | And something funny happened. He danced. Badly. People stopped. People laughed. And then… people gave. |
| vo08 | 1:16 | They split it right down the middle. Two bowls of noodles, one new friend… and the richest night of his life. |

(about 150 words)

---

## Shot list

**1. Broke (0:00–0:10)**: grey rainy street. BB Boy, deadpan, turns his pockets out. A moth flutters out of his
wallet. Close-up of the empty wallet.

**2. The coin (0:10–0:20)**: a glint in a puddle. A gold BiFu "B" coin rolls up and taps his sneaker. He picks it up and
his eyes go wide (the shocked face). A sparkle, then the music starts.

**3. Big plans (0:20–0:33)**: a quick montage, each beat ending in a fail.
- Sneaker boutique: he holds up the coin, sees the price tag $9,999, and slowly backs out.
- Fancy restaurant: the door closes in his face.
- Car showroom: he sits in a gold supercar, the car alarm goes off, and he slides out.

**4. Deflated (0:33–0:39)**: he sits on a bench in the rain, flipping the coin. Side-eye.

**5. Pip (0:39–0:50)**: music drifts in. Across the street, little Pip plays a ukulele beside an empty hat. People's
legs walk past without stopping. BB Boy watches.

**6. Letting go (0:50–0:59)**: he looks at the coin, then at the hat. He walks over and drops the coin in (*plink*).
Pip looks up and lights up.

**7. The dance (0:59–1:15)**: BB Boy starts dancing along, stiff and deadpan, which is the joke. A crowd gathers
(silhouettes), coins rain into the hat, the rain stops, and the sun breaks through. The colour turns warm.

**8. Rich night (1:15–1:28)**: a rooftop at sunset with string lights. BB Boy and Pip share two big bowls of noodles,
with the full hat between them. BB Boy closes his eyes and gives a big gold smile (the happy face).

**9. End card (1:28–1:33)**: "Rich is who you share it with." BiFu logo, plus #BiFu #BiFuAICreativeVideoContest #BBBoyLuxeLife.

---

## Sound (I make this)
Light lo-fi music that starts sad and rainy, turns upbeat at the dance, and goes warm at the end. Sound effects:
rain, a coin *ting*, a door slam, a car alarm, the ukulele, crowd laughter, coins clinking.
Your narration sits on top, and the music dips under it.

---

## Voice plan (AI, Kokoro, free)
- **Narrator:** `am_michael`, warm male storyteller, speed 0.9. Lines vo01–vo08 above, about 44 s in total.
- **BB Boy:** cute high-pitched babble (`af_nicole` pitched +5 semitones): `bb_hm` "Bah doo bwee?" (confused), `bb_what`, `bb_rich` "Rich?!" (coin shock), `bb_ohno` (price tag), `bb_hey` (dance giggle), `bb_noodles` "Noodles!", `bb_mmm` (eating).
- **Pip:** `pip_thanks` "Thank you!" (after the coin), `pip_go` "Let's go!" (dance start).
- Generate with `python voice/make_voice.py <kokoro model dir> voice/`. English subtitles: `voice/narration.srt` (times are the narrator starts above).
- Music: `real-music` skill (CC0 real strings, piano, harp, glockenspiel). SFX: earshot / Freesound CC0 via sfxwright, with licence records kept.
