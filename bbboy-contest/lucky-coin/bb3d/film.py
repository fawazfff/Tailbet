"""The Lucky Coin: every shot, animated. 24 fps.
Usage: python film.py OUTDIR SHOT [SHOT...]      frames go to OUTDIR/SHOT/f####.png
Env:   DRAFT=1   480x270, 6 samples (animation review)      STEP=n   render every n-th frame
       FRAMES=a,b,c   render only these frames
Timeline (s): s1 0-10 | s2 10-20 | s3a 20-24.5 | s3b 24.5-28.5 | s3c 28.5-33 | s4 33-39 | s5 39-50 | s6 50-59 | s7 59-76 | s8 76-88 | end card 88-93 (post)"""
import sys, os, math, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from sets import fresh, Cam, coin, light
from model import build_bb
from pip import Pip, busk_hat
from look import hero_rims, rich_gold
import scenes as S

SHOTS = {"s1": 240, "s2": 240, "s3a": 108, "s3b": 96, "s3c": 108, "s4": 144, "s5": 264, "s6": 216, "s7": 408, "s8": 288}
SW = 0.16          # sidewalk top


# ------------------------------------------------------------------ helpers
def blink(bb, f, base=0.36):
    bb.key(f - 2, lids=base); bb.key(f, lids=1.0); bb.key(f + 3, lids=base)


def walk(bb, f0, f1, p0, p1, rot, stride=10, lift=0.12, **pose):
    """Toy walk: root slides p0->p1, feet alternate up/forward every `stride` frames, body bobs."""
    n = max(1, round((f1 - f0) / stride))
    for k in range(n + 1):
        f = f0 + round(k * (f1 - f0) / n); t = k / n
        loc = tuple(a + (b - a) * t for a, b in zip(p0, p1))
        if k in (0, n):
            bb.key(f, loc=loc, rot_z=rot, feet="stand", squash=1.0, **pose); continue
        side = k % 2
        fl = [(-0.34, 0, 0), (0.34, 0, 0)]
        fl[side] = (fl[side][0], -0.18, lift)
        bb.key(f, loc=loc, rot_z=rot, feet=tuple(fl), squash=1.04 if side else 0.97, **pose)


def hold_coin(bb, hand=1, off=(0, -0.16, 0.05), name="coin"):
    c = coin(name=name); c.parent = bb.hands[hand]; c.location = off
    return c


def coin_keys(c, pts):
    for f, loc, rot in pts:
        c.location = loc; c.rotation_euler = rot
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)


def emit_keys(matname, pts, socket="Emission Strength"):
    n = bpy.data.materials[matname].node_tree.nodes["Principled BSDF"].inputs[socket]
    for f, v in pts: n.default_value = v; n.keyframe_insert("default_value", frame=f)


# ------------------------------------------------------------------ shots
def s1(sc):
    """Broke. BB walks into the rainy street, turns his hands out: nothing. 'Bah doo bwee?'"""
    S.build_street(sc)
    bb = build_bb()
    walk(bb, 1, 84, (-3.2, -0.3, 0), (0, -0.3, 0), 90, lids=0.4, mouth="flat")
    bb.key(96, loc=(0, -0.3, 0), rot_z=0, feet="stand", hands="hips", lids=0.4, gaze=(0, -0.04))
    blink(bb, 104, 0.4)
    bb.key(120, hands=((-0.5, -0.5, 0.75), (0.5, -0.5, 0.75)), gaze=(0, -0.07), lids=0.45, lean=8)   # looks at empty hands
    bb.key(140, hands="out", gaze=(0, -0.02), lids=0.45, lean=0, squash=1.06, tilt=-8)                # shrug "Bah doo bwee?"
    bb.key(150, squash=0.98, tilt=-10)
    bb.key(168, squash=1.0, tilt=-10)
    bb.key(196, hands="down", tilt=0, lean=10, lids=0.6, gaze=(0, -0.05))                              # droop
    blink(bb, 214, 0.6)
    bb.key(240, lean=12, lids=0.62)
    hero_rims(("BB",), center=(-0.5, -0.3, 1.2))
    cam = Cam(lens=35, fstop=5.6)
    cam.key(1, (-1.2, -6.4, 1.5), (-1.6, 0, 1.2)); cam.key(96, (0.0, -5.0, 1.4), (0, 0, 1.2)); cam.key(240, (0.0, -4.0, 1.35), (0, -0.3, 1.15))


