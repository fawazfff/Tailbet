"""The Jar v2 cast on toon2 (sculpted single-surface characters). Shape language:
round = friendly (Pip, Grandma, Kid, Man), square = sturdy (Rider, Doorman), long/thin = busy (Office, PhoneMan),
triangle/pointy = snobbish (Snob, Selfie, Sequin, PearlLady). Each returns a posed Toon at the origin facing -Y."""
import math
from model import mat, empty, rbox
from toon2 import (Toon, E, blob, cloth_mat, hair_mat, sph, capsule, taper, torus, cone, hair, ball_cap, apron, bow_tie,
                   glasses, phone, flute_glass, umbrella, balloon)

# linear-space skin tones (saturated enough to survive AgX)
SKIN = dict(fair=(0.8, 0.5, 0.37), light=(0.74, 0.43, 0.29), warm=(0.66, 0.36, 0.21),
            tan=(0.52, 0.27, 0.14), brown=(0.3, 0.15, 0.075), deep=(0.16, 0.075, 0.04))

def gold(): return mat("trim_gold", (1.0, 0.7, 0.28), rough=0.2, metal=1.0)
def pearl(): return mat("pearl", (0.93, 0.9, 0.85), rough=0.12, coat=1.0)

def skirt(t, col, r_bot=0.52, r_top=0.32, h=0.78, z=-0.32, metal=0.0, rough=0.7):
    m = cloth_mat(t.name + "_skirt", col, rough=rough, metal=metal)
    return blob(t.name + "_skirt", [E((0, 0, z + h * 0.25), r_top * 1.05, (1, 0.85, 1.6)), E((0, 0, z - h * 0.2), r_bot, (1, 0.85, 0.55))],
                m, t.torso, res=0.02)

def gown(t, col, flare=0.58, metal=0.0, rough=0.4, sheen=0.5):
    """Floor-length gown: one sculpted surface from waist to floor (bell shape)."""
    m = cloth_mat(t.name + "_gown", col, rough=rough, metal=metal, sheen=sheen)
    return blob(t.name + "_gown", [E((0, 0, 0.12), 0.27 * t.bs["wa"], (1, 0.8, 1.2)), E((0, 0, -0.2), 0.36, (1, 0.85, 1.0)),
                                   E((0, 0.02, -0.48), flare, (1, 0.85, 0.32))], m, t.torso, res=0.02)

def buttons(t, n=3, x=0.0, col=None, z0=0.5, dz=-0.13):
    m = gold() if col is None else mat(t.name + "_btn", col, rough=0.3)
    for k in range(n):
        z = z0 + k * dz; y = -front_y(t, x, z)
        sph(f"{t.name}_btn{k}", 0.024, (x, y, z), (1, 0.5, 1), m, t.torso, seg=16, rings=10)

def front_y(t, x, z):
    """Distance from torso axis to the body surface at (x, z), by ray cast."""
    from mathutils import Vector
    bpy_ok, loc, _, _ = t.body.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
    return -loc.y if bpy_ok else 0.27

def tie(t, col):
    m = cloth_mat(t.name + "_tie", col, rough=0.45)
    y = -front_y(t, 0, 0.5) - 0.012
    blob(t.name + "_tie", [E((0, y, 0.64), 0.03, (1.2, 0.6, 1)), E((0, y - 0.005, 0.5), 0.04, (1, 0.35, 2.6)), E((0, y - 0.005, 0.35), 0.045, (1, 0.35, 1.0))],
         m, t.torso, res=0.006)

def shirt_front(t, col=(0.95, 0.95, 0.93)):
    y = -front_y(t, 0, 0.5) + 0.01
    blob(t.name + "_sf", [E((0, y, 0.5), 0.09, (1.0, 0.25, 2.2))], cloth_mat(t.name + "_sfm", col, rough=0.6), t.torso, res=0.008)

