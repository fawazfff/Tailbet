"""Version 2 sets and props for the one-day story: home kitchen, sneaker shop interior, restaurant interior,
wedge supercar with price stand, Pip the street guitarist, crowd characters with faces, guitar case, noodles."""
import bpy, math, random
from mathutils import Vector
from model import mat, link, empty, uvsphere, rbox, tube, eye_material
from sets import light
from pip import cyl
from scenes import slab, text
from look import sky


def world_color(col, strength):
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def grade(sc, look="AgX - Punchy", exposure=0.6):
    sc.view_settings.look = look; sc.view_settings.exposure = exposure


# ------------------------------------------------------------------ home kitchen (morning)
def build_home(sc):
    grade(sc, exposure=0.5); world_color((0.55, 0.62, 0.75), 0.5)
    wall = mat("home_wall", (0.55, 0.62, 0.7), rough=0.8); floor = mat("home_floor", (0.35, 0.22, 0.14), rough=0.5)
    slab("floor", (10, 10, 0.1), (0, 1, -0.05), floor)
    slab("backwall", (10, 0.2, 4), (0, 2.4, 2), wall)
    slab("sidewall", (0.2, 6, 4), (-3.2, 0, 2), wall)
    # window with cold rainy light
    slab("window", (1.6, 0.05, 1.2), (1.6, 2.29, 1.9), mat("win_glass", (0.7, 0.8, 0.95), emit=(0.65, 0.75, 0.95), emit_strength=3.0))
    for z in (1.3, 2.5): slab("win_frame", (1.7, 0.08, 0.08), (1.6, 2.26, z), mat("frame_w", (0.9, 0.9, 0.88), rough=0.5))
    slab("win_mid", (0.06, 0.08, 1.2), (1.6, 2.26, 1.9), mat("frame_w", (0.9, 0.9, 0.88), rough=0.5))
    light("window_l", "AREA", (1.6, 2.0, 1.9), 220, color=(0.7, 0.8, 1.0), size=1.6, target=(0, 0, 1))
    # counter + fridge
    counter = mat("counter", (0.85, 0.85, 0.82), rough=0.4)
    rbox("counter", (2.0, 0.7, 0.95), (-1.6, 1.9, 0.475), counter, bevel=0.03)
    fr = mat("fridge", (0.92, 0.93, 0.95), rough=0.25)
    rbox("fridge_body", (0.95, 0.8, 2.0), (-0.3, 1.9, 1.0), fr, bevel=0.06)
    slab("fridge_in", (0.82, 0.05, 1.85), (-0.3, 1.52, 1.0), mat("fridge_glow", (0.85, 0.92, 1.0), emit=(0.8, 0.9, 1.0), emit_strength=0.0))
    for z in (0.55, 1.05, 1.5): slab("fridge_shelf", (0.8, 0.6, 0.02), (-0.3, 1.85, z), mat("shelf_glass", (0.8, 0.85, 0.9), rough=0.1))
    door = empty("fridge_door", (-0.77, 1.48, 0))           # hinge on the left edge
    rbox("fridge_door_panel", (0.95, 0.08, 1.98), (0.475, 0, 1.0), fr, door, bevel=0.04)
    rbox("fridge_handle", (0.04, 0.05, 0.5), (0.85, -0.07, 1.2), mat("chrome", (0.9, 0.9, 0.92), rough=0.1, metal=1), door, bevel=0.015)
    # table + empty plate, a calendar with "RENT DUE"
    rbox("table", (1.1, 0.8, 0.05), (1.4, 0.6, 0.78), mat("table_wood", (0.45, 0.28, 0.15), rough=0.5), bevel=0.02)
    for x in (-0.45, 0.45):
        for y in (-0.3, 0.3): rbox("tleg", (0.05, 0.05, 0.78), (1.4 + x, 0.6 + y, 0.39), mat("table_wood", (0.45, 0.28, 0.15)), bevel=0.01)
    cyl("plate", 0.16, 0.02, (1.3, 0.5, 0.82), mat("plate", (0.95, 0.95, 0.95), rough=0.3))
    slab("calendar", (0.5, 0.02, 0.6), (0.6, 2.29, 2.0), mat("cal", (0.95, 0.95, 0.92), rough=0.6))
    text("RENT\nDUE!", (0.6, 2.27, 1.95), 0.12, mat("red_ink", (0.8, 0.02, 0.02), rough=0.5), extrude=0.003)
    light("key", "AREA", (-1.5, -3.0, 3.0), 450, color=(1.0, 0.95, 0.9), size=3, target=(0, 1, 1))
    light("fill", "AREA", (2.5, -2.5, 1.6), 150, color=(0.8, 0.85, 1.0), size=3, target=(0, 1, 1))
    lamp = light("ceiling", "POINT", (0, 0.5, 3.6), 150, color=(1.0, 0.85, 0.65), size=0.3)
    return {"door": door, "fridge_glow": "fridge_glow"}


