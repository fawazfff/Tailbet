"""No-pass-through check: characters must not intersect each other or solid props (tables, sofas, columns, carts).

check(frames) builds one world-space BVH per character (its whole hierarchy) and one per solid prop,
tests character-vs-character and character-vs-prop on every frame and returns the hits.
Contacts that are meant to happen (feet on the floor, held jar parented to a hand, sitting on a stool
listed in `allow`) are not counted. Use it before every still and every animated shot:
    import clearance; bad = clearance.check(range(1, 120)); assert not bad, clearance.report(bad)
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

GROUND = ("floor", "ground", "street", "cobble", "carpet", "rug", "city", "sky", "road", "puddle", "pave", "haze", "steam",
          "light", "lantern_str", "cable", "bulb", "glass_wall", "window")


def _desc(o):
    out = [o]
    for c in o.children: out += _desc(c)
    return out


def actors(names=None):
    """Character roots: empties with a '<name>_rig' child (toon2) or names given (e.g. 'BB')."""
    roots = []
    for o in bpy.data.objects:
        if o.parent is None and (any(c.name == o.name + "_rig" for c in o.children) or (names and o.name in names)):
            roots.append(o)
    return roots


def _bvh(objs, dg):
    verts, polys = [], []
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        if o.type not in ("MESH", "CURVE", "META", "FONT") or o.hide_render: continue
        ev = o.evaluated_get(dg)
        try: me = ev.to_mesh()
        except RuntimeError: continue
        if me is None: continue
        mw, base = ev.matrix_world, len(verts)
        for v in me.vertices:
            w = mw @ v.co; verts.append(w)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        polys += [[base + i for i in p.vertices] for p in me.polygons]
        ev.to_mesh_clear()
    if not polys: return None, None
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0), (lo, hi)


def _quick_box(root):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3); any_ = False
    for o in _desc(root):
        if o.type not in ("MESH", "CURVE", "META", "FONT") or o.hide_render: continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w)); any_ = True
    return (lo, hi) if any_ else None


_PROP_BOX = {}
_PROP_CACHE = {}   # static props: one BVH per (frame, object); call clear_cache() if props move


def clear_cache():
    _PROP_CACHE.clear(); _PROP_BOX.clear()


def _boxes_meet(a, b, pad=0.0):
    return all(a[0][i] - pad <= b[1][i] and b[0][i] - pad <= a[1][i] for i in range(3))


def check(frames=None, names=("BB",), allow=(), min_tris=3, only=None):
    """Return [(frame, a, b, n_tri_pairs)]. allow = pairs or single prop names that may touch."""
    sc = bpy.context.scene
    frames = list(frames) if frames is not None else [sc.frame_current]
    roots = actors(names)
    focus = {only} if only else None
    mine = {o.name for r in roots for o in _desc(r)}
    props = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in mine and not o.hide_render
             and not any(g in o.name.lower() for g in GROUND) and o.name not in allow
             and not any(isinstance(x, str) and x.endswith("*") and o.name.startswith(x[:-1]) for x in allow)]
    hits = []
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        if focus:   # cheap world bounding boxes first: only build meshes for actors that could touch the focus one
            bx = {r.name: _quick_box(r) for r in roots}
            fb = bx.get(only)
            near = [r for r in roots if r.name == only or (fb and bx[r.name] and _boxes_meet(fb, bx[r.name], 0.05))]
        else:
            near = roots
        A = [(r.name, *_bvh(_desc(r), dg)) for r in near]
        A = [a for a in A if a[1]]
        for i in range(len(A)):
            for j in range(i + 1, len(A)):
                if (A[i][0], A[j][0]) in allow: continue
                if focus and not ({A[i][0], A[j][0]} & focus): continue
                if _boxes_meet(A[i][2], A[j][2]):
                    n = len(A[i][1].overlap(A[j][1]))
                    if n >= min_tris: hits.append((f, A[i][0], A[j][0], n))
        for p in props:
            if focus and A:
                qb = _PROP_BOX.get(p.name)
                if qb is None:
                    qb = _quick_box(p) or ((Vector((1e9,) * 3)), Vector((1e9,) * 3)); _PROP_BOX[p.name] = qb
                if not any(_boxes_meet(a[2], qb, 0.1) for a in A if a[0] in focus): continue
            pb, pbox = None, None
            for name, t, box in A:
                if (name, p.name) in allow or (focus and name not in focus): continue
                if pbox is None:
                    key = (f, p.name)
                    if key not in _PROP_CACHE: _PROP_CACHE[key] = _bvh([p], dg)
                    pb, pbox = _PROP_CACHE[key]
                    if pb is None: break
                if _boxes_meet(box, pbox):
                    n = len(t.overlap(pb))
                    if n >= min_tris: hits.append((f, name, p.name, n))
    return hits


def report(hits):
    if not hits: return "clearance OK: nobody passes through anybody or anything"
    return "\n".join(f"frame {f}: {a} passes through {b} ({n} triangle pairs)" for f, a, b, n in hits)


def resolve(names=("BB",), allow=(), step=0.1, reach=1.5):
    """Nudge every character that passes through something to the nearest clear spot (XY only, rings of
    `step` m out to `reach`). Returns {name: (old_xy, new_xy)} and leaves the rest of the pose alone."""
    import math
    moved = {}
    for r in actors(names):
        if not check(names=names, allow=allow, only=r.name): continue
        x0, y0 = r.location.x, r.location.y; ok = False
        k = 1
        while k * step <= reach and not ok:
            for a in range(0, 360, 20):
                r.location.x = x0 + k * step * math.cos(math.radians(a))
                r.location.y = y0 + k * step * math.sin(math.radians(a))
                bpy.context.view_layer.update()
                if not check(names=names, allow=allow, only=r.name): ok = True; break
            k += 1
        if not ok: r.location.x, r.location.y = x0, y0
        moved[r.name] = ((round(x0, 2), round(y0, 2)), (round(r.location.x, 2), round(r.location.y, 2)) if ok else None)
    return moved