def s2(sc):
    """The coin rolls up and taps his shoe. He picks it up: 'Rich?!' (same blocking as the approved test)."""
    S.build_street(sc)
    bb = build_bb(); c = coin(loc=(3.6, -0.62, 0.13)); R = 0.13
    def ck(f, loc, roll=None, tilt=0.0):
        c.location = loc; c.keyframe_insert("location", frame=f)
        if roll is not None: c.rotation_euler = (0, roll, math.radians(tilt)); c.keyframe_insert("rotation_euler", frame=f)
    ck(1, (3.6, -0.62, R), 0.0); ck(48, (0.62, -0.62, R), -(3.6 - 0.62) / R)
    ck(56, (0.66, -0.62, R), -(3.6 - 0.66) / R + 0.4, 8); ck(64, (0.64, -0.62, R), -(3.6 - 0.64) / R + 0.4, -4)
    ck(72, (0.64, -0.62, R), -(3.6 - 0.64) / R + 0.4, 0); ck(96, (0.64, -0.62, R), -(3.6 - 0.64) / R + 0.4, 0)
    bb.key(1, loc=(0, 0, 0), hands="hips", lids=0.6, gaze=(0, -0.04), mouth="flat", lean=10)
    bb.key(40, lids=0.6, lean=10)
    bb.key(56, gaze=(0.05, -0.05), lids=0.3, lean=4)
    bb.key(70, lean=10, gaze=(0.06, -0.07))
    pick = (0.62, -0.66, 0.24)
    bb.key(96, lean=22, crouch=0.32, hands=((-0.82, -0.06, 0.6), pick), gaze=(0.06, -0.08))
    bb.key(104, lean=22, crouch=0.32, hands=((-0.82, -0.06, 0.6), pick))
    show = (0.72, -0.85, 1.2)
    bb.key(128, lean=0, crouch=0.0, squash=1.0, hands=((-0.82, -0.06, 0.82), show), gaze=(0.06, -0.03), lids=0.3)
    bb.key(140, lids=0.3, gaze=(0.06, -0.03))
    bb.key(143, lids=0.0, pupil=0.06, mouth="flat", squash=1.1, gaze=(0.05, -0.02))
    bb.key(150, squash=0.97); bb.key(156, squash=1.0)
    bb.key(196, lids=0.0, pupil=0.06)
    bb.key(206, lids=0.22, pupil=0.088, mouth="smirk", gaze=(0.06, -0.03))
    bb.key(226, gaze=(-0.02, 0.0), lids=0.3); bb.key(240, gaze=(-0.02, 0.0))
    for f in range(100, 241, 2):
        sc.frame_set(f); p = bb.hands[1].matrix_world.translation + Vector((0, -0.16, 0.05))
        ck(f, tuple(p), -(3.6 - 0.64) / R + 0.4 if f < 120 else 0.0, 0)
    rich_gold()
    emit_keys("coin_gold", [(1, 0), (138, 0), (143, 0.45), (160, 0.08), (240, 0.06)])
    hero_rims(("BB", "coin", "glyph"))
    cam = Cam(lens=35, fstop=5.6)
    cam.key(1, (1.5, -2.3, 0.28), (0.9, -0.6, 0.16), lens=30); cam.key(48, (1.0, -2.2, 0.32), (0.5, -0.6, 0.2))
    cam.key(90, (0.7, -4.6, 1.25), (0.25, 0, 0.95), lens=35); cam.key(140, (0.55, -3.6, 1.45), (0.3, -0.4, 1.3), lens=40)
    cam.key(240, (0.4, -3.0, 1.45), (0.26, -0.4, 1.3))


