#!/usr/bin/env python3
"""The Jar v2 score, CC0 real instruments (real-music skill).

80 BPM 4/4: one bar = 3.0 s = one story segment of SPEC_v2 (bar n starts at 3n s).
Bars 0-19 = segments 1-20, bars 20-21 = end card (60-66 s).

Usage: python3 score.py OUT_PREFIX --opt A|B [--stems]
  A "Storybook"   F major: piano lead, harp, pizzicato, warm strings, glockenspiel on the reprise.
  B "Music box"   D major: glockenspiel/vibraphone lead, cello line, flute answers, marimba.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

SK = Path("/home/user/Tailbet/.claude/skills/real-music/tools")
sys.path.insert(0, str(SK))
from mixdown import finish  # noqa: E402
from patterns import Song, answer, bass_line, drums, harp_arp, melody, piano_comp, pizz_bounce, string_pad  # noqa: E402
from sampler import Mix, configure_stdio  # noqa: E402

CUT = 40.2  # BB's laugh: music cut dead (segment 14)


def build(out, opt="A", stems=False):
    tr = 0 if opt == "A" else -3          # B sits a minor third lower (D major)
    mix = Mix(68.0, seed=7 if opt == "A" else 19)
    s = Song(mix, bpm=80.0, start=0.0)
    lead = "钢琴" if opt == "A" else "钟琴"
    lead_oct = 0 if opt == "A" else 12

    I, V, vi, IV = ((53, 57, 60), 53, (57, 60, 64)), ((48, 52, 55), 48, (52, 55, 59)), \
                   ((50, 53, 57), 50, (53, 57, 60)), ((46, 50, 53), 46, (50, 53, 57))
    prog = [I, V, vi, IV]
    sad = [vi, IV, ((43, 46, 50), 43, (46, 50, 53)), ((45, 49, 52), 45, (49, 52, 57))]  # Dm Bb Gm A
    theme = [  # (eighth slot, midi, eighths)
        [(0, 69, 2), (2, 72, 2), (4, 74, 3), (7, 72, 1)],
        [(0, 72, 2), (2, 69, 2), (4, 67, 4)],
        [(0, 65, 2), (2, 69, 2), (4, 72, 2), (6, 74, 2)],
        [(0, 72, 3), (3, 69, 1), (4, 67, 4)],
    ]
    T = lambda notes: [(a, m + tr, d) for a, m, d in notes]
    C = lambda c: (tuple(x + tr for x in c[0]), c[1] + tr, tuple(x + tr for x in c[2]))

    def pad(b, c, v):
        if opt == "A":
            string_pad(s, b, c[0], vel=v)
        else:
            s.play("大提琴长音", s.bar(b), c[1] - 12, v + 0.1, dur=s.bar(1) * 0.98)
            string_pad(s, b, c[0], vel=v * 0.8)

    # 0-1 intro: tower in the rain -> crane into the market
    for b in range(2):
        c = C(prog[b * 2])
        harp_arp(s, b, c[0], vel=0.30, top=67 + tr)
        pad(b, c, 0.26)
    s.play("钟琴", s.bar(0) + 0.05, 84 + tr, 0.30)
    # 2-3 market, 4-5 attic/first coin/window: the theme
    for i, b in enumerate(range(2, 6)):
        c = C(prog[i])
        melody(s, b, T(theme[i]), inst=lead, oct=lead_oct, vel=0.62 if b < 4 else 0.52, legato=0.95)
        if opt == "A":
            harp_arp(s, b, c[0], vel=0.32, top=64 + tr)
        else:
            harp_arp(s, b, c[0], vel=0.30, top=64 + tr, inst="马林巴")
        bass_line(s, b, c[1], vel=0.40)
    s.play("钟琴", s.bar(4) + 0.0, 89 + tr, 0.42)  # the first coin, clink on the downbeat
    # 6-8 seasons montage: rain / summer / snow, building
    for i, b in enumerate(range(6, 9)):
        c = C(prog[i])
        melody(s, b, T(theme[i]), inst=lead, oct=lead_oct, vel=0.66 + 0.05 * i, legato=0.95)
        pizz_bounce(s, b, c[0], vel=0.45 + 0.05 * i)
        bass_line(s, b, c[1], vel=0.5 + 0.05 * i)
        drums(s, b, kick_v=0.30 + 0.06 * i, slap_v=0.28, shaker_v=0.25 + 0.05 * i)
        if opt == "B" and i == 2:
            answer(s, b, [72 + tr, 74 + tr, 77 + tr], inst="长笛", vel=0.5, start=5)
    # 9 "...he had enough." entrance: the swell lands on 27.0 s
    c = C(I)
    melody(s, 9, T(theme[3]), inst=lead, oct=lead_oct, vel=0.82, legato=0.95)
    string_pad(s, 9, c[0], vel=0.5)
    s.play("圆号", s.bar(9), 53 + tr, 0.55, dur=2.8)
    s.play("圆号", s.bar(9), 60 + tr, 0.50, dur=2.8)
    s.play("吊镲", s.bar(9) - 0.02, 0, 0.30)
    bass_line(s, 9, c[1], vel=0.7)
    # 10 elevator rising: arps climb an octave per beat to the "ding"
    for k in range(4):
        cc = C(prog[k % 4])
        for j, m in enumerate(cc[0]):
            s.play("竖琴", s.bar(10) + k * s.q + j * s.e8 * 0.66, m + 12 * (k // 2), 0.38 + 0.04 * k)
    pad(10, C(V), 0.34)
    s.play("钟琴", s.bar(11) - 0.02, 89 + tr, 0.45)  # ding at 33.0
    # 11-13 lounge: cold, high, sparse; then cut dead at the laugh
    for i, b in enumerate(range(11, 14)):
        c = C(sad[i])
        s.play("弦乐长音", s.bar(b), c[0][2] + 12, 0.22, dur=2.9)
        s.play("颤音琴", s.bar(b) + 0.5, c[0][0] + 24, 0.25)
    # 14 silence after the laugh (40.2-43.0) then lone piano, minor
    c = C(sad[0])
    for j, m in enumerate((c[0][0] + 12, c[0][1] + 12, c[0][2] + 12)):
        s.play("钢琴", s.bar(14) + 1.6 + j * 0.42, m, 0.30)
    # 15 hope: the little light below - the theme's first phrase, tiny
    melody(s, 15, T(theme[0]), inst="钟琴", oct=12, vel=0.42)
    pad(15, C(I), 0.24)
    # 16 the run: driving pizz + drums
    for i, b in enumerate((16,)):
        c = C(V)
        pizz_bounce(s, b, c[0], vel=0.62)
        bass_line(s, b, c[1], vel=0.72, busy=True)
        drums(s, b, kick_v=0.6, slap_v=0.55, shaker_v=0.45, tamb_v=0.3)
        melody(s, b, T([(0, 72, 1), (1, 74, 1), (2, 77, 2), (4, 79, 1), (5, 77, 1), (6, 81, 2)]), inst=lead, oct=lead_oct, vel=0.7)
    # 17-19 reunion: full warm reprise
    for i, b in enumerate(range(17, 20)):
        c = C(prog[i])
        melody(s, b, T(theme[i]), inst=lead, oct=lead_oct, vel=0.84, legato=0.95)
        melody(s, b, T(theme[i]), inst="钟琴" if opt == "A" else "钢琴", oct=12 if opt == "A" else 0, vel=0.42, lead=False)
        harp_arp(s, b, c[0], vel=0.40, top=64 + tr)
        string_pad(s, b, c[0], vel=0.40)
        bass_line(s, b, c[1], vel=0.7, busy=True)
        drums(s, b, kick_v=0.5, slap_v=0.45, shaker_v=0.35, ghost=i == 1)
    # 20-21 end card: resolve on I, harp roll, tail to silence
    c = C(I)
    melody(s, 20, T(theme[3]), inst=lead, oct=lead_oct, vel=0.6, legato=1.0)
    string_pad(s, 20, c[0], vel=0.34)
    s.play("低音提琴", s.bar(21), c[1] - 12, 0.5, dur=4.0)
    for j, m in enumerate((53, 60, 65, 69, 77)):
        s.play("竖琴", s.bar(21) + j * 0.06, m + tr, 0.42)
    s.play("钟琴", s.bar(21) + 0.35, 89 + tr, 0.32)

    tg = {"钢琴": 0.0, "竖琴": -10.5, "小提琴拨奏": -11.5, "中提琴拨奏": -12.5, "钟琴": -8.0 if opt == "B" else -9.5,
          "马林巴": -11.0, "大提琴长音": -9.0, "圆号": -8.0, "长笛": -8.5}
    info = finish(mix, out, lufs=-15.0, stems=stems, notes=s.notes, targets=tg)
    return info


def main():
    configure_stdio()
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--opt", default="A"); ap.add_argument("--stems", action="store_true")
    a = ap.parse_args()
    print(json.dumps(build(a.out, a.opt, a.stems), ensure_ascii=False, indent=1)[:600])


if __name__ == "__main__":
    main()
