"""Pip: tiny round street musician (silver body, gold beanie, ukulele) + the busking hat."""
import bpy, math
from mathutils import Vector
from model import mat, link, empty, uvsphere, rbox, tube, eye_material

class Pip:
    def __init__(self, name="Pip"):
        silver = mat("pip_silver", (0.72, 0.74, 0.78), rough=0.28, metal=0.6)
        gold = mat("pip_gold", (1.0, 0.48, 0.04), rough=0.42, metal=0.25)
        wood = mat("uke_wood", (0.45, 0.22, 0.08), rough=0.45)
        dark = mat("uke_dark", (0.05, 0.03, 0.02), rough=0.5)
        white = mat("bb_white", (0.9, 0.9, 0.89), rough=0.5)
        black = mat("bb_black", (0.003, 0.003, 0.004), rough=0.5, coat=0.1)
        self.root = empty(name)
        self.body = empty(name + "_body", (0, 0, 0.42), self.root)
        uvsphere(name + "_ball", 0.36, (0, 0, 0), (1, 0.92, 0.95), silver, self.body, seg=48, rings=32)
        # beanie
        uvsphere(name + "_beanie", 0.3, (0, 0.02, 0.2), (1.05, 1.0, 0.8), gold, self.body, cut_below=0.05)
        rbox(name + "_brim", (0.62, 0.5, 0.07), (0, 0.0, 0.215), gold, self.body, bevel=0.03)
        uvsphere(name + "_pom", 0.07, (0, 0.02, 0.47), (1, 1, 1), white, self.body)
        # big eyes (same lid/pupil shader as BB Boy)
        self.eyes = []
        for i, ex in enumerate((-0.12, 0.12)):
            e = uvsphere(f"{name}_eye{i}", 0.11, (ex, -0.3, 0.04), (1, 0.4, 1.1), eye_material(f"{name}_eye{i}"), self.body, seg=40, rings=24)
            self.eyes.append(e)
        self.mouth = tube(name + "_mouth", [(-0.05, -0.335, -0.11), (0, -0.345, -0.14), (0.05, -0.335, -0.11)], 0.014, black, self.body)
        self.smile = tube(name + "_smile", [(-0.08, -0.33, -0.1), (0, -0.345, -0.17), (0.08, -0.33, -0.1)], 0.016, black, self.body)
        # little legs + feet
        for sx in (-1, 1):
            tube(f"{name}_leg{sx}", [(sx * 0.12, 0, 0.12), (sx * 0.13, 0, 0.06), (sx * 0.14, -0.02, 0.04)], 0.03, black, self.root)
            uvsphere(f"{name}_foot{sx}", 0.07, (sx * 0.14, -0.05, 0.04), (1, 1.4, 0.6), black, self.root)
        # ukulele (held across the body) + strumming arm
        self.uke = empty(name + "_uke", (0.02, -0.36, -0.05), self.body); self.uke.rotation_euler = (0, math.radians(-35), 0)
        uvsphere("uke_body", 0.13, (0, 0, 0), (1.25, 0.35, 1.0), wood, self.uke)
        uvsphere("uke_hole", 0.04, (0, -0.045, 0.02), (1, 0.2, 1), dark, self.uke)
        rbox("uke_neck", (0.36, 0.035, 0.05), (0.3, 0, 0.0), wood, self.uke, bevel=0.01)
        rbox("uke_head", (0.08, 0.04, 0.07), (0.5, 0, 0.0), dark, self.uke, bevel=0.01)
        self.hand_l = uvsphere(name + "_handL", 0.06, (0.3, -0.42, 0.12), (1, 1, 1), white, self.body)
        self.hand_r = uvsphere(name + "_handR", 0.06, (-0.05, -0.42, -0.08), (1, 1, 1), white, self.body)
        self.state = dict(loc=(0, 0, 0), rot_z=0, bob=0.0, strum=0.0, lids=0.25, gaze=(0, 0), happy=False)
        self.apply()

    def apply(self, **kw):
        s = self.state; s.update(kw)
        self.root.location = s["loc"]; self.root.rotation_euler = (0, 0, math.radians(s["rot_z"]))
        self.body.location = (0, 0, 0.42 + s["bob"])
        self.hand_r.location = (-0.05, -0.42, -0.08 + s["strum"] * 0.07)
        for e in self.eyes:
            n = e.data.materials[0].node_tree.nodes; R = 0.11
            lz = R * 1.02 - 2.05 * R * (1.0 if s["happy"] else s["lids"])
            n["lid"].outputs[0].default_value = lz
            n["gx"].outputs[0].default_value = s["gaze"][0]; n["gz"].outputs[0].default_value = min(lz - 0.02, 0.0) + s["gaze"][1]
            n["pr2"].outputs[0].default_value = 0.0 if s["happy"] else 0.06 ** 2
        self.mouth.scale = (0, 0, 0) if s["happy"] else (1, 1, 1)
        self.smile.scale = (1, 1, 1) if s["happy"] else (0, 0, 0)

    def key(self, f, **kw):
        self.apply(**kw)
        self.root.keyframe_insert("location", frame=f); self.root.keyframe_insert("rotation_euler", frame=f)
        self.body.keyframe_insert("location", frame=f); self.hand_r.keyframe_insert("location", frame=f)
        for e in self.eyes:
            for n in ("lid", "gx", "gz", "pr2"): e.data.materials[0].node_tree.nodes[n].outputs[0].keyframe_insert("default_value", frame=f)
        prefs = bpy.context.preferences.edit; prev = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"
        self.mouth.keyframe_insert("scale", frame=f); self.smile.keyframe_insert("scale", frame=f)
        prefs.keyframe_new_interpolation_type = prev

def cyl(name, r, h, loc, m, parent=None, r2=None, segs=40, open_top=False):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r2 if r2 is not None else r, depth=h)
    if open_top:
        top = [f for f in bm.faces if f.calc_center_median().z > h / 2 - 1e-4 and len(f.verts) > 4]
        bmesh.ops.delete(bm, geom=top, context="FACES")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc
    o.modifiers.new("solid", "SOLIDIFY").thickness = 0.012
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.006; bv.segments = 2
    return o

def busk_hat(loc=(0, 0, 0)):
    """Upside-down round top hat (open crown up) with a gold band, so coins can be dropped in."""
    black = mat("hat_black", (0.02, 0.02, 0.025), rough=0.55)
    gold = mat("pip_gold", (1.0, 0.48, 0.04), rough=0.42, metal=0.25)
    root = empty("hat", loc)
    cyl("hat_crown", 0.16, 0.22, (0, 0, 0.11), black, root, r2=0.17, open_top=True)   # crown down, open end up
    cyl("hat_band", 0.172, 0.05, (0, 0, 0.185), gold, root, r2=0.174)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.225, minor_radius=0.055, major_segments=48, minor_segments=12, location=(0, 0, 0.222))
    br = bpy.context.active_object; br.name = "hat_brim"; br.scale = (1, 1, 0.28); br.data.materials.append(black)
    for p in br.data.polygons: p.use_smooth = True
    br.parent = root
    return root