def jacket(t, col, open_=True, tails=False, rough=0.55):
    """Jacket = slightly inflated copy of the torso field, with an open V at the front."""
    bs = t.bs; sh, ch, wa = bs["sh"], bs["ch"], bs["wa"]
    m = cloth_mat(t.name + "_jacket", col, rough=rough)
    els = [E((0, 0.0, 0.42), 0.285, (ch, 0.74, 0.9)), E((-0.24 * sh, 0.0, 0.57), 0.12), E((0.24 * sh, 0.0, 0.57), 0.12),
           E((0, -0.03 * bs["bel"], 0.2), 0.275, (wa, 0.8 * bs["bel"], 0.8)), E((0, 0, 0.02), 0.25, (bs["hp"] * 1.02, 0.8, 0.5))]
    if open_:
        els.append(E((0, -0.36, 0.52), 0.12, (0.55, 0.6, 1.8), neg=True, st=3))
    if tails:
        els.append(E((0, 0.08, -0.15), 0.2, (1.1, 0.5, 1.2)))
    els.append(E((0, 0, 0.86), 0.2, (1.4, 1.4, 0.6), neg=True, st=3))
    j = blob(t.name + "_jacket", els, m, t.torso, res=0.018)
    return j

def lapels(t, col):
    m = cloth_mat(t.name + "_lapel", col, rough=0.5)
    for sx in (-1, 1):
        y = -front_y(t, sx * 0.09, 0.5) - 0.015
        blob(f"{t.name}_lapel{sx}", [E((sx * 0.085, y, 0.52), 0.05, (0.8, 0.3, 2.6), rot=(0, sx * 20, 0))], m, t.torso, res=0.008)

def moustache(t, col, curl=False):
    m = hair_mat(t.name + "_must", col)
    els = []
    for sx in (-1, 1):
        loc, nor = t.surf(sx * 0.06, 0.155)
        els.append(E((loc + nor * 0.02)[:], 0.05, (1.5, 0.6, 0.6), rot=(0, sx * 12, 0)))
        loc2, nor2 = t.surf(sx * 0.13, 0.15 + (0.03 if curl else -0.01))
        els.append(E((loc2 + nor2 * 0.015)[:], 0.03, (1.4, 0.7, 0.7), rot=(0, sx * (-30 if curl else 25), 0)))
    blob(t.name + "_must", els, m, t.head, res=0.006)

def necklace(t, m, z=0.68, r=0.2):
    torus(t.name + "_neckl" + str(z), r, 0.018, (0, -0.03, z), m, t.torso, rot=(15, 0, 0), scale=(1, 0.85, 1))

def scarf(t, col):
    m = cloth_mat(t.name + "_scarf", col, rough=0.85, sheen=0.8)
    blob(t.name + "_scarf", [E((0, 0.0, 0.72), 0.16, (1.25, 1.15, 0.55)), E((0.1, -0.2, 0.55), 0.07, (1, 0.5, 2.2), rot=(0, -8, 0))], m, t.torso, res=0.012)

def freckles(t, pts):
    fm = mat("freckle", (0.35, 0.14, 0.07), rough=0.6)
    for k, (x, z) in enumerate(pts):
        loc, nor = t.surf(x, z)
        sph(f"{t.name}_frk{k}", 0.011, (loc + nor * 0.001)[:], (1, 0.25, 1), fm, t.head, seg=10, rings=6)


