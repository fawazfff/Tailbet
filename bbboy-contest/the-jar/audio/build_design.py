"""Generate out/cues.json (the picture's action cues, 24 fps) and audio/sounddesign.json from out/timeline.json.

Sound first: these cue times are the contract the animation is keyed to (a coin lands on its clink, a foot on its step).
Every sound has a visible on-screen cause (lessons.md). Run from the-jar/: python3 audio/build_design.py
"""
import json

FPS = 24
tl = json.load(open("out/timeline.json"))
seg = {s["seg"]: s["start"] for s in tl["segments"]}
dur = {s["seg"]: s["dur"] for s in tl["segments"]}
line = {l["id"]: l for l in tl["lines"]}
T = lambda n, rel: seg[n] + rel

# ---------------------------------------------------------------- cue events: (seg, rel s, kind, id, weight, pan)
EV = [
    (3, 0.55, "flame", "market:wok:flame", 1.0, -0.35),       # Pip tosses noodles, flame burst
    (3, 2.30, "bowl", "market:bowl:grandma", 0.8, 0.25),      # BB sets the bowl down for grandma
    (5, 0.45, "write", "attic:label:0", 0.7, 0.1), (5, 0.95, "write", "attic:label:1", 0.7, 0.1),
    (5, 2.80, "coin", "attic:coin:first", 1.2, 0.15),         # the first coin, on "Every single coin"
    (7, 3.60, "coin", "seasons:coin:rain", 0.8, 0.2),
    (8, 3.50, "coin", "seasons:coin:summer", 0.8, 0.2),
    (9, 0.30, "snow", "seasons:snow:0", 0.6, -0.2), (9, 0.85, "snow", "seasons:snow:1", 0.6, -0.15),
    (9, 2.40, "coin", "seasons:coin:winter", 1.0, 0.0),       # close on the full, glinting jar
    *[(10, 0.30 + 0.42 * k, "step", f"entrance:step:{k}", 0.6, 0.1 - 0.05 * k) for k in range(5)],
    (10, 2.90, "door", "entrance:revolving", 1.0, -0.1),
    (11, 2.85, "ding", "elevator:ding", 1.0, 0.0),            # "Ding" as the numbers reach 88
    (12, 0.05, "doors", "lounge:doors:open", 1.0, 0.0),
    (12, 2.60, "clink", "lounge:glass:0", 0.6, -0.4),
    (13, 0.90, "clink", "lounge:glass:1", 0.5, 0.45),
    (13, 2.30, "dish", "lounge:dish:tiny", 0.8, 0.2),         # the tiny dish is placed
    (15, 0.40, "step", "lounge:step:0", 0.4, 0.3), (15, 1.10, "step", "lounge:step:1", 0.4, 0.35),
    (17, 0.10, "cloth", "run:bowtie", 0.9, 0.0),
    (17, 0.75, "whoosh", "run:elevator:drop", 1.2, 0.0),
    (17, 1.45, "door", "run:door:burst", 1.1, 0.3),
    (18, 1.50, "stool", "cart:stool:sit", 0.8, -0.1),
    *[(18, 2.05 + 0.11 * k, "coin", f"cart:tipjar:{k}", 0.7 + 0.05 * (k % 3), 0.15) for k in range(8)],  # cascade
    (19, 0.35, "slurp", "cart:slurp:bb", 0.9, -0.15), (19, 1.75, "slurp", "cart:slurp:pip", 0.8, 0.2),
]
events = [dict(f=round(T(s, r) * FPS, 2), kind=k, id=i, weight=w, pan=p) for s, r, k, i, w, p in EV]
events.sort(key=lambda e: e["f"])
total = tl["total"]
acts = {f"seg{n}": {"from": round(seg[n] * FPS), "dur": round(dur[n] * FPS)} for n in range(1, 21)}
acts["endcard"] = {"from": round(seg["end"] * FPS), "dur": round(6 * FPS)}
json.dump(dict(fps=FPS, bpm=80, total=round(total * FPS), acts=acts, events=events), open("out/cues.json", "w"), indent=1)

