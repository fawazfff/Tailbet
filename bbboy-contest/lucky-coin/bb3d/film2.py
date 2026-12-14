"""The Lucky Coin v2: one day in BB Boy's life, about 2 minutes. 24 fps.
Usage: python film2.py OUTDIR SHOT [SHOT...]   (same env flags as film.py: DRAFT, STEP, FRAMES, FORCE)
Timeline (s): s1 home 0-12 | s2 coin 12-22 | s3a sneakers 22-34 | s3b restaurant 34-45 | s3c showroom 45-55 |
              s4 bench 55-62 | s5 Pip 62-73 | s6 the gift 73-82 | s7 dance 82-99 | s8 rooftop 99-114 | end card 114-119"""
import sys, os, math, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from sets import fresh, Cam, coin, light
from model import build_bb
from pip import busk_hat
from look import hero_rims, rich_gold
import scenes as S
import sets2 as S2
import film as F
from film import blink, walk, coin_keys, emit_keys, SW

SHOTS = {"s1": 288, "s2": 240, "s3a": 288, "s3b": 264, "s3c": 240, "s4": 168, "s5": 264, "s6": 216, "s7": 408, "s8": 360}
START = {}
_t = 0.0
for _k, _n in SHOTS.items(): START[_k] = _t; _t += _n / 24


def follow(sc, obj, target, f0, f1, off=(0, -0.16, 0.05), step=2):
    """Bake obj's world location to follow an empty (e.g. a hand) between f0 and f1."""
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        sc.frame_set(f); p = target.matrix_world @ Vector(off)
        obj.location = p; obj.keyframe_insert("location", frame=f)


def show(obj, f_on, f_off=None):
    """Pop an object in/out with constant scale keys."""
    prefs = bpy.context.preferences.edit; prev = prefs.keyframe_new_interpolation_type; prefs.keyframe_new_interpolation_type = "CONSTANT"
    s0 = tuple(obj.scale)
    obj.scale = (0, 0, 0); obj.keyframe_insert("scale", frame=1)
    obj.scale = s0; obj.keyframe_insert("scale", frame=f_on)
    if f_off: obj.scale = (0, 0, 0); obj.keyframe_insert("scale", frame=f_off)
    prefs.keyframe_new_interpolation_type = prev


