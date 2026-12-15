"""BB Boy: The Jar. About 1:30, 24 fps, 16:9. Every camera cut is its own short shot (clean cuts, no interpolation across them).
Usage: python jarfilm.py OUTDIR SHOT [SHOT...]      frames -> OUTDIR/SHOT/f####.png
Env:   DRAFT=1 (480x270, 6 samples)   STEP=n   FRAMES=a,b   FORCE=1
Shot vocabulary (dollyandlight.com): EWS, MS, CU, ECU, INS, MCU, POV, LA, HA, PED, DOLLY, RACK, NEG, PRAC, MONT, MATCH."""
import sys, os, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy
from mathutils import Vector
from model import build_bb, set_tube, key_tube, empty, mat, link
from sets import fresh, light, coin
from look import hero_rims, rich_gold
from film import blink, walk
import sets2 as S2
import jarsets as J
from jarsets import SW, CART

# ------------------------------------------------------------------ timeline (frames at 24 fps), in story order
SHOTS = {
    "j1": 144,                                                   # 0:00 EWS: PED down from the billboard to the cart
    "j2a": 96, "j2b": 48, "j2c": 48, "j2d": 72, "j2e": 72,       # 0:06 normal world, plants, the want
    "j3a": 60, "j3b": 60,                                        # 0:20 the jar, first coin
    "m1": 84, "mj1": 36, "m2": 84, "mj2": 36, "m3": 108, "mj3": 72,   # 0:25 montage: rain, summer, snow
    "j5a": 60, "j5b": 36,                                        # 0:42.5 the glass elevator
    "j6a": 96, "j6b": 96, "j6c": 96, "j6d": 24, "j6e": 24, "j6f": 96,  # 0:46.5 the Sky Lounge
    "j7": 96, "j8": 48,                                          # 1:04.5 POV down, the decision
    "j9": 96, "j10": 144, "j11": 120,                            # 1:10.5 the run, the stool, the mirror shot
}
ORDER = list(SHOTS)
START = {}
_t = 0.0
for _k, _n in SHOTS.items(): START[_k] = _t; _t += _n / 24
TOTAL = _t                                                       # + 5 s end card in assemble


# ------------------------------------------------------------------ camera with a separate focus point (for rack focus)
class Cam:
    def __init__(self, lens=35, fstop=None):
        cam = bpy.data.cameras.new("cam"); cam.lens = lens; cam.sensor_width = 36
        self.o = bpy.data.objects.new("cam", cam); link(self.o); bpy.context.scene.camera = self.o
        self.aim = empty("cam_aim", (0, 0, 1)); self.focus = empty("cam_focus", (0, 0, 1))
        c = self.o.constraints.new("TRACK_TO"); c.target = self.aim
        if fstop: cam.dof.use_dof = True; cam.dof.aperture_fstop = fstop; cam.dof.focus_object = self.focus

    def key(self, f, pos, look, lens=None, focus=None):
        self.o.location = pos; self.aim.location = look; self.focus.location = focus if focus else look
        self.o.keyframe_insert("location", frame=f); self.aim.keyframe_insert("location", frame=f); self.focus.keyframe_insert("location", frame=f)
        if lens: self.o.data.lens = lens; self.o.data.keyframe_insert("lens", frame=f)


# ------------------------------------------------------------------ helpers
def show(obj, pts):
    """[(frame, visible)] -> constant scale keys."""
    prefs = bpy.context.preferences.edit; prev = prefs.keyframe_new_interpolation_type; prefs.keyframe_new_interpolation_type = "CONSTANT"
    s0 = tuple(obj.scale) if obj.scale.length > 0 else (1, 1, 1)
    for f, v in pts: obj.scale = s0 if v else (0, 0, 0); obj.keyframe_insert("scale", frame=f)
    prefs.keyframe_new_interpolation_type = prev


def follow(sc, obj, target, f0, f1, off=(0, 0, 0), step=2):
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        sc.frame_set(f); obj.location = target.matrix_world @ Vector(off); obj.keyframe_insert("location", frame=f)


def emit(matname, pts):
    n = bpy.data.materials[matname].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in pts: n.default_value = v; n.keyframe_insert("default_value", frame=f)


def light_keys(name, pts):
    l = bpy.data.lights[name]
    for f, v in pts: l.energy = v; l.keyframe_insert("energy", frame=f)


# ------------------------------------------------------------------ Pip at the cart (no guitar here: he runs the noodle cart)
PIP_SHOULDER = Vector((-0.3, -0.12, 0.0))


def make_pip(loc, rot=0):
    p = S2.Guitarist()
    p.gtr.scale = (0, 0, 0); bpy.data.objects["Pip_strap"].scale = (0, 0, 0)
    p.hand_l.location = (0.3, -0.32, -0.12)
    set_tube(p.arm_l, [Vector((0.3, -0.12, 0.0)), Vector((0.36, -0.26, -0.06)), Vector((0.3, -0.32, -0.12))])
    p.key(1, loc=loc, rot_z=rot)
    return p


def pkey(p, f, hand=None, **kw):
    """Key Pip with his right (serving) hand at `hand` (body-local). happy=True -> squint + grin."""
    grin = kw.pop("happy", False)
    if grin: kw["lids"] = 0.5; kw["happy"] = False
    else: kw.setdefault("happy", False)
    p.apply(**kw)
    p.mouth.scale = (0, 0, 0) if grin else (1, 1, 1); p.smile.scale = (1, 1, 1) if grin else (0, 0, 0)
    h = Vector(hand) if hand else Vector((-0.2, -0.4, -0.12))
    p.hand_r.location = h
    mid = (PIP_SHOULDER + h) / 2 + Vector((-0.12, -0.02, 0.06))
    set_tube(p.arm_r, [PIP_SHOULDER, mid, h])
    p.root.keyframe_insert("location", frame=f); p.root.keyframe_insert("rotation_euler", frame=f)
    p.body.keyframe_insert("location", frame=f); p.hand_r.keyframe_insert("location", frame=f)
    key_tube(p.arm_r, f)
    for e in p.eyes:
        for n in ("lid", "gx", "gz", "pr2"): e.data.materials[0].node_tree.nodes[n].outputs[0].keyframe_insert("default_value", frame=f)
    prefs = bpy.context.preferences.edit; prev = prefs.keyframe_new_interpolation_type; prefs.keyframe_new_interpolation_type = "CONSTANT"
    p.mouth.keyframe_insert("scale", frame=f); p.smile.keyframe_insert("scale", frame=f)
    prefs.keyframe_new_interpolation_type = prev


