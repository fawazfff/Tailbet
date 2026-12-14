"""Procedural 3D BB Boy (matches the official character sheet) for Blender's bpy module.
Units: BB Boy stands ~2.1 tall, feet on z=0, facing -Y (toward a camera placed at -Y).

build_bb() returns a Rig with keyframe helpers: rig.key(frame, **pose)."""
import bpy, math
from mathutils import Vector, Euler

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.35, metal=0.0, coat=0.0, emit=None, emit_strength=1.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = 0.25 if color[0] < 0.05 else 0.5
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

def eye_material(name):
    """Eye white whose top part turns body-black above a 'lid' height (animatable Value node named 'lid')."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    white = N["Principled BSDF"]; white.inputs["Base Color"].default_value = (0.92, 0.92, 0.91, 1); white.inputs["Roughness"].default_value = 0.35
    black = N.new("ShaderNodeBsdfPrincipled"); black.inputs["Base Color"].default_value = (0.003, 0.003, 0.004, 1)
    black.inputs["Roughness"].default_value = 0.5; black.inputs["Coat Weight"].default_value = 0.1; black.inputs["Specular IOR Level"].default_value = 0.25
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    def value(n, v):
        x = N.new("ShaderNodeValue"); x.name = n; x.outputs[0].default_value = v; return x.outputs[0]
    def math(op, a, b):
        x = N.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: nt.links.new(v, x.inputs[i])
        return x.outputs[0]
    lid = math("GREATER_THAN", sep.outputs["Z"], value("lid", 0.0))
    dx = math("SUBTRACT", sep.outputs["X"], value("gx", 0.0)); dz = math("SUBTRACT", sep.outputs["Z"], value("gz", 0.0))
    d2 = math("ADD", math("MULTIPLY", dx, dx), math("MULTIPLY", dz, dz))
    pupil = math("LESS_THAN", d2, value("pr2", 0.095 ** 2))
    front = math("LESS_THAN", sep.outputs["Y"], -0.02)          # only paint the pupil on the front
    dark = math("MAXIMUM", lid, math("MULTIPLY", pupil, front))
    mix = N.new("ShaderNodeMixShader"); nt.links.new(dark, mix.inputs[0])
    nt.links.new(white.outputs[0], mix.inputs[1]); nt.links.new(black.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], N["Material Output"].inputs["Surface"])
    return m

def M():
    return dict(
        black=mat("bb_black", (0.003, 0.003, 0.004), rough=0.5, coat=0.1),
        white=mat("bb_white", (0.9, 0.9, 0.89), rough=0.5),
        gold=mat("bb_gold", (1.0, 0.72, 0.28), rough=0.22, metal=1.0),
        pupil=mat("bb_pupil", (0.002, 0.002, 0.002), rough=0.3, coat=0.6),
    )

# ---------------------------------------------------------------- mesh helpers
def link(obj, parent=None, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    if parent: obj.parent = parent
    return obj

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; e.empty_display_size = 0.1
    return link(e, parent)

def uvsphere(name, r=1, loc=(0, 0, 0), scale=(1, 1, 1), material=None, parent=None, seg=40, rings=24, cut_below=None):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    if cut_below is not None:   # keep only the part above z = cut_below * r (for eyelids)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut_below * r - 1e-6], context="VERTS")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale
    if material: me.materials.append(material)
    return link(o, parent)

def rbox(name, size, loc=(0, 0, 0), material=None, parent=None, bevel=0.05, rot=(0, 0, 0)):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    if material: me.materials.append(material)
    link(o, parent)
    b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 6; b.limit_method = "NONE"
    s = o.modifiers.new("sub", "SUBSURF"); s.levels = 1; s.render_levels = 2
    for p in me.polygons: p.use_smooth = True
    return o

def tube(name, pts, radius, material, parent=None, closed=False):
    """Bezier tube through pts (auto handles). Returns the curve object (points are animatable)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = radius; cu.bevel_resolution = 6; cu.resolution_u = 16; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = closed
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu); cu.materials.append(material)
    return link(o, parent)

def set_tube(obj, pts):
    for bp, p in zip(obj.data.splines[0].bezier_points, pts): bp.co = p

def key_tube(obj, frame):
    for bp in obj.data.splines[0].bezier_points:
        bp.keyframe_insert("co", frame=frame)

# ---------------------------------------------------------------- body ("B" silhouette)
def _arc(cx, cz, r, a0, a1, n=10):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

BEVEL = 0.1

