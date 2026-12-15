"""The Jar: sets and props. Reuses the Lucky Coin pipeline (BB Boy rig, Pip, street, look) from ../../lucky-coin/bb3d.
New: noodle cart with lanterns and steam, billboard tower with the Sky Lounge, BB Boy's room, the coin jar,
bow tie, glass elevator, the Sky Lounge interior with guests, a city far below."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lucky-coin", "bb3d"))
import bpy
from mathutils import Vector
from model import mat, link, empty, uvsphere, rbox, tube, set_tube, key_tube
from sets import light, street, windows_mat, coin
from look import sky, neon_signs, skyline, night_grade
from pip import cyl
from scenes import slab, text
import sets2 as S2

SW = 0.16                      # sidewalk top
CART = Vector((0.0, 3.9, SW))  # noodle cart position (on the sidewalk, in front of the shop fronts)
FONT = "DejaVuSans-Bold.ttf"


def emissive(name, col, strength):
    return mat(name, col, emit=col, emit_strength=strength, rough=0.6)


def glass_mat(name="glass", tint=(0.9, 0.95, 1.0), rough=0.03):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.45
    return m


# ------------------------------------------------------------------ the billboard tower and the Sky Lounge band
def tower(lounge_lit=True):
    """A tall tower behind the street with the giant 'THE LUXE LIFE' billboard and a glowing top floor (Floor 88)."""
    t = rbox("tower", (9, 8, 64), (5.5, 24, 32), windows_mat("tower_win", (0.03, 0.035, 0.05), (0.55, 0.7, 1.0), 41), bevel=0.0)
    for md in list(t.modifiers): t.modifiers.remove(md)
    gold = emissive("bill_gold", (1.0, 0.62, 0.15), 3.5)
    board = slab("billboard", (8.0, 0.3, 4.2), (5.5, 19.8, 24.0), mat("bill_back", (0.02, 0.015, 0.01), rough=0.4))
    slab("bill_frame_t", (8.2, 0.35, 0.18), (5.5, 19.7, 26.1), gold); slab("bill_frame_b", (8.2, 0.35, 0.18), (5.5, 19.7, 21.9), gold)
    text("THE LUXE LIFE", (5.5, 19.6, 24.7), 1.15, emissive("bill_txt", (1.0, 0.8, 0.4), 6.0), extrude=0.05)
    text("SKY LOUNGE  ·  FLOOR 88", (5.5, 19.6, 23.0), 0.55, emissive("bill_sub", (0.75, 0.88, 1.0), 4.0), extrude=0.03)
    for k in range(5):        # sparkle dots around the board
        uvsphere(f"bill_dot{k}", 0.12, (2.0 + k * 1.75, 19.6, 26.5), (1, 1, 1), emissive("bill_dot", (1.0, 0.85, 0.5), 15))
    band = slab("lounge_band", (9.1, 8.1, 2.2), (5.5, 24, 61.5), emissive("lounge_glow", (0.55, 0.75, 1.0), 6.0 if lounge_lit else 0.3))
    light("bill_light", "AREA", (5.5, 17.5, 24.0), 900, color=(1.0, 0.7, 0.35), size=7, target=(5.5, 12, 10))
    return band


# ------------------------------------------------------------------ the noodle cart
def noodle_cart(loc=CART, snow=False):
    """Wooden cart: counter, wheels, striped awning, three paper lanterns (practicals), a steaming pot,
    a NOODLES sign, a tip box and two stools in front (one says BB). Returns dict of useful objects."""
    root = empty("cart", tuple(loc))
    wood = mat("cart_wood", (0.42, 0.16, 0.06), rough=0.55); dark = mat("cart_dark", (0.12, 0.05, 0.02), rough=0.6)
    cream = mat("awning_cream", (0.95, 0.88, 0.7), rough=0.8); red = mat("awning_red", (0.75, 0.08, 0.06), rough=0.8)
    rbox("cart_body", (2.0, 0.8, 0.9), (0, 0.15, 0.55), wood, root, bevel=0.03)
    rbox("cart_top", (2.15, 0.95, 0.07), (0, 0.12, 1.03), dark, root, bevel=0.02)
    for sx in (-1, 1):
        w = cyl("wheel", 0.32, 0.08, (sx * 0.85, 0.6, 0.32), dark, root); w.rotation_euler = (0, math.radians(90), 0)
        cyl("hub", 0.08, 0.1, (sx * 0.85, 0.6, 0.32), mat("brass", (1.0, 0.65, 0.25), rough=0.3, metal=1), root).rotation_euler = (0, math.radians(90), 0)
    for sx in (-1, 1):
        for sy in (-0.3, 0.55): rbox("post", (0.06, 0.06, 1.45), (sx * 1.0, sy, 1.75), dark, root, bevel=0.01)
    for k in range(8):                                             # striped awning, slightly sloped
        x = -1.08 + (k + 0.5) * 2.16 / 8
        rbox(f"awn{k}", (2.16 / 8, 1.2, 0.05), (x, 0.12, 2.5), red if k % 2 == 0 else cream, root, bevel=0.0, rot=(math.radians(-8), 0, 0))
    for k in range(8):                                             # scalloped valance
        x = -1.08 + (k + 0.5) * 2.16 / 8
        uvsphere(f"val{k}", 0.135, (x, -0.47, 2.38), (1, 0.25, 0.6), red if k % 2 == 0 else cream, root, cut_below=None)
    if snow:
        rbox("snow_cap", (2.25, 1.3, 0.09), (0, 0.12, 2.58), mat("snow", (0.95, 0.97, 1.0), rough=0.7), root, bevel=0.04, rot=(math.radians(-8), 0, 0))
        rbox("snow_top", (2.1, 0.9, 0.05), (0, 0.12, 1.08), mat("snow", (0.95, 0.97, 1.0), rough=0.7), root, bevel=0.02)
    # lanterns: the practical lights of the whole street scene
    lant = emissive("lantern", (1.0, 0.42, 0.12), 9.0)
    for k, x in enumerate((-0.75, 0.0, 0.75)):
        tube(f"lant_str{k}", [(x, -0.45, 2.36), (x, -0.45, 2.2)], 0.006, dark, root)
        uvsphere(f"lantern{k}", 0.15, (x, -0.45, 2.05), (1, 1, 1.15), lant, root)
        for z in (0.17, -0.17): cyl("lant_cap", 0.07, 0.03, (x, -0.45, 2.05 + z), dark, root)
        light(f"lant_l{k}", "POINT", (loc[0] + x, loc[1] - 0.6, loc[2] + 2.0), 35, color=(1.0, 0.55, 0.25), size=0.15)
    # NOODLES sign on the front
    slab("sign_board", (1.2, 0.04, 0.34), (0, -0.27, 0.62), mat("sign_cream", (0.96, 0.9, 0.75), rough=0.6), root)
    t = text("NOODLES", (loc[0], loc[1] - 0.3, loc[2] + 0.6), 0.2, mat("sign_red", (0.7, 0.04, 0.03), rough=0.5), extrude=0.01)
    # pot with steam, bowls stack, ladle
    cyl("pot", 0.24, 0.35, (-0.5, 0.2, 1.24), mat("pot_steel", (0.75, 0.76, 0.78), rough=0.25, metal=1), root, open_top=True)
    cyl("pot_broth", 0.23, 0.01, (-0.5, 0.2, 1.38), mat("broth", (0.85, 0.45, 0.12), rough=0.15), root)
    for k in range(4): cyl("bowlstack", 0.15, 0.05, (0.62, 0.25, 1.1 + k * 0.05), mat("bowl_red", (0.7, 0.06, 0.05), rough=0.3), root, r2=0.18)
    steam = []
    sm = steam_mat()
    for k in range(4):
        s = tube(f"potsteam{k}", [(-0.55 + 0.04 * k, 0.2, 1.42), (-0.5 + 0.05 * k, 0.22, 1.7), (-0.55 + 0.03 * k, 0.18, 2.0)], 0.035, sm, root)
        steam.append(s)
    # tip box on the counter
    rbox("tip_crate", (0.4, 0.35, 0.42), (0.02, -0.95, 0.21), mat("crate", (0.45, 0.25, 0.1), rough=0.7), root, bevel=0.02)
    tip = empty("tipbox", (0.02, -0.95, 0.42), root)
    rbox("tip_box", (0.3, 0.22, 0.16), (0, 0, 0.08), mat("tip_wood", (0.6, 0.35, 0.12), rough=0.5), tip, bevel=0.015)
    slab("tip_slot", (0.16, 0.03, 0.01), (0, 0, 0.165), dark, tip)
    # two stools in front: BB's (left, with "BB" painted on) and Pip's (right): BB is always screen-left (180-degree rule)
    stools = {}
    for name, x in (("stool_bb", -0.55), ("stool_pip", 0.6)):
        st = empty(name, (loc[0] + x, loc[1] - 0.95, loc[2]))
        cyl(name + "_seat", 0.24, 0.07, (0, 0, 0.62), mat("stool_seat", (0.75, 0.08, 0.06), rough=0.5), st)
        for k in range(3):
            a = k * math.tau / 3
            tube(name + "_leg", [(0.17 * math.cos(a), 0.17 * math.sin(a), 0.0), (0.12 * math.cos(a), 0.12 * math.sin(a), 0.6)], 0.022, dark, st)
        if name == "stool_bb":
            tb = text("BB", (st.location.x, st.location.y - 0.245, st.location.z + 0.625), 0.06, mat("sign_cream", (0.96, 0.9, 0.75)), extrude=0.003)
            tb.parent = st; tb.location = (0, -0.245, 0.625)
        stools[name] = st
    return {"root": root, "steam": steam, "tip": tip, "stools": stools}


def steam_mat():
    sm = bpy.data.materials.get("steam")
    if sm: return sm
    sm = bpy.data.materials.new("steam"); sm.use_nodes = True; N = sm.node_tree.nodes
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (1, 0.92, 0.85, 1); e.inputs["Strength"].default_value = 0.8
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.22
    sm.node_tree.links.new(tr.outputs[0], mx.inputs[1]); sm.node_tree.links.new(e.outputs[0], mx.inputs[2])
    sm.node_tree.links.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return sm


def animate_steam(steam, n, rise=0.35, period=40):
    for k, st in enumerate(steam):
        for f in range(1, n + 1, 8):
            ph = (f / period + k / len(steam)) % 1
            st.location = (0, 0, ph * rise); st.scale = (1 - ph * 0.4, 1 - ph * 0.4, 1)
            st.keyframe_insert("location", frame=f); st.keyframe_insert("scale", frame=f)


def bowl(name, loc):
    """A served bowl of noodles (re-uses the Lucky Coin bowl)."""
    return S2.noodle_bowl(name, loc)


# ------------------------------------------------------------------ the street with the cart, in one of three moods
def build_cart_street(sc, mood="rain", lounge_lit=True):
    """mood: 'rain' (night, neon, wet), 'summer' (warm dusk), 'snow' (cold night, snow on the ground)."""
    if mood == "summer":
        from scenes import sunset_sky
        sunset_sky(0.9); sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = 0.55
        light("sun", "SUN", (0, 0, 10), 2.6, color=(1.0, 0.6, 0.32), angle=0.05)
        bpy.data.objects["sun"].rotation_euler = (math.radians(70), 0, math.radians(-40))
    elif mood == "snow":
        sky(top=(0.05, 0.07, 0.16), horizon=(0.35, 0.4, 0.55), strength=1.4); night_grade(sc); sc.view_settings.exposure = 0.35
    else:
        sky(); night_grade(sc)
    street(); neon_signs(); skyline()
    if mood == "snow":
        g = bpy.data.objects["ground"]; g.data.materials[0] = mat("snow_ground", (0.45, 0.5, 0.6), rough=0.6)
        bpy.data.objects["sidewalk"].data.materials[0] = mat("snow_walk", (0.6, 0.64, 0.72), rough=0.7)
    for o in bpy.data.objects:                 # keep the buildings behind the cart low, so the tower and billboard read
        if o.name.startswith("bld") and -4.0 < o.location.x < 11.0:
            h = o.dimensions.z
            if h > 7.0: o.scale.z = 7.0 / h; o.location.z = 3.5
    band = tower(lounge_lit)
    d = noodle_cart(CART, snow=(mood == "snow"))
    light("key", "AREA", (-2.5, -4.0, 3.5), 450 if mood != "summer" else 250, color=(0.85, 0.9, 1.0), size=3, target=(0, 3, 1.0))
    light("fill", "AREA", (3.0, -3.0, 1.5), 150, color=(1.0, 0.8, 0.6), size=3, target=(0, 3, 1.0))
    light("cart_glow", "AREA", (0, CART.y - 1.8, 2.3), 260, color=(1.0, 0.6, 0.3), size=2.0, target=(0, CART.y - 0.6, 0.8))
    d["band"] = band
    return d


# ------------------------------------------------------------------ the coin jar
JAR_R, JAR_H = 0.12, 0.3


def coin_jar(name="jar", loc=(0, 0, 0), fill=0, parent=None, max_coins=46, seed=3):
    """Glass jar with a gold lid and a paper label 'SKY LOUNGE'. Coins inside, stacked from the bottom.
    fill = number of coins visible now; returns dict(root, coins) so shots can key how many show."""
    root = empty(name, loc, parent)
    gl = glass_mat("jar_glass", (0.92, 0.97, 1.0))
    cyl(name + "_glass", JAR_R, JAR_H, (0, 0, JAR_H / 2), gl, root, open_top=True)
    cyl(name + "_lid", JAR_R * 1.05, 0.04, (0, 0, JAR_H + 0.02), mat("jar_lid", (0.9, 0.6, 0.2), rough=0.3, metal=1), root)
    slab(name + "_label", (0.13, 0.005, 0.06), (0, -JAR_R - 0.004, JAR_H * 0.8), mat("label_paper", (0.95, 0.9, 0.72), rough=0.8), root)
    lt = text("SKY\nLOUNGE", (0, 0, 0), 0.022, mat("label_ink", (0.15, 0.08, 0.35), rough=0.6), extrude=0.0)
    lt.parent = root; lt.location = (0, -JAR_R - 0.008, JAR_H * 0.8)
    gm = mat("coin_gold_simple", (1.0, 0.48, 0.06), rough=0.35, metal=0.9)
    rnd = random.Random(seed); coins = []
    for k in range(max_coins):
        layer = k // 6; a = (k % 6) * math.tau / 6 + layer * 0.5 + rnd.uniform(-0.2, 0.2); r = rnd.uniform(0.02, JAR_R - 0.04)
        c = cyl(f"{name}_c{k}", 0.035, 0.008, (r * math.cos(a), r * math.sin(a), 0.012 + layer * 0.034 + rnd.uniform(0, 0.01)), gm, root)
        c.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0)
        c.scale = (1, 1, 1) if k < fill else (0, 0, 0)
        coins.append(c)
    return {"root": root, "coins": coins}


def key_fill(jar, pts):
    """pts: [(frame, n_visible)] -> coins pop in (constant keys)."""
    prefs = bpy.context.preferences.edit; prev = prefs.keyframe_new_interpolation_type; prefs.keyframe_new_interpolation_type = "CONSTANT"
    for f, n in pts:
        for k, c in enumerate(jar["coins"]):
            c.scale = (1, 1, 1) if k < n else (0, 0, 0); c.keyframe_insert("scale", frame=f)
    prefs.keyframe_new_interpolation_type = prev


# ------------------------------------------------------------------ BB Boy's bow tie and pocket square
def bow_tie(bb):
    """Dress BB Boy for the Sky Lounge: red bow tie under the mouth, white pocket square. Parented to the torso."""
    red = mat("bow_red", (0.7, 0.02, 0.04), rough=0.35, coat=0.4); front = -0.39
    root = empty("BB_bow", (-0.03, front, 0.035), bb.torso)
    for sx in (-1, 1):
        uvsphere("BB_bow_wing", 0.07, (sx * 0.075, 0, 0), (1.15, 0.35, 0.7), red, root)
    uvsphere("BB_bow_knot", 0.035, (0, -0.012, 0), (1, 0.6, 1), red, root)
    sq = empty("BB_pocket", (0.3, front + 0.02, 0.3), bb.torso)
    for k in range(3):
        rbox("BB_pocket_pt", (0.05, 0.015, 0.08), (-0.03 + k * 0.03, 0, 0.02 + (k % 2) * 0.015), mat("bb_white", (0.9, 0.9, 0.89)), sq, bevel=0.01, rot=(0, math.radians(-20 + k * 20), 0))
    return root


# ------------------------------------------------------------------ BB Boy's tiny room at night
def build_room(sc):
    """Small dark room: desk under the window, warm desk lamp (practical key), and the billboard glowing outside."""
    sky(top=(0.04, 0.05, 0.12), horizon=(0.3, 0.2, 0.3), strength=1.0); night_grade(sc); sc.view_settings.exposure = 0.6
    wall = mat("room_wall", (0.28, 0.24, 0.3), rough=0.85)
    slab("room_floor", (8, 8, 0.1), (0, 1, -0.05), mat("room_floor", (0.25, 0.15, 0.09), rough=0.6))
    slab("room_back_l", (2.4, 0.15, 3.5), (-2.0, 1.6, 1.75), wall); slab("room_back_r", (2.4, 0.15, 3.5), (2.0, 1.6, 1.75), wall)
    slab("room_back_b", (1.6, 0.15, 0.9), (0, 1.6, 0.45), wall); slab("room_back_t", (1.6, 0.15, 1.0), (0, 1.6, 3.0), wall)
    for z in (0.9, 2.5): slab("rwin_frame", (1.7, 0.2, 0.07), (0, 1.55, z), mat("frame_d", (0.1, 0.08, 0.07), rough=0.5))
    slab("rwin_mid", (0.06, 0.2, 1.6), (0, 1.55, 1.7), mat("frame_d", (0.1, 0.08, 0.07), rough=0.5))
    # outside: the billboard glowing in the distance (painted backdrop card)
    card = slab("outside", (8, 0.1, 5), (0, 6.0, 2.0), mat("night_out", (0.03, 0.03, 0.06), emit=(0.04, 0.05, 0.12), emit_strength=1.0))
    slab("out_board", (2.6, 0.1, 1.2), (0.4, 5.9, 2.3), emissive("bill_gold_far", (1.0, 0.6, 0.15), 3.0))
    text("THE LUXE LIFE", (0.4, 5.8, 2.4), 0.32, emissive("bill_txt_far", (1.0, 0.85, 0.5), 5.0), extrude=0.0)
    for k in range(18):
        rnd = random.Random(k)
        slab(f"outwin{k}", (0.12, 0.05, 0.18), (rnd.uniform(-3.5, 3.5), 5.95, rnd.uniform(0.3, 3.8)), emissive("outwin", (1.0, 0.75, 0.45), 2.5))
    # desk + lamp
    wood = mat("desk_wood", (0.35, 0.2, 0.1), rough=0.5)
    rbox("desk", (1.5, 0.7, 0.05), (0, 1.1, 0.78), wood, bevel=0.015)
    for x in (-0.7, 0.7): rbox("desk_leg", (0.05, 0.6, 0.78), (x, 1.1, 0.39), wood, bevel=0.01)
    lampm = mat("lamp_metal", (0.85, 0.55, 0.15), rough=0.35, metal=0.8)
    cyl("lamp_base", 0.1, 0.03, (-0.5, 1.2, 0.82), lampm)
    tube("lamp_arm", [(-0.5, 1.2, 0.83), (-0.45, 1.15, 1.15), (-0.3, 1.0, 1.3)], 0.012, lampm)
    cyl("lamp_shade", 0.09, 0.12, (-0.27, 0.98, 1.27), lampm, r2=0.05, open_top=True).rotation_euler = (math.radians(20), math.radians(-30), 0)
    uvsphere("lamp_bulb", 0.04, (-0.26, 0.97, 1.23), (1, 1, 1), emissive("bulb_warm", (1.0, 0.75, 0.4), 30))
    light("desk_lamp", "SPOT", (-0.26, 0.97, 1.22), 140, color=(1.0, 0.7, 0.38), size=0.05, target=(0.0, 0.95, 0.8))
    bpy.data.lights["desk_lamp"].spot_size = math.radians(95); bpy.data.lights["desk_lamp"].spot_blend = 0.6
    light("room_fill", "AREA", (1.5, -2.5, 2.0), 120, color=(0.5, 0.6, 1.0), size=2.5, target=(0, 1, 1))
    light("bill_spill", "AREA", (0.3, 2.5, 2.2), 70, color=(1.0, 0.65, 0.3), size=1.5, target=(0, 0.5, 1.2))
    # a poster of the tower on the wall (the dream), a small bed
    slab("poster", (0.45, 0.02, 0.62), (-1.6, 1.52, 1.9), mat("poster_blue", (0.1, 0.14, 0.35), rough=0.7))
    text("88", (-1.6, 1.5, 1.95), 0.22, emissive("poster_txt", (1.0, 0.75, 0.3), 2.0), extrude=0.0)
    rbox("bed", (1.0, 1.9, 0.45), (2.2, 0.4, 0.225), mat("bed_blanket", (0.2, 0.3, 0.55), rough=0.9), bevel=0.08)
    return {}


# ------------------------------------------------------------------ city far below (for the elevator and the lounge window)
def city_below(z=-90, seed=21, span=140, rows=8):
    """A grid of lit towers far below, with glowing streets: what you see from Floor 88."""
    rnd = random.Random(seed); root = empty("city", (0, 0, 0))
    for i in range(-span // 2, span // 2, 7):
        for j in range(rows):
            h = rnd.uniform(15, 70); y = 25 + j * 14 + rnd.uniform(-2, 2)
            lit = rnd.choice([(1.0, 0.7, 0.4), (0.7, 0.85, 1.0), (1.0, 0.8, 0.55)])
            o = rbox(f"cb{i}_{j}", (rnd.uniform(4, 6), rnd.uniform(4, 6), h), (i + rnd.uniform(-1, 1), y, z + h / 2),
                     windows_mat(f"cbw{(i + j) % 9}", (0.03, 0.035, 0.06), lit, (i * 7 + j) % 50), root, bevel=0.0)
            for md in list(o.modifiers): o.modifiers.remove(md)
    sm = emissive("street_glow", (1.0, 0.55, 0.2), 3.0)
    for j in range(rows + 1):
        slab(f"cstreet{j}", (span, 1.2, 0.1), (0, 18 + j * 14, z + 0.1), sm, root)
    slab("cground", (span * 1.5, 200, 0.1), (0, 90, z), mat("cground", (0.01, 0.01, 0.02), rough=0.9), root)
    return root


# ------------------------------------------------------------------ the glass elevator (3 m cab, glass front)
def build_elevator(sc):
    sky(top=(0.03, 0.05, 0.14), horizon=(0.25, 0.35, 0.6), strength=1.3); night_grade(sc); sc.view_settings.exposure = 0.7
    city = city_below(z=-12)
    metal = mat("elev_metal", (0.75, 0.77, 0.8), rough=0.2, metal=1)
    slab("elev_floor", (3.4, 3.4, 0.08), (0, 0.3, -0.04), mat("elev_floor", (0.1, 0.1, 0.12), rough=0.3))
    slab("elev_ceiling", (3.4, 3.4, 0.08), (0, 0.3, 3.1), metal)
    slab("elev_back", (3.4, 0.06, 3.1), (0, -1.33, 1.55), mat("elev_back", (0.15, 0.16, 0.2), rough=0.3, metal=0.6))
    for x in (-1.7, 1.7):
        for y in (-1.3, 1.95): rbox("elev_post", (0.06, 0.06, 3.1), (x, y, 1.55), metal, bevel=0.01)
    for z in (0.05, 1.0): slab("elev_rail", (3.4, 0.04, 0.04), (0, 1.95, z), metal)
    slab("elev_glass", (3.4, 0.02, 3.1), (0, 1.97, 1.55), clear_glass())
    slab("elev_panel", (0.25, 0.03, 0.4), (1.3, -1.285, 1.4), mat("elev_panel", (0.03, 0.03, 0.04), rough=0.3))
    disp = {}
    for n in ("10", "40", "88"):
        t = text(n, (1.3, -1.265, 1.48), 0.13, emissive("elev_num", (1.0, 0.65, 0.2), 8.0), extrude=0.0, rot=(90, 0, 180))
        t.scale = (0, 0, 0); disp[n] = t
    light("elev_down", "AREA", (0, 0.3, 3.0), 260, color=(0.75, 0.85, 1.0), size=2.5, target=(0, 0.3, 0))
    light("city_glow", "AREA", (0, 3.5, 0.5), 260, color=(1.0, 0.65, 0.35), size=3, target=(0, 0, 1.0))
    return {"city": city, "disp": disp}


def clear_glass():
    """Window glass that barely reflects: mostly transparent, a faint gloss."""
    m = bpy.data.materials.get("clear_glass")
    if m: return m
    m = bpy.data.materials.new("clear_glass"); m.use_nodes = True; N = m.node_tree.nodes
    tr = N.new("ShaderNodeBsdfTransparent"); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.05
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.06
    m.node_tree.links.new(tr.outputs[0], mx.inputs[1]); m.node_tree.links.new(gl.outputs[0], mx.inputs[2])
    m.node_tree.links.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m


# ------------------------------------------------------------------ the Sky Lounge
LOUNGE_COLS = [(0.12, 0.14, 0.2), (0.55, 0.57, 0.62), (0.08, 0.08, 0.1), (0.8, 0.8, 0.84), (0.2, 0.25, 0.4), (0.4, 0.42, 0.48), (0.65, 0.6, 0.55)]


def build_lounge(sc):
    """Cold, polished, lifeless: blue-silver light, marble floor, chandeliers, a glass wall over the city, tiny food, guests on phones."""
    sky(top=(0.02, 0.04, 0.12), horizon=(0.2, 0.3, 0.55), strength=1.2)
    sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = 0.6
    marble = mat("marble", (0.75, 0.78, 0.85), rough=0.08, coat=0.5)
    slab("l_floor", (18, 14, 0.1), (0, 2, -0.05), marble)
    slab("l_ceiling", (18, 14, 0.1), (0, 2, 4.5), mat("l_ceil", (0.6, 0.65, 0.75), rough=0.4))
    wl = mat("l_wall", (0.35, 0.4, 0.5), rough=0.3)
    slab("l_back_l", (8.2, 0.2, 4.5), (-4.9, -5, 2.25), wl); slab("l_back_r", (8.2, 0.2, 4.5), (4.9, -5, 2.25), wl)
    slab("l_back_t", (1.6, 0.2, 1.84), (0, -5, 3.58), wl)
    slab("l_elev_in", (1.6, 0.1, 2.66), (0, -6.4, 1.33), mat("elev_back", (0.15, 0.16, 0.2), rough=0.3, metal=0.6))
    for sx in (-1, 1): slab("l_elev_side", (0.1, 1.4, 2.66), (sx * 0.8, -5.7, 1.33), mat("elev_back", (0.15, 0.16, 0.2), rough=0.3, metal=0.6))
    slab("l_side", (0.2, 14, 4.5), (-9, 2, 2.25), mat("l_wall", (0.35, 0.4, 0.5), rough=0.3))
    # the glass wall over the city (window at y = 8)
    for x in range(-8, 9, 2): rbox("l_mull", (0.08, 0.12, 4.5), (x, 8.0, 2.25), mat("l_mull", (0.8, 0.82, 0.86), rough=0.2, metal=1), bevel=0.0)
    slab("l_window", (18, 0.03, 4.5), (0, 8.05, 2.25), clear_glass())
    city_below(z=-95, seed=31, span=200, rows=10)
    # chandeliers: clusters of cool crystal lights
    crystal = emissive("crystal", (0.75, 0.88, 1.0), 12)
    for cx in (-4, 0, 4):
        for k in range(14):
            a = k * 0.9; r = 0.25 + (k % 3) * 0.15
            uvsphere("crys", 0.05, (cx + r * math.cos(a), 2 + r * math.sin(a), 3.9 - (k % 4) * 0.12), (1, 1, 1.6), crystal, seg=12, rings=8)
        tube("chain", [(cx, 2, 4.45), (cx, 2, 4.0)], 0.01, mat("l_mull", (0.8, 0.82, 0.86)))
        light(f"chand{cx}", "POINT", (cx, 2, 3.7), 260, color=(0.7, 0.82, 1.0), size=0.3)
    # tables with giant plates and a tiny dot of food
    plates = []
    for k, (x, y) in enumerate([(-3.2, 1.0), (1.8, 3.2), (4.2, 0.2), (-5.5, 4.0), (0.0, -1.2)]):
        rbox("l_table", (1.2, 1.2, 0.05), (x, y, 0.76), mat("l_tablecloth", (0.92, 0.94, 0.98), rough=0.7), bevel=0.02)
        cyl("l_tleg", 0.06, 0.74, (x, y, 0.37), mat("l_mull", (0.8, 0.82, 0.86)))
        cyl("l_plate", 0.3, 0.02, (x, y, 0.8), mat("l_plate", (0.98, 0.98, 1.0), rough=0.15))
        uvsphere("l_food", 0.018, (x, y, 0.82), (1, 1, 0.6), mat("l_food", (0.6, 0.1, 0.2), rough=0.4))
        tube("l_garnish", [(x - 0.01, y + 0.01, 0.82), (x + 0.02, y + 0.03, 0.84)], 0.003, mat("l_herb", (0.2, 0.6, 0.2)))
        cyl("l_glass", 0.03, 0.15, (x + 0.35, y + 0.2, 0.86), glass_mat("glass"), open_top=True)
        plates.append((x, y))
    # elevator doors (back wall, behind the camera's first position)
    door = {}
    for sx in (-1, 1):
        door[sx] = rbox(f"l_door{sx}", (0.75, 0.08, 2.6), (sx * 0.375, -4.85, 1.3), mat("l_doorgold", (0.85, 0.62, 0.3), rough=0.2, metal=1), bevel=0.01)
    slab("l_doorframe", (1.8, 0.1, 0.12), (0, -4.86, 2.66), mat("l_mull", (0.8, 0.82, 0.86)))
    light("l_key", "AREA", (-3, -3, 4.2), 500, color=(0.75, 0.85, 1.0), size=5, target=(0, 2, 1))
    light("l_window", "AREA", (0, 7.5, 2.2), 300, color=(0.55, 0.7, 1.0), size=8, target=(0, 0, 1))
    return {"plates": plates, "door": door}


def guests(n=7, seed=12, spots=None):
    """Lounge guests: elegant greys and navy, each holding a phone up for a selfie. Returns list of (root, hand, head)."""
    for i in range(n):                         # pre-create the body materials so crowd2 picks elegant colours
        mat(f"fan{i}", LOUNGE_COLS[i % len(LOUNGE_COLS)], rough=0.45)
    fans = S2.crowd2(n=n, seed=seed, center=(0, 2.5), r=(2.5, 4.5))
    phone = mat("phone", (0.02, 0.02, 0.025), rough=0.2); screen = emissive("phone_screen", (0.7, 0.85, 1.0), 4.0)
    out = []
    for i, f in enumerate(fans):
        if spots: f.location = spots[i]
        hand = bpy.data.objects[f["hand"]]; head = bpy.data.objects[f["head"]]
        hand.location = (0.28, -0.45, head.location.z + 0.05)
        ph = rbox("phone", (0.09, 0.012, 0.17), (0, 0.04, 0.05), phone, hand, bevel=0.01)
        slab("phone_scr", (0.075, 0.004, 0.15), (0, -0.008, 0.05), screen, hand)   # facing the guest
        flash = uvsphere("flash", 0.012, (0.025, 0.015, 0.12), (1, 1, 1), emissive("flash", (1, 1, 1), 0.0), hand)
        out.append((f, hand, head))
    return out
