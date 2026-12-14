"""Soundtrack: original synthesized music (follows each shot's mood), synthesized sound effects, and BB Boy's
voice lines made from syllable grains of the official voice file (assets/bbboy_voice.wav), cartoon-gibberish style."""
import math, random, re, wave
import numpy as np
from lib import ROOT

SR = 44100
BPM = 100; BEAT = 60 / BPM
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(d * SR)) / SR
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def noise(d): return rng.standard_normal(int(d * SR))

def band(x, lo=0, hi=SR / 2):
    """FFT band filter with soft edges."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if lo > 0: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi < SR / 2: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))

def norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1; return x / m * peak

def adsr(n, a=0.005, r=0.1):
    e = np.ones(n); na = max(1, int(a * SR)); nr = min(n, max(1, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e

# ------------------------------------------------------------------ instruments
def epiano(f, d=1.6, v=0.5):
    t = t_(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4.5) \
        + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 7)
    s *= 1 + 0.15 * np.sin(2 * np.pi * 4.5 * t)
    return s * adsr(len(t), 0.003, 0.2) * v

def pad(f, d=2.4, v=0.25, bright=False):
    t = t_(d); s = 0
    for det in (-0.25, 0, 0.27):
        ph = 2 * np.pi * (f + det) * t
        s = s + np.sin(ph) + (0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph) if bright else 0.15 * np.sin(2 * ph))
    return s / 3 * adsr(len(t), 0.35, 0.8) * v

def bassnote(f, d=0.5, v=0.6):
    t = t_(d); s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return s * np.exp(-t * 2.5) * adsr(len(t), 0.004, 0.05) * v

def kick(v=0.9):
    t = t_(0.35); f = 45 + 80 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * v

def snare(v=0.35):
    t = t_(0.22); n = band(noise(0.22), 900, 7000) * np.exp(-t * 22)
    return (norm(n) * 0.8 + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)) * v

def hat(v=0.12, d=0.05):
    t = t_(d); return norm(band(noise(d), 7000)) * np.exp(-t * 70) * v

def clap(v=0.35):
    out = np.zeros(int(0.25 * SR))
    for k, o in enumerate((0, 0.012, 0.026)):
        b = norm(band(noise(0.2), 1000, 5000)) * np.exp(-t_(0.2) * 30)
        i = int(o * SR); out[i:i + len(b)] += b[:len(out) - i] * (0.6 if k < 2 else 1)
    return out * v

MINOR = [(45, [57, 60, 64, 67, 71]), (41, [53, 57, 60, 64]), (38, [50, 53, 57, 60, 64]), (40, [52, 56, 59, 62])]
MAJOR = [(48, [55, 59, 60, 64]), (45, [55, 57, 60, 64]), (41, [57, 60, 64, 65]), (43, [55, 59, 62, 64])]

def music(moods, total):
    """moods: list of (start, end, mood). One instrument hit list per beat."""
    out = np.zeros(int((total + 4) * SR))
    def put(sig, at, g=1.0):
        i = int(at * SR)
        if i >= len(out): return
        n = min(len(sig), len(out) - i); out[i:i + n] += sig[:n] * g
    def mood_at(t):
        for a, b, m in moods:
            if a <= t < b: return m
        return "silence"
    nbeats = int(total / BEAT) + 1
    for b in range(nbeats):
        tb = b * BEAT; m = mood_at(tb + 0.01); bar = b // 4; pos = b % 4
        prog = MAJOR if m in ("warm", "end") else MINOR
        root, ch = prog[bar % 4]
        if m == "silence": continue
        if m == "sleepy":
            if pos == 0:
                for k, n in enumerate(ch[:4]): put(epiano(mtof(n), 2.4, 0.16), tb + k * 0.03)
            if pos == 2 and bar % 2: put(epiano(mtof(ch[-1] + 12), 1.2, 0.12), tb)
        elif m in ("luxe", "drive"):
            if pos == 0:
                for n in ch: put(pad(mtof(n), 4 * BEAT, 0.05), tb)
            if pos in (0, 2):
                for n in ch[:4]: put(epiano(mtof(n), 1.0, 0.11), tb + (0.0 if pos == 0 else BEAT * 0.5))
            put(bassnote(mtof(root), BEAT * 0.9, 0.42), tb) if pos in (0, 2) else None
            if pos == 1: put(bassnote(mtof(root + 7), BEAT * 0.5, 0.3), tb + BEAT * 0.5)
            if pos in (0, 2) or (m == "drive" and pos == 3): put(kick(0.55), tb)
            if pos in (1, 3): put(snare(0.22), tb)
            for e in range(4 if m == "drive" else 2):
                put(hat(0.07 if e % 2 else 0.1), tb + e * BEAT / (4 if m == "drive" else 2))
        elif m == "party":
            put(kick(0.75), tb)
            if pos in (1, 3): put(clap(0.3), tb)
            put(hat(0.12, 0.12), tb + BEAT / 2)
            put(bassnote(mtof(root), BEAT * 0.4, 0.45), tb + BEAT / 2)
            if pos == 0:
                for n in ch: put(pad(mtof(n), 4 * BEAT, 0.07, bright=True), tb)
        elif m == "quiet":
            if pos == 0:
                for n in ch: put(pad(mtof(n), 4 * BEAT, 0.045), tb)
                put(epiano(mtof(ch[0] + 12), 2.0, 0.09), tb)
            if pos == 2: put(epiano(mtof(ch[2] + 12), 1.5, 0.07), tb)
        elif m == "vault":
            if pos == 0:
                for n in ch: put(pad(mtof(n), 4 * BEAT, 0.07, bright=True), tb)
                put(kick(0.5), tb); put(bassnote(mtof(root), BEAT * 2, 0.4), tb)
            for e in range(2):
                put(epiano(mtof(ch[(b * 2 + e) % len(ch)] + 12), 0.6, 0.07), tb + e * BEAT / 2)
        elif m in ("warm", "end"):
            if pos == 0:
                for n in ch: put(pad(mtof(n), 4 * BEAT, 0.04), tb)
                put(bassnote(mtof(root), BEAT * 3, 0.25), tb)
            for e in range(2):
                put(epiano(mtof(ch[(pos * 2 + e) % len(ch)] + 12), 1.2, 0.08), tb + e * BEAT / 2)
    return out[:int(total * SR)]

# ------------------------------------------------------------------ voice grains
def load_voice():
    w = wave.open(f"{ROOT}/assets/bbboy_voice.wav"); sw = w.getsampwidth(); ch = w.getnchannels(); sr = w.getframerate()
    raw = w.readframes(w.getnframes())
    if sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        x = (b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)); x = np.where(x >= 1 << 23, x - (1 << 24), x) / float(1 << 23)
    else:
        x = np.frombuffer(raw, {1: np.int8, 2: np.int16, 4: np.int32}[sw]).astype(float) / float(2 ** (8 * sw - 1))
    x = x.reshape(-1, ch).mean(axis=1)
    return np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)

_grains = None
def grains():
    """Syllable-sized pieces of the official voice, cut around loudness peaks."""
    global _grains
    if _grains is None:
        v = load_voice(); hop = int(0.01 * SR)
        e = np.array([np.sqrt(np.mean(v[i:i + hop * 2] ** 2)) for i in range(0, len(v) - hop * 2, hop)])
        thr = 0.35 * e.max(); peaks = []
        for i in range(2, len(e) - 2):
            if e[i] > thr and e[i] == e[max(0, i - 12):i + 12].max():
                peaks.append(i * hop + hop)
        L = int(0.17 * SR)
        _grains = [v[max(0, p - L // 2):p + L // 2] * np.hanning(len(v[max(0, p - L // 2):p + L // 2])) for p in peaks]
        _grains = [g for g in _grains if len(g) > L // 2] or [v[:L] * np.hanning(len(v[:L]))]
    return _grains

def shift(x, f):
    return np.interp(np.arange(0, len(x) - 1, f), np.arange(len(x)), x)

def speak(text):
    g = grains(); r = random.Random(text)
    syl = sum(max(1, len(re.findall(r"[aeiouy]+", w.lower()))) for w in re.findall(r"[A-Za-z']+", text))
    out = np.zeros(int((syl * 0.16 + 0.6) * SR)); i = 0
    for k in range(syl):
        gr = shift(r.choice(g), r.uniform(0.92, 1.1) * (0.9 if k == syl - 1 else 1))
        n = min(len(gr), len(out) - i); out[i:i + n] += gr[:n]
        i += int(len(gr) * r.uniform(0.7, 0.85)) + (int(0.06 * SR) if r.random() < 0.2 else 0)
    return norm(out[:i + int(0.2 * SR)], 0.9)

# ------------------------------------------------------------------ sound effects
def chirp(f0, f1, d, v=0.5, decay=6):
    t = t_(d); f = np.geomspace(f0, f1, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * decay) * v

def ding(f=1760, d=1.2, v=0.35):
    t = t_(d); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for a, m, k in
                          ((1, 1, 3), (0.5, 2.76, 5), (0.25, 5.4, 8))) * v

def whoosh(d=0.6, v=0.5, up=True):
    t = t_(d); n = noise(d); lo = norm(band(n, 200, 900)); hi = norm(band(n, 1500, 6000)); u = t / d
    mix = lo * (1 - u) + hi * u if up else lo * u + hi * (1 - u)
    return mix * np.sin(np.pi * u) ** 2 * v

def sparkle(v=0.18):
    out = np.zeros(int(0.9 * SR)); r = random.Random(1)
    for k in range(7):
        s = ding(r.uniform(2500, 5000), 0.4, 1); i = int(r.uniform(0, 0.5) * SR); out[i:i + len(s)] += s[:len(out) - i]
    return norm(out) * v

def boing(v=0.4):
    t = t_(0.35); f = 220 + 160 * t / 0.35 + 30 * np.sin(2 * np.pi * 18 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * v

def bell(v=0.45):
    t = t_(3.5); return sum(a * np.sin(2 * np.pi * 196 * m * t) * np.exp(-t * k) for a, m, k in
                            ((1, 1, 0.9), (0.6, 2, 1.2), (0.5, 2.4, 1.6), (0.4, 3, 2), (0.25, 4.2, 2.6), (0.15, 5.4, 3))) * v

def choir(v=0.22, d=2.2, major=False):
    t = t_(d); s = 0
    for n in ((60, 64, 67, 72) if major else (57, 60, 64, 69)):
        f = mtof(n + 12); ph = 2 * np.pi * f * t + 0.004 * np.sin(2 * np.pi * 5 * t) * f
        s = s + sum(np.sin(k * ph) / k for k in range(1, 8))
    return norm(band(s, 400, 2600)) * adsr(len(t), 0.25, 1.2) * v

def engine(d=4.0, v=0.22):
    t = t_(d); f = 52 + 6 * np.sin(2 * np.pi * 0.7 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 12))
    return norm(band(s + 0.3 * noise(d), 30, 900)) * adsr(len(t), 0.2, 0.4) * v

def cheer(d=3.5, v=0.35):
    t = t_(d); s = norm(band(noise(d), 300, 3000)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.6 * t + 1))
    r = random.Random(4)
    for _ in range(10):
        i = int(r.uniform(0, d - 0.6) * SR); w = chirp(r.uniform(500, 800), r.uniform(900, 1300), 0.5, 0.25, 2)
        s[i:i + len(w)] += w
    return s * adsr(len(t), 0.15, 1.2) * v

def slurp(v=0.35):
    t = t_(0.55); s = norm(band(noise(0.55), 700, 2600)) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * t)) ** 2
    return s * np.sin(np.pi * t / 0.55) * v

def coin_rain(n=24, v=0.12):
    out = np.zeros(int((n * 0.045 + 0.4) * SR))
    for k in range(n):
        d = ding(random.Random(k).uniform(2200, 4200), 0.35, v); i = int(k * 0.045 * SR); out[i:i + len(d)] += d
    return out

def voice_fx(kind):
    g = grains(); r = random.Random(kind)
    if kind == "gasp":
        x = shift(r.choice(g), 1.35)[: int(0.14 * SR)]
        return norm(x * np.hanning(len(x)), 0.6)
    if kind == "sigh":
        s = shift(r.choice(g), 0.75); br = norm(band(noise(0.7), 300, 2500)) * np.hanning(int(0.7 * SR)) * 0.25
        out = np.zeros(len(s) + len(br)); out[:len(s)] += norm(s, 0.5); out[int(len(s) * 0.6):int(len(s) * 0.6) + len(br)] += br
        return out
    if kind == "shrug":
        a, b = shift(r.choice(g), 0.9), shift(r.choice(g), 1.05)
        out = np.zeros(len(a) + len(b)); out[:len(a)] += a; out[int(len(a) * 0.7):int(len(a) * 0.7) + len(b)] += b
        return norm(out, 0.55)
    raise KeyError(kind)

SFX = {
    "alarm": lambda: np.concatenate([np.sin(2 * np.pi * 1000 * t_(0.11)) * 0.25, np.zeros(int(0.07 * SR))] * 3),
    "swish": lambda: whoosh(0.5, 0.35), "whoosh": lambda: whoosh(0.7, 0.45), "lift": lambda: whoosh(0.4, 0.3),
    "tick": lambda: ding(2400, 0.05, 0.2), "click": lambda: ding(1800, 0.06, 0.25), "tap": lambda: ding(3000, 0.25, 0.25),
    "sparkle": sparkle, "pop": lambda: chirp(700, 200, 0.12, 0.5, 14), "ding": ding, "flip": lambda: ding(2600, 0.6, 0.3),
    "clink": lambda: ding(3200, 0.5, 0.3), "shopbell": lambda: ding(2100, 1.0, 0.3),
    "boom": lambda: chirp(120, 38, 1.4, 0.8, 2.5) + norm(band(noise(1.4), 30, 300)) * np.exp(-t_(1.4) * 3) * 0.4,
    "shimmer": lambda: choir(0.16, 2.5, True), "choir": lambda: choir(0.22), "aww": lambda: choir(0.18, 2.4, True),
    "rumble": lambda: norm(band(noise(1.6), 25, 140)) * adsr(int(1.6 * SR), 0.2, 0.6) * 0.5,
    "step": lambda: norm(band(noise(0.08), 80, 600)) * np.exp(-t_(0.08) * 40) * 0.3,
    "stamp": lambda: chirp(160, 60, 0.25, 0.7, 12),
    "kaching": lambda: np.concatenate([ding(2000, 0.15, 0.3), ding(2600, 1.0, 0.35)]),
    "boing": boing, "sizzle": lambda: norm(band(noise(2.5), 3000)) * adsr(int(2.5 * SR), 0.3, 0.8) * 0.06,
    "buzz": lambda: np.sign(np.sin(2 * np.pi * 150 * t_(0.45))) * 0.12 * adsr(int(0.45 * SR), 0.01, 0.05),
    "engine": engine, "gull": lambda: np.concatenate([chirp(1700, 900, 0.25, 0.3, 3), chirp(1800, 1000, 0.3, 0.3, 3)]),
    "cabin": lambda: norm(band(noise(4.0), 30, 400)) * adsr(int(4 * SR), 0.3, 0.5) * 0.15,
    "fizz": lambda: norm(band(noise(2.0), 4000)) * (rng.random(int(2 * SR)) > 0.97) * 0.3,
    "cheer": cheer, "airhorn": lambda: np.concatenate([norm(band(sum(np.sign(np.sin(2 * np.pi * f * t_(0.35))) for f in (440, 554)), 200, 3000)) * 0.25 * adsr(int(0.35 * SR), 0.01, 0.05), np.zeros(int(0.08 * SR))] * 3),
    "coins": lambda: coin_rain(),
    "splash": lambda: norm(band(noise(0.8), 200, 4000)) * np.exp(-t_(0.8) * 5) * 0.4,
    "bell": bell, "poof": lambda: norm(band(noise(0.6), 300, 3000)) * np.exp(-t_(0.6) * 7) * 0.45,
    "powerdown": lambda: chirp(500, 50, 1.4, 0.35, 1.2), "thud": lambda: chirp(110, 40, 0.3, 0.8, 10),
    "steam": lambda: norm(band(noise(3.0), 2000, 8000)) * adsr(int(3 * SR), 0.5, 1) * 0.04,
    "slurp": slurp, "gasp": lambda: voice_fx("gasp"), "sigh": lambda: voice_fx("sigh"), "shrug": lambda: voice_fx("shrug"),
}

def build(shots, path):
    total = sum(s["dur"] for s in shots)
    moods, sfx, voice = [], np.zeros(int((total + 4) * SR)), np.zeros(int((total + 4) * SR))
    def put(buf, sig, at):
        i = int(at * SR); n = min(len(sig), len(buf) - i)
        if n > 0: buf[i:i + n] += sig[:n]
    t0 = 0.0
    for s in shots:
        moods.append((t0, t0 + s["dur"], s["mood"]))
        for at, name in s["sfx"]:
            put(sfx, np.asarray(SFX[name](), float), t0 + at)
        if s["sub"]:
            put(voice, speak(s["sub"][0]), t0 + s["sub"][1])
        t0 += s["dur"]
    mus = music(moods, total)
    n = int(total * SR); sfx, voice = sfx[:n], voice[:n]
    # duck the music under dialogue
    env = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / (0.15 * SR), "same")
    duck = 1 - 0.55 * np.clip(env / (env.max() or 1) * 6, 0, 1)
    fade = np.ones(n); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR))
    mix = (mus * 0.55 * duck + sfx * 0.8 + voice * 0.9) * fade
    mix = np.tanh(mix / (np.max(np.abs(mix)) or 1) * 1.6) * 0.89
    st = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return path