def wallet():
    """Brown wallet, two halves hinged at the spine (open with rotate on 'wl_half')."""
    root = empty("wallet")
    lth = mat("leather", (0.28, 0.12, 0.05), rough=0.55)
    rbox("wl_back", (0.2, 0.03, 0.13), (0, 0, 0), lth, root, bevel=0.012)
    half = empty("wl_half", (-0.1, 0, 0), root)
    rbox("wl_front", (0.2, 0.03, 0.13), (0.1, -0.03, 0), lth, half, bevel=0.012)
    slab("wl_inside", (0.18, 0.005, 0.11), (0, -0.017, 0), mat("leather_in", (0.18, 0.07, 0.03), rough=0.7), root)
    return root, half


def moth():
    root = empty("moth")
    gm = mat("moth", (0.45, 0.42, 0.38), rough=0.8)
    uvsphere("moth_body", 0.02, (0, 0, 0), (1, 2.2, 1), gm, root)
    wings = []
    for sx in (-1, 1):
        w = empty("moth_w", (0, 0, 0), root)
        slab("moth_wing", (0.05, 0.04, 0.003), (sx * 0.027, 0, 0), gm, w)
        wings.append(w)
    return root, wings


# ------------------------------------------------------------------ sneaker shop interior
def sneaker(name, colors, loc=(0, 0, 0), rot=0, s=1.0, parent=None):
    """Showy toy sneaker. colors: (upper, sole, accent)."""
    root = empty(name, loc, parent); root.rotation_euler = (0, 0, math.radians(rot)); root.scale = (s, s, s)
    up, so, ac = [mat(f"{name}_{k}", c, rough=r, metal=m) for k, (c, r, m) in zip("usa", [(colors[0], 0.35, 0), (colors[1], 0.3, 0), (colors[2], 0.25, 0.6)])]
    rbox("sn_sole", (0.44, 0.17, 0.06), (0, 0, 0.03), so, root, bevel=0.03)
    rbox("sn_up", (0.34, 0.15, 0.15), (-0.04, 0, 0.13), up, root, bevel=0.06)
    rbox("sn_toe", (0.18, 0.15, 0.09), (0.13, 0, 0.09), up, root, bevel=0.06)
    rbox("sn_swoosh", (0.24, 0.155, 0.03), (-0.02, 0, 0.12), ac, root, bevel=0.012, rot=(0, math.radians(-12), 0))
    for k in range(3): rbox("sn_lace", (0.02, 0.12, 0.012), (0.0 + k * 0.05, 0, 0.21 - k * 0.02), mat("lace_w", (0.95, 0.95, 0.95)), root, bevel=0.005)
    return root


def build_shoe_shop(sc):
    grade(sc, exposure=0.55); world_color((0.9, 0.85, 0.78), 0.5)
    floor = mat("marble", (0.85, 0.83, 0.8), rough=0.12); wall = mat("boutique_wall", (0.92, 0.88, 0.82), rough=0.6)
    gold = mat("trim_gold", (1.0, 0.55, 0.12), rough=0.25, metal=1.0)
    slab("floor", (24, 24, 0.1), (0, 2, -0.05), floor)
    slab("backwall", (24, 0.2, 6), (0, 4, 3), wall)
    slab("sidewall", (0.2, 10, 6), (-4.5, 0, 3), wall)
    text("LUXE KICKS", (0, 3.88, 4.3), 0.6, gold, extrude=0.04)
    # entrance door on the left wall: a glowing glass opening
    slab("entrance", (0.05, 1.4, 2.5), (-4.38, 0.2, 1.25), mat("street_glow", (0.6, 0.7, 0.9), emit=(0.55, 0.65, 0.9), emit_strength=2))
    # wall of sneakers on lit gold shelves
    cols = [((0.9, 0.1, 0.1), (1, 1, 1), (0.1, 0.1, 0.1)), ((0.1, 0.3, 0.9), (1, 1, 1), (1, 0.6, 0.1)), ((0.95, 0.95, 0.95), (0.1, 0.1, 0.1), (1, 0.55, 0.1)),
            ((0.1, 0.1, 0.1), (1, 0.6, 0.15), (1, 1, 1)), ((0.2, 0.75, 0.4), (1, 1, 1), (0.95, 0.95, 0.2)), ((0.85, 0.4, 0.75), (1, 1, 1), (0.2, 0.2, 0.2))]
    k = 0
    for row, z in enumerate((1.2, 2.0, 2.8)):
        for col, x in enumerate((-3.2, -2.2, -1.2, 1.6, 2.6, 3.6)):
            slab("shelf", (0.8, 0.45, 0.04), (x, 3.7, z), gold)
            slab("shelf_light", (0.7, 0.02, 0.02), (x, 3.85, z + 0.4), mat("strip_w", (1, 1, 1), emit=(1, 0.95, 0.85), emit_strength=8))
            sneaker(f"wall_sn{k}", cols[k % 6], (x, 3.7, z + 0.02), rot=-20, s=0.75); k += 1
    # hero pedestal: THE sneaker with its price tag
    cyl("pedestal", 0.45, 1.0, (0.7, 1.6, 0.5), mat("ped", (0.95, 0.95, 0.95), rough=0.3))
    cyl("ped_top", 0.48, 0.04, (0.7, 1.6, 1.02), gold)
    hero = sneaker("hero_sneaker", ((1.0, 0.55, 0.08), (1, 1, 1), (0.05, 0.05, 0.05)), (0.7, 1.6, 1.04), rot=-30)
    tag = empty("tag", (0.7, 1.15, 1.16))
    slab("tag_card", (0.5, 0.02, 0.22), (0, 0, 0), mat("tagw", (0.98, 0.97, 0.95), rough=0.5), tag)
    text("$9,999", (0, -0.015, 0), 0.13, mat("tag_ink", (0.02, 0.02, 0.02), rough=0.5), extrude=0.002).parent = tag
    light("spot", "SPOT", (0.7, 1.6, 4.0), 700, color=(1.0, 0.92, 0.75), size=0.2, target=(0.7, 1.6, 1.0))
    light("key", "AREA", (-2.0, -3.0, 4.0), 900, color=(1.0, 0.95, 0.88), size=4, target=(0, 1, 1))
    light("fill", "AREA", (3.0, -2.0, 2.0), 300, color=(1.0, 0.9, 0.8), size=3, target=(0, 1, 1))
    return {"hero": hero, "tag": tag}


