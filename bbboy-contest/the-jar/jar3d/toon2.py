"""v2 characters for The Jar: each head, body, hand, shoe and hairdo is ONE continuous sculpted surface
(metaball field -> mesh -> subdivision), not stuck-on primitives. Features (mouth, brows, freckles, moustache)
are placed on the real surface by ray casting. Eyes are big, set low, sit in sockets, with geometry eyelids.

Shape language: each character gets a head shape (hs dict) and body shape (bs dict), so silhouettes differ.
Pose API is the same as the first kit: toon.key(frame, loc=, rot_z=, lean=, tilt=, head=(turn, tilt), hands=,
feet=, lids=, gaze=, mouth=, brows=, bob=). Units: adults ~2.3 tall, feet on z=0, facing -Y."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy
from mathutils import Vector, Euler
from model import mat, link, empty, uvsphere, rbox, tube, set_tube, key_tube

K = 1 / 0.575            # metaball radius for a wanted surface radius (stiffness 2, threshold 0.6)


# ------------------------------------------------------------------ sculpt-by-field
def blob(name, els, m, parent=None, res=0.016, sub=1, mats=None, assign=None):
    # no Subdivision modifier: Cycles 5.x OpenSubdiv path blows memory with many objects; polygonize finer instead
    if sub: res *= 0.72
    sub = 0
    """els: list of dicts t(BALL|ELLIPSOID), co, r (surface radius), s (x,y,z stretch), rot (deg xyz), neg, st.
    Returns a smooth mesh object. assign(face_center)->material index, with mats a list (overrides m)."""
    mb = bpy.data.metaballs.new(name + "_mb"); mb.resolution = res; mb.threshold = 0.6
    tmp = bpy.data.objects.new(name + "_mb", mb); bpy.context.scene.collection.objects.link(tmp)
    for d in els:
        e = mb.elements.new(type=d.get("t", "ELLIPSOID"))
        e.co = d["co"]; e.radius = d["r"] * K; e.stiffness = d.get("st", 2.0)
        sx, sy, sz = d.get("s", (1, 1, 1)); e.size_x, e.size_y, e.size_z = sx, sy, sz
        if "rot" in d: e.rotation = Euler(tuple(math.radians(a) for a in d["rot"])).to_quaternion()
        e.use_negative = d.get("neg", False)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp); bpy.data.metaballs.remove(mb)
    me.name = name
    for p in me.polygons: p.use_smooth = True
    if mats:
        for mm in mats: me.materials.append(mm)
        for p in me.polygons: p.material_index = assign(p.center)
    else:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, parent)
    if sub:
        s = o.modifiers.new("sub", "SUBSURF"); s.levels = sub; s.render_levels = sub; s.show_viewport = False
    return o

def E(co, r, s=(1, 1, 1), **kw):
    d = dict(t="ELLIPSOID", co=co, r=r, s=s); d.update(kw); return d


# ------------------------------------------------------------------ materials
def skin_mat(name, col, blush=0.0, blush_pts=((0.21, 0.13),)):
    """Skin with soft subsurface. blush>0 paints rosy cheeks in object space (symmetric in x)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=0.5)
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.18
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.03
    b.inputs["Specular IOR Level"].default_value = 0.4
    if blush:
        tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
        ax = N.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; L(sep.outputs["X"], ax.inputs[0])
        comb = N.new("ShaderNodeCombineXYZ"); L(ax.outputs[0], comb.inputs[0]); L(sep.outputs["Z"], comb.inputs[2])
        bx, bz = blush_pts[0]
        dist = N.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"; L(comb.outputs[0], dist.inputs[0])
        dist.inputs[1].default_value = (bx, 0, bz)
        mr = N.new("ShaderNodeMapRange"); L(dist.outputs["Value"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.1
        mr.inputs["To Min"].default_value = blush; mr.inputs["To Max"].default_value = 0.0
        mr.interpolation_type = "SMOOTHSTEP"
        front = N.new("ShaderNodeMath"); front.operation = "LESS_THAN"; L(sep.outputs["Y"], front.inputs[0]); front.inputs[1].default_value = -0.15
        f2 = N.new("ShaderNodeMath"); f2.operation = "MULTIPLY"; L(mr.outputs[0], f2.inputs[0]); L(front.outputs[0], f2.inputs[1])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L(f2.outputs[0], mix.inputs["Factor"])
        mix.inputs[6].default_value = (*col, 1); mix.inputs[7].default_value = (0.95, 0.28, 0.3, 1)
        L(mix.outputs[2], b.inputs["Base Color"])
    return m

def cloth_mat(name, col, rough=0.7, sheen=0.35, metal=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=rough, metal=metal, coat=coat)
    b = m.node_tree.nodes["Principled BSDF"]
    if sheen: b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.4
    return m

def hair_mat(name, col):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=0.38, coat=0.25)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Sheen Weight"].default_value = 0.2; b.inputs["Specular IOR Level"].default_value = 0.6
    b.inputs["Anisotropic"].default_value = 0.6
    return m

def eye_mat(name, iris, r):
    """Glossy eyeball in its own object space: iris + darker ring + pupil + catch-light, centred on (gx, gz)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.08; b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.03
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    def val(n, v):
        x = N.new("ShaderNodeValue"); x.name = n; x.outputs[0].default_value = v; return x.outputs[0]
    def op(o, a, bb):
        x = N.new("ShaderNodeMath"); x.operation = o
        for i, v in enumerate((a, bb)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L(v, x.inputs[i])
        return x.outputs[0]
    X, Y, Z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    gx, gz = val("gx", 0.0), val("gz", 0.0)
    dx = op("SUBTRACT", X, gx); dz = op("SUBTRACT", Z, gz)
    d2 = op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dz, dz))
    front = op("LESS_THAN", Y, 0.0)
    ir = 0.64 * r
    # soft iris gradient: lighter toward the bottom (Pixar look), dark limbal ring
    iris_m = op("MULTIPLY", op("LESS_THAN", d2, ir * ir), front)
    ring_m = op("MULTIPLY", iris_m, op("GREATER_THAN", d2, (0.84 * ir) ** 2))
    pup_m = op("MULTIPLY", op("LESS_THAN", d2, (0.48 * ir) ** 2), front)
    hx = op("SUBTRACT", dx, 0.28 * r); hz = op("SUBTRACT", dz, 0.3 * r)
    hi_m = op("MULTIPLY", op("LESS_THAN", op("ADD", op("MULTIPLY", hx, hx), op("MULTIPLY", hz, hz)), (0.15 * r) ** 2), front)
    hx2 = op("ADD", dx, 0.2 * r); hz2 = op("ADD", dz, 0.25 * r)
    hi2 = op("MULTIPLY", op("LESS_THAN", op("ADD", op("MULTIPLY", hx2, hx2), op("MULTIPLY", hz2, hz2)), (0.06 * r) ** 2), front)
    grad = op("MULTIPLY", op("SUBTRACT", 0.0, dz), 1.6 / r)    # 0 at centre, up to ~1 at the bottom
    grad = op("MAXIMUM", op("MINIMUM", grad, 1.0), 0.0)
    def mixc(fac, a, col):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L(fac, x.inputs["Factor"])
        if isinstance(a, tuple): x.inputs[6].default_value = (*a, 1)
        else: L(a, x.inputs[6])
        if isinstance(col, tuple): x.inputs[7].default_value = (*col, 1)
        else: L(col, x.inputs[7])
        return x.outputs[2]
    irc = mixc(grad, tuple(v * 0.7 for v in iris), tuple(min(1, v * 1.8 + 0.05) for v in iris))
    c = mixc(iris_m, (0.93, 0.92, 0.9), irc)
    c = mixc(ring_m, c, tuple(v * 0.25 for v in iris))
    c = mixc(pup_m, c, (0.004, 0.003, 0.003))
    hi = op("MAXIMUM", hi_m, hi2)
    c = mixc(hi, c, (1, 1, 1))
    L(c, b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    L(op("MULTIPLY", hi, 3.0), b.inputs["Emission Strength"])
    return m


# ------------------------------------------------------------------ small helpers
def sph(name, r, loc, scale, m, parent, seg=40, rings=24, rot=(0, 0, 0), cut_below=None):
    o = uvsphere(name, r, loc, scale, m, parent, seg=seg, rings=rings, cut_below=cut_below)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o

def taper(name, pts, radii, m, parent):
    o = tube(name, pts, 1.0, m, parent)
    for bp, r in zip(o.data.splines[0].bezier_points, radii): bp.radius = r
    return o

def capsule(name, p0, p1, r, m, parent):
    return tube(name, [p0, ((Vector(p0) + Vector(p1)) / 2)[:], p1], r, m, parent)

def torus(name, R, r, loc, m, parent, rot=(0, 0, 0), scale=(1, 1, 1)):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    segs, rings = 48, 14
    vs = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
           for b in [j * 2 * math.pi / rings for j in range(rings)]] for a in [i * 2 * math.pi / segs for i in range(segs)]]
    for i in range(segs):
        for j in range(rings):
            bm.faces.new((vs[i][j], vs[(i + 1) % segs][j], vs[(i + 1) % segs][(j + 1) % rings], vs[i][(j + 1) % rings]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, parent)
    o.location = loc; o.rotation_euler = tuple(math.radians(a) for a in rot); o.scale = scale
    return o

def cone(name, r1, r2, h, loc, m, parent, rot=(0, 0, 0), segs=48):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=h)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = min(r1, r2, h) * 0.25 + 0.004; bv.segments = 3
    o.modifiers.new("wn", "WEIGHTED_NORMAL")
    return o


# ------------------------------------------------------------------ the character
HS = dict(w=1.0, d=1.0, h=1.0, jaw=1.0, chin=0.0, cheek=1.0, nose="button", nose_s=1.0, ear=1.0, eye=1.0, eye_z=0.0, eye_x=1.0)
BS = dict(sh=1.0, ch=1.0, wa=1.0, hp=1.0, bel=1.0, neck=1.0, arm=1.0, leg=1.0)

class Toon:
    """spec keys: skin, iris, hair, shirt, pants, shoes, height (1 = adult ~2.3), head (head scale mult),
    hs (head shape), bs (body shape), sleeve, glove, cheeks (blush 0..1), lashes, brow_col, brow_w,
    collar (bool), belt (bool), build(callable(toon)) for hair/outfit extras."""
    def __init__(self, name, **spec):
        self.name = name; self.spec = spec
        H = spec.get("height", 1.0); hsc = spec.get("head", 1.0)
        hs = dict(HS); hs.update(spec.get("hs", {})); bs = dict(BS); bs.update(spec.get("bs", {}))
        self.H, self.hs, self.bs = H, hs, bs
        skc = spec.get("skin", (0.7, 0.4, 0.25))
        skin = skin_mat(f"{name}_skin", skc)
        face = skin_mat(f"{name}_face", skc, blush=spec.get("cheeks", 0.5) * 0.55,
                        blush_pts=((0.2 * hs["w"], 0.13),))
        shirt = cloth_mat(f"{name}_shirt", spec.get("shirt", (0.2, 0.4, 0.8)))
        pants = cloth_mat(f"{name}_pants", spec.get("pants", (0.15, 0.15, 0.2)))
        shoes = mat(f"{name}_shoes", spec.get("shoes", (0.08, 0.06, 0.05)), rough=0.3, coat=0.5)
        hairm = hair_mat(f"{name}_hair", spec.get("hair", (0.1, 0.05, 0.025)))
        sleeve = cloth_mat(f"{name}_sleeve", spec["sleeve"]) if "sleeve" in spec else shirt
        glove = skin if "glove" not in spec else mat(f"{name}_glove", spec["glove"], rough=0.6)
        lips = mat(f"{name}_mouth", (0.2, 0.025, 0.03), rough=0.4)
        self.m = dict(skin=skin, face=face, shirt=shirt, pants=pants, shoes=shoes, hair=hairm, sleeve=sleeve, glove=glove, lips=lips)

        self.root = empty(name)
        self.rig = empty(name + "_rig", (0, 0, 0), self.root); self.rig.scale = (H, H, H)
        self.hip = empty(name + "_hip", (0, 0, 0.62), self.rig)
        self.torso = empty(name + "_torso", (0, 0, 0), self.hip)
        self._body(bs, skin, shirt, pants, spec)
        self.head = empty(name + "_head", (0, 0, 0.9), self.torso); self.head.scale = (hsc, hsc, hsc)
        self._head(hs, face, spec)

        self.hands = [empty(f"{name}_hand{i}", parent=self.rig) for i in range(2)]
        for i, h in enumerate(self.hands):
            self._hand(h, -1 if i == 0 else 1, glove); h.scale = (1.25, 1.25, 1.25)
        self.feet = [empty(f"{name}_foot{i}", parent=self.rig) for i in range(2)]
        for i, f in enumerate(self.feet): self._shoe(f, shoes)
        aw = 0.068 * bs["arm"]; lw = 0.085 * bs["leg"]
        self.arms = [taper(f"{name}_arm{i}", [(0, 0, 0)] * 3, (aw * 1.15, aw, aw * 0.82), sleeve, self.rig) for i in range(2)]
        self.legs = [taper(f"{name}_leg{i}", [(0, 0, 0)] * 3, (lw * 1.15, lw, lw * 0.85), pants, self.rig) for i in range(2)]
        for i, sx in enumerate((-1, 1)):    # sleeve cuffs ride on the hand
            torus(f"{name}_cuff{i}", aw * 0.95, aw * 0.28, (0, 0, 0.045), sleeve, self.hands[i])
        self.props = {}
        self.state = dict(loc=(0, 0, 0), rot_z=0, lean=0, tilt=0, head=(0, 0), hands="down", feet="stand",
                          lids=0.12, gaze=(0, 0), mouth="smile", brows=0.0, bob=0.0)
        if spec.get("build"): spec["build"](self)
        self.apply()

    # -- body: chest, shoulders, belly, hips, neck all one surface; split into neck/shirt/pants by height
    def _body(self, bs, skin, shirt, pants, spec):
        sh, ch, wa, hp, bel = bs["sh"], bs["ch"], bs["wa"], bs["hp"], bs["bel"]
        els = [E((0, 0.0, 0.42), 0.27, (ch, 0.72, 0.9)),
               E((-0.24 * sh, 0.0, 0.56), 0.11), E((0.24 * sh, 0.0, 0.56), 0.11),
               E((0, -0.03 * bel, 0.2), 0.26, (wa, 0.78 * bel, 0.8)),
               E((0, 0.0, 0.0), 0.25, (hp, 0.78, 0.7)),
               E((0, 0.015, 0.76), 0.092 * bs["neck"], (1, 1, 1.5))]
        zw = spec.get("waist_z", 0.1)
        self.body = blob(self.name + "_body", els, None, self.torso, res=0.02, mats=[skin, shirt, pants],
                         assign=lambda c: 0 if c.z > 0.72 else (2 if c.z < zw else 1))
        if spec.get("collar", True):
            torus(self.name + "_collar", 0.1 * bs["neck"], 0.03, (0, 0.01, 0.7), shirt, self.torso, scale=(1, 1, 0.8))
        if spec.get("belt", True):
            torus(self.name + "_belt", 0.1, 0.02, (0, 0, zw), cloth_mat(self.name + "_beltm", tuple(c * 0.6 for c in spec.get("pants", (0.15, 0.15, 0.2))), rough=0.4),
                  self.torso, scale=(2.55 * min(wa, hp) * 1.02 + 0.0, 2.0, 1.0))
        self.zw = zw

    # -- head: skull, jaw, cheeks, chin, nose, ears in one field; eye sockets subtracted
    def _head(self, hs, face, spec):
        n = self.name; w, d, h = hs["w"], hs["d"], hs["h"]
        base = [E((0, 0.02, 0.34), 0.4, (w, 0.95 * d, h)),
                E((0, -0.05, 0.15), 0.32, (1.04 * hs["jaw"] * w, 0.86 * d, 0.72)),
                E((-0.19 * w, -0.2 * d, 0.13), 0.12 * hs["cheek"]), E((0.19 * w, -0.2 * d, 0.13), 0.12 * hs["cheek"])]
        if hs["chin"]:
            base.append(E((0, -0.2 * d, 0.0 - 0.04 * hs["chin"]), 0.1 * hs["chin"], (1.2, 0.9, 0.9)))
        er = 0.13 * hs["eye"]; self.ER = er
        ez = 0.29 + hs["eye_z"]; ex = 0.165 * hs["eye_x"] * w
        # measure where the face surface is at eye height (preliminary low-res head)
        pre = blob(n + "_pre", base, face, self.head, res=0.04, sub=0)
        bpy.context.view_layer.update()
        def hit(o, x, z):
            ok, loc, nor, _ = o.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
            return (loc, nor) if ok else (Vector((x, -0.4, z)), Vector((0, -1, 0)))
        ys = hit(pre, ex, ez)[0].y; yn = hit(pre, 0, 0.21)[0].y
        bpy.data.objects.remove(pre)
        els = list(base)
        ns = hs["nose_s"]; nt = hs["nose"]
        if nt == "button": els.append(E((0, yn + 0.015, 0.21), 0.062 * ns, (1.1, 1, 0.9), st=3))
        elif nt == "round": els.append(E((0, yn + 0.01, 0.2), 0.08 * ns, (1.15, 1, 1), st=3))
        elif nt == "long": els.append(E((0, yn - 0.01, 0.22), 0.07 * ns, (0.75, 1.6, 0.8), rot=(-10, 0, 0), st=3))
        elif nt == "pointy": els.append(E((0, yn - 0.03, 0.24), 0.06 * ns, (0.7, 1.9, 0.7), rot=(25, 0, 0), st=3))
        elif nt == "up": els.append(E((0, yn + 0.0, 0.22), 0.065 * ns, (0.9, 1.3, 0.8), rot=(28, 0, 0), st=3))
        for sx in (-1, 1):
            els.append(E((sx * 0.41 * w, 0.03, 0.26), 0.09 * hs["ear"], (0.5, 0.75, 1.1), rot=(0, sx * -15, 0), st=3))
            els.append(E((sx * ex, ys + 0.03, ez), er * 1.08, (1, 0.8, 1.05), neg=True, st=3))
        self.headmesh = blob(n + "_headm", els, face, self.head, res=0.014)
        bpy.context.view_layer.update()
        self._hitobj = self.headmesh
        # eyes with geometry lids
        iris = spec.get("iris", (0.25, 0.14, 0.06))
        lidm = skin_mat(f"{n}_lid", spec.get("skin", (0.7, 0.4, 0.25)))
        lashm = mat("lash", (0.015, 0.01, 0.008), rough=0.5)
        self.eyes, self.lids = [], []
        for i, sx in enumerate((-1, 1)):
            e = sph(f"{n}_eye{i}", er, (sx * ex, ys + 0.04, ez), (1.0, 0.8, 1.06), eye_mat(f"{n}_eye{i}", iris, er), self.head, seg=48, rings=32)
            e.rotation_euler = (0, 0, math.radians(sx * -8))
            up = sph(f"{n}_lidU{i}", er * 1.07, (0, 0, 0), (1, 1, 1), lidm, e, seg=48, rings=32, cut_below=0.0)
            up.modifiers.new("sol", "SOLIDIFY").thickness = 0.008
            lo = sph(f"{n}_lidL{i}", er * 1.05, (0, 0, 0), (1, 1, 1), lidm, e, seg=48, rings=32, cut_below=0.0)
            lo.rotation_euler = (math.radians(232), 0, 0)
            lo.modifiers.new("sol", "SOLIDIFY").thickness = 0.008
            # lid crease line: thin dark tube along the edge, gives the lid a readable edge
            pts = [(er * 1.08 * math.cos(a), -er * 1.08 * math.sin(a) * 0.98, 0.0) for a in [math.radians(t) for t in (10, 50, 90, 130, 170)]]
            taper(f"{n}_lidline{i}", pts, (0.4, 0.8, 1.0, 0.8, 0.4), lashm, up).data.bevel_depth = 0.006
            if spec.get("lashes"):
                outer = 1 if sx > 0 else -1
                lp = [(outer * er * 0.55, -er * 0.95, 0.0), (outer * er * 0.95, -er * 0.45, 0.01), (outer * er * 1.25, -er * 0.2, 0.06)]
                taper(f"{n}_lash{i}", lp, (0.6, 1.0, 0.3), lashm, up).data.bevel_depth = 0.012
            self.eyes.append(e); self.lids.append(up)
        # brows on the surface
        browc = hair_mat(f"{n}_brow", spec.get("brow_col", spec.get("hair", (0.1, 0.05, 0.025))))
        bw = spec.get("brow_w", 1.0)
        self.brows = []; self.brow_z = ez + er + 0.07
        for i, sx in enumerate((-1, 1)):
            loc, nor = self.surf(sx * ex, self.brow_z)
            b = empty(f"{n}_browpiv{i}", (loc + nor * 0.012)[:], self.head)
            pts = [(-sx * 0.075, 0.006, -0.012), (-sx * 0.02, -0.004, 0.006), (sx * 0.035, -0.002, 0.01), (sx * 0.08, 0.012, -0.012)]
            taper(f"{n}_brow{i}", pts, (0.75, 1.0, 0.85, 0.45), browc, b).data.bevel_depth = 0.024 * bw
            self.brows.append(b)
        self.brow_y = [b.location.y for b in self.brows]
        # mouths on the surface (swap by scale)
        mz = 0.105; lips = self.m["lips"]
        def arc(wd, dep, zc=mz, n_=7, lift=None):
            out = []
            for k in range(n_):
                t = k / (n_ - 1); x = -wd + 2 * wd * t
                z = zc - dep * math.sin(math.pi * t) + (lift(t) if lift else 0)
                loc, nor = self.surf(x, z); out.append((loc + nor * 0.006)[:])
            return out
        self.mouths = {
            "smile": taper(n + "_m_smile", arc(0.1, 0.045), (0.5, 0.9, 1, 1, 1, 0.9, 0.5), lips, self.head),
            "flat": taper(n + "_m_flat", arc(0.06, 0.004), (0.6, 1, 1, 1, 1, 1, 0.6), lips, self.head),
            "frown": taper(n + "_m_frown", arc(0.065, -0.028, zc=0.085), (0.5, 0.9, 1, 1, 1, 0.9, 0.5), lips, self.head),
            "smug": taper(n + "_m_smug", arc(0.075, 0.01, lift=lambda t: 0.035 * max(0, t - 0.45) ** 1.5 * 3), (0.5, 0.9, 1, 1, 1, 0.9, 0.5), lips, self.head),
        }
        for o in self.mouths.values(): o.data.bevel_depth = 0.013
        loc, nor = self.surf(0, mz - 0.02)
        om = empty(n + "_m_open", (loc + nor * -0.01)[:], self.head)
        sph(n + "_m_open_in", 0.075, (0, 0, 0), (1.15, 0.45, 0.85), lips, om, seg=32, rings=20)
        sph(n + "_m_tongue", 0.05, (0, -0.02, -0.03), (1.15, 0.45, 0.5), mat("tongue", (0.8, 0.22, 0.25), rough=0.4), om, seg=20, rings=12)
        sph(n + "_m_teeth", 0.06, (0, -0.012, 0.042), (1.1, 0.4, 0.3), mat("teeth", (0.95, 0.94, 0.9), rough=0.3), om, seg=20, rings=12)
        self.mouths["open"] = om

    def surf(self, x, z, front=True):
        """Point and normal on the head surface (head space) straight in front of (x, z)."""
        o = self._hitobj
        ok, loc, nor, _ = o.ray_cast(Vector((x, -2 if front else 2, z)), Vector((0, 1 if front else -1, 0)))
        if not ok: return Vector((x, -0.42, z)), Vector((0, -1, 0))
        return loc, nor

    def _hand(self, parent, side, m):
        els = [E((0, 0, -0.025), 0.058, (1.0, 0.62, 1.05))]
        for k, dx in enumerate((-0.036, -0.012, 0.012, 0.036)):
            ln = 0.085 if k in (1, 2) else 0.07
            els += [E((dx, -0.008, -0.07), 0.019, (1, 0.9, 1.3)), E((dx * 1.12, -0.018, -0.03 - ln), 0.018, (1, 0.9, 1.2))]
        els += [E((side * -0.05, -0.022, -0.02), 0.021, (1, 1, 1.2), rot=(0, side * 30, 0)), E((side * -0.07, -0.04, -0.055), 0.019)]
        blob(parent.name + "_h", els, m, parent, res=0.006, sub=1)

    def _shoe(self, parent, m):
        els = [E((0, -0.08, 0.06), 0.1, (1.0, 1.25, 0.62)), E((0, 0.05, 0.065), 0.09, (0.95, 1.0, 0.75))]
        blob(parent.name + "_s", els, m, parent, res=0.012, sub=1)

    def attach(self, key, obj_root):
        self.props[key] = obj_root; return obj_root

    # -- posing
    PRESETS = {
        "down": ((-0.45, -0.04, 0.55), (0.45, -0.04, 0.55)),
        "hips": ((-0.5, 0.02, 0.78), (0.5, 0.02, 0.78)),
        "front": ((-0.22, -0.42, 0.9), (0.22, -0.42, 0.9)),
        "hold": ((-0.18, -0.38, 0.86), (0.18, -0.38, 0.86)),
        "wave": ((-0.45, -0.04, 0.55), (0.62, -0.16, 1.62)),
        "phone": ((-0.45, -0.04, 0.55), (0.3, -0.62, 1.32)),
        "glass": ((-0.45, -0.04, 0.55), (0.32, -0.36, 1.1)),
        "up": ((-0.5, -0.06, 1.95), (0.5, -0.06, 1.95)),
        "cross": ((0.18, -0.33, 0.98), (-0.18, -0.35, 1.02)),
        "bow": ((-0.12, -0.32, 0.72), (0.12, -0.32, 0.74)),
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
        sh = self.bs["sh"]
        for i, (arm, h) in enumerate(zip(self.arms, self.hands)):
            sx = -1 if i == 0 else 1
            a0 = T((sx * 0.27 * sh, 0.0, 0.57)); w = Vector(h.location) + Vector((0, 0, 0.07))
            mid = (a0 + w) / 2 + Vector((sx * 0.1, 0.06, 0.0))
            set_tube(arm, [a0, mid, w])
        for i, (leg, f) in enumerate(zip(self.legs, self.feet)):
            top = T(((-0.14 if i == 0 else 0.14) * self.bs["hp"], 0.0, -0.05)); bot = Vector(f.location) + Vector((0, 0, 0.11))
            knee = (top + bot) / 2 + Vector((0, -0.03, 0))
            set_tube(leg, [top, knee, bot])
        ER = self.ER
        for e, lid in zip(self.eyes, self.lids):
            nd = e.data.materials[0].node_tree.nodes
            nd["gx"].outputs[0].default_value = s["gaze"][0] * ER * 0.45
            nd["gz"].outputs[0].default_value = s["gaze"][1] * ER * 0.45
            lid.rotation_euler = (math.radians(-38 + 125 * (s["lids"] - 0.12) / 0.88), 0, 0)
        for i, b in enumerate(self.brows):
            sx = -1 if i == 0 else 1
            b.location.z = self.brow_z + 0.045 * s["brows"] + (0.0)
            b.rotation_euler = (0, math.radians(sx * 16 * max(-s["brows"], 0) - sx * 9 * max(s["brows"], 0)), 0)
        for k, o in self.mouths.items():
            o.scale = (1, 1, 1) if k == s["mouth"] else (0, 0, 0)

    def key(self, f, **kw):
        self.apply(**kw)
        for o, props in [(self.root, ("location", "rotation_euler")), (self.hip, ("location", "rotation_euler")), (self.head, ("rotation_euler",))]:
            for p in props: o.keyframe_insert(p, frame=f)
        for o in self.hands + self.feet: o.keyframe_insert("location", frame=f)
        for t in self.arms + self.legs: key_tube(t, f)
        for e, lid in zip(self.eyes, self.lids):
            for nn in ("gx", "gz"): e.data.materials[0].node_tree.nodes[nn].outputs[0].keyframe_insert("default_value", frame=f)
            lid.keyframe_insert("rotation_euler", frame=f)
        for b in self.brows: b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)
        for o in self.mouths.values(): o.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------ hair: one sculpted mass per style
def hair(t, style="short", extra=(), col=None, low=True, face_cut=1.0):
    """Sculpted hair mass: scalp shell + style clumps, with the face and (optionally) the jaw sides carved away."""
    hs = t.hs; w, d, h = hs["w"], hs["d"], hs["h"]
    els = [E((0, 0.05, 0.37), 0.4, (w * 1.08, d * 1.06, h * 1.05))]
    S = {
        "short": [E((0.04, -0.2, 0.68), 0.13, (1.6, 1.0, 0.7), rot=(-15, 0, -8))],
        "part": [E((-0.12, -0.22, 0.66), 0.13, (1.4, 1.0, 0.75), rot=(-10, 0, 20)), E((0.15, -0.18, 0.7), 0.12, (1.3, 1.0, 0.7), rot=(-12, 0, -10))],
        "quiff": [E((0.03, -0.24, 0.73), 0.15, (1.5, 1.0, 0.8), rot=(-30, 0, 0)), E((0.0, -0.1, 0.78), 0.14, (1.3, 1.1, 0.7))],
        "slick": [E((0, 0.05, 0.62), 0.3, (1.1 * w, 1.15, 0.55))],
        "bun": [E((0, 0.22, 0.8), 0.15), E((-0.2, -0.24, 0.6), 0.08), E((0.0, -0.3, 0.63), 0.08), E((0.2, -0.24, 0.6), 0.08)],
        "pony": [E((-0.16, -0.3, 0.56), 0.1, (1.3, 0.8, 0.9), rot=(0, 0, 25)), E((0.06, -0.33, 0.58), 0.1, (1.4, 0.8, 0.9), rot=(0, 0, -10)),
                 E((0.22, -0.26, 0.54), 0.09, (1.0, 0.8, 1.0)), E((0, 0.42, 0.5), 0.1), E((0, 0.5, 0.28), 0.13, (0.8, 0.8, 1.6), rot=(-20, 0, 0))],
        "wavy": [E((-0.34 * w, 0.02, 0.28), 0.16, (0.8, 1.1, 1.4)), E((0.34 * w, 0.02, 0.28), 0.16, (0.8, 1.1, 1.4)),
                 E((-0.34 * w, 0.06, 0.06), 0.14, (0.9, 1.0, 1.0)), E((0.34 * w, 0.06, 0.06), 0.14, (0.9, 1.0, 1.0)),
                 E((0, 0.3, 0.15), 0.2, (1.5, 0.8, 1.2)), E((-0.1, -0.3, 0.64), 0.13, (1.6, 0.8, 0.7), rot=(-15, 0, 20))],
        "updo": [E((0, 0.1, 0.86), 0.2, (1.05, 1.0, 0.85)), E((0, 0.18, 0.98), 0.12)],
        "sides": [E((-0.39 * w, 0.04, 0.33), 0.1, (0.7, 1.2, 1.1)), E((0.39 * w, 0.04, 0.33), 0.1, (0.7, 1.2, 1.1)),
                  E((-0.28, 0.3, 0.3), 0.1), E((0.28, 0.3, 0.3), 0.1), E((0, 0.4, 0.3), 0.11)],
        "curls": [E((x, y, z), 0.085) for (x, y, z) in [(-0.3, -0.15, 0.6), (-0.15, -0.28, 0.66), (0.0, -0.3, 0.68), (0.15, -0.28, 0.66), (0.3, -0.15, 0.6),
                                                        (-0.38, 0.05, 0.48), (0.38, 0.05, 0.48), (-0.25, 0.25, 0.62), (0.25, 0.25, 0.62), (0, 0.3, 0.7), (0, 0.0, 0.8)]],
        "bald": [],
    }
    els += S[style] + list(extra)
    # carve the face: forehead hairline + face front + below the ears
    els.append(E((0, -0.44 * d, 0.2), 0.4 * face_cut, (1.0 * w, 0.95, 0.9), neg=True, st=2.5))
    if low:
        els.append(E((0, 0.03, -0.04), 0.4, (1.3 * w, 1.25, 0.72), neg=True, st=2.5))
    if style == "slick" or style == "bald":
        pass
    m = t.m["hair"] if col is None else hair_mat(t.name + "_hairc", col)
    o = blob(t.name + "_hair", els, m, t.head, res=0.014)
    return o


# ------------------------------------------------------------------ outfit pieces
def ball_cap(t, col, backwards=True, logo=None):
    m = cloth_mat(t.name + "_cap", col, rough=0.6)
    hs = t.hs
    crown = blob(t.name + "_capcrown", [E((0, 0.05, 0.42), 0.46, (1.06 * hs["w"], 1.06 * hs["d"], 0.88 * hs["h"])),
                                        E((0, 0.05, 0.06) if backwards else (0, -0.22, 0.22), 0.46, (1.6, 1.6, 0.6), neg=True, st=3)], m, t.head, res=0.014)
    y, z = (0.46, 0.4) if backwards else (-0.47, 0.56)
    brim = blob(t.name + "_capbrim", [E((0, y, z), 0.2, (1.1, 0.85, 0.1))], m, t.head, res=0.01)
    brim.rotation_euler = (math.radians(-4 if not backwards else 8), 0, 0)
    sph(t.name + "_capbtn", 0.035, (0, 0.05, 0.4 + 0.42 * 0.88 * hs["h"] - 0.01), (1, 1, 0.6), m, t.head, seg=16, rings=10)
    return crown

def apron(t, col, big=False, pocket=True):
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
    bs = t.bs
    o.location = (0, 0.0, 0.22); o.scale = (0.36 * max(bs["ch"], bs["wa"], bs["hp"]), 0.27 * bs["bel"], 0.62 if big else 0.55)
    o.modifiers.new("solid", "SOLIDIFY").thickness = 0.03
    o.modifiers.new("sub", "SUBSURF").levels = 1
    tie = cloth_mat(t.name + "_apron_tie", tuple(c * 0.75 for c in col))
    for sx in (-1, 1):
        tube(f"{t.name}_apron_strap{sx}", [(sx * 0.14, -0.22, 0.58), (sx * 0.12, -0.1, 0.74), (sx * 0.09, 0.05, 0.74)], 0.02, tie, t.torso)
    if pocket:
        rbox(t.name + "_apron_pocket", (0.22, 0.03, 0.13), (0, -0.29 * bs["bel"], 0.0), tie, t.torso, bevel=0.02)
    return o

def bow_tie(t, col, z=0.7):
    m = mat(t.name + "_bow", col, rough=0.3, coat=0.5)
    piv = empty(t.name + "_bowtie", (0, -0.2, z), t.torso)
    blob(t.name + "_bowm", [E((-0.07, 0, 0), 0.06, (1.2, 0.5, 0.85), rot=(0, 10, 0)), E((0.07, 0, 0), 0.06, (1.2, 0.5, 0.85), rot=(0, -10, 0)),
                            E((0, -0.01, 0), 0.03)], m, piv, res=0.006)
    return piv

def glasses(t, col=(0.05, 0.05, 0.06), shades=False):
    m = mat(t.name + "_glasses", col, rough=0.25, metal=0.6)
    e0 = t.eyes[1]
    y = e0.location.y - t.ER * 0.8 - 0.03
    piv = empty(t.name + "_glasses", (0, y, e0.location.z), t.head)
    R = t.ER * 1.2
    for sx in (-1, 1):
        torus(f"{t.name}_rim{sx}", R, 0.012, (sx * abs(e0.location.x), 0, 0), m, piv, rot=(90, 0, 0))
        if shades:
            sph(f"{t.name}_lens{sx}", R, (sx * abs(e0.location.x), 0.004, 0), (1, 0.12, 0.88), mat("shade_lens", (0.015, 0.015, 0.02), rough=0.04, coat=1.0), piv)
        loc, _ = t.surf(sx * (t.hs["w"] * 0.4), e0.location.z)
        capsule(f"{t.name}_arm{sx}g", (sx * (abs(e0.location.x) + R), 0, 0), (sx * t.hs["w"] * 0.4, 0.3, 0.02), 0.009, m, piv)
    gap = abs(e0.location.x) - R
    capsule(t.name + "_bridge", (-gap, 0, 0.015), (gap, 0, 0.015), 0.01, m, piv)
    return piv

def phone(parent, loc=(0, -0.06, -0.06), col=(0.9, 0.75, 0.8)):
    p = empty("phone", loc, parent)
    rbox("phone_body", (0.09, 0.012, 0.17), (0, 0, 0), mat("phone_case", col, rough=0.3, coat=0.5), p, bevel=0.012)
    rbox("phone_screen", (0.08, 0.004, 0.155), (0, 0.009, 0), mat("phone_screen", (0.1, 0.2, 0.4), emit=(0.5, 0.75, 1.0), emit_strength=2.0), p, bevel=0.004)
    return p

def flute_glass(parent, loc=(0, -0.05, 0.02)):
    g = empty("flute", loc, parent)
    gl = mat("flute_glass", (0.95, 0.97, 1.0), rough=0.02)
    gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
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
