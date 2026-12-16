#!/bin/bash
# Rebuild the whole soundtrack from the script, sound first. Run from the-jar/:  bash audio/run_all.sh
set -e
S=${S:-/tmp/claude-0/s/247295131435/scratchpad}
SK=/home/user/Tailbet/.claude/skills/real-sound/scripts
(cd voice2 && $S/tts/bin/python record.py $S/kk $S/lines 2>&1 | grep -iv warn | tail -n 1)   # 1 voices
python3 voice2/timeline.py $S/lines out/timeline.json                                          # 2 lock timeline
python3 music2/score3.py out/timeline.json $S/mus/score_latest >/dev/null 2>&1                  # 3 score
cp $S/mus/score_latest.wav out/audio/score.wav
python3 audio/build_design.py                                                                   # 4 cues + design
python3.13 -I $SK/mix.py --root . --design audio/sounddesign.json --cues out/cues.json \
  --trace out/qa/adds.json --no-master --out out/audio/fxmusic.wav --stems out/audio/stems | grep premaster   # 5 mix
python3.13 voice2/final_mix.py $S/lines | tail -n 1                                             # 6 dialogue + master
HF_HUB_DISABLE_XET=1 python3.13 -I voice2/intelligibility.py out/timeline.json out/audio/soundtrack.wav 2>&1 | grep -E "UNCLEAR|MEAN"
python3.13 -I $SK/qa.py --root . --layers 2>&1 | grep -E "^\["                                 # 7 QA
