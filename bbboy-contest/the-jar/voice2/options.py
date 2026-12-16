"""Voice audition reels for The Jar v2 (Kokoro, free/offline). One reel per role, options in order with gaps.
Run: tts-python options.py MODELDIR OUTDIR"""
import sys, os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
SR = 24000

def say(text, voice, speed, semis, formant="preserved", lang="en-us"):
    a, sr = k.create(text, voice=voice, speed=speed, lang=lang)
    tmp = f"{OUT}/_t.wav"; sf.write(tmp, a.astype(np.float32), sr)
    if semis:
        r = 2 ** (semis / 12)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", f"rubberband=pitch={r}:formant={formant}", tmp + ".wav"], check=True)
        os.replace(tmp + ".wav", tmp)
    x, _ = sf.read(tmp); return x

ROLES = {
 "narrator": ("High above the city, on floor eighty-eight, was the place everyone dreamed of. "
              "But far below, in the busy night market, a little noodle cart kept the street warm.",
              [("am_onyx", 0.92, -1.0), ("am_michael", 0.9, -1.5), ("bm_george", 0.92, -1.0), ("bm_fable", 0.92, -1.5), ("am_fenrir", 0.9, -1.0)]),
 "bb": ("One day... I'll go up there! Sorry Pip, I'm saving!",
        [("af_sky", 1.0, 2.5), ("am_puck", 1.0, 4.0), ("af_bella", 1.0, 3.0), ("af_nova", 1.0, 2.0)]),
 "pip": ("Order up! Noodles, BB? You're back!",
         [("af_heart", 1.05, 4.0), ("am_puck", 1.08, 5.5), ("af_kore", 1.05, 4.5)]),
 "doorman": ("Welcome to the Luxe Life, sir.",
             [("bm_daniel", 0.9, -1.0), ("bm_lewis", 0.9, -0.5), ("am_santa", 0.9, 0.0)]),
}
for role, (text, opts) in ROLES.items():
    reel = []
    for i, (v, sp, st) in enumerate(opts):
        x = say(text, v, sp, st, formant="shifted" if role in ("bb", "pip") else "preserved")
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.8
        sf.write(f"{OUT}/{role}_{i+1}_{v}.wav", x, SR)
        reel += [x, np.zeros(int(SR * 1.2))]
        print(role, i + 1, v, round(len(x) / SR, 2))
    sf.write(f"{OUT}/{role}_options.wav", np.concatenate(reel), SR)
os.remove(f"{OUT}/_t.wav")
