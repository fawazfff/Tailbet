"""Night look v2: warm neon street, separated hero, rich gold. Shared by all night shots."""
import bpy, math, random
from model import mat, link, empty, rbox, uvsphere
from sets import light, world, windows_mat

def collection_of(prefixes, name):
    """Every mesh/curve whose own name, or any ancestor's name, starts with one of the prefixes."""
    c = bpy.data.collections.new(name)       # not linked to the scene: only used as a light-linking set
    def hit(o):
        while o:
            if o.name.startswith(prefixes): return True
            o = o.parent
        return False
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and hit(o): c.objects.link(o)
    return c

def hero_rims(prefixes=("BB",), center=(0, 0, 1.2), warm=4500, cool=3500, name="hero"):
    """Rim lights that light only the hero (Cycles light linking), so the set is not burned."""
    col = collection_of(prefixes, name + "_set")
    cx, cy, cz = center
    r1 = light(name + "_rimW", "AREA", (cx + 2.0, cy + 2.4, cz + 2.0), warm, color=(1.0, 0.62, 0.3), size=1.2, target=center)
    r2 = light(name + "_rimC", "AREA", (cx - 2.2, cy + 2.2, cz + 1.6), cool, color=(0.35, 0.75, 1.0), size=1.2, target=center)
    for r in (r1, r2):
        r.light_linking.receiver_collection = col
        r.visible_glossy = True          # the rim on a black glossy body IS the specular highlight
    return r1, r2

def neon_signs(seed=5):
    """Glowing shop signs and awnings along the building fronts: colour and depth behind the characters."""
    rnd = random.Random(seed)
    cols = [(1.0, 0.18, 0.55), (0.1, 0.9, 1.0), (1.0, 0.62, 0.1), (0.6, 0.3, 1.0), (1.0, 0.85, 0.3)]
    for i, x in enumerate(range(-22, 23, 4)):
        c = cols[i % len(cols)]
        w = rnd.uniform(1.4, 2.4)
        rbox(f"sign{i}", (w, 0.08, 0.38), (x + rnd.uniform(-0.4, 0.4), 5.5, rnd.uniform(2.3, 2.9)),
             mat(f"neon{i}", c, emit=c, emit_strength=4), bevel=0.04)
        # lit shop window at street level
        sc_ = [(1.0, 0.38, 0.08), (0.25, 0.6, 1.0), (1.0, 0.2, 0.4), (0.95, 0.62, 0.15), (0.45, 1.0, 0.6)][(i * 3) % 5]
        shop_window(i, x + rnd.uniform(-0.3, 0.3), w * 1.1, sc_, rnd)
    # string lights across the street front: warm bokeh dots in every background
    bulbm = mat("string_bulb", (1, 0.8, 0.5), emit=(1.0, 0.68, 0.3), emit_strength=18)
    for k in range(-50, 51):
        x = k * 0.45
        z = 3.9 - 0.35 * math.cos((x % 4.5) / 4.5 * 2 * math.pi) ** 2
        uvsphere(f"sb{k}", 0.045, (x, 5.6, z), (1, 1, 1), bulbm)

def shop_window(i, x, w, col, rnd, y=5.45, z0=0.3, h=1.5):
    """A lit shop front with depth: glowing back wall (brighter at the top), shelf silhouettes, mullions and a frame."""
    dark = mat("trim", (0.02, 0.02, 0.022), rough=0.4)
    # glowing interior back wall with a vertical gradient
    m = bpy.data.materials.new(f"shopw{i}"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    em = N.new("ShaderNodeEmission"); out = N["Material Output"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); ramp = N.new("ShaderNodeValToRGB")
    warm = tuple(0.15 + 0.85 * c for c in col)
    ramp.color_ramp.elements[0].color = (col[0] * 0.25, col[1] * 0.25, col[2] * 0.25, 1)
    ramp.color_ramp.elements[1].color = (*warm, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.6
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    def slab(name, size, loc, mm):
        o = rbox(name, size, loc, mm, bevel=0.0)
        for md in list(o.modifiers): o.modifiers.remove(md)
        return o
    slab(f"shopback{i}", (w, 0.04, h), (x, y + 0.45, z0 + h / 2), m)
    # shelves and goods: dark silhouettes against the glow
    for k in range(3):
        zz = z0 + 0.3 + k * 0.42
        slab(f"shelf{i}_{k}", (w * 0.9, 0.3, 0.03), (x, y + 0.3, zz), dark)
        n = rnd.randint(3, 6)
        for j in range(n):
            gx = x - w * 0.4 + (j + 0.5) * w * 0.8 / n; gh = rnd.uniform(0.12, 0.3)
            slab(f"good{i}_{k}_{j}", (rnd.uniform(0.1, 0.22), 0.15, gh), (gx, y + 0.3, zz + gh / 2 + 0.015), dark)
    # side walls of the recess, mullions and frame
    for sx in (-1, 1): slab(f"jamb{i}{sx}", (0.06, 0.5, h), (x + sx * w / 2, y + 0.22, z0 + h / 2), dark)
    slab(f"head{i}", (w + 0.12, 0.08, 0.1), (x, y, z0 + h + 0.03), dark)
    slab(f"sill{i}", (w + 0.12, 0.12, 0.08), (x, y, z0 - 0.02), dark)
    slab(f"mull{i}", (0.04, 0.05, h), (x, y, z0 + h / 2), dark)

def skyline(seed=9, y=22, dusk=False, hmin=14, hmax=30):
    """Far city: tall towers with lit windows, seen above the street buildings."""
    rnd = random.Random(seed)
    for i, x in enumerate(range(-40, 41, 5)):
        h = rnd.uniform(hmin, hmax); w = rnd.uniform(3.5, 4.8)
        lit = rnd.choice([(1.0, 0.7, 0.4), (0.7, 0.85, 1.0), (1.0, 0.8, 0.55)])
        m = mat(f"farsil{i}", (0.12, 0.08, 0.12), rough=0.7) if dusk else windows_mat(f"farwin{i}", (0.04, 0.045, 0.07), lit, i + 80)
        o = rbox(f"far{i}", (w, 4, h), (x + rnd.uniform(-1, 1), y + rnd.uniform(0, 6), h / 2), m, bevel=0.0)
        for md in list(o.modifiers): o.modifiers.remove(md)

def sky(top=(0.08, 0.1, 0.28), horizon=(0.6, 0.3, 0.4), strength=1.6, spread=0.35):
    """Gradient world: deep blue overhead, warm city glow at the horizon."""
    w = bpy.data.worlds.new("sky"); w.use_nodes = True; nt = w.node_tree; N = nt.nodes
    bg = N["Background"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*horizon, 1)
    ramp.color_ramp.elements[1].position = spread; ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.5; mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = w

def rich_gold():
    m = bpy.data.materials.get("coin_gold")
    if m:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1.0, 0.42, 0.04, 1); b.inputs["Roughness"].default_value = 0.42
        b.inputs["Metallic"].default_value = 0.85
        b.inputs["Emission Color"].default_value = (1.0, 0.55, 0.12, 1)
    g = bpy.data.materials.get("coin_glyph")
    if g:
        gb = g.node_tree.nodes["Principled BSDF"]
        gb.inputs["Base Color"].default_value = (0.45, 0.2, 0.02, 1); gb.inputs["Roughness"].default_value = 0.3

def night_grade(sc):
    sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = 0.85
