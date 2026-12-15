"""The Jar v2 cast, built on toon.Toon. Every function returns a posed Toon at the origin facing -Y."""
import math
from model import mat, empty, rbox
from toon import (Toon, cloth_mat, sph, capsule, torus, cone, hair_cap, tufts, ball_cap, apron, bow_tie,
                  glasses, phone, flute_glass, umbrella, balloon)

SKIN = dict(fair=(0.95, 0.76, 0.64), light=(0.9, 0.68, 0.54), warm=(0.86, 0.6, 0.44),
            tan=(0.72, 0.48, 0.32), brown=(0.5, 0.32, 0.2), deep=(0.32, 0.2, 0.13))
GOLD = dict(col=(1.0, 0.72, 0.3))

def gold(): return mat("trim_gold", (1.0, 0.72, 0.3), rough=0.2, metal=1.0)
def pearl(): return mat("pearl", (0.95, 0.93, 0.88), rough=0.15, coat=1.0)

def skirt(t, col, r_bot=0.52, r_top=0.32, h=0.78, z=-0.32, metal=0.0, rough=0.7):
    m = cloth_mat(t.name + "_skirt", col, rough=rough, metal=metal)
    return cone(t.name + "_skirt", r_bot, r_top, h, (0, 0.0, z), m, t.torso)

def buttons(t, n=3, x=0.0, col=None, z0=0.5, dz=-0.14, y=-0.285):
    m = gold() if col is None else mat(t.name + "_btn", col, rough=0.3)
    for k in range(n): sph(f"{t.name}_btn{k}", 0.025, (x, y, z0 + k * dz), (1, 0.5, 1), m, t.torso, seg=16, rings=10)

def tie(t, col):
    m = cloth_mat(t.name + "_tie", col, rough=0.5)
    rbox(t.name + "_tie", (0.07, 0.03, 0.34), (0, -0.29, 0.48), m, t.torso, bevel=0.015)
    sph(t.name + "_tieknot", 0.04, (0, -0.29, 0.66), (1, 0.6, 1), m, t.torso, seg=16, rings=10)

def shirt_front(t, col=(0.96, 0.96, 0.94)):
    rbox(t.name + "_shirtfront", (0.2, 0.03, 0.42), (0, -0.275, 0.45), cloth_mat(t.name + "_sf", col, rough=0.6), t.torso, bevel=0.03)

def moustache(t, col, curl=False):
    m = cloth_mat(t.name + "_must", col, rough=0.5)
    for sx in (-1, 1):
        sph(f"{t.name}_must{sx}", 0.06, (sx * 0.055, -0.43, 0.17), (1.4, 0.5, 0.5), m, t.head, seg=20, rings=12, rot=(0, sx * (25 if curl else 10), 0))

def necklace(t, m, z=0.68, r=0.2):
    torus(t.name + "_neckl", r, 0.018, (0, -0.04, z), m, t.torso, rot=(18, 0, 0), scale=(1, 0.85, 1))

def scarf(t, col):
    m = cloth_mat(t.name + "_scarf", col, rough=0.85)
    torus(t.name + "_scarf", 0.17, 0.07, (0, -0.02, 0.74), m, t.torso, scale=(1, 0.9, 0.8))
    rbox(t.name + "_scarftail", (0.12, 0.05, 0.32), (0.12, -0.27, 0.55), m, t.torso, bevel=0.03)

def lapels(t, col):
    m = cloth_mat(t.name + "_lapel", col, rough=0.6)
    for sx in (-1, 1):
        l = rbox(f"{t.name}_lapel{sx}", (0.09, 0.03, 0.36), (sx * 0.11, -0.285, 0.5), m, t.torso, bevel=0.015)
        l.rotation_euler = (0, math.radians(sx * 18), 0)


