"""10-second test: rainy street, the lucky coin rolls up, BB Boy picks it up, eyes go wide.
Usage: python shot_test.py OUTDIR [first last]   (frames rendered as OUTDIR/f####.png)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from model import build_bb
from sets import fresh, world, light, Cam, street, coin

out = sys.argv[1]; first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, 240)
sc = fresh(); sc.frame_start, sc.frame_end = 1, 240
from look import sky, neon_signs, hero_rims, rich_gold, night_grade, skyline
sky(); night_grade(sc)
street(); neon_signs(); skyline()
light("key", "AREA", (-2.5, -4.0, 3.5), 650, color=(0.85, 0.9, 1.0), size=3, target=(0, 0, 1.0))
light("fill", "AREA", (3.0, -3.0, 1.5), 200, color=(0.8, 0.85, 1.0), size=3, target=(0, 0, 1.0))


bb = build_bb()
c = coin(loc=(3.6, -0.62, 0.13))
cam = Cam(lens=35, fstop=5.6)
hero_rims(("BB", "coin", "glyph")); rich_gold()

R = 0.13
def coin_key(f, loc, roll=None, tilt=0.0):
    c.location = loc; c.keyframe_insert("location", frame=f)
    if roll is not None:
        c.rotation_euler = (0, roll, math.radians(tilt)); c.keyframe_insert("rotation_euler", frame=f)

# --- coin rolls in and taps his shoe
coin_key(1, (3.6, -0.62, R), roll=0.0)
coin_key(48, (0.62, -0.62, R), roll=-(3.6 - 0.62) / R)
coin_key(56, (0.66, -0.62, R), roll=-(3.6 - 0.66) / R + 0.4, tilt=8)
coin_key(64, (0.64, -0.62, R), roll=-(3.6 - 0.64) / R + 0.4, tilt=-4)
coin_key(72, (0.64, -0.62, R), roll=-(3.6 - 0.64) / R + 0.4, tilt=0)
coin_key(96, (0.64, -0.62, R), roll=-(3.6 - 0.64) / R + 0.4, tilt=0)

# --- BB Boy
bb.key(1, loc=(0, 0, 0), hands="hips", lids=0.36, gaze=(0, 0), mouth="smirk")
bb.key(40, lids=0.36, gaze=(0, 0))
bb.key(56, gaze=(0.05, -0.05), lids=0.3)                       # notices the tap
bb.key(70, lean=10, gaze=(0.06, -0.07))
pick = (0.62, -0.66, 0.24)
bb.key(96, lean=22, crouch=0.32, hands=((-0.82, -0.06, 0.6), pick), gaze=(0.06, -0.08))
bb.key(104, lean=22, crouch=0.32, hands=((-0.82, -0.06, 0.6), pick))
show = (0.72, -0.85, 1.2)
bb.key(128, lean=0, crouch=0.0, squash=1.0, hands=((-0.82, -0.06, 0.82), show), gaze=(0.06, -0.03), lids=0.3)
bb.key(140, lids=0.3, gaze=(0.06, -0.03))
bb.key(143, lids=0.0, pupil=0.06, mouth="flat", squash=1.1, gaze=(0.05, -0.02))     # !!!
bb.key(150, squash=0.97)
bb.key(156, squash=1.0)
bb.key(196, lids=0.0, pupil=0.06)
bb.key(206, lids=0.22, pupil=0.088, mouth="smirk", gaze=(0.06, -0.03))
bb.key(226, gaze=(-0.02, 0.0), lids=0.3)
bb.key(240, gaze=(-0.02, 0.0))

# coin follows the hand once picked up (hand positions are in the hip frame; hip leans around the feet)
def hand_world(f):
    sc.frame_set(f); return bb.hands[1].matrix_world.translation.copy()
for f in range(100, 241, 2):
    p = hand_world(f) + Vector((0, -0.16, 0.05))
    coin_key(f, tuple(p), roll=-(3.6 - 0.64) / R + 0.4 if f < 120 else 0.0, tilt=0)
# glint when he looks at it
gl = bpy.data.materials["coin_gold"].node_tree.nodes["Principled BSDF"]
gl.inputs["Emission Color"].default_value = (1, 0.8, 0.4, 1)
for f, v in [(1, 0), (138, 0), (143, 0.45), (160, 0.08), (240, 0.06)]:
    gl.inputs["Emission Strength"].default_value = v; gl.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

# --- camera
cam.key(1, (1.5, -2.3, 0.28), (0.9, -0.6, 0.16), lens=30)
cam.key(48, (1.0, -2.2, 0.32), (0.5, -0.6, 0.2))
cam.key(90, (0.7, -4.6, 1.25), (0.25, 0, 0.95), lens=35)
cam.key(140, (0.55, -3.6, 1.45), (0.3, -0.4, 1.3), lens=40)
cam.key(200, (0.45, -3.2, 1.45), (0.28, -0.4, 1.3))
cam.key(240, (0.4, -3.0, 1.45), (0.26, -0.4, 1.3))

os.makedirs(out, exist_ok=True)
import time
FR = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else range(first, last + 1)
for f in FR:
    t0 = time.time()
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
