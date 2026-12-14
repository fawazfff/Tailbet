# BB Boy: Rich for a Day  (BiFu AI Video Contest S2, theme "BB Boy: The Luxe Life")

**Finished video:** `out/BBBoy_RichForADay.mp4` (2:47, 1280x720, BiFu logo top-left on every frame).

Story ("Rich for a Day" direction, twist ending): BB Boy gets a one-day tycoon pass: penthouse, butler robot,
every sneaker in the shop, convertible, yacht, private jet, rooftop party, a vault of coins. Nothing impresses him.
At midnight the pass runs out. Back home with a cup of noodles and his last gold coin used as a coaster,
he finally smiles. "Best day ever." End card: "Rich is whatever makes you smile."

## Rebuild the video (CPU only, about 1 minute)
    python3 make_cutouts.py          # cut the official BB Boy poses + props out of their white backgrounds
    cd render && python3 render.py   # renders every shot, builds the soundtrack, writes out/BBBoy_RichForADay.mp4
    python3 render.py --stills       # preview frames in out/stills/
    python3 render.py --only s07     # re-render one shot, then run render.py again to rebuild the final file

- `render/shots.py`: the film, one function per shot (timing, camera, subtitles, sound cues). Edit here.
- `render/lib.py`: drawing kit (character, coins, props, backgrounds, effects, logo).
- `render/audio.py`: original synthesized music that follows each scene's mood, sound effects, and BB Boy's
  lines voiced as cartoon "gibberish" made from syllables of the official `assets/bbboy_voice.wav`.

## Optional AI upgrade (needs a GPU, e.g. free Colab)
`build_shots.py`, `generate_shots.py`, `make_voice.py`, `assemble.sh` are the earlier AI pipeline (LTX-Video
image-to-video + XTTS voice clone). Untested here. Use them to replace individual shots or voice lines.

## Posting checklist (deadline Dec 26, 23:59 UTC+8)
1. Post the video publicly with **#BiFu #BiFuAICreativeVideoContest #BBBoyLuxeLife**.
2. Reply under BiFu's official contest post on X with the video link + a one-line description.
3. Fill in the registration form. Both 2 and 3 are required.