# ------------------------------------------------------------------ main
def pip():
    def build(t):
        hair(t, "sides")
        ball_cap(t, (0.82, 0.08, 0.06), backwards=False)
        apron(t, (0.95, 0.92, 0.84), big=True)
        freckles(t, [(-0.2, 0.2), (-0.25, 0.17), (-0.16, 0.16), (0.2, 0.2), (0.25, 0.17), (0.16, 0.16)])
        blob("Pip_towel", [E((0.27, 0.0, 0.62), 0.09, (1.2, 2.0, 1.0)), E((0.3, -0.12, 0.45), 0.07, (1, 0.6, 2.0))],
             cloth_mat("pip_towel", (0.2, 0.5, 0.95), rough=0.9, sheen=0.8), t.torso, res=0.01)
    return Toon("Pip", skin=SKIN["warm"], iris=(0.32, 0.17, 0.06), hair=(0.09, 0.045, 0.02), shirt=(1.0, 0.55, 0.08),
                pants=(0.12, 0.22, 0.48), shoes=(0.85, 0.1, 0.06), height=0.64, head=1.3, cheeks=1.0,
                hs=dict(w=1.06, h=0.98, cheek=1.25, nose="button", nose_s=1.1, eye=1.1, ear=1.15),
                bs=dict(sh=0.9, ch=1.0, wa=1.08, hp=1.05, bel=1.1), build=build)

# ------------------------------------------------------------------ townsfolk (cute, rounded)
def office_worker():
    def build(t):
        hair(t, "part")
        glasses(t); tie(t, (0.75, 0.08, 0.08)); jacket(t, (0.1, 0.14, 0.3))
        bc = empty("briefcase", (0, -0.02, -0.22), t.hands[0])
        rbox("brief_body", (0.34, 0.1, 0.26), (0, 0, -0.08), mat("leather", (0.3, 0.14, 0.05), rough=0.4, coat=0.3), bc, bevel=0.025)
        capsule("brief_handle", (-0.06, 0, 0.07), (0.06, 0, 0.07), 0.015, mat("leather", (0.3, 0.14, 0.05)), bc)
    return Toon("Office", skin=SKIN["light"], iris=(0.15, 0.3, 0.55), hair=(0.06, 0.04, 0.03), shirt=(0.85, 0.88, 0.95),
                pants=(0.1, 0.13, 0.28), sleeve=(0.1, 0.14, 0.3), height=1.06, cheeks=0.25,
                hs=dict(w=0.9, h=1.12, jaw=0.95, chin=0.6, nose="long", nose_s=0.9, eye=0.95, cheek=0.7),
                bs=dict(sh=0.95, ch=0.9, wa=0.85, hp=0.88, bel=0.9, arm=0.9, leg=0.9), build=build)

def grandma():
    def build(t):
        hair(t, "bun")
        glasses(t, col=(0.55, 0.3, 0.45)); buttons(t, 4, col=(0.95, 0.9, 0.95))
        skirt(t, (0.42, 0.18, 0.4), r_bot=0.46, h=0.62, z=-0.25)
        necklace(t, pearl())
        t.attach("umbrella", umbrella(t.hands[1], (0.95, 0.4, 0.55)))
    return Toon("Grandma", skin=SKIN["fair"], iris=(0.25, 0.42, 0.3), hair=(0.85, 0.83, 0.84), brow_col=(0.7, 0.67, 0.67),
                shirt=(0.6, 0.45, 0.82), pants=(0.42, 0.18, 0.4), shoes=(0.3, 0.15, 0.15), height=0.86, cheeks=0.9,
                hs=dict(w=1.08, h=0.95, jaw=1.12, cheek=1.35, nose="round", eye=0.95),
                bs=dict(sh=0.85, ch=1.1, wa=1.25, hp=1.3, bel=1.2), build=build)

def balloon_kid():
    def build(t):
        hair(t, "short", low=True)
        hood = blob("Kid_hood", [E((0, 0.08, 0.36), 0.5, (1.05, 1.05, 1.0)), E((0, -0.42, 0.24), 0.42, (1.0, 1.0, 1.0), neg=True, st=3),
                                 E((0, 0.08, -0.1), 0.4, (1.4, 1.4, 0.5), neg=True, st=3)],
                    cloth_mat("Kid_coat", (1.0, 0.75, 0.05), rough=0.35), t.head, res=0.016)
        buttons(t, 3, col=(0.1, 0.4, 0.9))
        t.attach("balloon", balloon(t.hands[1], (0.95, 0.1, 0.1)))
    return Toon("Kid", skin=SKIN["tan"], iris=(0.18, 0.1, 0.04), hair=(0.03, 0.02, 0.015), shirt=(1.0, 0.75, 0.05),
                pants=(0.12, 0.35, 0.8), shoes=(0.1, 0.4, 0.9), height=0.58, head=1.32, cheeks=1.0,
                hs=dict(w=1.05, cheek=1.3, eye=1.15, nose="button", nose_s=0.9),
                bs=dict(sh=0.85, wa=1.05, hp=1.0, bel=1.1), build=build)

