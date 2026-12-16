"""Intelligibility gate: transcribe every line out of the MIX (voice + music) with Whisper and score word hits.
Run: python3 -I intelligibility.py TIMELINE MIX.wav   (needs transformers + librosa)"""
import sys, json, re, numpy as np, soundfile as sf, librosa
from transformers import pipeline
tl = json.load(open(sys.argv[1])); y, sr = sf.read(sys.argv[2]); y = y.mean(1) if y.ndim > 1 else y
asr = pipeline("automatic-speech-recognition", model="openai/whisper-base.en")
norm = lambda t: re.sub(r"[^a-z ]", " ", t.lower().replace("bb", "b b").replace("eighty-eight", "eighty eight")).split()
bad, tot = [], []
for l in tl["lines"]:
    a, b = int((l["start"] - 0.1) * sr), int((l["end"] + 0.15) * sr)
    x = librosa.resample(y[a:b].astype(np.float32), orig_sr=sr, target_sr=16000)
    got = asr(x)["text"]; w = norm(l["text"]); g = norm(got)
    hit = sum(t in g for t in w) / max(1, len(w)); tot.append(hit)
    flag = "" if hit >= 0.75 else "  <-- UNCLEAR"
    if flag: bad.append(l["id"])
    print(f'{l["id"]:9s} {hit:.2f} | {l["text"]} -> {got.strip()}{flag}')
print(f"MEAN {np.mean(tot):.2f}  unclear: {bad or 'none'}")