# ------------------------------------------------------------------ main characters
def pip():
    def build(t):
        tufts(t, [(-0.41, 0.02, 0.38), (0.41, 0.02, 0.38), (-0.38, 0.18, 0.32), (0.38, 0.18, 0.32)], r=0.09)
        ball_cap(t, (0.86, 0.12, 0.1), backwards=True)
        apron(t, (0.96, 0.93, 0.86), big=True)
        # freckles
        fm = mat("freckle", (0.6, 0.32, 0.2), rough=0.6)
        for k, (x, z) in enumerate([(-0.2, 0.2), (-0.25, 0.17), (-0.17, 0.15), (0.2, 0.2), (0.25, 0.17), (0.17, 0.15)]):
            sph(f"Pip_frk{k}", 0.012, (x, -0.405, z), (1, 0.3, 1), fm, t.head, seg=10, rings=6)
        # towel over shoulder
        rbox("Pip_towel", (0.12, 0.2, 0.3), (0.3, 0.0, 0.62), cloth_mat("pip_towel", (0.3, 0.6, 0.95), rough=0.9), t.torso, bevel=0.04)
    return Toon("Pip", skin=SKIN["warm"], iris=(0.35, 0.2, 0.08), hair=(0.12, 0.07, 0.04), shirt=(1.0, 0.62, 0.14),
                pants=(0.2, 0.3, 0.52), shoes=(0.85, 0.15, 0.1), height=0.64, head=1.24, cheeks=0.9, build=build)

# ------------------------------------------------------------------ townsfolk
def office_worker():
    def build(t):
        hair_cap(t); tufts(t, [(-0.2, -0.32, 0.62)], r=0.12)
        glasses(t); tie(t, (0.8, 0.12, 0.12)); lapels(t, (0.12, 0.16, 0.3))
        bc = empty("briefcase", (0, -0.02, -0.2), t.hands[0])
        rbox("brief_body", (0.34, 0.1, 0.26), (0, 0, -0.08), mat("leather", (0.32, 0.17, 0.07), rough=0.4, coat=0.3), bc, bevel=0.025)
        capsule("brief_handle", (-0.06, 0, 0.07), (0.06, 0, 0.07), 0.015, mat("leather", (0.32, 0.17, 0.07)), bc)
    return Toon("Office", skin=SKIN["light"], iris=(0.2, 0.35, 0.55), hair=(0.08, 0.06, 0.05), shirt=(0.16, 0.2, 0.36),
                pants=(0.14, 0.17, 0.3), height=1.03, girth=0.92, cheeks=0.25, build=build)

def grandma():
    def build(t):
        hair_cap(t); sph("Gma_bun", 0.17, (0, 0.18, 0.78), (1, 1, 0.9), t.m["hair"], t.head)
        glasses(t, col=(0.6, 0.4, 0.5)); buttons(t, 4, col=(0.95, 0.9, 0.95))
        skirt(t, (0.45, 0.22, 0.42), r_bot=0.46, h=0.62, z=-0.25)
        necklace(t, pearl())
        t.attach("umbrella", umbrella(t.hands[1], (0.95, 0.45, 0.6), loc=(0, 0, 0.0)))
    return Toon("Grandma", skin=SKIN["fair"], iris=(0.3, 0.45, 0.35), hair=(0.92, 0.9, 0.9), brow_col=(0.75, 0.72, 0.72),
                shirt=(0.68, 0.55, 0.85), pants=(0.45, 0.22, 0.42), shoes=(0.35, 0.2, 0.2), height=0.86, girth=1.15, cheeks=0.8, build=build)

def balloon_kid():
    def build(t):
        hood = sph("Kid_hood", 0.5, (0, 0.05, 0.36), (1.02, 1.02, 0.98), cloth_mat("Kid_coat", (1.0, 0.82, 0.1), rough=0.35), t.head, seg=48, rings=32, cut_below=-0.12)
        hood.rotation_euler = (math.radians(-12), 0, 0)
        tufts(t, [(-0.18, -0.38, 0.55), (0.05, -0.42, 0.58)], r=0.09)
        buttons(t, 3, col=(0.2, 0.5, 0.9))
        t.attach("balloon", balloon(t.hands[1], (0.95, 0.15, 0.15)))
    return Toon("Kid", skin=SKIN["tan"], iris=(0.2, 0.12, 0.05), hair=(0.05, 0.04, 0.03), shirt=(1.0, 0.82, 0.1),
                pants=(0.2, 0.45, 0.85), shoes=(0.2, 0.5, 0.9), height=0.58, head=1.28, cheeks=1.0, build=build)