# ------------------------------------------------------------------ restaurant interior
def build_restaurant_in(sc):
    grade(sc, exposure=0.7); world_color((0.12, 0.06, 0.04), 0.5)
    floor = mat("rest_floor", (0.12, 0.05, 0.04), rough=0.3); wall = mat("rest_wall", (0.3, 0.06, 0.06), rough=0.7)
    gold = mat("trim_gold", (1.0, 0.55, 0.12), rough=0.25, metal=1.0)
    slab("floor", (20, 20, 0.1), (0, 2, -0.05), floor)
    slab("backwall", (20, 0.2, 6), (0, 4.5, 3), wall)
    for x in (-3, 0, 3): slab("panel", (0.06, 0.05, 4), (x, 4.38, 2.4), gold)
    text("CHEZ LUXE", (0, 4.36, 4.6), 0.5, gold, extrude=0.03)
    # chandelier
    for k in range(10):
        a = k / 10 * math.tau
        uvsphere("chand", 0.07, (0.5 + 0.6 * math.cos(a), 1.5 + 0.6 * math.sin(a), 3.6), (1, 1, 1.3), mat("chand_b", (1, 0.8, 0.5), emit=(1.0, 0.72, 0.4), emit_strength=20))
    light("chand_l", "POINT", (0.5, 1.5, 3.4), 500, color=(1.0, 0.72, 0.42), size=0.6)
    # BB's table: white cloth, candle, plates, glasses
    cloth = mat("cloth", (0.95, 0.94, 0.9), rough=0.7)
    cyl("table_top", 0.65, 0.75, (0.5, 1.2, 0.375), cloth)
    cyl("candle", 0.03, 0.2, (0.5, 1.3, 0.85), mat("wax", (0.95, 0.92, 0.85), rough=0.5))
    uvsphere("flame", 0.025, (0.5, 1.3, 0.98), (1, 1, 1.8), mat("flame", (1, 0.7, 0.3), emit=(1.0, 0.6, 0.2), emit_strength=30))
    light("candle_l", "POINT", (0.5, 1.3, 1.05), 25, color=(1.0, 0.6, 0.25), size=0.05)
    for x in (0.2, 0.8):
        cyl("plate", 0.15, 0.02, (x, 1.0, 0.76), mat("plate", (0.97, 0.97, 0.97), rough=0.3))
        cyl("glass", 0.035, 0.14, (x + 0.12, 1.25, 0.82), mat("glassw", (0.9, 0.95, 1.0), rough=0.05), open_top=True)
    # other diners: silhouettes at far tables
    for x in (-2.6, 3.0):
        cyl("far_table", 0.5, 0.75, (x, 3.2, 0.375), cloth)
        for dx in (-0.6, 0.6): rbox("diner", (0.4, 0.35, 1.2), (x + dx, 3.4, 0.6), mat("diner", (0.08, 0.05, 0.05), rough=0.6), bevel=0.15)
    # the menu (BB picks it up): a gold-trimmed card with prices
    menu = empty("menu", (0.5, 0.95, 0.78))
    slab("menu_card", (0.42, 0.01, 0.56), (0, 0, 0.28), mat("menu_paper", (0.97, 0.94, 0.86), rough=0.6), menu)
    slab("menu_trim", (0.44, 0.008, 0.58), (0, 0.006, 0.28), gold, menu)
    ink = mat("menu_ink", (0.08, 0.04, 0.02), rough=0.6)
    t = text("MENU", (0, -0.008, 0.49), 0.07, ink, extrude=0.001); t.parent = menu
    for k, line in enumerate(["Gold Soup $500", "Truffle Noodles $1,200", "Caviar Toast $2,000"]):
        t = text(line, (0, -0.008, 0.38 - k * 0.11), 0.042, ink, extrude=0.001); t.parent = menu
    menu.rotation_euler = (math.radians(-88), 0, 0)            # lying flat on the table
    light("key", "AREA", (-2.0, -3.0, 3.2), 500, color=(1.0, 0.85, 0.7), size=3, target=(0.3, 1, 1))
    light("fill", "AREA", (3.0, -2.5, 1.5), 160, color=(1.0, 0.8, 0.6), size=3, target=(0.3, 1, 1))
    return {"menu": menu}


