#!/usr/bin/env python3
"""The Jar soundtrack: score + character lines + SFX + ambience, on the jarfilm.py timeline (24 fps).
Usage: python3 mix.py OUT.wav     (48 kHz stereo; the final encode loudnorms to -14 LUFS)"""
import sys, os
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util as _iu                                 # film 1's mixing helpers (its module is also called mix)
_sp = _iu.spec_from_file_location("lc_mix", os.path.join(HERE, "..", "..", "lucky-coin", "audio", "mix.py"))
_lc = _iu.module_from_spec(_sp); _sp.loader.exec_module(_lc)
load, place, loop, ramp, db, SR = _lc.load, _lc.place, _lc.loop, _lc.ramp, _lc.db, _lc.SR


def smooth(x, n):
    c = np.cumsum(np.concatenate([[0.0], x])); y = (c[n:] - c[:-n]) / n
    return np.pad(y, (n // 2, len(x) - len(y) - n // 2), mode="edge")

LC_SFX = os.path.join(HERE, "..", "..", "lucky-coin", "audio", "sfx"); MY_SFX = os.path.join(HERE, "sfx")
VO = os.path.join(HERE, "..", "voice")
SHOTS = [("j1", 144), ("j2a", 96), ("j2b", 48), ("j2c", 48), ("j2d", 72), ("j2e", 72), ("j3a", 60), ("j3b", 60),
         ("m1", 84), ("mj1", 36), ("m2", 84), ("mj2", 36), ("m3", 108), ("mj3", 72), ("j5a", 60), ("j5b", 36),
         ("j6a", 96), ("j6b", 96), ("j6c", 96), ("j6d", 24), ("j6e", 24), ("j6f", 96), ("j7", 96), ("j8", 48),
         ("j9", 96), ("j10", 144), ("j11", 120)]
START = {}; _t = 0.0
for _n, _f in SHOTS: START[_n] = _t; _t += _f / 24
FILM = _t; END_CARD = 5.0; TOTAL = FILM + END_CARD + 0.5; N = int(SR * TOTAL)


def T(shot, frame): return START[shot] + (frame - 1) / 24


# character lines: id -> (time, gain dB)
V = {"bb_laugh1": (T("j2a", 66), 0), "pip_laugh1": (T("j2a", 70), -1),
     "bb_ooh": (T("j2e", 8), 1),
     "pip_noodles1": (T("m1", 14), 1), "bb_saving1": (T("m1", 57), 2),
     "pip_noodles2": (T("m2", 14), 0), "bb_saving2": (T("m2", 57), 2),
     "bb_hello": (T("j6c", 20), 1), "bb_hi": (T("j6c", 40), -1),
     "bb_laugh2": (T("j6d", 1), 2),
     "bb_pip": (T("j9", 56), 1), "pip_back": (T("j10", 17), 1), "bb_mmm": (T("j10", 60), 0),
     "bb_laugh3": (T("j10", 100), 1), "pip_laugh2": (T("j10", 104), 0)}


def s(name):
    p = os.path.join(MY_SFX, name + ".wav")
    return load(p if os.path.exists(p) else os.path.join(LC_SFX, name + ".wav"))


def lowpass(a, cut=900):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(4, cut, fs=SR, output="sos"), a, axis=0).astype(np.float32)


def main(out):
    speech = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)
    for k, (t, g) in V.items():
        place(speech, load(os.path.join(VO, k + ".wav")), t, 1.5 + g, -0.15 if k.startswith("bb") else 0.2)
    # j11: their laughter heard from far away (mirror shot)
    place(speech, lowpass(load(os.path.join(VO, "bb_laugh1.wav")), 2500), T("j11", 30), -9, -0.1)
    place(speech, lowpass(load(os.path.join(VO, "pip_laugh1.wav")), 2500), T("j11", 36), -10, 0.1)

    # ---- the cart (normal world)
    for f in (20, 60): place(sfx, s("slurp"), T("j2a", f), -20, 0.3)
    place(sfx, s("steam_swell"), T("j2b", 4), -16, 0.2)
    # ---- the jar, first coin
    place(sfx, s("coin_cup"), T("j3a", 46), -6, 0.1); place(sfx, s("jar_tap"), T("j3a", 47), -14, 0.1)
    # ---- montage: footsteps, coins
    for sh, step in (("m1", "step_puddle"), ("m2", "step_concrete")):
        for f in list(range(4, 35, 8)) + list(range(66, 85, 8)): place(sfx, s(step), T(sh, f), -15, -0.2 + f / 200)
    for sh in ("mj1", "mj2"): place(sfx, s("coin_cup"), T(sh, 14), -5); place(sfx, s("jar_tap"), T(sh, 15), -14)
    place(sfx, s("sparkle_burst"), T("mj3", 46), -16)
    # ---- the glass elevator
    place(sfx, s("whoosh_airy"), T("j5a", 1), -12); place(sfx, s("ding"), T("j5b", 24), -9)
    # ---- the Sky Lounge
    place(sfx, s("ding"), T("j6a", 1), -16)
    place(sfx, s("door_slide"), T("j6a", 6), -12)
    for f in range(58, 96, 10): place(sfx, s("step_marble"), T("j6a", f), -16)
    rng = np.random.default_rng(3)
    for t in list(np.arange(47.2, 58.3, 1.35)) + [T("j6c", 31), T("j6c", 63)]:            # selfie shutters everywhere
        place(sfx, s("shutter"), t + rng.uniform(-0.2, 0.2), -14 if t < START["j6c"] else -8, rng.uniform(-0.6, 0.6))
    # ---- the run and the reunion
    for f in range(3, 96, 6): place(sfx, s("step_puddle"), T("j9", f), -13, -0.1)
    for f in range(6, 96, 12): place(sfx, s("coins_handful"), T("j9", f), -24, -0.1)        # jar rattling under his arm
    for f in range(4, 26, 7): place(sfx, s("step_puddle"), T("j10", f), -14, -0.3)
    place(sfx, s("coins_handful"), T("j10", 78), -8, 0.05)
    for f in (80, 83, 86): place(sfx, s("coin_cup"), T("j10", f), -10, 0.05)
    for f in (108, 128): place(sfx, s("slurp"), T("j10", f), -16, -0.15)
    place(sfx, s("slurp"), T("j10", 116), -18, 0.25)

    # ---- ambience beds
    rain = np.zeros((N, 2), np.float32); place(rain, loop(s("rain_street"), TOTAL), 0.0)
    pts = [(0, -60), (0.01, -6)]
    def seg(a, b, lvl, x=0.08):
        pts.extend([(a, lvl), (b - x, lvl)])
    seg(0, START["j3a"], -6); seg(START["j3a"], START["m1"], -20)                    # room: rain on the window
    seg(START["m1"], START["mj1"], -6); seg(START["mj1"], START["m2"], -20)
    seg(START["m2"], START["mj2"], -60); seg(START["mj2"], START["m3"], -22)
    seg(START["m3"], START["j5a"], -60)
    seg(START["j5a"], START["j7"], -60); seg(START["j7"], START["j8"], -18); seg(START["j8"], START["j9"], -60)
    seg(START["j9"], FILM, -6); pts.append((FILM + 2.5, -40)); pts.append((TOTAL, -60))
    rain *= ramp(N, pts)
    city = np.zeros((N, 2), np.float32); place(city, loop(s("city_distant"), TOTAL), 0.0)
    city *= ramp(N, [(0, -14), (START["j3a"] - 0.1, -14), (START["j3a"], -60), (START["m1"], -60), (START["m1"] + 0.05, -14),
                     (START["m3"], -14), (START["m3"] + 0.05, -60), (START["j9"], -60), (START["j9"] + 0.05, -14), (FILM + 2, -30), (TOTAL, -60)])
    boil = np.zeros((N, 2), np.float32); place(boil, loop(s("boil"), TOTAL), 0.0)
    boil *= ramp(N, [(0, -60), (START["j2a"], -60), (START["j2a"] + 0.05, -26), (START["j2e"], -26), (START["j2e"] + 0.05, -60),
                     (START["j10"], -60), (START["j10"] + 0.05, -26), (START["j11"], -26), (START["j11"] + 1, -60)])
    crick = np.zeros((N, 2), np.float32); place(crick, loop(s("crickets"), TOTAL), 0.0)
    crick *= ramp(N, [(START["m2"], -60), (START["m2"] + 0.05, -14), (START["mj2"], -14), (START["mj2"] + 0.05, -60)])
    snow = np.zeros((N, 2), np.float32); place(snow, loop(s("wind_snow"), TOTAL), 0.0)
    snow *= ramp(N, [(START["m3"], -60), (START["m3"] + 0.05, -8), (START["mj3"], -8), (START["mj3"] + 0.05, -60)])
    room = np.zeros((N, 2), np.float32); place(room, loop(s("roomtone"), TOTAL), 0.0)
    room *= ramp(N, [(START["j5a"], -60), (START["j5a"] + 0.05, -10), (START["j9"] - 0.05, -10), (START["j9"], -60)])
    murmur = np.zeros((N, 2), np.float32); place(murmur, lowpass(loop(s("cafe_busy"), TOTAL), 3000), 0.0)
    murmur *= ramp(N, [(START["j6a"], -60), (START["j6a"] + 1.0, -20), (START["j6e"] - 0.05, -20), (START["j6e"], -60)])
    # J-cut: the cart's warm laughter drifts into the lonely window shot
    jcut = np.zeros((N, 2), np.float32)
    place(jcut, lowpass(s("laugh_crowd"), 1800), START["j6f"] + 1.6, -20)
    place(jcut, lowpass(load(os.path.join(VO, "pip_laugh1.wav")), 1800), START["j6f"] + 2.6, -14, 0.2)
    amb = rain + city + boil + crick + snow + room + murmur

    # ---- music: ducked under speech; true silence while the room stares (j6e)
    mus = load(os.path.join(HERE, "score_v1.wav"))[:N]; mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
    mus *= ramp(N, [(0, 0), (START["j6d"] + 0.4, 0), (START["j6e"], -60), (START["j6f"] - 0.02, -60), (START["j6f"] + 0.05, 0), (TOTAL, 0)])
    env = np.abs(speech).max(axis=1); win = int(0.25 * SR); env = smooth(env, win)
    duck = np.where(env > 0.004, db(-5), 1.0).astype(np.float32); k = int(0.3 * SR)
    duck = smooth(duck, k).astype(np.float32)[:, None]
    mix = mus * db(-2) * duck + speech + sfx * db(-1) + amb * db(-7) + jcut
    fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak = np.abs(mix).max(); mix = mix / max(peak, 1e-6) * 0.89
    sf.write(out, mix, SR, subtype="PCM_24"); print("wrote", out, round(TOTAL, 2), "film", round(FILM, 2))


if __name__ == "__main__":
    main(sys.argv[1])
