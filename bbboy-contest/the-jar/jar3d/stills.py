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
    bb = build_bb("BB"); bb.apply(loc=(0.6, 1.0, 0), rot_z=P.face((0.6, 1.0), (-0.6, -2.2)) + 40, hands="hold", mouth="smile", lids=0.2)
    cam = Cam(lens=22, fstop=4)
    cam.o.location = (-0.6, -2.2, 1.45); cam.t.location = (0.3, 1.6, 1.15)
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
    cam.o.location = (-6.5, -3.2, 2.6); cam.t.location = (0.0, 0.0, 1.0)
elif shot == "lounge":
    lg = P.sky_lounge()
    import cast2 as C
    from model import build_bb
    people([(C.selfie_woman, (-4.6, -1.2, 0), 70, dict(hands="phone", mouth="smug")), (C.snob_man, (-1.0, -1.6, 0), 200, dict(hands="glass", mouth="smug", head=(0, -6), lids=0.35, brows=0.6)),
            (C.sequin_woman, (-0.2, -1.0, 0), 140, dict(hands="glass", mouth="smug", lids=0.3)), (C.phone_man, (-3.0, 1.6, 0), 30, dict(hands="phone", mouth="flat")),
            (C.shades_man, (2.2, 2.0, 0), -20, dict(hands="cross", mouth="smug")), (C.pearl_lady, (-5.6, 2.2, 0), 120, dict(mouth="smug", head=(0, -8), lids=0.4, brows=0.7)),
            (C.bartender, (7.0, 0.8, 0), 90, dict(hands="front"))])
    bb = build_bb("BB"); bb.apply(loc=(3.2, -3.6, 0), rot_z=P.face((3.2, -3.6), (6.4, -5.4)) + 30, hands="hips", mouth="open", lids=0.0)
    cam = Cam(lens=20, fstop=5.6)
    cam.o.location = (6.6, -5.6, 1.6); cam.t.location = (-1.5, 1.5, 1.7)
elif shot == "market_up":
    P.night_market()
    cam = Cam(lens=20)
    cam.o.location = (0.0, -4, 1.2); cam.t.location = (0, 30, 12)
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA": o.visible_camera = False
sc.render.filepath = out
print("render start", flush=True)
bpy.ops.render.render(write_still=True)
print("WROTE", out)