def body_outline():
    """Front silhouette (x, z), body-local, bottom z=0: a rounded box whose right side has two bumps (the 'B')."""
    b = BEVEL                                                    # the bevel adds this all round
    L, R1, R2, T, B = -0.56 + b, 0.46 - b, 0.56 - b, 1.0 - b, b
    pts = []
    pts += _arc(L + 0.12, T - 0.12, 0.12, 180, 90)               # top-left corner
    pts += _arc(R1 - 0.16, T - 0.16, 0.16, 90, 0)                # top-right corner (upper bump)
    cx, cz, r = R1 + 0.03, 0.56, 0.12                            # notch: concave arc (radius > bevel, so no spikes)
    pts += _arc(cx, cz, r, 110, 250, 12)
    lx, lz = R2 - 0.16, 0.30                                     # lower bump (sticks out further than the upper one)
    a0 = math.degrees(math.atan2(cz - r * 0.94 - lz, cx - r * 0.34 - lx))
    pts += _arc(lx, lz, 0.16, a0, 0, 8)[1:]
    pts += _arc(R2 - 0.15, B + 0.15, 0.15, 0, -90)               # bottom-right corner
    pts += _arc(L + 0.1, B + 0.1, 0.1, 270, 180)                 # bottom-left corner
    # drop points that are too close (bevel hates tiny segments)
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > 0.01: out.append(p)
    pts = out
    return pts

