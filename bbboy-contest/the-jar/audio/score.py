#!/usr/bin/env python3
"""The Jar: original score from CC0 real-instrument samples (real-music skill). Times follow the picture (s):
  A   0-17   the cart, warm theme             C major, 84 bpm: harp, piano, soft pizz; laugh lift ~8.8
  A'  17-20  the billboard, the want          shimmer (Fmaj7 strings + glock gliss)
  B   20-25  the jar                          glock + harp lullaby motif; first coin 'ting' 21.9
  C   25-42.5 montage, three seasons          96 bpm. rain (light) -> summer (marimba) -> snow (lonely piano, A minor)
                                              then the jar fills: strings rise to a bright chord at the glint 41.5
  D   42.5-46.5 the glass elevator            rising harp; floor dings 45.0 / 45.46 / 46.0
  E   46.5-58.5 the Sky Lounge                cold: high strings in E minor, sparse vibraphone; 'plink' gag 51.7
  --  58.5-60.5 silence (he laughs alone, the room stares)
  F   60.5-64.5 alone at the window           solo piano, the theme in A minor
  G   64.5-70.5 Pip's wave, the decision      harp plays the warm theme softly; cello swell to 70.5
  H   70.5-74.5 the run                       132 bpm pizz + spiccato drive
  I   74.5-85.5 home, full warm theme; 85.5 final chord under the end card, ring out to ~90.5
Usage: python3 score.py OUT_PREFIX [--stems]"""
import sys, json
from pathlib import Path
SK = Path(__file__).resolve().parents[3] / ".claude" / "skills" / "real-music" / "tools"
sys.path.insert(0, str(SK))
from mixdown import finish
from patterns import Song, melody, harp_arp, piano_comp, bass_line, pizz_bounce, string_pad, drums
from sampler import Mix, configure_stdio

TOTAL = 91.5
C, G, Am, F, Em, Dm, E7 = (48, 52, 55), (43, 47, 50), (45, 48, 52), (41, 45, 48), (40, 43, 47), (38, 41, 45), (40, 44, 47)
# the warm theme (8th-note slots): "two friends at a cart"
THEME = [[(0, 72, 2), (2, 74, 2), (4, 76, 3), (7, 79, 1)], [(0, 79, 2), (2, 76, 2), (4, 74, 4)],
         [(0, 72, 2), (2, 76, 2), (4, 77, 2), (6, 76, 2)], [(0, 74, 3), (3, 72, 1), (4, 72, 4)]]


def gliss(song, t, notes, inst="竖琴", vel=0.45, gap=0.045):
    for j, m in enumerate(notes): song.play(inst, t + j * gap, m, vel)


