#!/usr/bin/env python3
"""The Jar v2 score, option A "Storybook", re-timed to the LOCKED voice timeline (out/timeline.json).

80 BPM 4/4, bar = 3 s. Each segment is filled with whole bars plus at most one half bar (1.5 s),
so every segment change lands on a beat. Real CC0 instruments (real-music skill).
Usage: python3 score3.py TIMELINE.json OUT_PREFIX [--stems]
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np
import soundfile as sf

sys.path.insert(0, "/home/user/Tailbet/.claude/skills/real-music/tools")
from mixdown import finish  # noqa: E402
from patterns import Song, answer, bass_line, drums, harp_arp, melody, pizz_bounce, string_pad  # noqa: E402
from sampler import Mix, configure_stdio  # noqa: E402

BAR = 3.0
I_, V_, vi_, IV_ = ((53, 57, 60), 53), ((48, 52, 55), 48), ((50, 53, 57), 50), ((46, 50, 53), 46)
PROG = [I_, V_, vi_, IV_]
SAD = [vi_, IV_, ((43, 46, 50), 43), ((45, 49, 52), 45)]
THEME = [
    [(0, 69, 2), (2, 72, 2), (4, 74, 3), (7, 72, 1)],
    [(0, 72, 2), (2, 69, 2), (4, 67, 4)],
    [(0, 65, 2), (2, 69, 2), (4, 72, 2), (6, 74, 2)],
    [(0, 72, 3), (3, 69, 1), (4, 67, 4)],
]
STYLE = {1: "intro", 2: "intro", 3: "theme", 4: "theme", 5: "theme", 6: "soft", 7: "build", 8: "build",
         9: "build", 10: "swell", 11: "rise", 12: "cold", 13: "cold", 14: "cold", 15: "alone", 16: "hope",
         17: "run", 18: "reprise", 19: "reprise", 20: "reprise", "end": "end"}


class TSong(Song):
    """Song whose bar(b) indexes a list of absolute bar starts (bars follow the segment table)."""
    def __init__(self, mix, starts):
        super().__init__(mix, bpm=80.0, start=0.0)
        self.starts = starts

    def bar(self, b):
        return self.starts[b]


def build(tl, out, stems=False):
    segs = tl["segments"]
    total = tl["total"]
    # whole bars and half bars per segment
    plan, starts = [], []
    for sg in segs:
        n, half = int(sg["dur"] // BAR), (sg["dur"] % BAR) > 0.1
        bars = []
        for k in range(n):
            starts.append(sg["start"] + k * BAR); bars.append(len(starts) - 1)
        plan.append((sg, bars, sg["start"] + n * BAR if half else None))
    mix = Mix(total + 4.0, seed=7)
    s = TSong(mix, starts)
    ph = 0          # theme phrase counter (melody keeps flowing across segments)
    ch = 0          # chord counter
    build_k = 0

    def half_bar(t, chord, style):
        tri, root = chord
        if style in ("cold", "alone"):
            s.play("弦乐长音", t, tri[2] + 12, 0.2, dur=1.45); return
        for j, m in enumerate(tri):
            s.play("竖琴", t + j * 0.07, m + 12, 0.32)
        s.play("低音提琴", t, root - 12 if root > 47 else root, 0.42, dur=1.4)
        if style in ("build", "run", "reprise"):
            s.play("卡洪低音", t, 60, 0.4); s.play("卡洪清音", t + 0.75, 60, 0.35)

    for sg, bars, half_t in plan:
        st = STYLE[sg["seg"]]
        for b in bars:
            c = PROG[ch % 4]; tri, root = c
            if st == "intro":
                harp_arp(s, b, tri, vel=0.30, top=67); string_pad(s, b, tri, vel=0.26)
            elif st == "theme":
                melody(s, b, THEME[ph % 4], inst="钢琴", vel=0.6, legato=0.95); ph += 1
                harp_arp(s, b, tri, vel=0.32, top=64); bass_line(s, b, root, vel=0.4)
            elif st == "soft":
                melody(s, b, THEME[ph % 4], inst="钢琴", vel=0.45, legato=1.0); ph += 1
                string_pad(s, b, tri, vel=0.24)
            elif st == "build":
                v = 0.05 * build_k; build_k += 1
                melody(s, b, THEME[ph % 4], inst="钢琴", vel=0.64 + v, legato=0.95); ph += 1
                pizz_bounce(s, b, tri, vel=0.44 + v); bass_line(s, b, root, vel=0.5 + v)
                drums(s, b, kick_v=0.3 + v, slap_v=0.28, shaker_v=0.25 + v)
            elif st == "swell":
                tri, root = I_
                melody(s, b, THEME[3], inst="钢琴", vel=0.82, legato=0.95)
                string_pad(s, b, tri, vel=0.5); bass_line(s, b, root, vel=0.7)
                s.play("圆号", s.bar(b), 53, 0.55, dur=2.8); s.play("圆号", s.bar(b), 60, 0.5, dur=2.8)
                s.play("吊镲", s.bar(b) - 0.02, 0, 0.3)
            elif st == "rise":
                for k in range(4):
                    t3 = PROG[k % 4][0]
                    for j, m in enumerate(t3):
                        s.play("竖琴", s.bar(b) + k * s.q + j * s.e8 * 0.66, m + 12 * (k // 2), 0.38 + 0.04 * k)
                string_pad(s, b, V_[0], vel=0.34)
            elif st == "cold":
                c2 = SAD[ch % 4]
                s.play("弦乐长音", s.bar(b), c2[0][2] + 12, 0.22, dur=2.9)
                s.play("颤音琴", s.bar(b) + 0.5, c2[0][0] + 24, 0.25)
            elif st == "alone":
                tri2 = SAD[0][0]
                for j, m in enumerate(tri2):
                    s.play("钢琴", s.bar(b) + 0.6 + j * 0.42, m + 12, 0.3)
            elif st == "hope":
                melody(s, b, THEME[0], inst="钟琴", oct=12, vel=0.42); string_pad(s, b, I_[0], vel=0.24)
            elif st == "run":
                pizz_bounce(s, b, V_[0], vel=0.62); bass_line(s, b, V_[1], vel=0.72, busy=True)
                drums(s, b, kick_v=0.6, slap_v=0.55, shaker_v=0.45, tamb_v=0.3)
                melody(s, b, [(0, 72, 1), (1, 74, 1), (2, 77, 2), (4, 79, 1), (5, 77, 1), (6, 81, 2)], inst="钢琴", vel=0.7)
            elif st == "reprise":
                melody(s, b, THEME[ph % 4], inst="钢琴", vel=0.72, legato=0.95)
                melody(s, b, THEME[ph % 4], inst="钟琴", oct=12, vel=0.34, lead=False); ph += 1
                harp_arp(s, b, tri, vel=0.4, top=64); string_pad(s, b, tri, vel=0.4)
                bass_line(s, b, root, vel=0.6, busy=True); drums(s, b, kick_v=0.42, slap_v=0.36, shaker_v=0.28)
            elif st == "end":
                if b == bars[0]:
                    melody(s, b, THEME[3], inst="钢琴", vel=0.6, legato=1.0); string_pad(s, b, I_[0], vel=0.34)
                else:
                    s.play("低音提琴", s.bar(b), 41, 0.5, dur=4.0)
                    for j, m in enumerate((53, 60, 65, 69, 77)):
                        s.play("竖琴", s.bar(b) + j * 0.06, m, 0.42)
                    s.play("钟琴", s.bar(b) + 0.35, 89, 0.32)
            ch += 1
        if half_t is not None:
            half_bar(half_t, (SAD if STYLE[sg["seg"]] in ("cold", "alone") else PROG)[ch % 4], st)
        if sg["seg"] == 5:
            s.play("钟琴", sg["start"], 89, 0.42)       # first coin
        if sg["seg"] == 12:
            s.play("钟琴", sg["start"] - 0.02, 89, 0.45)  # elevator ding lands with the doors

    tg = {"钢琴": 0.0, "竖琴": -10.5, "小提琴拨奏": -11.5, "中提琴拨奏": -12.5, "钟琴": -9.5, "圆号": -8.0}
    info = finish(mix, out + "_raw", lufs=-15.0, stems=stems, notes=s.notes, targets=tg)
    # music cut dead at BB's laugh (15 ms fade to true silence), back at the lone piano
    y, sr = sf.read(out + "_raw.wav"); t = np.arange(len(y)) / sr
    a, b2 = tl["music_cut"]["start"], tl["music_cut"]["end"]
    g = np.ones(len(y)); g[(t >= a) & (t < b2)] = 0
    fo = (t >= a - 0.015) & (t < a); g[fo] = (a - t[fo]) / 0.015
    y = (y * g[:, None])[: int((total + 0.5) * sr)]
    sf.write(out + ".wav", y, sr, subtype="PCM_24")
    return info


if __name__ == "__main__":
    configure_stdio()
    ap = argparse.ArgumentParser(); ap.add_argument("timeline"); ap.add_argument("out"); ap.add_argument("--stems", action="store_true")
    a = ap.parse_args()
    build(json.load(open(a.timeline)), a.out, a.stems)
    print("wrote", a.out + ".wav")