# ------------------------------------------------------------------ wedge supercar + price stand
def supercar(loc=(0, 0, 0), color=(1.0, 0.45, 0.02)):
    """Low wedge supercar (original design): sharp nose, cab-forward canopy, side intakes, big rear wing, hexagon lights."""
    import bmesh
    root = empty("car", loc)
    paint = mat("car_paint", color, rough=0.12, metal=0.5, coat=1.0)
    glass = mat("car_glass", (0.01, 0.012, 0.02), rough=0.02, coat=1.0)
    blk = mat("car_black", (0.015, 0.015, 0.018), rough=0.35)
    tyre = mat("tyre", (0.02, 0.02, 0.02), rough=0.8); rim = mat("rim", (0.08, 0.08, 0.09), rough=0.2, metal=1)
    # body: lofted wedge from side-profile points, extruded across the width, then bevelled
    prof = [(2.1, 0.32), (1.4, 0.55), (0.5, 0.72), (-0.4, 0.95), (-1.3, 0.92), (-2.05, 0.78), (-2.1, 0.32), (-1.7, 0.18), (1.8, 0.18)]
    me = bpy.data.meshes.new("car_shell"); bm = bmesh.new()
    W = 0.95
    vs = [[bm.verts.new((x, y, z)) for (x, z) in prof] for y in (-W, W)]
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((vs[0][i], vs[0][j], vs[1][j], vs[1][i]))
    bm.to_mesh(me); bm.free()
    shell = bpy.data.objects.new("car_shell", me); link(shell, root); me.materials.append(paint)
    bv = shell.modifiers.new("b", "BEVEL"); bv.width = 0.16; bv.segments = 5; bv.limit_method = "ANGLE"
    sub = shell.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    for p in me.polygons: p.use_smooth = True
    # canopy: dark glass wedge on top
    uvsphere("car_canopy", 0.6, (-0.35, 0, 0.88), (1.6, 0.95, 0.42), glass, root, cut_below=0.0)
    # side intakes, splitter, wing
    for y in (-W - 0.01, W + 0.01): rbox("intake", (0.6, 0.03, 0.22), (-0.9, y, 0.55), blk, root, bevel=0.05)
    rbox("splitter", (0.4, 1.9, 0.04), (1.95, 0, 0.2), blk, root, bevel=0.015)
    rbox("wing", (0.35, 1.9, 0.05), (-1.95, 0, 1.12), blk, root, bevel=0.02)
    for y in (-0.6, 0.6): rbox("wing_post", (0.08, 0.05, 0.25), (-1.92, y, 0.98), blk, root, bevel=0.01)
    for x in (-1.3, 1.25):
        for y in (-0.92, 0.92):
            w = cyl("tyre", 0.33, 0.3, (x, y, 0.33), tyre, root); w.rotation_euler = (math.radians(90), 0, 0)
            r = cyl("rim", 0.22, 0.32, (x, y, 0.33), rim, root); r.rotation_euler = (math.radians(90), 0, 0)
    hl = mat("hl", (1, 1, 0.9), emit=(1, 0.95, 0.85), emit_strength=12)
    for y in (-0.6, 0.6): rbox("headlight", (0.08, 0.35, 0.05), (1.85, y, 0.42), hl, root, bevel=0.02, rot=(0, math.radians(-15), 0))
    rbox("taillight", (0.05, 1.6, 0.05), (-2.1, 0, 0.7), mat("tl", (1, 0.05, 0.05), emit=(1, 0.05, 0.03), emit_strength=8), root, bevel=0.02)
    return root