def rider():
    def build(t):
        helm = mat("Rider_helm", (0.05, 0.55, 0.25), rough=0.2, coat=0.9)
        blob("Rider_helmet", [E((0, 0.04, 0.42), 0.48, (1.08 * t.hs["w"], 1.08, 0.88)), E((0, 0.04, 0.1), 0.5, (1.5, 1.5, 0.5), neg=True, st=3),
                              E((0, -0.5, 0.28), 0.3, (1.3, 1, 0.7), neg=True, st=3)], helm, t.head, res=0.014)
        rbox("Rider_box", (0.6, 0.48, 0.55), (0, 0.48, 0.42), mat("rider_box", (0.06, 0.62, 0.3), rough=0.5), t.torso, bevel=0.06)
        rbox("Rider_boxlogo", (0.3, 0.02, 0.15), (0, 0.73, 0.5), mat("rider_logo", (1, 1, 1), rough=0.5), t.torso, bevel=0.01)
        for sx in (-1, 1):
            capsule(f"Rider_strap{sx}", (sx * 0.15, -front_y(t, sx * 0.15, 0.6) - 0.01, 0.62), (sx * 0.17, -front_y(t, sx * 0.17, 0.2) - 0.01, 0.2), 0.022,
                    mat("strap", (0.08, 0.08, 0.08), rough=0.6), t.torso)
    return Toon("Rider", skin=SKIN["brown"], iris=(0.16, 0.08, 0.03), hair=(0.03, 0.02, 0.015), shirt=(0.06, 0.6, 0.3),
                pants=(0.08, 0.09, 0.12), shoes=(0.9, 0.9, 0.9), height=1.0, cheeks=0.35,
                hs=dict(w=1.08, jaw=1.15, h=0.95, nose="round", nose_s=1.1, chin=0.4),
                bs=dict(sh=1.15, ch=1.15, wa=1.05, hp=1.0, arm=1.15, leg=1.1), build=build)

def couple_woman():
    def build(t):
        hair(t, "pony")
        scarf(t, (0.95, 0.82, 0.7)); buttons(t, 3, col=(0.05, 0.25, 0.28), x=0.0, z0=0.45)
        skirt(t, (0.08, 0.42, 0.45), r_bot=0.38, r_top=0.3, h=0.42, z=-0.16)
    return Toon("Woman", skin=SKIN["light"], iris=(0.15, 0.4, 0.25), hair=(0.4, 0.14, 0.05), shirt=(0.08, 0.48, 0.5),
                pants=(0.08, 0.08, 0.1), shoes=(0.5, 0.1, 0.06), height=0.97, lashes=True, cheeks=0.7,
                hs=dict(w=0.95, h=1.02, jaw=0.9, cheek=1.0, nose="up", nose_s=0.85, eye=1.05),
                bs=dict(sh=0.85, ch=0.9, wa=0.78, hp=1.0, arm=0.85, leg=0.85), belt=False, build=build)

