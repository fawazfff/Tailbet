#!/usr/bin/env python3
"""Mix the soundtrack: score (ducked under speech) + narrator + BB Boy + Pip + SFX + ambience.
Usage: python3 mix.py OUT.wav        (48 kHz stereo, -14 LUFS after ffmpeg loudnorm in the final encode)
All cue times are seconds on the film timeline (see bb3d/film.py)."""
import sys, json, os
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
VO = os.path.join(HERE, "..", "voice"); SFX = os.path.join(HERE, "sfx")
SR = 48000; TOTAL = 93.0
N = int(SR * TOTAL)


def load(p):
    a, sr = sf.read(p, dtype="float32", always_2d=True)
    if sr != SR:
        g = np.gcd(sr, SR); a = resample_poly(a, SR // g, sr // g, axis=0).astype(np.float32)
    if a.shape[1] == 1: a = np.repeat(a, 2, axis=1)
    return a[:, :2]


def db(x): return 10 ** (x / 20)


def place(bus, a, t, gain_db=0.0, pan=0.0, fade=0.0):
    i = int(t * SR)
    if i >= len(bus): return
    a = a[: len(bus) - i].copy() * db(gain_db)
    if fade:
        k = min(len(a), int(fade * SR)); a[-k:] *= np.linspace(1, 0, k)[:, None]
    if pan: a[:, 0] *= min(1, 1 - pan); a[:, 1] *= min(1, 1 + pan)
    bus[i:i + len(a)] += a


def loop(a, dur):
    n = int(dur * SR); reps = n // len(a) + 1
    return np.tile(a, (reps, 1))[:n]


def ramp(n, pts):
    """Gain envelope from [(t, dB)] points."""
    t = np.arange(n) / SR; ts = [p[0] for p in pts]; vs = [db(p[1]) for p in pts]
    return np.interp(t, ts, vs).astype(np.float32)[:, None]


def car_alarm(dur=2.6):
    t = np.arange(int(dur * SR)) / SR
    f = np.where((t * 4) % 2 < 1, 1000, 1600) + 220 * np.sin(2 * np.pi * 9 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sign(np.sin(ph)) * 0.25 + np.sin(ph) * 0.35) * 0.35
    s *= np.minimum(1, t * 30) * np.minimum(1, (dur - t) * 6)
    return np.stack([s, s], 1).astype(np.float32)


def main(out):
    speech = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32); amb = np.zeros((N, 2), np.float32)
    # ------------------------------------------------ voices
    V = {"vo01": 0.6, "vo02": 10.6, "vo03": 21.0, "vo04": 33.5, "vo05": 39.5, "vo06": 50.5, "vo07": 60.3, "vo08": 78.2,
         "bb_hm": 7.0, "bb_rich": 16.05, "bb_what": 30.8, "bb_ohno": 36.9, "pip_go": 59.2, "bb_hey": 70.0,
         "bb_noodles": 76.6, "bb_mmm": 85.6, "pip_thanks": 57.9}
    for k, t in V.items():
        pan = -0.15 if k.startswith("bb") else 0.2 if k.startswith("pip") else 0.0
        place(speech, load(os.path.join(VO, k + ".wav")), t, -1.0 if k.startswith("vo") else 1.0, pan)
    # ------------------------------------------------ sfx
    s = lambda n: load(os.path.join(SFX, n + ".wav"))
    for f in range(11, 85, 10): place(sfx, s("step_puddle"), (f - 1) / 24, -10, -0.2)         # s1 walk
    place(sfx, s("coin_drop"), 10.0, -14, 0.4); place(sfx, s("coin_drop"), 11.9, -8, 0.2)     # s2 roll + tap
    place(sfx, s("magic_cast"), 15.7, -8); place(sfx, s("sparkle_burst"), 16.0, -6)           # "Rich?!"
    place(sfx, s("coin_bright"), 20.9, -10, 0.2); place(sfx, s("pop_mouth"), 22.3, -6)          # boutique
    for f in range(70, 108, 12): place(sfx, s("step_tile"), 20 + (f - 1) / 24, -12)
    place(sfx, s("door_slam"), 26.1, 0); place(sfx, s("step_concrete"), 24.6, -12)             # restaurant
    place(sfx, car_alarm(2.6), 30.5, -6, 0.3)                                                   # showroom alarm
    for t in (33.54, 35.04, 37.13): place(sfx, s("coin_flip"), t, -10, 0.15)                   # bench flips
    for f in range(84, 141, 10): place(sfx, s("step_concrete"), 50 + (f - 1) / 24, -12)        # walks to the hat
    place(sfx, s("coin_cup"), 57.1, -4); place(sfx, s("sparkle_burst"), 57.2, -10)
    place(sfx, s("crowd_cheer"), 62.0, -14, 0.0, fade=1.0); place(sfx, s("laugh_crowd"), 64.2, -12)
    place(sfx, s("crowd_cheer"), 70.5, -12, 0.0, fade=1.0); place(sfx, s("crowd_cheer"), 73.0, -10, 0.0, fade=2.0)
    for k in range(14): place(sfx, s("coin_cup"), 59 + (126 + k * 18) / 24, -14, (k % 3 - 1) * 0.3)
    place(sfx, s("whoosh_airy"), 86.6, -14); place(sfx, s("sparkle_burst"), 88.0, -8)
    # ------------------------------------------------ ambience
    place(amb, loop(s("rain_street"), 60), 0.0)
    amb *= ramp(N, [(0, -6), (55, -6), (60, -40), (93, -40)])                                  # rain stops as the sun comes out
    city = np.zeros((N, 2), np.float32); place(city, loop(s("city_distant"), 93), 0.0)
    wind = np.zeros((N, 2), np.float32); place(wind, loop(s("wind_open"), 17), 76.0)
    amb = amb + city * ramp(N, [(0, -10), (59, -10), (62, -16), (93, -20)]) + wind * db(-12)
    # ------------------------------------------------ music, ducked under speech
    mus = load(os.path.join(HERE, "score_v1.wav"))[:N]
    mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
    env = np.abs(speech).max(axis=1)
    win = int(0.25 * SR); env = np.convolve(env, np.ones(win) / win, mode="same")
    duck = np.where(env > 0.004, db(-7), 1.0).astype(np.float32)
    k = int(0.3 * SR); duck = np.convolve(duck, np.ones(k) / k, mode="same")[:, None]
    mix = mus * db(-2) * duck + speech + sfx * db(-1) + amb * db(-6)
    fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak = np.abs(mix).max(); mix = mix / max(peak, 1e-6) * 0.89
    sf.write(out, mix, SR, subtype="PCM_24")
    print(f"wrote {out} {TOTAL}s peak-normalized from {peak:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
