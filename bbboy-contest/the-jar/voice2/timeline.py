"""Lock the film timeline to the recorded voices (sound first; picture follows).
Each segment = the lines it holds + air, rounded up to half a bar (1.5 s at 80 BPM), min one bar (3 s).
Run: python3 timeline.py LINES_DIR OUT_JSON"""
import json, math, sys

src, out = sys.argv[1], sys.argv[2]
L = json.load(open(f"{src}/lines.json"))["lines"]
LEAD, GAP, TAIL, UNIT = 0.25, 0.2, 0.35, 1.5
segs, lines, t = [], [], 0.0
for seg in range(1, 21):
    ls = [l for l in L if l["seg"] == seg]
    need = LEAD + sum(l["dur"] for l in ls) + GAP * max(0, len(ls) - 1) + TAIL
    d = max(3.0, math.ceil(need / UNIT - 1e-6) * UNIT)
    x = t + LEAD
    for l in ls:
        lines.append(dict(l, start=round(x, 3), end=round(x + l["dur"], 3))); x += l["dur"] + GAP
    segs.append(dict(seg=seg, start=t, dur=d)); t += d
segs.append(dict(seg="end", start=t, dur=6.0))
laugh = next(l for l in lines if l["id"] == "s14_bb")
tl = dict(bpm=80, unit=UNIT, story=t, total=t + 6.0, segments=segs, lines=lines,
          music_cut=dict(start=round(laugh["end"], 3), end=segs[14]["start"] + 0.4))
json.dump(tl, open(out, "w"), ensure_ascii=False, indent=1)
print(f"story {t:.1f}s + end card = {t + 6:.1f}s; music cut {tl['music_cut']}")
