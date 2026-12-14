# BB Boy: Rich for a Day  (BiFu AI Video Contest S2)
Hashtags: #BiFu #BiFuAICreativeVideoContest #BBBoyLuxeLife (the official page's tag, not #BBBoy). Deadline Dec 26 23:59 UTC+8.

1. `python3 build_shots.py`  -> shots.json + SCRIPT.md (40 x 4s = 2:40). Edit the story there.
2. Colab/Kaggle free GPU: upload this folder, `python generate_shots.py s01 s10` in batches (clips/ is resumable).
3. `python make_voice.py` -> voice/*.wav cloned from assets/bbboy_voice.wav (listen, pick takes you like).
4. `./assemble.sh` -> BBBoy_RichForADay.mp4 with BiFu logo top-left. Add music/SFX in DaVinci Resolve or Shotcut.
5. Post publicly with the 3 hashtags, reply under BiFu's official X post, fill the registration form.

Checks before posting: BB Boy matches the sheet in every shot (reroll bad clips with a new seed), logo visible all the way through, length 30s-3min incl. credits.
Generation scripts are UNTESTED (no GPU here). Expect to tweak model names, resolution and VRAM settings.