def rider():
    def build(t):
        helm = mat("Rider_helm", (0.1, 0.62, 0.32), rough=0.2, coat=0.8)
        sph("Rider_helmet", 0.5, (0, 0.03, 0.4), (1.04, 1.04, 0.86), helm, t.head, seg=48, rings=32, cut_below=-0.08)
        box = rbox("Rider_box", (0.6, 0.48, 0.55), (0, 0.5, 0.42), mat("rider_box", (0.1, 0.72, 0.38), rough=0.5), t.torso, bevel=0.05)
        rbox("Rider_boxlogo", (0.3, 0.02, 0.15), (0, 0.255, 0.5), mat("rider_logo", (1, 1, 1), rough=0.5), t.torso, bevel=0.01).location.y = 0.75
    return Toon("Rider", skin=SKIN["brown"], iris=(0.18, 0.1, 0.05), hair=(0.05, 0.04, 0.03), shirt=(0.1, 0.7, 0.36),
                pants=(0.12, 0.13, 0.16), shoes=(0.9, 0.9, 0.9), height=1.0, cheeks=0.3, build=build)

def couple_woman():
    def build(t):
        hair_cap(t); sph("Wom_pony", 0.16, (0, 0.42, 0.42), (0.8, 1, 1.5), t.m["hair"], t.head)
        tufts(t, [(-0.2, -0.37, 0.56), (0.0, -0.4, 0.58), (0.2, -0.37, 0.56)], r=0.1)
        scarf(t, (0.95, 0.85, 0.75)); buttons(t, 3, col=(0.08, 0.3, 0.32), x=0.06)
        skirt(t, (0.12, 0.5, 0.52), r_bot=0.4, r_top=0.33, h=0.42, z=-0.16)
    return Toon("Woman", skin=SKIN["light"], iris=(0.2, 0.45, 0.3), hair=(0.45, 0.2, 0.08), shirt=(0.12, 0.55, 0.56),
                pants=(0.12, 0.12, 0.15), shoes=(0.5, 0.15, 0.1), height=0.97, girth=0.9, lashes=True, cheeks=0.6, build=build)

def couple_man():
    def build(t):
        bean = cloth_mat("Man_beanie", (0.95, 0.65, 0.12), rough=0.9)
        sph("Man_beanie", 0.48, (0, 0.02, 0.42), (1.03, 1.03, 0.85), bean, t.head, seg=48, rings=32, cut_below=-0.04)
        torus("Man_beanie_band", 0.43, 0.05, (0, 0.02, 0.43), bean, t.head)
        sph("Man_pom", 0.09, (0, 0.02, 0.84), (1, 1, 1), bean, t.head)
        buttons(t, 3, col=(0.3, 0.18, 0.08))
    return Toon("Man", skin=SKIN["warm"], iris=(0.25, 0.15, 0.06), hair=(0.3, 0.17, 0.08), shirt=(0.55, 0.32, 0.16),
                pants=(0.22, 0.28, 0.42), shoes=(0.25, 0.15, 0.08), height=1.06, girth=1.05, cheeks=0.3, build=build)

