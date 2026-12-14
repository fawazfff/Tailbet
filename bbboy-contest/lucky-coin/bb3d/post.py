"""Finishing pass for rendered 3D frames: rain streaks, vignette, BiFu logo top-left, then encode with sound.
python3 post.py FRAMES_DIR OUT.mp4 [rain 0..1] [cues.json]"""
import sys, os, glob, json, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "render"))
import audio as A          # synth helpers from the 2D version (noise, filters, dings, epiano...)

FPS = 24
ASSETS = os.path.join(HERE, "..", "..", "assets")

def corner_logo():
    lg = Image.open(os.path.join(ASSETS, "logo_white.png")).convert("RGBA")
    w = 170; lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS); pad = 12
    plate = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle((0, 0, plate.width - 1, plate.height - 1), 14, fill=(0, 0, 0, 110))
    plate.alpha_composite(lg, (pad, pad)); return plate

class Rain:
    def __init__(self, W, H, n=420, seed=5):
        r = random.Random(seed)
        self.drops = [(r.uniform(-100, W + 100), r.uniform(0, H), r.uniform(900, 1500), r.uniform(18, 40), r.uniform(0.25, 0.8)) for _ in range(n)]
        self.W, self.H = W, H
    def draw(self, img, t, amount):
        if amount <= 0: return img
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        for i, (x, y0, v, L, a) in enumerate(self.drops):
            if i / len(self.drops) > amount: break
            y = (y0 + v * t) % (self.H + 80) - 40; xx = x + y * 0.12
            d.line((xx, y, xx + L * 0.12, y + L), fill=(210, 220, 235, int(90 * a)), width=1 if a < 0.6 else 2)
        layer = layer.filter(ImageFilter.GaussianBlur(0.6))
        img.alpha_composite(layer); return img

def vignette(W, H, strength=0.45):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    a = (np.clip(d - 0.55, 0, 1) / 0.9) ** 1.6 * 255 * strength
    v = np.zeros((H, W, 4), np.uint8); v[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    return Image.fromarray(v, "RGBA")

def soundtrack(n_frames, cues, path):
    SR = A.SR; total = n_frames / FPS; n = int(total * SR); out = np.zeros(n + SR * 4)
    def put(sig, t, g=1.0):
        i = int(t * SR); k = min(len(sig), len(out) - i)
        if k > 0: out[i:i + k] += np.asarray(sig[:k]) * g
    rain = cues.get("rain", 1.0)
    if rain:
        bed = A.norm(A.band(A.noise(total + 1), 500, 9000)) * 0.08 * rain
        put(bed * A.adsr(len(bed), 1.0, 1.0), 0)
        r = random.Random(2)
        for _ in range(int(total * 6 * rain)): put(A.ding(r.uniform(3000, 6000), 0.05, 0.03), r.uniform(0, total))
    for c in cues.get("sfx", []):
        t, name = c[0], c[1]; g = c[2] if len(c) > 2 else 1.0
        if name == "roll":
            d = c[3]; tt = A.t_(d); s = A.norm(A.band(A.noise(d), 150, 1200)) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt) ** 2) * 0.18
            put(s * A.adsr(len(s), 0.2, 0.3), t, g)
        else:
            put(A.SFX[name](), t, g)
    for t0, t1, mood in cues.get("music", []):
        moods = [(0, t0, "silence"), (t0, t1, mood)]
        m = A.music(moods, t1)[int(t0 * SR):]
        put(m * A.adsr(len(m), 1.5, 1.0), t0, 0.5)
    out = out[:n]; out = np.tanh(out / (np.max(np.abs(out)) or 1) * 1.4) * 0.85
    st = (np.stack([out, out], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

def main():
    frames_dir, out = sys.argv[1], sys.argv[2]
    rain_amt = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    cues = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
    files = sorted(glob.glob(os.path.join(frames_dir, "f*.png")))
    W, H = Image.open(files[0]).size
    rain, vig, logo = Rain(W, H), vignette(W, H), corner_logo()
    wav = out.replace(".mp4", ".wav"); soundtrack(len(files), cues, wav)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
                          "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i, f in enumerate(files):
        img = Image.open(f).convert("RGBA")
        rain.draw(img, i / FPS, rain_amt)
        img.alpha_composite(vig); img.alpha_composite(logo, (22, 18))
        p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    print("wrote", out)

if __name__ == "__main__":
    main()
