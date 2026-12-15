"""Pixar-style posable characters for The Jar v2 (Pip, townsfolk, lounge guests, doorman, bartender).
Each Toon has: rounded head with ears/nose/cheeks, eyes with iris + pupil + highlight + animatable lids,
brows, swappable mouths, egg torso in clothes, tube arms with 4-finger hands, tube legs with shoes.
Pose API mirrors BB Boy's Rig: toon.key(frame, loc=, rot_z=, lean=, head=(turn, tilt), hands=, feet=,
lids=, gaze=, mouth=, brows=). Units: adults ~2.3 tall, feet on z=0, facing -Y."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy
from mathutils import Vector
from model import mat, link, empty, uvsphere, rbox, tube, set_tube, key_tube


# ------------------------------------------------------------------ materials
def skin_mat(name, col):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=0.45)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.3)
    b.inputs["Subsurface Scale"].default_value = 0.05
    return m

def cloth_mat(name, col, rough=0.75, sheen=0.4, metal=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=rough, metal=metal)
    b = m.node_tree.nodes["Principled BSDF"]
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    return m

def eye_mat(name, iris, skin, r):
    """Eyeball painted in its own object space: skin above the animatable 'lid' height, iris + pupil + highlight
    centred on (gx, gz) on the front (-Y) side. Value nodes: lid, gx, gz."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    out = N["Material Output"]; white = N["Principled BSDF"]
    white.inputs["Base Color"].default_value = (0.95, 0.95, 0.94, 1); white.inputs["Roughness"].default_value = 0.15
    white.inputs["Coat Weight"].default_value = 0.8
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    def val(n, v):
        x = N.new("ShaderNodeValue"); x.name = n; x.outputs[0].default_value = v; return x.outputs[0]
    def op(o, a, b):
        x = N.new("ShaderNodeMath"); x.operation = o
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L(v, x.inputs[i])
        return x.outputs[0]
    X, Y, Z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    gx, gz = val("gx", 0.0), val("gz", 0.0)
    dx = op("SUBTRACT", X, gx); dz = op("SUBTRACT", Z, gz)
    d2 = op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dz, dz))
    front = op("LESS_THAN", Y, 0.0)
    ir = 0.62 * r
    iris_m = op("MULTIPLY", op("LESS_THAN", d2, ir * ir), front)
    ring_m = op("MULTIPLY", iris_m, op("GREATER_THAN", d2, (0.8 * ir) ** 2))
    pup_m = op("MULTIPLY", op("LESS_THAN", d2, (0.45 * ir) ** 2), front)
    hx = op("SUBTRACT", dx, 0.3 * r); hz = op("SUBTRACT", dz, 0.32 * r)
    hi_m = op("MULTIPLY", op("LESS_THAN", op("ADD", op("MULTIPLY", hx, hx), op("MULTIPLY", hz, hz)), (0.17 * r) ** 2), front)
    lid_m = op("GREATER_THAN", Z, val("lid", r * 1.1))
    def mixc(fac, a, col):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L(fac, x.inputs["Factor"])
        if isinstance(a, tuple): x.inputs[6].default_value = (*a, 1)
        else: L(a, x.inputs[6])
        x.inputs[7].default_value = (*col, 1); return x.outputs[2]
    c = mixc(iris_m, (0.95, 0.95, 0.94), iris)
    c = mixc(ring_m, c, tuple(v * 0.35 for v in iris))
    c = mixc(pup_m, c, (0.005, 0.004, 0.004))
    c = mixc(hi_m, c, (1, 1, 1))
    c = mixc(lid_m, c, skin)
    L(c, white.inputs["Base Color"])
    # skin lid is matte, the eye glossy
    L(op("ADD", 0.12, op("MULTIPLY", lid_m, 0.35)), white.inputs["Roughness"])
    L(op("MULTIPLY", op("SUBTRACT", 1.0, lid_m), 0.8), white.inputs["Coat Weight"])
    white.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    L(op("MULTIPLY", op("MULTIPLY", hi_m, op("SUBTRACT", 1.0, lid_m)), 2.5), white.inputs["Emission Strength"])
    return m