# ---------------------------------------------------------------- samples
A = "audio/assets"
def smp(f, **k): return dict(file=f"{A}/{f}", **k)
samples = {
    "fx.flame": smp("foley/mk-1346.wav", end=2.4, fade_out=0.4, norm_peak_db=-6),
    "fx.bowl": smp("foley/mk-2934.wav", mono=True, norm_peak_db=-6),
    "fx.write0": smp("foley/mk-3194.wav", start=1.45, mono=True, norm_peak_db=-8),
    "fx.coin": smp("foley/mk-1993.wav", start=0.035, mono=True, norm_peak_db=-4),
    "fx.coin2": smp("foley/mk-1939.wav", start=0.035, mono=True, norm_peak_db=-5),
    "fx.door": smp("foley/mk-191.wav", norm_peak_db=-6, fade_out=0.3),
    "fx.lift_doors": smp("foley/mk-2709.wav", norm_peak_db=-7, eq=dict(hp=120)),
    "fx.ding": smp("motion/mk-1791.wav", mono=True, norm_peak_db=-6),
    "fx.clink": smp("foley/mk-2936.wav", mono=True, norm_peak_db=-8),
    "fx.dish": smp("foley/mk-2935.wav", mono=True, norm_peak_db=-8),
    "fx.cloth": smp("foley/mk-1898.wav", start=1.3, mono=True, norm_peak_db=-8),
    "fx.whoosh": smp("motion/mk-1490.wav", norm_peak_db=-5),
    "fx.stool": smp("foley/mk-1016.wav", mono=True, norm_peak_db=-9),
    "fx.slurp": smp("foley/mk-153.wav", start=1.45, end=2.45, mono=True, norm_peak_db=-6),
    "fx.wok": smp("foley/mk-121.wav", start=3.0, end=6.2, fade_in=0.15, fade_out=0.6, norm_peak_db=-12),
    "fx.run": smp("foley/mk-1192.wav", start=0.0, end=3.0, fade_out=0.5, norm_peak_db=-9),
}
slices = {
    "fx.steps": dict(file=f"{A}/foley/mk-1274.wav", start=0.5, end=12.0, len=0.3, min_gap=0.18, gate_db=-10, max=8,
                     mono=True, norm_peak_db=-8, fade_out=0.05, pitch=3.0),   # +3 st: little feet
    "fx.heels": dict(file=f"{A}/foley/mk-542.wav", len=0.35, min_gap=0.2, gate_db=-10, max=4, mono=True,
                     norm_peak_db=-10, fade_out=0.08, pitch=2.0, eq=dict(lp=7000)),
    "fx.snow": dict(file=f"{A}/foley/mk-539.wav", len=0.5, min_gap=0.3, gate_db=-10, max=4, mono=True,
                    norm_peak_db=-9, fade_out=0.1, pitch=2.0),
}
pools = {"fx.flame": ["fx.flame"], "fx.bowl": ["fx.bowl"], "fx.write": ["fx.write0"], "fx.coin": ["fx.coin", "fx.coin2"],
         "fx.door": ["fx.door"], "fx.lift_doors": ["fx.lift_doors"], "fx.ding": ["fx.ding"], "fx.clink": ["fx.clink"],
         "fx.dish": ["fx.dish"], "fx.cloth": ["fx.cloth"], "fx.whoosh": ["fx.whoosh"], "fx.stool": ["fx.stool"],
         "fx.slurp": ["fx.slurp"], "fx.steps": ["fx.steps#*"], "fx.heels": ["fx.heels#*"], "fx.snow": ["fx.snow#*"]}
R = lambda name, kind, pool, g, idre=None, **k: dict(name=name, match=dict(kind=kind, **({"id": idre} if idre else {})),
                                                   pool=pool, gain_db=g, weight_db=3, jitter_db=1.0, **k)