# ------------------------------------------------------------------ lounge guests
def selfie_woman():
    def build(t):
        hair_cap(t); tufts(t, [(-0.38, 0.05, 0.25), (0.38, 0.05, 0.25), (-0.3, 0.15, 0.05), (0.3, 0.15, 0.05)], r=0.15)
        g = glasses(t, col=(0.9, 0.7, 0.3), shades=True); g.location = (0, -0.3, 0.68); g.rotation_euler = (math.radians(-25), 0, 0)
        skirt(t, (0.82, 0.05, 0.12), r_bot=0.6, r_top=0.3, h=0.9, z=-0.4, rough=0.35)
        t.attach("phone", phone(t.hands[1], col=(0.95, 0.7, 0.8)))
    return Toon("Selfie", skin=SKIN["fair"], iris=(0.25, 0.4, 0.65), hair=(0.95, 0.8, 0.45), shirt=(0.82, 0.05, 0.12),
                pants=(0.82, 0.05, 0.12), shoes=(0.82, 0.05, 0.12), height=1.0, girth=0.82, lashes=True, cheeks=0.5, build=build)

def phone_man():
    def build(t):
        hair_cap(t); sph("PhM_quiff", 0.16, (0.05, -0.28, 0.72), (1.5, 1, 0.8), t.m["hair"], t.head)
        lapels(t, (0.3, 0.32, 0.36)); tie(t, (0.15, 0.15, 0.4))
        t.attach("phone", phone(t.hands[1], col=(0.1, 0.1, 0.12)))
    return Toon("PhoneMan", skin=SKIN["tan"], iris=(0.2, 0.12, 0.06), hair=(0.03, 0.03, 0.04), shirt=(0.42, 0.44, 0.48),
                pants=(0.36, 0.38, 0.42), height=1.05, girth=0.9, cheeks=0.15, build=build)

def snob_man():
    def build(t):
        hair_cap(t)
        shirt_front(t); bow_tie(t, (0.02, 0.02, 0.02), z=0.68); lapels(t, (0.02, 0.02, 0.025))
        moustache(t, (0.35, 0.3, 0.28), curl=True)
        torus("Snob_monocle", 0.075, 0.01, (0.155, -0.46, 0.34), gold(), t.head, rot=(90, 0, 0))
        t.attach("glass", flute_glass(t.hands[1]))
    return Toon("Snob", skin=SKIN["fair"], iris=(0.4, 0.45, 0.5), hair=(0.55, 0.5, 0.48), shirt=(0.03, 0.03, 0.035),
                pants=(0.03, 0.03, 0.035), height=1.08, girth=0.95, cheeks=0.2, build=build)

def sequin_woman():
    def build(t):
        hair_cap(t); sph("Seq_updo", 0.2, (0, 0.12, 0.84), (1, 1, 0.9), t.m["hair"], t.head)
        skirt(t, (1.0, 0.75, 0.32), r_bot=0.5, r_top=0.28, h=0.9, z=-0.4, metal=0.9, rough=0.25)
        fur = cloth_mat("fur_stole", (0.97, 0.96, 0.95), rough=1.0, sheen=1.0)
        torus("Seq_stole", 0.26, 0.09, (0, 0.0, 0.66), fur, t.torso, scale=(1.1, 0.95, 0.7))
        necklace(t, pearl(), z=0.62, r=0.17)
        t.attach("glass", flute_glass(t.hands[1]))
    return Toon("Sequin", skin=SKIN["deep"], iris=(0.25, 0.14, 0.06), hair=(0.06, 0.04, 0.03), shirt=(1.0, 0.75, 0.32),
                pants=(1.0, 0.75, 0.32), shoes=(1.0, 0.75, 0.32), height=1.02, girth=0.82, lashes=True, cheeks=0.4, build=build)

def shades_man():
    def build(t):
        hair_cap(t); tufts(t, [(-0.15, -0.3, 0.66), (0.12, -0.32, 0.68)], r=0.12)
        glasses(t, col=(0.9, 0.75, 0.3), shades=True); lapels(t, (0.92, 0.92, 0.9))
        necklace(t, gold(), z=0.62, r=0.15)
    return Toon("Shades", skin=SKIN["brown"], iris=(0.2, 0.1, 0.05), hair=(0.03, 0.03, 0.03), shirt=(0.96, 0.95, 0.92),
                pants=(0.96, 0.95, 0.92), shoes=(0.9, 0.85, 0.75), height=1.04, girth=1.0, cheeks=0.15, build=build)