# ------------------------------------------------------------------ small mesh helpers
def sph(name, r, loc, scale, m, parent, seg=40, rings=24, rot=(0, 0, 0), cut_below=None):
    o = uvsphere(name, r, loc, scale, m, parent, seg=seg, rings=rings, cut_below=cut_below)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o

def capsule(name, p0, p1, r, m, parent):
    """Rounded limb segment between two points (static)."""
    return tube(name, [p0, ((Vector(p0) + Vector(p1)) / 2)[:], p1], r, m, parent)

def torus(name, R, r, loc, m, parent, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=14, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m)
    for c in o.users_collection: c.objects.unlink(o)
    link(o, parent); o.location = loc; o.rotation_euler = tuple(math.radians(a) for a in rot); o.scale = scale
    return o

def cone(name, r1, r2, h, loc, m, parent, rot=(0, 0, 0), segs=40):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=h)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = min(r1, r2, h) * 0.25 + 0.004; bv.segments = 3
    return o


# ------------------------------------------------------------------ the character
class Toon:
    """spec keys: skin, iris, hair, shirt, pants, shoes, height (1 = adult ~2.3), head (head scale mult),
    girth (torso width mult), sleeve (arm colour, default shirt), glove (hand colour, default skin),
    cheeks (blush strength 0..1), lashes (bool), brow_col, build(callable(toon)) for hair/outfit extras."""
    def __init__(self, name, **spec):
        self.name = name; self.spec = spec
        H = spec.get("height", 1.0); hs = spec.get("head", 1.0); g = spec.get("girth", 1.0)
        self.H = H
        skin = skin_mat(f"{name}_skin", spec.get("skin", (0.86, 0.62, 0.48)))
        shirt = cloth_mat(f"{name}_shirt", spec.get("shirt", (0.2, 0.4, 0.8)))
        pants = cloth_mat(f"{name}_pants", spec.get("pants", (0.15, 0.15, 0.2)))
        shoes = mat(f"{name}_shoes", spec.get("shoes", (0.08, 0.06, 0.05)), rough=0.35, coat=0.4)
        hairm = cloth_mat(f"{name}_hair", spec.get("hair", (0.12, 0.07, 0.04)), rough=0.45, sheen=0.15)
        sleeve = cloth_mat(f"{name}_sleeve", spec["sleeve"]) if "sleeve" in spec else shirt
        glove = skin if "glove" not in spec else mat(f"{name}_glove", spec["glove"], rough=0.6)
        lips = mat(f"{name}_mouth", (0.32, 0.05, 0.06), rough=0.4)
        self.m = dict(skin=skin, shirt=shirt, pants=pants, shoes=shoes, hair=hairm, sleeve=sleeve, glove=glove, lips=lips)

        self.root = empty(name)
        self.rig = empty(name + "_rig", (0, 0, 0), self.root); self.rig.scale = (H, H, H)
        self.hip = empty(name + "_hip", (0, 0, 0.62), self.rig)          # lean pivot
        self.torso = empty(name + "_torso", (0, 0, 0), self.hip)
        # torso: soft egg, pants bottom
        sph(name + "_chest", 0.36, (0, 0, 0.36), (1.0 * g, 0.78 * g, 1.12), shirt, self.torso, seg=48, rings=32)
        sph(name + "_belly", 0.33, (0, 0.0, 0.06), (1.02 * g, 0.8 * g, 0.62), pants, self.torso, seg=48, rings=24)
        # neck + head
        capsule(name + "_neck", (0, 0, 0.7), (0, 0, 0.86), 0.09, skin, self.torso)
        self.head = empty(name + "_head", (0, 0, 0.98), self.torso); self.head.scale = (hs, hs, hs)
        HR = 0.44
        sph(name + "_skull", HR, (0, 0, 0.3), (1.0, 0.94, 1.0), skin, self.head, seg=56, rings=40)
        sph(name + "_jaw", HR * 0.86, (0, -0.04, 0.16), (1.02, 0.9, 0.78), skin, self.head, seg=48, rings=32)
        for sx in (-1, 1):
            sph(f"{name}_ear{sx}", 0.1, (sx * 0.43, 0.02, 0.28), (0.45, 0.75, 1.0), skin, self.head, seg=24, rings=16)
        sph(name + "_nose", 0.075, (0, -0.44, 0.24), (1.0, 0.9, 0.85), skin, self.head, seg=24, rings=16)
        ch = spec.get("cheeks", 0.5)
        if ch:
            blush = mat(f"{name}_blush", (0.95, 0.42, 0.42), rough=0.6, alpha=1)
            bb = blush.node_tree.nodes["Principled BSDF"]; bb.inputs["Alpha"].default_value = 0.35 + 0.4 * ch
            blush.blend_method = "BLEND" if hasattr(blush, "blend_method") else None
            for sx in (-1, 1):
                sph(f"{name}_cheek{sx}", 0.07, (sx * 0.25, -0.37, 0.14), (1.1, 0.35, 0.7), blush, self.head, seg=20, rings=12)
        # eyes
        ER = 0.105; self.ER = ER; self.eyes = []
        iris = spec.get("iris", (0.25, 0.14, 0.06))
        for i, sx in enumerate((-1, 1)):
            e = sph(f"{name}_eye{i}", ER, (sx * 0.155, -0.355, 0.34), (1.0, 0.62, 1.12),
                    eye_mat(f"{name}_eye{i}", iris, spec.get("skin", (0.86, 0.62, 0.48)), ER), self.head, seg=40, rings=28)
            self.eyes.append(e)
            if spec.get("lashes"):
                tube(f"{name}_lash{i}", [(sx * 0.155 - 0.09, -0.4, 0.4), (sx * 0.155, -0.43, 0.46), (sx * 0.155 + 0.1 * sx, -0.41, 0.43)],
                     0.012, mat("lash", (0.02, 0.015, 0.012), rough=0.5), self.head)
        browc = mat(f"{name}_brow", spec.get("brow_col", spec.get("hair", (0.12, 0.07, 0.04))), rough=0.6)
        self.brows = []
        for i, sx in enumerate((-1, 1)):
            b = empty(f"{name}_browpiv{i}", (sx * 0.16, -0.39, 0.5), self.head)
            tube(f"{name}_brow{i}", [(-0.075, 0, -0.01), (0, -0.01, 0.012), (0.075, 0, -0.01)], 0.02, browc, b)
            self.brows.append(b)
        # mouths (swap by scale)
        def arc(w, d, n=7, y=-0.405, z=0.1, open_=False):
            return [(-w + 2 * w * k / (n - 1), y - 0.02 * math.sin(math.pi * k / (n - 1)), z - d * math.sin(math.pi * k / (n - 1))) for k in range(n)]
        self.mouths = {
            "smile": tube(name + "_m_smile", arc(0.1, 0.05), 0.016, lips, self.head),
            "flat": tube(name + "_m_flat", arc(0.06, 0.004), 0.015, lips, self.head),
            "frown": tube(name + "_m_frown", arc(0.07, -0.03, z=0.07), 0.015, lips, self.head),
            "smug": tube(name + "_m_smug", [(-0.07, -0.4, 0.09), (0.0, -0.41, 0.085), (0.06, -0.405, 0.11), (0.09, -0.4, 0.13)], 0.015, lips, self.head),
        }
        om = empty(name + "_m_open", (0, -0.39, 0.075), self.head)
        sph(name + "_m_open_in", 0.07, (0, 0, 0), (1.15, 0.4, 0.8), lips, om, seg=24, rings=16)
        sph(name + "_m_tongue", 0.045, (0, -0.012, -0.025), (1.2, 0.4, 0.5), mat("tongue", (0.85, 0.3, 0.32), rough=0.4), om, seg=16, rings=10)
        self.mouths["open"] = om
        # hands (4-finger mittens) and feet
        self.hands = [empty(f"{name}_hand{i}", parent=self.rig) for i in range(2)]
        for i, h in enumerate(self.hands): self._hand(h, -1 if i == 0 else 1, glove)
        self.feet = [empty(f"{name}_foot{i}", parent=self.rig) for i in range(2)]
        for i, f in enumerate(self.feet): self._shoe(f, shoes)
        self.arms = [tube(f"{name}_arm{i}", [(0, 0, 0)] * 3, 0.065, sleeve, self.rig) for i in range(2)]
        self.legs = [tube(f"{name}_leg{i}", [(0, 0, 0)] * 3, 0.08, pants, self.rig) for i in range(2)]
        self.props = {}
        self.state = dict(loc=(0, 0, 0), rot_z=0, lean=0, tilt=0, head=(0, 0), hands="down", feet="stand",
                          lids=0.12, gaze=(0, 0), mouth="smile", brows=0.0, bob=0.0)
        if spec.get("build"): spec["build"](self)
        self.apply()

    def _hand(self, parent, side, m):
        sph("palm", 0.075, (0, 0, -0.02), (1.0, 0.62, 1.05), m, parent, seg=28, rings=18)
        for k, dx in enumerate((-0.045, -0.015, 0.015, 0.045)):
            ln = 0.07 if k in (1, 2) else 0.06
            capsule(f"fing{k}", (dx * 1.1, -0.01, -0.07), (dx * 1.25, -0.03, -0.07 - ln), 0.021, m, parent)
        capsule("thumb", (side * -0.05, -0.03, -0.01), (side * -0.085, -0.06, -0.06), 0.023, m, parent)

    def _shoe(self, parent, m):
        rbox("shoe", (0.2, 0.34, 0.13), (0, -0.06, 0.065), m, parent, bevel=0.06)

    def attach(self, key, obj_root):
        self.props[key] = obj_root; return obj_root

    # -- posing
    PRESETS = {
        "down": ((-0.46, -0.04, 0.56), (0.46, -0.04, 0.56)),
        "hips": ((-0.5, 0.02, 0.78), (0.5, 0.02, 0.78)),
        "front": ((-0.22, -0.42, 0.9), (0.22, -0.42, 0.9)),
        "hold": ((-0.18, -0.38, 0.86), (0.18, -0.38, 0.86)),
        "wave": ((-0.46, -0.04, 0.56), (0.62, -0.16, 1.62)),
        "phone": ((-0.46, -0.04, 0.56), (0.12, -0.42, 1.52)),        # right hand holds phone up at face
        "glass": ((-0.46, -0.04, 0.56), (0.32, -0.34, 1.12)),        # right hand holds a flute at chest
        "up": ((-0.5, -0.06, 1.95), (0.5, -0.06, 1.95)),
        "cross": ((0.18, -0.3, 0.98), (-0.18, -0.32, 1.02)),
        "bow": ((-0.12, -0.3, 0.72), (0.12, -0.3, 0.74)),
    }
    def apply(self, **kw):
        s = self.state; s.update(kw)
        self.root.location = s["loc"]; self.root.rotation_euler = (0, 0, math.radians(s["rot_z"]))
        self.hip.location = (0, 0, 0.62 + s["bob"])
        self.hip.rotation_euler = (math.radians(s["lean"]), math.radians(s["tilt"]), 0)
        ht, hl = s["head"]; self.head.rotation_euler = (math.radians(hl * 0.5), math.radians(hl), math.radians(ht))
        hp = s["hands"]; hands = self.PRESETS.get(hp, hp) if isinstance(hp, str) else hp
        for h, p in zip(self.hands, hands): h.location = p
        ft = s["feet"]; feet = ((-0.17, 0, 0), (0.17, 0, 0)) if ft == "stand" else ft
        for f, p in zip(self.feet, feet): f.location = p
        hm = self.hip.matrix_basis.copy()
        def T(p): return hm @ Vector(p)
        for i, (arm, h) in enumerate(zip(self.arms, self.hands)):
            sx = -1 if i == 0 else 1
            sh = T((sx * 0.33, 0.0, 0.55)); w = Vector(h.location) + Vector((0, 0, 0.06))
            mid = (sh + w) / 2 + Vector((sx * 0.12, 0.06, 0.0))
            set_tube(arm, [sh, mid, w])
        for i, (leg, f) in enumerate(zip(self.legs, self.feet)):
            top = T(((-0.15 if i == 0 else 0.15), 0.0, -0.05)); bot = Vector(f.location) + Vector((0, 0, 0.1))
            knee = (top + bot) / 2 + Vector((0, -0.03, 0))
            set_tube(leg, [top, knee, bot])
        ER = self.ER
        for e in self.eyes:
            n = e.data.materials[0].node_tree.nodes
            n["lid"].outputs[0].default_value = ER * 1.15 - 2.3 * ER * s["lids"]
            n["gx"].outputs[0].default_value = s["gaze"][0] * ER
            n["gz"].outputs[0].default_value = s["gaze"][1] * ER
        for i, b in enumerate(self.brows):
            b.location.z = 0.5 + 0.05 * s["brows"]
            b.rotation_euler = (0, math.radians((-1 if i == 0 else 1) * 14 * max(-s["brows"], 0) - (-1 if i == 0 else 1) * 8 * max(s["brows"], 0)), 0)
        for k, o in self.mouths.items():
            o.scale = (1, 1, 1) if k == s["mouth"] else (0, 0, 0)

    def key(self, f, **kw):
        self.apply(**kw)
        for o, props in [(self.root, ("location", "rotation_euler")), (self.hip, ("location", "rotation_euler")), (self.head, ("rotation_euler",))]:
            for p in props: o.keyframe_insert(p, frame=f)
        for o in self.hands + self.feet: o.keyframe_insert("location", frame=f)
        for t in self.arms + self.legs: key_tube(t, f)
        for e in self.eyes:
            for n in ("lid", "gx", "gz"): e.data.materials[0].node_tree.nodes[n].outputs[0].keyframe_insert("default_value", frame=f)
        for b in self.brows: b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)
        for o in self.mouths.values(): o.keyframe_insert("scale", frame=f)   # snapped to CONSTANT by jarfilm.snap_toggles


