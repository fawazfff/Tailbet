#!/usr/bin/env python3
"""Soundtrack for the 2-minute cut (film2.py timeline). Usage: python3 mix2.py OUT.wav"""
import sys, os
import numpy as np, soundfile as sf
import mix as M
from mix import load, place, loop, ramp, db, SR

HERE = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(HERE, "..", "voice")
TOTAL = 119.0; N = int(SR * TOTAL)
SH = {"s1": 0, "s2": 12, "s3a": 22, "s3b": 34, "s3c": 45, "s4": 55, "s5": 62, "s6": 73, "s7": 82, "s8": 99}
V = {"vo01": 0.5, "bb_hungry": 8.0, "vo02": 12.2, "bb_rich": 18.25, "vo03a": 22.6, "bb_ohno": 31.3, "vo03b": 34.4, "bb_toomuch": 40.6,
     "vo03c": 45.4, "bb_nonono": 50.5, "vo04": 55.5, "bb_aww": 59.2, "vo05": 62.4, "vo06": 73.3, "pip_thanks": 80.9, "pip_go": 82.2,
     "vo07": 83.6, "bb_hee": 91.5, "bb_noodles": 99.45, "vo08": 100.6, "bb_mmm": 109.2}


def main(out):
    speech = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32); amb = np.zeros((N, 2), np.float32)
    for k, t in V.items():
        pan = -0.15 if k.startswith("bb") else 0.2 if k.startswith("pip") else 0.0
        place(speech, load(os.path.join(VO, k + ".wav")), t, -1.0 if k.startswith("vo") else 1.5, pan)
    s = lambda n: load(os.path.join(HERE, "sfx", n + ".wav"))
    T = lambda sh, f: SH[sh] + (f - 1) / 24
    # s1 home
    place(sfx, s("stomach_growl"), T("s1", 30), -6); place(sfx, s("stomach_growl"), T("s1", 186), -4)
    place(sfx, s("fridge_hum")[: int(2.2 * SR)], T("s1", 60), -10, fade=0.3)
    place(sfx, s("paper_page_flip"), T("s1", 132), -10); place(sfx, s("wings_flutter"), T("s1", 140), -12)
    for f in range(250, 288, 10): place(sfx, s("step_tile"), T("s1", f), -14)
    # s2 coin (same as v1, shifted)
    for d, n, g, p in [(0.0, "coin_drop", -14, 0.4), (1.9, "coin_drop", -8, 0.2), (5.7, "magic_cast", -8, 0), (6.0, "sparkle_burst", -6, 0)]:
        place(sfx, s(n), 12 + d, g, p)
    # s3a sneakers
    place(sfx, s("shop_door_bell"), T("s3a", 4), -10, -0.4)
    for f in list(range(11, 60, 10)) + list(range(114, 132, 8)) + list(range(260, 288, 10)): place(sfx, s("step_tile"), T("s3a", f), -14)
    place(sfx, s("sparkle_burst"), T("s3a", 160), -14); place(sfx, s("gasp_surprise"), T("s3a", 205), -6)
    # s3b restaurant
    place(sfx, s("cafe_busy"), T("s3b", 1), -16, fade=1.0)
    place(sfx, s("paper_page_flip"), T("s3b", 70), -10); place(sfx, s("gasp_surprise"), T("s3b", 151), -6)
    place(sfx, s("paper_page_flip"), T("s3b", 194), -12)
    # s3c showroom
    place(sfx, s("sparkle_burst"), T("s3c", 60), -14); place(sfx, s("gasp_surprise"), T("s3c", 123), -4)
    for f in range(176, 240, 8): place(sfx, s("step_tile"), T("s3c", f), -15)
    # s4 bench flips
    for f in (14, 50, 100): place(sfx, s("coin_flip"), T("s4", f), -10, 0.15)
    # s6 walk + coin into the case
    for f in range(84, 141, 10): place(sfx, s("step_concrete"), T("s6", f), -12)
    place(sfx, s("coin_cup"), T("s6", 172), -4); place(sfx, s("sparkle_burst"), T("s6", 173), -10)
    # s7 dance
    place(sfx, s("crowd_cheer"), 85.0, -14, fade=1.0); place(sfx, s("laugh_crowd"), 87.3, -12)
    place(sfx, s("crowd_cheer"), 93.5, -12, fade=1.0); place(sfx, s("crowd_cheer"), 96.0, -10, fade=2.0)
    for k in range(14): place(sfx, s("coin_cup"), T("s7", 110 + k * 18 + 16), -14, (k % 3 - 1) * 0.3)
    # s8 noodles
    for f0 in (40, 88, 136, 184, 232): place(sfx, s("slurp"), T("s8", f0 + 16), -16, -0.15)
    for f0 in (64, 112, 160, 208): place(sfx, s("slurp"), T("s8", f0 + 12), -18, 0.25)
    place(sfx, s("whoosh_airy"), T("s8", 290), -14); place(sfx, s("sparkle_burst"), 114.0, -8)
    # ambience: rain outside (muffled at home), street city bed, restaurant murmur, rooftop wind
    rain = np.zeros((N, 2), np.float32); place(rain, loop(s("rain_street"), 82), 0.0)
    rain *= ramp(N, [(0, -16), (11.9, -16), (12.0, -6), (22, -6), (22.1, -60), (55, -60), (55.1, -6), (78, -6), (82, -40), (119, -40)])
    city = np.zeros((N, 2), np.float32); place(city, loop(s("city_distant"), 119), 0.0)
    city *= ramp(N, [(0, -24), (12, -10), (22, -10), (22.1, -30), (55, -30), (55.1, -10), (99, -16), (119, -22)])
    wind = np.zeros((N, 2), np.float32); place(wind, loop(s("wind_open"), 20), 99.0)
    amb = rain + city + wind * db(-12)
    mus = load(os.path.join(HERE, "score_v2.wav"))[:N]; mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
    env = np.abs(speech).max(axis=1); win = int(0.25 * SR); env = np.convolve(env, np.ones(win) / win, mode="same")
    duck = np.where(env > 0.004, db(-7), 1.0).astype(np.float32); k = int(0.3 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")[:, None]
    mix = mus * db(-2) * duck + speech + sfx * db(-1) + amb * db(-6)
    fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak = np.abs(mix).max(); mix = mix / max(peak, 1e-6) * 0.89
    sf.write(out, mix, SR, subtype="PCM_24"); print("wrote", out, TOTAL)


if __name__ == "__main__":
    main(sys.argv[1])
