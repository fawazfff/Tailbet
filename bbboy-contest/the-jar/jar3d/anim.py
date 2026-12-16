"""The Jar v2: animate one story segment on top of the scenes.py staging, then render its frames.
Called from scenes.py when ANIM=1 (after the stills staging and the clearance nudge):
    ANIM=1 OUT=<dir> python scenes.py - N         -> <dir>/sNN/f####.png
Env: RES=1280x536 (default) SAMPLES=8  STEP=n  FRAMES=a,b,c  CHECK=1 (clearance + facing on sampled frames, no render)
Timing: segment length and every line / cue come from out/timeline.json and out/cues.json, so each sound lands on
the frame of the action that makes it. Everything moves (ease in/out, breathing, blinks, talking mouths): no dead holds.
Every pose is baked on every frame (one key per frame), so nothing between keys can drift through a prop."""
import os, json, math, random, time
import bpy
from mathutils import Vector
import clearance

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
FPS = 24
TL = json.load(open(os.path.join(ROOT, "out", "timeline.json")))
CUES = json.load(open(os.path.join(ROOT, "out", "cues.json")))["events"]

BB_PRESETS = {
    "hips": ((-0.82, -0.06, 0.82), (0.82, -0.06, 0.82)), "up": ((-0.62, -0.05, 2.05), (0.62, -0.05, 2.05)),
    "out": ((-0.95, -0.1, 1.05), (0.95, -0.1, 1.05)), "wave": ((-0.66, -0.02, 0.70), (0.80, -0.12, 1.75)),
    "hold": ((-0.30, -0.45, 1.00), (0.25, -0.45, 1.00)), "down": ((-0.66, -0.05, 0.55), (0.66, -0.05, 0.55)),
}
NUMERIC = {"loc", "rot_z", "lean", "tilt", "crouch", "squash", "lids", "gaze", "hands", "feet", "head", "bob", "brows", "pupil"}


