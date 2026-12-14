"""Scene building blocks: render setup, lights, camera, the rainy street, the gold B coin."""
import bpy, math, random, os
from mathutils import Vector
from model import mat, link, empty, uvsphere, rbox, tube

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")

def fresh(fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = fps
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.render.use_persistent_data = True; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"
    return sc

def world(color, strength=1.0):
    w = bpy.data.worlds.new("world"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
    bpy.context.scene.world = w
    return bg

def light(name, kind, loc, energy, color=(1, 1, 1), size=1.0, target=None, angle=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == "AREA": l.size = size
    if kind in ("POINT", "SPOT"): l.shadow_soft_size = size
    if kind == "SUN" and angle is not None: l.angle = angle
    o = bpy.data.objects.new(name, l); o.location = loc; link(o)
    if kind == "AREA": o.visible_glossy = False            # no big light-panel reflections in puddles
    if target is not None:
        c = o.constraints.new("TRACK_TO"); c.target = target if isinstance(target, bpy.types.Object) else empty(name + "_t", target)
    return o

class Cam:
    def __init__(self, lens=40, fstop=None):
        cam = bpy.data.cameras.new("cam"); cam.lens = lens; cam.sensor_width = 36
        self.o = bpy.data.objects.new("cam", cam); link(self.o); bpy.context.scene.camera = self.o
        self.t = empty("cam_target", (0, 0, 1))
        c = self.o.constraints.new("TRACK_TO"); c.target = self.t
        if fstop:
            cam.dof.use_dof = True; cam.dof.aperture_fstop = fstop; cam.dof.focus_object = self.t
    def key(self, f, pos, look, lens=None):
        self.o.location = pos; self.t.location = look
        self.o.keyframe_insert("location", frame=f); self.t.keyframe_insert("location", frame=f)
        if lens: self.o.data.lens = lens; self.o.data.keyframe_insert("lens", frame=f)

# ---------------------------------------------------------------- materials
def asphalt():
    m = bpy.data.materials.get("asphalt")
    if m: return m
    m = bpy.data.materials.new("asphalt"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.025, 0.026, 0.03, 1)
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.35; n.inputs["Detail"].default_value = 3
    r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.45; r.inputs["From Max"].default_value = 0.6
    r.inputs["To Min"].default_value = 0.04; r.inputs["To Max"].default_value = 0.55       # puddles = shiny patches
    nt.links.new(n.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    bn = N.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 60
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    nt.links.new(bn.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def windows_mat(name, wall, lit, seed):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*wall, 1); b.inputs["Roughness"].default_value = 0.8
    br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 3.2; br.inputs["Mortar Size"].default_value = 0.09
    br.offset = 0.0; br.squash = 1.0
    br.inputs["Color1"].default_value = (*lit, 1); br.inputs["Color2"].default_value = (0.0, 0.0, 0.0, 1)
    br.inputs["Bias"].default_value = -0.35
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (seed * 0.37, 0, seed * 0.11)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs["Fac"], inv.inputs[1])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    nt.links.new(br.outputs["Color"], mul.inputs[6]); nt.links.new(inv.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.5
    return m

# ---------------------------------------------------------------- props
def coin(name="coin", r=0.13, loc=(0, 0, 0)):
    """Gold BiFu coin. The returned empty is the coin's centre; the face points along local -Y."""
    import bmesh
    root = empty(name, loc)
    me = bpy.data.meshes.new(name + "_m"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=r * 0.22)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + "_disc", me); link(o, root); o.rotation_euler = (math.radians(90), 0, 0)
    me.materials.append(mat("coin_gold", (1.0, 0.7, 0.22), rough=0.18, metal=1.0))
    bv = o.modifiers.new("b", "BEVEL"); bv.width = r * 0.06; bv.segments = 3
    for p in me.polygons: p.use_smooth = True
    # rim ring + B glyph on both faces
    gm = bpy.data.materials.get("coin_glyph")
    if not gm:
        gm = bpy.data.materials.new("coin_glyph"); gm.use_nodes = True; nt = gm.node_tree; N = nt.nodes
        b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.55, 0.34, 0.06, 1); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.35
        tex = N.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(ASSETS, "b_glyph.png"))
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    for side in (-1, 1):
        pm = bpy.data.meshes.new("glyph"); s = r * 1.15
        pm.from_pydata([(-s / 2, 0, -s / 2), (s / 2, 0, -s / 2), (s / 2, 0, s / 2), (-s / 2, 0, s / 2)], [], [(0, 1, 2, 3)])
        pm.uv_layers.new(); uv = pm.uv_layers[0].data
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = (1 - c[0], c[1]) if side > 0 else c
        pm.materials.append(gm)
        g = bpy.data.objects.new("glyph", pm); link(g, root); g.location = (0, side * (r * 0.115 + 0.002), 0)
    return root

def street(seed=3):
    rnd = random.Random(seed)
    g = rbox("ground", (60, 60, 0.2), (0, 10, -0.1), asphalt(), bevel=0.0)
    for md in list(g.modifiers): g.modifiers.remove(md)
    walk = mat("sidewalk", (0.09, 0.09, 0.1), rough=0.35)
    rbox("sidewalk", (60, 3.2, 0.16), (0, 4.0, 0.08), walk, bevel=0.03)
    for i, x in enumerate(range(-24, 25, 4)):
        h = rnd.uniform(5, 14); w = rnd.uniform(3.2, 3.9)
        wall = rnd.choice([(0.05, 0.05, 0.06), (0.07, 0.06, 0.06), (0.04, 0.045, 0.055)])
        lit = rnd.choice([(1.0, 0.75, 0.45), (1.0, 0.85, 0.6), (0.7, 0.8, 1.0)])
        b = rbox(f"bld{i}", (w, 3.0, h), (x + rnd.uniform(-0.3, 0.3), 7.5 + rnd.uniform(0, 1.5), h / 2), windows_mat(f"win{i}", wall, lit, i), bevel=0.02)
        for md in list(b.modifiers): b.modifiers.remove(md)
    # street lamps
    pole = mat("pole", (0.02, 0.02, 0.022), rough=0.4, metal=0.6)
    for x in (-6, 5):
        rbox("pole", (0.1, 0.1, 4.2), (x, 3.0, 2.1), pole, bevel=0.03)
        rbox("arm", (0.9, 0.08, 0.08), (x - 0.4, 3.0, 4.15), pole, bevel=0.02)
        bulb = uvsphere("bulb", 0.14, (x - 0.8, 3.0, 4.0), (1, 1, 0.7), mat("bulb", (1, 0.8, 0.5), emit=(1.0, 0.72, 0.4), emit_strength=25))
        light("lamp", "POINT", (x - 0.8, 3.0, 3.85), 220, color=(1.0, 0.75, 0.45), size=0.3)
