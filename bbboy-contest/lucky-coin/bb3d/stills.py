"""One review still per scene. Usage: python stills.py OUTDIR scene [scene...]
scenes: pip boutique restaurant showroom bench dance rooftop"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from sets import fresh, Cam, coin
from model import build_bb
from pip import Pip, busk_hat
from look import hero_rims, rich_gold
import scenes as S

out = sys.argv[1]; os.makedirs(out, exist_ok=True)


def shot(name):
    sc = fresh(); sc.frame_set(1)
    if name == "pip":
        S.build_street(sc)
        p = Pip(); p.apply(loc=(0.5, 3.0, 0.16), strum=0.6, lids=0.3, gaze=(0.0, -0.02))
        busk_hat((-0.25, 2.75, 0.16))
        bb = build_bb(); bb.apply(loc=(-2.6, 0.2, 0), rot_z=-60, hands="hips", lids=0.4, gaze=(0.05, 0))
        hero_rims(("Pip", "hat"), center=(0.3, 3.0, 0.6), warm=2500, cool=2000, name="pip")
        cam = Cam(lens=40, fstop=4); cam.key(1, (-0.2, -0.6, 0.9), (0.2, 3.0, 0.55))
    elif name == "boutique":
        d = S.build_boutique(sc)
        bb = build_bb(); bb.apply(loc=(-0.2, 0.9, 0), rot_z=-30, hands=((-0.8, -0.1, 0.8), (0.55, -0.45, 1.25)), lids=0.0, gaze=(0.06, 0.02), mouth="flat")
        c = coin(loc=(0.62, 0.4, 1.32)); rich_gold()
        cam = Cam(lens=32, fstop=5.6); cam.key(1, (0.4, -3.2, 1.4), (0.5, 1.0, 1.15))
    elif name == "restaurant":
        d = S.build_restaurant(sc)
        d["door"].rotation_euler = (0, 0, math.radians(-8))              # nearly shut
        bb = build_bb(); bb.apply(loc=(0, 2.4, 0), rot_z=180, hands="down", lids=0.36)
        hero_rims(("BB",), center=(0, 2.4, 1.2))
        cam = Cam(lens=30, fstop=5.6); cam.key(1, (1.6, -2.6, 1.3), (0, 2.6, 1.4))
    elif name == "showroom":
        d = S.build_showroom(sc)
        bb = build_bb(); bb.apply(loc=(-1.8, 0.4, 0), rot_z=-20, hands="out", lids=0.0, pupil=0.06, mouth="flat", squash=1.08)
        hero_rims(("BB",), center=(-1.8, 0.4, 1.2))
        cam = Cam(lens=28, fstop=5.6); cam.key(1, (-0.8, -4.6, 1.6), (-0.3, 1.2, 0.9))
    elif name == "bench":
        S.build_bench(sc)
        bb = build_bb(); bb.apply(loc=(-4.5, 3.35, -0.22), hands=((-0.55, -0.25, 1.15), (0.5, -0.45, 1.35)), lids=0.55, gaze=(0.05, -0.02), mouth="flat",
                                  feet=((-0.2, -0.5, 0.26), (0.2, -0.55, 0.3)))
        c = coin(loc=(-3.98, 2.86, 1.2)); rich_gold()
        hero_rims(("BB", "coin", "glyph"), center=(-4.5, 3.3, 1.2))
        cam = Cam(lens=40, fstop=4); cam.key(1, (-3.0, -1.4, 1.3), (-4.4, 3.3, 1.0))
    elif name == "dance":
        S.build_dance(sc)
        bb = build_bb(); bb.apply(loc=(-0.4, 0.4, 0), rot_z=-15, tilt=12, hands="up", lids=0.36, mouth="smirk",
                                  feet=((-0.3, 0, 0.25), (0.2, 0, 0)))
        p = Pip(); p.apply(loc=(0.9, 0.6, 0.0), rot_z=-20, strum=1.0, happy=True, bob=0.06)
        busk_hat((0.35, 0.05, 0.0))
        for k in range(6): coin(name=f"c{k}", loc=(0.35 + 0.05 * k - 0.12, 0.05, 0.25 + 0.012 * k)).rotation_euler = (math.radians(80), 0, k)
        rich_gold()
        hero_rims(("BB", "Pip"), center=(0.2, 0.5, 1.0), warm=2000, cool=600)
        cam = Cam(lens=28, fstop=5.6); cam.key(1, (0.3, -4.0, 1.3), (0.2, 1.0, 1.0))
    elif name == "rooftop":
        d = S.build_rooftop(sc)
        bb = build_bb(); bb.apply(loc=(-1.05, 0.25, 0), rot_z=20, hands=((-0.6, -0.2, 0.6), (0.45, -0.25, 0.75)), happy=True, mouth="smile")
        p = Pip(); p.apply(loc=(1.0, 0.0, 0.0), rot_z=-30, happy=True, strum=0.3)
        hat = busk_hat((0.3, -0.75, 0.0))
        hero_rims(("BB", "Pip"), center=(0, 0.2, 1.0), warm=1500, cool=900)
        cam = Cam(lens=30, fstop=4); cam.key(1, (0.2, -5.0, 1.0), (0.0, 0.6, 1.25))
    sc.render.filepath = os.path.join(out, name + ".png")
    t = time.time(); bpy.ops.render.render(write_still=True); print(f"STILL {name} {time.time() - t:.1f}s", flush=True)


for n in sys.argv[2:]:
    shot(n)