def couple_man():
    def build(t):
        hair(t, "short")
        bean = cloth_mat("Man_beanie", (0.95, 0.55, 0.06), rough=0.9, sheen=0.8)
        blob("Man_beanie", [E((0, 0.03, 0.48), 0.46, (1.05 * t.hs["w"], 1.05, 0.8)), E((0, 0.03, 0.12), 0.5, (1.5, 1.5, 0.5), neg=True, st=3)], bean, t.head, res=0.014)
        torus("Man_beanie_band", 0.41 * t.hs["w"], 0.055, (0, 0.03, 0.42), bean, t.head, scale=(1, 1.02, 1))
        sph("Man_pom", 0.09, (0, 0.03, 0.86), (1, 1, 1), bean, t.head)
        buttons(t, 3, col=(0.25, 0.12, 0.05))
    return Toon("Man", skin=SKIN["warm"], iris=(0.22, 0.12, 0.04), hair=(0.25, 0.12, 0.05), shirt=(0.5, 0.26, 0.1),
                pants=(0.15, 0.22, 0.38), shoes=(0.22, 0.12, 0.05), height=1.06, cheeks=0.4,
                hs=dict(w=1.1, h=0.96, jaw=1.15, cheek=1.2, nose="round", nose_s=1.15),
                bs=dict(sh=1.05, ch=1.15, wa=1.25, hp=1.15, bel=1.25), build=build)

# ------------------------------------------------------------------ lounge guests (glamorous, self-absorbed, pointy)
def selfie_woman():
    def build(t):
        hair(t, "wavy", low=False)
        g = glasses(t, col=(0.9, 0.65, 0.25), shades=True); g.location = (0, -0.18, 0.76); g.rotation_euler = (math.radians(-35), 0, 0)
        gown(t, (0.78, 0.02, 0.08), flare=0.5, rough=0.3, sheen=0.6)
        t.attach("phone", phone(t.hands[1], col=(0.95, 0.65, 0.75)))
    return Toon("Selfie", skin=SKIN["fair"], iris=(0.2, 0.35, 0.65), hair=(0.85, 0.6, 0.22), shirt=(0.78, 0.02, 0.08),
                pants=(0.78, 0.02, 0.08), shoes=(0.78, 0.02, 0.08), height=1.0, lashes=True, cheeks=0.6,
                hs=dict(w=0.92, h=1.05, jaw=0.85, chin=0.4, nose="up", nose_s=0.8, eye=1.05),
                bs=dict(sh=0.82, ch=0.85, wa=0.7, hp=0.9, arm=0.8, leg=0.8), collar=False, belt=False, build=build)

def phone_man():
    def build(t):
        hair(t, "quiff")
        jacket(t, (0.3, 0.32, 0.36)); tie(t, (0.1, 0.1, 0.35))
        t.attach("phone", phone(t.hands[1], col=(0.08, 0.08, 0.1)))
    return Toon("PhoneMan", skin=SKIN["tan"], iris=(0.18, 0.1, 0.05), hair=(0.02, 0.02, 0.025), shirt=(0.9, 0.9, 0.92),
                pants=(0.28, 0.3, 0.34), sleeve=(0.3, 0.32, 0.36), height=1.08, cheeks=0.15,
                hs=dict(w=0.88, h=1.12, jaw=1.0, chin=0.7, nose="long", nose_s=0.85, eye=0.92, cheek=0.6),
                bs=dict(sh=1.15, ch=1.05, wa=0.8, hp=0.85, arm=0.9, leg=0.9), build=build)

def snob_man():
    def build(t):
        hair(t, "slick")
        shirt_front(t); jacket(t, (0.015, 0.015, 0.02), tails=True); bow_tie(t, (0.015, 0.015, 0.015), z=0.7)
        moustache(t, (0.32, 0.27, 0.25), curl=True)
        e = t.eyes[1]
        torus("Snob_monocle", t.ER * 1.15, 0.01, (e.location.x, e.location.y - t.ER * 0.85, e.location.z), gold(), t.head, rot=(90, 0, 0))
        t.attach("glass", flute_glass(t.hands[1]))
    return Toon("Snob", skin=SKIN["fair"], iris=(0.35, 0.4, 0.48), hair=(0.5, 0.45, 0.43), shirt=(0.95, 0.95, 0.93),
                pants=(0.015, 0.015, 0.02), sleeve=(0.015, 0.015, 0.02), height=1.1, cheeks=0.2,
                hs=dict(w=0.86, h=1.18, jaw=0.82, chin=0.9, nose="pointy", nose_s=1.2, eye=0.88, cheek=0.5),
                bs=dict(sh=1.05, ch=1.1, wa=0.82, hp=0.78, arm=0.85, leg=0.8), build=build)