def body(parent, material):
    cu = bpy.data.curves.new("bb_body", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = 0.25; cu.bevel_depth = BEVEL; cu.bevel_resolution = 10; cu.resolution_u = 24
    pts = body_outline()
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for p, (x, z) in zip(sp.points, pts): p.co = (x, z, 0, 1)
    o = bpy.data.objects.new("bb_body", cu); cu.materials.append(material)
    o.rotation_euler = (math.radians(90), 0, 0)           # curve XY plane -> XZ (front faces -Y)
    link(o, parent)
    # soft, slightly inflated vinyl look
    return o

# ---------------------------------------------------------------- the rig
class Rig:
    """Animatable BB Boy. Pose parameters (all optional in key()):
       loc (x,y,z) root position, rot_z facing angle (deg), lean (deg, forward/back), tilt (deg, sideways),
       squash (1 = normal), hands=('hips'|'up'|'wave'|'out'|'hold'|((lx,ly,lz),(rx,ry,rz))),
       feet=((lx,ly,lz),(rx,ry,rz)) or 'stand', lids 0..1 (0 open, 1 closed), gaze (x,z) -0.06..0.06,
       mouth 'smirk'|'flat'|'smile', happy True for closed happy eyes."""
    BODY_Z = 0.9
    S = 1.2            # body scale relative to the legs (the sheet has a big head-body)
    EYES = [(-0.215, 0.43), (0.145, 0.43)]          # body-local x, z
    EYE_R = 0.175

    def __init__(self, name="BB"):
        m = M(); self.m = m
        self.root = empty(name)
        self.hip = empty(name + "_hip", (0, 0, 0), self.root)          # squash/lean pivot at the feet
        self.torso = empty(name + "_torso", (0, 0, self.BODY_Z), self.hip); self.torso.scale = (self.S,) * 3
        self.body = body(self.torso, m["black"])
        front = -0.35
        # horns
        self.horns = []
        for sx in (-1, 1):
            h = self._horn(sx, m["black"]); self.horns.append(h)
        # eyes, pupils, lids
        self.pupils, self.lids, self.happy = [], [], []
        for i, (ex, ez) in enumerate(self.EYES):
            e = uvsphere(f"{name}_eye{i}", self.EYE_R, (ex, front + 0.02, ez), (1, 0.26, 0.92), eye_material(f"{name}_eye{i}"), self.torso, seg=48, rings=32)
            self.lids.append(e)       # the eye itself carries the lid (property "lid_z")
            self.pupils.append(e)
            hp = tube(f"{name}_happy{i}", [(ex - 0.12, front - 0.07, ez - 0.05), (ex, front - 0.085, ez + 0.05), (ex + 0.12, front - 0.07, ez - 0.05)], 0.028, m["white"], self.torso)
            hp.scale = (0, 0, 0); self.happy.append(hp)
        # mouths
        mx, mz = -0.03, 0.17
        def arc_pts(w, depth, tilt=0.0, n=5):
            return [(mx - w + 2 * w * k / (n - 1), front - 0.03, mz - depth * math.sin(math.pi * k / (n - 1)) + tilt * (k / (n - 1) - 0.5)) for k in range(n)]
        self.mouths = {
            "smirk": tube(name + "_m_smirk", arc_pts(0.07, 0.025, 0.03), 0.026, m["gold"], self.torso),
            "flat": tube(name + "_m_flat", arc_pts(0.06, 0.004), 0.026, m["gold"], self.torso),
            "smile": tube(name + "_m_smile", arc_pts(0.12, 0.07), 0.024, m["gold"], self.torso),
        }
        # hands (gloves) + arms, feet (shoes) + legs; ends follow empties, tubes are re-keyed to match
        self.hands = [empty(f"{name}_hand{i}", parent=self.hip) for i in range(2)]
        for h in self.hands: self._glove(h, m["white"])
        self.feet = [empty(f"{name}_foot{i}", parent=self.hip) for i in range(2)]
        for i, f in enumerate(self.feet): self._shoe(f, -1 if i == 0 else 1, m)
        self.arms = [tube(f"{name}_arm{i}", [(0, 0, 0)] * 3, 0.045, m["black"], self.hip) for i in range(2)]
        self.legs = [tube(f"{name}_leg{i}", [(0, 0, 0)] * 3, 0.048, m["black"], self.hip) for i in range(2)]
        self.state = dict(loc=(0, 0, 0), rot_z=0, lean=0, tilt=0, squash=1, hands="hips", feet="stand",
                          lids=0.36, gaze=(0, 0), mouth="smirk", happy=False)
        self.apply();

    # -- parts
    def _horn(self, sx, material):
        bx = -0.40 if sx < 0 else 0.30
        bx = -0.38 if sx < 0 else 0.27
        pts = [(bx, 0.0, self.BODY_Z + 0.88), (bx + sx * 0.1, 0.0, self.BODY_Z + 1.06), (bx + sx * 0.1, 0.0, self.BODY_Z + 1.25)]
        cu = bpy.data.curves.new("horn", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 6; cu.resolution_u = 12
        cu.use_fill_caps = True
        taper = bpy.data.curves.new("horn_taper", "CURVE"); tsp = taper.splines.new("POLY"); tsp.points.add(2)
        for p, (x, y) in zip(tsp.points, [(0, 0.12), (0.5, 0.08), (1, 0.008)]): p.co = (x, y, 0, 1)
        tob = bpy.data.objects.new("horn_taper", taper); link(tob); tob.hide_render = True; tob.hide_viewport = True
        cu.taper_object = tob
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
        o = bpy.data.objects.new("horn", cu); cu.materials.append(material)
        return link(o, self.hip)   # horns are re-parented to torso below
    def _glove(self, parent, white):
        uvsphere("glove", 0.15, (0, 0, 0), (1, 0.92, 0.9), white, parent)
        for k, (dx, dz) in enumerate([(-0.075, -0.07), (0.0, -0.095), (0.075, -0.07)]):
            uvsphere("finger", 0.062, (dx, -0.07, dz), (1, 1, 1), white, parent, seg=24, rings=14)
        uvsphere("thumb", 0.06, (0.11, -0.08, 0.04), (1, 1, 1), white, parent, seg=24, rings=14)
        uvsphere("cuff", 0.1, (0, 0, 0.11), (1, 1, 0.45), white, parent, seg=24, rings=12)
    def _shoe(self, parent, side, m):
        cont = empty("shoe_ctr", (0, 0, 0), parent); cont.rotation_euler = (0, 0, math.radians(-28 * side))
        rbox("sole", (0.3, 0.56, 0.12), (0, -0.06, 0.06), m["white"], cont, bevel=0.055)
        rbox("upper", (0.29, 0.38, 0.3), (0, 0.06, 0.22), m["black"], cont, bevel=0.1)
        uvsphere("toecap", 0.18, (0, -0.19, 0.11), (0.92, 1.2, 0.8), m["white"], cont, cut_below=-0.2)
        for k in range(3):
            rbox("lace", (0.2, 0.026, 0.024), (0, -0.14 + k * 0.07, 0.3 + k * 0.035), m["white"], cont, bevel=0.01, rot=(math.radians(-28), 0, 0))
        uvsphere("dot", 0.055, (side * 0.152, 0.1, 0.25), (0.3, 1, 1), m["white"], cont, seg=16, rings=10)
        rbox("sock", (0.19, 0.19, 0.18), (0, 0.08, 0.45), m["white"], cont, bevel=0.08)

    # -- posing
    def apply(self, **kw):
        s = self.state; s.update(kw)
        self.root.location = s["loc"]; self.root.rotation_euler = (0, 0, math.radians(s["rot_z"]))
        # the body leans/crouches on its own pivot (bottom of the body); feet stay planted
        sq = s["squash"]; self.hip.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        self.torso.location = (0, 0, self.BODY_Z - s.get("crouch", 0.0))
        self.torso.rotation_euler = (math.radians(s["lean"]), math.radians(s["tilt"]), 0)
        tm = self.torso.matrix_basis.copy()
        def T(p): return tm @ Vector(p)          # torso-local -> hip space
        # hands
        hp = s["hands"]
        presets = {
            "hips": ((-0.82, -0.06, 0.82), (0.82, -0.06, 0.82)),
            "up": ((-0.62, -0.05, 2.05), (0.62, -0.05, 2.05)),
            "out": ((-0.95, -0.1, 1.05), (0.95, -0.1, 1.05)),
            "wave": ((-0.66, -0.02, 0.70), (0.80, -0.12, 1.75)),
            "hold": ((-0.30, -0.45, 1.00), (0.25, -0.45, 1.00)),
            "down": ((-0.66, -0.05, 0.55), (0.66, -0.05, 0.55)),
        }
        hands = presets.get(hp, hp) if isinstance(hp, str) else hp
        for i, (h, p) in enumerate(zip(self.hands, hands)): h.location = p
        ft = s["feet"]
        feet = ((-0.34, 0, 0), (0.34, 0, 0)) if ft == "stand" else ft
        for f, p in zip(self.feet, feet): f.location = p
        # arm tubes: shoulder on body side -> elbow out -> wrist
        bz = self.BODY_Z
        for i, (arm, h) in enumerate(zip(self.arms, self.hands)):
            sx = -1 if i == 0 else 1
            sh = T((sx * 0.5, 0.0, 0.24)); w = Vector(h.location) + Vector((0, 0, 0.12))
            mid = (sh + w) / 2 + Vector((sx * 0.22, -0.04, 0.12))
            set_tube(arm, [sh, mid, w])
        for i, (leg, f) in enumerate(zip(self.legs, self.feet)):
            top = T(((-0.17 if i == 0 else 0.17), 0.0, 0.04)); bot = Vector(f.location) + Vector((0, 0.06, 0.52))
            knee = (top + bot) / 2 + Vector(((-1 if i == 0 else 1) * s.get("crouch", 0.0) * 0.6, -s.get("crouch", 0.0) * 0.5, 0))
            set_tube(leg, [top, knee, bot])
        # face
        lid = s["lids"]
        for e in self.lids:   # lid edge height in the eye's own space: 0 -> fully open, 1 -> closed
            lz = self.EYE_R * 1.02 - 2.05 * self.EYE_R * (1.0 if s["happy"] else lid)
            e.data.materials[0].node_tree.nodes["lid"].outputs[0].default_value = lz; self._lz = lz
        gx, gz = s["gaze"]
        for e in self.pupils:
            nodes = e.data.materials[0].node_tree.nodes
            nodes["gx"].outputs[0].default_value = gx * 1.6
            nodes["gz"].outputs[0].default_value = min(self._lz - 0.03, 0.0) + gz * 1.6
            nodes["pr2"].outputs[0].default_value = (0.0 if s["happy"] else s.get("pupil", 0.088)) ** 2
        for k, o in self.mouths.items():
            on = (k == s["mouth"]) and not (s["happy"] and k != "smile")
            o.scale = (1, 1, 1) if on else (0, 0, 0)
        if s["happy"]:
            self.mouths["smile"].scale = (1, 1, 1)
            for k, o in self.mouths.items():
                if k != "smile": o.scale = (0, 0, 0)
        for hpy in self.happy:
            hpy.scale = (1, 1, 1) if s["happy"] else (0, 0, 0)

    def key(self, frame, **kw):
        self.apply(**kw)
        for o, props in [(self.root, ("location", "rotation_euler")), (self.hip, ("scale",)), (self.torso, ("location", "rotation_euler"))]:
            for p in props: o.keyframe_insert(p, frame=frame)
        for o in self.hands + self.feet: o.keyframe_insert("location", frame=frame)
        for t in self.arms + self.legs: key_tube(t, frame)
        for e in self.lids: e.data.materials[0].node_tree.nodes["lid"].outputs[0].keyframe_insert("default_value", frame=frame)
        for e in self.pupils:
            for n in ("gx", "gz", "pr2"): e.data.materials[0].node_tree.nodes[n].outputs[0].keyframe_insert("default_value", frame=frame)
        prefs = bpy.context.preferences.edit; prev = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"     # expressions snap, they don't morph
        for o in list(self.mouths.values()) + self.happy:
            o.keyframe_insert("scale", frame=frame)
        prefs.keyframe_new_interpolation_type = prev

def lerp(a, b, t): return a + (b - a) * t

def build_bb(name="BB"):
    r = Rig(name)
    for h in r.horns: h.parent = r.torso; h.location = (0, 0, -r.BODY_Z)
    return r