def pip_wave(p, f0, f1, **kw):
    """The steam wave: hand up by the face, waving side to side."""
    for k, f in enumerate(range(f0, f1 + 1, 6)):
        pkey(p, f, hand=(-0.36 + (0.07 if k % 2 else -0.07), -0.3, 0.36), **kw)


def pip_ladle(p, f0, f1, **kw):
    for k, f in enumerate(range(f0, f1 + 1, 10)):
        pkey(p, f, hand=(-0.25, -0.42, -0.05 if k % 2 else -0.18), bob=0.02 if k % 2 else 0.0, **kw)


PIP_COUNTER = (0.1, CART.y + 0.8, SW + 0.9)          # behind the counter, standing on a crate
BB_SIDE = (-1.65, CART.y - 0.35, SW)                 # BB at the left end of the cart, on the street side
BB_SEAT = dict(loc=(CART.x - 0.55, CART.y - 0.95, SW + 0.655 - 0.9), feet=((-0.24, -0.5, 0.08), (0.24, -0.52, 0.08)))
PIP_SEAT = (CART.x + 0.6, CART.y - 0.95, SW + 0.56)


def bb_stir(bb, f0, f1, **kw):
    """BB hands out bowls at the side of the cart: small busy hand loop."""
    for k, f in enumerate(range(f0, f1 + 1, 12)):
        a = k % 3
        hands = [((-0.4, -0.45, 1.05), (0.55, -0.5, 1.15)), ((-0.35, -0.5, 1.1), (0.7, -0.35, 1.3)), ((-0.4, -0.45, 1.0), (0.5, -0.55, 1.05))][a]
        bb.key(f, hands=hands, squash=1.02 if a == 1 else 1.0, **kw)


