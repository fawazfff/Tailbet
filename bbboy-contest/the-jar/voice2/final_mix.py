"""Final soundtrack: dialogue on top of mix.py's premaster (music + ambience + effects), then master.py (-14 LUFS).
Run from the-jar/: python3 voice2/final_mix.py LINES_DIR  -> out/audio/soundtrack.wav (+ dialogue stem)"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
LD = sys.argv[1]; tl = json.load(open("out/timeline.json"))
bed, sr = sf.read("out/audio/fxmusic.wav"); n = len(bed); d = np.zeros(n)
for l in tl["lines"]:
    x, r = sf.read(f"{LD}/{l['id']}.wav"); x = x.mean(1) if x.ndim > 1 else x
    x = resample_poly(x, sr, r)
    g = {"N": 1.0, "BB": 0.95, "PIP": 0.95, "DOOR": 0.95}[l["role"]] * (0.6 if l["id"] == "s06_bb" else 1.0)
    i = int(l["start"] * sr); j = min(n, i + len(x)); x = x[: j - i]
    # auto-level: the line's speech RMS sits >= 16 dB over the bed under it (narrator 17 dB)
    rms = lambda v: np.sqrt(np.mean(v ** 2) + 1e-12)
    bed_r = rms(bed[i:j].mean(1)); want = bed_r * 10 ** ((17 if l["role"] == "N" else 16) / 20)
    gain = max(want / rms(x), 0.45 / rms(x) * 0.12) * g   # never quieter than a sensible floor
    d[i:j] += x * gain
sf.write("out/audio/stems/dialogue.wav", d, sr, subtype="PCM_24")
y = bed + d[:, None]
k = int(0.03 * sr); y[:k] *= np.linspace(0, 1, k)[:, None]   # true silence on sample 0
k = int(0.5 * sr); y[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
sf.write("out/audio/premaster_full.wav", y, sr, subtype="FLOAT")
subprocess.run([sys.executable, "-I", "/home/user/Tailbet/.claude/skills/real-sound/scripts/master.py",
                "out/audio/premaster_full.wav", "out/audio/soundtrack.wav", "--json", "out/qa/master.json"], check=True)