rules = [
    R("fx.flame", "flame", "fx.flame", -4, align="peak"),
    R("fx.bowl", "bowl", "fx.bowl", -6),
    R("fx.write", "write", "fx.write", -10, pitch=[-1, 1], qa_ok="a scribble: the first stroke lands on the cue, the animation keys the pen to it"),
    R("fx.coin.solo", "coin", "fx.coin", -3, idre="^(attic|seasons)", mode="fixed", qa_ok="coins tumbling: first contact on the cue, the rattle follows; animation keys the coin to the first contact"),
    R("fx.coin.cascade", "coin", "fx.coin", -3, idre="^cart:tipjar", pitch=[-1.5, 1.5], gain_ramp=[-2, 1]),
    R("fx.snow", "snow", "fx.snow", -8, qa_ok="a crunch builds over 150 ms as the foot settles"),
    R("fx.step.street", "step", "fx.steps", -4, idre="^entrance"),
    R("fx.step.marble", "step", "fx.heels", -14, idre="^lounge"),
    R("fx.door", "door", "fx.door", -6, idre="^entrance", qa_ok="a sliding door: the slide starts on the cue and peaks as it stops; the door animation follows"),
    R("fx.door.burst", "door", "fx.door", -1, idre="^run", qa_ok="the door swings open from the cue; peak as it stops"),
    R("fx.ding", "ding", "fx.ding", -6),
    R("fx.doors", "doors", "fx.lift_doors", -8),
    R("fx.clink", "clink", "fx.clink", -11, pitch=[-0.5, 0.8]),
    R("fx.dish", "dish", "fx.dish", -9, pitch=[2, 2]),          # a tiny dish: pitched up
    R("fx.cloth", "cloth", "fx.cloth", -2),
    R("fx.whoosh", "whoosh", "fx.whoosh", -5, align="peak"),
    R("fx.stool", "stool", "fx.stool", -10),
    R("fx.slurp", "slurp", "fx.slurp", -2, pitch=[1, 2.5]),
]
place = [
    dict(sample="fx.wok", at=T(3, 0.5), gain_db=-6, pan=-0.35, qa_ok="a sizzle bed, not a hit"),
    dict(sample="fx.run", at=T(17, 1.9), gain_db=0, qa_ok="a run of splashing steps, a bed"),
]
# ---------------------------------------------------------------- ambience beds (zones); cut dead with the laugh
laugh_end = tl["music_cut"]["start"]
amb = lambda name, f, a, u, g, **k: dict(name=name, file=f"{A}/ambience/{f}", at=round(a, 3), until=round(u, 3), gain_db=g, **k)
ambience = [
    amb("am.rain.open", "mk-1247.wav", 0.0, T(2, 3.5), -16, fade_in=0.8, fade_out=2.5, src_start=20),
    amb("am.city.open", "mk-2678.wav", 0.0, T(2, 2.0), -24, fade_out=2.0, eq=dict(hp=150)),
    amb("am.market", "mk-981.wav", T(2, 1.5), T(5, 0.0), -20, fade_in=2.5, fade_out=0.25, eq=dict(hp=180, lp=9000)),
    amb("am.attic.rain", "mk-1249.wav", T(5, 0.0), T(7, 0.0), -30, fade_in=0.5, fade_out=0.3, eq=dict(lp=2500)),  # rain on the roof, through the window
    amb("am.umbrella", "mk-1263.wav", T(7, 0.0), T(8, 0.0), -16, fade_in=0.1, fade_out=0.1),
    amb("am.market.rain", "mk-981.wav", T(7, 0.0), T(8, 0.0), -27, fade_in=0.1, fade_out=0.1, src_start=60, eq=dict(hp=200, lp=7000)),
    amb("am.summer", "mk-1787.wav", T(8, 0.0), T(9, 0.0), -19, fade_in=0.1, fade_out=0.1),
    amb("am.winter", "mk-1237.wav", T(9, 0.0), T(10, 0.0), -20, fade_in=0.1, fade_out=0.6, eq=dict(hp=200)),
    amb("am.street", "mk-2678.wav", T(10, 0.0), T(11, 0.3), -22, fade_in=0.3, fade_out=0.4, src_start=40),
    dict(name="am.lift", file=f"{A}/motion/mk-2504.wav", at=round(T(11, 0.0),3), until=round(T(12, 0.2),3), gain_db=-24, fade_in=0.6, fade_out=0.2, eq=dict(hp=60, lp=1200)) if True else amb("x", "mk-2504.wav", T(11, 0.0), T(12, 0.2), -24, fade_in=0.6, fade_out=0.2, eq=dict(hp=60, lp=1200)),
    amb("am.lounge", "mk-453.wav", T(12, 0.0), laugh_end, -19, fade_in=0.4, fade_out=0.015),  # chatter cut dead after the laugh
    amb("am.market.far", "mk-981.wav", T(16, 0.5), T(17, 0.0), -34, fade_in=1.5, fade_out=0.3, eq=dict(hp=300, lp=3000)),
    amb("am.street.run", "mk-1264.wav", T(17, 1.4), T(18, 0.0), -18, fade_in=0.2, fade_out=0.3),
    amb("am.market.end", "mk-981.wav", T(18, 0.0), T(20, 1.5), -21, fade_in=0.4, fade_out=2.0, src_start=100, eq=dict(hp=180, lp=9000)),
    amb("am.rain.end", "mk-1247.wav", T(20, 0.0), total - 0.3, -18, fade_in=1.5, fade_out=4.0, src_start=120),
]
# ---------------------------------------------------------------- music: our own score, rides under every line
rides = [[0.0, 0.0]]
for l in tl["lines"]:
    a, b = l["start"] - 0.15, l["end"] + 0.25
    dd = -11.0 if l["role"] == "N" else -16.0   # kid voices share the piano's range: duck deeper
    rides += [[round(a - 0.1, 3), 0.0], [round(a, 3), dd], [round(b, 3), dd], [round(b + 0.25, 3), 0.0]]