def build_showroom2(sc):
    grade(sc, exposure=0.5)
    slab("floor", (30, 30, 0.1), (0, 0, -0.05), mat("show_floor", (0.08, 0.08, 0.09), rough=0.08))
    slab("backwall", (30, 0.2, 8), (0, 6, 4), mat("sw", (0.05, 0.05, 0.06), rough=0.7))
    for k in range(7):
        slab(f"strip{k}", (0.12, 0.05, 6), (-6 + k * 2, 5.85, 3), mat("strip", (1, 1, 1), emit=(0.9, 0.95, 1.0), emit_strength=6))
    cyl("turntable", 2.4, 0.12, (1.0, 1.8, 0.06), mat("turn", (0.6, 0.6, 0.62), rough=0.2, metal=1))
    car = supercar((1.0, 1.8, 0.12)); car.rotation_euler = (0, 0, math.radians(-150))
    # price stand next to the car
    stand = empty("price_stand", (-0.6, 0.6, 0))
    cyl("stand_pole", 0.03, 1.1, (0, 0, 0.55), mat("chrome", (0.9, 0.9, 0.92), rough=0.1, metal=1), stand)
    slab("stand_card", (0.7, 0.03, 0.4), (0, 0, 1.25), mat("stand_card", (0.05, 0.05, 0.06), rough=0.4), stand)
    t = text("$450,000", (0, -0.02, 1.25), 0.14, mat("price_glow", (1, 0.8, 0.3), emit=(1, 0.75, 0.25), emit_strength=6), extrude=0.003); t.parent = stand
    stand.rotation_euler = (0, 0, math.radians(-15))
    text("SUPERCARS", (0, 5.7, 6.6), 0.8, mat("sc_txt", (1, 1, 1), emit=(1, 0.9, 0.7), emit_strength=4), extrude=0.03)
    light("key", "AREA", (-3.0, -3.0, 5.0), 1400, color=(0.95, 0.97, 1.0), size=5, target=(0.5, 1.5, 0.6))
    light("top", "AREA", (1.0, 1.8, 5.5), 1300, color=(1, 1, 1), size=4, target=(1.0, 1.8, 0))
    light("rim", "AREA", (4.0, 4.0, 2.5), 900, color=(0.5, 0.7, 1.0), size=3, target=(1.0, 1.8, 0.6))
    sky(top=(0.02, 0.02, 0.03), horizon=(0.05, 0.05, 0.07), strength=1.0)
    return {"car": car, "stand": stand}


