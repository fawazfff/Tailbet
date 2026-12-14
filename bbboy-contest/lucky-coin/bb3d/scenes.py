"""All sets for The Lucky Coin. Each build_*() makes one set in a fresh scene and returns a dict of useful objects.
Characters are placed by the shot code. Units: metres, BB Boy is about 1.8 tall, Pip about 0.9."""
import bpy, math, random
from mathutils import Vector
from model import mat, link, empty, uvsphere, rbox, tube
from sets import light, Cam, street, coin, asphalt, windows_mat
from look import sky, neon_signs, hero_rims, rich_gold, night_grade, skyline, shop_window
from pip import cyl


def slab(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    o = rbox(name, size, loc, m, parent, bevel=0.0, rot=rot)
    for md in list(o.modifiers): o.modifiers.remove(md)
    return o


def text(body, loc, size, m, rot=(90, 0, 0), extrude=0.01, align="CENTER", font="DejaVuSans-Bold.ttf"):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = "CENTER"
    try: cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/" + font, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new("txt", cu); link(o); o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    cu.materials.append(m)
    return o


# ------------------------------------------------------------------ night street (shots 1, 2, 4, 5, 6)
def build_street(sc, rain_lamp=True):
    sky(); night_grade(sc)
    street(); neon_signs(); skyline()
    light("key", "AREA", (-2.5, -4.0, 3.5), 650, color=(0.85, 0.9, 1.0), size=3, target=(0, 0, 1.0))
    light("fill", "AREA", (3.0, -3.0, 1.5), 200, color=(0.8, 0.85, 1.0), size=3, target=(0, 0, 1.0))
    return {}


def build_bench(sc):
    """Same street, a bench under the lamp on the sidewalk (shot 4)."""
    d = build_street(sc)
    wood = mat("bench_wood", (0.28, 0.12, 0.05), rough=0.5); iron = mat("bench_iron", (0.02, 0.02, 0.025), rough=0.35, metal=0.7)
    for k in range(3): rbox(f"seat{k}", (1.9, 0.12, 0.05), (-4.6, 3.3 + k * 0.14, 0.62), wood, bevel=0.015)
    for k in range(2): rbox(f"back{k}", (1.9, 0.05, 0.12), (-4.6, 3.66, 0.82 + k * 0.17), wood, bevel=0.015)
    for sx in (-0.85, 0.85):
        rbox("leg", (0.06, 0.4, 0.6), (-4.6 + sx, 3.45, 0.3), iron, bevel=0.01)
        rbox("legb", (0.06, 0.05, 0.5), (-4.6 + sx, 3.67, 0.85), iron, bevel=0.01)
    return d


# ------------------------------------------------------------------ boutique (shot 3a)
def build_boutique(sc):
    sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = 0.6
    floor = mat("marble", (0.85, 0.83, 0.8), rough=0.12)
    wall = mat("boutique_wall", (0.92, 0.88, 0.82), rough=0.6)
    gold = mat("trim_gold", (1.0, 0.55, 0.12), rough=0.25, metal=1.0)
    slab("floor", (20, 20, 0.1), (0, 0, -0.05), floor)
    slab("backwall", (20, 0.2, 6), (0, 4, 3), wall)
    for x in (-3, 3): slab("pillar", (0.3, 0.3, 6), (x, 3.8, 3), gold)
    # pedestal with the sneaker and the price tag
    cyl("pedestal", 0.45, 1.0, (1.2, 1.2, 0.5), mat("ped", (0.95, 0.95, 0.95), rough=0.3))
    cyl("ped_top", 0.48, 0.04, (1.2, 1.2, 1.02), gold)
    sneaker = empty("sneaker", (1.2, 1.2, 1.04))
    shoe_w = mat("shoe_lux", (0.97, 0.96, 0.94), rough=0.35)
    rbox("s_sole", (0.42, 0.18, 0.06), (0, 0, 0.03), mat("sole_gold", (1, 0.6, 0.15), rough=0.3, metal=1), sneaker, bevel=0.03)
    rbox("s_up", (0.36, 0.16, 0.14), (-0.03, 0, 0.12), shoe_w, sneaker, bevel=0.06)
    rbox("s_toe", (0.16, 0.16, 0.08), (0.14, 0, 0.09), shoe_w, sneaker, bevel=0.06)
    sneaker.rotation_euler = (0, 0, math.radians(-25))
    tag = empty("tag", (1.2, 0.7, 1.15))
    slab("tag_card", (0.5, 0.02, 0.22), (0, 0, 0), mat("tagw", (0.98, 0.97, 0.95), rough=0.5), tag)
    text("$9,999", (0, -0.015, 0), 0.13, mat("tag_ink", (0.02, 0.02, 0.02), rough=0.5), extrude=0.002).parent = tag
    # brand sign on the wall
    text("LUXE", (0, 3.88, 4.2), 0.9, gold, extrude=0.04)
    # display shelves with more sneakers
    for k, x in enumerate((-2.2, -1.3, 2.2)):
        slab("shelf", (0.8, 0.4, 0.04), (x, 3.7, 1.9), gold)
        rbox("s_small", (0.3, 0.12, 0.12), (x, 3.65, 1.98), shoe_w, bevel=0.05)
    light("key", "AREA", (-2.0, -3.0, 4.0), 900, color=(1.0, 0.95, 0.88), size=4, target=(0, 0, 1))
    light("fill", "AREA", (3.0, -2.0, 2.0), 300, color=(1.0, 0.9, 0.8), size=3, target=(0, 0, 1))
    light("spot", "SPOT", (1.2, 1.2, 4.0), 600, color=(1.0, 0.92, 0.75), size=0.2, target=(1.2, 1.2, 1.0))
    bpy.context.scene.world = bpy.data.worlds.new("w"); bpy.context.scene.world.use_nodes = True
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.85, 0.78, 1)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    return {"tag": tag, "sneaker": sneaker}


