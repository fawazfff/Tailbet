# The Jar — lessons (hard rules, every revision note lands here)

## From the user's v1 rejection
1. A narrator talks through the whole film, explaining every beat. Never leave a stretch with only music unless the spec says so.
2. BB's voice must be clear and loud in the mix, never buried under music.
3. Never show BB's back on an entrance/exit beat that is about his feelings: stage him facing camera or 3/4.
4. Every person on screen is a full character: face, body, arms, hands. No faceless filler.
5. Places must read as the real thing: a hotel looks like a hotel (doorman, revolving door, gold lobby), a lounge has chandeliers, a marble bar, velvet seats, floor-to-ceiling windows.
6. Every visible movement has a sound with a visible cause. If you can't point at the cause, cut the sound.
7. Use the installed skills (earshot / real-sound / three-d-*) — don't hand-roll what a skill does.
8. Stills first, always. Nothing renders as motion before the user approves the stills for that scene.
9. No paid image generation. Blender only.

## Characters (v2 round 1 → round 2)
10. No stuck-on primitives: heads/bodies/hands/hair are single sculpted surfaces (metaball → mesh → subsurf).
11. Eyes big, set low, in sockets, with geometry lids. Shape language per character (round/square/long/pointy).
12. Skin colours are LINEAR values — pale sRGB-looking numbers wash out under AgX. Keep skin saturated.
13. Viewport subsurf off on generated meshes (memory blew up to 9 GB evaluating every character).

## From "studio-grade motion with AI" (user-supplied article)
14. Lock the sound first: narration + dialogue + music beat grid are recorded/timed before animation, and every big visual arrival lands on a confirmed accent.
15. Real recorded SFX (CC0: Freesound / Pixabay / Sonniss), not synthesized; every SFX has an on-screen cause.
16. No dead holds: every hold carries secondary motion (camera float, steam, rain, lantern sway, blinking, breathing). Measure near-still frames.
17. Never linear keyframes for character/camera motion: ease-out / bezier with overshoot-settle.
18. Watch AgX on whites/neon: check that whites aren't greyed and glows don't bleed onto dark objects.
19. Let beats breathe — don't cram; 60 s story is the budget, not a target to overfill.
20. Build proper assets before animating (sets, props, characters approved as stills).

## Places round 1
21. Rotation convention: characters face -Y at rot_z=0 and positive rot_z turns them toward +X. Always use places.face(loc, target) — guessing signs put BB's back to camera twice.
22. Never use Subdivision modifiers on many objects in Cycles 5.x: its OpenSubdiv path took 13 GB+ and got OOM-killed. Polygonize metaballs finer instead; boxes use a light bevel, no subsurf.
23. Hide AREA lights from camera (visible_camera=False) — an area light outside a window read as a white blown-out window.
24. AgX turns bright saturated emitters (red lanterns) white: keep emission low (≈0.7) and the base colour dark, and let point lights do the lighting.

## Places round 2 + sound options
25. World sky ramp position 0 is the horizon/below-horizon colour: a warm brown there turns every downward camera brown. Night = deep blue below the horizon.
26. Distance haze colour must match the sky at the horizon, or the far city reads as a different planet.
27. A dark character behind glass needs its own fill light from the camera side (hidden from camera).
28. Score at 80 BPM: one bar = 3 s = one story segment, so every visual arrival can sit on a downbeat.
29. "Music cut dead" is done in post with a 15 ms fade to true silence, not by note lengths (reverb tails leak).
30. Nobody passes through anybody or anything (user rule). jar3d/clearance.py checks every character against every other character and every solid prop with triangle-level BVH overlap; resolve() nudges to the nearest clear spot. Run on every still and every animated frame before rendering. First run found: Pip inside the cart, BB inside the bar counter, a guest's head in a chandelier, a guest inside a sofa.
31. Lock sound first: voices recorded -> segment lengths = lines + air, rounded to half a bar (1.5 s) -> score re-timed on that table (out/timeline.json). Film is now 85.5 s + 6 s end card.
32. Intelligibility is measured, not guessed: voice2/intelligibility.py runs Whisper on every line INSIDE the final mix. Formant-shifted kid voices blurred words; "Order up" never survived Kokoro -> "Noodles are ready!".
33. Speech babble (market crowd) masks speech worst; music duck 11 dB under the narrator, 16 dB under kid voices (same range as the piano), dialogue auto-levelled 16-17 dB over the bed in each line's window.
34. TTS cannot laugh (Whisper heard "bye bye bye"): laughs/giggles are real recordings.
35. A crashed step that leaves old index files poisons everything after it: one script rebuilds the chain (audio/run_all.sh).
36. Read matrix_world only after view_layer.update(): a stool read before the update put Pip at (0,0,0), 200 m down the street.
37. A kid behind a cart counter is invisible: Pip stands on a wooden step. Check every character is actually IN the frame, not just "placed".
38. Rain streaks must start ~3 m from the lens: one streak next to the camera became a white bar across BB's face.
39. "BB faces camera" is a hard gate: facing angle < 75 deg (a side-on run at 90 deg showed his back).
40. Low sun in a narrow street lights nothing: the sun must come from nearly overhead to read as summer.
41. Bake every pose on every frame from your own eased tracks (anim.py Act): Rig.key keys ALL channels, so sparse keys for
    one thing (a mouth) freeze everything else between keys. Rotation tracks interpolate the short way round.
42. A walk must start where the character stands: with no earlier key, interpolation slid BB from his staged spot to the
    walk start and spun him 180 deg (the facing gate caught it as "back to camera").
43. Clearance over motion: check sampled frames; fix by offsetting the whole baked path with delta_location (no re-bake).
    Prefilter with world bounding boxes before building meshes, or a lounge of metaball guests takes 25+ min per shot.
44. Glass blocks light too: hide it from camera AND shadow rays, or the character behind it renders grey and flat.
    A big bright ceiling right above a glossy black character becomes a grey sheen over him.
45. 2.39:1 crops the top/bottom of 16:9 compositions: frame heads for the letterbox (look targets lower, cameras farther).
46. Render cost decides the plan: 1280x536 at 8 samples + denoise is ~5-13 s/frame here (1920x804 at 16 = 70 s);
    render the letterbox area only and scale up in assembly. Probe 4 frames per shot at 640 px before the full run.
47. Never put a camera where a prop can sit between it and the hero (columns, lift posts, revolving-door wings):
    ray-cast camera -> eyes in the probe pass and list every hit.
