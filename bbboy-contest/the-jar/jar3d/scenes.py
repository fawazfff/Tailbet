"""The Jar v2: one approval still per story segment (SPEC_v2, timing from out/timeline.json).
Usage: python scenes.py OUT.png N      (N = 1..20; env DRAFT=1 for 960x540, SAMPLES=n)
Every shot: build the place, stage the cast, nudge anyone passing through anything (clearance.py), check BB faces the
camera (never his back), then render."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy
from mathutils import Vector
from sets import fresh, light, Cam
import places as P
import cast2 as C
import clearance
from toon2 import umbrella, sph, torus, capsule
from model import mat
from model import build_bb
from jarsets import bow_tie

out, N = sys.argv[1], int(sys.argv[2])
sc = fresh()
sc.cycles.samples = int(os.environ.get("SAMPLES", 64))
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if not os.environ.get("DRAFT") else (960, 540)
if os.environ.get("RES"): sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["RES"].split("x"))
sc.view_settings.look = "AgX - Medium High Contrast"
sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 0

CART = (-2.2, 7.0, 0); CART_RZ = 90     # customer side (local -Y) faces the street (+X)


def cam(loc, tgt, lens=32, fstop=2.8, focus=None):
    c = Cam(lens=lens, fstop=fstop); c.o.location = loc; c.t.location = tgt
    if focus is not None:
        c.o.data.dof.focus_object = None; c.o.data.dof.focus_distance = focus
    return c


def W(root, local):
    """cart-local point -> world (after the cart's transform)"""
    bpy.context.view_layer.update(); return tuple(root.matrix_world @ Vector(local))


def bb_at(loc, look_at, extra=0.0, **pose):
    bb = build_bb("BB"); bb.apply(loc=loc, rot_z=P.face(loc[:2], look_at[:2]) + extra, **pose); return bb


def toon_at(fn, loc, look_at, extra=0.0, **pose):
    t = fn(); t.apply(loc=loc, rot_z=P.face(loc[:2], look_at[:2]) + extra, **pose); return t


def shades(bb):
    """BB's summer sunglasses: two dark lenses over his eyes + a gold bridge (torso space)."""
    lens_m = mat("shade_lens", (0.02, 0.02, 0.025), rough=0.05, coat=1.0)
    eyes = [o for o in bb.torso.children_recursive if o.name.startswith("BB_eye")]
    for e in eyes:
        x, y, z = e.location
        sph("BB_shade", 0.2, (x, y - 0.03, z), (1.05, 0.25, 0.8), lens_m, bb.torso)
    if len(eyes) == 2:
        a, b = eyes[0].location, eyes[1].location
        capsule("BB_shade_bridge", (a.x, a.y - 0.05, a.z + 0.06), (b.x, b.y - 0.05, b.z + 0.06), 0.015, P.gold_mat(), bb.torso)


def scarf_bb(bb):
    torus("BB_scarf", 0.47, 0.07, (0, -0.02, 0.06), mat("bb_scarf", (0.6, 0.04, 0.05), rough=0.8), bb.torso, scale=(1.05, 0.85, 1))


def hold_jar(bb, fill=0.5, hand=1):
    j = P.coin_jar("BB_jar", (0, -0.05, 0.05), fill=fill, parent=bb.hands[hand]); return j


def pip_behind(C_, lx, look, **pose):
    """Pip stands on a little wooden step behind the cart (a kid: the counter would hide him)."""
    p = W(C_, (lx, 0.95, 0))
    P.box("pip_step", (0.55, 0.45, 0.38), (p[0], p[1], 0.19), mat("step_wood", (0.4, 0.22, 0.09), rough=0.6), bevel=0.01)
    return toon_at(C.pip, (p[0], p[1], 0.38), look, **pose)


def market(mood="night"):
    m = P.night_market()
    cart = P.noodle_cart(CART, rot_z=CART_RZ, snow=(mood == "snow"))
    if mood == "summer":
        w = bpy.context.scene.world.node_tree.nodes
        light("summer_sun", "SUN", (1.5, 6, 30), 6.0, color=(1.0, 0.85, 0.6), target=(0, 8, 0))
        light("summer_sky", "AREA", (0.5, 8, 9), 9000, color=(1.0, 0.9, 0.72), size=14, target=(0, 8, 0))   # bright daylight bounce in the street
        nt = bpy.context.scene.world.node_tree
        for n in list(nt.nodes):
            if n.type == "BACKGROUND":
                for l in list(n.inputs["Color"].links): nt.links.remove(l)
                n.inputs["Color"].default_value = (0.42, 0.62, 0.95, 1); n.inputs["Strength"].default_value = 1.6
    if mood == "snow":
        snowm = mat("snow", (0.85, 0.88, 0.95), rough=0.6)
        P.box("snow_ground_cover", (9, 60, 0.04), (0, 20, 0.02), snowm, bevel=0)
        rnd = random.Random(4); flake = mat("flake", (1, 1, 1), rough=0.5)
        for k in range(260):
            sph("snowflake", rnd.uniform(0.012, 0.025), (rnd.uniform(-4, 4), rnd.uniform(1, 16), rnd.uniform(0.3, 5)), (1, 1, 1), flake, None, seg=6, rings=4)
    if mood == "rain":
        rnd = random.Random(2); drop = P.emit("raindrop", (0.55, 0.6, 0.7), 0.6)
        for k in range(320):
            x, y, z = rnd.uniform(-4, 1.8), rnd.uniform(5.5, 18), rnd.uniform(0.2, 5)
            capsule("rainstreak", (x, y, z), (x + 0.015, y, z - 0.3), 0.006, drop, None)
    return m, cart


def tower_top():
    zs = [o.matrix_world.translation.z + o.dimensions.z / 2 for o in bpy.data.objects if "tower" in o.name.lower() or "spire" in o.name.lower() or "crown" in o.name.lower()]
    ys = [o.matrix_world.translation.y for o in bpy.data.objects if "tower" in o.name.lower()]
    return (max(zs) if zs else 120.0), (sum(ys) / len(ys) if ys else 196.0)


# ------------------------------------------------------------------ the 20 segments
if N == 1:      # tilt down from the gold crown through rain
    market("rain"); zt, yt = tower_top()
    cam((0.0, -6.0, 1.6), (0.0, yt, zt * 0.82), lens=55, fstop=8)
elif N == 2:    # crane down past lanterns into the market, landing on the cart
    m, cart = market()
    C_ = cart["root"]; pip = toon_at(C.pip, W(C_, (0, 1.05, 0)), (2, -1, 0), hands="front", mouth="smile")
    bb = bb_at(W(C_, (0.6, -1.3, 0)), (1.5, -3, 0), hands="hold", mouth="smile")
    cam((1.2, -3.0, 7.5), (-1.6, 7.0, 1.0), lens=24, fstop=5.6)
elif N == 3:    # Pip tosses noodles (flame), BB hands a bowl to grandma
    m, cart = market(); C_ = cart["root"]; CAM = (2.6, 3.6, 1.5)
    pip = pip_behind(C_, -0.5, CAM, hands="up", mouth="open", brows=0.5)
    bb = bb_at(W(C_, (0.75, -1.25, 0)), CAM, -35, hands="hold", mouth="smile")
    g = toon_at(C.grandma, W(C_, (1.9, -1.7, 0)), W(C_, (0.75, -1.25, 0)), hands="front", mouth="smile")
    cam(CAM, W(C_, (0.3, -0.6, 1.25)), lens=30, fstop=3.5)
elif N == 4:    # BB pauses and looks up: gold light in his eyes
    m, cart = market(); C_ = cart["root"]; CAM = (2.0, 4.4, 0.7)
    bb = bb_at(W(C_, (0.6, -1.3, 0)), CAM, 20, hands="down", mouth="open", lean=-8, lids=0.0, gaze=(0.01, 0.06))
    light("tower_glow", "AREA", (0.6, 12, 4), 150, color=(1.0, 0.75, 0.35), size=2, target=W(C_, (0.6, -1.3, 1.5)))
    cam(CAM, W(C_, (0.6, -1.3, 1.35)), lens=30, fstop=2.2)
elif N == 5:    # attic desk: label on the jar, the first coin
    P.attic(); desk = bpy.data.objects["desk"]
    jar = bpy.data.objects["jar"]; jw = jar.matrix_world.translation
    CAM = (jw.x + 0.05, jw.y - 1.75, 1.05)
    bb = bb_at((jw.x - 0.8, jw.y - 0.3, 0), CAM, 10, hands=((-0.4, -0.2, 0.8), (0.55, -0.35, 1.25)), mouth="smile", lids=0.1)
    light("bb_face_fill", "AREA", (jw.x - 0.2, jw.y - 1.4, 1.6), 25, color=(1.0, 0.8, 0.6), size=0.8, target=(jw.x - 0.8, jw.y - 0.3, 1.5))
    cam(CAM, (jw.x - 0.35, jw.y - 0.1, 1.05), lens=26, fstop=2.8)
elif N == 6:    # BB at the round window, jar beside him, the tower far off
    P.attic(); win = bpy.data.objects["attic_window"].matrix_world.translation
    bb = bb_at((win.x + 0.5, win.y - 0.95, 0), (win.x - 1.4, win.y - 3.8, 0), -50, hands="down", mouth="flat", lids=0.3)
    P.coin_jar("jar2", (win.x - 0.35, win.y - 0.35, 0.0), fill=0.35)
    light("bb_face_fill", "AREA", (win.x - 0.9, win.y - 2.6, 1.8), 30, color=(1.0, 0.8, 0.6), size=1.0, target=(win.x + 0.5, win.y - 0.95, 1.5))
    cam((win.x - 1.4, win.y - 3.8, 1.4), (win.x + 0.15, win.y - 0.2, 1.3), lens=24, fstop=4)
elif N in (7, 8, 9):  # the seasons, locked frame at the cart
    mood = {7: "rain", 8: "summer", 9: "snow"}[N]
    m, cart = market(mood); C_ = cart["root"]; CAM = (3.4, 3.6, 1.45)
    pip = pip_behind(C_, -0.95, W(C_, (0.6, -1.3, 0)), hands="hold", mouth="open", brows=0.6)
    bb = bb_at(W(C_, (0.6, -1.35, 0)), CAM, -20, hands=((-0.5, -0.1, 0.9), (0.75, 0.0, 1.25)), mouth="smile" if N == 7 else "open")
    P.coin_jar("jar_counter", W(C_, (0.05, -0.5, 1.085)), fill={7: 0.3, 8: 0.6, 9: 0.95}[N])
    if N == 7:
        u = umbrella(bb.hands[1], (0.12, 0.35, 0.75), loc=(0.0, 0.0, 0.0)); u.rotation_euler = (0, math.radians(-22), 0)
    if N == 8: shades(bb)
    if N == 9:
        scarf_bb(bb); P.steam("bowl_steam", W(C_, (-0.3, -0.45, 1.1)), h=0.6, r=0.15)
    cam(CAM, W(C_, (0.3, -0.6, 1.2)), lens=28, fstop=4)
elif N == 10:   # foot of the red carpet: BB in his bow tie with the jar, doorman bows
    P.hotel_entrance(); CAM = (4.2, -11.5, 1.0)
    d = toon_at(C.doorman, (-1.6, -2.4, 0), (0.3, -5.0), hands="bow", mouth="open")
    bb = bb_at((0.9, -5.2, 0), CAM, 30, hands="hold", mouth="smile", lids=0.0); bow_tie(bb); hold_jar(bb, 1.0, 0)
    cam(CAM, (-0.2, -2.6, 2.2), lens=24, fstop=4)
elif N == 11:   # glass elevator, camera facing BB: grinning, city falling away
    P.glass_elevator(); CAM = (-3.0, -2.2, 1.6)
    bb = bb_at((-0.2, -0.1, 0), CAM, hands=((-0.3, -0.5, 1.0), (0.28, -0.45, 1.1)), mouth="smile", lids=0.0); bow_tie(bb)
    light("bb_fill", "AREA", (-2.2, -1.6, 1.8), 600, color=(1.0, 0.86, 0.7), size=1.5, target=(-0.2, -0.1, 1.2))
    cam(CAM, (-0.2, -0.1, 1.15), lens=35, fstop=2.8)
elif N in (12, 13, 14, 15):
    P.sky_lounge(); CAM = {12: (6.6, -5.6, 1.35), 13: (6.4, -4.9, 1.5), 14: (6.4, -5.2, 1.4), 15: (-4.6, -4.4, 1.6)}[N]
    BB = {12: (3.6, -2.6, 0), 13: (4.0, -0.8, 0), 14: (4.0, -0.8, 0), 15: (-7.0, 2.4, 0)}[N]
    bbpose = {12: dict(hands="out", mouth="open", lids=0.0), 13: dict(hands="wave", mouth="open", lids=0.0),
              14: dict(hands="up", mouth="open", lids=0.0, lean=-8), 15: dict(hands="down", mouth="flat", lids=0.45)}[N]
    bb = bb_at(BB, CAM, {12: -15, 13: -10, 14: 0, 15: -40}[N], **bbpose); bow_tie(bb)
    stare = N == 14; GUESTS = []
    def guest(fn, loc, away_extra, **pose):
        tgt = BB if stare else (2 * loc[0] - BB[0], 2 * loc[1] - BB[1])   # 13: turned away; 14: all stare at BB
        t = toon_at(fn, loc, tgt, 0 if stare else away_extra, **pose); GUESTS.append(t); return t
    guest(C.selfie_woman, (-0.6, 0.6, 0), 0, hands="phone", mouth="smug")
    guest(C.snob_man, (0.9, -0.8, 0), 0, hands="glass", mouth="smug", head=(0, -6), lids=0.35)
    guest(C.sequin_woman, (0.6, 0.6, 0), 0, hands="glass", mouth="flat" if stare else "smug", lids=0.3)
    guest(C.phone_man, (-2.1, -3.7, 0), 0, hands="phone", mouth="flat")
    guest(C.shades_man, (4.45, 2.35, 0), 0, hands="cross", mouth="flat")
    guest(C.pearl_lady, (-5.6, 1.2, 0) if N != 15 else (-2.6, 2.2, 0), 0, mouth="flat" if stare else "smug", head=(0, -8), lids=0.4)
    toon_at(C.bartender, (6.9, 0.9, 0), BB, hands="front", mouth="flat")
    if N == 13:
        P.box("tiny_dish", (0.12, 0.12, 0.012), (3.1, -1.2, 0.75), mat("dish_white", (0.95, 0.95, 0.93), rough=0.2, coat=1), bevel=0.004)
    tgt = {12: (-1.0, 0.6, 1.25), 13: (2.2, 0.4, 1.3), 14: (2.6, 0.2, 1.3), 15: (-7.0, 2.4, 1.2)}[N]
    cam(CAM, tgt, lens={12: 20, 13: 22, 14: 26, 15: 35}[N], fstop=4)
elif N == 16:   # POV from floor 88: far below, among the market lights, the one little light he knows
    m, cart = market(); C_ = cart["root"]
    pip = pip_behind(C_, -0.3, (2, -1, 0), hands="hold", mouth="smile")
    light("cart_beacon", "POINT", W(C_, (0.0, -0.3, 2.4)), 2600, color=(1.0, 0.62, 0.3), size=0.6)
    cam((14.0, -16.0, 75.0), W(C_, (0.0, -0.2, 1.0)), lens=60, fstop=16)
elif N == 17:   # the run down the wet street, jar under his arm (side track)
    m, cart = market("rain"); CAM = (2.6, 6.6, 0.95)
    bb = bb_at((0.2, 10.5, 0), (1.2, 4, 0), 0, hands=((-0.6, -0.4, 1.2), (0.7, 0.3, 0.7)), mouth="open", lean=7,
               feet=((-0.3, -0.35, 0.12), (0.34, 0.32, 0)), lids=0.0)
    hold_jar(bb, 1.0, 0)
    cam(CAM, (0.2, 10.5, 1.05), lens=26, fstop=2.8)
elif N in (18, 19):  # reunion at the cart; side by side slurping
    m, cart = market("snow" if N == 19 else "night"); C_ = cart["root"]; CAM = (3.6, 4.4, 1.35)
    st = cart["stools"]; bpy.context.view_layer.update()
    s0 = st[0].matrix_world.translation; s1 = st[-1].matrix_world.translation
    if N == 18:
        pip = pip_behind(C_, -0.95, CAM, hands="up", mouth="open", brows=0.6)
        bb = bb_at((s1.x, s1.y, 0.0), CAM, -10, hands=((-0.35, -0.5, 0.8), (0.4, -0.5, 0.9)), mouth="smile", lids=0.0, crouch=0.1)
        hold_jar(bb, 1.0, 1)
    else:
        pip = toon_at(C.pip, (s0.x, s0.y, 0), CAM, 20, hands="hold", mouth="smile", lids=0.4)
        bb = bb_at((s1.x, s1.y, 0), CAM, -20, hands="hold", mouth="smile", lids=0.0, happy=True)
        for k, s in enumerate((s0, s1)):
            P.steam(f"slurp_steam{k}", (s.x, s.y + 0.2, 1.25), h=0.5, r=0.12)
    cam(CAM, W(C_, (0.2, -0.9, 1.1)), lens=28, fstop=3.5)
elif N == 20:   # crane up from the two friends at the cart, past the lanterns, to the cold gold tower
    m, cart = market("snow"); C_ = cart["root"]; zt, yt = tower_top(); CAM = (2.4, 3.2, 1.5)
    st = cart["stools"]; bpy.context.view_layer.update()
    s0 = st[0].matrix_world.translation; s1 = st[-1].matrix_world.translation
    pip = toon_at(C.pip, (s0.x, s0.y, 0), CAM, 20, hands="hold", mouth="smile", lids=0.4)
    bb = bb_at((s1.x, s1.y, 0), CAM, -20, hands="hold", mouth="smile", lids=0.0, happy=True); scarf_bb(bb)
    cam(CAM, W(C_, (0.0, -0.9, 1.1)), lens=24, fstop=5.6)

bpy.context.view_layer.update()
print("nudged:", clearance.resolve(), flush=True)
if os.environ.get("ANIM"):
    import anim; anim.run(N, globals()); raise SystemExit(0)
hits = clearance.check(); print(clearance.report(hits), flush=True)
# BB's face must point at the camera's side (never his back): angle between his facing and the camera < 100 deg
bbr = bpy.data.objects.get("BB")
if bbr:
    c = bpy.data.objects["cam"].matrix_world.translation; p = bbr.matrix_world.translation
    fwd = bbr.matrix_world.to_3x3() @ Vector((0, -1, 0)); to_c = (c - p); to_c.z = 0; fwd.z = 0
    ang = math.degrees(fwd.angle(to_c)) if to_c.length > 1e-3 else 0
    print(f"BB faces camera within {ang:.0f} deg", "OK" if ang < 75 else "<-- BACK TO CAMERA", flush=True)
if os.environ.get("DBG"): exec(open(os.environ["DBG"]).read())
if os.environ.get("CHECK"): raise SystemExit(0)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA": o.visible_camera = False
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out)