# ------------------------------------------------------------------ Pip the street guitarist
class Guitarist:
    """Pip v2: silver round body, gold beanie, red scarf, arms with white gloves, acoustic guitar on a strap.
    key(f, loc, rot_z, bob, strum (0..1 hand position), lids, gaze, happy, play (False puts the guitar down a bit))."""
    def __init__(self, name="Pip"):
        silver = mat("pip_silver", (0.72, 0.74, 0.78), rough=0.28, metal=0.6)
        gold = mat("pip_gold", (1.0, 0.48, 0.04), rough=0.42, metal=0.25)
        red = mat("pip_scarf", (0.75, 0.05, 0.06), rough=0.7)
        white = mat("bb_white", (0.9, 0.9, 0.89), rough=0.5); black = mat("bb_black", (0.003, 0.003, 0.004), rough=0.5, coat=0.1)
        wood = mat("guitar_wood", (0.75, 0.42, 0.15), rough=0.35, coat=0.6); dark = mat("guitar_dark", (0.06, 0.03, 0.02), rough=0.4)
        self.root = empty(name)
        self.body = empty(name + "_body", (0, 0, 0.45), self.root)
        uvsphere(name + "_ball", 0.36, (0, 0, 0), (1, 0.92, 0.95), silver, self.body, seg=48, rings=32)
        uvsphere(name + "_beanie", 0.31, (0, 0.02, 0.2), (1.05, 1.0, 0.85), gold, self.body, cut_below=0.05)
        rbox(name + "_cuff", (0.6, 0.55, 0.08), (0, 0.0, 0.22), mat("beanie_band", (0.95, 0.85, 0.6), rough=0.6), self.body, bevel=0.035)
        uvsphere(name + "_pom", 0.08, (0, 0.02, 0.5), (1, 1, 1), white, self.body)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.07, major_segments=40, minor_segments=12, location=(0, 0, -0.2))
        sc = bpy.context.active_object; sc.name = name + "_scarf"; sc.scale = (1, 0.95, 0.6); sc.data.materials.append(red); sc.parent = self.body
        for p in sc.data.polygons: p.use_smooth = True
        rbox(name + "_scarf_tail", (0.1, 0.04, 0.26), (0.14, -0.3, -0.33), red, self.body, bevel=0.03, rot=(0, math.radians(12), 0))
        self.eyes = []
        for i, ex in enumerate((-0.12, 0.12)):
            self.eyes.append(uvsphere(f"{name}_eye{i}", 0.11, (ex, -0.3, 0.05), (1, 0.4, 1.1), eye_material(f"{name}_eye{i}"), self.body, seg=40, rings=24))
        self.mouth = tube(name + "_mouth", [(-0.05, -0.335, -0.1), (0, -0.345, -0.13), (0.05, -0.335, -0.1)], 0.014, black, self.body)
        self.smile = tube(name + "_smile", [(-0.08, -0.33, -0.09), (0, -0.345, -0.16), (0.08, -0.33, -0.09)], 0.016, black, self.body)
        for sx in (-1, 1):
            tube(f"{name}_leg{sx}", [(sx * 0.12, 0, 0.14), (sx * 0.13, 0, 0.07), (sx * 0.14, -0.02, 0.05)], 0.032, black, self.root)
            uvsphere(f"{name}_shoe{sx}", 0.08, (sx * 0.14, -0.05, 0.045), (1, 1.4, 0.6), black, self.root)
        # guitar: figure-eight body, sound hole, bridge, neck, headstock, strap
        self.gtr = empty(name + "_guitar", (0.0, -0.36, -0.1), self.body); self.gtr.rotation_euler = (0, math.radians(-28), 0)
        uvsphere("g_lower", 0.17, (-0.05, 0, 0), (1, 0.32, 1), wood, self.gtr)
        uvsphere("g_upper", 0.13, (0.12, 0, 0.02), (1, 0.32, 1), wood, self.gtr)
        uvsphere("g_hole", 0.05, (0.05, -0.05, 0.01), (1, 0.15, 1), dark, self.gtr)
        rbox("g_bridge", (0.03, 0.02, 0.1), (-0.1, -0.055, 0.0), dark, self.gtr, bevel=0.005)
        rbox("g_neck", (0.42, 0.03, 0.05), (0.42, -0.01, 0.02), dark, self.gtr, bevel=0.01)
        rbox("g_head", (0.1, 0.035, 0.08), (0.67, -0.01, 0.02), wood, self.gtr, bevel=0.015)
        for k in range(3):
            tube("g_string", [(-0.1, -0.06, -0.02 + k * 0.02), (0.63, -0.03, 0.0 + k * 0.013)], 0.003, mat("string", (0.85, 0.85, 0.8), metal=1, rough=0.2), self.gtr)
        tube(name + "_strap", [(-0.18, -0.3, -0.05), (-0.25, 0.0, 0.25), (0.15, 0.12, 0.3), (0.32, -0.25, 0.05)], 0.018, mat("strap", (0.15, 0.08, 0.05), rough=0.6), self.body)
        # arms + gloves (fret hand on the neck, strum hand over the hole)
        self.hand_l = empty(name + "_handL", (0.34, -0.45, 0.12), self.body)       # on the neck
        self.hand_r = empty(name + "_handR", (-0.02, -0.47, -0.12), self.body)     # strumming
        for h in (self.hand_l, self.hand_r):
            uvsphere("pip_glove", 0.065, (0, 0, 0), (1, 1, 1), white, h)
        self.arm_l = tube(name + "_armL", [(0.3, -0.12, 0.0), (0.38, -0.3, 0.05), (0.34, -0.45, 0.12)], 0.025, black, self.body)
        self.arm_r = tube(name + "_armR", [(-0.3, -0.12, 0.0), (-0.2, -0.38, -0.1), (-0.02, -0.47, -0.12)], 0.025, black, self.body)
        self.state = dict(loc=(0, 0, 0), rot_z=0, bob=0.0, strum=0.0, lids=0.25, gaze=(0, 0), happy=False)
        self.apply()

    def apply(self, **kw):
        from model import set_tube
        s = self.state; s.update(kw)
        self.root.location = s["loc"]; self.root.rotation_euler = (0, 0, math.radians(s["rot_z"]))
        self.body.location = (0, 0, 0.45 + s["bob"])
        hr = Vector((-0.02, -0.47, -0.12 + s["strum"] * 0.09))
        self.hand_r.location = hr
        set_tube(self.arm_r, [Vector((-0.3, -0.12, 0.0)), Vector((-0.2, -0.38, -0.1 + s["strum"] * 0.04)), hr])
        for e in self.eyes:
            n = e.data.materials[0].node_tree.nodes; R = 0.11
            lz = R * 1.02 - 2.05 * R * (1.0 if s["happy"] else s["lids"])
            n["lid"].outputs[0].default_value = lz
            n["gx"].outputs[0].default_value = s["gaze"][0]; n["gz"].outputs[0].default_value = min(lz - 0.02, 0.0) + s["gaze"][1]
            n["pr2"].outputs[0].default_value = 0.0 if s["happy"] else 0.06 ** 2
        self.mouth.scale = (0, 0, 0) if s["happy"] else (1, 1, 1)
        self.smile.scale = (1, 1, 1) if s["happy"] else (0, 0, 0)

    def key(self, f, **kw):
        from model import key_tube
        self.apply(**kw)
        self.root.keyframe_insert("location", frame=f); self.root.keyframe_insert("rotation_euler", frame=f)
        self.body.keyframe_insert("location", frame=f); self.hand_r.keyframe_insert("location", frame=f)
        key_tube(self.arm_r, f)
        for e in self.eyes:
            for n in ("lid", "gx", "gz", "pr2"): e.data.materials[0].node_tree.nodes[n].outputs[0].keyframe_insert("default_value", frame=f)
        prefs = bpy.context.preferences.edit; prev = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "CONSTANT"
        self.mouth.keyframe_insert("scale", frame=f); self.smile.keyframe_insert("scale", frame=f)
        prefs.keyframe_new_interpolation_type = prev