def pearl_lady():
    def build(t):
        hair_cap(t); sph("Pearl_updo", 0.22, (0, 0.1, 0.86), (1.1, 1, 0.9), t.m["hair"], t.head)
        skirt(t, (0.05, 0.42, 0.28), r_bot=0.55, r_top=0.33, h=0.9, z=-0.4, rough=0.45)
        necklace(t, pearl(), z=0.66, r=0.19); necklace(t, pearl(), z=0.6, r=0.21)
        glasses(t, col=(0.9, 0.75, 0.35))
    return Toon("PearlLady", skin=SKIN["light"], iris=(0.35, 0.4, 0.3), hair=(0.82, 0.8, 0.82), brow_col=(0.6, 0.58, 0.6),
                shirt=(0.05, 0.42, 0.28), pants=(0.05, 0.42, 0.28), height=0.95, girth=1.08, lashes=True, cheeks=0.5, build=build)

# ------------------------------------------------------------------ staff
def doorman():
    def build(t):
        capm = cloth_mat("Door_cap", (0.42, 0.04, 0.08), rough=0.6)
        from toon import cone as _cone
        _cone("Door_cap", 0.4, 0.42, 0.24, (0, 0.0, 0.72), capm, t.head)
        rbox("Door_peak", (0.42, 0.24, 0.03), (0, -0.4, 0.62), mat("peak", (0.03, 0.03, 0.03), rough=0.2, coat=1.0), t.head, bevel=0.012)
        torus("Door_capband", 0.41, 0.03, (0, 0, 0.64), gold(), t.head)
        skirt(t, (0.42, 0.04, 0.08), r_bot=0.44, r_top=0.34, h=0.62, z=-0.24)
        buttons(t, 4, x=-0.08); buttons(t, 4, x=0.08)
        moustache(t, (0.25, 0.15, 0.08))
        for sx in (-1, 1): rbox(f"Door_epaulet{sx}", (0.16, 0.14, 0.04), (sx * 0.3, 0, 0.72), gold(), t.torso, bevel=0.015)
    return Toon("Doorman", skin=SKIN["warm"], iris=(0.2, 0.12, 0.05), hair=(0.25, 0.15, 0.08), shirt=(0.42, 0.04, 0.08),
                pants=(0.06, 0.06, 0.08), glove=(0.97, 0.97, 0.96), height=1.1, girth=1.05, cheeks=0.35, build=build)

def bartender():
    def build(t):
        hair_cap(t); moustache(t, (0.08, 0.06, 0.05), curl=True)
        shirt_front(t, (0.97, 0.97, 0.96))
        rbox("Bar_vest", (0.52, 0.05, 0.5), (0, -0.27, 0.38), cloth_mat("Bar_vest", (0.08, 0.08, 0.1), rough=0.5), t.torso, bevel=0.04)
        buttons(t, 3, z0=0.45, dz=-0.12, y=-0.3)
        bow_tie(t, (0.7, 0.05, 0.08), z=0.7)
        rbox("Bar_towel", (0.08, 0.04, 0.3), (0.0, -0.04, -0.15), cloth_mat("bar_towel", (0.97, 0.97, 0.97), rough=0.9), t.hands[0], bevel=0.03)
    return Toon("Bartender", skin=SKIN["light"], iris=(0.2, 0.3, 0.45), hair=(0.06, 0.05, 0.05), shirt=(0.97, 0.97, 0.96),
                pants=(0.06, 0.06, 0.08), height=1.04, cheeks=0.3, build=build)

TOWNSFOLK = [office_worker, grandma, balloon_kid, rider, couple_woman, couple_man]
GUESTS = [selfie_woman, phone_man, snob_man, sequin_woman, shades_man, pearl_lady]
STAFF = [doorman, bartender]