def sequin_woman():
    def build(t):
        hair(t, "updo")
        gown(t, (1.0, 0.7, 0.25), flare=0.55, metal=0.85, rough=0.22, sheen=0.0)
        fur = cloth_mat("fur_stole", (0.95, 0.94, 0.93), rough=1.0, sheen=1.0)
        blob("Seq_stole", [E((0, 0.0, 0.62), 0.24, (1.35, 1.1, 0.5)), E((-0.3, -0.05, 0.45), 0.09, (1, 1, 2)), E((0.3, -0.05, 0.45), 0.09, (1, 1, 2))], fur, t.torso, res=0.014)
        necklace(t, pearl(), z=0.7, r=0.13)
        t.attach("glass", flute_glass(t.hands[1]))
    return Toon("Sequin", skin=SKIN["deep"], iris=(0.22, 0.12, 0.05), hair=(0.03, 0.02, 0.015), shirt=(1.0, 0.7, 0.25),
                pants=(1.0, 0.7, 0.25), shoes=(1.0, 0.7, 0.25), height=1.04, lashes=True, cheeks=0.5,
                hs=dict(w=0.92, h=1.08, jaw=0.82, chin=0.5, nose="up", nose_s=0.85, eye=1.0),
                bs=dict(sh=0.8, ch=0.85, wa=0.68, hp=0.88, arm=0.78, leg=0.8), collar=False, belt=False, build=build)

def shades_man():
    def build(t):
        hair(t, "slick")
        glasses(t, col=(0.9, 0.7, 0.25), shades=True); jacket(t, (0.92, 0.91, 0.88))
        necklace(t, gold(), z=0.66, r=0.12)
    return Toon("Shades", skin=SKIN["brown"], iris=(0.18, 0.09, 0.04), hair=(0.02, 0.02, 0.02), shirt=(0.08, 0.08, 0.1),
                pants=(0.92, 0.91, 0.88), sleeve=(0.92, 0.91, 0.88), shoes=(0.85, 0.78, 0.65), height=1.06, cheeks=0.15,
                hs=dict(w=1.02, h=1.0, jaw=1.2, chin=0.6, nose="round", eye=0.95, cheek=0.7),
                bs=dict(sh=1.25, ch=1.2, wa=0.95, hp=0.9, arm=1.1, leg=1.0), build=build)

def pearl_lady():
    def build(t):
        hair(t, "updo")
        gown(t, (0.03, 0.36, 0.22), flare=0.6, rough=0.4, sheen=0.7)
        necklace(t, pearl(), z=0.7, r=0.16); necklace(t, pearl(), z=0.64, r=0.19)
        glasses(t, col=(0.9, 0.7, 0.3))
    return Toon("PearlLady", skin=SKIN["light"], iris=(0.3, 0.36, 0.25), hair=(0.78, 0.75, 0.78), brow_col=(0.55, 0.52, 0.55),
                shirt=(0.03, 0.36, 0.22), pants=(0.03, 0.36, 0.22), height=0.95, lashes=True, cheeks=0.5,
                hs=dict(w=1.05, h=1.0, jaw=1.05, chin=0.5, nose="up", nose_s=1.0, eye=0.9, cheek=1.1),
                bs=dict(sh=0.9, ch=1.25, wa=1.1, hp=1.1, bel=1.1), collar=False, belt=False, build=build)