def guitar_case(loc=(0, 0, 0), rot=0):
    """Open guitar case on the ground (coins go in here). Returns (root, drop point in world space)."""
    root = empty("case", loc); root.rotation_euler = (0, 0, math.radians(rot))
    shell = mat("case_shell", (0.05, 0.05, 0.06), rough=0.4); velvet = mat("velvet_in", (0.5, 0.02, 0.08), rough=0.9)
    rbox("case_base", (0.9, 0.38, 0.1), (0, 0, 0.05), shell, root, bevel=0.04)
    rbox("case_velvet", (0.82, 0.3, 0.02), (0, 0, 0.095), velvet, root, bevel=0.01)
    lid = empty("case_lid", (0, 0.19, 0.1), root); lid.rotation_euler = (math.radians(-100), 0, 0)
    rbox("case_lid_shell", (0.9, 0.38, 0.06), (0, 0.19, 0), shell, lid, bevel=0.03)
    rbox("case_lid_velvet", (0.82, 0.3, 0.015), (0, 0.19, -0.035), velvet, lid, bevel=0.01)
    for x in (-0.25, 0.25): rbox("case_latch", (0.05, 0.02, 0.03), (x, -0.2, 0.08), mat("chrome", (0.9, 0.9, 0.92), rough=0.1, metal=1), root, bevel=0.005)
    return root, Vector(loc) + Vector((0, 0, 0.12))


# ------------------------------------------------------------------ crowd characters with faces
def crowd2(n=14, seed=4, center=(0, 0.2), r=(2.2, 3.4), arc=(25, 155)):
    """Toy-style townsfolk: bean bodies in bright colours, round heads with big eyes and smiles, hair or hats."""
    rnd = random.Random(seed)
    bodies = [(0.85, 0.2, 0.2), (0.15, 0.4, 0.85), (0.95, 0.65, 0.1), (0.2, 0.65, 0.4), (0.6, 0.3, 0.75), (0.95, 0.95, 0.95), (0.1, 0.65, 0.75)]
    skins = [(0.95, 0.72, 0.55), (0.6, 0.38, 0.22), (0.35, 0.2, 0.1), (0.85, 0.6, 0.42)]
    hairs = [(0.05, 0.03, 0.02), (0.45, 0.22, 0.07), (0.9, 0.75, 0.35), (0.6, 0.1, 0.1)]
    white = mat("bb_white", (0.9, 0.9, 0.89), rough=0.5); black = mat("bb_black", (0.003, 0.003, 0.004), rough=0.5, coat=0.1)
    out = []
    for i in range(n):
        a = math.radians(rnd.uniform(*arc)); d = rnd.uniform(*r)
        p = empty(f"fan{i}", (center[0] + d * math.cos(a) * 1.4, center[1] + d * math.sin(a), 0))
        h = rnd.uniform(1.5, 2.1)
        rbox("fan_body", (0.52, 0.38, h * 0.55), (0, 0, h * 0.4), mat(f"fan{i}", rnd.choice(bodies), rough=0.6), p, bevel=0.17)
        head = empty("fan_head", (0, 0, h * 0.82), p)
        uvsphere("fan_skull", 0.24, (0, 0, 0), (1, 0.95, 1.0), mat(f"skin{i % 4}", skins[i % 4], rough=0.5), head)
        for sx in (-1, 1):
            uvsphere("fan_eye", 0.06, (sx * 0.085, -0.2, 0.03), (1, 0.5, 1.2), white, head)
            uvsphere("fan_pupil", 0.032, (sx * 0.085, -0.235, 0.02), (1, 0.5, 1), black, head)
        tube("fan_smile", [(-0.07, -0.225, -0.07), (0, -0.24, -0.11), (0.07, -0.225, -0.07)], 0.012, black, head)
        style = rnd.randint(0, 3)
        hc = mat(f"hair{i % 4}", hairs[i % 4], rough=0.7)
        if style == 0: uvsphere("fan_hair", 0.25, (0, 0.03, 0.06), (1.02, 1.0, 0.9), hc, head, cut_below=0.0)
        elif style == 1:
            cap = mat(f"cap{i}", rnd.choice(bodies), rough=0.5)
            uvsphere("fan_cap", 0.25, (0, 0.02, 0.07), (1.02, 1.0, 0.8), cap, head, cut_below=0.0)
            rbox("fan_peak", (0.24, 0.18, 0.03), (0, -0.25, 0.1), cap, head, bevel=0.012)
        elif style == 2:
            for k in range(5): uvsphere("fan_curl", 0.09, (math.cos(k * 1.3) * 0.16, 0.05 + math.sin(k * 1.3) * 0.08, 0.2), (1, 1, 1), hc, head)
        else:
            cyl("fan_hat", 0.2, 0.2, (0, 0, 0.28), mat(f"hat{i}", rnd.choice(bodies), rough=0.5), head)
            cyl("fan_brim", 0.3, 0.03, (0, 0, 0.18), mat(f"hat{i}", rnd.choice(bodies), rough=0.5), head)
        for sx in (-1, 1):
            tube("fan_leg", [(sx * 0.12, 0, 0.0), (sx * 0.12, 0, h * 0.18)], 0.06, mat("jeans", (0.06, 0.08, 0.15), rough=0.7), p)
            uvsphere("fan_shoe", 0.08, (sx * 0.12, -0.04, 0.04), (1, 1.4, 0.6), black, p)
        hand = empty("fan_hand", (0.32, -0.12, h * 0.42), p)
        uvsphere("fan_glove", 0.07, (0, 0, 0), (1, 1, 1), white, hand)
        p["head"] = head.name; p["hand"] = hand.name
        out.append(p)
    return out