def smooth(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def mix(a, b, t):
    if isinstance(a, (int, float)): return a + (b - a) * t
    return tuple(mix(x, y, t) for x, y in zip(a, b))


def add(a, b):
    if isinstance(a, (int, float)): return a + b
    return tuple(add(x, y) for x, y in zip(a, b))


class Seg:
    def __init__(self, n):
        s = next(x for x in TL["segments"] if x["seg"] == n)
        self.n, self.t0, self.dur = n, s["start"], s["dur"]; self.nf = int(round(s["dur"] * FPS))
        self.lines = [l for l in TL["lines"] if l["seg"] == n]

    def F(self, t):      # seconds into the segment -> frame (frame 1 = the segment's first frame)
        return 1 + t * FPS

    def cue(self, cid):  # absolute cue frame (0-based film frame) -> local frame
        e = next(e for e in CUES if e["id"] == cid); return 1 + e["f"] - self.t0 * FPS

    def line(self, lid):
        l = next(l for l in self.lines if l["id"] == lid); return self.F(l["start"] - self.t0), self.F(l["end"] - self.t0)


class Act:
    """Per-parameter tracks for one character (BB Rig or a toon2 Toon), baked to one key per frame."""
    def __init__(self, ch, bb=False):
        self.ch, self.bb = ch, bb
        st = dict(ch.state); st["loc"] = tuple(ch.root.location); st["rot_z"] = math.degrees(ch.root.rotation_euler.z)
        self.presets = BB_PRESETS if bb else ch.PRESETS
        for k in ("hands", "feet"):
            st[k] = self._tuple(k, st[k])
        self.base = st; self.base0 = dict(st); self.tr = {}; self.talks = []; self.blinks = []; self.over = []
        self.breathe = 0.012 if bb else 0.008; self.phase = random.random() * 6

    def _tuple(self, k, v):
        if k == "hands" and isinstance(v, str): return self.presets[v]
        if k == "feet" and v == "stand": return ((-0.34, 0, 0), (0.34, 0, 0)) if self.bb else ((-0.17, 0, 0), (0.17, 0, 0))
        return v

    def at(self, f, ease="smooth", **kw):
        """Pose reached at frame f (the move starts at the previous key of each parameter)."""
        for k, v in kw.items():
            if k in ("hands", "feet"): v = self._tuple(k, v)
            self.tr.setdefault(k, []).append((f, v, ease))
        return self

    def hold(self, f, *keys):
        """Key the current value of these parameters at f (so a later move starts here, not at the last key)."""
        for k in keys: self.tr.setdefault(k, []).append((f, self.value(k, f), "smooth"))
        return self

    def value(self, k, f):
        keys = sorted(self.tr.get(k, []), key=lambda x: x[0]); v0 = self.base.get(k)
        if not keys: return v0
        pts = ([(1, v0, "smooth")] if keys[0][0] > 1 else []) + keys
        if f <= pts[0][0]: return pts[0][1]
        for (fa, va, _), (fb, vb, e) in zip(pts, pts[1:]):
            if f < fb:
                if k not in NUMERIC or va is None or vb is None: return va
                if k == "rot_z": vb = va + ((vb - va + 180) % 360 - 180)   # turn the short way
                t = (f - fa) / max(fb - fa, 1e-6); return mix(va, vb, t if e == "lin" else smooth(t))
        return pts[-1][1]

    def talk(self, f0, f1, alt=("open",), rest=None, period=3.5):
        self.talks.append((f0, f1, alt, rest, period)); return self

    def blink(self, *fs):
        self.blinks += list(fs); return self

    def overlay(self, fn):
        """fn(f, state) -> state changes on top of the tracks (walk cycles, waves, laughs)."""
        self.over.append(fn); return self

    def state(self, f):
        st = {k: self.value(k, f) for k in set(self.base) | set(self.tr)}
        st = {k: v for k, v in st.items() if v is not None}
        if self.bb: st["squash"] = st.get("squash", 1.0) + self.breathe * math.sin(f / 24 * 2 * math.pi * 0.45 + self.phase)
        else: st["bob"] = st.get("bob", 0.0) + self.breathe * math.sin(f / 24 * 2 * math.pi * 0.45 + self.phase)
        for f0, f1, alt, rest, period in self.talks:
            if f0 <= f < f1:
                k = int((f - f0) / period)
                st["mouth"] = alt[k % len(alt)] if k % 2 == 0 else (rest or self.base.get("mouth", "smile"))
                if self.bb and st.get("happy"): st["happy"] = False
        for b in self.blinks:
            if b - 2 <= f <= b + 3:
                w = 1.0 - abs(f - b) / (3.0 if f > b else 2.0)
                st["lids"] = mix(st.get("lids", 0.2), 1.0, max(w, 0))
        for fn in self.over:
            st.update(fn(f, st) or {})
        return st

    def bake(self, nf):
        for f in range(1, nf + 1):
            self.ch.key(f, **self.state(f))
        snap_toggles()

    def shift(self, dx, dy):
        def sh(v): return (v[0] + dx, v[1] + dy, v[2])
        self.base["loc"] = sh(self.base["loc"])
        self.tr["loc"] = [(f, sh(v), e) for f, v, e in self.tr.get("loc", [])]
        if not self.tr["loc"]: del self.tr["loc"]

    def walk(self, f0, f1, p0, p1, stride=10, lift=0.12, face=None):
        """Feet alternate every `stride` frames from f0 (a foot lands on f0 + k*stride), root moves linearly."""
        if not any(kf <= f0 for kf, *_ in self.tr.get("loc", [])): self.base["loc"] = tuple(p0)    # starts here, no slide in
        self.at(f0, ease="lin", loc=p0).at(f1, ease="lin", loc=p1)
        if face is not None:
            if not any(kf <= f0 for kf, *_ in self.tr.get("rot_z", [])): self.base["rot_z"] = face
            self.at(f0, rot_z=face).at(f1, rot_z=face)
        sx = 0.34 if self.bb else 0.17; fy = -0.2 if self.bb else -0.1
        def ov(f, st):
            if not (f0 <= f <= f1): return {}
            ph = (f - f0) / stride; k = int(ph); u = ph - k; side = k % 2
            up = math.sin(u * math.pi)
            feet = [[-sx, 0.0, 0.0], [sx, 0.0, 0.0]]
            feet[side][1] = fy * (1 - 2 * u) * 0.6; feet[side][2] = lift * up
            feet[1 - side][1] = -fy * (1 - 2 * u) * 0.3
            ch = {"feet": tuple(map(tuple, feet))}
            if self.bb: ch["squash"] = st.get("squash", 1) + 0.03 * (1 - up) - 0.015
            else: ch["bob"] = st.get("bob", 0) + 0.025 * up
            ch["tilt"] = st.get("tilt", 0) + (3 if side else -3) * up
            return ch
        return self.overlay(ov)


def _sample(nf):
    return sorted(set([1, nf // 2, nf] + list(range(1, nf + 1, 12))))


def settle(acts, allow, nf):
    """Bake, then for every character that touches anything on any sampled frame, shift its whole path (XY) away
    from what it hit, in 5 cm steps up to 70 cm, until every sampled frame is clear. Returns {name: (dx, dy)}."""
    t0 = time.time()
    for a in acts: a.bake(nf)
    print(f"settled: baked {len(acts)} in {time.time() - t0:.0f}s", flush=True)
    frames = _sample(nf); moved = {}
    for a in acts:
        name = a.ch.root.name; t0 = time.time()
        hits = clearance.check(frames, allow=tuple(allow), only=name)
        print(f"settled: {name} first check {time.time() - t0:.0f}s, hits {[(f, x, y) for f, x, y, n in hits][:4]}", flush=True)
        if not hits: continue
        bpy.context.view_layer.update()
        me = Vector(a.base["loc"][:2]); away = Vector((0, 0))
        for f, x, y, n in hits:
            other = y if x == name else x
            o = bpy.data.objects.get(other)
            if o is None: continue
            c = o.matrix_world.translation.xy
            d = me - c
            if d.length > 1e-3: away += d.normalized() * n
        dirs = ([away.normalized()] if away.length > 1e-6 else []) + [Vector((math.cos(t), math.sin(t))) for t in [k * math.pi / 4 for k in range(8)]]
        ok = None; root = a.ch.root; bad = sorted({f for f, *_ in hits})
        for r in [0.05 * k for k in range(1, 15)]:
            for d in dirs[:5] if r > 0.35 else dirs:
                sh = d * r; root.delta_location = (sh.x, sh.y, 0)     # offset the whole baked path, no re-bake
                if not clearance.check(bad, allow=tuple(allow), only=name) and not clearance.check(frames, allow=tuple(allow), only=name):
                    ok = (round(sh.x, 2), round(sh.y, 2)); break
            if ok: break
        if not ok:
            root.delta_location = (0, 0, 0)
            if not a.bb:   # a background guest that cannot move cleanly keeps its clear staged pose (breathing only)
                a.base = dict(a.base0); a.tr = {}; a.talks = []; a.over = []; a.bake(nf)
                if not clearance.check(frames, allow=tuple(allow), only=name): ok = "kept still"
        moved[name] = ok or "UNRESOLVED"
    print("settled:", moved, flush=True)
    return moved


def snap_toggles():
    """Mouth / happy-eye scale keys must snap, not morph (bpy in background ignores the CONSTANT pref)."""
    for a in bpy.data.actions:
        for l in getattr(a, "layers", []):
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path != "scale": continue
                        vals = {round(k.co[1], 4) for k in fc.keyframe_points} - {0.0}
                        if len(vals) <= 1:
                            for k in fc.keyframe_points: k.interpolation = "CONSTANT"


class CamRig:
    def __init__(self):
        self.o = bpy.data.objects["cam"]; self.t = bpy.data.objects["cam_target"]; self.k = []

    def at(self, f, pos=None, look=None, lens=None, ease="smooth"):
        self.k.append((f, pos, look, lens, ease)); return self

    def bake(self, nf):
        base = (tuple(self.o.location), tuple(self.t.location), self.o.data.lens)
        tracks = {0: [], 1: [], 2: []}
        for f, pos, look, lens, ease in sorted(self.k, key=lambda x: x[0]):
            for i, v in enumerate((pos, look, lens)):
                if v is not None: tracks[i].append((f, v, ease))
        for f in range(1, nf + 1):
            out = []
            for i in range(3):
                v = base[i]; pf = None
                for kf, kv, ease in tracks[i]:
                    if f < kf:
                        if pf is not None:
                            t = (f - pf) / (kf - pf); v = mix(v, kv, t if ease == "lin" else smooth(t))
                        break
                    pf, v = kf, kv
                out.append(v)
            self.o.location, self.t.location = out[0], out[1]; self.o.data.lens = out[2]
            self.o.keyframe_insert("location", frame=f); self.t.keyframe_insert("location", frame=f)
            self.o.data.keyframe_insert("lens", frame=f)


def key_path(obj, nf, fn, scale_fn=None):
    """obj.location = fn(f) (world, obj unparented) on every frame; optional scale_fn(f) -> float."""
    for f in range(1, nf + 1):
        p = fn(f)
        if p is not None: obj.location = p; obj.keyframe_insert("location", frame=f)
        if scale_fn: s = scale_fn(f); obj.scale = (s, s, s); obj.keyframe_insert("scale", frame=f)


def world_of(obj, f):
    bpy.context.scene.frame_set(int(round(f))); return obj.matrix_world.translation.copy()


def hand_target(bb, world_pt):
    """A world point -> the hand's local coordinates (hands live in BB's rig space)."""
    bpy.context.view_layer.update(); par = bb.hands[0].parent
    return tuple(par.matrix_world.inverted() @ Vector(world_pt))


def small_coin(name):
    from toon2 import cone
    from model import mat
    c = cone(name, 0.032, 0.032, 0.008, (0, 0, -50), mat("coin_gold", (1.0, 0.72, 0.25), rough=0.2, metal=1.0), None, segs=16)
    return c


def drop_coin(name, nf, f_release, p_from, p_to, dur=7, spin=True):
    """A coin leaves p_from (callable(f) or point) at f_release and lands at p_to dur frames later (gravity arc)."""
    c = small_coin(name)
    pf = p_from if callable(p_from) else (lambda f, p=p_from: Vector(p))
    a = Vector(pf(f_release)); b = Vector(p_to)
    def pos(f):
        if f < f_release - 6: return Vector((0, 0, -50))
        if f < f_release: return pf(f)
        u = min((f - f_release) / dur, 1.0)
        return a.lerp(b, u) + Vector((0, 0, 0.12 * math.sin(u * math.pi) * (1 - u)))
    for f in range(1, nf + 1):
        c.location = pos(f); c.keyframe_insert("location", frame=f)
        if spin: c.rotation_euler = (0.4 + f * 0.5 if f >= f_release else 1.2, 0.3, 0); c.keyframe_insert("rotation_euler", frame=f)
    return c


def flake_fall(names=("snowflake",), speed=0.45, nf=144):
    """Snow: every flake falls slowly with its own sway; parked flakes re-enter at the top."""
    rnd = random.Random(11)
    for o in bpy.data.objects:
        if not any(o.name.startswith(n) for n in names): continue
        x0, y0, z0 = o.location; ph = rnd.uniform(0, 6.28); sp = speed * rnd.uniform(0.7, 1.3)
        for f in range(1, nf + 1, 2):
            z = z0 - sp * f / FPS
            while z < 0.1: z += 5.0
            o.location = (x0 + 0.06 * math.sin(f / 18 + ph), y0, z); o.keyframe_insert("location", frame=f)


def rain_fall(nf):
    """Rain: each streak re-drops every frame at a fresh random spot (24 fps streaks read as falling rain)."""
    rnd = random.Random(5)
    streaks = [o for o in bpy.data.objects if o.name.startswith("rainstreak")]
    for o in streaks:
        base = o.location.copy(); o.rotation_mode = "XYZ"
        for f in range(1, nf + 1):
            o.location = (base.x + rnd.uniform(-0.6, 0.6), base.y + rnd.uniform(-0.8, 0.8), base.z + rnd.uniform(-1.5, 1.5))
            o.keyframe_insert("location", frame=f)
        o.animation_data.action and [setattr(k, "interpolation", "CONSTANT") for fc in _fcurves(o) for k in fc.keyframe_points]


def _fcurves(o):
    a = o.animation_data.action
    if hasattr(a, "fcurves") and len(getattr(a, "fcurves", [])): return list(a.fcurves)
    out = []
    for l in getattr(a, "layers", []):
        for st in l.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out


def flame_burst(loc, f0, nf):
    from toon2 import sph
    import places as P
    m = P.emit("flame_fx", (1.0, 0.45, 0.08), 40)
    o = sph("flame_burst", 0.18, loc, (1, 1, 1.6), m, None, seg=16, rings=10)
    for f in range(1, nf + 1):
        u = (f - f0) / 14.0
        s = 0.0 if u < 0 or u > 1 else math.sin(u * math.pi) * (1.3 - 0.4 * u)
        o.scale = (s, s, s * 1.6); o.location = (loc[0], loc[1], loc[2] + 0.25 * max(u, 0) * (u <= 1))
        o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f)
    from sets import light
    l = light("flame_L", "POINT", (loc[0], loc[1], loc[2] + 0.4), 0, color=(1.0, 0.5, 0.15), size=0.2)
    for f in range(1, nf + 1):
        u = (f - f0) / 14.0; l.data.energy = 0 if u < 0 or u > 1 else 220 * math.sin(u * math.pi)
        l.data.keyframe_insert("energy", frame=f)
    return o


def red_bowl(name, parent, loc=(0, -0.05, 0.0)):
    from toon2 import cone
    from model import mat
    b = cone(name, 0.12, 0.16, 0.07, loc, mat("bowl_red", (0.65, 0.04, 0.03), rough=0.25, coat=0.6), parent)
    cone(name + "_noodle", 0.145, 0.145, 0.012, (0, 0, 0.065), mat("noodle", (0.95, 0.8, 0.45), rough=0.5), b)
    return b


# ------------------------------------------------------------------ the 20 segments
def run(N, g):
    sc = bpy.context.scene; S = Seg(N); nf = S.nf; F = S.F
    sc.frame_start, sc.frame_end = 1, nf
    random.seed(N)
    cam = CamRig(); acts = []; allow = ["coinfx*", "flame_burst", "bowlfx*", "rainstreak*", "snowflake*"]
    bb = g.get("bb"); bbA = Act(bb, bb=True) if bb is not None else None
    if bbA: acts.append(bbA); bbA.blink(F(1.6), F(4.1) if nf > F(4.1) else F(2.6))
    cpos, ctgt = Vector(cam.o.location), Vector(cam.t.location)

    def push(amount=0.12, lens_to=None, up=0.0):
        """Slow dolly toward the target (fraction of the distance) over the whole shot: never a dead hold."""
        p1 = cpos.lerp(ctgt, amount) + Vector((0, 0, up))
        cam.at(1, pos=tuple(cpos), look=tuple(ctgt)).at(nf, pos=tuple(p1), lens=lens_to, ease="lin")

    def toonA(t, blinks=(2.3,)):
        a = Act(t); a.blink(*[F(b) for b in blinks if F(b) < nf]); acts.append(a); return a

    if N == 1:       # tilt down from the crown, through the rain, to the market street
        zt, yt = g["tower_top"]()
        cam.at(1, look=(0.0, yt, zt * 0.86), lens=55).at(nf, look=(-0.6, 24.0, 5.0), lens=34)
        cam.at(1, pos=(0.0, -6.0, 1.6)).at(nf, pos=(0.3, -4.5, 1.9))
    elif N == 2:     # crane down past the lanterns to the cart; Pip waves, BB brings a bowl
        C_ = g["cart"]["root"]; W = g["W"]
        cam.at(1, pos=(1.4, -4.0, 8.5), look=(-1.6, 7.0, 1.6), lens=24).at(nf, pos=(1.6, 1.2, 2.0), look=W(C_, (0.2, -0.8, 1.15)), lens=26)
        pip = toonA(g["pip"], (1.5, 4.4))
        pip.at(F(0.8), hands="hold").at(F(1.6), hands="wave").overlay(
            lambda f, st: {"hands": (st["hands"][0], add(st["hands"][1], (0.08 * math.sin(f / 3), 0, 0)))} if f > F(1.6) else {})
        red_bowl("bowlfx_2", bb.hands[1], (0.0, -0.05, -0.02))
        bbA.at(F(1.0), hands="hold").at(F(3.0), rot_z=bbA.base["rot_z"] - 15, lean=-4).at(F(5.5), rot_z=bbA.base["rot_z"])
    elif N == 3:     # Pip tosses the noodles in a burst of flame; BB hands a bowl to grandma
        C_ = g["cart"]["root"]; W = g["W"]; pip = toonA(g["pip"], (2.0, 5.6)); gr = toonA(g["g"], (1.2, 4.0))
        fl = S.cue("market:wok:flame"); bw = S.cue("market:bowl:grandma")
        pot = bpy.data.objects["cart_pot"].matrix_world.translation
        flame_burst((pot.x, pot.y, pot.z + 0.25), fl, nf)
        pip.at(fl - 8, hands="hold", lean=4).at(fl, hands="up", brows=0.8, mouth="open").at(fl + 18, hands="front", lean=0, mouth="smile")
        p0, p1 = S.line("s03_pip"); pip.at(p0 - 14, hands="front").at(p0 - 4, hands="up").talk(p0, p1)
        bowl = red_bowl("bowlfx_3", bb.hands[1], (0.0, -0.05, -0.02))
        bbA.at(bw - 14, hands="hold").at(bw, hands=((-0.30, -0.6, 1.05), (0.35, -0.75, 1.1)), lean=6).at(bw + 16, hands="hold", lean=0)
        gr.at(bw - 6, hands="hold").at(bw + 2, hands="front").at(bw + 30, hands="hold")
        b0, b1 = S.line("s03_bb"); bbA.talk(b0, b1, alt=("open", "smile"))
        bbA.at(b0 - 4, rot_z=bbA.base["rot_z"] + 8)
        # the bowl moves from BB's hand to grandma's hand on the cue
        bpy.context.view_layer.update()
        hand_g = gr.ch.hands[1]
        def bowl_at(f):
            return None
        bowl.parent = None; bowl.matrix_parent_inverse.identity()
        settle(acts, allow, nf)
        for f in range(1, nf + 1):
            src = bb.hands[1] if f <= bw + 1 else hand_g
            p = world_of(src, f)
            bowl.location = (p.x, p.y, p.z - 0.04); bowl.keyframe_insert("location", frame=f)
        acts.clear(); push(0.10)
    elif N == 4:     # BB stops, looks up: the gold light in his eyes
        b0, b1 = S.line("s04_bb")
        bbA.at(F(0.6), gaze=(0.0, 0.0), lean=0).at(F(1.6), gaze=(0.01, 0.06), lean=-8).talk(b0, b1, alt=("open", "smile"))
        bbA.at(F(2.8), hands="down").at(F(3.5), hands=((-0.5, -0.4, 1.2), (0.55, -0.4, 1.25))).at(F(5.6), hands="down")
        bbA.base["gaze"] = (0.0, 0.0); bbA.base["lean"] = 0
        push(0.22)
    elif N == 5:     # attic: BB writes the label, drops the first coin
        jar = bpy.data.objects["jar"]; jw = jar.matrix_world.translation
        for o in bpy.data.objects:
            if o.name.startswith("jar") and "cork" in o.name: o.hide_render = True; o.hide_viewport = True
        w0, w1 = S.cue("attic:label:0"), S.cue("attic:label:1"); cf = S.cue("attic:coin:first")
        lab = hand_target(bb, (jw.x - 0.02, jw.y - 0.2, jw.z + 0.16)); top = hand_target(bb, (jw.x, jw.y - 0.02, jw.z + 0.52))
        from toon2 import capsule
        from model import mat
        capsule("bowlfx_pencil", (0, -0.05, 0.0), (0.0, -0.05, 0.18), 0.012, mat("pencil", (0.95, 0.75, 0.1), rough=0.5), bb.hands[1])
        L = bbA.base["hands"][0]
        bbA.at(w0 - 8, hands=(L, lab)).overlay(lambda f, st: {"hands": (st["hands"][0], add(st["hands"][1], (0.03 * math.sin(f * 1.3), 0, 0.012 * math.sin(f * 2.1))))} if w0 - 4 <= f <= w1 + 8 else {})
        bbA.at(w1 + 10, hands=(L, lab)).at(cf - 6, hands=(L, top)).at(cf + 12, hands=(L, top)).at(nf, hands=(L, add(top, (0.0, 0.1, -0.2))))
        bbA.at(cf + 2, mouth="open").at(cf + 10, mouth="smile", happy=True)
        bpy.data.objects["bowlfx_pencil"].hide_render = False
        settle(acts, allow, nf)
        drop_coin("coinfx_5", nf, cf - 7, lambda f: world_of(bb.hands[1], f) + Vector((0, -0.04, -0.06)), (jw.x, jw.y, jw.z + 0.05), dur=7)
        acts.clear()
        bp = Vector(bb.root.location) + Vector(bb.root.delta_location); mid = (bp + jw) / 2
        print("ATTIC jar", tuple(jw), "bb", tuple(bp), flush=True)
        cam.at(1, pos=(mid.x + 0.3, mid.y - 2.9, 1.3), look=(mid.x + 0.05, mid.y, 1.18), lens=24).at(nf, pos=(mid.x + 0.25, mid.y - 2.65, 1.28), look=(mid.x + 0.05, mid.y, 1.18), lens=24)
    elif N == 6:     # the round window at night: "wait for me"
        b0, b1 = S.line("s06_bb"); bbA.talk(b0, b1, alt=("open", "flat"), period=4)
        bbA.at(F(0.2), lids=0.3).at(F(1.6), lids=0.15, gaze=(0.02, 0.04)).at(nf, rot_z=bbA.base["rot_z"] + 6)
        fl = bpy.data.objects.get("bb_face_fill")
        if fl: fl.data.energy = 140
        cam.at(1, pos=tuple(cpos), look=tuple(ctgt + Vector((0, 0, 0.12))), lens=24).at(nf, pos=tuple(cpos.lerp(ctgt, 0.12)), look=tuple(ctgt + Vector((0, 0, 0.12))), lens=25, ease="lin")
    elif N in (7, 8, 9):   # the seasons: Pip offers noodles, BB says he's saving and drops a coin in the jar
        C_ = g["cart"]["root"]; W = g["W"]; pip = toonA(g["pip"], (1.8, 3.9))
        jar = bpy.data.objects["jar_counter"]; jw = jar.matrix_world.translation
        for o in bpy.data.objects:
            if o.name.startswith("jar_counter") and "cork" in o.name: o.hide_render = True
        key = {7: "rain", 8: "summer", 9: "winter"}[N]; cf = S.cue(f"seasons:coin:{key}")
        pl = [l["id"] for l in S.lines if l["role"] == "PIP"]; bl = [l["id"] for l in S.lines if l["role"] == "BB"]
        bowl = red_bowl("bowlfx_s", pip.ch.hands[1], (-0.18, -0.05, -0.02))
        if pl:
            p0, p1 = S.line(pl[0]); pip.at(p0 - 8, hands="hold").at(p0 + 4, hands="front", lean=6).talk(p0, p1).at(p1 + 14, hands="hold", lean=0)
        else:
            pip.at(F(0.6), hands="front", lean=5).at(F(2.6), hands="hold", lean=0)
        if bl:
            b0, b1 = S.line(bl[0]); bbA.talk(b0, b1, alt=("open", "smile"))
            bbA.at(b0, tilt=-8).at(b1, tilt=6).at(b1 + 10, tilt=0)
        top = hand_target(bb, (jw.x, jw.y, jw.z + 0.5)); R0 = bbA.base["hands"]; hi = 0 if N == 7 else 1
        HT = (top, R0[1]) if hi == 0 else (R0[0], top)
        bbA.at(cf - 14, hands=R0).at(cf - 4, hands=HT).at(cf + 10, hands=HT).at(cf + 26, hands=R0)
        settle(acts, allow, nf)
        drop_coin(f"coinfx_{N}", nf, cf - 6, lambda f: world_of(bb.hands[hi], f) + Vector((0, 0, -0.05)), (jw.x, jw.y, jw.z + 0.08 + {7: 0.1, 8: 0.16, 9: 0.24}[N]), dur=6)
        acts.clear()
        push(0.08)
    elif N == 10:    # the hotel: BB strolls in along the pavement (3/4 to us), stops at the red carpet, looks up
        steps = [S.cue(f"entrance:step:{k}") for k in range(5)]; rf = S.cue("entrance:revolving")
        p0 = (-2.5, -7.4, 0.0); p1 = (0.9, -6.0, 0.0); P_ = g["P"]
        ft = P_.face(p0[:2], (p1[0] + 3.4, p1[1] + 1.4)); fc = P_.face(p1[:2], tuple(cpos)[:2])
        dlt = (fc - ft + 180) % 360 - 180; face = ft + dlt * 0.5
        bbA.walk(steps[0] - 10, steps[-1], p0, p1, stride=10, face=face)
        bbA.at(steps[-1] + 10, rot_z=fc + 10, hands="hold", gaze=(0.0, 0.05), lean=-5)
        rev = bpy.data.objects.get("rev_wings")
        if rev:
            for f in range(1, nf + 1):
                rev.rotation_euler.z = math.radians(-45 * smooth((f - rf + 16) / 34.0)); rev.keyframe_insert("rotation_euler", frame=f)
        from sets import light
        light("bb_walk_fill", "AREA", (2.5, -9.8, 3.0), 1400, color=(1.0, 0.84, 0.64), size=3, target=(-0.6, -6.6, 1.0))
        cam.at(1, pos=tuple(cpos), look=(-1.2, -4.0, 1.7)).at(nf, pos=tuple(cpos + Vector((-0.4, 1.2, 0.15))), look=(-0.2, -3.2, 2.0))
        allow.append("rev_*")
    elif N == 11:    # the glass elevator rises: the tower's gold fins slide down past BB
        b0, b1 = S.line("s11_bb"); bbA.talk(b0, b1, alt=("open", "smile"))
        car = bpy.data.objects["elev_car"]; rise = 7.0; ding = S.cue("elevator:ding")
        from places import box, gold_mat
        for k in range(-6, 14):   # horizontal floor bands on the facade so the rise reads
            box(f"elev_band{k}", (40, 0.7, 0.18), (22.5, 1.35, k * 1.75), gold_mat(), None, bevel=0)
        for k in range(3):
            g0 = bpy.data.objects.get(f"elev_glass{k}")
            if g0: g0.visible_camera = False; g0.visible_shadow = False   # the glass must not shade BB's light
        fill = bpy.data.objects.get("bb_fill")
        if fill: fill.data.energy = 320; fill.data.size = 0.7
        from model import mat
        ce = bpy.data.objects.get("elev_ceiling")
        if ce: ce.data.materials[0] = mat("elev_ceil_dark", (0.05, 0.035, 0.025), rough=0.6)
        top = bpy.data.objects.get("elev_top")
        if top: top.data.energy = 35
        z0 = bb.root.location.z
        bbA.at(1, loc=tuple(bb.root.location), ease="lin").at(nf, loc=(bb.root.location.x, bb.root.location.y, z0 + rise), ease="lin")
        bbA.at(ding - 8, hands=bbA.base["hands"]).at(ding, hands="up", happy=True).at(nf, hands="up")
        for f in range(1, nf + 1):
            car.location.z = rise * (f - 1) / (nf - 1); car.keyframe_insert("location", frame=f)
            if fill: fill.location.z = 1.8 + rise * (f - 1) / (nf - 1); fill.keyframe_insert("location", frame=f)
        c0 = Vector((-3.9, -1.55, 1.45)); t0 = Vector((-0.25, -0.1, 1.3))
        cam.at(1, pos=tuple(c0), look=tuple(t0), lens=26, ease="lin").at(nf, pos=tuple(c0 + Vector((0.35, 0.25, rise + 0.1))), look=tuple(t0 + Vector((0, 0, rise))), lens=27, ease="lin")
    elif N == 12:    # the gold doors slide open behind him; BB takes in the Sky Lounge: "Wow..."
        doors = [bpy.data.objects[f"lng_elevdoor{s}"] for s in (-1, 1)]
        for s_, d in zip((-1, 1), doors):
            x0 = d.location.x
            for f in range(1, nf + 1):
                d.location.x = x0 + s_ * 0.72 * smooth((f - 1) / 20.0); d.keyframe_insert("location", frame=f)
        allow.append("lng_elevdoor*")
        r0 = bbA.base["rot_z"]
        bbA.base.update(hands=BB_PRESETS["down"], gaze=(-0.03, 0.02))
        bbA.at(F(0.5), hands="down").at(F(1.4), hands="out", lean=-5, gaze=(0.0, 0.04)).at(F(3.0), rot_z=r0 + 12, gaze=(0.04, 0.03)).at(nf, rot_z=r0 + 4)
        w0, w1 = S.line("s12_bb"); bbA.at(w0 - 2, mouth="open").at(w1 + 8, mouth="smile")
        cam.at(1, pos=tuple(cpos), look=tuple(ctgt), lens=20).at(nf, pos=tuple(cpos + Vector((-0.4, 0.35, 0.12))), look=tuple(ctgt + Vector((0, 0, 0.1))), lens=21)
    elif N == 13:    # BB waves hello; the guests turn away; a tiny dish is put down
        b0, b1 = S.line("s13_bb"); bbA.talk(b0, b1, alt=("open", "smile"))
        bbA.overlay(lambda f, st: {"hands": (st["hands"][0], add(st["hands"][1], (0.1 * math.sin(f / 2.5), 0, 0)))} if b0 <= f <= b1 + 6 else {})
        bbA.at(b1 + 2, hands="wave").at(b1 + 10, hands="hold", mouth="flat").at(nf, lids=0.35)
        BBp = bb.root.location
        for t in g.get("GUESTS", []):
            a = Act(t); acts.append(a); away = a.base["rot_z"]
            toward = g["P"].face(tuple(t.root.location)[:2], (BBp.x, BBp.y))
            d = (away - toward + 180) % 360 - 180
            a.base["rot_z"] = away - d * 0.55
            a.at(b1 - 6, rot_z=away - d * 0.55).at(b1 + 14, rot_z=away)
        dish = bpy.data.objects.get("tiny_dish"); df = S.cue("lounge:dish:tiny")
        if dish:
            z1 = dish.location.z
            for f in range(1, nf + 1):
                dish.location.z = z1 + 0.25 * (1 - smooth((f - df + 10) / 10.0)); dish.keyframe_insert("location", frame=f)
                dish.scale = (1, 1, 1) if f >= df - 12 else (0, 0, 0); dish.keyframe_insert("scale", frame=f)
        push(0.06)
    elif N == 14:    # BB laughs too loud; everyone stares
        b0, b1 = S.line("s14_bb")
        def laugh(f, st):
            if not (b0 <= f <= b1): return {}
            k = (f - b0) / 4.0
            return {"squash": st["squash"] + 0.05 * math.sin(k * math.pi), "lean": -10 + 3 * math.sin(k * math.pi),
                    "mouth": "open" if int(k) % 2 == 0 else "smile", "happy": int(k) % 2 == 1}
        bbA.overlay(laugh).at(b1 - 4, hands="up").at(b1 + 6, hands="hold", lean=0).at(nf, hands="hold", mouth="flat", lids=0.3)
        for t in g.get("GUESTS", []):
            a = Act(t); acts.append(a)
            a.at(1, head=(0, -10)).at(F(1.0), head=(0, -4))
        push(0.08)
    elif N == 15:    # alone in the gold room: two small steps back, the camera pulls away
        s0, s1 = S.cue("lounge:step:0"), S.cue("lounge:step:1")
        p = Vector(bb.root.location); back = (p - Vector(cam.o.location)); back.z = 0; back.normalize()
        p1 = p + back * 0.25; p2 = p + back * 0.5
        bbA.walk(s0 - 10, s0, tuple(p), tuple(p1), stride=10, lift=0.06).walk(s1 - 10, s1, tuple(p1), tuple(p2), stride=10, lift=0.06)
        bbA.at(F(1.0), lids=0.5).at(nf, lids=0.55, gaze=(0.0, -0.03))
        cam.at(1, pos=tuple(cpos), look=tuple(ctgt), lens=35).at(nf, pos=tuple(cpos + (cpos - ctgt).normalized() * 0.7 + Vector((0, 0, 0.3))), lens=28, ease="lin")
    elif N == 16:    # far below, the little light he knows: slow zoom down onto the cart
        c = bpy.data.objects["far_cart"].location if "far_cart" in bpy.data.objects else Vector((0, 0, 0))
        cam.at(1, lens=60).at(nf, lens=110, ease="lin")
    elif N == 17:    # the run back: down the wet street toward us, jar under his arm
        p1 = tuple(bb.root.location); p0 = (p1[0] - 0.2, p1[1] + 4.0, 0)
        face = bbA.base["rot_z"]
        bbA.walk(1, nf, p0, p1, stride=6, lift=0.22, face=face)
        bbA.overlay(lambda f, st: {"lean": 9 + 2 * math.sin(f / 3), "hands": (add(st["hands"][0], (0, 0.12 * math.sin(f * math.pi / 6), 0)), st["hands"][1])})
        cam.at(1, pos=tuple(cpos + Vector((0, 2.5, 0))), look=tuple(ctgt + Vector((0, 4.0, 0))), ease="lin").at(nf, pos=tuple(cpos), look=tuple(ctgt), ease="lin")
    elif N == 18:    # the reunion: BB slides onto the stool, pours his savings into Pip's tip box
        C_ = g["cart"]["root"]; W = g["W"]; pip = toonA(g["pip"], (1.4, 3.6))
        sit = S.cue("cart:stool:sit"); coins = [S.cue(f"cart:tipjar:{k}") for k in range(8)]
        p1 = tuple(bb.root.location); p0 = (p1[0] + 0.9, p1[1] - 0.8, 0)
        face = bbA.base["rot_z"]; bbA.base["crouch"] = 0.0
        bbA.walk(1, sit - 10, p0, p1, stride=8, face=face).at(sit - 10, crouch=0.0).at(sit, crouch=0.12, squash=0.95).at(sit + 6, squash=1.0)
        a0, a1 = S.line("s18_bb"); b0, b1 = S.line("s18_bb2"); p0_, p1_ = S.line("s18_pip")
        bbA.talk(a0, a1, alt=("open", "smile")).talk(b0, b1, alt=("open", "smile"))
        pip.talk(p0_, p1_).at(p0_ - 6, hands="up", brows=0.9).at(p1_ + 10, hands="hold")
        tip = g["cart"]["tip"]; bpy.context.view_layer.update(); tw = tip.matrix_world.translation
        jar_root = next(o for o in bpy.data.objects if o.name == "BB_jar")
        for o in jar_root.children_recursive:
            if "cork" in o.name: o.hide_render = True
        R0 = bbA.base["hands"]; over = hand_target(bb, (tw.x - 0.05, tw.y - 0.05, tw.z + 0.62))
        bbA.at(coins[0] - 14, hands=R0).at(coins[0] - 4, hands=(R0[0], over)).at(coins[-1] + 4, hands=(R0[0], over)).at(coins[-1] + 20, hands=R0)
        bbA.at(coins[0] - 4, happy=True).at(nf, happy=True)
        settle(acts, allow, nf)
        for k, cf in enumerate(coins):
            drop_coin(f"coinfx_18_{k}", nf, cf - 6, lambda f: world_of(jar_root, f) + Vector((0, 0, 0.3)), (tw.x, tw.y, tw.z + 0.19), dur=6)
        acts.clear(); push(0.07)
    elif N == 19:    # side by side in the snow: slurp, giggle
        pip = toonA(g["pip"], (1.2,))
        for who, h in ((bb, 1), (pip.ch, 1)): red_bowl(f"bowlfx_19{h}{who.root.name}", who.hands[h], (-0.12 if who is bb else -0.18, -0.05, -0.02))
        s_bb, s_pip = S.cue("cart:slurp:bb"), S.cue("cart:slurp:pip")
        H = bbA.base["hands"]
        bbA.at(s_bb - 6, hands=H).at(s_bb, hands=(add(H[0], (0, 0, 0.3)), add(H[1], (0, 0, 0.3))), lean=4).at(s_bb + 14, hands=H, lean=0)
        a0, a1 = S.line("s19_bb"); bbA.talk(a0, a1, alt=("open", "smile"))
        PH = pip.base["hands"]
        pip.at(s_pip - 6, hands=PH).at(s_pip, hands=(add(PH[0], (0, 0, 0.25)), add(PH[1], (0, 0, 0.25))), lean=5).at(s_pip + 14, hands=PH, lean=0)
        p0, p1 = S.line("s19_pip"); pip.talk(p0, p1, alt=("open", "smile"))
        push(0.08)
    elif N == 20:    # crane up from the warm cart past the lanterns to the cold gold tower
        zt, yt = g["tower_top"]()
        C_ = g["cart"]["root"]; W = g["W"]
        cam.at(1, pos=(2.4, 3.2, 1.5), look=W(C_, (0.0, -0.9, 1.1)), lens=24).at(F(1.6), pos=(2.4, 2.6, 2.6), look=W(C_, (0.0, -0.9, 1.0)))
        cam.at(nf, pos=(1.6, 1.0, 5.2), look=(-0.6, 40.0, 11.0), lens=22)

    settle(acts, allow, nf)
    if any(o.name.startswith("rainstreak") for o in bpy.data.objects): rain_fall(nf)
    if any(o.name.startswith("snowflake") for o in bpy.data.objects): flake_fall(nf=nf)
    if not cam.k: push(0.08)
    cam.bake(nf); snap_toggles()
    # no paper lantern right in front of the lens (it would fill the frame)
    rad = {1: 5.0, 20: 4.0}.get(N, 2.6); cps = []
    for f in range(1, nf + 1, 6): sc.frame_set(f); cps.append(cam.o.matrix_world.translation.copy())
    hid = 0
    for o in bpy.data.objects:
        if o.parent is not None and o.parent.name == "night_market" or (o.name.startswith("lan") and o.type == "EMPTY"):
            if not o.name.startswith("lan"): continue
            if min((o.matrix_world.translation - c).length for c in cps) < rad:
                for x in [o] + list(o.children_recursive): x.hide_render = True
                hid += 1
    print("lanterns cleared from the lens:", hid, flush=True)

    # gates: nobody passes through anything, BB never turns his back, on sampled frames
    frames = _sample(nf)
    hits = clearance.check(frames, allow=tuple(allow)); print(clearance.report(hits), flush=True)
    worst = 0
    bbr = bpy.data.objects.get("BB")
    if bbr:
        for f in frames:
            sc.frame_set(f)
            c = bpy.data.objects["cam"].matrix_world.translation; p = bbr.matrix_world.translation
            fwd = bbr.matrix_world.to_3x3() @ Vector((0, -1, 0)); to_c = c - p; to_c.z = 0; fwd.z = 0
            if to_c.length > 1e-3 and fwd.length > 1e-3: worst = max(worst, math.degrees(fwd.angle(to_c)))
        print(f"BB faces camera: worst {worst:.0f} deg", "OK" if worst < 75 else "<-- BACK TO CAMERA", flush=True)
    if os.environ.get("CHECK"): return

    w, h = map(int, os.environ.get("RES", "1280x536").split("x"))
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.render.use_persistent_data = True
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "AREA": o.visible_camera = False
    d = os.path.join(os.environ["OUT"], f"s{N:02d}"); os.makedirs(d, exist_ok=True)
    step = int(os.environ.get("STEP", "1"))
    fl = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else list(range(1, nf + 1, step))
    if os.environ.get("PROBE"): fl = [1, nf // 3, 2 * nf // 3, nf]
    for f in fl:
        p = os.path.join(d, f"f{f:04d}.png")
        if os.path.exists(p) and not os.environ.get("FORCE"): continue
        t = time.time(); sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); print(f"FRAME s{N:02d} {f}/{nf} {time.time() - t:.1f}s", flush=True)