# ------------------------------------------------------------------ staff
def doorman():
    def build(t):
        hair(t, "short")
        capm = cloth_mat("Door_cap", (0.4, 0.02, 0.05), rough=0.6)
        cone("Door_cap", 0.42 * t.hs["w"], 0.44 * t.hs["w"], 0.24, (0, 0.0, 0.74), capm, t.head)
        blob("Door_peak", [E((0, -0.4, 0.63), 0.2, (1.1, 0.75, 0.1))], mat("peak", (0.02, 0.02, 0.02), rough=0.2, coat=1.0), t.head, res=0.01)
        torus("Door_capband", 0.43 * t.hs["w"], 0.03, (0, 0, 0.65), gold(), t.head)
        jacket(t, (0.4, 0.02, 0.05), open_=False)
        skirt(t, (0.4, 0.02, 0.05), r_bot=0.42, r_top=0.33, h=0.5, z=-0.2)
        buttons(t, 4, x=-0.08, z0=0.52); buttons(t, 4, x=0.08, z0=0.52)
        moustache(t, (0.2, 0.1, 0.04))
        for sx in (-1, 1): rbox(f"Door_epaulet{sx}", (0.16, 0.14, 0.04), (sx * 0.28 * t.bs["sh"], 0, 0.7), gold(), t.torso, bevel=0.015)
    return Toon("Doorman", skin=SKIN["warm"], iris=(0.18, 0.1, 0.04), hair=(0.2, 0.1, 0.04), shirt=(0.4, 0.02, 0.05),
                pants=(0.04, 0.04, 0.06), glove=(0.95, 0.95, 0.94), height=1.12, cheeks=0.5,
                hs=dict(w=1.1, h=1.0, jaw=1.25, chin=0.7, nose="round", nose_s=1.2, eye=0.9, cheek=1.1),
                bs=dict(sh=1.2, ch=1.3, wa=1.2, hp=1.05, bel=1.15, arm=1.1, leg=1.05), build=build)

def bartender():
    def build(t):
        hair(t, "slick"); moustache(t, (0.05, 0.035, 0.03), curl=True)
        vest = cloth_mat("Bar_vest", (0.05, 0.05, 0.07), rough=0.45)
        bs = t.bs
        blob("Bar_vest", [E((0, 0.0, 0.4), 0.28, (bs["ch"], 0.74, 0.85)), E((0, -0.03, 0.2), 0.27, (bs["wa"], 0.8, 0.7)),
                          E((0, -0.36, 0.55), 0.12, (0.5, 0.6, 1.7), neg=True, st=3), E((0, 0, 0.8), 0.25, (1.6, 1.6, 0.6), neg=True, st=3),
                          E((-0.32 * bs["sh"], 0, 0.55), 0.13, neg=True, st=3), E((0.32 * bs["sh"], 0, 0.55), 0.13, neg=True, st=3)], vest, t.torso, res=0.016)
        buttons(t, 3, z0=0.4, dz=-0.1)
        bow_tie(t, (0.65, 0.03, 0.06), z=0.7)
        rbox("Bar_towel", (0.08, 0.04, 0.3), (0.0, -0.04, -0.15), cloth_mat("bar_towel", (0.95, 0.95, 0.95), rough=0.9), t.hands[0], bevel=0.03)
    return Toon("Bartender", skin=SKIN["light"], iris=(0.15, 0.25, 0.42), hair=(0.03, 0.025, 0.02), shirt=(0.95, 0.95, 0.94),
                pants=(0.04, 0.04, 0.06), height=1.04, cheeks=0.3,
                hs=dict(w=0.9, h=1.1, jaw=0.9, chin=0.5, nose="long", eye=0.95),
                bs=dict(sh=0.95, ch=0.95, wa=0.85, hp=0.88, arm=0.9, leg=0.9), build=build)

TOWNSFOLK = [office_worker, grandma, balloon_kid, rider, couple_woman, couple_man]
GUESTS = [selfie_woman, phone_man, snob_man, sequin_woman, shades_man, pearl_lady]
STAFF = [doorman, bartender]