def customers(seed=5, n=2):
    fans = S2.crowd2(n=n, seed=seed, center=(0, 0), r=(1, 1))
    spots = [(-2.9, 2.9, SW, 225), (1.9, 2.7, SW, 145), (2.8, 3.1, SW, 160)]
    out = []
    for i, f in enumerate(fans):
        x, y, z, r = spots[i % len(spots)]
        f.location = (x, y, z); f.rotation_euler = (0, 0, math.radians(r))
        hand = bpy.data.objects[f["hand"]]; hand.location = (0.2, -0.32, hand.location.z + 0.15)
        b = J.bowl(f"cbowl{i}", (0, 0, 0)); b["root"].parent = hand; b["root"].location = (0, -0.05, -0.12)
        out.append(f)
        for k in range(1, 400, 24):                  # gentle chatter bob
            f.location = (x, y, z + (0.03 if (k // 24) % 2 else 0.0)); f.keyframe_insert("location", frame=k)
    return out


def cart_scene(sc, mood="rain", n=144, pip_at="counter", lounge_lit=True):
    d = J.build_cart_street(sc, mood, lounge_lit=lounge_lit)
    J.animate_steam(d["steam"], n)
    rich_gold()
    if pip_at == "counter":
        p = make_pip(PIP_COUNTER)
        crate = J.rbox("pip_crate", (0.6, 0.5, 0.9), (PIP_COUNTER[0], PIP_COUNTER[1], SW + 0.45), mat("crate", (0.45, 0.25, 0.1), rough=0.7), bevel=0.02)
    else:
        p = make_pip(PIP_SEAT, rot=0)
    d["pip"] = p
    return d


def rims_cart():
    hero_rims(("BB",), center=(BB_SIDE[0], BB_SIDE[1], 1.3), warm=1400, cool=900)
    hero_rims(("Pip",), center=(PIP_COUNTER[0], PIP_COUNTER[1], PIP_COUNTER[2] + 0.5), warm=900, cool=700, name="pip")


# ================================================================== 0:00 normal world
def j1(sc):
    """EWS, PED DOWN + tilt: from the glowing billboard down to the tiny warm cart. (Mirrored by j11.)"""
    d = cart_scene(sc, "rain", 144); p = d["pip"]
    bb = build_bb(); bb.key(1, loc=BB_SIDE, rot_z=-15); bb_stir(bb, 1, 144, loc=BB_SIDE, rot_z=-15)
    pip_ladle(p, 1, 144, lids=0.25, gaze=(-0.03, -0.02))
    customers()
    rims_cart()
    cam = Cam(lens=30, fstop=8)
    cam.key(1, (1.5, -9.0, 9.0), (5.5, 19.8, 24.5), lens=55); cam.key(30, (1.4, -9.0, 8.4), (5.2, 19.0, 22.5), lens=45)
    cam.key(144, (-0.2, -6.0, 1.9), (-0.3, 3.9, 1.5), lens=30)


def j2a(sc):
    """MS two-shot at the cart, eye level: BB hands out bowls, Pip ladles. Warm practical lantern light. They laugh."""
    d = cart_scene(sc, "rain", 96); p = d["pip"]
    bb = build_bb(); bb.key(1, loc=BB_SIDE, rot_z=-25, mouth="smile", lids=0.3)
    bb_stir(bb, 1, 60, loc=BB_SIDE, rot_z=-25, mouth="smile", lids=0.3)
    bb.key(66, happy=True, squash=1.06, hands=((-0.4, -0.45, 1.0), (0.5, -0.55, 1.05))); bb.key(74, squash=0.97); bb.key(82, squash=1.04); bb.key(96, squash=1.0, happy=True)
    pip_ladle(p, 1, 56, lids=0.25, gaze=(-0.05, -0.01))
    pkey(p, 64, hand=(-0.25, -0.42, -0.05), happy=True, bob=0.05); pkey(p, 72, hand=(-0.25, -0.42, -0.05), happy=True, bob=0.0)
    pkey(p, 80, hand=(-0.25, -0.42, -0.05), happy=True, bob=0.05); pkey(p, 96, hand=(-0.25, -0.42, -0.05), happy=True, bob=0.0)
    customers()
    rims_cart()
    cam = Cam(lens=32, fstop=4)
    cam.key(1, (-0.9, -0.7, 1.6), (-0.7, 4.0, 1.45)); cam.key(96, (-0.8, -0.1, 1.6), (-0.7, 4.0, 1.45))


def j2b(sc):
    """CU through the steam: Pip does the steam wave toward BB (screen left). Plant #1."""
    d = cart_scene(sc, "rain", 48); p = d["pip"]
    bb = build_bb(); bb.key(1, loc=BB_SIDE, rot_z=-25)
    pkey(p, 1, lids=0.25, gaze=(-0.06, 0.0)); pip_wave(p, 8, 44, happy=True)
    pkey(p, 48, hand=(-0.36, -0.3, 0.36), happy=True)
    rims_cart()
    hx, hy, hz = PIP_COUNTER
    cam = Cam(lens=58, fstop=2.4)
    cam.key(1, (hx + 0.5, hy - 2.2, hz + 0.65), (hx, hy, hz + 0.55)); cam.key(48, (hx + 0.45, hy - 2.0, hz + 0.65), (hx, hy, hz + 0.55))


def j2c(sc):
    """INS, low angle: the empty stool with BB painted on it. Plant #2."""
    d = cart_scene(sc, "rain", 48); p = d["pip"]; pkey(p, 1)
    st = d["stools"]["stool_bb"].location
    cam = Cam(lens=50, fstop=2.8)
    cam.key(1, (st.x + 0.15, st.y - 1.3, SW + 0.35), (st.x, st.y, SW + 0.6)); cam.key(48, (st.x + 0.12, st.y - 1.1, SW + 0.36), (st.x, st.y, SW + 0.6))


def j2d(sc):
    """MCU, RACK focus from Pip (background) to BB: his eyes drift up, to the billboard. The want."""
    d = cart_scene(sc, "rain", 72); p = d["pip"]
    pip_ladle(p, 1, 72, lids=0.25, gaze=(-0.04, -0.02))
    bb = build_bb(); pose = dict(loc=BB_SIDE, rot_z=-40)
    bb.key(1, mouth="smile", lids=0.3, gaze=(0.0, -0.02), hands=((-0.4, -0.45, 1.0), (0.5, -0.55, 1.05)), **pose)
    bb.key(24, mouth="smile", lids=0.3, gaze=(0.0, -0.02))
    bb.key(40, mouth="smirk", lids=0.1, gaze=(0.05, 0.06), pupil=0.095, lean=-6)      # eyes up and right: the billboard
    bb.key(72, mouth="smirk", lids=0.05, gaze=(0.055, 0.065), pupil=0.1, lean=-8)
    rims_cart()
    bx, by, _ = BB_SIDE
    face = (bx, by - 0.1, 1.45)
    cam = Cam(lens=50, fstop=2.0)
    cam.key(1, (bx - 1.0, by - 2.2, 1.5), face, focus=(PIP_COUNTER[0], PIP_COUNTER[1], PIP_COUNTER[2] + 0.5))
    cam.key(14, (bx - 0.98, by - 2.15, 1.5), face, focus=(PIP_COUNTER[0], PIP_COUNTER[1], PIP_COUNTER[2] + 0.5))
    cam.key(30, (bx - 0.95, by - 2.1, 1.5), face, focus=face)
    cam.key(72, (bx - 0.9, by - 1.9, 1.5), face, focus=face)


def j2e(sc):
    """POV / worm's-eye: up at THE LUXE LIFE, slow DOLLY IN. The tower towers."""
    d = cart_scene(sc, "rain", 72); pkey(d["pip"], 1)
    cam = Cam(lens=26, fstop=None)
    cam.key(1, (-3.0, 0.4, 1.4), (5.5, 19.8, 24.5), lens=26); cam.key(72, (-2.6, 1.4, 1.5), (5.5, 19.8, 24.6), lens=30)


# ================================================================== 0:20 the jar
def room_bb(fill=0):
    bb = build_bb()
    return bb


JAR_DESK = (0.08, 0.95, 0.805)


def j3a(sc):
    """Over-the-shoulder, desk lamp as the key (practical): the billboard glows outside; BB drops the first coin. Clink."""
    J.build_room(sc); rich_gold()
    jar = J.coin_jar("jar", JAR_DESK, fill=0)
    bb = build_bb(); pose = dict(loc=(0.05, 0.33, 0), rot_z=180)
    bb.key(1, hands=((-0.25, -0.45, 0.95), (0.3, -0.45, 0.95)), lids=0.2, mouth="smile", **pose)
    up = ((-0.25, -0.45, 0.95), (0.0, -0.62, 1.55))
    bb.key(16, hands=up); bb.key(34, hands=up)
    bb.key(40, hands=((-0.25, -0.45, 0.95), (0.0, -0.62, 1.42)))                     # lets go
    bb.key(52, hands=((-0.3, -0.45, 0.95), (0.3, -0.45, 0.95)), happy=True, squash=1.05); bb.key(60, squash=1.0, happy=True)
    c = coin("c1", r=0.04); rich_gold()
    for f in range(1, 41, 2):
        sc.frame_set(f); c.location = bb.hands[1].matrix_world @ Vector((0, -0.08, 0.0)); c.keyframe_insert("location", frame=f)
    c.rotation_euler = (math.radians(90), 0, 0); c.keyframe_insert("rotation_euler", frame=40)
    c.location = (JAR_DESK[0], JAR_DESK[1], JAR_DESK[2] + 0.02); c.keyframe_insert("location", frame=46)
    show(c, [(1, 1), (47, 0)]); J.key_fill(jar, [(1, 0), (47, 1)])
    hero_rims(("BB",), center=(0.05, 0.33, 1.2), warm=2500, cool=1800)
    light("j3a_fill", "AREA", (2.3, 0.2, 2.2), 260, color=(1.0, 0.82, 0.62), size=1.5, target=(0.05, 0.33, 1.1))
    cam = Cam(lens=28, fstop=4)                                       # side profile: hand, coin and jar all read
    cam.key(1, (3.1, 0.5, 1.6), (-0.1, 0.75, 1.1)); cam.key(60, (2.9, 0.5, 1.56), (-0.1, 0.75, 1.08))


def j3b(sc):
    """CU reverse from the window side: RACK from the jar (one coin) to BB's happy face."""
    J.build_room(sc); rich_gold()
    jar = J.coin_jar("jar", JAR_DESK, fill=1)
    bb = build_bb(); pose = dict(loc=(0.05, 0.33, 0), rot_z=180)
    bb.key(1, hands=((-0.3, -0.45, 0.95), (0.3, -0.45, 0.95)), happy=True, **pose)
    bb.key(20, happy=False, lids=0.15, mouth="smile", gaze=(0.0, -0.05), lean=8)
    blink(bb, 40, 0.15); bb.key(60, lids=0.15, lean=8, mouth="smile", gaze=(0.0, -0.05))
    hero_rims(("BB",), center=(0.05, 0.33, 1.2), warm=500, cool=400)
    jar_pt = (JAR_DESK[0], JAR_DESK[1], JAR_DESK[2] + 0.15); face = (0.05, 0.0, 1.45)
    cam = Cam(lens=22, fstop=2.0)
    cam.key(1, (0.45, 1.42, 1.25), (0.0, 0.3, 1.38), focus=jar_pt); cam.key(18, (0.45, 1.42, 1.25), (0.0, 0.3, 1.38), focus=jar_pt)
    cam.key(34, (0.45, 1.42, 1.25), (0.0, 0.3, 1.4), focus=face); cam.key(60, (0.43, 1.4, 1.26), (0.0, 0.3, 1.42), focus=face)


# ================================================================== 0:25 montage (rule of three)
BB_WALK_Y = CART.y - 1.45


def invite_beat(sc, mood, n):
    """Same framing every season (MATCH): Pip offers a bowl, BB passes with his jar and shakes his head: 'Saving!'"""
    d = cart_scene(sc, mood, n); p = d["pip"]
    b = J.bowl("offer", (0, 0, 0))
    pkey(p, 1, lids=0.25, gaze=(-0.06, -0.02))
    offer = (-0.15, -0.6, 0.05)
    pkey(p, 14, hand=offer, lids=0.15, gaze=(-0.06, -0.03), bob=0.04); pkey(p, 30, hand=offer, lids=0.15, gaze=(0.0, -0.03))
    pkey(p, 56, hand=offer, lids=0.15, gaze=(0.06, -0.03))
    pkey(p, 68, hand=(-0.2, -0.45, -0.1), lids=0.45, gaze=(0.06, -0.05), bob=0.0)                  # ...shoulders drop
    pkey(p, n, hand=(-0.2, -0.45, -0.1), lids=0.5, gaze=(0.04, -0.06))
    follow(sc, b["root"], p.hand_r, 1, n, off=(0, -0.08, -0.14))
    bb = build_bb()
    jar = J.coin_jar("jar", (0, 0, 0), fill=10 if mood == "rain" else 25); jar["root"].parent = bb.hands[0]; jar["root"].location = (0, -0.05, -0.36)
    carry = ((-0.45, -0.35, 1.05), (0.66, -0.05, 0.6))
    walk(bb, 1, 34, (-4.5, BB_WALK_Y, SW), (-0.3, BB_WALK_Y, SW), 80, stride=8, mouth="flat", lids=0.3, hands=carry)
    bb.key(40, rot_z=20, gaze=(0.04, 0.02), lids=0.2, mouth="smile")                             # looks at the bowl
    bb.key(46, rot_z=-10, mouth="flat", lids=0.3, gaze=(-0.03, 0)); bb.key(51, rot_z=20); bb.key(56, rot_z=-10)   # shakes his head
    bb.key(60, rot_z=0, hands=((-0.45, -0.35, 1.05), (0.75, -0.25, 1.4)))                       # "Saving!" (raises a hand)
    walk(bb, 64, n, (-0.3, BB_WALK_Y, SW), (4.2, BB_WALK_Y, SW), 80, stride=8, mouth="flat", lids=0.3, hands=carry)
    hero_rims(("BB", "jar"), center=(0, BB_WALK_Y, 1.3), warm=1200, cool=900)
    hero_rims(("Pip",), center=(PIP_COUNTER[0], PIP_COUNTER[1], PIP_COUNTER[2] + 0.5), warm=900, cool=700, name="pip")
    cam = Cam(lens=28, fstop=5.6)
    cam.key(1, (0.3, -1.6, 1.5), (0.0, 3.6, 1.4)); cam.key(n, (0.2, -1.35, 1.5), (0.0, 3.6, 1.4))


def m1(sc): invite_beat(sc, "rain", 84)
def m2(sc): invite_beat(sc, "summer", 84)


def m3(sc):
    """Snow. Wide, lots of NEGATIVE SPACE, slow DOLLY OUT: Pip eats alone beside the empty BB stool."""
    d = cart_scene(sc, "snow", 108, pip_at="seat"); p = d["pip"]
    b = J.bowl("pipbowl", (0, 0, 0))
    pkey(p, 1, hand=(-0.15, -0.5, -0.05), lids=0.45, gaze=(-0.05, -0.05))
    for f0 in (20, 60):
        pkey(p, f0, hand=(-0.05, -0.45, 0.05), lids=0.3); pkey(p, f0 + 10, hand=(-0.15, -0.5, -0.05), lids=0.45, gaze=(-0.05, -0.05))
    pkey(p, 84, hand=(-0.15, -0.5, -0.05), lids=0.5, gaze=(-0.07, -0.02))                        # glances at the empty stool
    pkey(p, 108, hand=(-0.15, -0.5, -0.05), lids=0.5, gaze=(-0.07, -0.02))
    follow(sc, b["root"], p.hand_r, 1, 108, off=(0, -0.06, -0.12))
    hero_rims(("Pip",), center=PIP_SEAT, warm=700, cool=900, name="pip")
    cam = Cam(lens=24, fstop=8)
    cam.key(1, (-1.4, -3.4, 2.0), (0.0, 3.0, 0.9)); cam.key(108, (-2.4, -6.0, 2.6), (0.0, 3.0, 0.9))


def jar_insert(sc, n0, n1, f_drop, n=36):
    """INS on the desk: one more coin drops in (MATCH cut on the jar between seasons)."""
    J.build_room(sc); rich_gold()
    jar = J.coin_jar("jar", JAR_DESK, fill=n0)
    if n1 > n0:
        c = coin("cdrop", r=0.04); rich_gold(); x, y, z = JAR_DESK
        c.rotation_euler = (math.radians(90), 0, 0)
        c.location = (x, y, z + 0.55); c.keyframe_insert("location", frame=1); c.keyframe_insert("location", frame=f_drop - 6)
        c.location = (x, y, z + 0.05); c.keyframe_insert("location", frame=f_drop)
        show(c, [(1, 1), (f_drop + 1, 0)]); J.key_fill(jar, [(1, n0), (f_drop + 1, n1)])
    return jar


def ins_cam(n, d0=0.75, d1=0.68, lens=50):
    x, y, z = JAR_DESK; cam = Cam(lens=lens, fstop=4.0); fp = (x, y - 0.1, z + 0.14)
    cam.key(1, (x + 0.06, y - d0, z + 0.42), (x, y, z + 0.13), focus=fp); cam.key(n, (x + 0.05, y - d1, z + 0.4), (x, y, z + 0.13), focus=fp)


def mj1(sc):
    jar_insert(sc, 15, 16, 14); ins_cam(36)


def mj2(sc):
    jar_insert(sc, 31, 32, 14); ins_cam(36)


def mj3(sc):
    """ECU: the jar is full. Slow DOLLY IN, a golden glint."""
    jar_insert(sc, 46, 46, 0)
    emit("coin_gold_simple", [(1, 0.0), (36, 0.0), (48, 0.1), (60, 0.02)])
    bpy.data.materials["coin_gold_simple"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.6, 0.15, 1)
    ins_cam(72, d0=0.8, d1=0.6, lens=60)


# ================================================================== 0:42.5 up
def j5a(sc):
    """Wide inside the glass elevator: BB in a bow tie by the glass, the city drops away below (pedestal-up feel)."""
    d = J.build_elevator(sc); rich_gold()
    city = d["city"]
    city.location = (0, 0, 0); city.keyframe_insert("location", frame=1)
    city.location = (0, 0, -40); city.keyframe_insert("location", frame=60)
    bb = build_bb(); J.bow_tie(bb)
    pose = dict(loc=(0.45, 1.0, 0), rot_z=160)
    bb.key(1, hands="hips", lids=0.2, **pose); bb.key(26, hands=((-0.2, -0.5, 1.05), (0.2, -0.5, 1.05)), **pose)   # straightens his bow tie
    bb.key(40, hands="hips", squash=1.04, mouth="smile"); bb.key(60, squash=1.0, mouth="smile")
    hero_rims(("BB",), center=(0.45, 1.0, 1.2), warm=900, cool=1200)
    cam = Cam(lens=16, fstop=8)
    cam.key(1, (-1.35, -1.05, 2.3), (0.5, 1.9, 0.9)); cam.key(60, (-1.3, -1.0, 2.25), (0.5, 1.9, 0.95))

def j5b(sc):
    """INS on the floor display: 10 ... 40 ... 88. Ding."""
    d = J.build_elevator(sc)
    show(d["disp"]["10"], [(1, 1), (12, 0)]); show(d["disp"]["40"], [(1, 0), (12, 1), (24, 0)]); show(d["disp"]["88"], [(1, 0), (24, 1)])
    cam = Cam(lens=60, fstop=2.8)
    cam.key(1, (1.32, -0.7, 1.5), (1.3, -1.27, 1.47)); cam.key(36, (1.31, -0.75, 1.5), (1.3, -1.27, 1.47))

# ================================================================== 0:46.5 the Sky Lounge (cold blue)
GUEST_SPOTS = [(2.2, 1.2, 0), (3.2, 2.0, 0), (1.4, 2.6, 0), (4.0, 0.9, 0), (2.6, 3.3, 0), (-3.6, 2.4, 0), (-2.4, 3.4, 0)]


def lounge(sc, n):
    d = J.build_lounge(sc); rich_gold()
    gs = J.guests(n=7, seed=12, spots=GUEST_SPOTS)
    for i, (g, hand, head) in enumerate(gs):
        g.rotation_euler = (0, 0, math.radians(150 + i * 23))          # each posing for their own phone
        for f in range(1, n + 1, 16 + i):
            g.location = (GUEST_SPOTS[i][0], GUEST_SPOTS[i][1], 0.02 if (f // (16 + i)) % 2 else 0.0); g.keyframe_insert("location", frame=f)
    d["guests"] = gs
    return d


def j6a(sc):
    """LA from inside the lounge: the gold doors open, BB stands in the doorway in awe under the chandeliers,
    then steps in. Slow DOLLY IN."""
    d = lounge(sc, 96)
    for sx, door in d["door"].items():
        x0 = door.location.x; door.keyframe_insert("location", frame=6)
        door.location.x = x0 + sx * 0.85; door.keyframe_insert("location", frame=26)
    bb = build_bb(); J.bow_tie(bb)
    bb.key(1, loc=(0.0, -5.6, 0), rot_z=0, hands="hips", lids=0.3, mouth="flat")
    bb.key(30, lids=0.0, pupil=0.065, gaze=(0, 0.06), mouth="smile")
    bb.key(40, squash=1.07, hands=((-0.75, -0.2, 1.4), (0.75, -0.2, 1.4)), lids=0.0, gaze=(0, 0.06)); bb.key(48, squash=1.0)
    walk(bb, 56, 96, (0.0, -5.6, 0), (0.0, -3.8, 0), 0, stride=9, hands="hips", lids=0.05, mouth="smile", gaze=(0.02, 0.05))
    hero_rims(("BB",), center=(0, -4.6, 1.2), warm=700, cool=1600)
    cam = Cam(lens=24, fstop=5.6)
    cam.key(1, (1.0, -0.6, 0.45), (0.0, -5.0, 1.9)); cam.key(96, (0.8, -1.6, 0.5), (0.0, -4.6, 1.85))

def j6b(sc):
    """Bird's-eye on the plate: one tiny dot of food on a giant plate. BB's glove pokes it."""
    d = lounge(sc, 96)
    tx, ty = 0.0, -1.2
    bb = build_bb(); J.bow_tie(bb); pose = dict(loc=(tx, ty - 1.0, 0), rot_z=180)
    bb.key(1, hands="hips", lean=14, lids=0.2, **pose)
    poke = ((-0.4, -0.4, 0.95), (0.05, -0.95, 0.9))
    bb.key(30, hands=poke, lean=22); bb.key(46, hands=((-0.4, -0.4, 0.95), (0.05, -0.85, 1.0))); bb.key(56, hands=poke)
    bb.key(80, hands="hips", lean=14); bb.key(96, hands="hips", lean=14)
    cam = Cam(lens=50, fstop=None)
    cam.key(1, (tx, ty + 0.2, 4.3), (tx, ty + 0.05, 0.8)); cam.key(96, (tx, ty + 0.2, 4.1), (tx, ty + 0.05, 0.8))

def j6c(sc):
    """Over BB's shoulder: every guest is busy with a selfie. He waves: 'Hello?' Nobody looks."""
    d = lounge(sc, 96)
    emit("flash", [(1, 0), (30, 0), (31, 40), (33, 0), (62, 0), (63, 40), (65, 0)])
    bb = build_bb(); J.bow_tie(bb); pose = dict(loc=(1.4, -2.2, 0), rot_z=150)
    bb.key(1, hands="hips", lids=0.2, mouth="smile", **pose)
    bb.key(20, hands="wave", mouth="smile"); bb.key(28, hands=((-0.66, -0.02, 0.70), (0.95, -0.12, 1.75))); bb.key(36, hands="wave"); bb.key(44, hands=((-0.66, -0.02, 0.70), (0.95, -0.12, 1.75)))
    bb.key(60, hands="hips", mouth="flat", lids=0.35); bb.key(96, hands="hips", mouth="flat", lids=0.4)
    hero_rims(("BB",), center=(1.4, -2.2, 1.2), warm=500, cool=1200)
    cam = Cam(lens=26, fstop=4)
    cam.key(1, (-1.6, -4.6, 2.4), (2.4, 1.6, 1.3)); cam.key(96, (-1.5, -4.3, 2.35), (2.4, 1.6, 1.3))


def j6d(sc):
    """MCU: BB laughs, alone. (Short.)"""
    d = lounge(sc, 24)
    bb = build_bb(); J.bow_tie(bb); pose = dict(loc=(1.4, -2.2, 0), rot_z=150)
    bb.key(1, happy=True, squash=1.06, hands=((-0.4, -0.45, 1.0), (0.4, -0.45, 1.0)), **pose)
    bb.key(6, squash=0.96); bb.key(12, squash=1.06); bb.key(18, squash=0.98); bb.key(24, squash=1.03, happy=True)
    hero_rims(("BB",), center=(1.4, -2.2, 1.2), warm=500, cool=1200)
    cam = Cam(lens=40, fstop=2.8)
    cam.key(1, (2.55, -0.2, 1.55), (1.4, -2.2, 1.45)); cam.key(24, (2.5, -0.3, 1.55), (1.4, -2.2, 1.45))


def j6e(sc):
    """REACTION: the whole room turns and stares. Silence."""
    d = lounge(sc, 24)
    for i, (g, hand, head) in enumerate(d["guests"]):
        x, y, _ = GUEST_SPOTS[i]
        r0 = g.rotation_euler.z; g.keyframe_insert("rotation_euler", frame=1)
        g.rotation_euler = (0, 0, math.atan2(1.4 - x, -(-2.2 - y))); g.keyframe_insert("rotation_euler", frame=5 + i)
        hand.keyframe_insert("location", frame=1); hand.location = (0.32, -0.1, hand.location.z - 0.45); hand.keyframe_insert("location", frame=6 + i)
    cam = Cam(lens=30, fstop=5.6)
    cam.key(1, (1.2, -2.9, 1.6), (2.4, 1.8, 1.5)); cam.key(24, (1.2, -2.85, 1.6), (2.4, 1.8, 1.5))


def j6f(sc):
    """HA wide, heavy NEGATIVE SPACE: BB alone at the giant cold window. Slow DOLLY OUT."""
    d = lounge(sc, 96)
    for i, (g, hand, head) in enumerate(d["guests"]):           # the guests have drifted to the far side of the room
        g.location = (-6.5 + (i % 3) * 0.9, -1.5 + (i // 3) * 1.1, 0)
        for f in range(1, 97, 16): g.keyframe_insert("location", frame=f)
    bb = build_bb(); J.bow_tie(bb); pose = dict(loc=(1.5, 7.1, 0), rot_z=180)
    bb.key(1, hands="down", lean=6, lids=0.5, mouth="flat", **pose); bb.key(96, hands="down", lean=8, lids=0.55, mouth="flat", **pose)
    hero_rims(("BB",), center=(1.5, 7.1, 1.2), warm=400, cool=900)
    cam = Cam(lens=22, fstop=8)
    cam.key(1, (-2.0, 2.8, 4.0), (1.5, 7.1, 0.8)); cam.key(96, (-3.2, 0.8, 4.2), (1.5, 7.1, 0.9))


def j7(sc):
    """POV down from Floor 88 (telephoto compression): the little warm cart far below. Pip, behind the counter,
    looks up and does the steam wave. Payoff of plant #1."""
    d = cart_scene(sc, "rain", 96); p = d["pip"]
    at = dict(loc=(0.1, CART.y + 1.45, SW), rot_z=180)                  # stepped out behind the cart, facing the tower
    pkey(p, 1, hand=(-0.25, -0.42, -0.1), lids=0.4, gaze=(0, -0.05), **at)
    pkey(p, 26, hand=(-0.25, -0.42, -0.1), lids=0.1, gaze=(0.0, 0.08), bob=0.03, **at)        # looks up
    pip_wave(p, 36, 90, lids=0.1, gaze=(0.0, 0.08), **at); pkey(p, 96, hand=(-0.36, -0.3, 0.36), lids=0.1, gaze=(0, 0.08), **at)
    hero_rims(("Pip",), center=(0.1, CART.y + 1.45, SW + 0.6), warm=2500, cool=1800, name="pip")
    for b in [o for o in bpy.data.objects if o.name.startswith("bld") and -7 < o.location.x < 12]:
        bpy.data.objects.remove(b)                                     # cheat the rooftops out of the sightline
    tgt = (0.1, CART.y + 1.2, SW + 0.6)
    cam = Cam(lens=150, fstop=None)
    cam.key(1, (2.0, 18.8, 40.0), tgt); cam.key(96, (2.0, 18.8, 39.6), tgt, lens=185)

def j8(sc):
    """CU: BB turns from the window, eyes change. Fast DOLLY IN. The decision."""
    d = lounge(sc, 48)
    bb = build_bb(); J.bow_tie(bb)
    bb.key(1, loc=(1.5, 7.1, 0), rot_z=180, hands="down", lids=0.5, mouth="flat")
    bb.key(14, rot_z=200, lids=0.3, gaze=(0.0, -0.06))
    bb.key(24, rot_z=330, lids=0.0, pupil=0.07, gaze=(0, 0), mouth="flat")                      # turns to us
    bb.key(34, rot_z=360, lids=0.05, mouth="smirk", hands="hips", squash=1.04); bb.key(48, rot_z=360, squash=1.0, mouth="smirk")
    hero_rims(("BB",), center=(1.5, 7.1, 1.2), warm=900, cool=1100)
    face = (1.5, 6.9, 1.55)
    cam = Cam(lens=32, fstop=2.8)
    cam.key(1, (1.4, 4.3, 1.55), face); cam.key(26, (1.4, 4.4, 1.55), face); cam.key(40, (1.45, 5.3, 1.55), face); cam.key(48, (1.45, 5.35, 1.55), face)


# ================================================================== 1:10.5 home
def j9(sc):
    """TRACKING / leading shot: BB runs back through the rain in his bow tie, the jar under his arm."""
    d = cart_scene(sc, "rain", 96, pip_at="seat"); pkey(d["pip"], 1)
    bb = build_bb(); J.bow_tie(bb)
    jar = J.coin_jar("jar", (0, 0, 0), fill=8); jar["root"].parent = bb.hands[0]; jar["root"].location = (0, -0.05, -0.36)
    run = ((-0.45, -0.35, 1.05), (0.7, 0.1, 1.0))
    walk(bb, 1, 96, (-10.0, BB_WALK_Y, SW), (-2.2, BB_WALK_Y, SW), 90, stride=5, lift=0.2, lean=10, mouth="smile", lids=0.05, hands=run)
    hero_rims(("BB", "jar"), center=(-6, BB_WALK_Y, 1.2), warm=1500, cool=1100)
    cam = Cam(lens=32, fstop=4)
    cam.key(1, (-8.6, -1.6, 1.3), (-9.6, BB_WALK_Y, 1.3)); cam.key(96, (-1.4, -1.6, 1.3), (-2.4, BB_WALK_Y, 1.3))


def j10(sc):
    """Two-shot, warm, 180-degree rule (BB left, Pip right): BB takes his stool, Pip slides him a bowl,
    the last coins in the jar go into the tip box. They laugh."""
    d = cart_scene(sc, "rain", 144, pip_at="seat"); p = d["pip"]
    bx, by, bz = BB_SEAT["loc"]
    pbowl = J.bowl("pipbowl", (0, 0, 0)); bbowl = J.bowl("bbbowl", (0, 0, 0))
    # Pip: eating, sees him, steam wave, hands him the bowl, then eats and laughs
    pkey(p, 1, hand=(-0.15, -0.5, -0.05), lids=0.45, gaze=(-0.05, -0.05), rot_z=-30)
    pkey(p, 16, hand=(-0.15, -0.5, -0.05), lids=0.1, gaze=(-0.08, 0.0), rot_z=-40)
    pip_wave(p, 20, 38, happy=True, rot_z=-40)
    pkey(p, 46, hand=(-0.45, -0.55, 0.05), lids=0.1, gaze=(-0.08, -0.02), rot_z=-45)          # offers the bowl
    pkey(p, 60, hand=(-0.15, -0.5, -0.05), happy=True, rot_z=-35)
    for f0 in (100, 122):
        pkey(p, f0, hand=(-0.05, -0.45, 0.05), happy=True, bob=0.05, rot_z=-35); pkey(p, f0 + 10, hand=(-0.15, -0.5, -0.05), happy=True, bob=0.0, rot_z=-35)
    pkey(p, 144, hand=(-0.15, -0.5, -0.05), happy=True, rot_z=-35)
    sc.frame_set(1)
    pbowl["root"].location = (PIP_SEAT[0] - 0.25, PIP_SEAT[1] - 0.05, SW + 0.62); pbowl["root"].keyframe_insert("location", frame=1)
    follow(sc, bbowl["root"], p.hand_r, 1, 50, off=(0, -0.06, -0.12))
    # BB: arrives from the left, sits, takes the bowl, pours the jar into the tip box, eats, laughs
    bb = build_bb(); J.bow_tie(bb)
    jar = J.coin_jar("jar", (0, 0, 0), fill=8); jar["root"].parent = bb.hands[0]; jar["root"].location = (0, -0.05, -0.36)
    walk(bb, 1, 26, (-2.4, by, SW), (bx, by, SW), 90, stride=6, lift=0.15, lean=6, mouth="smile", lids=0.1,
         hands=((-0.45, -0.35, 1.05), (0.66, -0.05, 0.6)))
    seat = dict(BB_SEAT); seat_rot = 35
    bb.key(34, rot_z=seat_rot, hands=((-0.45, -0.35, 1.05), (0.66, -0.05, 0.6)), mouth="smile", lids=0.1, **seat)
    take = ((-0.45, -0.35, 1.05), (0.45, -0.55, 0.9))
    bb.key(50, hands=take, mouth="smile", lids=0.05); bb.key(58, hands=((-0.45, -0.35, 1.05), (0.3, -0.5, 0.95)), happy=True)
    # pour: left hand (jar) out over the tip box and tilt
    pour = ((-0.05, -0.75, 1.05), (0.3, -0.5, 0.95))
    bb.key(68, hands=pour, happy=False, lids=0.15, gaze=(-0.03, -0.06)); bb.key(92, hands=pour); bb.key(102, hands=((-0.45, -0.35, 1.05), (0.3, -0.5, 0.95)), happy=True)
    jr = jar["root"]; jr.keyframe_insert("rotation_euler", frame=70)
    jr.rotation_euler = (0, math.radians(-110), 0); jr.keyframe_insert("rotation_euler", frame=78); jr.keyframe_insert("rotation_euler", frame=92)
    jr.rotation_euler = (0, 0, 0); jr.keyframe_insert("rotation_euler", frame=100)
    J.key_fill(jar, [(1, 8), (79, 5), (83, 2), (87, 0)])
    sc.frame_set(80); tip = bpy.data.objects["tipbox"].matrix_world.translation.copy() + Vector((0, 0, 0.17))
    rnd = random.Random(4)
    for k in range(8):
        f0 = 78 + k; c = coin(f"pour{k}", r=0.035)
        sc.frame_set(f0); src = jar["root"].matrix_world.translation.copy() + Vector((0, 0, 0.1))
        c.location = (0, 0, -5); c.keyframe_insert("location", frame=1); c.keyframe_insert("location", frame=f0 - 1)
        c.location = src; c.keyframe_insert("location", frame=f0)
        c.location = tip + Vector((rnd.uniform(-0.04, 0.04), 0, 0)); c.rotation_euler = (math.radians(rnd.uniform(60, 120)), 0, rnd.uniform(0, 3))
        c.keyframe_insert("location", frame=f0 + 7); c.keyframe_insert("rotation_euler", frame=f0 + 7)
        c.location = (0, 0, -5); c.keyframe_insert("location", frame=f0 + 8)
    rich_gold()
    # bowl: from Pip's hand into BB's right hand at 50
    follow(sc, bbowl["root"], bb.hands[1], 51, 144, off=(0, -0.08, -0.14))
    eat = ((-0.45, -0.35, 1.05), (0.15, -0.55, 1.2))
    for f0 in (108, 128):
        bb.key(f0, hands=eat, happy=True, squash=1.04); bb.key(f0 + 10, hands=((-0.45, -0.35, 1.05), (0.3, -0.5, 0.95)), happy=True, squash=1.0)
    bb.key(144, happy=True, squash=1.02)
    hero_rims(("BB", "jar"), center=(bx, by, 1.0), warm=1400, cool=900)
    hero_rims(("Pip",), center=PIP_SEAT, warm=900, cool=700, name="pip")
    cam = Cam(lens=30, fstop=4)
    cam.key(1, (0.0, -1.6, 1.45), (0.0, by + 0.3, 0.95)); cam.key(144, (0.0, -1.0, 1.4), (0.0, by + 0.3, 0.95))


def j11(sc):
    """The mirror of j1: same EWS, now BB laughing on his stool, his back to the billboard. PED UP to the dark Sky Lounge."""
    d = cart_scene(sc, "rain", 120, pip_at="seat", lounge_lit=False); p = d["pip"]
    pbowl = J.bowl("pipbowl", (0, 0, 0)); bbowl = J.bowl("bbbowl", (0, 0, 0))
    for f in range(1, 121, 16): pkey(p, f, hand=(-0.15, -0.5, -0.05), happy=True, bob=0.04 if (f // 16) % 2 else 0.0, rot_z=-35)
    follow(sc, pbowl["root"], p.hand_r, 1, 120, off=(0, -0.06, -0.12), step=4)
    bb = build_bb(); J.bow_tie(bb)
    for f in range(1, 121, 12):
        bb.key(f, rot_z=35, hands=((-0.45, -0.35, 1.05), (0.3, -0.5, 0.95)), happy=True, squash=1.05 if (f // 12) % 2 else 0.98, **BB_SEAT)
    follow(sc, bbowl["root"], bb.hands[1], 1, 120, off=(0, -0.08, -0.14), step=4)
    hero_rims(("BB",), center=BB_SEAT["loc"], warm=1400, cool=900)
    hero_rims(("Pip",), center=PIP_SEAT, warm=900, cool=700, name="pip")
    cam = Cam(lens=30, fstop=8)
    cam.key(1, (-0.2, -6.0, 1.9), (-0.3, 3.9, 1.3)); cam.key(70, (0.6, -7.8, 5.0), (3.0, 12.0, 14.0))
    cam.key(120, (1.5, -9.0, 9.0), (5.5, 24.0, 52.0))


# ------------------------------------------------------------------ render
def snap_toggles():
    """bpy in background ignores the 'new keys are CONSTANT' pref, so on/off scale keys (mouths, eyes, coins, floor
    numbers) would morph. Any scale curve whose keys are only 0 or one other value is a toggle: make it snap."""
    for a in bpy.data.actions:
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path != "scale": continue
                        vals = {round(k.co[1], 4) for k in fc.keyframe_points} - {0.0}
                        if len(vals) <= 1:
                            for k in fc.keyframe_points: k.interpolation = "CONSTANT"


def render(name, out):
    sc = fresh(); n = SHOTS[name]; sc.frame_start, sc.frame_end = 1, n
    globals()[name](sc); snap_toggles()
    if os.environ.get("DRAFT"):
        sc.render.resolution_x, sc.render.resolution_y = 480, 270; sc.cycles.samples = 6
    d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
    step = int(os.environ.get("STEP", "1"))
    frames = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else list(range(1, n + 1, step))
    if os.environ.get("CHECK"): frames = [1, n // 2, n]
    for f in frames:
        f = min(f, n)
        p = os.path.join(d, f"f{f:04d}.png")
        if os.path.exists(p) and not os.environ.get("FORCE"): continue
        t = time.time(); sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print(f"FRAME {name} {f}/{n} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    out = sys.argv[1]
    for nm in sys.argv[2:]: render(nm, out)