# ------------------------------------------------------------------ restaurant door (shot 3b)
def build_restaurant(sc):
    sky(); night_grade(sc)
    street(); skyline()
    stone = mat("stone", (0.75, 0.7, 0.62), rough=0.6)
    gold = mat("trim_gold", (1.0, 0.55, 0.12), rough=0.25, metal=1.0)
    red = mat("awning_red", (0.45, 0.02, 0.04), rough=0.6)
    slab("facade", (8, 0.3, 5), (0, 3.4, 2.5), stone)
    door = empty("door_pivot", (-0.6, 3.2, 0))                   # hinge on the left
    slab("door_panel", (1.2, 0.08, 2.4), (0.6, 0, 1.2), mat("door_wood", (0.12, 0.04, 0.02), rough=0.35), door)
    slab("door_glass", (0.7, 0.09, 1.1), (0.6, 0, 1.55), mat("door_glow", (1, 0.7, 0.4), emit=(1.0, 0.65, 0.3), emit_strength=2.5), door)
    cyl("handle", 0.03, 0.4, (1.05, -0.08, 1.15), gold, door)
    slab("door_hole", (1.25, 0.2, 2.45), (0, 3.35, 1.22), mat("inside", (1, 0.7, 0.4), emit=(1.0, 0.6, 0.3), emit_strength=1.2))
    for x in (-0.9, 0.9): slab("frame", (0.12, 0.4, 2.6), (x * 0.75, 3.2, 1.3), gold)
    slab("awning", (3.4, 1.2, 0.08), (0, 2.75, 3.0), red, rot=(-15, 0, 0))
    text("CHEZ LUXE", (0, 3.22, 3.7), 0.42, gold, extrude=0.03)
    text("★★★★★", (0, 3.22, 3.25), 0.22, gold, extrude=0.02)
    rope = mat("velvet", (0.5, 0.02, 0.05), rough=0.7)
    for x in (-1.6, 1.6):
        cyl("post", 0.05, 0.95, (x, 2.2, 0.48), gold); uvsphere("post_top", 0.07, (x, 2.2, 0.98), (1, 1, 1), gold)
    tube("rope", [(-1.6, 2.2, 0.9), (0, 2.2, 0.7), (1.6, 2.2, 0.9)], 0.03, rope)
    for x in (-2.2, 2.2):
        uvsphere("lantern", 0.15, (x, 3.1, 2.4), (1, 1, 1.4), mat("lant", (1, 0.8, 0.5), emit=(1, 0.7, 0.35), emit_strength=15))
        light("lant_l", "POINT", (x, 2.9, 2.4), 120, color=(1, 0.7, 0.4), size=0.2)
    light("key", "AREA", (-2.5, -4.0, 3.5), 650, color=(0.85, 0.9, 1.0), size=3, target=(0, 1, 1.0))
    light("fill", "AREA", (3.0, -3.0, 1.5), 200, color=(0.8, 0.85, 1.0), size=3, target=(0, 1, 1.0))
    return {"door": door}