def build(out, stems=False):
    mix = Mix(TOTAL, seed=11); notes = []

    # ---------------- A 0-17: the cart (84 bpm, bar 2.857 s)
    a = Song(mix, bpm=84, start=0.3)
    prog = [C, G, Am, F, C, G]
    for b in range(6):
        tri = prog[b]
        harp_arp(a, b, tri, vel=0.3 if b else 0.22, top=67)
        a.play("大提琴长音", a.bar(b), tri[0], 0.3, dur=a.bar(b + 1) - a.bar(b))
        if b >= 1: melody(a, b, THEME[(b - 1) % 4], inst="钢琴", vel=0.5, legato=0.95)
        if b >= 2: pizz_bounce(a, b, tri, vel=0.28)
    notes += a.notes

    # ---------------- A' 17-20: the billboard (the want): shimmer
    for m in (65, 69, 72, 76): a.play("弦乐长音", 17.1, m, 0.34, dur=3.0)
    gliss(a, 17.15, [65, 69, 72, 76, 79, 84, 88], vel=0.4)
    for j, m in enumerate((88, 91, 96)): a.play("钟琴", 17.5 + j * 0.13, m, 0.32)

    # ---------------- B 20-25: the jar lullaby (72 bpm, bar 3.33 s)
    bj = Song(mix, bpm=72, start=20.0)
    lull = [[(0, 79, 2), (2, 76, 2), (4, 77, 2), (6, 74, 2)], [(0, 76, 2), (2, 72, 2), (4, 74, 4)]]
    for b in range(2):
        melody(bj, b, lull[b], inst="钟琴", vel=0.42, pan=0.1)
        harp_arp(bj, b, [C, G][b], vel=0.24, top=64)
    bj.play("钟琴", 21.9, 96, 0.45)                                                   # the first coin: ting
    notes += bj.notes

    # ---------------- C 25-42.5: montage (96 bpm, bar 2.5 s)
    m = Song(mix, bpm=96, start=25.0)
    # beat 1, rain (bars 0-1) and beat 2, summer (bars 2-3): the theme, lighter, then brighter
    for b, tri in enumerate([C, G, F, C]):
        pizz_bounce(m, b, tri, vel=0.36)
        bass_line(m, b, tri[0], vel=0.42, inst="大提琴拨奏")
        if b < 2: melody(m, b, THEME[b], inst="长笛断奏", vel=0.42)
        else: melody(m, b, THEME[b], inst="马林巴", vel=0.5)
    for t in (29.6, 34.6): m.play("钟琴", t, 91, 0.35); m.play("钟琴", t + 0.08, 96, 0.3)     # jar inserts: ting
    # beat 3, snow (35-39.5): the theme in A minor on lonely piano, lots of air
    sn = Song(mix, bpm=72, start=35.0)
    for b, tri in enumerate([Am, F]):
        sn.play("大提琴长音", sn.bar(b), tri[0], 0.22, dur=3.3)
        melody(sn, b, [[(0, 72, 3), (3, 71, 1), (4, 69, 4)], [(0, 67, 2), (2, 69, 2), (4, 64, 4)]][b], inst="钢琴", vel=0.42, legato=0.95)
    notes += m.notes + sn.notes
    # the jar is full (39.5-42.5): strings rise to a bright chord at the glint (41.5)
    for j, mm in enumerate((60, 64, 67, 72)): m.play("弦乐长音", 39.5 + j * 0.35, mm, 0.3, dur=3.0 - j * 0.35)
    gliss(m, 41.3, [72, 76, 79, 84, 88], inst="竖琴", vel=0.42)
    for j, mm in enumerate((84, 88, 91)): m.play("钟琴", 41.5 + j * 0.1, mm, 0.4)

    # ---------------- D 42.5-46.5: the glass elevator, rising harp
    el = Song(mix, bpm=120, start=42.5)
    for k in range(8):
        base = [48, 50, 52, 53, 55, 57, 59, 60][k]
        for j, d in enumerate((0, 4, 7, 12)): el.play("竖琴", 42.5 + k * 0.42 + j * 0.09, base + d + 12, 0.3 + k * 0.02)
    el.play("弦乐长音", 42.5, 67, 0.25, dur=4.0); el.play("弦乐长音", 44.0, 72, 0.25, dur=2.5)
    for t, mm in ((45.0, 84), (45.46, 86)): el.play("钟琴", t, mm, 0.3)
    el.play("钟琴", 46.0, 88, 0.45); el.play("钟琴", 46.18, 84, 0.42)                    # ding-dong: floor 88

    # ---------------- E 46.5-58.5: the Sky Lounge, cold (E minor, high, thin)
    lo = Song(mix, bpm=60, start=46.5)
    for m2_ in (64, 71, 76, 78): lo.play("弦乐长音", 46.6, m2_, 0.3, dur=4.2)                 # awe: Em(add9), wide
    gliss(lo, 46.6, [64, 67, 71, 76, 79, 83, 88], vel=0.35)
    cold = [(50.5, 76), (51.5, 79), (52.9, 74), (54.5, 76), (55.5, 71), (56.5, 74), (57.5, 71)]
    for t, mm in cold: lo.play("颤音琴", t, mm, 0.3, pan=0.2)
    for t0, chord in ((50.5, (64, 71, 76)), (54.5, (62, 69, 74))):
        for mm in chord: lo.play("弦乐长音", t0, mm, 0.2, dur=4.0)
    lo.play("小提琴拨奏", 51.72, 84, 0.45); lo.play("小提琴拨奏", 52.8, 86, 0.38)          # the tiny food: plink, plink
    # 58.5-60.5: silence

    # ---------------- F 60.5-64.5: alone at the window, solo piano (A minor)
    fw = Song(mix, bpm=66, start=60.6)
    melody(fw, 0, [(0, 69, 2), (2, 71, 2), (4, 72, 3), (7, 76, 1)], inst="钢琴", vel=0.38, legato=0.95)
    for t, mm in ((60.6, 45), (62.4, 41)): fw.play("钢琴", t, mm, 0.3); fw.play("钢琴", t + 0.01, mm + 12, 0.25)
    notes += fw.notes

    # ---------------- G 64.5-70.5: Pip's wave (the theme on harp), then the decision (cello swell)
    pw = Song(mix, bpm=84, start=64.6)
    for b in range(2):
        melody(pw, b, THEME[b], inst="竖琴", vel=0.45, pan=0.2)
        pw.play("弦乐长音", pw.bar(b), [C, G][b][0] + 12, 0.18, dur=2.8)
    notes += pw.notes
    for j, mm in enumerate((36, 43, 48)): pw.play("大提琴长音", 68.5, mm, 0.25 + j * 0.04, dur=2.1)
    for mm in (55, 59, 62): pw.play("弦乐长音", 69.3, mm, 0.32, dur=1.3)

    # ---------------- H 70.5-74.5: the run (132 bpm, bar 1.82 s)
    r = Song(mix, bpm=132, start=70.5)
    for b, tri in enumerate([C, F, G]):
        pizz_bounce(r, b, tri, vel=0.5)
        bass_line(r, b, tri[0], vel=0.55, busy=True)
        for k in range(8): r.play("小提琴跳弓", r.bar(b) + k * r.e8, tri[2] + 24 if k % 2 else tri[0] + 24, 0.34)
        drums(r, b, kick_v=0.42, slap_v=0.36, shaker_v=0.3)
    for mm in (55, 59, 62, 67): r.play("弦乐长音", 73.5, mm, 0.32, dur=1.1)

    # ---------------- I 74.5-85.5: home. The full warm theme (84 bpm, bar 2.857 s)
    h = Song(mix, bpm=84, start=74.6)
    prh = [C, G, Am, F]
    for b in range(4):
        tri = prh[b]
        string_pad(h, b, tri, vel=0.36)
        harp_arp(h, b, tri, vel=0.32, top=67)
        bass_line(h, b, tri[0], vel=0.45)
        melody(h, b, THEME[b], inst="钢琴", vel=0.66, legato=0.95)
        melody(h, b, THEME[b], inst="弦乐长音", vel=0.36, lead=False, legato=0.95)
        if b >= 1: h.play("圆号", h.bar(b), tri[0] + 12, 0.32, dur=h.bar(b + 1) - h.bar(b))
    notes += h.notes
    # final chord at 85.6 under the end card, sparkle out
    for mm in (36, 48, 55, 60, 64, 67, 72, 76):
        h.play("弦乐长音" if mm >= 55 else "大提琴长音", 85.9, mm, 0.38, dur=5.0)
    h.play("钢琴", 85.9, 48, 0.55); h.play("钢琴", 85.9, 60, 0.5); h.play("圆号", 85.9, 48, 0.35, dur=4.6)
    gliss(h, 85.9, [48, 52, 55, 60, 64, 67, 72, 76], vel=0.42)
    for j, mm in enumerate((84, 88, 91)): h.play("钟琴", 88.0 + j * 0.12, mm, 0.3)

    return finish(mix, out, lufs=-16.0, stems=stems, notes=notes,
                  targets={"钢琴": 0.0, "竖琴": -7.0, "小提琴拨奏": -11.0, "中提琴拨奏": -12.0, "钟琴": -9.0, "颤音琴": -8.0,
                           "马林巴": -4.0, "长笛断奏": -5.0, "弦乐长音": -6.5, "大提琴长音": -9.0, "大提琴拨奏": -11.0,
                           "小提琴跳弓": -12.0, "圆号": -10.0, "低音提琴": -10.0})


if __name__ == "__main__":
    configure_stdio()
    print(json.dumps(build(sys.argv[1], "--stems" in sys.argv), ensure_ascii=False, indent=1)[:1200])