# ------------------------------------------------------------------ noodles that can be eaten
def noodle_bowl(name, loc):
    """Red bowl, broth, toppings, and a noodle bundle on chopsticks that can be lifted. Returns dict."""
    root = empty(name, loc)
    cyl(name + "_bowl", 0.17, 0.12, (0, 0, 0.06), mat("bowl_red", (0.7, 0.06, 0.05), rough=0.3), root, r2=0.2, open_top=True)
    broth = cyl(name + "_broth", 0.18, 0.01, (0, 0, 0.1), mat("broth", (0.85, 0.45, 0.12), rough=0.15), root)
    nm = mat("noodle", (0.98, 0.86, 0.52), rough=0.4)
    rnd = random.Random(hash(name) % 100)
    pile = empty(name + "_pile", (0, 0, 0.0), root)
    for k in range(16):
        a = rnd.uniform(0, math.tau); r1 = rnd.uniform(0.03, 0.14)
        tube("noodle", [(r1 * math.cos(a), r1 * math.sin(a), 0.105), (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0.12),
                        (-r1 * math.cos(a + 0.6), -r1 * math.sin(a + 0.6), 0.105)], 0.007, nm, pile)
    uvsphere(name + "_egg", 0.045, (0.08, -0.06, 0.12), (1, 1, 0.6), mat("egg_white", (0.97, 0.95, 0.9), rough=0.4), root)
    uvsphere(name + "_yolk", 0.024, (0.08, -0.068, 0.135), (1, 1, 0.6), mat("yolk", (1.0, 0.55, 0.05), rough=0.3), root)
    for k in range(4): cyl("scallion", 0.012, 0.01, (-0.07 + k * 0.03, 0.07, 0.115), mat("scallion", (0.3, 0.7, 0.2), rough=0.5), root)
    # steam wisps (faint emissive, animated up and fading)
    steam = []
    sm = bpy.data.materials.get("steam")
    if not sm:
        sm = bpy.data.materials.new("steam"); sm.use_nodes = True; N = sm.node_tree.nodes
        e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (1, 0.95, 0.9, 1); e.inputs["Strength"].default_value = 0.6
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.25
        sm.node_tree.links.new(tr.outputs[0], mx.inputs[1]); sm.node_tree.links.new(e.outputs[0], mx.inputs[2])
        sm.node_tree.links.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    for k in range(3):
        s = tube(f"{name}_steam{k}", [(0.03 * k - 0.03, 0, 0.15), (0.05 * k - 0.02, 0.02, 0.3), (0.03 * k - 0.04, -0.01, 0.45)], 0.018, sm, root)
        steam.append(s)
    return {"root": root, "broth": broth, "pile": pile, "steam": steam}


def chopsticks(parent, name="chop"):
    """Two chopsticks in a hand empty, with a noodle strand hanging between them and the bowl (strand set by the shot)."""
    root = empty(name, (0, -0.08, 0.0), parent)
    wood = mat("chop_wood", (0.6, 0.35, 0.15), rough=0.5)
    for dx in (-0.012, 0.012):
        o = cyl(name + "_stick", 0.008, 0.36, (dx, -0.12, -0.08), wood, root); o.rotation_euler = (math.radians(65), 0, 0)
    return root