# ------------------------------------------------------------------ hair / outfit pieces
def hair_cap(t, col=None, puff=1.06, tilt=-40, cut=0.08, lift=0.0, back=0.0):
    m = t.m["hair"] if col is None else cloth_mat(t.name + "_hairc", col)
    return sph(t.name + "_haircap", 0.44 * puff, (0, 0.02 + back, 0.3 + lift), (1.0, 0.96, 1.0), m, t.head, seg=56, rings=40,
               rot=(tilt, 0, 0), cut_below=cut)

def tufts(t, pts, r=0.09, m=None):
    m = m or t.m["hair"]
    return [sph(f"{t.name}_tuft{k}", r, p, (1, 1, 1), m, t.head, seg=24, rings=16) for k, p in enumerate(pts)]

def ball_cap(t, col, backwards=True, logo=None):
    m = cloth_mat(t.name + "_cap", col, rough=0.6)
    crown = sph(t.name + "_capcrown", 0.47, (0, 0.02, 0.42), (1.02, 1.0, 0.72), m, t.head, seg=48, rings=32, cut_below=-0.02)
    y = 0.42 if backwards else -0.42
    brim = rbox(t.name + "_capbrim", (0.42, 0.3, 0.035), (0, y, 0.43), m, t.head, bevel=0.015)
    brim.rotation_euler = (math.radians(-8 if not backwards else 8), 0, 0)
    sph(t.name + "_capbtn", 0.035, (0, 0.02, 0.76), (1, 1, 0.6), m, t.head, seg=16, rings=10)
    if logo:
        sph(t.name + "_caplogo", 0.07, (0, 0.44 if not backwards else -0.4, 0.5), (1, 0.25, 0.8), mat("caplogo", logo, rough=0.5), t.head)
    return crown

