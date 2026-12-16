"""Approval stills for the v2 places. Usage: python stills.py OUT.png SHOT   (env DRAFT=1, SAMPLES=n)"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy
from sets import fresh, light, Cam
import places as P

out, shot = sys.argv[1], sys.argv[2]
sc = fresh()
sc.cycles.samples = int(os.environ.get("SAMPLES", 64))
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if not os.environ.get("DRAFT") else (960, 540)
sc.view_settings.look = "AgX - Medium High Contrast"
sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 0

def people(spots):
    import cast2 as C
    out = []
    for fn, loc, rz, pose in spots:
        t = fn(); t.apply(loc=loc, rot_z=rz, **pose); out.append(t)
    return out

if shot == "market":
    P.night_market()
    import cast2 as C
    people([(C.grandma, (-1.7, 6.0, 0), -15, dict(hands=((-0.46, -0.04, 0.56), (0.42, -0.1, 1.25)))),
            (C.couple_woman, (0.9, 10.0, 0), 75, dict(mouth="open", head=(-20, 0))), (C.couple_man, (1.8, 10.0, 0), -100, dict(head=(20, 0))),
            (C.office_worker, (-0.5, 14.0, 0), 10, dict(hands="phone", head=(0, 10))), (C.balloon_kid, (0.4, 4.6, 0), 25, dict(mouth="open", brows=0.5)),
            (C.rider, (2.3, 18.0, 0), 160, {})])
    cam = Cam(lens=24, fstop=2.8)
    cam.o.location = (0.6, -3.5, 1.45); cam.t.location = (0, 6, 2.6)
    bpy.data.cameras["cam"].dof.focus_distance = 9.5; cam.o.data.dof.focus_object = None
elif shot == "cart":
    mk = P.night_market()
    import cast2 as C
    from model import build_bb
    cart = P.noodle_cart((-2.4, 7.0, 0), rot_z=-90)      # customer side faces +X (the street)
    CAM = (2.0, 1.6)
    pip = C.pip(); pip.apply(loc=(-3.2, 7.4, 0), rot_z=P.face((-3.2, 7.4), CAM) - 15, hands="wave", mouth="open", brows=0.5)
    bb = build_bb("BB"); bb.apply(loc=(-0.5, 7.9, 0), rot_z=P.face((-0.5, 7.9), CAM) - 25, hands="hips", mouth="smile", lids=0.15)
    people([(C.couple_woman, (0.9, 10.8, 0), 200, dict(hands="front")), (C.grandma, (1.5, 12.0, 0), -10, dict(hands=((-0.46, -0.04, 0.56), (0.42, -0.1, 1.25)))),
            (C.balloon_kid, (1.0, 13.5, 0), 20, dict(mouth="open"))])
    cam = Cam(lens=32, fstop=2.4)
    cam.o.location = (2.0, 1.6, 1.5); cam.t.location = (-1.8, 7.0, 1.4)
elif shot == "attic":
    a = P.attic()
    from model import build_bb
    bb = build_bb("BB"); bb.apply(loc=(-0.25, 0.75, 0), rot_z=P.face((-0.25, 0.75), (-0.6, -2.2)) - 15, hands="hold", mouth="smile", lids=0.2)
    cam = Cam(lens=22, fstop=4)
    cam.o.location = (-0.9, -2.2, 1.5); cam.t.location = (0.45, 1.4, 1.05)
elif shot == "entrance":
    e = P.hotel_entrance()
    import cast2 as C
    from model import build_bb
    d = C.doorman(); d.apply(loc=(-1.6, -2.4, 0), rot_z=P.face((-1.6, -2.4), (0.3, -5.0)), hands="bow", mouth="open")
    bb = build_bb("BB"); bb.apply(loc=(1.2, -4.6, 0), rot_z=P.face((1.2, -4.6), (4.2, -11.5)) + 40, hands="hips", mouth="open", lids=0.0)
    cam = Cam(lens=26, fstop=4)
    cam.o.location = (4.2, -11.5, 1.4); cam.t.location = (-0.3, -2.0, 2.4)
elif shot == "elevator":
    el = P.glass_elevator()
    from model import build_bb
    bb = build_bb("BB"); bb.apply(loc=(-0.2, -0.1, 0), rot_z=P.face((-0.2, -0.1), (-6.5, -3.2)) + 25, hands="up", mouth="open", lids=0.0)
    cam = Cam(lens=24, fstop=5)
    cam.o.location = (-6.5, -3.2, 3.3); cam.t.location = (0.0, 0.0, 0.9)
    from sets import light
    f = light("bb_fill", "AREA", (-3.2, -2.0, 2.2), 900, color=(1.0, 0.86, 0.7), size=2.0)
    import mathutils
    f.rotation_euler = (mathutils.Vector((0.0, 0.0, 1.0)) - f.location).to_track_quat("-Z", "Y").to_euler()
elif shot == "lounge":
    lg = P.sky_lounge()
    import cast2 as C
    from model import build_bb
    CAM = (6.6, -5.6)
    def at(fn, loc, extra=0, **pose):
        t = fn(); t.apply(loc=loc, rot_z=P.face(loc[:2], CAM) + extra, **pose); return t
    at(C.selfie_woman, (-0.6, 0.6, 0), 70, hands="phone", mouth="smug")
    at(C.snob_man, (1.4, -0.4, 0), -60, hands="glass", mouth="smug", head=(0, -6), lids=0.35, brows=0.6)
    at(C.sequin_woman, (0.6, 0.1, 0), 55, hands="glass", mouth="smug", lids=0.3)
    at(C.phone_man, (-2.0, -3.6, 0), 40, hands="phone", mouth="flat")
    at(C.shades_man, (4.6, 2.2, 0), -30, hands="cross", mouth="smug")
    at(C.pearl_lady, (-5.6, 1.2, 0), 20, mouth="smug", head=(0, -8), lids=0.4, brows=0.7)
    at(C.bartender, (7.0, 0.8, 0), 0, hands="front")
    bb = build_bb("BB"); bb.apply(loc=(4.4, -3.2, 0), rot_z=P.face((4.4, -3.2), CAM) - 20, hands="hips", mouth="open", lids=0.0)
    cam = Cam(lens=20, fstop=5.6)
    cam.o.location = (6.6, -5.6, 1.7); cam.t.location = (-1.0, 0.6, 1.5)
elif shot == "market_up":
    P.night_market()
    cam = Cam(lens=20)
    cam.o.location = (0.0, -4, 1.2); cam.t.location = (0, 30, 12)
bpy.context.view_layer.update()
import os, clearance
print("nudged:", clearance.resolve(), flush=True)
_hits = clearance.check()
print(clearance.report(_hits), flush=True)
if os.environ.get("CHECK"):
    raise SystemExit(0)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA": o.visible_camera = False
sc.render.filepath = out
print("render start", flush=True)
bpy.ops.render.render(write_still=True)
print("WROTE", out)
