#!/usr/bin/env python3
"""The Lucky Coin: original orchestral score from CC0 real-instrument samples (real-music skill).
Sections follow the picture (seconds):
  A 0-20   rain, broke, the coin       D minor, slow: piano, cello, harp; sparkle at the coin shock (16.0)
  B 20-33  big plans montage           playful pizzicato, 112 bpm; stings at 22.3 (price), 26.3 (door), 30.7 (alarm)
  C 33-50  bench, then Pip             sad strings; Pip's little tune on harp from 39
  D 50-59  letting go                  warm build; chime at the coin drop (57.2)
  E 59-76  the dance                   full and bouncy, 120 bpm
  F 76-93  rooftop and end card        the theme, big and warm, final chord at 88
Usage: python3 score.py OUT_PREFIX [--stems]"""
import sys, json
from pathlib import Path
SK = Path(__file__).resolve().parents[3] / ".claude" / "skills" / "real-music" / "tools"
sys.path.insert(0, str(SK))
from mixdown import finish
from patterns import Song, melody, harp_arp, piano_comp, bass_line, pizz_bounce, string_pad, answer, drums
from sampler import Mix, configure_stdio

TOTAL = 120.0


def gliss(song, t, notes, inst="竖琴", vel=0.45, gap=0.04):
    for j, m in enumerate(notes): song.play(inst, t + j * gap, m, vel)


