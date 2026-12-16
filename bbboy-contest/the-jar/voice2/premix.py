"""Voice + music premix on the locked timeline (music ducks ~13 dB under each line). Run: python3 premix.py TIMELINE LINES_DIR MUSIC OUT"""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
tl = json.load(open(sys.argv[1])); LD, MU, OUT = sys.argv[2:5]
m, sr = sf.read(MU); n = len(m); v = np.zeros(n); duck = np.zeros(n)
for l in tl["lines"]:
    x, r = sf.read(f"{LD}/{l['id']}.wav")
    if x.ndim > 1: x = x.mean(1)
    x = resample_poly(x, sr, r); i = int(l["start"] * sr); j = min(n, i + len(x))
    v[i:j] += x[: j - i] * (0.9 if l["role"] != "N" else 1.0)
    a, b = max(0, i - int(0.15 * sr)), min(n, j + int(0.3 * sr)); duck[a:b] = 1
k = int(0.12 * sr); duck = np.convolve(duck, np.ones(k) / k, "same")
g = 10 ** (-13 * duck / 20)   # 13 dB under speech: the ending reprise masked v1 lines
y = m * g[:, None] * 0.8 + v[:, None] * 0.55
y /= max(1.0, np.abs(y).max() / 0.95)
sf.write(OUT, y, sr, subtype="PCM_24")