# ------------------------------------------------------------------ car showroom (shot 3c)
def toy_car(loc=(0, 0, 0), color=(1.0, 0.55, 0.08)):
    root = empty("car", loc)
    paint = mat("car_paint", color, rough=0.15, metal=1.0, coat=1.0)
    glass = mat("car_glass", (0.01, 0.01, 0.015), rough=0.03, coat=1.0)
    black = mat("tyre", (0.02, 0.02, 0.02), rough=0.8); rim = mat("rim", (0.9, 0.9, 0.92), rough=0.15, metal=1)
    rbox("car_body", (3.0, 1.4, 0.42), (0, 0, 0.46), paint, root, bevel=0.2)
    rbox("car_nose", (1.0, 1.3, 0.26), (1.35, 0, 0.38), paint, root, bevel=0.13)
    rbox("car_cabin", (1.3, 1.1, 0.34), (-0.15, 0, 0.78), glass, root, bevel=0.16)
    rbox("spoiler", (0.12, 1.3, 0.05), (-1.3, 0, 0.98), paint, root, bevel=0.02)
    for sx in (-1.2, 1.2): rbox("spl", (0.06, 0.06, 0.25), (-1.3, sx * 0.45, 0.85), paint, root, bevel=0.01)
    for x in (-0.85, 0.9):
        for y in (-0.62, 0.62):
            w = cyl("tyre", 0.3, 0.22, (x, y, 0.3), black, root); w.rotation_euler = (math.radians(90), 0, 0)
            r = cyl("rim", 0.17, 0.24, (x, y, 0.3), rim, root); r.rotation_euler = (math.radians(90), 0, 0)
    for y in (-0.42, 0.42):
        uvsphere("headlight", 0.08, (1.82, y, 0.42), (0.5, 1.4, 0.7), mat("hl", (1, 1, 0.9), emit=(1, 0.95, 0.8), emit_strength=8), root)
    return root


def build_showroom(sc):
    sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = 0.5
    floor = mat("show_floor", (0.08, 0.08, 0.09), rough=0.08)
    slab("floor", (30, 30, 0.1), (0, 0, -0.05), floor)
    slab("backwall", (30, 0.2, 8), (0, 6, 4), mat("sw", (0.05, 0.05, 0.06), rough=0.7))
    for k in range(7):
        slab(f"strip{k}", (0.12, 0.05, 6), (-6 + k * 2, 5.85, 3), mat("strip", (1, 1, 1), emit=(0.9, 0.95, 1.0), emit_strength=6))
    turn = cyl("turntable", 2.0, 0.12, (0.8, 1.6, 0.06), mat("turn", (0.6, 0.6, 0.62), rough=0.2, metal=1))
    car = toy_car((0.8, 1.6, 0.12)); car.rotation_euler = (0, 0, math.radians(-125))
    text("SUPERCAR", (0, 5.7, 6.6), 0.8, mat("sc_txt", (1, 1, 1), emit=(1, 0.9, 0.7), emit_strength=4), extrude=0.03)
    light("key", "AREA", (-3.0, -3.0, 5.0), 1400, color=(0.95, 0.97, 1.0), size=5, target=(0.5, 1.5, 0.6))
    light("top", "AREA", (0.8, 1.6, 5.5), 1200, color=(1, 1, 1), size=4, target=(0.8, 1.6, 0))
    light("rim", "AREA", (4.0, 4.0, 2.5), 900, color=(0.5, 0.7, 1.0), size=3, target=(0.8, 1.6, 0.6))
    sky(top=(0.02, 0.02, 0.03), horizon=(0.05, 0.05, 0.07), strength=1.0)
    return {"car": car}


# ------------------------------------------------------------------ crowd (shot 7) and sunset (7, 8)
def crowd(n=14, seed=4, center=(0, 0.2), r=(2.2, 3.4)):
    rnd = random.Random(seed)
    cols = [(0.8, 0.2, 0.2), (0.15, 0.35, 0.8), (0.9, 0.6, 0.1), (0.2, 0.6, 0.35), (0.6, 0.3, 0.7), (0.85, 0.85, 0.85)]
    out = []
    for i in range(n):
        a = math.radians(rnd.uniform(25, 155)); d = rnd.uniform(*r)
        x, y = center[0] + d * math.cos(a) * 1.4, center[1] + d * math.sin(a)
        p = empty(f"fan{i}", (x, y, 0))
        h = rnd.uniform(1.6, 2.3); c = rnd.choice(cols)
        rbox("fan_body", (0.5, 0.36, h * 0.6), (0, 0, h * 0.42), mat(f"fan{i}", c, rough=0.6), p, bevel=0.16)
        uvsphere("fan_head", 0.2, (0, 0, h * 0.86), (1, 1, 1.1), mat("skin%d" % (i % 3), [(0.85, 0.6, 0.45), (0.5, 0.32, 0.2), (0.3, 0.18, 0.1)][i % 3], rough=0.5), p)
        for sx in (-1, 1): tube("fan_leg", [(sx * 0.12, 0, 0.0), (sx * 0.12, 0, h * 0.2)], 0.06, mat("jeans", (0.06, 0.08, 0.15), rough=0.7), p)
        out.append(p)
    return out


