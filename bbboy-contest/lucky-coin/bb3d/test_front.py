import sys, os, math; sys.path.insert(0, os.path.dirname(__file__))
import bpy
from model import build_bb
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rig = build_bb()
rig.apply(lids=float(os.environ.get("LIDS", 0.45)), gaze=(0, 0.03))
# lights
def light(name, kind, loc, energy, size=1, rot=(0,0,0), color=(1,1,1)):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == "AREA": l.size = size
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o)
    return o
key = light("key", "AREA", (-2.5, -4, 4), 900, 3)
fill = light("fill", "AREA", (3, -3, 2), 300, 3)
rim = light("rim", "AREA", (0, 3, 4), 500, 2)
for o in (key, fill, rim):
    d = o.constraints.new("TRACK_TO"); t = bpy.data.objects.new("tgt", None); t.location = (0, 0, 1.1); sc.collection.objects.link(t); d.target = t
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.9, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.12; sc.world = w
cam = bpy.data.cameras.new("cam"); cam.lens = 85
co = bpy.data.objects.new("cam", cam); ang = math.radians(float(os.environ.get('ANG', 0))); co.location = (7.8 * math.sin(ang), -7.8 * math.cos(ang), 2.1); co.rotation_euler = (math.radians(83), 0, ang); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "CYCLES"; sc.cycles.samples = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 32; sc.cycles.use_denoising = True
sc.cycles.device = "CPU"; sc.render.resolution_x = 600; sc.render.resolution_y = 600
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"
sc.render.filepath = sys.argv[-2] if len(sys.argv) > 2 else "/tmp/front.png"
import time; t = time.time(); bpy.ops.render.render(write_still=True); print("render s", round(time.time() - t, 1))