rides.sort()
clean = []
for t, g in rides:  # merge overlapping ducks: keep the deepest
    if clean and t <= clean[-1][0] + 1e-3: clean[-1][1] = min(clean[-1][1], g)
    else: clean.append([t, g])
design = {
    "_doc": "The Jar v2 soundtrack: real Mixkit recordings (audit.json) + our CC0 real-instrument score + the dialogue "
            "(added after this mix by voice2/final_mix.py). Every effect has an on-screen cause (out/cues.json).",
    "duration": total, "cues": "out/cues.json",
    "samples": samples, "slices": slices, "pools": pools, "rules": rules, "place": place, "ambience": ambience,
    "music": {"file": "out/audio/score.wav", "src_bpm": 80, "target_bpm": 80, "stretch": "none", "gain_db": 0,
              "segments": [{"label": "whole score, already cut to the timeline", "src_from": 0.0, "src_to": total,
                            "at": 0.0, "fade_in_at_start": False, "qa_ok": "score is cut dead on purpose at the laugh"}]},
    "_buses_doc": "music ducks 11 dB under every spoken line (v1 premix: the ending reprise covered the words); "
                  "ambience ducks 6 dB under lines so voices stay on top.",
    "buses": {"music": {"auto": clean},
              "amb": {"gain_db": 8.0, "auto": [[p[0], max(p[1], -6.0) * 1.0 if p[1] > -11.5 else -9.0] for p in clean]}, "sfx": {"gain_db": 0.0}},
    "master": {"lufs": -14, "ceiling": 0.77, "no_glue": True},
}
json.dump(design, open("audio/sounddesign.json", "w"), indent=1)
print(len(events), "cue events;", len(ambience), "beds;", len(clean), "music ride points")