def s3a(sc):
    """Boutique: proud coin, sees $9,999, backs out slowly."""
    S.build_boutique(sc)
    bb = build_bb(); hold_coin(bb); rich_gold()
    up = ((-0.8, -0.1, 0.8), (0.55, -0.45, 1.6))
    bb.key(1, loc=(-0.6, 0.9, 0), rot_z=-10, hands=up, lids=0.25, mouth="smirk", gaze=(-0.02, 0.02))
    bb.key(24, squash=1.04); bb.key(30, squash=1.0)
    bb.key(40, rot_z=-30, gaze=(0.06, 0.0), lids=0.3)
    bb.key(52, rot_z=-30, gaze=(0.06, -0.01))
    bb.key(55, lids=0.0, pupil=0.05, mouth="flat", squash=1.1, hands=((-0.8, -0.1, 0.8), (0.55, -0.45, 1.25)))
    bb.key(62, squash=1.0)
    walk(bb, 70, 108, (-0.6, 0.9, 0), (-2.2, 1.4, 0), -30, stride=12, lift=0.06,
         lids=0.0, pupil=0.05, mouth="flat", hands=((-0.8, -0.1, 0.8), (0.55, -0.45, 1.25)))
    cam = Cam(lens=32, fstop=5.6); cam.key(1, (0.2, -3.4, 1.4), (0.3, 1.0, 1.15)); cam.key(108, (0.0, -3.1, 1.4), (0.0, 1.0, 1.15))


def s3b(sc):
    """Fancy restaurant: he steps up, the door shuts in his face."""
    d = S.build_restaurant(sc); door = d["door"]
    for f, a in [(1, -75), (30, -75), (40, 2), (43, -4), (46, 0)]:
        door.rotation_euler = (0, 0, math.radians(a)); door.keyframe_insert("rotation_euler", frame=f)
    bb = build_bb()
    walk(bb, 1, 30, (0.2, 0.9, 0), (0, 2.3, 0), 180, stride=10, lids=0.25, mouth="smirk")
    bb.key(40, loc=(0, 2.3, 0), rot_z=180, feet="stand", lids=0.25)
    bb.key(43, squash=0.85, lean=-12)                     # door slam recoil
    bb.key(50, squash=1.05, lean=-4); bb.key(56, squash=1.0, lean=0)
    bb.key(66, rot_z=180)
    bb.key(80, rot_z=20, lids=0.55, mouth="flat", gaze=(0, 0))     # turns to camera, deadpan
    blink(bb, 90, 0.55); bb.key(96, lids=0.55)
    hero_rims(("BB",), center=(0, 2.3, 1.2))
    cam = Cam(lens=30, fstop=5.6); cam.key(1, (1.6, -2.6, 1.3), (0, 2.6, 1.4)); cam.key(96, (1.2, -2.0, 1.3), (0, 2.4, 1.3))