def strum(p, f0, f1, period=8, happy=False, bob=0.03, **kw):
    for f in range(f0, f1 + 1, period // 2):
        up = (f // (period // 2)) % 2
        p.key(f, strum=1.0 if up else 0.0, bob=bob if up else 0.0, happy=happy, **kw)


# ------------------------------------------------------------------ s1 home, morning
def s1(sc):
    d = S2.build_home(sc); door = d["door"]
    bb = build_bb()
    home = dict(loc=(0.55, 0.95, 0), rot_z=-15)
    bb.key(1, hands="up", lids=0.7, mouth="flat", squash=1.06, **home)                          # big stretch, sleepy
    bb.key(20, hands="up", lids=0.8, squash=1.08)
    bb.key(34, hands=((-0.35, -0.5, 0.8), (0.35, -0.5, 0.75)), lids=0.55, squash=0.96, lean=6)  # hands on belly
    bb.key(44, squash=1.0, lean=0)
    bb.key(52, rot_z=125, hands="hips", lids=0.4)                                                # turns to the fridge
    for f, a in [(1, 0), (56, 0), (66, -105), (104, -105), (112, 0)]:
        door.rotation_euler = (0, 0, math.radians(a)); door.keyframe_insert("rotation_euler", frame=f)
    emit_keys("fridge_glow", [(1, 0), (57, 0), (62, 4), (106, 4), (111, 0)])
    bb.key(70, lean=14, lids=0.3, gaze=(0, -0.02)); bb.key(96, lean=14, lids=0.3, gaze=(0.04, -0.03))   # peers in: empty
    bb.key(114, rot_z=-15, lean=0, lids=0.55, mouth="flat", hands="hips")                          # back to camera, deadpan
    wl, half = S2.wallet()
    wl.parent = bb.hands[1]; wl.location = (0, -0.2, 0.08); wl.rotation_euler = (math.radians(90), 0, 0); wl.scale = (1.7, 1.7, 1.7)
    show(wl, 120, 230)
    bb.key(126, hands=((-0.82, -0.06, 0.82), (0.3, -0.6, 1.25)), gaze=(0.03, -0.05), lids=0.3)
    for f, a in [(1, 0), (132, 0), (140, -150)]:
        half.rotation_euler = (0, 0, math.radians(a)); half.keyframe_insert("rotation_euler", frame=f)
    mo, wings = S2.moth()
    for f in range(1, 230, 3):
        t = max(0, f - 140) / 24
        p = Vector((0.0, -0.75, 1.55)) + Vector((0.25 * math.sin(t * 5), -0.2 * t, 0.45 * t)) if f > 140 else Vector((0.0, -0.75, -3))
        sc.frame_set(f); base = bb.hands[1].matrix_world.translation
        mo.location = (base + Vector((0.05, -0.15, 0.05)) + Vector((0.25 * math.sin(t * 5), -0.25 * t, 0.5 * t))) if f > 140 else (0, 0, -3)
        mo.keyframe_insert("location", frame=f)
        for k, w in enumerate(wings):
            w.rotation_euler = (0, math.radians((60 if (f // 3) % 2 else -20) * (1 if k else -1)), 0); w.keyframe_insert("rotation_euler", frame=f)
    bb.key(150, gaze=(0.02, 0.03), lids=0.0, pupil=0.06)                                         # eyes follow the moth
    bb.key(176, gaze=(0.0, 0.06), lids=0.2, pupil=0.088)
    bb.key(192, hands=((-0.35, -0.5, 0.8), (0.3, -0.6, 1.0)), lids=0.6, gaze=(0, -0.04), squash=0.95, lean=6)   # "So hungry..."
    bb.key(204, squash=1.0)
    bb.key(232, hands="down", lids=0.6, lean=8)
    walk(bb, 240, 288, (0.55, 0.95, 0), (2.4, 0.2, 0), 75, lids=0.6, mouth="flat", hands="down")
    hero_rims(("BB",), center=(0.55, 0.95, 1.2), warm=2000, cool=1500)
    cam = Cam(lens=32, fstop=4.5)
    cam.key(1, (1.6, -3.4, 1.45), (0.4, 1.0, 1.25)); cam.key(56, (2.2, -2.8, 1.5), (0.0, 1.4, 1.15))
    cam.key(110, (1.6, -2.8, 1.45), (0.5, 0.9, 1.3)); cam.key(200, (1.3, -2.4, 1.5), (0.5, 0.9, 1.35)); cam.key(288, (1.8, -3.2, 1.4), (1.6, 0.6, 1.1))


def s2(sc): F.s2(sc)
def s4(sc): F.s4(sc)


# ------------------------------------------------------------------ s3a sneaker shop
def s3a(sc):
    d = S2.build_shoe_shop(sc); hero = d["hero"]
    bb = build_bb(); c = coin(name="coin"); c.parent = bb.hands[0]; c.location = (0, -0.16, 0.05); rich_gold()
    walk(bb, 1, 60, (-4.0, 0.3, 0), (-0.6, 0.8, 0), 75, lids=0.25, mouth="smirk")
    bb.key(70, rot_z=10, feet="stand", gaze=(-0.05, 0.03), lids=0.15, mouth="smile")             # wow, look at all these
    bb.key(90, rot_z=-10, gaze=(0.05, 0.03))
    bb.key(104, rot_z=-40, gaze=(0.06, -0.02))
    walk(bb, 106, 132, (-0.6, 0.8, 0), (0.05, 1.15, 0), 30, stride=8, lids=0.15, mouth="smile")
    grab = ((-0.7, -0.1, 0.85), (0.62, -0.5, 1.0))
    bb.key(140, rot_z=40, feet="stand", hands=grab, lean=12, gaze=(0.05, -0.05))
    lift = ((-0.7, -0.1, 0.85), (0.55, -0.6, 1.45))
    bb.key(156, hands=lift, lean=0, gaze=(0.06, 0.0), lids=0.1, happy=False, mouth="smile")
    bb.key(172, hands=lift, happy=True); bb.key(190, hands=lift, happy=True, squash=1.04); bb.key(196, squash=1.0)
    bb.key(198, happy=False, lids=0.25, mouth="smile", gaze=(0.06, -0.08))                       # ...sees the tag
    bb.key(206, lids=0.0, pupil=0.05, mouth="flat", squash=1.12, hands=lift)                     # $9,999!!
    bb.key(212, squash=1.0)
    coin_look = ((-0.35, -0.6, 1.2), (0.55, -0.6, 1.45))
    bb.key(222, hands=coin_look, gaze=(-0.04, -0.03), lids=0.0, pupil=0.05)                     # looks at his one coin: "Oh no!"
    bb.key(236, hands=grab, lean=12, gaze=(0.05, -0.05), lids=0.35)
    bb.key(246, hands="down", lean=0, lids=0.5, mouth="flat")
    walk(bb, 250, 288, (0.05, 1.15, 0), (-3.0, 0.4, 0), -100, stride=10, lids=0.5, mouth="flat", hands="down")
    # the sneaker rides in his hand between 140 and 236
    base = hero.location.copy(); hero.keyframe_insert("location", frame=139); hero.keyframe_insert("rotation_euler", frame=139)
    follow(sc, hero, bb.hands[1], 140, 236, off=(0, -0.12, -0.02))
    hero.location = base; hero.keyframe_insert("location", frame=240)
    hero_rims(("BB",), center=(0, 1.0, 1.2), warm=1500, cool=1200)
    cam = Cam(lens=30, fstop=5.6)
    cam.key(1, (-1.0, -4.2, 1.6), (-2.2, 1.6, 1.4)); cam.key(70, (-0.6, -3.8, 1.6), (-0.6, 2.4, 1.6))
    cam.key(130, (0.6, -2.8, 1.5), (0.3, 1.2, 1.25), lens=34); cam.key(200, (0.5, -2.2, 1.55), (0.35, 1.1, 1.4), lens=38)
    cam.key(288, (-0.6, -3.6, 1.5), (-1.6, 0.8, 1.2), lens=30)


# ------------------------------------------------------------------ s3b restaurant
def s3b(sc):
    d = S2.build_restaurant_in(sc); menu = d["menu"]
    bb = build_bb(); c = coin(name="coin"); c.parent = bb.hands[0]; c.location = (0, -0.16, 0.05); rich_gold()
    walk(bb, 1, 50, (-2.5, -0.3, 0), (0.5, 0.25, 0), 80, lids=0.2, mouth="smile")
    bb.key(58, rot_z=180, feet="stand", hands="hips", gaze=(0, -0.05))                           # at the table, back to camera
    bb.key(66, rot_z=180, lean=12, hands=((-0.5, -0.5, 0.8), (0.4, -0.6, 0.8)))                   # picks up the menu
    bb.key(80, rot_z=0, lean=0, hands=((-0.3, -0.6, 1.5), (0.3, -0.6, 1.5)), lids=0.2, mouth="smile")   # turns, menu up over his face
    bb.key(140, hands=((-0.3, -0.6, 1.5), (0.3, -0.6, 1.5)))
    bb.key(152, hands=((-0.3, -0.6, 1.0), (0.3, -0.6, 1.0)), lids=0.0, pupil=0.05, mouth="flat", squash=1.1)   # lowers it: TOO MUCH
    bb.key(160, squash=1.0)
    bb.key(176, hands=((-0.35, -0.6, 1.2), (0.3, -0.6, 0.9)), gaze=(-0.04, -0.03))                # looks at the coin
    bb.key(192, rot_z=180, lean=12, hands=((-0.5, -0.5, 0.8), (0.4, -0.6, 0.8)), lids=0.45)        # puts the menu back
    bb.key(204, lean=0, hands="down")
    walk(bb, 208, 264, (0.5, 0.25, 0), (-2.6, -0.4, 0), -100, lids=0.5, mouth="flat", hands="down")
    # menu: on the table, then held in front of his face (camera reads the prices), then back
    menu.keyframe_insert("location", frame=65); menu.keyframe_insert("rotation_euler", frame=65)
    for f in range(66, 193, 2):
        sc.frame_set(f); h0, h1 = bb.hands[0].matrix_world.translation, bb.hands[1].matrix_world.translation
        mid = (h0 + h1) / 2
        menu.location = mid + Vector((0, -0.08, -0.28)); menu.rotation_euler = (0, 0, 0) if f >= 78 else (math.radians(-88 + (f - 66) * 7.3), 0, 0)
        menu.keyframe_insert("location", frame=f); menu.keyframe_insert("rotation_euler", frame=f)
    menu.location = (0.5, 0.95, 0.78); menu.rotation_euler = (math.radians(-88), 0, 0)
    menu.keyframe_insert("location", frame=198); menu.keyframe_insert("rotation_euler", frame=198)
    hero_rims(("BB",), center=(0.5, 0.3, 1.2), warm=1800, cool=900)
    cam = Cam(lens=32, fstop=4)
    cam.key(1, (-1.0, -3.6, 1.5), (-0.6, 1.0, 1.2)); cam.key(60, (0.5, -2.8, 1.4), (0.5, 0.6, 1.3))
    cam.key(90, (0.5, -2.2, 1.45), (0.5, 0.2, 1.4), lens=38); cam.key(170, (0.5, -2.1, 1.45), (0.5, 0.2, 1.35), lens=38)
    cam.key(264, (-0.4, -3.4, 1.4), (-1.2, 0.4, 1.1), lens=30)


# ------------------------------------------------------------------ s3c showroom
def s3c(sc):
    d = S2.build_showroom2(sc)
    bb = build_bb(); c = coin(name="coin"); c.parent = bb.hands[0]; c.location = (0, -0.16, 0.05); rich_gold()
    walk(bb, 1, 44, (-3.2, -0.4, 0), (-1.2, 0.0, 0), 75, lids=0.15, mouth="smile")
    bb.key(54, rot_z=60, feet="stand", hands=((-0.3, -0.5, 1.0), (0.3, -0.5, 1.0)), happy=True)      # dreamy, hands together
    bb.key(84, rot_z=60, happy=True, squash=1.04); bb.key(92, squash=1.0, happy=True)
    bb.key(100, happy=False, lids=0.2, mouth="smile", rot_z=-10, gaze=(-0.04, 0.0), hands="hips")    # notices the price stand
    bb.key(116, gaze=(-0.05, 0.02), lids=0.25)
    bb.key(124, loc=(-1.3, 0.1, 0.35), squash=1.25, hands="up", lids=0.0, pupil=0.05, mouth="flat")  # $450,000 -> jumps
    bb.key(130, loc=(-1.4, 0.15, 0.0), squash=0.86); bb.key(136, squash=1.0)
    bb.key(150, hands=((-0.35, -0.6, 1.2), (0.82, -0.06, 0.82)), gaze=(-0.04, -0.03), lids=0.0, pupil=0.05)   # "Oh no, no, no!"
    bb.key(164, hands="hold", lids=0.1, gaze=(0.04, 0.0), pupil=0.06)
    walk(bb, 170, 240, (-1.4, 0.15, 0), (-3.4, -0.8, 0), 20, stride=8, lift=0.08, lids=0.05, pupil=0.06, mouth="flat", hands="hold")  # backs away facing the car
    hero_rims(("BB",), center=(-1.3, 0.0, 1.2))
    cam = Cam(lens=28, fstop=5.6)
    cam.key(1, (-1.2, -5.0, 1.5), (-0.2, 1.4, 0.8)); cam.key(96, (-0.6, -4.4, 1.5), (-0.4, 1.0, 0.9))
    cam.key(118, (0.6, -3.8, 1.6), (-0.9, 0.4, 1.35), lens=27); cam.key(160, (0.4, -3.8, 1.6), (-1.2, 0.3, 1.3), lens=27)
    cam.key(240, (-1.4, -5.0, 1.5), (-1.6, 0.8, 0.9), lens=28)


# ------------------------------------------------------------------ s5, s6: Pip the guitarist
CASE = (-0.35, 2.7, SW)


def pip_set(sc):
    S.build_bench(sc)
    p = S2.Guitarist(); case, drop = S2.guitar_case(CASE, rot=0)
    return p, drop


def s5(sc):
    p, drop = pip_set(sc)
    p.key(1, loc=(0.55, 3.05, SW), lids=0.3, gaze=(0, -0.02))
    strum(p, 1, 264)
    for f, gz in [(60, (0.04, 0)), (90, (0.0, -0.02)), (130, (-0.04, 0)), (170, (0.0, -0.03))]: p.key(f, gaze=gz)
    fans = S2.crowd2(n=3, seed=7, center=(0, 0), r=(1, 1))
    for i, fan in enumerate(fans):                       # passers-by ignore him, and are gone before the pan
        y = 1.3 + i * 0.45; x0, x1 = (-6, 6) if i % 2 == 0 else (6, -6)
        fan.rotation_euler = (0, 0, math.radians(90 if x1 > x0 else -90))
        fan.location = (x0, y, 0); fan.keyframe_insert("location", frame=10 + i * 35)
        fan.location = (x1, y, 0); fan.keyframe_insert("location", frame=10 + i * 35 + 90)
    bb = F.build_bb()
    seat = dict(loc=(-4.5, 3.35, -0.22), feet=((-0.2, -0.5, 0.26), (0.2, -0.55, 0.3)), hands=((-0.55, -0.25, 1.15), (0.5, -0.45, 1.35)))
    bb.key(1, rot_z=0, lids=0.6, gaze=(0, -0.03), mouth="flat", **seat)
    bb.key(170, rot_z=0, lids=0.6, gaze=(0, -0.03))
    bb.key(190, rot_z=-25, lids=0.3, gaze=(0.06, 0)); blink(bb, 230, 0.3); bb.key(264, rot_z=-25, lids=0.3, gaze=(0.06, 0))
    c = coin(); c.parent = bb.hands[1]; c.location = (0, -0.16, 0.05); rich_gold()
    hero_rims(("Pip", "case", "g_"), center=(0.4, 3.0, 0.6), warm=2500, cool=2000, name="pip")
    hero_rims(("BB",), center=(-4.5, 3.3, 1.2))
    cam = Cam(lens=40, fstop=4)
    cam.key(1, (-0.1, -0.6, 0.9), (0.25, 3.0, 0.6)); cam.key(150, (-0.5, -1.0, 1.0), (0.1, 3.0, 0.6))
    cam.key(200, (-2.6, -1.6, 1.3), (-3.9, 3.2, 1.0)); cam.key(264, (-2.9, -1.2, 1.3), (-4.1, 3.2, 1.0))


def s6(sc):
    p, drop = pip_set(sc)
    p.key(1, loc=(0.55, 3.05, SW), lids=0.3, gaze=(0, -0.02)); strum(p, 1, 150)
    p.key(158, strum=0.5, bob=0.0, gaze=(-0.05, -0.02), lids=0.25)
    p.key(176, gaze=(-0.05, -0.04), lids=0.0)
    p.key(188, happy=True, bob=0.08); p.key(196, bob=0.0, happy=True); p.key(204, bob=0.06, happy=True); p.key(216, bob=0.0, happy=True)
    bb = build_bb()
    seat = dict(loc=(-4.5, 3.35, -0.22), feet=((-0.2, -0.5, 0.26), (0.2, -0.55, 0.3)))
    hold = ((-0.55, -0.25, 1.15), (0.3, -0.6, 1.35))
    bb.key(1, rot_z=-10, hands=hold, lids=0.45, gaze=(0.02, -0.06), mouth="flat", **seat); bb.key(30, rot_z=-10, gaze=(0.02, -0.06))
    bb.key(44, rot_z=-30, gaze=(0.06, -0.02), lids=0.3); bb.key(62, rot_z=-30, gaze=(0.06, -0.02))
    carry = ((-0.66, -0.05, 0.55), (0.45, -0.5, 1.0))
    bb.key(72, loc=(-4.5, 3.0, SW), feet="stand", rot_z=-60, hands=carry, lids=0.3, mouth="smirk")
    walk(bb, 74, 140, (-4.5, 3.0, SW), (-1.05, 2.35, SW), 90, stride=10, lids=0.3, mouth="smirk", hands=carry)
    drop_h = ((-0.66, -0.05, 0.6), (0.5, -0.45, 0.65))
    bb.key(150, loc=(-1.05, 2.35, SW), rot_z=55, feet="stand", hands=carry)
    bb.key(162, lean=18, crouch=0.15, hands=drop_h, gaze=(0.04, -0.07))
    bb.key(176, lean=0, crouch=0.0, hands="hips", gaze=(0.06, 0.0), lids=0.3)
    bb.key(190, happy=True, mouth="smile"); bb.key(216, happy=True)
    c = coin(); rich_gold()
    for f in range(1, 166, 2):
        sc.frame_set(f); c.location = bb.hands[1].matrix_world.translation + Vector((0, -0.16, 0.05)); c.keyframe_insert("location", frame=f)
    c.location = drop + Vector((0, 0, 0.3)); c.keyframe_insert("location", frame=168)
    c.location = drop; c.rotation_euler = (math.radians(85), 0, 0.3); c.keyframe_insert("location", frame=172); c.keyframe_insert("rotation_euler", frame=172)
    emit_keys("coin_gold", [(1, 0.05), (170, 0.05), (172, 0.6), (184, 0.05)])
    hero_rims(("Pip", "case", "g_"), center=(0.4, 3.0, 0.6), warm=2500, cool=2000, name="pip")
    hero_rims(("BB", "coin", "glyph"), center=(-2.0, 3.0, 1.2))
    cam = Cam(lens=35, fstop=4.5)
    cam.key(1, (-3.4, -0.6, 1.3), (-4.3, 3.2, 1.1)); cam.key(60, (-3.0, -0.8, 1.3), (-3.8, 3.1, 1.1))
    cam.key(140, (-0.6, -1.6, 1.2), (-0.5, 2.8, 0.8)); cam.key(216, (-0.1, -1.3, 1.0), (-0.1, 2.8, 0.65))


# ------------------------------------------------------------------ s7 the dance
def s7(sc):
    sunset = S.sunset_sky
    S.sunset_sky(0.8); sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = 0.7
    from sets import street
    from look import neon_signs, skyline
    street(); neon_signs(); skyline()
    light("sun", "SUN", (0, 0, 10), 3.2, color=(1.0, 0.72, 0.42), angle=0.05)
    bpy.data.objects["sun"].rotation_euler = (math.radians(62), 0, math.radians(-35))
    light("fill", "AREA", (2.5, -3.0, 2.0), 300, color=(1.0, 0.85, 0.7), size=3, target=(0, 0, 1.0))
    fans = S2.crowd2(n=14, seed=4, center=(0, 0.2), r=(2.3, 3.4))
    bb = build_bb(); p = S2.Guitarist(); case, drop = S2.guitar_case((0.3, -0.1, 0.0)); rich_gold()
    p.key(1, loc=(1.05, 0.55, 0.0), rot_z=-20, happy=True)
    strum(p, 1, 408, period=12, happy=True, bob=0.07)
    beat = 12
    poses = [dict(hands="up", tilt=12, feet=((-0.3, 0, 0.25), (0.34, 0, 0))),
             dict(hands="out", tilt=-12, feet=((-0.34, 0, 0), (0.3, 0, 0.25))),
             dict(hands=((-0.95, -0.1, 1.05), (0.62, -0.05, 2.05)), tilt=8, feet="stand"),
             dict(hands=((-0.62, -0.05, 2.05), (0.95, -0.1, 1.05)), tilt=-8, feet="stand")]
    bb.key(1, loc=(-0.45, 0.4, 0), rot_z=-15, lids=0.36, mouth="smirk", hands="hips", feet="stand")
    for k, f in enumerate(range(13, 400, beat)):
        ps = dict(poses[k % 4]); turn = -15 + (25 if (k // 8) % 2 else 0)
        bb.key(f, rot_z=turn, squash=0.94, **ps); bb.key(f + 4, squash=1.04, rot_z=turn)
    bb.key(408, squash=1.0)
    for f in (80, 200, 320): blink(bb, f)
    rnd = random.Random(3)
    for i, fan in enumerate(fans):
        end = fan.location.copy(); start = end + Vector((0, 4 + i * 0.3, 0))
        fan.rotation_euler = (0, 0, math.atan2(-end.x, end.y) + math.pi)            # face the dancers
        fan.location = start; fan.keyframe_insert("location", frame=1)
        fan.location = end; fan.keyframe_insert("location", frame=60 + i * 8)
        for f in range(70 + i * 8, 408, 12):
            fan.location = end + Vector((0, 0, 0.05 if (f // 12) % 2 else 0)); fan.keyframe_insert("location", frame=f)
    # tips: a fan raises a hand, a coin arcs from that hand into the guitar case
    for k in range(14):
        fan = fans[k % len(fans)]; hand = bpy.data.objects[fan["hand"]]
        f0 = 110 + k * 18
        hand.location = hand.location; hand.keyframe_insert("location", frame=f0 - 8)
        up = hand.location.copy(); hand.location = up + Vector((0, -0.15, 0.35)); hand.keyframe_insert("location", frame=f0)
        hand.location = up; hand.keyframe_insert("location", frame=f0 + 10)
        sc.frame_set(f0); src = hand.matrix_world.translation.copy()
        tgt = drop + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.08, 0.08), 0.005 * k)); mid = (src + tgt) / 2 + Vector((0, 0, 1.0))
        c = coin(name=f"tip{k}")
        coin_keys(c, [(1, tuple(src + Vector((0, 0, -6))), (0, 0, 0)), (f0 - 1, tuple(src + Vector((0, 0, -6))), (0, 0, 0)),
                      (f0, tuple(src), (0, 0, 0)), (f0 + 8, tuple(mid), (3, 1, 0)), (f0 + 16, tuple(tgt), (math.radians(88), 0, rnd.uniform(0, 6)))])
    hero_rims(("BB", "Pip", "g_"), center=(0.2, 0.5, 1.0), warm=2000, cool=600)
    cam = Cam(lens=28, fstop=5.6)
    cam.key(1, (0.3, -4.0, 1.3), (0.2, 1.0, 1.0)); cam.key(140, (-1.6, -3.6, 1.1), (0.0, 0.6, 1.0))
    cam.key(280, (1.8, -3.4, 1.5), (0.2, 0.6, 1.0)); cam.key(408, (0.4, -2.8, 1.2), (0.2, 0.4, 1.0))


# ------------------------------------------------------------------ s8 rooftop: sharing the noodles
def s8(sc):
    S.build_rooftop(sc)
    for o in [o for o in bpy.data.objects if o.name.startswith(("bowl", "broth", "noodle"))]: bpy.data.objects.remove(o)   # replace v1 bowls
    bowls = [S2.noodle_bowl("bowlA", (-0.25, 0.15, 0.45)), S2.noodle_bowl("bowlB", (0.25, 0.15, 0.45))]
    bb = build_bb(); p = S2.Guitarist(); case, drop = S2.guitar_case((0.35, -0.8, 0.0), rot=10)
    for k in range(12): coin(name=f"h{k}", loc=(drop.x - 0.3 + 0.055 * k, drop.y + (k % 2) * 0.06 - 0.03, drop.z + 0.005)).rotation_euler = (math.radians(88), 0, k)
    rich_gold()
    home = dict(loc=(-1.05, 0.25, 0), rot_z=25)
    rest = ((-0.6, -0.2, 0.6), (0.5, -0.25, 0.75)); dip = ((-0.6, -0.2, 0.6), (0.78, -0.1, 0.62)); eat = ((-0.6, -0.2, 0.6), (0.25, -0.55, 1.15))
    bb.key(1, hands=rest, lids=0.2, mouth="smile", gaze=(0.06, -0.05), **home)
    bb.key(10, squash=1.1, hands="up", lids=0.0, mouth="smile")                                 # "Noodles!"
    bb.key(22, squash=1.0, hands=rest)
    chopA = S2.chopsticks(bb.hands[1], "chopA")
    strandA = S2.tube("strandA", [(0, 0, 0), (0, 0, -0.1), (0, 0, -0.2)], 0.007, bpy.data.materials["noodle"], chopA)
    for f0 in (40, 88, 136, 184, 232):
        bb.key(f0, hands=dip, happy=False, lids=0.15, gaze=(0.06, -0.07)); bb.key(f0 + 14, hands=eat, happy=True)
        bb.key(f0 + 22, squash=1.05); bb.key(f0 + 30, hands=rest, squash=1.0, happy=True)
        show_strand = [(f0 + 8, 1), (f0 + 20, 1), (f0 + 22, 0)]
        for f, v in [(f0 - 1, 0)] + show_strand:
            strandA.scale = (v, v, v); strandA.keyframe_insert("scale", frame=f)
    p.key(1, loc=(1.05, 0.05, 0.0), rot_z=-30, happy=True, strum=0.3)
    for f in range(1, 361, 16): p.key(f, bob=0.05 if (f // 16) % 2 else 0.0, happy=True)
    # Pip eats too: bowl B level drops, his strum hand goes to the bowl and back
    for f0 in (64, 112, 160, 208):
        p.key(f0, strum=-1.2, happy=False, lids=0.2); p.key(f0 + 12, strum=2.4, happy=True); p.key(f0 + 24, strum=0.3, happy=True)
    # bowls empty over the meal; steam rises and drifts
    for b in bowls:
        for f, s in [(1, 1.0), (60, 1.0), (260, 0.25), (360, 0.2)]:
            b["pile"].scale = (s, s, 0.4 + 0.6 * s); b["pile"].keyframe_insert("scale", frame=f)
        for k, st in enumerate(b["steam"]):
            for f in range(1, 361, 12):
                ph = (f / 48 + k / 3) % 1
                st.location = (0, 0, ph * 0.25); st.scale = (1 - ph * 0.5,) * 3
                st.keyframe_insert("location", frame=f); st.keyframe_insert("scale", frame=f)
    bb.key(268, happy=True, lean=-6, hands=rest); bb.key(360, happy=True, lean=-6)
    hero_rims(("BB", "Pip", "g_", "bowl"), center=(0, 0.2, 1.0), warm=1500, cool=900)
    cam = Cam(lens=30, fstop=4)
    cam.key(1, (0.2, -5.0, 1.0), (0.0, 0.6, 1.2)); cam.key(120, (0.1, -3.6, 1.1), (0.0, 0.4, 0.95), lens=36)
    cam.key(250, (0.0, -3.4, 1.15), (0.0, 0.4, 0.95), lens=36)
    cam.key(300, (0.0, -4.0, 2.6), (0.0, 20, 4.0), lens=30); cam.key(360, (0.0, -3.0, 4.2), (0.0, 80, 14), lens=30)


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
        if os.path.exists(p) and not os.environ.get("FORCE"): continue
        t = time.time(); sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print(f"FRAME {name} {f}/{n} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    out = sys.argv[1]
    for nm in sys.argv[2:]: render(nm, out)
