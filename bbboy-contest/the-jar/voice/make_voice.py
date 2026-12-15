"""The Jar: short character lines only (no narrator). Kokoro (kokoro-onnx).
Run: python make_voice.py MODELDIR OUTDIR -> OUTDIR/<id>.wav (24k mono) + lines.json with durations."""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, OUT = sys.argv[1], sys.argv[2]
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
# (id, who, text, voice, speed, pitch_semitones)
L = [
 ("bb_laugh1", "bb", "Ha ha!", "af_bella", 1.05, 3),
 ("pip_laugh1", "pip", "Hee hee!", "af_nicole", 1.05, 6),
 ("bb_ooh", "bb", "Ooooh...", "af_bella", 0.85, 2),
 ("pip_noodles1", "pip", "Noodles?", "af_nicole", 1.0, 6),
 ("bb_saving1", "bb", "Saving!", "af_bella", 1.0, 3),
 ("pip_noodles2", "pip", "Noodles?", "af_nicole", 0.92, 5),
 ("bb_saving2", "bb", "Saving!", "af_bella", 1.08, 3),
 ("bb_hello", "bb", "Hello?", "af_bella", 0.95, 3),
 ("bb_hi", "bb", "Hi...?", "af_bella", 0.9, 2),
 ("bb_laugh2", "bb", "Ha ha ha!", "af_bella", 1.05, 3),
 ("bb_pip", "bb", "Pip!", "af_bella", 1.0, 3),
 ("pip_back", "pip", "You're back!", "af_nicole", 1.0, 6),
 ("bb_mmm", "bb", "Mmm!", "af_bella", 1.0, 3),
 ("bb_laugh3", "bb", "Ha ha ha!", "af_bella", 1.0, 3),
 ("pip_laugh2", "pip", "Hee hee hee!", "af_nicole", 1.05, 6),
]
info = {}
for i, who, text, voice, sp, pitch in L:
    a, sr = k.create(text, voice=voice, speed=sp, lang="en-us")
    p = f"{OUT}/{i}.wav"; sf.write(p, a.astype(np.float32), sr)
    if pitch:
        r = 2 ** (pitch / 12)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-af", f"asetrate={sr*r},aresample={sr},atempo={1/r}", p[:-4] + "_p.wav"], check=True)
        os.replace(p[:-4] + "_p.wav", p)
    d = sf.info(p).duration
    info[i] = {"who": who, "text": text, "dur": round(d, 2)}; print(i, who, round(d, 2))
json.dump(info, open(f"{OUT}/lines.json", "w"), indent=1)
