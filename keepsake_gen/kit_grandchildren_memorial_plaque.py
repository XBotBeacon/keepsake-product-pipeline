"""Niche kit (2026-12, MODEL_QUEUE row 79): grandparent memorial plaque from the grandchildren.

Concept: 09_Ideabook/image_queue/out/concept/grandchildren-memorial-plaque/main.png - a raised walnut heart on a
birch back (heart-topped, straight sides down to a flat bottom), engraved with the grandparent's name and years; a
rounded birch strip across the lower part reading "Forever loved by his grandchildren / Emma - Noah - Lily - Jack";
the walnut heart's tip shows below the strip; it stands on two slot-in birch feet. Concept about 190 x 170 mm.
build_priority_61 row 7: BUILD-AT-PRICE $79 (ALL CAPS), market $31-85 wood memorial signs, ceiling $85.

Distinct from married-years-memorial / memorial-ornament / memorial-candle-block / grandparents-brag-board (top level
of 05_3D_Models checked): none is a standing heart plaque that lists the grandchildren.

Parts (5 laser pieces, 4 part files, 2 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  back    Baltic birch 3 mm, 190 x 158 / 173 / 188.5 (1 / 2 / 3 names lines; cut per order): heart lobes on top, a 120 mm wide straight lower body to a flat bottom, two cross-lap
          slots up from the bottom edge. Cut only (standard part).
  heart   Walnut 3.2 mm heart 166 x 135 (raised, not engraved fill): NAME + YEARS engraved (per order).
  strip   Baltic birch 3 mm, 180 wide, R6; height 47.7 / 62.9 / 78.1 mm for 1 / 2 / 3 grandchildren lines:
          FOREVER LOVED BY / HIS GRANDCHILDREN (his / her / their) + the names, dot-separated (per order).
  foot x2 Baltic birch 3 mm low arched feet 66 x 22, cross-lap onto the back (slot-in, no glue). Standard part.
Bought: glue sachet, 4 felt dots (under the feet).

Lettering: Outfit SemiBold capitals set glyph by glyph by award_plaque_common (per-glyph emboldening to >= 2 mm
strokes, condensed 0.8 with A/M/W/4/8 kept wider, 1.7 mm letter gaps), measured on every build with min_stroke and
kit_drive_safe_keychain.min_gap. Separators between names are drawn 3.4 mm dots (3.2 mm clear each side): they
read like the concept's dashes but save ~5 mm per name, so four names fit one line.

World: x centred, back's front face at y = 0 (front toward -Y), table at z = 0, mm.

    python run_kits.py grandchildren-memorial-plaque
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python blender_build.py -- --no-render grandchildren-memorial-plaque
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python kit_grandchildren_memorial_plaque.py -- --samples 64 grandchildren-memorial-plaque
    python kit_grandchildren_memorial_plaque.py --cost
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

SLUG = "grandchildren-memorial-plaque"


# ================================================================== Blender side
def _blender_main():
    import bpy
    import bmesh
    from mathutils import Vector
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        sc = bpy.context.scene
        if "--samples" in sys.argv:
            sc.cycles.samples = int(sys.argv[sys.argv.index("--samples") + 1])
        root = bpy.data.objects[slug]
        # photo-matched woods: pale birch, rich figured walnut (the concept photo); same post step as orchestra-senior-plaque
        wal = BB.wood("gmp_walnut", (0.135, 0.050, 0.020), (0.052, 0.017, 0.006), scale=2.0, rough=0.5, coat=0.10)
        bir = BB.wood("gmp_birch", (0.80, 0.64, 0.44), (0.72, 0.56, 0.37), scale=1.2, rough=0.6)
        for m in ():                          # grain stays horizontal (the concept photo)
            for nd in m.node_tree.nodes:
                if nd.type == "MAPPING":
                    nd.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(90))
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                m = s.material
                if not m:
                    continue
                base = m.name.split(".")[0]
                if base == "walnut":
                    s.material = wal
                elif base == "birch":
                    s.material = bir
                elif m.name.startswith("engrave_burn") or m.name.startswith("eng_"):
                    b = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
                    if b is not None:
                        b.inputs["Base Color"].default_value = (0.040, 0.014, 0.005, 1)
                        b.inputs["Roughness"].default_value = 0.9
        bpy.context.view_layer.update()
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        for nm in ("_backdrop", "_table", "_wall", "_window"):
            ob = bpy.data.objects.get(nm)
            if ob is not None:
                bpy.data.objects.remove(ob)

        def slab(name, size, loc, mat):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
            me2 = bpy.data.meshes.new(name)
            bm.to_mesh(me2)
            bm.free()
            o2 = bpy.data.objects.new(name, me2)
            sc.collection.objects.link(o2)
            o2.location = Vector(loc)
            o2.data.materials.append(mat)
            return o2
        z0 = lo.z
        top = BB.wood("gmp_shelf", (0.50, 0.32, 0.16), (0.34, 0.20, 0.09), scale=1.0, rough=0.5, coat=0.08)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.20, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("gmp_wall", (0.80, 0.78, 0.73), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.6), (0.0, hi.y + 0.03, z0 + 0.7), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 30.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.86)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.9, lo.y - 0.6, z0 + 0.8)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.12)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, z0 + (hi.z - z0) * 0.48))
        az, el = math.radians(-24), math.radians(12)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.z - z0) * 1.30
        dist = span * 0.5 / (cam.data.sensor_width * (1024 / 1536) / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = 1536, 1024
        sc.view_settings.exposure = -0.35
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry on the CPU
            print("GPU render failed, CPU fallback:", e, flush=True)
            sc.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        bf = os.path.join(out, f"{slug}.blend")
        try:                                  # OneDrive can lock the .blend1 version backup
            bpy.ops.wm.save_as_mainfile(filepath=bf, compress=True)
        except RuntimeError as e:
            print("blend save warning:", e, flush=True)
        if os.path.exists(bf + "@"):
            os.replace(bf + "@", bf)
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (lettering + measuring + Ponoko cost rows; registers no product)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ personalisation defaults (concept, ALL CAPS)
NAME = "WALTER J. HAYES"
YEARS = "1941 - 2026"
PRONOUN = "his"
GRANDCHILDREN = ["Emma", "Noah", "Lily", "Jack"]
PRONOUNS = ("his", "her", "their")
MAX_NAMES, MAX_NAME_LEN = 8, 12
NAME_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ .'-"
YEAR_CHARS = "0123456789 -"

# ------------------------------------------------------------------ materials + sizes (mm)
MB, MW = "birch_3", "walnut_3"
TB, TW = (model.MATERIALS[m]["t"] for m in (MB, MW))
TS = TB
MODE = "cond"
CAP_NAME = (11.0, 10.5, 10.0)           # heart name: 11 mm caps, a long name steps down, never below 10 mm
CAP_YEARS = 10.0
CAP_LINE = 10.0                          # strip lines (10 mm: E/B/S/8 keep >= 1.5 mm gaps at 2 mm strokes)
LINE_GAP = 3.5                           # tagline line gap (two near-equal lines bill as one box: no dearer, 2 mm lower)
NAME_GAP = 5.2                           # between grandchildren lines (> 4 mm ink gap: each bills as its own box)
GROUP_GAP = 5.2                          # tagline -> names (> 4 mm: names bill as their own box)
STRIP_M = 4.5                            # text block to strip top / bottom edge
SW, SR = 180.0, 6.0                      # strip width, corner radius
TEXT_W = SW - 2 * 5.5                    # 169 mm usable line width
MAX_NAME_LINES = 3
DOT_D, DOT_CLEAR = 3.4, 3.2              # name separator dot diameter, clear space each side

HEART_W, HEART_SY = 166.0, 0.90          # walnut heart width; parametric heart squashed 0.90 vertically
HEART_TIP = 41.5                         # heart tip height above the table
BORDER = 12.0                            # birch border round the heart (back = heart + 12 mm)
FOOT_X, FOOT_D, FOOT_H = 45.0, 66.0, 22.0
FOOT_FRONT = 38.0                        # foot reach in front of the back's front face
LAP_Z = FOOT_H / 2                       # cross-lap meets here
STRIP_BOT_MIN = FOOT_H + 4.0             # tallest strip still clears the feet by 4 mm
STRIP_TOP = STRIP_BOT_MIN + 2 * STRIP_M + CAP_LINE * (2 + MAX_NAME_LINES) + LINE_GAP + GROUP_GAP \
    + NAME_GAP * (MAX_NAME_LINES - 1)
YEARS_BASE = STRIP_TOP + 6.0
NAME_BASE = YEARS_BASE + CAP_YEARS + 7.5
PANEL_HW0, PANEL_HW1, PANEL_Z1 = 60.0, 60.0, 80.0    # back's lower body (behind the strip, between the feet)
HEART_EDGE = 4.0                         # heart engraving stays 4 mm inside the walnut edge
EDGE = 3.0                               # strip engraving stays 3 mm inside the strip edge

PRICE = 79                               # 1-4 grandchildren
PRICE_XL = 85                            # 5-8 grandchildren (more engraving)
XL_FROM = 5
GLUE, FELT = 0.30, 0.20                  # ESTIMATES: wood-glue sachet, 4 felt dots under the feet
PACK = 1.90                              # ESTIMATE: ~230 x 230 flat kraft mailer + stiffener + printed card
HW_COST = GLUE + FELT
EXTRAS = (round(HW_COST + PACK, 2), "glue sachet, 4 felt dots, 230 x 230 flat mailer + stiffener + card")
PONOKO_MIN = 50.0


def price_for(n_names):
    return PRICE if n_names < XL_FROM else PRICE_XL


def fab_max(price):
    """Largest laser cost per kit (batch 10, floor not binding) that keeps >= 50% margin at `price`."""
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


FAB_MAX = fab_max(PRICE)

LONG = dict(name="MARGARET A. REYES", years="1938 - 2026", pronoun="her",
            grandchildren=["Charlotte", "Benjamin", "Olivia", "Alexander", "Sophia", "Liam"])
MAX8 = dict(name=NAME, years=YEARS, pronoun="their",
            grandchildren=["Emma", "Noah", "Lily", "Jack", "Ava", "Leo", "Mia", "Owen"])


# ------------------------------------------------------------------ measuring
def min_stroke(g):
    return A.min_stroke(g)


def min_web(shape):
    return A.min_web(shape)


def min_gap(g):
    """kit_drive_safe_keychain.min_gap (imported lazily: that module registers a product on import)."""
    import kit_drive_safe_keychain as DS
    return DS.min_gap(g)


# ------------------------------------------------------------------ outlines
def heart_shape():
    h = G.heart(0.0, 0.0, HEART_W, res=240)
    h = affinity.scale(h, 1.0, HEART_SY, origin=(0, 0))
    return affinity.translate(h, 0.0, HEART_TIP - h.bounds[1]).simplify(0.02)


def drop(k):
    """How far the heart / strip / back top sit lower when the names take k < 3 lines (the strip's bottom edge then
    stays 4 mm above the feet, as in the concept). The back is cut per order for this."""
    return (MAX_NAME_LINES - k) * (CAP_LINE + NAME_GAP)


def back_shape(k=MAX_NAME_LINES):
    """Heart + 12 mm border, a narrower straight-sided lower body down to a flat bottom (behind the strip and between
    the feet, as in the concept), concave corners filleted R14, two cross-lap slots up from the bottom edge."""
    dz = drop(k)
    top = affinity.translate(heart_shape().buffer(BORDER, quad_segs=24), 0.0, -dz)
    z1 = PANEL_Z1 - dz
    body = Polygon([(-PANEL_HW0, -1.0), (PANEL_HW0, -1.0), (PANEL_HW1, z1), (-PANEL_HW1, z1)])
    g = unary_union([top, body]).buffer(14.0, quad_segs=24).buffer(-14.0, quad_segs=24)
    g = g.intersection(box(-200, 0.0, 200, 400)).buffer(-2.0, join_style=1).buffer(2.0, join_style=1)
    w = TB + SLOT_CLEARANCE
    slots = unary_union([box(s * FOOT_X - w / 2, -1.0, s * FOOT_X + w / 2, LAP_Z) for s in (-1, 1)])
    return g.difference(slots).simplify(0.02)


def foot_shape():
    """Low arched foot in its own plane: u = 0 at the front tip, slot down from the top where the back passes."""
    D, H = FOOT_D, FOOT_H
    s = unary_union([G.rect(D, 5.0), G.rect(D, H).intersection(G.ellipse(D / 2, 0.0, D / 2 + 3.0, H * 1.05, res=96))])
    s = s.buffer(-1.0, join_style=1).buffer(1.0, join_style=1)
    u0 = FOOT_FRONT - SLOT_CLEARANCE / 2
    return s.difference(box(u0, LAP_Z, u0 + TB + SLOT_CLEARANCE, H + 5)).simplify(0.02)


def strip_h(k):
    return 2 * STRIP_M + CAP_LINE * (2 + k) + LINE_GAP + GROUP_GAP + NAME_GAP * (k - 1)


def strip_shape(k):
    h = strip_h(k)
    return G.rrect(SW, h, SR, -SW / 2, STRIP_TOP - h, res=12)


# ------------------------------------------------------------------ lettering
def _clean(s, chars, what):
    s = A.norm(s)
    bad = sorted({c for c in s if c not in chars})
    if bad:
        raise ValueError(f"{what}: character(s) {''.join(bad)!r} not offered")
    return s


def line(s, cap, cx, base):
    """Centred line of bold capitals (award_plaque_common, condensed); returns (geometry, width)."""
    pieces, w = A.run(s, cap, MODE)
    return affinity.translate(unary_union([g for _, g, _ in pieces]), cx - w / 2, base), w


def names_run(names, cap=CAP_LINE):
    """Names joined by drawn dots; (geometry from x = 0 at baseline 0, width)."""
    out, x = [], 0.0
    for i, n in enumerate(names):
        pieces, w = A.run(n, cap, MODE)
        if i:
            out.append(Point(x + DOT_CLEAR + DOT_D / 2, cap * 0.5).buffer(DOT_D / 2, quad_segs=12))
            x += 2 * DOT_CLEAR + DOT_D
        out.append(affinity.translate(unary_union([g for _, g, _ in pieces]), x, 0.0))
        x += w
    return unary_union(out), x


def wrap_names(names):
    """Fewest lines (1-3) where every line fits TEXT_W; within that count, the most balanced contiguous split."""
    n = len(names)
    widths = {}

    def W(i, j):
        if (i, j) not in widths:
            widths[(i, j)] = names_run(names[i:j])[1]
        return widths[(i, j)]
    for k in range(1, MAX_NAME_LINES + 1):
        if k > n:
            break
        best = None
        cuts = [()] if k == 1 else ([(a,) for a in range(1, n)] if k == 2 else
                                    [(a, b) for a in range(1, n) for b in range(a + 1, n)])
        for c in cuts:
            b = (0,) + c + (n,)
            ws = [W(b[i], b[i + 1]) for i in range(k)]
            if max(ws) <= TEXT_W + 1e-6 and (best is None or max(ws) < best[0]):
                best = (max(ws), [names[b[i]:b[i + 1]] for i in range(k)])
        if best:
            return best[1]
    raise ValueError(f"grandchildren names do not fit {MAX_NAME_LINES} lines of {TEXT_W:.0f} mm at "
                     f"{CAP_LINE} mm caps -> NEEDS_REVIEW (shorten names, e.g. use nicknames)")


def parse_names(grandchildren):
    if isinstance(grandchildren, str):
        import re
        grandchildren = [t for t in re.split(r"\s*[,;/]\s*|\s+-\s+", grandchildren) if t.strip()]
    names = [_clean(n, NAME_CHARS, "grandchild name") for n in (grandchildren or [])]
    names = [n for n in names if n]
    if not names:
        raise ValueError("at least one grandchild name is required")
    if len(names) > MAX_NAMES:
        raise ValueError(f"{len(names)} names; at most {MAX_NAMES}")
    for n in names:
        if len(n) > MAX_NAME_LEN:
            raise ValueError(f"name {n!r} is over {MAX_NAME_LEN} characters")
    return names


def heart_text(name=NAME, years=YEARS):
    s = _clean(name, NAME_CHARS, "name")
    y = _clean(years, YEAR_CHARS, "years")
    if not s or not y:
        raise ValueError("name and years are required")
    safe = heart_shape().buffer(-HEART_EDGE)
    gy, _ = line(y, CAP_YEARS, 0.0, YEARS_BASE)
    if not safe.contains(gy):
        raise ValueError(f"years '{y}' too wide for the heart -> NEEDS_REVIEW")
    for cap in CAP_NAME:
        gn, _ = line(s, cap, 0.0, NAME_BASE + (CAP_NAME[0] - cap) / 2)
        if safe.contains(gn):
            return unary_union([gn, gy]), cap
    raise ValueError(f"name '{s}' does not fit the heart at {CAP_NAME[-1]} mm caps (about 17 characters) "
                     f"-> NEEDS_REVIEW")


def strip_text(pronoun=PRONOUN, grandchildren=GRANDCHILDREN):
    p = (pronoun or PRONOUN).strip().lower()
    if p not in PRONOUNS:
        raise ValueError(f"pronoun must be one of {', '.join(PRONOUNS)}")
    names = parse_names(grandchildren)
    rows = wrap_names(names)
    k = len(rows)
    z = STRIP_TOP - STRIP_M - CAP_LINE
    geo = []
    for t in ("FOREVER LOVED BY", f"{p.upper()} GRANDCHILDREN"):
        g, w = line(t, CAP_LINE, 0.0, z)
        geo.append(g)
        z -= CAP_LINE + LINE_GAP
    z -= GROUP_GAP - LINE_GAP
    for r in rows:
        g, w = names_run(r)
        geo.append(affinity.translate(g, -w / 2, z))
        z -= CAP_LINE + NAME_GAP
    eng = unary_union(geo)
    if not strip_shape(k).buffer(-EDGE).contains(eng):
        raise ValueError("strip text runs into the strip edge")
    return eng, k, rows


# ------------------------------------------------------------------ parts
UP = (90, 0, 0)


def foot_pose(s):
    """Foot standing in the YZ plane at x = s * FOOT_X, u = 0 at the front tip (y = -FOOT_FRONT)."""
    return Pose((s * FOOT_X - TB / 2, -FOOT_FRONT, 0.0), (90, 0, 90))


def parts(name=NAME, years=YEARS, pronoun=PRONOUN, grandchildren=GRANDCHILDREN):
    heng, ncap = heart_text(name, years)
    seng, k, rows = strip_text(pronoun, grandchildren)
    dz = drop(k)
    heng, seng = (affinity.translate(g, 0.0, -dz) for g in (heng, seng))
    back = Part("back", MB, back_shape(k), poses=[Pose((0.0, TB, 0.0), UP)],
                note=f"Baltic birch 3 mm back (heart top, flat bottom), two cross-lap slots for the feet. Cut only; "
                     f"its height follows the number of grandchildren lines ({k} here).")
    heart = Part("heart", MW, affinity.translate(heart_shape(), 0.0, -dz), engrave=heng, poses=[Pose((0.0, 0.0, 0.0), UP)],
                 note="Walnut 3.2 mm heart, name + years engraved (per order). Glued on the back, 12 mm birch border "
                      "showing round the top.")
    strip = Part("strip", MB, affinity.translate(strip_shape(k), 0.0, -dz), engrave=seng, poses=[Pose((0.0, -TW, 0.0), UP)],
                 note=f"Baltic birch 3 mm strip ({strip_h(k):.0f} mm tall for {k} grandchildren line(s)), engraved "
                      f"(per order). Glued across the heart, its top edge {STRIP_TOP - HEART_TIP:.0f} mm above the "
                      f"heart tip.")
    foot = Part("foot", MB, foot_shape(), poses=[foot_pose(-1), foot_pose(1)],
                note="Baltic birch 3 mm x2: low arched foot, slot down from the top; cross-laps onto the back's slots.")
    return [back, heart, strip, foot], dict(name_cap=ncap, name_lines=k, rows=rows)


def build(name=NAME, years=YEARS, pronoun=PRONOUN, grandchildren=GRANDCHILDREN):
    """Per-order builder (personalize.py). Raises ValueError -> NEEDS_REVIEW (fit, characters, budget)."""
    ps, info = parts(name, years, pronoun, grandchildren)
    v = A.fab(ps)
    price = price_for(len(parse_names(grandchildren)))
    if v > fab_max(price) + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${fab_max(price):.2f} budget (50% margin at ${price}) -> NEEDS_REVIEW")
    return ps


def checks(ps):
    back, heart, strip, foot = ps
    return dict(heart_stroke=min_stroke(heart.engrave), heart_gap=min_gap(heart.engrave),
                strip_stroke=min_stroke(strip.engrave), strip_gap=min_gap(strip.engrave),
                web=min(min_web(back.shape), min_web(foot.shape), min_web(strip.shape), min_web(heart.shape)))


def unit_cost(ps, n, price=PRICE):
    v = A.fab(ps)
    fab = max(v * n, PONOKO_MIN) / n
    return fab + EXTRAS[0] + price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1], v


def _components():
    return [Component("felt_dot", "cyl", (4.0, 1.0), "black_metal",
                      [Pose((s * FOOT_X, y, -1.0)) for s in (-1, 1) for y in (-FOOT_FRONT + 8, FOOT_D - FOOT_FRONT - 8)],
                      note="included: 4 felt dots under the feet")]


HEAD = """Niche kit (2026-12, MODEL_QUEUE row 79): grandparent memorial plaque from the grandchildren (build_priority_61 #7, BUILD-AT-PRICE $79 ALL CAPS; market $31-85 wood memorial signs, ceiling $85). Concept: `09_Ideabook/image_queue/out/concept/grandchildren-memorial-plaque/main.png`.

Design: a raised walnut 3.2 mm heart (name + years engraved) on a Baltic birch 3 mm back (heart lobes on top, flat bottom), a birch strip across the lower heart engraved FOREVER LOVED BY / HIS GRANDCHILDREN and the grandchildren's names (dot-separated, 1-3 balanced lines), standing on two slot-in birch feet. ALL CAPS, Outfit SemiBold, strokes >= 2 mm, gaps >= 1.5 mm. Everything on ONE Ponoko order (vendors {"*": "Ponoko"}); costing.py Pololu-route rates used as the Ponoko proxy, Ponoko $50 floor applied. Indoor use (raw wood)."""


@product
def grandchildren_memorial_plaque(name=NAME, years=YEARS, pronoun=PRONOUN, grandchildren=GRANDCHILDREN):
    ps, info = parts(name, years, pronoun, grandchildren)
    back = ps[0]
    bw = back.shape.bounds[2] - back.shape.bounds[0]
    bh = back.shape.bounds[3]
    prod = Product(
        SLUG, "Grandchildren Memorial Plaque", PRICE, "memorial",
        f"Grandparent memorial plaque, {bw:.0f} x {bh:.0f} mm ({bw / 25.4:.1f} x {bh / 25.4:.1f} in), "
        f"{FOOT_D:.0f} mm deep on its feet: a raised walnut heart engraved \"{A.norm(name)}\" / \"{A.norm(years)}\" "
        f"on a birch back, a birch strip engraved \"FOREVER LOVED BY {pronoun.upper()} GRANDCHILDREN\" and the "
        f"grandchildren's names, standing on two slot-in birch feet.",
        ps, components=_components(), camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["1 x wood-glue sachet, ~3 ml", "4 x felt dots 8 mm (under the feet)", "Printed card: assembly steps"],
        assembly=[
            f"Lay the birch back flat, front up. Glue the walnut heart on: centred, {BORDER:.0f} mm of birch showing "
            "round the top (thin dots of glue, 3 mm from the edges).",
            f"Glue the strip across the heart: centred left to right, its top edge {STRIP_TOP - HEART_TIP:.0f} mm "
            "above the heart's tip (the card shows it full size). Glue only where the strip lies on the walnut.",
            "Wipe off squeeze-out with a damp cloth and leave it flat under a book for 30 minutes.",
            "Stick a felt dot under each end of both feet. Stand the back up and push its two bottom slots down over "
            "the slots in the feet until the bottom edges meet (longer end of each foot to the front). Indoor use.",
        ],
        sample_text=f"{A.norm(name)} / {A.norm(years)} / FOREVER LOVED BY {pronoun.upper()} GRANDCHILDREN / "
                    + " . ".join(n.upper() for n in grandchildren),
        personalization=f"Name (11 mm caps, steps down to 10 mm; about 17 characters), years (10 mm, e.g. 1941 - "
                        f"2026), his / her / their, and 1-{MAX_NAMES} grandchildren's names (up to {MAX_NAME_LEN} "
                        f"characters each, 10 mm caps, wrapped onto 1-3 balanced lines of {TEXT_W:.0f} mm). ALL "
                        "CAPS; A-Z, space . ' -. Anything that does not fit goes to NEEDS_REVIEW.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(ps, 10)
    eng = sum(costing.engrave_sqin(p.engrave) * p.qty for p in ps)
    prod.process_notes = (HEAD + f"\n\n## Cost (costing.py rates, Ponoko only + $50 floor)\n\nFab ${v:.2f}; batch-10 "
                          f"unit ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}. Billed "
                          f"engraving {eng:.2f} sq in. EXTRAS = {EXTRAS}.\n")
    return prod


# ------------------------------------------------------------------ cost check (costing.py, filtered registry)
def cost_report(price=None, verbose=True, **kw):
    import products as PR
    price = price or price_for(len(parse_names(kw.get("grandchildren", GRANDCHILDREN))))
    costing.EXTRAS[SLUG] = EXTRAS                     # runtime only; the coordinator adds it to costing.py

    def one():
        p = grandchildren_memorial_plaque(**kw)
        p.price = price
        return p
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [one]                            # full registry fails (KeyError 'ivory_3'): ours only
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    c = costing.product_costs(prows, prods)[0]
    var = c["fab_variable"]
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    u10 = max(var * 10, PONOKO_MIN) / 10 + EXTRAS[0] + fee
    u1 = max(var, PONOKO_MIN) + EXTRAS[0] + fee
    eng = sum(r["engrave_sqin"] * r["qty"] for r in prows)
    cut = sum(r["cut_in"] * r["qty"] for r in prows)
    if verbose:
        print(f"[{kw or 'default'}] ${price}: fab ${var:.2f}  Ponoko batch10 ${u10:.2f} -> {(price - u10) / price * 100:.1f}%"
              f"  single ${u1:.2f} -> {(price - u1) / price * 100:.1f}%  engraved {eng:.2f} sq in  cut {cut:.1f} in")
        for r in prows:
            cc, br = costing.part_cost(r)
            print(f"   {r['part']:6s} {r['material']:8s} x{r['qty']} {r['w_in']}x{r['h_in']} in cut {r['cut_in']} in "
                  f"eng {r['engrave_sqin']} -> ${cc:.2f} " + " ".join(f"{k}={v:.2f}" for k, v in br.items() if v))
    return dict(fab=var, u10=u10, m10=(price - u10) / price, u1=u1, eng=eng, cut=cut)


if __name__ == "__main__" and "--cost" in sys.argv:
    for kw in ({}, LONG, MAX8):
        cost_report(**kw)
        if kw:
            cost_report(price=PRICE, **kw)
        ps, info = parts(**kw)
        print("   rows:", [" . ".join(r) for r in info["rows"]], "name cap", info["name_cap"])
        print("   checks:", {k: round(v, 2) for k, v in checks(ps).items()})