def sunset_sky(strength=1.6, sun=None):
    sky(top=(0.12, 0.18, 0.5), horizon=(1.0, 0.38, 0.1), strength=strength, spread=0.12)
    w = bpy.context.scene.world.node_tree.nodes["Color Ramp"].color_ramp
    e = w.elements.new(0.05); e.color = (1.0, 0.55, 0.35, 1)          # pink-gold band just above the horizon
    if sun:
        uvsphere("sun_disc", sun[3], sun[:3], (1, 1, 1), mat("sun_disc", (1, 0.7, 0.3), emit=(1.0, 0.6, 0.2), emit_strength=6))


def build_dance(sc):
    """The same street at the moment the sun breaks through (shot 7)."""
    sunset_sky(0.8)
    sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = 0.7
    street(); neon_signs(); skyline()
    light("sun", "SUN", (0, 0, 10), 3.2, color=(1.0, 0.72, 0.42), angle=0.05)
    bpy.data.objects["sun"].rotation_euler = (math.radians(62), 0, math.radians(-35))
    light("fill", "AREA", (2.5, -3.0, 2.0), 300, color=(1.0, 0.85, 0.7), size=3, target=(0, 0, 1.0))
    fans = crowd()
    return {"crowd": fans}


def build_rooftop(sc):
    sunset_sky(0.75, sun=(-6, 120, 7, 6))
    sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = 0.6
    slab("roof", (16, 12, 0.2), (0, 2, -0.1), mat("roof_tiles", (0.32, 0.2, 0.15), rough=0.8))
    slab("parapet", (16, 0.4, 0.5), (0, 3.6, 0.25), mat("brick", (0.45, 0.2, 0.12), rough=0.8))
    skyline(seed=11, y=45, dusk=True, hmin=5, hmax=12)
    # string lights over the table
    bulbm = mat("string_bulb", (1, 0.8, 0.5), emit=(1.0, 0.68, 0.3), emit_strength=18)
    for k in range(-30, 31):
        x = k * 0.22; z = 3.0 - 0.5 * math.cos(x / 6.6 * math.pi) ** 2
        uvsphere(f"rb{k}", 0.04, (x, 2.2, z), (1, 1, 1), bulbm)
    # crate table with two bowls of noodles and the full hat
    wood = mat("crate", (0.45, 0.25, 0.1), rough=0.7)
    rbox("table", (1.0, 0.7, 0.45), (0, 0.2, 0.225), wood, bevel=0.02)
    bowls = []
    for x in (-0.25, 0.25):
        b = cyl("bowl", 0.17, 0.12, (x, 0.15, 0.51), mat("bowl_red", (0.7, 0.06, 0.05), rough=0.3), r2=0.2, open_top=True)
        cyl("broth", 0.18, 0.01, (x, 0.15, 0.55), mat("broth", (0.85, 0.5, 0.15), rough=0.2))
        for k in range(10):
            a = k / 10 * math.tau
            tube("noodle", [(x + 0.14 * math.cos(a), 0.15 + 0.14 * math.sin(a), 0.56), (x + 0.04 * math.cos(a + 1), 0.15 + 0.05 * math.sin(a + 1), 0.57),
                            (x - 0.1 * math.cos(a), 0.15 - 0.1 * math.sin(a), 0.56)], 0.008, mat("noodle", (0.98, 0.85, 0.5), rough=0.4))
        bowls.append(b)
    light("sun", "SUN", (0, 0, 10), 3.0, color=(1.0, 0.62, 0.32), angle=0.06)
    bpy.data.objects["sun"].rotation_euler = (math.radians(75), 0, math.radians(150))
    light("fill", "AREA", (-2.0, -3.0, 2.0), 350, color=(1.0, 0.8, 0.65), size=3, target=(0, 0, 1.0))
    return {"bowls": bowls}
