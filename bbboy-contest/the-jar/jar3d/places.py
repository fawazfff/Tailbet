"""The Jar v2 places. Night market street (with the hotel tower at the end), shared materials and props.
Street runs along +Y; shop facades face the street at x = +-HALF; camera usually stands near y=0 looking +Y."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy, bmesh
from mathutils import Vector
from model import mat, link, empty, uvsphere, rbox, tube
from sets import light
from toon2 import E, blob, cloth_mat, cone, torus, taper

CJK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
HALF = 4.2          # facade distance from the street centre line


# ------------------------------------------------------------------ material kit
def emit(name, col, s, base=None):
    m = bpy.data.materials.get(name)
    if m: return m
    return mat(name, base or tuple(c * 0.3 for c in col), emit=col, emit_strength=s, rough=0.5)

def neon(name, col, s=12):
    return emit(name, col, s, base=col)

def glass(name="glass", tint=(0.85, 0.9, 0.95), rough=0.03, trans=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, tint, rough=rough)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.45
    return m

def _nodes(m):
    nt = m.node_tree; return nt, nt.nodes, nt.links.new, nt.nodes["Principled BSDF"]

def plaster(name, col, grime=0.5, scale=1.0):
    """Painted plaster with dirt streaks running down and a darker base."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=0.85); nt, N, L, b = _nodes(m)
    tc = N.new("ShaderNodeTexCoord")
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6 * scale; n1.inputs["Detail"].default_value = 8
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3, 3, 0.4)   # vertical streaks
    L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], n1.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    base = N.new("ShaderNodeMapRange"); L(sep.outputs["Z"], base.inputs["Value"])
    base.inputs["From Min"].default_value = 0; base.inputs["From Max"].default_value = 1.2
    base.inputs["To Min"].default_value = 0.55; base.inputs["To Max"].default_value = 1.0
    mr = N.new("ShaderNodeMapRange"); L(n1.outputs["Fac"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.7
    mr.inputs["To Min"].default_value = 1.0 - grime * 0.55; mr.inputs["To Max"].default_value = 1.0
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; L(mr.outputs[0], mul.inputs[0]); L(base.outputs[0], mul.inputs[1])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = (*col, 1)
    cc = N.new("ShaderNodeCombineColor"); [L(mul.outputs[0], cc.inputs[i]) for i in range(3)]
    L(cc.outputs[0], mix.inputs[7]); L(mix.outputs[2], b.inputs["Base Color"])
    bn = N.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 40; bn.inputs["Detail"].default_value = 6
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15
    L(bn.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def cobbles(name="cobbles", wet=0.8):
    """Wet cobblestones: voronoi stones, dark grout, puddles (near-mirror) from a noise mask."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, (0.05, 0.045, 0.04), rough=0.4); nt, N, L, b = _nodes(m)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.6, 1.8, 1)
    L(tc.outputs["Object"], mp.inputs[0])
    vor = N.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 3.0
    vor.inputs["Randomness"].default_value = 0.6
    L(mp.outputs[0], vor.inputs["Vector"])
    vc = N.new("ShaderNodeTexVoronoi"); vc.inputs["Scale"].default_value = 3.0; vc.inputs["Randomness"].default_value = 0.6; L(mp.outputs[0], vc.inputs["Vector"])
    grout = N.new("ShaderNodeMapRange"); L(vor.outputs["Distance"], grout.inputs["Value"])
    grout.inputs["From Min"].default_value = 0.0; grout.inputs["From Max"].default_value = 0.09
    grout.inputs["To Min"].default_value = 0.0; grout.inputs["To Max"].default_value = 1.0
    # stone colour varies per cell
    ramp = N.new("ShaderNodeValToRGB"); L(vc.outputs["Color"], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = (0.035, 0.032, 0.03, 1); ramp.color_ramp.elements[1].color = (0.11, 0.095, 0.08, 1)
    mixg = N.new("ShaderNodeMix"); mixg.data_type = "RGBA"; L(grout.outputs[0], mixg.inputs["Factor"])
    mixg.inputs[6].default_value = (0.012, 0.011, 0.01, 1); L(ramp.outputs[0], mixg.inputs[7])
    L(mixg.outputs[2], b.inputs["Base Color"])
    # puddles
    pn = N.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 0.22; pn.inputs["Detail"].default_value = 4
    pr = N.new("ShaderNodeMapRange"); L(pn.outputs["Fac"], pr.inputs["Value"])
    pr.inputs["From Min"].default_value = 0.5 - wet * 0.12; pr.inputs["From Max"].default_value = 0.56 - wet * 0.12
    pr.inputs["To Min"].default_value = 0.0; pr.inputs["To Max"].default_value = 1.0
    rough = N.new("ShaderNodeMapRange"); L(pr.outputs[0], rough.inputs["Value"])
    rough.inputs["To Min"].default_value = 0.32; rough.inputs["To Max"].default_value = 0.02
    L(rough.outputs[0], b.inputs["Roughness"])
    # bump: stones domed, flattened where puddles sit
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L(pr.outputs[0], inv.inputs[1])
    bs = N.new("ShaderNodeMath"); bs.operation = "MULTIPLY"; L(inv.outputs[0], bs.inputs[0]); bs.inputs[1].default_value = 0.6
    bump = N.new("ShaderNodeBump"); L(bs.outputs[0], bump.inputs["Strength"]); L(grout.outputs[0], bump.inputs["Height"])
    L(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.0
    return m

def stripes(name, c1, c2, n=8, axis="X"):
    m = bpy.data.materials.get(name)
    if m: return m
    m = cloth_mat(name, c1, rough=0.8, sheen=0.3); nt, N, L, b = _nodes(m)
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; L(sep.outputs[axis], mul.inputs[0]); mul.inputs[1].default_value = n
    fr = N.new("ShaderNodeMath"); fr.operation = "PINGPONG"; L(mul.outputs[0], fr.inputs[0]); fr.inputs[1].default_value = 1.0
    st = N.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; L(fr.outputs[0], st.inputs[0]); st.inputs[1].default_value = 0.5
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L(st.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*c1, 1); mix.inputs[7].default_value = (*c2, 1); L(mix.outputs[2], b.inputs["Base Color"])
    return m

def paper_lantern_mat(name, col, s=6.0):
    """Glowing paper with darker ribs (wave texture along Z) — reads as a real paper lantern."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, tuple(c * 0.25 for c in col), rough=0.7); nt, N, L, b = _nodes(m)
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 6.0; L(tc.outputs["Object"], wv.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); L(wv.outputs["Fac"], mr.inputs["Value"])
    mr.inputs["To Min"].default_value = s * 0.45; mr.inputs["To Max"].default_value = s
    b.inputs["Emission Color"].default_value = (*col, 1); L(mr.outputs[0], b.inputs["Emission Strength"])
    return m


# ------------------------------------------------------------------ geometry helpers
def cjk(body, loc, size, m, rot=(90, 0, 0), extrude=0.02, parent=None, vertical=False):
    cu = bpy.data.curves.new("cjk", "FONT"); cu.size = size; cu.extrude = extrude
    cu.body = "\n".join(body) if vertical else body
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if vertical: cu.space_line = 0.9
    try: cu.font = bpy.data.fonts.load(CJK, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new("cjk_" + body, cu); link(o, parent); o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    cu.materials.append(m)
    return o

def box(name, size, loc, m, parent=None, bevel=0.01, rot=(0, 0, 0), segs=3):
    """Cheap box: no subsurf; bevel 0 -> flat 6 faces, else a light bevel with weighted normals."""
    o = rbox(name, size, loc, m, parent, bevel=max(bevel, 1e-4), rot=tuple(math.radians(a) for a in rot))
    o.modifiers.remove(o.modifiers["sub"])
    if bevel <= 0.005:
        o.modifiers.remove(o.modifiers["bevel"])
        for p in o.data.polygons: p.use_smooth = False
    else:
        o.modifiers["bevel"].segments = segs
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    return o

def catenary(p0, p1, sag, n=12):
    p0, p1 = Vector(p0), Vector(p1)
    return [(p0.lerp(p1, i / (n - 1)) - Vector((0, 0, sag * 4 * (i / (n - 1)) * (1 - i / (n - 1)))))[:] for i in range(n)]

def bulbs_mesh(name, pts, r, m, parent=None):
    """Many small spheres in ONE mesh (fairy lights, lantern strings)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for p in pts:
        g = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
        bmesh.ops.translate(bm, verts=g["verts"], vec=Vector(p))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, parent); return o


# ------------------------------------------------------------------ props
def paper_lantern(name, loc, col=(1.0, 0.18, 0.06), r=0.32, parent=None, lamp=0.0):
    root = empty(name, loc, parent)
    blob(name + "_body", [E((0, 0, 0), r, (1, 1, 1.18))], paper_lantern_mat("lantern_" + str(col), col, s=0.7), root, res=r / 10, sub=1)
    dark = mat("lantern_cap", (0.06, 0.02, 0.01), rough=0.4, coat=0.4)
    gold = mat("lantern_gold", (0.9, 0.55, 0.15), rough=0.3, metal=0.9)
    for z in (r * 1.15, -r * 1.15):
        o = box(name + "_cap", (r * 0.9, r * 0.9, r * 0.16), (0, 0, z), dark, root, bevel=r * 0.06)
    for k in range(5):
        a = k / 5 * math.tau
        tube(name + "_tas", [(0.02 * math.cos(a), 0.02 * math.sin(a), -r * 1.22), (0.03 * math.cos(a), 0.03 * math.sin(a), -r * 1.9)], 0.008, mat("tassel", (0.8, 0.05, 0.03), rough=0.8), root)
    box(name + "_knot", (0.05, 0.05, 0.08), (0, 0, -r * 1.3), gold, root, bevel=0.01)
    if lamp:
        l = light(name + "_L", "POINT", (0, 0, 0), lamp, color=(1.0, 0.45, 0.2), size=r * 0.7); l.parent = root
    return root

def plant_pot(name, loc, parent=None, s=1.0, seed=0):
    rnd = random.Random(seed); root = empty(name, loc, parent)
    cone(name + "_pot", 0.12 * s, 0.17 * s, 0.25 * s, (0, 0, 0.125 * s), mat("terracotta", (0.5, 0.17, 0.07), rough=0.8), root)
    els = [E((rnd.uniform(-0.1, 0.1) * s, rnd.uniform(-0.1, 0.1) * s, (0.3 + rnd.uniform(0, 0.25)) * s), rnd.uniform(0.09, 0.14) * s) for _ in range(6)]
    blob(name + "_leaves", els, mat("leaves", (0.05, 0.22, 0.05), rough=0.6), root, res=0.02 * s)
    return root

def ac_unit(name, loc, rot_z, parent=None):
    root = empty(name, loc, parent); root.rotation_euler = (0, 0, math.radians(rot_z))
    box(name + "_box", (0.8, 0.32, 0.55), (0, -0.16, 0), mat("ac_white", (0.62, 0.62, 0.6), rough=0.5), root, bevel=0.02)
    torus(name + "_fan", 0.17, 0.015, (0.12, -0.325, 0), mat("ac_grill", (0.15, 0.15, 0.15), rough=0.5), root, rot=(90, 0, 0))
    uvsphere(name + "_fanc", 0.17, (0.12, -0.31, 0), (1, 0.05, 1), mat("ac_dark", (0.03, 0.03, 0.03), rough=0.6), root)
    return root

def crates(name, loc, parent=None, seed=0, n=3):
    rnd = random.Random(seed); root = empty(name, loc, parent)
    cols = [(0.15, 0.35, 0.7), (0.7, 0.15, 0.1), (0.25, 0.5, 0.2), (0.55, 0.35, 0.15)]
    z = 0
    for k in range(n):
        s = rnd.uniform(0.45, 0.6)
        box(f"{name}{k}", (s, s * 0.8, s * 0.6), (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), z + s * 0.3), mat(f"crate{k%4}", cols[(k + seed) % 4], rough=0.6), root, bevel=0.02,
            rot=(0, 0, rnd.uniform(-12, 12)))
        z += s * 0.6
    return root

def food_tray(name, loc, kind, parent=None, seed=0):
    """Small heaps of street food on a tray: dumplings, skewers, buns, fruit."""
    rnd = random.Random(seed); root = empty(name, loc, parent)
    box(name + "_tray", (0.7, 0.45, 0.04), (0, 0, 0.02), mat("tray_steel", (0.7, 0.7, 0.72), rough=0.25, metal=1.0), root, bevel=0.01)
    if kind == "dumpling":
        m = mat("dough", (0.92, 0.85, 0.7), rough=0.55)
        for i in range(12):
            x, y = -0.25 + (i % 4) * 0.17, -0.13 + (i // 4) * 0.13
            blob(f"{name}_d{i}", [E((x, y, 0.07), 0.055, (1.2, 0.9, 0.7)), E((x, y, 0.11), 0.025, (1.6, 0.6, 0.8))], m, root, res=0.01, sub=0)
    elif kind == "bun":
        m = mat("bun", (0.97, 0.93, 0.86), rough=0.6)
        for i in range(6):
            x, y = -0.22 + (i % 3) * 0.22, -0.1 + (i // 3) * 0.2
            blob(f"{name}_b{i}", [E((x, y, 0.09), 0.085, (1, 1, 0.75))], m, root, res=0.012, sub=0)
    elif kind == "skewer":
        meat = mat("meat", (0.45, 0.13, 0.04), rough=0.35, coat=0.5); stick = mat("stick", (0.8, 0.65, 0.4), rough=0.7)
        for i in range(8):
            x = -0.28 + i * 0.08
            tube(f"{name}_st{i}", [(x, -0.2, 0.06), (x, 0.2, 0.06)], 0.006, stick, root)
            for k in range(4):
                uvsphere(f"{name}_m{i}{k}", 0.035, (x, -0.1 + k * 0.08, 0.07), (1, 1, 0.8), meat, root, seg=12, rings=8)
    elif kind == "fruit":
        cols = [(0.9, 0.3, 0.02), (0.85, 0.05, 0.05), (0.95, 0.75, 0.05), (0.3, 0.6, 0.05)]
        for i in range(14):
            c = cols[i % 4]
            uvsphere(f"{name}_f{i}", rnd.uniform(0.05, 0.07), (rnd.uniform(-0.28, 0.28), rnd.uniform(-0.17, 0.17), 0.08 + (i // 8) * 0.05), (1, 1, 1),
                     mat(f"fruit{i%4}", c, rough=0.35, coat=0.3), root, seg=16, rings=10)
    return root

def steam_mat():
    m = bpy.data.materials.get("steam_vol")
    if m: return m
    m = bpy.data.materials.new("steam_vol"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    N.remove(N["Principled BSDF"])
    v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = 0.0; v.inputs["Color"].default_value = (1, 0.95, 0.9, 1)
    tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 6; no.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; nt.links.new(no.outputs["Fac"], mul.inputs[0]); nt.links.new(gr.outputs["Fac"], mul.inputs[1])
    mr = N.new("ShaderNodeMapRange"); nt.links.new(mul.outputs[0], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = 0.15; mr.inputs["From Max"].default_value = 0.5; mr.inputs["To Max"].default_value = 6.0
    nt.links.new(mr.outputs[0], v.inputs["Density"])
    nt.links.new(v.outputs[0], N["Material Output"].inputs["Volume"])
    return m

def steam(name, loc, parent=None, h=0.9, r=0.3):
    o = uvsphere(name, 1.0, loc, (r, r, h / 2), steam_mat(), parent, seg=16, rings=10)
    o.location = (loc[0], loc[1], loc[2] + h / 2)
    return o


# ------------------------------------------------------------------ shophouse
SIGNS = ["面馆", "饺子", "茶", "包子", "烧烤", "夜市", "糖水", "福", "水果", "粥"]
NEON = [(1.0, 0.15, 0.25), (0.1, 0.85, 1.0), (1.0, 0.6, 0.05), (0.6, 0.2, 1.0), (0.2, 1.0, 0.45), (1.0, 0.85, 0.3)]
WALLS = [(0.55, 0.42, 0.3), (0.32, 0.45, 0.42), (0.6, 0.32, 0.25), (0.62, 0.55, 0.42), (0.35, 0.33, 0.42), (0.55, 0.5, 0.36)]

def shophouse(name, side, y, width, floors, seed, parent=None, sign=None):
    """A 2-4 storey shophouse facade facing the street. side=-1 left (x<0), +1 right."""
    rnd = random.Random(seed)
    root = empty(name, (side * HALF, y + width / 2, 0), parent)
    root.rotation_euler = (0, 0, math.radians(90 if side < 0 else -90))   # local -Y faces the street
    FH = 3.1; H = floors * FH + 0.6
    wall = plaster(f"wall{seed % len(WALLS)}", WALLS[seed % len(WALLS)], grime=0.6)
    trim = mat("trim_dark", (0.07, 0.06, 0.05), rough=0.6)
    W = width
    # upper body (behind facade line) and side piers of the ground floor
    box(name + "_upper", (W, 6.0, H - FH), (0, 3.0, FH + (H - FH) / 2), wall, root, bevel=0.0)
    for sx in (-1, 1):
        box(name + "_pier", (0.35, 0.5, FH), (sx * (W / 2 - 0.175), 0.25, FH / 2), wall, root, bevel=0.02)
    box(name + "_beam", (W, 0.45, 0.35), (0, 0.2, FH - 0.17), wall, root, bevel=0.02)
    box(name + "_cornice", (W + 0.1, 0.35, 0.18), (0, -0.1, H), trim, root, bevel=0.02)
    for f in range(1, floors):
        box(name + f"_ledge{f}", (W, 0.25, 0.1), (0, -0.08, f * FH), trim, root, bevel=0.01)
    # shop interior: lit back wall, shelves with goods, counter
    inner = (1.0, 0.72, 0.42) if rnd.random() < 0.7 else (0.85, 0.95, 1.0)
    box(name + "_back", (W - 0.7, 0.1, FH - 0.4), (0, 3.0, (FH - 0.4) / 2), emit(f"shop_back{seed%3}", inner, 0.25, base=tuple(c * 0.35 for c in inner)), root, bevel=0)
    box(name + "_floorin", (W - 0.7, 3.0, 0.05), (0, 1.5, 0.02), mat("tile_in", (0.12, 0.08, 0.06), rough=0.35), root, bevel=0)
    box(name + "_ceilin", (W - 0.7, 3.0, 0.05), (0, 1.5, FH - 0.38), mat("ceil_in", (0.15, 0.1, 0.07), rough=0.8), root, bevel=0)
    for sx in (-1, 1):
        box(name + "_sidein", (0.05, 3.0, FH - 0.4), (sx * (W / 2 - 0.35), 1.5, (FH - 0.4) / 2), plaster("inwall", (0.3, 0.2, 0.13), 0.5), root, bevel=0)
    shelfm = mat("shelf_wood", (0.3, 0.15, 0.06), rough=0.6)
    for k in range(3):
        z = 0.7 + k * 0.6
        box(name + f"_shelf{k}", (W - 1.0, 0.35, 0.04), (0, 2.75, z), shelfm, root, bevel=0)
        x = -W / 2 + 0.7
        while x < W / 2 - 0.7:
            s = rnd.uniform(0.12, 0.22)
            c = rnd.choice([(0.8, 0.1, 0.08), (0.9, 0.7, 0.1), (0.1, 0.4, 0.75), (0.9, 0.9, 0.85), (0.2, 0.55, 0.2)])
            box(name + "_good", (s, 0.2, s * rnd.uniform(1, 1.8)), (x, 2.75, z + s * 0.7), mat(f"good{hash(c)%50}", c, rough=0.4), root, bevel=0)
            x += s + 0.05
    box(name + "_counter", (W * 0.55, 0.6, 0.95), (rnd.uniform(-0.3, 0.3), 1.6, 0.475), mat("counter", (0.25, 0.12, 0.05), rough=0.5, coat=0.3), root, bevel=0.03)
    for k in range(int((W - 1.0) / 0.9)):          # hanging menu boards with characters
        x = -W / 2 + 0.95 + k * 0.9
        mb = box(name + f"_menu{k}", (0.7, 0.03, 0.45), (x, 2.2, FH - 0.75), mat("menu_board", (0.85, 0.75, 0.55), rough=0.6), root, bevel=0)
        cjk(rnd.choice(SIGNS), (x, 2.18, FH - 0.75), 0.22, mat("menu_ink", (0.5, 0.03, 0.02), rough=0.6), parent=root)
    for k in range(2):
        x = -W / 4 + k * W / 2
        tube(name + "_cord", [(x, 1.4, FH - 0.38), (x, 1.4, FH - 0.9)], 0.006, trim, root)
        uvsphere(name + f"_bulb{k}", 0.07, (x, 1.4, FH - 0.95), (1, 1, 1.2), neon("bulb_warm2", (1.0, 0.75, 0.4), 30), root, seg=12, rings=8)
    if rnd.random() < 0.5:
        fx = W / 2 - 0.9
        box(name + "_fridge", (0.7, 0.6, 1.9), (fx, 2.4, 0.95), mat("fridge", (0.75, 0.1, 0.08), rough=0.3, coat=0.5), root, bevel=0.02)
        box(name + "_fridgeg", (0.56, 0.02, 1.4), (fx, 2.09, 1.1), emit("fridge_glow", (0.75, 0.9, 1.0), 1.2), root, bevel=0)
        for r_ in range(4):
            for c_ in range(4):
                cone(name + "_can", 0.03, 0.03, 0.12, (fx - 0.18 + c_ * 0.12, 2.07, 0.6 + r_ * 0.33), mat(f"can{(r_+c_)%3}", [(0.9, 0.1, 0.1), (0.1, 0.6, 0.2), (0.95, 0.7, 0.1)][(r_ + c_) % 3], rough=0.3, metal=0.5), root, segs=12)
    # front display at the opening: the shop spills onto the street
    kinds = ["dumpling", "skewer", "bun", "fruit"]
    if rnd.random() < 0.75:
        dx = rnd.uniform(-W / 4, W / 4)
        box(name + "_disp", (1.6, 0.7, 0.85), (dx, 0.15, 0.425), mat("disp_wood", (0.28, 0.13, 0.05), rough=0.5, coat=0.2), root, bevel=0.02)
        food_tray(name + "_dfood", (dx - 0.4, 0.15, 0.85), rnd.choice(kinds), root, seed)
        food_tray(name + "_dfood2", (dx + 0.4, 0.15, 0.85), rnd.choice(kinds), root, seed + 1)
    else:
        crates(name + "_dcr", (rnd.uniform(-W / 4, W / 4), -0.1, 0), root, seed=seed, n=3)
    # small lanterns under the awning
    for k in range(2):
        paper_lantern(name + f"_al{k}", (-W / 3 + k * 2 * W / 3, -0.6, FH - 0.55), (1.0, 0.2, 0.05) if k else (1.0, 0.55, 0.1), r=0.17, parent=root)
    # spill light out onto the street
    l = light(name + "_spill", "AREA", (0, 0, 0), 180, color=inner, size=W * 0.6); l.parent = root
    l.location = (0, 1.2, FH - 0.6); l.rotation_euler = (math.radians(-60), 0, 0)
    # awning (striped, sloped down to the street) with scalloped valance
    if rnd.random() < 0.8:
        c1 = rnd.choice([(0.75, 0.06, 0.05), (0.05, 0.35, 0.25), (0.08, 0.2, 0.55), (0.85, 0.5, 0.05)])
        sm = stripes(f"awn{seed%7}", c1, (0.92, 0.88, 0.78), n=3, axis="X")
        aw = box(name + "_awn", (W - 0.2, 1.5, 0.04), (0, -0.7, FH + 0.05), sm, root, bevel=0.0, rot=(-14, 0, 0))
        for k in range(int(W / 0.4)):
            x = -W / 2 + 0.2 + k * 0.4
            uvsphere(name + f"_val{k}", 0.2, (x, -1.44, FH - 0.08), (1, 0.06, 0.32), sm, root, seg=16, rings=8, cut_below=None)
    # shop name board over the opening (Chinese characters, lit)
    sg = sign or SIGNS[seed % len(SIGNS)]
    nc = NEON[seed % len(NEON)]
    box(name + "_board", (min(W - 0.8, 0.75 * len(sg) + 0.6), 0.12, 0.7), (0, -0.28, FH + 0.72), mat("board_dark", (0.05, 0.03, 0.025), rough=0.4, coat=0.5), root, bevel=0.02)
    cjk(sg, (0, -0.36, FH + 0.68), 0.55, neon(f"neon{seed%len(NEON)}", nc, 14), parent=root)
    # vertical blade sign sticking out over the street (upper floors)
    if floors >= 2 and rnd.random() < 0.85:
        vs = rnd.choice(SIGNS[:7]); vn = NEON[(seed + 2) % len(NEON)]
        bh = 0.65 * len(vs) + 0.5
        bl = empty(name + "_blade", (W / 2 - 0.6 if rnd.random() < 0.5 else -W / 2 + 0.6, -0.9, FH + 1.0 + bh / 2), root)
        box(name + "_bladeb", (0.12, 1.0, bh), (0, 0, 0), mat("blade_back", (0.02, 0.02, 0.025), rough=0.35, coat=0.6), bl, bevel=0.02)
        for sx in (-1, 1):
            cjk(vs, (sx * 0.08, 0, 0), 0.5, neon(f"neonv{(seed+2)%len(NEON)}", vn, 16), rot=(90, 0, sx * 90), parent=bl, vertical=True)
            frame = neon(f"neonf{(seed+3)%len(NEON)}", NEON[(seed + 3) % len(NEON)], 10)
            for zz in (bh / 2 - 0.08, -bh / 2 + 0.08):
                tube(name + "_nf", [(sx * 0.07, -0.42, zz), (sx * 0.07, 0.42, zz)], 0.015, frame, bl)
        box(name + "_bladearm", (0.05, 1.0, 0.05), (0, 0.5, bh / 2 - 0.1), trim, bl, bevel=0)
    # upper-floor windows: recessed frame, glass, curtains / warm interior, some with balconies, AC units, laundry
    for f in range(1, floors):
        nwin = max(1, int(W / 1.6))
        for k in range(nwin):
            x = -W / 2 + W * (k + 0.5) / nwin
            z = f * FH + 1.5
            lit = rnd.random() < 0.55
            col = rnd.choice([(1.0, 0.7, 0.35), (1.0, 0.55, 0.3), (0.85, 0.9, 1.0)])
            box(name + "_wf", (0.95, 0.12, 1.35), (x, -0.02, z), trim, root, bevel=0.015)
            box(name + "_wg", (0.8, 0.05, 1.2), (x, -0.03, z),
                emit(f"win_lit{hash(col)%9}", col, 2.2, base=tuple(c * 0.5 for c in col)) if lit else glass("win_dark", (0.05, 0.06, 0.08), 0.08, 0.0), root, bevel=0)
            box(name + "_mull", (0.04, 0.06, 1.2), (x, -0.06, z), trim, root, bevel=0)
            if lit and rnd.random() < 0.6:   # curtain
                cc = rnd.choice([(0.8, 0.2, 0.15), (0.9, 0.8, 0.5), (0.2, 0.4, 0.6)])
                box(name + "_cur", (0.28, 0.03, 1.15), (x + rnd.choice((-0.25, 0.25)), -0.07, z), cloth_mat(f"cur{hash(cc)%9}", cc, rough=0.9), root, bevel=0)
            if rnd.random() < 0.3:
                ac_unit(name + "_ac", (x + 0.5, -0.05, z - 0.95), 0, root)
        if rnd.random() < 0.5:   # balcony with railing and plants
            bz = f * FH + 0.1
            box(name + "_balc", (W * 0.7, 0.8, 0.1), (0, -0.4, bz), wall, root, bevel=0.02)
            rail = mat("rail", (0.06, 0.07, 0.06), rough=0.4, metal=0.6)
            tube(name + "_rail", [(-W * 0.35, -0.78, bz + 0.9), (W * 0.35, -0.78, bz + 0.9)], 0.02, rail, root)
            n = int(W * 0.7 / 0.12)
            for i in range(n + 1):
                xx = -W * 0.35 + i * W * 0.7 / n
                tube(name + "_bar", [(xx, -0.78, bz), (xx, -0.78, bz + 0.9)], 0.008, rail, root)
            for i in range(2):
                plant_pot(name + f"_plant{i}", (-W * 0.25 + i * W * 0.5, -0.45, bz + 0.05), root, s=1.2, seed=seed + i)
    return root


# ------------------------------------------------------------------ hotel tower (seen at the end of the street)
def hotel_tower(loc=(0, 95, 0), crown=True, scale=1.0):
    """Dark glass and gold tower: gold vertical fins, lit window grid, glowing gold crown and the lit Sky Lounge (floor 88)."""
    root = empty("hotel", loc); root.scale = (scale, scale, scale)
    W, D, Ht = 26.0, 26.0, 150.0
    gm = bpy.data.materials.get("tower_glass")
    if not gm:
        gm = mat("tower_glass", (0.01, 0.012, 0.02), rough=0.08); nt, N, L, b = _nodes(gm)
        tc = N.new("ShaderNodeTexCoord"); bx = N.new("ShaderNodeTexBrick")
        bx.inputs["Scale"].default_value = 1.0; bx.inputs["Mortar Size"].default_value = 0.04; bx.offset = 0.0
        bx.inputs["Brick Width"].default_value = 0.6; bx.inputs["Row Height"].default_value = 1.1
        L(tc.outputs["Object"], bx.inputs["Vector"])
        bx.inputs["Color1"].default_value = (1, 0.7, 0.35, 1); bx.inputs["Color2"].default_value = (0, 0, 0, 1)
        nz = N.new("ShaderNodeTexWhiteNoise"); bb = N.new("ShaderNodeSeparateXYZ")
        sn = N.new("ShaderNodeMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = 1.1
        L(tc.outputs["Object"], bb.inputs[0])
        cx = N.new("ShaderNodeMath"); cx.operation = "SNAP"; cx.inputs[1].default_value = 4.2
        L(bb.outputs["Z"], sn.inputs[0]); L(bb.outputs["X"], cx.inputs[0])
        cy = N.new("ShaderNodeMath"); cy.operation = "SNAP"; cy.inputs[1].default_value = 4.2; L(bb.outputs["Y"], cy.inputs[0])
        cmb = N.new("ShaderNodeCombineXYZ"); L(cx.outputs[0], cmb.inputs[0]); L(cy.outputs[0], cmb.inputs[1]); L(sn.outputs[0], cmb.inputs[2])
        L(cmb.outputs[0], nz.inputs["Vector"])
        th = N.new("ShaderNodeMath"); th.operation = "GREATER_THAN"; L(nz.outputs["Value"], th.inputs[0]); th.inputs[1].default_value = 0.45
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L(th.outputs[0], mm.inputs[0]); L(bx.outputs["Fac"], mm.inputs[1])
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L(bx.outputs["Fac"], inv.inputs[1])
        lit0 = N.new("ShaderNodeMath"); lit0.operation = "MULTIPLY"; L(th.outputs[0], lit0.inputs[0]); L(inv.outputs[0], lit0.inputs[1])
        lit = N.new("ShaderNodeMath"); lit.operation = "MULTIPLY"; L(lit0.outputs[0], lit.inputs[0]); L(nz.outputs["Value"], lit.inputs[1])
        es = N.new("ShaderNodeMath"); es.operation = "MULTIPLY"; L(lit.outputs[0], es.inputs[0]); es.inputs[1].default_value = 0.5
        b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.4, 1); L(es.outputs[0], b.inputs["Emission Strength"])
        b.inputs["Metallic"].default_value = 0.6
    box("hotel_body", (W, D, Ht), (0, 0, Ht / 2), gm, root, bevel=0.0)
    gold = mat("hotel_gold", (1.0, 0.68, 0.25), rough=0.25, metal=1.0)
    for k in range(9):
        x = -W / 2 + k * W / 8
        box(f"hotel_fin{k}", (0.5, 0.9, Ht), (x, -D / 2 - 0.4, Ht / 2), gold, root, bevel=0.0)
    # lounge band (floor 88) — a ring of warm light near the top
    box("hotel_lounge", (W + 0.4, D + 0.4, 4.2), (0, 0, Ht - 12), emit("lounge_glow", (1.0, 0.78, 0.45), 9.0), root, bevel=0.0)
    for k in range(4):
        box(f"hotel_band{k}", (W + 0.8, D + 0.8, 0.4), (0, 0, Ht - 14.3 + k * 0.0 + (k % 2) * 4.6), gold, root, bevel=0.0)
    if crown:
        cg = emit("crown_gold", (1.0, 0.65, 0.22), 6.0, base=(1.0, 0.68, 0.25))
        for k in range(4):
            s = 1 - k * 0.2
            box(f"hotel_crown{k}", (W * s, D * s, 4.0), (0, 0, Ht + 2.0 + k * 4.2), cg if k % 2 == 0 else gold, root, bevel=0.0)
        tube("hotel_spire", [(0, 0, Ht + 16), (0, 0, Ht + 34)], 0.5, cg, root)
        uvsphere("hotel_beacon", 0.8, (0, 0, Ht + 34.5), (1, 1, 1), neon("beacon", (1.0, 0.2, 0.15), 40), root)
    cjk("奢华酒店", (0, -D / 2 - 1.2, Ht - 22), 3.6, neon("hotel_sign", (1.0, 0.78, 0.4), 18), parent=root)
    return root


def skyline(seed=9, y0=60, span=120):
    rnd = random.Random(seed); root = empty("skyline")
    m = mat("sky_bld", (0.02, 0.025, 0.04), rough=0.5)
    wm = emit("sky_win", (1.0, 0.75, 0.45), 3.0)
    for i in range(36):
        x = rnd.uniform(-span / 2, span / 2)
        if abs(x) < 16: continue
        h = rnd.uniform(20, 75); w = rnd.uniform(6, 14); y = y0 + rnd.uniform(0, 50)
        box(f"sky{i}", (w, w, h), (x, y, h / 2), m, root, bevel=0)
        for k in range(int(h / 5)):
            if rnd.random() < 0.35:
                box(f"skw{i}_{k}", (w * rnd.uniform(0.2, 0.6), 0.1, 0.8), (x + rnd.uniform(-w / 4, w / 4), y - w / 2 - 0.06, 3 + k * 5), wm, root, bevel=0)
    return root


def night_sky(strength=1.0):
    w = bpy.data.worlds.new("night"); w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links.new
    bg = N["Background"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); L(sep.outputs["Z"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.035, 0.04, 0.085, 1)
    mid = ramp.color_ramp.elements.new(0.07); mid.color = (0.025, 0.028, 0.065, 1)
    ramp.color_ramp.elements[-1].position = 0.4; ramp.color_ramp.elements[-1].color = (0.004, 0.006, 0.02, 1)
    L(ramp.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = w
    return bg


# ------------------------------------------------------------------ the night market street
def night_market(seed=7, length=46, mood="night"):
    """Narrow market street from y=-6 to y=length with shophouses both sides, lantern strings, stalls,
    wires, wet cobbles, the hotel tower at the far end. Returns dict of anchors."""
    rnd = random.Random(seed)
    root = empty("market")
    ground = box("street", (2 * HALF + 0.4, length + 12, 0.1), (0, length / 2 - 3, -0.05), cobbles(), root, bevel=0)
    gutter = mat("gutter", (0.02, 0.02, 0.02), rough=0.2, metal=0.4)
    for sx in (-1, 1):
        box(f"gutter{sx}", (0.18, length + 12, 0.02), (sx * (HALF - 0.6), length / 2 - 3, 0.005), gutter, root, bevel=0)
    # shophouses down both sides
    for sx in (-1, 1):
        y = -6.0; i = 0
        while y < length:
            w = rnd.choice([4.0, 4.5, 5.0, 5.5])
            fl = rnd.choice([2, 3, 3, 4])
            shophouse(f"sh{sx}_{i}", sx, y, w, fl, seed * 31 + i * 7 + (sx > 0) * 3, root)
            y += w; i += 1
    # lantern strings across the street (catenary) with red lanterns, plus warm bulb strings
    lstr = mat("wire", (0.02, 0.02, 0.02), rough=0.5)
    bulb = neon("bulb_warm", (1.0, 0.7, 0.35), 25)
    for k, y in enumerate(range(-2, length, 5)):
        z0 = rnd.uniform(5.2, 6.0)
        pts = catenary((-HALF, y, z0), (HALF, y + rnd.uniform(-1, 1), z0 + rnd.uniform(-0.3, 0.3)), 0.6)
        tube(f"lstr{k}", pts, 0.008, lstr, root)
        for j in (2, 5, 8):
            p = pts[j]; col = (1.0, 0.16, 0.05) if (j + k) % 3 else (1.0, 0.5, 0.08)
            paper_lantern(f"lan{k}_{j}", (p[0], p[1], p[2] - 0.45), col, r=0.28 + 0.06 * ((j + k) % 2), parent=root, lamp=(60 if j == 5 else 0))
            tube(f"lanh{k}_{j}", [p, (p[0], p[1], p[2] - 0.12)], 0.005, lstr, root)
        # zig-zag bulb string slightly higher
        bp = catenary((HALF, y + 2.5, z0 + 0.9), (-HALF, y + 2.0, z0 + 0.7), 0.45, n=20)
        tube(f"bstr{k}", bp, 0.006, lstr, root)
        bulbs_mesh(f"bulbs{k}", [(p[0], p[1], p[2] - 0.06) for p in bp[1:-1]], 0.04, bulb, root)
    # overhead cables
    for k in range(6):
        y = rnd.uniform(0, length)
        tube(f"cable{k}", catenary((-HALF, y, 7.5 + rnd.uniform(0, 1.5)), (HALF, y + rnd.uniform(-6, 6), 7.5 + rnd.uniform(0, 1.5)), 0.9), 0.012, lstr, root)
    # market stalls along both sides (leaving the centre free to walk)
    kinds = ["dumpling", "skewer", "bun", "fruit"]
    for k, y in enumerate([9, 15, 22, 29, 36]):
        sx = -1 if k % 2 == 0 else 1
        stall(f"stall{k}", (sx * (HALF - 1.4), y, 0), kinds[k % 4], seed + k, root, side=sx)
    # potted plants, crates, bikes at the facades
    for k in range(10):
        sx = rnd.choice((-1, 1)); y = rnd.uniform(-3, length - 2)
        if rnd.random() < 0.5: plant_pot(f"pp{k}", (sx * (HALF - 0.4), y, 0), root, s=1.5, seed=k)
        else: crates(f"cr{k}", (sx * (HALF - 0.45), y, 0), root, seed=k, n=rnd.choice((2, 3)))
    hotel_tower((0, length + 150, 0), scale=1.4)
    skyline(seed, y0=length + 40, span=220)
    night_sky(0.9)
    # moonlight-ish cool fill down the street + warm bounce
    sun = light("moon", "SUN", (0, 0, 30), 0.25, color=(0.55, 0.65, 1.0), angle=0.1)
    sun.rotation_euler = (math.radians(35), 0, math.radians(160))
    return dict(root=root, length=length)


def stall(name, loc, kind, seed, parent=None, side=-1):
    """Street food stall: table with cloth, tray of food, steamer or grill with steam, a canopy with a bare bulb."""
    rnd = random.Random(seed)
    root = empty(name, loc, parent); root.rotation_euler = (0, 0, math.radians(90 if side < 0 else -90))
    wood = mat("stall_wood", (0.35, 0.18, 0.08), rough=0.6)
    box(name + "_top", (1.8, 0.9, 0.06), (0, 0, 0.9), wood, root, bevel=0.01)
    cl = stripes(f"stallcl{seed%3}", rnd.choice([(0.7, 0.08, 0.05), (0.08, 0.3, 0.55), (0.1, 0.4, 0.2)]), (0.92, 0.88, 0.78), n=4)
    box(name + "_cloth", (1.84, 0.94, 0.75), (0, 0, 0.5), cl, root, bevel=0.01)
    food_tray(name + "_food", (-0.4, 0.05, 0.93), kind, root, seed)
    if kind in ("dumpling", "bun"):
        bamboo = mat("bamboo", (0.65, 0.45, 0.2), rough=0.6)
        for k in range(3):
            cone(name + f"_steamer{k}", 0.24, 0.24, 0.12, (0.5, 0.05, 1.0 + k * 0.13), bamboo, root)
        cone(name + "_lid", 0.24, 0.05, 0.1, (0.5, 0.05, 1.4), bamboo, root)
        steam(name + "_steam", (0.5, 0.05, 1.45), root, h=0.9, r=0.28)
    else:
        box(name + "_grill", (0.6, 0.4, 0.15), (0.5, 0.05, 1.0), mat("grill", (0.05, 0.05, 0.05), rough=0.4, metal=0.8), root, bevel=0.01)
        box(name + "_coals", (0.5, 0.3, 0.02), (0.5, 0.05, 1.08), emit("coals", (1.0, 0.25, 0.05), 6), root, bevel=0)
        steam(name + "_smoke", (0.5, 0.05, 1.12), root, h=1.1, r=0.3)
    # canopy
    pole = mat("pole", (0.1, 0.1, 0.1), rough=0.4, metal=0.7)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(name + "_pole", [(sx * 0.9, sy * 0.45, 0), (sx * 0.9, sy * 0.45, 2.3)], 0.02, pole, root)
    can = stripes(f"canopy{seed%3}", rnd.choice([(0.8, 0.1, 0.06), (0.95, 0.55, 0.05), (0.1, 0.35, 0.6)]), (0.95, 0.92, 0.85), n=5)
    box(name + "_canopy", (2.0, 1.2, 0.03), (0, 0, 2.35), can, root, bevel=0, rot=(8, 0, 0))
    uvsphere(name + "_bulb", 0.06, (0, 0, 2.1), (1, 1, 1.2), neon("bulb_warm2", (1.0, 0.75, 0.4), 30), root)
    l = light(name + "_bulbL", "POINT", (0, 0, 0), 50, color=(1.0, 0.65, 0.35), size=0.05); l.parent = root; l.location = (0, 0, 2.05)
    # sign card
    cjk(SIGNS[seed % len(SIGNS)], (0, -0.48, 0.55), 0.3, mat("card_red", (0.7, 0.05, 0.03), rough=0.5), parent=root)
    box(name + "_stool", (0.35, 0.35, 0.45), (0.3, 0.75, 0.225), mat("stool_red", (0.75, 0.08, 0.05), rough=0.4), root, bevel=0.03)
    return root


def defuse_subd():
    """Cycles 5.x hands a Subdivision modifier to its own OpenSubdiv path, which blew past 13 GB on the market
    (thousands of small subdivided objects). Bake every mesh's modifier stack into plain mesh data instead.
    Call right before rendering (after all modelling/posing; mesh objects here are rigid parts)."""
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(m.type == "SUBSURF" for m in o.modifiers): continue
        for m in o.modifiers:
            m.show_viewport = m.show_render
            if m.type == "SUBSURF": m.levels = m.render_levels
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not any(m.type == "SUBSURF" for m in o.modifiers): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        old = o.data; o.modifiers.clear(); o.data = me; n += 1
        if old.users == 0: bpy.data.meshes.remove(old)
    return n


# ------------------------------------------------------------------ BB and Pip's noodle cart
def noodle_cart(loc=(0, 0, 0), rot_z=0, snow=False, parent=None):
    """Wooden noodle cart: counter with drawers, big spoked wheels, red-and-cream scalloped awning on posts,
    three paper lanterns, steaming broth pot, bowl stack, ladles, a lit menu board 面 (noodles), a tip box,
    two stools in front. Front (customer side) faces local -Y. Returns anchors."""
    root = empty("cart", loc, parent); root.rotation_euler = (0, 0, math.radians(rot_z))
    wood = mat("cart_wood", (0.36, 0.13, 0.045), rough=0.5, coat=0.25); dark = mat("cart_dark", (0.09, 0.035, 0.015), rough=0.55)
    brass = mat("brass", (1.0, 0.62, 0.22), rough=0.25, metal=1.0)
    box("cart_body", (2.2, 0.9, 0.85), (0, 0.15, 0.55), wood, root, bevel=0.03)
    for k in range(3):   # drawer fronts with brass knobs
        x = -0.7 + k * 0.7
        box(f"cart_drawer{k}", (0.6, 0.03, 0.3), (x, -0.31, 0.72), dark, root, bevel=0.01)
        uvsphere(f"cart_knob{k}", 0.025, (x, -0.34, 0.72), (1, 1, 1), brass, root, seg=12, rings=8)
    box("cart_panel", (2.0, 0.03, 0.3), (0, -0.31, 0.36), dark, root, bevel=0.01)
    box("cart_top", (2.4, 1.05, 0.06), (0, 0.12, 1.0), dark, root, bevel=0.015)
    box("cart_counter", (2.4, 0.3, 0.05), (0, -0.48, 1.06), wood, root, bevel=0.01)   # customer ledge
    for sx in (-1, 1):   # spoked wheels
        w = empty(f"cart_wheel{sx}", (sx * 1.12, 0.15, 0.4), root)
        torus(f"cart_tyre{sx}", 0.36, 0.04, (0, 0, 0), dark, w, rot=(0, 90, 0))
        for k in range(8):
            a = k * math.pi / 4
            tube(f"cart_spoke{sx}{k}", [(0, 0, 0), (0, 0.34 * math.cos(a), 0.34 * math.sin(a))], 0.012, wood, w)
        uvsphere(f"cart_hub{sx}", 0.06, (0, 0, 0), (0.6, 1, 1), brass, w, seg=16, rings=10)
    for sx in (-1, 1):
        for sy in (-0.35, 0.6):
            box("cart_post", (0.06, 0.06, 1.5), (sx * 1.1, sy, 1.75), dark, root, bevel=0.01)
    sm = stripes("cart_awn", (0.72, 0.05, 0.04), (0.95, 0.88, 0.72), n=4, axis="X")
    box("cart_awning", (2.5, 1.4, 0.04), (0, 0.12, 2.55), sm, root, bevel=0, rot=(-9, 0, 0))
    for k in range(10):
        x = -1.25 + (k + 0.5) * 0.25
        uvsphere(f"cart_val{k}", 0.125, (x, -0.58, 2.6), (1, 0.06, 0.6), sm, root, seg=16, rings=8)
    if snow:
        blob("cart_snow", [E((x, 0.12, 2.64 + 0.02 * math.sin(x * 5)), 0.2, (1.4, 3.3, 0.35)) for x in (-1.0, -0.5, 0.0, 0.5, 1.0)],
             mat("snow", (0.92, 0.95, 1.0), rough=0.6), root, res=0.03, sub=0)
    lam = []
    for k, x in enumerate((-0.8, 0.0, 0.8)):
        lam.append(paper_lantern(f"cart_lan{k}", (x, -0.55, 2.12), (1.0, 0.2, 0.05) if k != 1 else (1.0, 0.5, 0.08), r=0.17, parent=root))
        tube(f"cart_lanstr{k}", [(x, -0.55, 2.5), (x, -0.55, 2.33)], 0.005, dark, root)
    l = light("cart_light", "POINT", (0, 0, 0), 70, color=(1.0, 0.55, 0.25), size=0.3); l.parent = root; l.location = (0, -0.9, 2.0)
    # menu board on the back post: big 面
    mb = empty("cart_menu", (0.0, 0.62, 1.95), root)
    box("cart_menub", (1.0, 0.05, 0.7), (0, 0, 0), dark, mb, bevel=0.01)
    cjk("面", (-0.25, -0.03, 0), 0.5, neon("neon_noodle", (1.0, 0.35, 0.1), 14), parent=mb)
    cjk("BB", (0.22, -0.03, 0.0), 0.3, neon("neon_bb", (1.0, 0.85, 0.4), 10), parent=mb, rot=(90, 0, 0))
    # pot, broth, steam, ladle
    cone("cart_pot", 0.27, 0.27, 0.38, (-0.6, 0.2, 1.22), mat("pot_steel", (0.72, 0.73, 0.75), rough=0.2, metal=1.0), root)
    cone("cart_broth", 0.25, 0.25, 0.02, (-0.6, 0.2, 1.4), mat("broth", (0.7, 0.32, 0.06), rough=0.08, coat=0.5), root)
    steam("cart_steam", (-0.6, 0.2, 1.45), root, h=1.0, r=0.3)
    tube("cart_ladle", [(-0.5, 0.2, 1.38), (-0.38, 0.22, 1.6), (-0.3, 0.26, 1.75)], 0.012, mat("ladle", (0.6, 0.6, 0.62), metal=1.0, rough=0.25), root)
    bowlm = mat("bowl_red", (0.65, 0.04, 0.03), rough=0.25, coat=0.6)
    for k in range(5): cone(f"cart_bowl{k}", 0.12, 0.16, 0.06, (0.55, 0.25, 1.06 + k * 0.055), bowlm, root)
    jar = mat("jar_glaze", (0.15, 0.25, 0.45), rough=0.2, coat=0.6)
    for k, x in enumerate((0.1, 0.25)):
        cone(f"cart_cond{k}", 0.06, 0.05, 0.16, (x, 0.35, 1.11), jar, root)
    tube("cart_chop", [(0.95, 0.3, 1.04), (0.95, 0.3, 1.3)], 0.03, mat("chop_cup", (0.3, 0.2, 0.12), rough=0.5), root)
    # tip box on the counter ledge
    tip = empty("cart_tip", (0.85, -0.5, 1.09), root)
    box("cart_tipb", (0.32, 0.24, 0.18), (0, 0, 0.09), mat("tip_wood", (0.55, 0.3, 0.1), rough=0.5, coat=0.3), tip, bevel=0.015)
    box("cart_tipslot", (0.16, 0.03, 0.01), (0, 0, 0.18), dark, tip, bevel=0)
    cjk("小费", (0, -0.125, 0.09), 0.07, mat("tip_ink", (0.95, 0.85, 0.6), rough=0.5), parent=tip)
    stools = []
    for k, x in enumerate((-0.6, 0.6)):
        st = empty(f"cart_stool{k}", (x, -1.05, 0), root)
        cone(f"cart_seat{k}", 0.22, 0.22, 0.06, (0, 0, 0.62), mat("stool_seat", (0.72, 0.06, 0.04), rough=0.4, coat=0.3), st)
        for j in range(4):
            a = j * math.pi / 2 + math.pi / 4
            tube(f"cart_sleg{k}{j}", [(0.18 * math.cos(a), 0.18 * math.sin(a), 0), (0.13 * math.cos(a), 0.13 * math.sin(a), 0.6)], 0.018, dark, st)
        stools.append(st)
    return dict(root=root, tip=tip, stools=stools, lanterns=lam)


# ------------------------------------------------------------------ shared luxury materials
def marble(name="marble", col=(0.92, 0.9, 0.86), vein=(0.35, 0.32, 0.3), rough=0.08, scale=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=rough, coat=0.3); nt, N, L, b = _nodes(m)
    tc = N.new("ShaderNodeTexCoord")
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.2 * scale; n.inputs["Detail"].default_value = 12
    n.inputs["Distortion"].default_value = 2.5; L(tc.outputs["Object"], n.inputs["Vector"])
    w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 0.8 * scale; w.inputs["Distortion"].default_value = 12
    w.inputs["Detail"].default_value = 6; L(n.outputs["Color"], w.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); L(w.outputs["Fac"], r.inputs[0])
    r.color_ramp.elements[0].position = 0.0; r.color_ramp.elements[0].color = (*vein, 1)
    r.color_ramp.elements[1].position = 0.12; r.color_ramp.elements[1].color = (*col, 1)
    L(r.outputs[0], b.inputs["Base Color"])
    return m

def checker_marble(name="floor_marble", c1=(0.9, 0.87, 0.82), c2=(0.06, 0.05, 0.05), size=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    a = marble(name + "_a", c1); bm_ = marble(name + "_b", c2, vein=(0.6, 0.5, 0.35))
    m = mat(name, c1, rough=0.06, coat=0.4); nt, N, L, b = _nodes(m)
    tc = N.new("ShaderNodeTexCoord"); ck = N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0 / size
    L(tc.outputs["Object"], ck.inputs["Vector"]); ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1)
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.5; n.inputs["Detail"].default_value = 10; n.inputs["Distortion"].default_value = 3
    L(tc.outputs["Object"], n.inputs["Vector"])
    w = N.new("ShaderNodeTexWave"); w.inputs["Distortion"].default_value = 10; L(n.outputs["Color"], w.inputs["Vector"])
    v = N.new("ShaderNodeMapRange"); L(w.outputs["Fac"], v.inputs["Value"]); v.inputs["From Max"].default_value = 0.1
    v.inputs["To Min"].default_value = 0.55; v.inputs["To Max"].default_value = 1.0
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
    L(ck.outputs["Color"], mix.inputs[6]); cc = N.new("ShaderNodeCombineColor"); [L(v.outputs[0], cc.inputs[i]) for i in range(3)]
    L(cc.outputs[0], mix.inputs[7]); L(mix.outputs[2], b.inputs["Base Color"])
    return m

def gold_mat(): return mat("lux_gold", (1.0, 0.7, 0.3), rough=0.18, metal=1.0)

def velvet(name, col):
    m = bpy.data.materials.get(name)
    if m: return m
    m = cloth_mat(name, col, rough=0.9, sheen=1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Sheen Tint"].default_value = (*[min(1, c * 2 + 0.3) for c in col], 1)
    return m

def wood_floor(name="floorboards", col=(0.32, 0.17, 0.08)):
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=0.45, coat=0.2); nt, N, L, b = _nodes(m)
    tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 1.6; br.inputs["Row Height"].default_value = 0.18; br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Color1"].default_value = (*col, 1); br.inputs["Color2"].default_value = (*[c * 0.7 for c in col], 1)
    br.inputs["Mortar"].default_value = (0.03, 0.015, 0.008, 1); L(tc.outputs["Object"], br.inputs["Vector"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 30; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.05, 1, 1)
    L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], n.inputs["Vector"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.5
    L(br.outputs["Color"], mix.inputs[6]); L(n.outputs["Color"], mix.inputs[7]); L(mix.outputs[2], b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ the coin jar
def coin_jar(name="jar", loc=(0, 0, 0), fill=0.5, parent=None, seed=3):
    rnd = random.Random(seed); root = empty(name, loc, parent)
    gl = glass("jar_glass", (0.9, 0.97, 0.95), rough=0.02)
    me = bpy.data.meshes.new(name + "_glass"); bm = bmesh.new()
    prof = [(0.0, 0.0), (0.13, 0.0), (0.15, 0.02), (0.15, 0.24), (0.12, 0.28), (0.1, 0.3), (0.1, 0.33)]
    verts = []
    for i, (r, z) in enumerate(prof):
        ring = [bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in [k * math.tau / 40 for k in range(40)]]
        verts.append(ring)
    for i in range(len(prof) - 1):
        for k in range(40):
            bm.faces.new((verts[i][k], verts[i][(k + 1) % 40], verts[i + 1][(k + 1) % 40], verts[i + 1][k]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(gl); o = bpy.data.objects.new(name + "_glass", me); link(o, root)
    o.modifiers.new("sol", "SOLIDIFY").thickness = 0.006
    cone(name + "_cork", 0.095, 0.09, 0.05, (0, 0, 0.35), mat("cork", (0.55, 0.38, 0.2), rough=0.8), root)
    gold = mat("coin_gold", (1.0, 0.72, 0.25), rough=0.2, metal=1.0)
    n = int(fill * 90)
    coins = []
    for i in range(n):
        lvl = i // 9
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(0, 0.1)
        c = cone(f"{name}_c{i}", 0.032, 0.032, 0.008, (rr * math.cos(a), rr * math.sin(a), 0.012 + lvl * 0.022 + rnd.uniform(0, 0.008)), gold, root, segs=16)
        c.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0); coins.append(c)
    box(name + "_label", (0.16, 0.005, 0.07), (0, -0.152, 0.14), mat("jar_label", (0.95, 0.9, 0.75), rough=0.7), root, bevel=0, rot=(0, 0, 0))
    cjk("梦想", (0, -0.156, 0.14), 0.05, mat("label_ink", (0.6, 0.05, 0.03), rough=0.6), parent=root)
    return dict(root=root, coins=coins)


# ------------------------------------------------------------------ BB's attic
def attic(view_tower=True):
    """Tiny cosy attic: A-frame roof, floorboards, round window at the gable (+Y) looking at the hotel,
    bed with patchwork quilt, desk with lamp and the coin jar, fairy lights on the ridge beam, rug, books, plant."""
    root = empty("attic")
    W, D, Hr, Hw = 4.2, 5.0, 3.0, 0.9
    wall = plaster("attic_wall", (0.72, 0.55, 0.38), grime=0.3)
    beamm = mat("beam", (0.25, 0.12, 0.05), rough=0.6)
    box("attic_floor", (W, D, 0.1), (0, 0, -0.05), wood_floor(), root, bevel=0)
    slope = math.degrees(math.atan2(Hr - Hw, W / 2)); L_ = math.hypot(W / 2, Hr - Hw)
    for sx in (-1, 1):
        box(f"attic_kneewall{sx}", (0.1, D, Hw), (sx * W / 2, 0, Hw / 2), wall, root, bevel=0)
        box(f"attic_roof{sx}", (L_ + 0.2, D, 0.08), (sx * W / 4, 0, (Hr + Hw) / 2 + 0.04), wall, root, bevel=0, rot=(0, sx * slope, 0))
        for k in range(5):
            y = -D / 2 + 0.3 + k * (D - 0.6) / 4
            box(f"attic_rafter{sx}{k}", (L_, 0.12, 0.14), (sx * W / 4 * 0.98, y, (Hr + Hw) / 2 - 0.08), beamm, root, bevel=0.01, rot=(0, sx * slope, 0))
    box("attic_ridge", (0.16, D, 0.18), (0, 0, Hr - 0.12), beamm, root, bevel=0.01)
    # gable walls with the round window (+Y) and the door wall (-Y), built from a triangle-ish stack of slabs
    for sy, nm in ((1, "win"), (-1, "door")):
        y = sy * D / 2
        me = bpy.data.meshes.new("gable" + nm); bm = bmesh.new()
        pts = [(-W / 2, 0), (W / 2, 0), (W / 2, Hw), (0, Hr), (-W / 2, Hw)]
        vs = [bm.verts.new((x, 0, z)) for x, z in pts]; bm.faces.new(vs)
        if nm == "win":   # cut a round hole: rebuild as ring + outer polygon via inset is complex; overlay a frame instead
            pass
        bm.to_mesh(me); bm.free()
        g = bpy.data.objects.new("gable" + nm, me); me.materials.append(wall); link(g, root); g.location = (0, y, 0)
        g.modifiers.new("sol", "SOLIDIFY").thickness = 0.1
    # round window: we punch it by placing the gable behind a ring frame and using a boolean
    win = empty("attic_window", (0, D / 2, 1.7), root)
    cutter = uvsphere("win_cut", 1.0, (0, D / 2, 1.7), (0.6, 0.4, 0.6), None, root, seg=48, rings=24)
    bo = bpy.data.objects["gablewin"].modifiers.new("hole", "BOOLEAN"); bo.object = cutter; bo.operation = "DIFFERENCE"
    cutter.hide_render = True; cutter.display_type = "WIRE"
    torus("win_frame", 0.6, 0.055, (0, 0, 0), beamm, win, rot=(90, 0, 0))
    for a in (0, 90):
        box(f"win_mullion{a}", (1.15, 0.05, 0.05), (0, 0, 0), beamm, win, bevel=0, rot=(0, a, 0))
    box("win_sill", (1.0, 0.35, 0.07), (0, -0.15, -0.62), beamm, win, bevel=0.01)
    plant_pot("win_plant", (0.3, -0.15, -0.58), win, s=0.8, seed=4)
    # door
    box("attic_door", (0.85, 0.06, 1.9), (-1.1, -D / 2 + 0.06, 0.95), mat("door_wood", (0.3, 0.14, 0.06), rough=0.5), root, bevel=0.02)
    uvsphere("door_knob", 0.04, (-0.78, -D / 2 + 0.1, 0.95), (1, 1, 1), mat("brass", (1.0, 0.62, 0.22), rough=0.25, metal=1.0), root)
    # bed (left), quilt patchwork via checker, pillow
    bed = empty("bed", (-1.35, 0.5, 0), root)
    box("bed_frame", (1.2, 2.1, 0.35), (0, 0, 0.2), beamm, bed, bevel=0.02)
    q = bpy.data.materials.get("quilt")
    if not q:
        q = cloth_mat("quilt", (0.8, 0.3, 0.2), rough=0.9, sheen=0.6); nt, N, Lk, b = _nodes(q)
        ck = N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 3.5
        ck.inputs["Color1"].default_value = (0.75, 0.2, 0.12, 1); ck.inputs["Color2"].default_value = (0.95, 0.75, 0.3, 1)
        tc = N.new("ShaderNodeTexCoord"); Lk(tc.outputs["Object"], ck.inputs["Vector"]); Lk(ck.outputs["Color"], b.inputs["Base Color"])
    blob("bed_quilt", [E((0, -0.2, 0.45), 0.55, (1.1, 1.75, 0.22)), E((0, 0.4, 0.48), 0.4, (1.4, 1.2, 0.25))], q, bed, res=0.03, sub=0)
    blob("bed_pillow", [E((0, 0.8, 0.55), 0.22, (1.6, 0.9, 0.45))], cloth_mat("pillow", (0.95, 0.93, 0.88), rough=0.9), bed, res=0.02, sub=0)
    # desk (right) with lamp and jar
    desk = empty("desk", (1.3, 1.2, 0), root)
    box("desk_top", (1.1, 0.6, 0.05), (0, 0, 0.75), mat("desk_wood", (0.45, 0.24, 0.1), rough=0.45, coat=0.3), desk, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("desk_leg", (0.05, 0.05, 0.75), (sx * 0.5, sy * 0.25, 0.375), beamm, desk, bevel=0.005)
    lamp = empty("desk_lamp", (0.38, 0.1, 0.78), desk)
    cone("lamp_base", 0.08, 0.06, 0.03, (0, 0, 0.015), mat("lamp_green", (0.05, 0.3, 0.15), rough=0.3, coat=0.6), lamp)
    tube("lamp_arm", [(0, 0, 0.02), (-0.05, 0, 0.25), (-0.15, 0, 0.38)], 0.012, mat("brass", (1.0, 0.62, 0.22)), lamp)
    cone("lamp_shade", 0.12, 0.04, 0.12, (-0.18, 0, 0.36), mat("lamp_green", (0.05, 0.3, 0.15)), lamp, rot=(0, 25, 0))
    l = light("desk_lampL", "POINT", (0, 0, 0), 60, color=(1.0, 0.7, 0.4), size=0.05); l.parent = lamp; l.location = (-0.2, 0, 0.3)
    jar = coin_jar("jar", (-0.15, 0.0, 0.775), fill=0.3, parent=desk)
    for k in range(4):
        box(f"book{k}", (0.05, 0.22, 0.28), (-0.48 + k * 0.055, 0.15, 0.92), mat(f"book{k}", [(0.6, 0.1, 0.1), (0.1, 0.3, 0.6), (0.9, 0.7, 0.2), (0.15, 0.45, 0.2)][k], rough=0.6), desk, bevel=0.005)
    box("desk_chair", (0.45, 0.45, 0.45), (0, -0.6, 0.225), mat("chair", (0.6, 0.1, 0.06), rough=0.5), desk, bevel=0.04)
    # rug
    blob("rug", [E((0, 0.2, 0.0), 0.9, (1.0, 1.3, 0.02))], stripes("rug", (0.6, 0.12, 0.08), (0.85, 0.65, 0.35), n=6, axis="Y"), root, res=0.04, sub=0).location.z = 0.0
    # fairy lights along the ridge and rafters
    fpts = catenary((-W / 2 + 0.3, -D / 2 + 0.3, 1.6), (W / 2 - 0.3, -D / 2 + 0.3, 1.6), 0.3, n=8) + catenary((W / 2 - 0.3, -D / 2 + 0.3, 1.6), (W / 2 - 0.4, D / 2 - 0.4, 1.7), 0.25, n=14)[1:] \
        + catenary((W / 2 - 0.4, D / 2 - 0.4, 1.7), (-W / 2 + 0.4, D / 2 - 0.4, 1.7), 0.3, n=8)[1:]
    tube("fairy_wire", fpts, 0.004, mat("wire", (0.02, 0.02, 0.02)), root)
    bulbs_mesh("fairy", fpts, 0.03, neon("fairy_bulb", (1.0, 0.75, 0.4), 18), root)
    light("attic_warm", "AREA", (0, -1.2, 2.5), 160, color=(1.0, 0.7, 0.4), size=2.5, target=(0, 0, 0))
    # view out of the window: moonlit sky and the glowing hotel far away
    if view_tower:
        hotel_tower((7, 260, -60), scale=1.0)
        skyline(seed=3, y0=150, span=260)
        night_sky(0.7)
        moon = light("attic_moon", "SPOT", (0, D / 2 + 3, 2.4), 300, color=(0.6, 0.72, 1.0), size=0.3, target=(-0.6, 0, 0.3))
        moon.data.spot_size = math.radians(35)
    return dict(root=root, jar=jar, desk=desk, bed=bed, window=win)


# ------------------------------------------------------------------ city seen from high up (elevator / lounge windows)
def city_below(z=-120, seed=21, span=500, n=260):
    """City far below: many small blocks with lit roof edges and window bands, an orange street grid and
    thousands of street lights (one mesh), so it reads as a real city seen from very high up."""
    rnd = random.Random(seed); root = empty("city_below")
    bm_ = mat("city_bld", (0.02, 0.022, 0.035), rough=0.4)
    wins = [emit(f"city_win{k}", c, s_) for k, (c, s_) in enumerate([((1.0, 0.72, 0.4), 2.5), ((0.7, 0.85, 1.0), 1.6), ((1.0, 0.5, 0.2), 2.5)])]
    box("city_ground", (span * 2, span * 2, 1), (0, 0, z - 0.5), mat("city_ground", (0.01, 0.012, 0.02), rough=0.8), root, bevel=0)
    blk = 32.0
    for i in range(n * 3):
        gx, gy = rnd.randint(-int(span / blk), int(span / blk)), rnd.randint(-int(span / blk), int(span / blk))
        x, y = gx * blk + rnd.uniform(-8, 8), gy * blk + rnd.uniform(-8, 8)
        if math.hypot(x, y) < 30: continue
        w = rnd.uniform(5, 12); h = rnd.uniform(6, 45) * (1.6 if rnd.random() < 0.08 else 1)
        box(f"cb{i}", (w, w, h), (x, y, z + h / 2), bm_, root, bevel=0)
        box(f"cbt{i}", (w * 0.96, w * 0.96, 0.3), (x, y, z + h + 0.15), rnd.choice(wins), root, bevel=0)
        for k in range(int(h / 7)):
            if rnd.random() < 0.45:
                box(f"cbw{i}_{k}", (w * 1.01, w * 1.01, 0.7), (x, y, z + 3 + k * 7), rnd.choice(wins), root, bevel=0)
    st = emit("city_street", (1.0, 0.55, 0.2), 1.2)
    lim = int(span / blk)
    for k in range(-lim, lim + 1):
        box(f"cst{k}", (span * 2, 0.5, 0.2), (0, k * blk + blk / 2, z + 0.1), st, root, bevel=0)
        box(f"csx{k}", (0.5, span * 2, 0.2), (k * blk + blk / 2, 0, z + 0.1), st, root, bevel=0)
    for m in [bm_, st, bpy.data.materials["city_ground"]] + wins:
        haze(m, (0.03, 0.036, 0.085), dist=700)
    return root


def haze(m, col, dist=500, strength=1.0):
    """Aerial perspective: blend the surface toward a glowing haze colour with camera distance."""
    nt = m.node_tree; N = nt.nodes; L = nt.links.new
    if "haze_mix" in N: return
    out = N["Material Output"]; src = out.inputs["Surface"].links[0].from_socket
    cd = N.new("ShaderNodeCameraData")
    k = N.new("ShaderNodeMath"); k.operation = "DIVIDE"; L(cd.outputs["View Distance"], k.inputs[0]); k.inputs[1].default_value = -dist
    ex = N.new("ShaderNodeMath"); ex.operation = "EXPONENT"; L(k.outputs[0], ex.inputs[0])
    f = N.new("ShaderNodeMath"); f.operation = "SUBTRACT"; f.inputs[0].default_value = 1.0; L(ex.outputs[0], f.inputs[1])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    mx = N.new("ShaderNodeMixShader"); mx.name = "haze_mix"
    L(f.outputs[0], mx.inputs[0]); L(src, mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])

# ------------------------------------------------------------------ hotel entrance (ground level)
def hotel_entrance():
    """Ground-floor entrance: glass and gold facade, revolving door, gold marquee canopy with the hotel name,
    red carpet with brass stanchions and velvet ropes, marble steps, topiary, lamps. Entrance faces -Y at y=0."""
    root = empty("entrance")
    gold = gold_mat()
    box("ent_pave", (40, 30, 0.1), (0, -10, -0.05), cobbles("pave_wet", 0.6), root, bevel=0)
    for k in range(3):
        box(f"ent_step{k}", (9 - k * 0.6, 1.2 - k * 0.3, 0.16), (0, -0.6 + k * 0.15, 0.08 + k * 0.16), marble("step_marble"), root, bevel=0.01)
    floor_z = 0.48
    # facade: dark glass curtain wall in gold frames, three storeys visible
    fac = glass("facade_glass", (0.05, 0.06, 0.08), rough=0.03, trans=0.0)
    fac.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.7
    for sx in (-1, 1):
        box(f"ent_facade{sx}", (10, 0.3, 16), (sx * 10, 0.6, 8), fac, root, bevel=0)
    box("ent_facade_top", (10, 0.3, 11.8), (0, 0.6, 10.1), fac, root, bevel=0)
    box("lobby_floor", (12, 6, 0.1), (0, 3.6, 0.43), checker_marble("lobby_marble", size=0.8), root, bevel=0)
    box("lobby_back", (12, 0.2, 4.4), (0, 6.5, 2.4), marble("lobby_wall", (0.85, 0.75, 0.6), vein=(0.5, 0.35, 0.2)), root, bevel=0)
    box("lobby_ceil", (12, 6, 0.2), (0, 3.6, 4.3), emit("lobby_ceil", (1.0, 0.8, 0.55), 1.0, base=(0.6, 0.45, 0.3)), root, bevel=0)
    box("lobby_desk", (4, 0.8, 1.1), (0, 5.2, 1.0), gold, root, bevel=0.02)
    for sx in (-1, 1):
        box(f"lobby_side{sx}", (0.2, 6, 4.4), (sx * 6, 3.6, 2.4), marble("lobby_wall", (0.85, 0.75, 0.6)), root, bevel=0)
    l = light("lobby_L", "AREA", (0, 3.6, 4.0), 800, color=(1.0, 0.78, 0.5), size=6); l.rotation_euler = (0, 0, 0)
    wash = light("facade_wash", "AREA", (0, -8, 0.3), 2500, color=(1.0, 0.72, 0.4), size=12, target=(0, 0.6, 8)); wash.visible_camera = False
    for k in range(13):
        x = -15 + k * 2.5
        box(f"ent_mull{k}", (0.18, 0.4, 16), (x, 0.45, 8), gold, root, bevel=0)
    for z in (4.2, 8.2, 12.2):
        box(f"ent_trans{z}", (30, 0.4, 0.2), (0, 0.45, z), gold, root, bevel=0)
    # lit lobby behind the glass at ground floor (warm), seen through the doors
    for k in range(3):   # chandeliers visible inside
        chandelier(f"lobby_ch{k}", (-4 + k * 4, 2.5, 3.4), parent=root, s=0.6)
    # clear doors / windows section in the middle so the lobby reads
    box("ent_glass_clear", (10, 0.05, 3.7), (0, 0.42, 2.3), glass("clear_glass", (0.95, 0.97, 1.0), 0.02), root, bevel=0)
    # revolving door: drum with gold top/bottom rings, 4 glass wings
    rd = empty("revolving", (0, 0.0, floor_z), root)
    cone("rev_top", 1.25, 1.25, 0.35, (0, 0, 2.6), gold, rd); cone("rev_base", 1.25, 1.25, 0.06, (0, 0, 0.03), gold, rd)
    wings = empty("rev_wings", (0, 0, 0), rd)
    for k in range(4):
        w = box(f"rev_wing{k}", (1.15, 0.03, 2.35), (0.6, 0, 1.25), glass("clear_glass"), wings, bevel=0)
        w.location = (0.6 * math.cos(k * math.pi / 2), 0.6 * math.sin(k * math.pi / 2), 1.25); w.rotation_euler = (0, 0, k * math.pi / 2)
        box(f"rev_wingf{k}", (1.15, 0.05, 0.06), (w.location.x, w.location.y, 2.42), gold, wings, bevel=0, rot=(0, 0, k * 90))
    tube("rev_axle", [(0, 0, 0), (0, 0, 2.5)], 0.04, gold, wings)
    for sx in (-1, 1):   # curved glass drum sides
        cone(f"rev_drum{sx}", 1.24, 1.24, 2.45, (0, 0, 1.25), glass("clear_glass"), rd).scale = (1, 1, 1)
    bpy.data.objects["rev_drum1"].hide_render = True
    # marquee canopy with the name
    can = empty("marquee", (0, -1.6, 4.0), root)
    box("marq_body", (9, 3.6, 0.5), (0, 0, 0), mat("marq_black", (0.02, 0.02, 0.025), rough=0.3, coat=0.6), can, bevel=0.03)
    box("marq_edge", (9.1, 3.7, 0.12), (0, 0, -0.2), gold, can, bevel=0.01)
    for k in range(18):   # bulbs under the canopy edge
        uvsphere(f"marq_bulb{k}", 0.06, (-4.3 + k * 0.5, -1.8, -0.3), (1, 1, 1), neon("marq_bulb", (1.0, 0.82, 0.5), 25), can, seg=12, rings=8)
    cjk("奢华酒店", (0, -1.87, 0.45), 0.55, neon("hotel_sign2", (1.0, 0.78, 0.4), 16), parent=can)
    cu = bpy.data.curves.new("luxe", "FONT"); cu.body = "THE LUXE"; cu.size = 0.32; cu.align_x = "CENTER"; cu.extrude = 0.02
    lt = bpy.data.objects.new("luxe_txt", cu); link(lt, can); lt.location = (0, -1.87, 0.0); lt.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(neon("luxe_white", (1.0, 0.95, 0.85), 10))
    for sx in (-1, 1):
        tube(f"marq_rod{sx}", [(sx * 4, -1.5, 0.2), (sx * 4, 1.5, 3.2)], 0.04, gold, can)
        l = light(f"marq_down{sx}", "SPOT", (0, 0, 0), 1500, color=(1.0, 0.75, 0.45), size=0.2); l.parent = can
        l.location = (sx * 2.2, -1.0, -0.4); l.rotation_euler = (0, 0, 0); l.data.spot_size = math.radians(70); l.data.spot_blend = 0.6
    # red carpet down the steps with brass stanchions and velvet ropes
    carpet = velvet("red_carpet", (0.5, 0.02, 0.03))
    box("carpet", (2.0, 9, 0.02), (0, -5.2, 0.01), carpet, root, bevel=0)
    for k in range(3):
        box(f"carpet_step{k}", (2.0, 1.2 - k * 0.3, 0.02), (0, -0.6 + k * 0.15, 0.17 + k * 0.16), carpet, root, bevel=0)
    rope = velvet("velvet_rope", (0.45, 0.02, 0.05))
    for sx in (-1, 1):
        ys = [-9, -7, -5, -3]
        for i, y in enumerate(ys):
            st = empty(f"stan{sx}{i}", (sx * 1.4, y, 0), root)
            cone(f"stan_base{sx}{i}", 0.17, 0.14, 0.05, (0, 0, 0.025), gold, st); tube(f"stan_pole{sx}{i}", [(0, 0, 0), (0, 0, 0.95)], 0.025, gold, st)
            uvsphere(f"stan_top{sx}{i}", 0.05, (0, 0, 1.0), (1, 1, 1), gold, st, seg=16, rings=10)
            if i < len(ys) - 1:
                tube(f"rope{sx}{i}", catenary((sx * 1.4, y, 0.9), (sx * 1.4, ys[i + 1], 0.9), 0.22, n=8), 0.025, rope, root)
    # topiary in gold planters and lamp posts
    for sx in (-1, 1):
        cone(f"planter{sx}", 0.4, 0.5, 0.8, (sx * 3.6, -1.6, 0.4), gold, root)
        blob(f"topiary{sx}", [E((sx * 3.6, -1.6, 1.4), 0.45), E((sx * 3.6, -1.6, 2.1), 0.32)], mat("leaves_dark", (0.03, 0.15, 0.04), rough=0.7), root, res=0.04, sub=0)
        lp = empty(f"lamp{sx}", (sx * 5.5, -4.5, 0), root)
        tube(f"lamp_post{sx}", [(0, 0, 0), (0, 0, 3.4)], 0.07, mat("lamp_black", (0.02, 0.02, 0.02), rough=0.3, metal=0.6), lp)
        uvsphere(f"lamp_globe{sx}", 0.25, (0, 0, 3.6), (1, 1, 1.1), emit("globe", (1.0, 0.8, 0.55), 6), lp)
        l = light(f"lampL{sx}", "POINT", (0, 0, 0), 250, color=(1.0, 0.75, 0.45), size=0.25); l.parent = lp; l.location = (0, 0, 3.6)
    night_sky(0.6)
    light("ent_fill", "AREA", (0, -14, 6), 400, color=(0.6, 0.7, 1.0), size=10, target=(0, 0, 1.5))
    return dict(root=root, wings=wings, floor_z=floor_z)


def chandelier(name, loc, parent=None, s=1.0, lamp=0.0):
    """Crystal chandelier: gold ring frame, tiers of glass drops and glowing candle bulbs."""
    root = empty(name, loc, parent); root.scale = (s, s, s)
    gold = gold_mat()
    crystal = glass("crystal", (1.0, 1.0, 1.0), rough=0.0)
    tube(name + "_chain", [(0, 0, 0), (0, 0, 1.6)], 0.02, gold, root)
    drops_pts = []; bulb_pts = []
    for tier, (r, z, n) in enumerate([(0.9, 0.0, 16), (0.65, -0.35, 12), (0.4, -0.65, 8)]):
        torus(name + f"_ring{tier}", r, 0.025, (0, 0, z), gold, root)
        for k in range(n):
            a = k * math.tau / n
            x, y = r * math.cos(a), r * math.sin(a)
            for j in range(3): drops_pts.append((x, y, z - 0.1 - j * 0.09))
            bulb_pts.append((x, y, z + 0.12))
    bulbs_mesh(name + "_drops", drops_pts, 0.035, crystal, root)
    bulbs_mesh(name + "_bulbs", bulb_pts, 0.04, neon("candle_bulb", (1.0, 0.8, 0.5), 22), root)
    uvsphere(name + "_finial", 0.12, (0, 0, -0.95), (1, 1, 1.4), crystal, root)
    if lamp:
        l = light(name + "_L", "POINT", (0, 0, 0), lamp, color=(1.0, 0.78, 0.5), size=0.6); l.parent = root; l.location = (0, 0, -0.3)
    return root


# ------------------------------------------------------------------ glass elevator (outside the tower)
def glass_elevator():
    """Glass capsule with gold frame and floor, button panel showing 88, on the tower's facade with the city falling away."""
    root = empty("elevator")
    gold = gold_mat()
    car = empty("elev_car", (0, 0, 0), root)
    box("elev_floor", (2.2, 2.2, 0.12), (0, 0, -0.06), checker_marble("elev_marble", size=0.55), car, bevel=0.01)
    box("elev_ceiling", (2.2, 2.2, 0.12), (0, 0, 2.6), gold, car, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(f"elev_post{sx}{sy}", [(sx * 1.08, sy * 1.08, 0), (sx * 1.08, sy * 1.08, 2.6)], 0.05, gold, car)
    cg = glass("clear_glass", (0.95, 0.97, 1.0), 0.02)
    for k, (sz, lc) in enumerate([((2.1, 0.03, 2.5), (0, -1.08, 1.27)), ((0.03, 2.1, 2.5), (-1.08, 0, 1.27)), ((0.03, 2.1, 2.5), (1.08, 0, 1.27))]):
        box(f"elev_glass{k}", sz, lc, cg, car, bevel=0)
    box("elev_back", (2.1, 0.05, 2.5), (0, 1.08, 1.27), marble("elev_wall", (0.12, 0.1, 0.09), vein=(0.8, 0.6, 0.3)), car, bevel=0)
    tube("elev_rail", [(-1.0, -1.0, 1.0), (1.0, -1.0, 1.0)], 0.025, gold, car)
    panel = empty("elev_panel", (0.75, 1.04, 1.3), car)
    box("elev_panelb", (0.3, 0.03, 0.6), (0, 0, 0), gold, panel, bevel=0.01)
    box("elev_display", (0.22, 0.02, 0.1), (0, -0.02, 0.2), mat("disp_black", (0.01, 0.01, 0.01), rough=0.2), panel, bevel=0)
    cu = bpy.data.curves.new("elevnum", "FONT"); cu.body = "88"; cu.size = 0.08; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.003
    num = bpy.data.objects.new("elev_num", cu); link(num, panel); num.location = (0, -0.035, 0.2); num.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(neon("elev_red", (1.0, 0.25, 0.1), 15))
    for r in range(4):
        for c in range(2):
            uvsphere(f"elev_btn{r}{c}", 0.025, (-0.05 + c * 0.1, -0.025, 0.05 - r * 0.09), (1, 0.4, 1), neon("btn_glow", (1.0, 0.85, 0.6), 4) if (r, c) == (0, 1) else mat("btn", (0.9, 0.85, 0.75), rough=0.3), panel, seg=12, rings=8)
    l = light("elev_top", "AREA", (0, 0, 2.5), 120, color=(1.0, 0.8, 0.55), size=1.6); l.parent = car; l.rotation_euler = (0, 0, 0)
    # tower facade behind the car (+Y) with gold fins and lit windows, and the rails
    box("elev_tower", (40, 1, 400), (22.5, 2.0, 0), bpy.data.materials.get("tower_glass") or mat("tower_glass", (0.01, 0.012, 0.02), rough=0.08, metal=0.6), root, bevel=0)
    for k in range(1, 17):
        box(f"elev_fin{k}", (0.4, 0.6, 400), (2.5 + k * 2.5, 1.4, 0), gold, root, bevel=0)
    for sx in (-1, 1):
        box(f"elev_railv{sx}", (0.15, 0.3, 400), (sx * 1.25, 1.3, 0), gold, root, bevel=0)
    city_below(z=-300, n=360)
    night_sky(0.8)
    return dict(root=root, car=car, panel=panel)


# ------------------------------------------------------------------ the Sky Lounge, floor 88
def sky_lounge(seed=5):
    """Big lounge: checker-marble floor, floor-to-ceiling windows on -X and +Y walls (city far below, sky),
    crystal chandeliers, long marble bar with backlit bottle shelves, gold columns, velvet sofas and armchairs,
    round gold tables with champagne, potted palms. Entrance (elevator doors) on the -Y wall at x=+4."""
    rnd = random.Random(seed); root = empty("lounge")
    W, D, H = 16.0, 12.0, 4.8
    gold = gold_mat()
    box("lng_floor", (W, D, 0.1), (0, 0, -0.05), checker_marble("lng_marble", size=1.0), root, bevel=0)
    box("lng_ceiling", (W, D, 0.2), (0, 0, H + 0.1), mat("lng_ceil", (0.12, 0.09, 0.07), rough=0.6), root, bevel=0)
    for k in range(5):   # coffered ceiling beams in gold
        box(f"lng_cof{k}", (W, 0.2, 0.25), (0, -D / 2 + k * D / 4, H - 0.1), gold, root, bevel=0.01)
    # window walls: -X and +Y; gold mullions; real glass
    cg = glass("lounge_glass", (0.9, 0.95, 1.0), 0.02, trans=1.0)
    box("lng_win_back", (W, 0.05, H), (0, D / 2, H / 2), cg, root, bevel=0)
    box("lng_win_left", (0.05, D, H), (-W / 2, 0, H / 2), cg, root, bevel=0)
    for k in range(9):
        box(f"lng_mullb{k}", (0.12, 0.2, H), (-W / 2 + k * W / 8, D / 2, H / 2), gold, root, bevel=0)
    for k in range(7):
        box(f"lng_mulll{k}", (0.2, 0.12, H), (-W / 2, -D / 2 + k * D / 6, H / 2), gold, root, bevel=0)
    # solid walls: +X (bar wall) and -Y (entrance), dark wood panels with gold trim
    panel = mat("lng_panel", (0.12, 0.05, 0.03), rough=0.35, coat=0.4)
    box("lng_wall_right", (0.2, D, H), (W / 2, 0, H / 2), panel, root, bevel=0)
    box("lng_wall_front", (W, 0.2, H), (0, -D / 2, H / 2), panel, root, bevel=0)
    for k in range(7):
        box(f"lng_trim{k}", (W, 0.06, 0.06), (0, -D / 2 + 0.12, 0.9 + k * 0.6), gold, root, bevel=0) if k in (0, 5) else None
    # elevator doors (gold) on the -Y wall
    for sx in (-1, 1):
        box(f"lng_elevdoor{sx}", (0.75, 0.08, 2.6), (4.0 + sx * 0.38, -D / 2 + 0.14, 1.3), gold, root, bevel=0.005)
    box("lng_elevframe", (1.9, 0.1, 2.9), (4.0, -D / 2 + 0.11, 1.45), mat("lng_frame", (0.05, 0.03, 0.02), rough=0.3), root, bevel=0.01)
    # gold columns
    for x, y in ((-3, -2), (3, -2), (-3, 3), (3, 3)):
        cone(f"lng_col{x}{y}", 0.28, 0.28, H, (x, y, H / 2), marble("col_marble", (0.9, 0.88, 0.84)), root)
        cone(f"lng_colcap{x}{y}", 0.42, 0.3, 0.3, (x, y, H - 0.15), gold, root); cone(f"lng_colbase{x}{y}", 0.38, 0.38, 0.25, (x, y, 0.125), gold, root)
    # chandeliers
    for k, (x, y) in enumerate(((-4, 0), (1.5, 0), (-4, 3.5), (1.5, 3.5))):
        chandelier(f"lng_ch{k}", (x, y, H - 1.6), root, s=0.9, lamp=300)
    # the bar along +X wall
    bar = empty("bar", (W / 2 - 2.2, 0.5, 0), root)
    box("bar_counter", (0.9, 7.0, 1.1), (0, 0, 0.55), marble("bar_marble", (0.95, 0.94, 0.92), vein=(0.4, 0.38, 0.35)), bar, bevel=0.02)
    box("bar_kick", (0.92, 7.02, 0.12), (0, 0, 0.06), gold, bar, bevel=0.005)
    box("bar_edge", (0.95, 7.05, 0.05), (0, 0, 1.12), gold, bar, bevel=0.005)
    box("bar_glow", (0.02, 6.8, 0.04), (-0.46, 0, 1.0), emit("bar_led", (1.0, 0.75, 0.4), 8), bar, bevel=0)
    shelfback = emit("shelf_back", (1.0, 0.62, 0.3), 1.8, base=(0.4, 0.25, 0.12))
    box("bar_backlit", (0.1, 6.5, 2.6), (1.95, 0, 2.2), shelfback, bar, bevel=0)
    bottle_cols = [(0.6, 0.25, 0.05), (0.1, 0.4, 0.15), (0.75, 0.6, 0.2), (0.4, 0.05, 0.1), (0.85, 0.85, 0.9), (0.15, 0.2, 0.5)]
    for r in range(3):
        z = 1.25 + r * 0.8
        box(f"bar_shelf{r}", (0.4, 6.5, 0.04), (1.75, 0, z), glass("shelf_glass", (0.9, 0.95, 1.0), 0.05), bar, bevel=0)
        y = -3.1
        while y < 3.1:
            c = rnd.choice(bottle_cols); h = rnd.uniform(0.28, 0.38)
            bm_ = glass(f"bottle{bottle_cols.index(c)}", c, 0.05)
            cone(f"bottle{r}_{y:.2f}", 0.045, 0.045, h * 0.7, (1.75, y, z + 0.02 + h * 0.35), bm_, bar, segs=16)
            cone(f"bneck{r}_{y:.2f}", 0.045, 0.015, h * 0.3, (1.75, y, z + 0.02 + h * 0.85), bm_, bar, segs=16)
            y += rnd.uniform(0.12, 0.2)
    for k in range(5):   # bar stools
        st = empty(f"bstool{k}", (-1.0, -2.8 + k * 1.4, 0), bar)
        cone(f"bstool_seat{k}", 0.24, 0.22, 0.12, (0, 0, 0.82), velvet("stool_velvet", (0.45, 0.02, 0.05)), st)
        tube(f"bstool_pole{k}", [(0, 0, 0), (0, 0, 0.78)], 0.035, gold, st)
        cone(f"bstool_base{k}", 0.22, 0.22, 0.03, (0, 0, 0.015), gold, st)
    # seating groups: velvet sofas (curved blob), armchairs, round gold tables with flutes
    vels = [velvet("velvet_teal", (0.02, 0.18, 0.2)), velvet("velvet_wine", (0.35, 0.02, 0.06)), velvet("velvet_navy", (0.03, 0.05, 0.2))]
    groups = [(-5.2, -3.0, 30), (-5.0, 3.6, 150), (0.0, 4.3, 180), (-1.2, -3.5, 0)]
    tables = []
    for gi, (x, y, rz) in enumerate(groups):
        g = empty(f"seat{gi}", (x, y, 0), root); g.rotation_euler = (0, 0, math.radians(rz))
        vm = vels[gi % 3]
        sofa(f"sofa{gi}", (0, 0.55, 0), vm, g)
        for sx in (-1, 1):
            a = empty(f"armc{gi}{sx}", (sx * 1.6, -0.9, 0), g); a.rotation_euler = (0, 0, math.radians(sx * -55))
            sofa(f"armchair{gi}{sx}", (0, 0, 0), vm, a, seats=1)
        t = empty(f"table{gi}", (0, -0.4, 0), g)
        cone(f"table_top{gi}", 0.5, 0.5, 0.05, (0, 0, 0.55), marble("table_marble", (0.95, 0.94, 0.92)), t)
        cone(f"table_rim{gi}", 0.51, 0.51, 0.03, (0, 0, 0.52), gold, t); tube(f"table_ped{gi}", [(0, 0, 0), (0, 0, 0.52)], 0.04, gold, t)
        cone(f"table_foot{gi}", 0.3, 0.3, 0.03, (0, 0, 0.015), gold, t)
        cone(f"ice_bucket{gi}", 0.1, 0.12, 0.2, (0.2, 0.1, 0.68), mat("silver", (0.85, 0.85, 0.88), rough=0.15, metal=1.0), t)
        tube(f"champ{gi}", [(0.2, 0.1, 0.7), (0.22, 0.13, 0.98)], 0.035, glass("champ_bottle", (0.05, 0.2, 0.08), 0.05), t)
        tables.append(t)
    # palms in gold pots
    for k, (x, y) in enumerate(((-7.2, -5.2), (-7.2, 5.2), (6.8, 5.2))):
        cone(f"palm_pot{k}", 0.35, 0.45, 0.8, (x, y, 0.4), gold, root)
        els = [E((x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), 1.9 + 0.2 * math.sin(a * 3)), 0.22, (2.2, 0.7, 0.25), rot=(0, -20, math.degrees(a))) for a in [k2 * math.tau / 7 for k2 in range(7)]]
        tube(f"palm_trunk{k}", [(x, y, 0.8), (x, y, 1.9)], 0.06, mat("trunk", (0.3, 0.2, 0.1), rough=0.8), root)
        blob(f"palm_leaves{k}", els, mat("palm", (0.04, 0.25, 0.06), rough=0.6), root, res=0.04, sub=0)
    # piano? a grand piano adds luxury: black lacquer body
    pn = empty("piano", (-4.0, 0.8, 0), root); pn.rotation_euler = (0, 0, math.radians(-30))
    blob("piano_body", [E((0, 0, 0.85), 0.75, (1.0, 1.5, 0.18)), E((0.2, 0.5, 0.85), 0.6, (1.1, 1.0, 0.18))], mat("lacquer", (0.005, 0.005, 0.006), rough=0.05, coat=1.0), pn, res=0.03, sub=0)
    for (lx, ly) in ((-0.5, -0.8), (0.5, -0.8), (0.3, 1.1)):
        tube(f"piano_leg{lx}{ly}", [(lx, ly, 0), (lx, ly, 0.75)], 0.05, mat("lacquer", (0.005, 0.005, 0.006)), pn)
    box("piano_keys", (1.1, 0.25, 0.05), (0, -1.1, 0.8), mat("keys", (0.95, 0.94, 0.9), rough=0.3), pn, bevel=0.005)
    # outside: the city far below and the night sky
    city_below(z=-260, span=700, n=320)
    night_sky(0.8)
    wf = light("lng_window_fill", "AREA", (-W / 2 + 0.5, 0, H / 2), 600, color=(0.55, 0.65, 1.0), size=8, target=(0, 0, 1)); wf.visible_camera = False
    light("lng_bar_warm", "AREA", (W / 2 - 1, 0.5, H - 0.4), 500, color=(1.0, 0.7, 0.4), size=4, target=(W / 2 - 3, 0.5, 0))
    return dict(root=root, bar=bar, tables=tables, W=W, D=D, H=H)


def sofa(name, loc, m, parent, seats=3):
    """Upholstered velvet sofa / armchair: rounded plinth, seat cushions, tall back with tufting buttons,
    rolled arms, gold feet. Faces local -Y."""
    root = empty(name, loc, parent)
    w = 0.72 * seats
    g = gold_mat()
    box(name + "_plinth", (w + 0.42, 0.9, 0.24), (0, 0, 0.24), m, root, bevel=0.07, segs=4)
    for k in range(seats):
        x = -w / 2 + w * (k + 0.5) / seats
        box(name + f"_cush{k}", (w / seats - 0.03, 0.78, 0.17), (x, -0.04, 0.44), m, root, bevel=0.07, segs=4)
    box(name + "_back", (w + 0.42, 0.22, 0.62), (0, 0.36, 0.7), m, root, bevel=0.09, segs=4, rot=(-8, 0, 0))
    for k in range(seats * 2):
        for r_ in range(2):
            x = -w / 2 + (k + 0.5) * w / (seats * 2)
            uvsphere(name + f"_tuft{k}{r_}", 0.018, (x, 0.235 - r_ * 0.035, 0.62 + r_ * 0.2), (1, 0.6, 1), m, root, seg=8, rings=6)
    for sx in (-1, 1):
        box(name + f"_arm{sx}", (0.2, 0.9, 0.36), (sx * (w / 2 + 0.11), 0, 0.5), m, root, bevel=0.09, segs=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cone(name + "_foot", 0.035, 0.022, 0.12, (sx * (w / 2 + 0.15), sy * 0.36, 0.06), g, root, segs=12)
    return root

def face(loc, target):
    """rot_z (deg) that turns a character standing at loc (facing -Y at rot 0) toward target."""
    return math.degrees(math.atan2(target[0] - loc[0], -(target[1] - loc[1])))