def apron(t, col, big=False, pocket=True):
    """Apron as a shell that hugs the torso front: bib on the chest, skirt down past the hips."""
    import bmesh
    m = cloth_mat(t.name + "_apron", col, rough=0.85)
    me = bpy.data.meshes.new(t.name + "_apron"); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=1.0)
    zb = -0.95 if big else -0.6
    kill = [v for v in bm.verts if v.co.y > -0.25 or v.co.z > 0.62 or v.co.z < zb or (v.co.z > 0.12 and abs(v.co.x) > 0.42)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(t.name + "_apron", me); link(o, t.torso)
    o.location = (0, 0.0, 0.22); o.scale = (0.4, 0.31, 0.62 if big else 0.55)
    o.modifiers.new("solid", "SOLIDIFY").thickness = 0.03
    tie = cloth_mat(t.name + "_apron_tie", tuple(c * 0.75 for c in col))
    for sx in (-1, 1):
        tube(f"{t.name}_apron_strap{sx}", [(sx * 0.15, -0.26, 0.6), (sx * 0.17, -0.12, 0.78), (sx * 0.12, 0.05, 0.74)], 0.022, tie, t.torso)
    if pocket:
        rbox(t.name + "_apron_pocket", (0.24, 0.03, 0.15), (0, -0.33, 0.0), tie, t.torso, bevel=0.02)
    return o

def bow_tie(t, col, z=0.7):
    m = mat(t.name + "_bow", col, rough=0.3, coat=0.5)
    piv = empty(t.name + "_bowtie", (0, -0.27, z), t.torso)
    for sx in (-1, 1):
        sph(f"{t.name}_bowwing{sx}", 0.07, (sx * 0.075, 0, 0), (1.2, 0.5, 0.8), m, piv, seg=24, rings=16)
    sph(t.name + "_bowknot", 0.035, (0, -0.02, 0), (1, 1, 1), m, piv, seg=16, rings=10)
    return piv

def glasses(t, col=(0.05, 0.05, 0.06), shades=False):
    m = mat(t.name + "_glasses", col, rough=0.25, metal=0.6)
    piv = empty(t.name + "_glasses", (0, -0.43, 0.34), t.head)
    for sx in (-1, 1):
        torus(f"{t.name}_rim{sx}", 0.085, 0.012, (sx * 0.155, 0, 0), m, piv, rot=(90, 0, 0))
        if shades:
            sph(f"{t.name}_lens{sx}", 0.085, (sx * 0.155, 0.005, 0), (1, 0.15, 0.85), mat("shade_lens", (0.02, 0.02, 0.03), rough=0.05, coat=1.0), piv)
    capsule(t.name + "_bridge", (-0.07, 0, 0.01), (0.07, 0, 0.01), 0.01, m, piv)
    return piv

def phone(parent, loc=(0, -0.06, -0.06), col=(0.9, 0.75, 0.8)):
    p = empty("phone", loc, parent)
    rbox("phone_body", (0.09, 0.012, 0.17), (0, 0, 0), mat("phone_case", col, rough=0.3, coat=0.5), p, bevel=0.012)
    rbox("phone_screen", (0.08, 0.004, 0.155), (0, 0.009, 0), mat("phone_screen", (0.1, 0.2, 0.4), emit=(0.5, 0.75, 1.0), emit_strength=2.0), p, bevel=0.004)
    return p

def flute_glass(parent, loc=(0, -0.05, 0.02)):
    g = empty("flute", loc, parent)
    gl = mat("flute_glass", (0.95, 0.97, 1.0), rough=0.02)
    b = gl.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0
    cone("flute_bowl", 0.03, 0.04, 0.16, (0, 0, 0.12), gl, g)
    cone("flute_wine", 0.027, 0.036, 0.11, (0, 0, 0.105), mat("champagne", (1.0, 0.82, 0.35), rough=0.05, emit=(1.0, 0.75, 0.3), emit_strength=0.3), g)
    cone("flute_stem", 0.006, 0.006, 0.12, (0, 0, -0.02), gl, g)
    cone("flute_foot", 0.04, 0.04, 0.008, (0, 0, -0.08), gl, g)
    return g

def umbrella(parent, col, loc=(0, 0, 0)):
    u = empty("umbrella", loc, parent)
    canopy = sph("umb_canopy", 0.75, (0, 0, 0.95), (1, 1, 0.42), cloth_mat("umb_" + str(col), col, rough=0.5, sheen=0), u, seg=8, rings=16, cut_below=0.0)
    for p in canopy.data.polygons: p.use_smooth = False
    capsule("umb_pole", (0, 0, -0.05), (0, 0, 1.25), 0.012, mat("umb_pole", (0.2, 0.2, 0.22), metal=0.8), u)
    capsule("umb_handle", (0, 0, -0.05), (0.05, 0, -0.12), 0.018, mat("umb_handle", (0.35, 0.18, 0.06), rough=0.4), u)
    return u

def balloon(parent, col, loc=(0, 0, 0)):
    b = empty("balloon", loc, parent)
    sph("balloon_ball", 0.3, (0, 0, 2.1), (1, 1, 1.18), mat("balloon_" + str(col), col, rough=0.15, coat=1.0), b, seg=40, rings=28)
    tube("balloon_string", [(0, 0, 0.0), (0.05, 0.01, 1.0), (0, 0, 1.84)], 0.004, mat("string", (0.9, 0.9, 0.9)), b)
    return b
