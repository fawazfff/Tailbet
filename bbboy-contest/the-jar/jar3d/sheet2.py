"""Character lineup sheets for approval. Usage: python sheet.py OUT.png GROUP [view]
GROUP: main | town | guests | staff ; view: front | three (3/4) | face"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy
from sets import fresh, light, world, Cam
from model import mat, link, build_bb
import cast2 as C

out, group = sys.argv[1], sys.argv[2]
view = sys.argv[3] if len(sys.argv) > 3 else "three"
sc = fresh()
sc.cycles.samples = int(os.environ.get("SAMPLES", 48))
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if not os.environ.get("DRAFT") else (960, 540)

# studio cyclorama
import bmesh
me = bpy.data.meshes.new("cyc"); bm = bmesh.new()
pts = [(0, -8, 0), (0, 3, 0)] + [(0, 3 + 2 * math.sin(a), 2 - 2 * math.cos(a)) for a in [i * math.pi / 2 / 12 for i in range(1, 13)]] + [(0, 5, 9)]
for x in (-20, 20):
    pass
verts = [[bm.verts.new((x, y, z)) for (_, y, z) in pts] for x in (-20, 20)]
for i in range(len(pts) - 1):
    bm.faces.new((verts[0][i], verts[1][i], verts[1][i + 1], verts[0][i + 1]))
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
cyc = bpy.data.objects.new("cyc", me); link(cyc)
me.materials.append(mat("cyc", (0.1, 0.11, 0.16), rough=0.8))
world((0.05, 0.06, 0.09), 0.6)
light("key", "AREA", (-5, -7, 7), 1100, color=(1.0, 0.92, 0.82), size=5, target=(0, 0, 1.2))
light("fill", "AREA", (6, -6, 3), 260, color=(0.75, 0.85, 1.0), size=6, target=(0, 0, 1.2))
light("rim", "AREA", (0, 4, 6), 1600, color=(0.9, 0.95, 1.0), size=8, target=(0, 0, 1.4))

groups = dict(test=[C.pip, C.office_worker, C.grandma, C.snob_man], main=[C.pip], town=C.TOWNSFOLK, guests=C.GUESTS, staff=C.STAFF + [C.pip])
fns = groups[group]
people = []
with_bb = group in ("main", "staff", "town")
n = len(fns) + (1 if with_bb else 0)
gap = 1.35
x0 = -(n - 1) * gap / 2
slot = 0
if with_bb:
    bb = build_bb("BB"); bb.apply(loc=(x0, 0, 0), rot_z=(-20 if view == "three" else 0), hands="hips", mouth="smile", lids=0.2)
    slot = 1
for i, fn in enumerate(fns):
    t = fn()
    x = x0 + (slot + i) * gap
    pose = dict(loc=(x, 0, 0), rot_z=(-25 if view == "three" else 0), mouth="smile", lids=0.12)
    nm = t.name
    if "phone" in t.props: pose.update(hands="phone", mouth="smug", head=(8, 0), gaze=(0.0, 0.1))
    elif "glass" in t.props: pose.update(hands="glass", mouth="smug", head=(0, -6), lids=0.35, brows=0.6)
    elif nm == "Doorman": pose.update(hands="bow", mouth="smile")
    elif nm == "Pip": pose.update(hands="wave", mouth="open", brows=0.5)
    elif nm == "Kid": pose.update(mouth="open", brows=0.4)
    elif nm == "Grandma": pose.update(mouth="smile", lids=0.3, hands=((-0.46, -0.04, 0.56), (0.42, -0.1, 1.25)))
    elif nm == "Shades": pose.update(mouth="smug", hands="cross")
    elif nm == "PearlLady": pose.update(mouth="smug", head=(0, -8), lids=0.4, brows=0.7, hands="hips")
    t.apply(**pose); people.append(t)

cam = Cam(lens=40 if view != "face" else 85)
span = n * gap
dist = span * 0.95 + 2.5
cam.o.location = (0, -dist, 1.55); cam.t.location = (0, 0, 1.0)
c = cam.o.constraints.new("TRACK_TO"); c.target = cam.t
if view == "face":
    cam.o.location = (0, -dist * 0.55, 2.0); cam.t.location = (0, 0, 1.85)
bpy.context.view_layer.update()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out)