def build(out, stems=False):
    mix = Mix(TOTAL, seed=7)

    # ---------------- A: 0-20, D minor, 72 bpm (bar = 3.33 s)
    a = Song(mix, bpm=72, start=0.3)
    Dm, Bb, F, A7 = (50, 53, 57), (46, 50, 53), (53, 57, 60), (45, 49, 52)
    prog = [Dm, Bb, F, A7, Dm]
    theme_min = [[(0, 69, 3), (3, 67, 1), (4, 65, 4)], [(0, 62, 2), (2, 65, 2), (4, 67, 4)],
                 [(0, 69, 2), (2, 72, 2), (4, 70, 4)], [(0, 69, 6)], [(0, 62, 8)]]
    for b in range(6):
        tri = prog[b % 5]
        harp_arp(a, b, tri, vel=0.28, top=62)
        a.play("大提琴长音", a.bar(b), tri[0] - 12, 0.42, dur=a.bar(b + 1) - a.bar(b))
        if b >= 1: melody(a, b, theme_min[(b - 1) % 5], inst="钢琴", vel=0.55, legato=0.95)
    # the coin: harp gliss + glockenspiel sparkle at 16.0, then a held bright chord
    gliss(a, 17.7, [62, 65, 69, 74, 77, 81, 86], vel=0.5)
    for j, m in enumerate((86, 89, 93)): a.play("钟琴", 17.96 + j * 0.09, m, 0.5)
    a.play("弦乐长音", 18.0, 62, 0.4, dur=3.8); a.play("弦乐长音", 18.0, 69, 0.36, dur=3.8)

    # ---------------- B: 20-33, F major playful, 112 bpm (bar = 2.14 s)
    bsong = Song(mix, bpm=112, start=22.0)
    F_, C_, Dm_, Bb_ = (53, 57, 60), (48, 52, 55), (50, 53, 57), (46, 50, 53)
    pr = [F_, C_, Dm_, Bb_, F_, C_]
    sneak = [[(0, 72, 1), (2, 74, 1), (4, 76, 1), (6, 77, 1)], [(0, 76, 1), (2, 74, 1), (4, 72, 2)],
             [(0, 69, 1), (2, 72, 1), (4, 74, 1), (6, 77, 1)], [(0, 74, 1), (2, 70, 1), (4, 69, 2)],
             [(0, 72, 1), (2, 74, 1), (4, 76, 1), (6, 77, 1)], [(0, 79, 2), (4, 72, 2)]]
    for b in range(15):
        pizz_bounce(bsong, b, pr[b % 6], vel=0.5)
        bass_line(bsong, b, pr[b % 6][0] - 12, vel=0.5, inst="大提琴拨奏")
        if b % 5 != 4: melody(bsong, b, sneak[b % 6], inst="长笛断奏", vel=0.5)
        for k in range(4): bsong.play("木鱼高" if k % 2 else "木鱼低", bsong.bar(b) + k * bsong.q, 60, 0.32)
    # fail stings: sad trombone at the price tag, thump at the door, cymbal at the alarm
    for j, m in enumerate((58, 57, 56, 55)): bsong.play("长号断奏", 30.6 + j * 0.28, m, 0.6)
    bsong.play("大鼓", 40.33, 36, 0.8); bsong.play("长号断奏", 40.38, 41, 0.55)
    bsong.play("吊镲", 50.17, 60, 0.6); bsong.play("小号", 50.17, 77, 0.5); bsong.play("小号", 50.42, 76, 0.5)

    # ---------------- C: 33-50, sad then Pip's tune, 80 bpm (bar = 3.0 s)
    c = Song(mix, bpm=80, start=55.0)
    prc = [Dm, Bb, F, (48, 52, 55), Dm, Bb]
    for b in range(6):
        string_pad(c, b, prc[b], vel=0.3)
        if b < 2: melody(c, b, [(0, 69, 4), (4, 65, 4)], inst="钢琴", vel=0.45, legato=0.95)
    # Pip's ukulele tune (harp, bright and small) from 39.0
    pip = Song(mix, bpm=120, start=62.0)
    tune = [[(0, 77, 1), (1, 76, 1), (2, 77, 1), (4, 81, 2), (6, 79, 2)], [(0, 77, 1), (2, 74, 1), (4, 72, 4)],
            [(0, 74, 1), (1, 76, 1), (2, 77, 1), (4, 79, 2), (6, 81, 2)], [(0, 79, 2), (2, 77, 2), (4, 77, 4)]]
    for b in range(5):
        melody(pip, b, tune[b % 4], inst="竖琴", vel=0.5, pan=0.25)
        for k in range(4): pip.play("小提琴拨奏", pip.bar(b) + k * pip.q, [65, 69, 72, 69][k], 0.26)

    # ---------------- D: 50-59, warm build, 80 bpm
    d = Song(mix, bpm=80, start=73.0)
    prd = [F, (48, 52, 55), Dm, Bb]
    for b in range(3):
        string_pad(d, b, prd[b], vel=0.32 + b * 0.06)
        harp_arp(d, b, prd[b], vel=0.32, top=72)
        melody(d, b, [[(0, 72, 4), (4, 74, 4)], [(0, 76, 4), (4, 77, 4)], [(0, 79, 8)]][b], inst="钢琴", vel=0.55 + b * 0.05, legato=0.95)
    for j, m in enumerate((84, 88, 91, 96)): d.play("钟琴", 80.17 + j * 0.07, m, 0.5)          # coin drops in the hat
    gliss(d, 80.2, [65, 69, 72, 77, 81, 84], vel=0.4)

    # ---------------- E: 59-76, the dance, 120 bpm (bar = 2.0 s)
    e = Song(mix, bpm=120, start=82.0)
    pre = [F_, C_, Dm_, Bb_]
    hook = [[(0, 72, 1), (1, 74, 1), (2, 77, 2), (4, 76, 1), (5, 74, 1), (6, 72, 2)],
            [(0, 74, 2), (2, 72, 1), (3, 69, 1), (4, 67, 4)],
            [(0, 69, 1), (1, 72, 1), (2, 74, 2), (4, 77, 2), (6, 79, 2)],
            [(0, 77, 2), (2, 76, 2), (4, 77, 4)]]
    for b in range(8):
        tri = pre[b % 4]
        pizz_bounce(e, b, tri, vel=0.55)
        bass_line(e, b, tri[0], vel=0.62, busy=True)
        piano_comp(e, b, tuple(n + 12 for n in tri), vel=0.32)
        drums(e, b, kick_v=0.55, slap_v=0.48, clap_v=0.3 if b >= 2 else 0.0, shaker_v=0.35, tamb_v=0.25 if b >= 4 else 0.0)
        melody(e, b, hook[b % 4], inst="钢琴", vel=0.72)
        if b >= 4:
            melody(e, b, hook[b % 4], inst="钟琴", oct=12, vel=0.4, lead=False)
            for k in (1, 3): e.play("圆号断奏", e.bar(b) + k * e.q, tri[1] + 12, 0.42)
    # coin tips: tiny glock pings over the dance
    for k in range(14): e.play("钟琴", 82.0 + (110 + k * 18 + 16) / 24.0, [84, 88, 91][k % 3], 0.28)

    # ---------------- F: 76-94, the warm theme, 84 bpm (bar = 2.86 s)
    f = Song(mix, bpm=84, start=99.0)
    prf = [F, (48, 52, 55), Dm, Bb, F, (48, 52, 55)]
    warm = [[(0, 72, 3), (3, 74, 1), (4, 77, 4)], [(0, 76, 2), (2, 74, 2), (4, 72, 4)],
            [(0, 69, 2), (2, 72, 2), (4, 74, 2), (6, 77, 2)], [(0, 76, 4), (4, 74, 4)]]
    for b in range(5):
        tri = prf[b % 4]
        string_pad(f, b, tri, vel=0.42)
        harp_arp(f, b, tri, vel=0.36, top=67)
        bass_line(f, b, tri[0], vel=0.5)
        melody(f, b, warm[b % 4], inst="钢琴", vel=0.7, legato=0.95)
        melody(f, b, warm[b % 4], inst="弦乐长音", vel=0.42, lead=False, legato=0.95)
        if b >= 2: f.play("圆号", f.bar(b), tri[0] + 12, 0.38, dur=f.bar(b + 1) - f.bar(b))
    # final chord at 88 (end card) and a sparkle out
    for m in (41, 53, 60, 65, 69, 72, 77):
        f.play("弦乐长音" if m >= 55 else "大提琴长音", 114.0, m, 0.42, dur=5.2)
    f.play("钢琴", 114.0, 53, 0.6); f.play("钢琴", 114.0, 65, 0.55); f.play("圆号", 114.0, 53, 0.4, dur=5.0)
    gliss(f, 114.0, [53, 57, 60, 65, 69, 72, 77, 81], vel=0.45)
    for j, m in enumerate((89, 93, 96)): f.play("钟琴", 116.2 + j * 0.12, m, 0.35)

    return finish(mix, out, lufs=-16.0, stems=stems, notes=a.notes + bsong.notes + e.notes + f.notes,
                  targets={"钢琴": 0.0, "竖琴": -7.5, "小提琴拨奏": -11.0, "中提琴拨奏": -12.0, "钟琴": -9.0,
                           "长笛断奏": -6.0, "弦乐长音": -6.5, "大提琴长音": -8.0, "圆号": -9.0, "圆号断奏": -10.0})


if __name__ == "__main__":
    configure_stdio()
    print(json.dumps(build(sys.argv[1], "--stems" in sys.argv), ensure_ascii=False, indent=1)[:1500])