def s3c(sc):
    """Car showroom: he pats the supercar, the alarm goes off, he hops away."""
    d = S.build_showroom(sc)
    bb = build_bb()
    walk(bb, 1, 30, (-2.4, 0.2, 0), (-1.25, 0.6, 0), 70, stride=10, lids=0.2, mouth="smirk")
    touch = ((-0.82, -0.06, 0.82), (0.75, -0.55, 0.75))
    bb.key(40, loc=(-1.25, 0.6, 0), rot_z=60, feet="stand", hands=touch, lids=0.2, mouth="smile")
    bb.key(48, hands=touch)
    bb.key(52, loc=(-1.55, 0.4, 0.35), squash=1.25, hands="up", lids=0.0, pupil=0.05, mouth="flat", rot_z=40)   # ALARM!
    bb.key(58, loc=(-1.75, 0.3, 0.0), squash=0.85)
    bb.key(64, squash=1.0)
    walk(bb, 76, 108, (-1.75, 0.3, 0), (-3.2, -0.2, 0), -70, stride=8, lift=0.1, lids=0.0, pupil=0.05, mouth="flat", hands="hold")
    # alarm: lights flash
    fl = [(1, 10), (49, 10)] + [(f, 40 if (f // 6) % 2 else 2) for f in range(50, 109, 3)]
    emit_keys("hl", fl); emit_keys("tl", [(f, 30 if (f // 6) % 2 else 1) for f in range(50, 109, 3)])
    hero_rims(("BB",), center=(-1.5, 0.4, 1.2))
    cam = Cam(lens=28, fstop=5.6); cam.key(1, (-0.8, -4.8, 1.6), (-0.4, 1.2, 0.9)); cam.key(108, (-1.1, -5.2, 1.6), (-0.8, 1.0, 0.9))


def s4(sc):
    """Bench in the rain: flips the coin, sighs."""
    S.build_bench(sc)
    bb = build_bb(); rich_gold()
    seat = dict(loc=(-4.5, 3.35, -0.22), feet=((-0.2, -0.5, 0.26), (0.2, -0.55, 0.3)))
    hand_lo = ((-0.55, -0.25, 1.15), (0.5, -0.45, 1.35)); hand_hi = ((-0.55, -0.25, 1.15), (0.5, -0.45, 1.45))
    bb.key(1, hands=hand_lo, lids=0.55, gaze=(0.05, -0.02), mouth="flat", **seat)
    c = coin(); base = Vector((-3.98, 2.86, 1.2))
    pts = []
    for k, f0 in enumerate((14, 50, 100)):
        bb.key(f0, hands=hand_lo); bb.key(f0 + 3, hands=hand_hi, gaze=(0.05, 0.03)); bb.key(f0 + 8, hands=hand_lo, gaze=(0.05, 0.05))
        bb.key(f0 + 22, hands=hand_lo, gaze=(0.05, -0.02))
        pts += [(f0, tuple(base), (math.radians(90), 0, 0)), (f0 + 11, tuple(base + Vector((0, 0, 0.55))), (math.radians(90 + 540), 0, 0)),
                (f0 + 22, tuple(base), (math.radians(90 + 1080), 0, 0))]
    pts.append((144, tuple(base), (math.radians(90 + 1080), 0, 0)))
    coin_keys(c, sorted(pts))
    bb.key(80, lids=0.55); bb.key(88, lids=0.7, lean=8, squash=0.96)            # sigh "Aww..."
    bb.key(98, lids=0.6, lean=4, squash=1.0)
    blink(bb, 132, 0.6); bb.key(144, lids=0.6)
    hero_rims(("BB", "coin", "glyph"), center=(-4.5, 3.3, 1.2))
    cam = Cam(lens=40, fstop=4); cam.key(1, (-3.0, -1.4, 1.3), (-4.4, 3.3, 1.0)); cam.key(144, (-3.4, -0.6, 1.25), (-4.4, 3.3, 1.05))


def pip_busk(p, f0, f1, period=8, happy=False, bob=0.03):
    for f in range(f0, f1 + 1, period // 2):
        up = (f // (period // 2)) % 2
        p.key(f, strum=1.0 if up else 0.2, bob=bob if up else 0.0, happy=happy)


def street_with_bench_pip(sc):
    S.build_bench(sc)
    p = Pip(); hat = busk_hat((-0.25, 2.75, SW))
    return p, hat


def s5(sc):
    """Pip busks to nobody; people walk past. Camera drifts left to BB watching from the bench."""
    p, hat = street_with_bench_pip(sc)
    p.key(1, loc=(0.5, 3.0, SW), lids=0.3, gaze=(0, -0.02))
    pip_busk(p, 1, 264)
    for k, (f, gz) in enumerate([(60, (0.04, 0)), (90, (0.0, -0.02)), (150, (-0.04, 0)), (180, (0.0, -0.02))]):
        p.key(f, gaze=gz)
    # passers-by crossing in the foreground, ignoring him
    fans = S.crowd(n=3, seed=7, center=(0, 0), r=(1, 1))
    for i, fan in enumerate(fans):
        y = 1.6 + i * 0.4; x0, x1 = (-5, 5) if i % 2 == 0 else (5, -5)
        fan.location = (x0, y, 0); fan.keyframe_insert("location", frame=20 + i * 45)
        fan.location = (x1, y, 0); fan.keyframe_insert("location", frame=20 + i * 45 + 80)
    bb = build_bb()
    seat = dict(loc=(-4.5, 3.35, -0.22), feet=((-0.2, -0.5, 0.26), (0.2, -0.55, 0.3)), hands=((-0.55, -0.25, 1.15), (0.5, -0.45, 1.35)))
    bb.key(1, rot_z=0, lids=0.6, gaze=(0, -0.03), mouth="flat", **seat)
    bb.key(170, rot_z=0, lids=0.6, gaze=(0, -0.03))
    bb.key(190, rot_z=-25, lids=0.3, gaze=(0.06, 0))          # looks over at Pip
    blink(bb, 230, 0.3); bb.key(264, rot_z=-25, lids=0.3, gaze=(0.06, 0))
    c = coin(); c.parent = bb.hands[1]; c.location = (0, -0.16, 0.05); rich_gold()
    hero_rims(("Pip", "hat"), center=(0.3, 3.0, 0.6), warm=2500, cool=2000, name="pip")
    hero_rims(("BB",), center=(-4.5, 3.3, 1.2))
    cam = Cam(lens=40, fstop=4)
    cam.key(1, (-0.2, -0.6, 0.9), (0.2, 3.0, 0.55)); cam.key(150, (-0.6, -1.0, 1.0), (0.1, 3.0, 0.6))
    cam.key(200, (-2.6, -1.6, 1.3), (-3.9, 3.2, 1.0)); cam.key(264, (-2.9, -1.2, 1.3), (-4.1, 3.2, 1.0))


def s6(sc):
    """He looks at the coin, at the empty hat... walks over and drops it in. Pip lights up: 'Thank you!'"""
    p, hat = street_with_bench_pip(sc)
    p.key(1, loc=(0.5, 3.0, SW), lids=0.3, gaze=(0, -0.02)); pip_busk(p, 1, 150)
    p.key(158, strum=0.5, bob=0.0, gaze=(-0.05, -0.02), lids=0.25)
    p.key(176, gaze=(-0.05, -0.04), lids=0.0)                 # sees the coin
    p.key(188, happy=True, bob=0.08); p.key(196, bob=0.0, happy=True); p.key(204, bob=0.06, happy=True); p.key(216, bob=0.0, happy=True)
    bb = build_bb()
    seat = dict(loc=(-4.5, 3.35, -0.22), feet=((-0.2, -0.5, 0.26), (0.2, -0.55, 0.3)))
    hold = ((-0.55, -0.25, 1.15), (0.3, -0.6, 1.35))
    bb.key(1, rot_z=-10, hands=hold, lids=0.45, gaze=(0.02, -0.06), mouth="flat", **seat)     # looks at the coin
    bb.key(30, rot_z=-10, gaze=(0.02, -0.06))
    bb.key(44, rot_z=-30, gaze=(0.06, -0.02), lids=0.3)                                         # ...at the hat
    bb.key(62, rot_z=-30, gaze=(0.06, -0.02))
    bb.key(72, loc=(-4.5, 3.0, SW), feet="stand", rot_z=-60, hands=((-0.66, -0.05, 0.55), (0.45, -0.5, 1.0)), lids=0.3, mouth="smirk")
    walk(bb, 74, 140, (-4.5, 3.0, SW), (-0.75, 2.6, SW), 90, stride=10, lids=0.3, mouth="smirk", hands=((-0.66, -0.05, 0.55), (0.45, -0.5, 1.0)))
    drop = ((-0.66, -0.05, 0.6), (0.48, -0.45, 0.65))
    bb.key(150, loc=(-0.75, 2.6, SW), rot_z=60, feet="stand", hands=((-0.66, -0.05, 0.55), (0.45, -0.5, 1.0)))
    bb.key(162, lean=18, crouch=0.15, hands=drop, gaze=(0.04, -0.07))
    bb.key(176, lean=0, crouch=0.0, hands="hips", gaze=(0.06, 0.0), lids=0.3)
    bb.key(190, happy=True, mouth="smile"); bb.key(216, happy=True)
    c = coin(); rich_gold()
    for f in range(1, 166, 2):
        sc.frame_set(f); pos = bb.hands[1].matrix_world.translation + Vector((0, -0.16, 0.05))
        c.location = pos; c.keyframe_insert("location", frame=f)
    hp = Vector((-0.25, 2.75, SW + 0.12))
    c.location = hp + Vector((0, 0, 0.25)); c.keyframe_insert("location", frame=168)
    c.location = hp; c.keyframe_insert("location", frame=172)
    emit_keys("coin_gold", [(1, 0.05), (170, 0.05), (172, 0.6), (184, 0.05)])
    hero_rims(("Pip", "hat"), center=(0.3, 3.0, 0.6), warm=2500, cool=2000, name="pip")
    hero_rims(("BB", "coin", "glyph"), center=(-2.0, 3.0, 1.2))
    cam = Cam(lens=35, fstop=4.5)
    cam.key(1, (-3.4, -0.6, 1.3), (-4.3, 3.2, 1.1)); cam.key(60, (-3.0, -0.8, 1.3), (-3.8, 3.1, 1.1))
    cam.key(140, (-0.6, -1.6, 1.2), (-0.6, 2.8, 0.8)); cam.key(216, (-0.2, -1.2, 1.0), (-0.2, 2.8, 0.7))


def s7(sc):
    """The dance. Stiff, deadpan, on the beat. The crowd gathers, coins rain into the hat, the sun is out."""
    d = S.build_dance(sc)
    bb = build_bb(); p = Pip(); hat = busk_hat((0.35, 0.05, 0.0)); rich_gold()
    p.key(1, loc=(0.95, 0.6, 0.0), rot_z=-20, happy=True)
    pip_busk(p, 1, 408, period=12, happy=True, bob=0.07)
    beat = 12                                                          # 120 bpm at 24 fps
    poses = [dict(hands="up", tilt=12, feet=((-0.3, 0, 0.25), (0.34, 0, 0))),
             dict(hands="out", tilt=-12, feet=((-0.34, 0, 0), (0.3, 0, 0.25))),
             dict(hands=((-0.95, -0.1, 1.05), (0.62, -0.05, 2.05)), tilt=8, feet="stand"),
             dict(hands=((-0.62, -0.05, 2.05), (0.95, -0.1, 1.05)), tilt=-8, feet="stand")]
    bb.key(1, loc=(-0.4, 0.4, 0), rot_z=-15, lids=0.36, mouth="smirk", hands="hips", feet="stand")
    for k, f in enumerate(range(13, 400, beat)):
        ps = dict(poses[k % 4]); turn = -15 + (25 if (k // 8) % 2 else 0)
        bb.key(f, rot_z=turn, squash=0.94, **ps); bb.key(f + 4, squash=1.04, rot_z=turn)
    bb.key(408, squash=1.0)
    for f in (80, 200, 320): blink(bb, f)
    # crowd gathers then bobs
    for i, fan in enumerate(d["crowd"]):
        end = fan.location.copy(); start = end + Vector((0, 4 + i * 0.3, 0))
        fan.location = start; fan.keyframe_insert("location", frame=1)
        fan.location = end; fan.keyframe_insert("location", frame=60 + i * 8)
        for f in range(70 + i * 8, 408, 12):
            fan.location = end + Vector((0, 0, 0.05 if (f // 12) % 2 else 0)); fan.keyframe_insert("location", frame=f)
    # coins tossed from the crowd into the hat
    rnd = random.Random(3); hatp = Vector((0.35, 0.05, 0.22))
    for k in range(14):
        f0 = 110 + k * 18; src = Vector((rnd.uniform(-2.5, 2.5), rnd.uniform(1.8, 3.2), 1.4))
        c = coin(name=f"tip{k}"); mid = (src + hatp) / 2 + Vector((0, 0, 1.0))
        coin_keys(c, [(1, tuple(src + Vector((0, 0, -5))), (0, 0, 0)), (f0 - 1, tuple(src + Vector((0, 0, -5))), (0, 0, 0)),
                      (f0, tuple(src), (0, 0, 0)), (f0 + 8, tuple(mid), (3, 1, 0)), (f0 + 16, tuple(hatp + Vector((rnd.uniform(-0.05, 0.05), 0, 0.01 * k))), (math.radians(85), 0, rnd.uniform(0, 6)))])
    hero_rims(("BB", "Pip"), center=(0.2, 0.5, 1.0), warm=2000, cool=600)
    cam = Cam(lens=28, fstop=5.6)
    cam.key(1, (0.3, -4.0, 1.3), (0.2, 1.0, 1.0)); cam.key(140, (-1.6, -3.6, 1.1), (0.0, 0.6, 1.0))
    cam.key(280, (1.8, -3.4, 1.5), (0.2, 0.6, 1.0)); cam.key(408, (0.4, -2.8, 1.2), (0.2, 0.4, 1.0))


def s8(sc):
    """Rooftop at sunset: two bowls of noodles, one new friend. Camera rises into the sky for the end card."""
    d = S.build_rooftop(sc)
    bb = build_bb(); p = Pip(); hat = busk_hat((0.3, -0.75, 0.0))
    for k in range(10): coin(name=f"h{k}", loc=(0.3 + 0.05 * (k % 3) - 0.05, -0.75, 0.2 + 0.012 * k)).rotation_euler = (math.radians(85), 0, k)
    rich_gold()
    home = dict(loc=(-1.15, 0.25, 0), rot_z=20)
    rest = ((-0.6, -0.2, 0.6), (0.45, -0.25, 0.75)); bowl = ((-0.6, -0.2, 0.6), (0.75, -0.1, 0.55)); mouth = ((-0.6, -0.2, 0.6), (0.2, -0.5, 1.15))
    bb.key(1, hands=rest, lids=0.2, mouth="smile", gaze=(0.06, -0.04), **home)
    bb.key(18, squash=1.08, hands="up", lids=0.0)                     # "Noodles!"
    bb.key(30, squash=1.0, hands=rest)
    for f0 in (60, 110, 160):
        bb.key(f0, hands=bowl, happy=False, lids=0.2, gaze=(0.06, -0.06)); bb.key(f0 + 14, hands=mouth, happy=True)
        bb.key(f0 + 24, squash=1.03); bb.key(f0 + 34, hands=rest, squash=1.0, happy=True)
    bb.key(220, happy=True, lean=-6); bb.key(288, happy=True, lean=-6)
    p.key(1, loc=(1.0, 0.0, 0.0), rot_z=-30, happy=True, strum=0.3)
    for f in range(1, 289, 16): p.key(f, bob=0.05 if (f // 16) % 2 else 0.0, happy=True)
    hero_rims(("BB", "Pip"), center=(0, 0.2, 1.0), warm=1500, cool=900)
    cam = Cam(lens=30, fstop=4)
    cam.key(1, (0.2, -5.0, 1.0), (0.0, 0.6, 1.25)); cam.key(200, (0.0, -4.2, 1.1), (0.0, 0.6, 1.2))
    cam.key(288, (0.0, -4.6, 2.6), (2.0, 60, 12))


# ------------------------------------------------------------------ render
def render(name, out):
    sc = fresh(); n = SHOTS[name]; sc.frame_start, sc.frame_end = 1, n
    globals()[name](sc)
    if os.environ.get("DRAFT"):
        sc.render.resolution_x, sc.render.resolution_y = 480, 270; sc.cycles.samples = 6
    d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
    step = int(os.environ.get("STEP", "1"))
    frames = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else range(1, n + 1, step)
    for f in frames:
        p = os.path.join(d, f"f{f:04d}.png")
        if os.path.exists(p) and not os.environ.get("FORCE"): continue      # resumable
        t = time.time(); sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print(f"FRAME {name} {f}/{n} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    out = sys.argv[1]
    for nm in sys.argv[2:]: render(nm, out)
