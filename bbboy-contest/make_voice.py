"""Clone the BB Boy voice from assets/bbboy_voice.wav and speak every voice line in shots.json.
UNTESTED. Needs a GPU or lots of patience on CPU.  pip install coqui-tts
XTTS-v2 weights are non-commercial (CPML): fine for a contest entry, check before commercial use."""
import json, os
from TTS.api import TTS
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
os.makedirs("voice", exist_ok=True)
for s in json.load(open("shots.json")):
    if s["voice"]:
        tts.tts_to_file(text=s["voice"], speaker_wav="assets/bbboy_voice.wav",
                        language="en", file_path=f"voice/{s['id']}.wav")
        print("voice", s["id"])
