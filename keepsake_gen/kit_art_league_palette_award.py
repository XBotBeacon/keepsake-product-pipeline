"""Niche kit (art league shows, build by 2027-02; MODEL_QUEUE row 87): art league palette award ("Best in Show").

Concept: 09_Ideabook/image_queue/out/concept/art-league-palette-award/main.png - a walnut artist's palette with a
thumb hole and a bay notch on the right, five raised glossy paint dabs (white, red, yellow, blue, green) round the
left and top edge, a raised pale-wood paintbrush across the bottom, and three engraved bold lines in the middle
("BEST IN SHOW" / "MAY 2027" / "A. RIVERA"). Spec 260 x 200 mm. build_priority_70 rank 5: BUILD, $89.

Duplicate check (top level of 05_3D_Models listed, not searched): no palette / art-show kit. Closest are the other
layered award plaques (truck-championship-class-plaque family, engraved-award, award-plaque-bulk); none is a
palette. Built standalone (award_plaque_common is only imported for its glyph engine and min_stroke / min_web; it is
not modified, and no PlaqueSpec is used).

Parts (9 laser pieces, 8 part files, 7 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  palette  walnut 3.2, 260 x 200 palette, thumb hole + bay notch, two cross-lap slots up from the bottom edge.
           Title / event / name engraved (per order).
  brush    Baltic birch 3, paintbrush 200 x 24, ferrule rings + bristle strokes engraved (standard part).
  dab_*    cast acrylic 3 mm, one blob per colour: white, red, yellow, blue, green (standard parts).
  foot x2  Baltic birch 3, low arched feet 80 x 26, cross-lap onto the palette (slot-in, no glue).
Bought: glue sachet, 4 felt dots (under the feet), self-adhesive sawtooth hanger (wall option).
The customer glues the dabs and the brush on (placement card) and slots the feet on. No hand work by us.

Lettering: Outfit SemiBold capitals set glyph by glyph by award_plaque_common (per-glyph emboldening to >= 2 mm
strokes, condensed 0.8 with A/M/W/4/8 kept wider, 1.7 mm letter gaps); every line is measured on each build with
min_stroke and kit_drive_safe_keychain.min_gap.

World: palette centred on x = 0, palette front face at y = 0 (front toward -Y), table at z = 0, mm.

    python run_kits.py art-league-palette-award
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python blender_build.py -- --no-render art-league-palette-award
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python kit_art_league_palette_award.py -- --samples 64 art-league-palette-award
    python kit_art_league_palette_award.py --cost
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "art-league-palette-award"


# ================================================================== Blender side (photo-matched preview render)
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
        wal = BB.wood("alp_walnut", (0.150, 0.062, 0.028), (0.060, 0.022, 0.009), scale=2.0, rough=0.45, coat=0.12)
        bir = BB.wood("alp_birch", (0.82, 0.66, 0.45), (0.74, 0.58, 0.39), scale=1.2, rough=0.6)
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
                        b.inputs["Base Color"].default_value = (0.035, 0.013, 0.005, 1)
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
        top = BB.wood("alp_shelf", (0.62, 0.42, 0.22), (0.46, 0.29, 0.13), scale=1.0, rough=0.5, coat=0.08)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.20, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("alp_wall", (0.80, 0.77, 0.71), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.6), (0.0, hi.y + 0.06, z0 + 0.7), wall)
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
        az, el = math.radians(-22), math.radians(14)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.x - lo.x) * 1.25
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = 1536, 1024
        sc.view_settings.exposure = -0.35
        try:                                  # the glossy paint colours of the concept wash out under AgX / Filmic
            sc.view_settings.view_transform = "Standard"
            sc.view_settings.look = "None"
            sc.view_settings.exposure = -1.1
        except TypeError as e:
            print("view transform kept:", e, flush=True)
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
from shapely.geometry import LineString, Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (glyph engine + measuring; registers no product, not modified)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ text defaults (concept, ALL CAPS)
TITLE, EVENT, NAME = "BEST IN SHOW", "MAY 2027", "A. RIVERA"
LONG = dict(title="PEOPLE'S CHOICE", event="SPRING SHOW 2027", name="MARGARET OKONKWO-HALL")
TITLES = ("BEST IN SHOW", "FIRST PLACE", "SECOND PLACE", "THIRD PLACE", "PEOPLE'S CHOICE", "HONORABLE MENTION",
          "JUDGE'S CHOICE", "MERIT AWARD")
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,'&-#/"

# ------------------------------------------------------------------ materials
MP, MB = "walnut_3", "birch_3"
TP, TB = model.MATERIALS[MP]["t"], model.MATERIALS[MB]["t"]
# colour acrylics: own keys (so another kit's render colour for acrylic_red_3 etc. cannot leak in); rates added with
# setdefault (costing.py not edited). Coloured cast acrylic 3 mm = $6/sq ft, $0.15/in (COSTING.md, as the award-plaque
# icons); white = costing.py's acrylic_white_3 rate ($5/sq ft, Pololu-route proxy).
COLOUR_RATE = ("Ponoko", 6.0, 0.15, "ESTIMATE (as acrylic_orange_3: COSTING.md coloured cast acrylic 3 mm; Pololu-route "
               "cut rate as proxy)", "https://www.ponoko.com/laser-cutting/acrylic")
WHITE_RATE = ("Ponoko", 5.0, 0.15, "ESTIMATE (= costing.py acrylic_white_3 Pololu-route rate, used as Ponoko proxy)",
              "https://www.ponoko.com/laser-cutting/acrylic")
DAB_MATS = {}
for _c, _rate in (("white", WHITE_RATE), ("red", COLOUR_RATE), ("yellow", COLOUR_RATE), ("blue", COLOUR_RATE),
                  ("green", COLOUR_RATE)):
    _k = f"alp_acrylic_{_c}_3"
    model.MATERIALS.setdefault(_k, dict(t=3.0, label=f"Cast acrylic, {_c} 3 mm (Ponoko stock colour, gloss)",
                                        render=f"paint_{_c}_photo", laser=True))
    costing.RATES.setdefault(_k, _rate)
    DAB_MATS[_c] = _k
TA = 3.0

# ------------------------------------------------------------------ palette geometry (palette coords: x 0..260, y 0..200)
PW, PH = 260.0, 200.0
BAY = ((263.0, 130.0), 25.0)                   # concave bay on the right edge (centre, radius)
HOLE = ((218.0, 84.0), 16.0, 12.5, -12.0)      # thumb hole: centre, rx, ry, angle (34 x 26 mm)
ROUND = 7.0                                    # bay corners rounded (opening radius)
PAL_EDGE = 5.0                                 # engraving / glued parts stay this far inside the palette edge
CLEAR = 4.0                                    # text to dabs / brush / hole
# dabs: list of (dx, dy, r) circles round a centre, smoothed; centres along the left / top edge as the concept
DABS = [
    ("white", (40.0, 60.0), [(-8.0, -4.0, 9.5), (7.0, -5.0, 9.0), (0.0, 7.0, 9.0)], 0.0),
    ("red", (37.0, 112.0), [(-1.0, -9.5, 11.0), (1.0, 9.5, 11.0)], -12.0),
    ("yellow", (82.0, 152.0), [(-10.0, -1.0, 11.0), (10.0, 1.0, 10.5)], 28.0),
    ("blue", (136.0, 168.0), [(-10.5, -2.0, 11.0), (10.5, 2.0, 11.0)], 18.0),
    ("green", (190.0, 152.0), [(-7.5, 4.0, 10.0), (8.0, 4.5, 9.5), (0.0, -6.5, 9.5)], 0.0),
]
# brush: local frame, tip at x = 0, centreline y = BR_CY; placed at P0 on the palette, rising at BR_ANG degrees
BR_LEN, BR_CY = 190.0, 12.0
BR_P0, BR_ANG = (46.0, 30.0), 8.0
# text: centre x, (cap list, baseline at the first cap, modes)
CX = 130.0
LINES = [
    ("title", (14.0, 13.0, 12.0, 11.0, 10.5, 10.0), 112.0, ("wide", "cond")),
    ("event", (13.0, 12.0, 11.0, 10.5, 10.0), 92.0, ("wide", "cond")),
    ("name", (13.0, 12.0, 11.0, 10.5, 10.0), 72.0, ("wide", "cond")),
]
LINES_B = [                                  # layout B: long name on two lines, block raised
    ("title", (14.0, 13.0, 12.0, 11.0, 10.5, 10.0), 115.0, ("wide", "cond")),
    ("event", (11.0, 10.5, 10.0), 97.5, ("wide", "cond")),
    ("name", (11.0, 10.5, 10.0), 81.0, ("wide", "cond")),
    ("name2", (11.0, 10.5, 10.0), 66.0, ("wide", "cond")),
]
SHIFT = (0.0, -4.0, 4.0, -8.0, 8.0)          # a line may slide sideways to find room between the dabs and the hole
# feet
FOOT_X, FOOT_D, FOOT_H, FOOT_FRONT = 48.0, 80.0, 26.0, 45.0
LAP_Z = 17.0
PAL_Z = 1.0                                   # palette's lowest point floats 1 mm over the table (feet carry it)

# ------------------------------------------------------------------ price / extras / floor
PRICE = 89
PONOKO_MIN = 50.0
GLUE, FELT, SAW = 0.30, 0.20, 0.15            # ESTIMATES
PACK = 2.10                                   # ESTIMATE: ~300 x 240 flat kraft mailer + stiffener + placement card
HW_COST = GLUE + FELT + SAW
EXTRAS = (round(HW_COST + PACK, 2), "glue sachet, 4 felt dots, sawtooth hanger, 300 x 240 flat mailer + stiffener + "
          "placement card")


def fab_max(price=PRICE):
    """Largest laser cost per kit (batch 10, floor not binding) that keeps >= 50% margin at `price`."""
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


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
def palette_outline():
    """Ellipse 260 x 200 with a round bay bitten out of the right edge (corners rounded), no hole / slots."""
    g = G.ellipse(PW / 2, PH / 2, PW / 2, PH / 2, res=160)
    g = g.difference(Point(BAY[0]).buffer(BAY[1], quad_segs=48))
    return g.buffer(-ROUND, quad_segs=16).buffer(ROUND, quad_segs=16)


def hole_shape():
    (cx, cy), rx, ry, ang = HOLE
    return G.ellipse(cx, cy, rx, ry, res=64, angle=ang)


def slot_x():
    return (PW / 2 - FOOT_X, PW / 2 + FOOT_X)


def edge_z(x):
    """Height of the palette's bottom edge above its lowest point at palette x."""
    g = palette_outline()
    return g.intersection(LineString([(x, -1.0), (x, PH + 1.0)])).bounds[1] - g.bounds[1]


def palette_shape():
    g = palette_outline().difference(hole_shape())
    w = TB + SLOT_CLEARANCE
    y_lap = LAP_Z - PAL_Z                     # slot top in palette coords (palette lowest point at y = 0)
    for x in slot_x():
        g = g.difference(box(x - w / 2, -1.0, x + w / 2, y_lap))
    return g.simplify(0.02)


DAB_K = 1.1                                    # dab size factor on the circle lists above


def dab_shape(circles, ang):
    k = DAB_K
    g = unary_union([Point(k * dx, k * dy).buffer(k * r, quad_segs=24) for dx, dy, r in circles])
    g = g.buffer(4.0, quad_segs=16).buffer(-4.0, quad_segs=16)          # fill the waist smoothly
    g = affinity.rotate(g, ang, origin=(0, 0))
    return g.simplify(0.02)


def dabs_on_palette():
    return [(c, affinity.translate(dab_shape(cs, a), x, y)) for c, (x, y), cs, a in DABS]


def _hw(x):
    """Brush half-width along its length (local x from the bristle tip)."""
    if x <= 46.0:                                   # bristles: pointed tip swelling to 12
        t = x / 46.0
        return 1.2 + 10.8 * math.sin(t * math.pi / 2) ** 0.75
    if x <= 49.0:
        return 12.0 - (x - 46.0) * (2.0 / 3.0)      # neck into the ferrule
    if x <= 72.0:
        return 10.0                                 # ferrule
    if x <= 76.0:
        return 10.0 - (x - 72.0) * 0.75             # ferrule shoulder down to the handle
    if x <= 112.0:
        return 7.0 + (x - 76.0) / 36.0 * 0.8        # handle swells a little
    return 7.8 - (x - 112.0) / (BR_LEN - 112.0) * 4.6   # tapers to 3.2 at the end


def brush_shape():
    n = 400
    xs = [BR_LEN * i / n for i in range(n + 1)]
    top = [(x, BR_CY + _hw(x) + (0.8 * (1 - x / 46.0) if x < 46 else 0.0)) for x in xs]
    bot = [(x, BR_CY - _hw(x) + (0.8 * (1 - x / 46.0) if x < 46 else 0.0)) for x in reversed(xs)]
    from shapely.geometry import Polygon
    g = Polygon(top + bot).buffer(0)
    g = g.buffer(1.5, quad_segs=12).buffer(-1.5, quad_segs=12)           # rounded handle end / tip
    return g.simplify(0.02)


def brush_engrave():
    """Two ferrule ring bands and three bristle strokes (round-ended, 2.2 mm), gaps >= 1.5 mm."""
    out = []
    for x in (54.0, 66.0):
        out.append(LineString([(x, BR_CY - 7.0), (x, BR_CY + 7.0)]).buffer(1.1, quad_segs=8))
    for k, off in enumerate((-5.6, 0.0, 5.6)):
        pts = []
        for i in range(21):
            x = 18.0 + (41.0 - 18.0) * i / 20
            f = 0.68 + 0.32 * (x - 18.0) / 23.0      # strokes fan out toward the ferrule (gaps >= 1.5 mm)
            pts.append((x, BR_CY + 0.8 * (1 - x / 46.0) + off * f + 0.6 * math.sin(i / 20 * math.pi) * (k - 1)))
        out.append(LineString(pts).buffer(1.1, quad_segs=8))
    return unary_union(out)


def brush_on_palette(g):
    """Brush-local geometry -> palette coords."""
    g = affinity.translate(g, 0.0, -BR_CY)
    g = affinity.rotate(g, BR_ANG, origin=(0, 0))
    return affinity.translate(g, *BR_P0)


def foot_shape():
    """Low arched foot in its own plane: u = 0 at the front tip, slot down from the top where the palette passes."""
    D, H = FOOT_D, FOOT_H
    s = unary_union([G.rect(D, 5.0), G.rect(D, H).intersection(G.ellipse(FOOT_FRONT, 0.0, D * 0.62, H * 1.05,
                                                                        res=96))])
    s = s.intersection(G.rect(D, H)).buffer(-1.0, join_style=1).buffer(1.0, join_style=1)
    u0 = FOOT_FRONT - SLOT_CLEARANCE / 2
    return s.difference(box(u0, LAP_Z, u0 + TP + SLOT_CLEARANCE, H + 5)).simplify(0.02)


# ------------------------------------------------------------------ lettering
def _clean(s, what, required=True):
    s = A.norm(s)
    bad = sorted({c for c in s if c not in CHARS})
    if bad:
        raise ValueError(f"{what}: character(s) {''.join(bad)!r} not offered")
    if required and not s:
        raise ValueError(f"{what} is required")
    return s


def free_zone():
    """Where text may go: palette inset, clear of the dabs, brush, hole and the feet slots."""
    z = palette_outline().buffer(-PAL_EDGE)
    obst = [hole_shape(), brush_on_palette(brush_shape())] + [g for _, g in dabs_on_palette()]
    return z.difference(unary_union(obst).buffer(CLEAR))


def _fit(s, cap_list, base, modes, zone):
    """First (cap, mode, shift) at which the centred line lies inside the free zone, or None."""
    cands = [(cap_list[0], m) for m in modes] + [(c, modes[-1]) for c in cap_list[1:]]
    for cap, mode in cands:
        pieces, w = A.run(s, cap, mode)
        g0 = unary_union([g for _, g, _ in pieces])
        y = base + (cap_list[0] - cap) / 2
        for dx in SHIFT:
            g = affinity.translate(g0, CX + dx - w / 2, y)
            if zone.contains(g):
                return g, (cap, mode, round(dx, 1), round(w, 1))
    return None


def name_splits(s):
    """Two-line breaks of a long name, most balanced first: at a space, or after a hyphen (kept on line 1)."""
    out = []
    for k, ch in enumerate(s):
        if ch == " ":
            out.append((s[:k].strip(), s[k + 1:].strip()))
        elif ch == "-" and 0 < k < len(s) - 1:
            out.append((s[:k + 1].strip(), s[k + 1:].strip()))
    out = [(a, b) for a, b in out if a and b]
    return sorted(out, key=lambda ab: abs(len(ab[0]) - len(ab[1])))


def engraving(title=TITLE, event=EVENT, name=NAME):
    """Title / event / name, centred. Each line tries its caps (natural width first, then condensed, shrinking to
    10 mm) and may slide up to 8 mm sideways to clear the dabs / hole. A name too wide for one line breaks onto two
    lines (layout B: the block moves up). Raises ValueError (-> NEEDS_REVIEW) if nothing fits at 10 mm caps."""
    vals = dict(title=_clean(title, "award title"), event=_clean(event, "event / date"), name=_clean(name, "name"))
    zone = free_zone()
    last = None
    for layout in ("A", "B"):
        rows = LINES if layout == "A" else LINES_B
        names = [(vals["name"],)] if layout == "A" else name_splits(vals["name"])
        for nm in names:
            texts = [vals["title"], vals["event"]] + list(nm)
            geo, caps, ok = [], {}, True
            for (key, cap_list, base, modes), s in zip(rows, texts):
                r = _fit(s, cap_list, base, modes, zone)
                if r is None:
                    w10 = A.line_width(s, cap_list[-1], "cond")
                    last = ValueError(f"{key} '{s}' does not fit between the paint dabs and the thumb hole: "
                                      f"{w10:.0f} mm at {cap_list[-1]} mm condensed caps -> NEEDS_REVIEW")
                    ok = False
                    break
                geo.append(r[0])
                caps[key] = r[1]
            if ok:
                caps["layout"] = layout
                return unary_union(geo), caps
            if layout == "A" and not str(last).startswith("name"):
                raise last                     # title / event too long: a name break cannot help
    raise last


# ------------------------------------------------------------------ parts
UP = (90, 0, 0)


def _up_pose(px, py, z_off=0.0, y_back=0.0):
    """Palette-coord lower-left (px, py) of a part stood up on the palette front (palette lowest point at PAL_Z)."""
    return Pose((px - PW / 2, y_back, py - _pal_y0() + PAL_Z + z_off), UP)


def _pal_y0():
    return palette_outline().bounds[1]


def foot_pose(s):
    return Pose((s * FOOT_X - TB / 2, -FOOT_FRONT, 0.0), (90, 0, 90))


def parts(title=TITLE, event=EVENT, name=NAME):
    eng, caps = engraving(title, event, name)
    pal = palette_shape()
    y0 = _pal_y0()
    pal0 = affinity.translate(pal, 0.0, -y0)
    eng0 = affinity.translate(eng, 0.0, -y0)
    out = [Part("palette", MP, pal0, engrave=eng0, poses=[Pose((-PW / 2, TP, PAL_Z), UP)],
                note="Walnut 3.2 palette: thumb hole, bay, two cross-lap slots; title / event / name engraved "
                     "(per order).")]
    # brush: part file horizontal (cheapest box); 3D pose rotated BR_ANG about the palette normal
    bs, be = brush_shape(), brush_engrave()
    a = math.radians(BR_ANG)
    # world = loc + R(local); local (0, BR_CY) must land on palette point BR_P0 (front face y = 0, thickness to -Y)
    wx, wz = BR_P0[0] - PW / 2, BR_P0[1] - y0 + PAL_Z
    loc = (wx - (-math.sin(a) * BR_CY), 0.0, wz - math.cos(a) * BR_CY)
    out.append(Part("brush", MB, bs, engrave=be, poses=[Pose(loc, (90, -BR_ANG, 0))],
                    note="Baltic birch 3 mm paintbrush (standard part): ferrule rings and bristle strokes engraved. "
                         "Glue across the bottom of the palette (placement card)."))
    for c, g in dabs_on_palette():
        x0, yy0 = g.bounds[:2]
        out.append(Part(f"dab_{c}", DAB_MATS[c], affinity.translate(g, -x0, -yy0), poses=[_up_pose(x0, yy0)],
                        note=f"Cast acrylic {c} 3 mm paint dab (standard part). Glue on the palette (placement card)."))
    out.append(Part("foot", MB, foot_shape(), poses=[foot_pose(-1), foot_pose(1)],
                    note="Baltic birch 3 mm x2: low arched foot, slot down from the top; cross-laps onto the palette."))
    return out, dict(caps=caps)


def check_layout(ps):
    """Glued parts inside the palette, clear of the hole, slots and each other (palette coords)."""
    y0 = _pal_y0()
    inner = palette_outline().buffer(-3.0)
    br = brush_on_palette(brush_shape())
    dabs = [g for _, g in dabs_on_palette()]
    w = TB + SLOT_CLEARANCE
    slots = unary_union([box(x - w / 2, -1.0, x + w / 2, LAP_Z - PAL_Z) for x in slot_x()])
    probs = []
    for nm, g in [("brush", br)] + [(f"dab_{c}", g) for (c, _), g in zip(dabs_on_palette(), dabs)]:
        if not inner.contains(g):
            probs.append(f"{nm} within 3 mm of the palette edge")
        if g.buffer(3.0).intersects(hole_shape()):
            probs.append(f"{nm} within 3 mm of the thumb hole")
        if g.buffer(3.0).intersects(slots):
            probs.append(f"{nm} over a foot slot")
    allg = [br] + dabs
    for i, a in enumerate(allg):
        for b in allg[i + 1:]:
            if a.distance(b) < 3.0:
                probs.append("glued parts closer than 3 mm")
    del y0
    return probs


def fab(ps):
    """Laser cost of one kit (costing.py method, award_plaque_common.cost_rows x each part's quantity: two feet)."""
    return sum((r["mat"] + r["cut"] + r["eng"]) * p.qty for r, p in zip(A.cost_rows(ps), ps))


def build(title=TITLE, event=EVENT, name=NAME):
    """Per-order builder (personalize.py). Raises ValueError -> NEEDS_REVIEW (fit, characters, budget)."""
    ps, info = parts(title, event, name)
    v = fab(ps)
    if v > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${fab_max():.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    return ps


def checks(ps):
    pal, brush = ps[0], ps[1]
    return dict(text_stroke=min_stroke(pal.engrave), text_gap=min_gap(pal.engrave),
                brush_stroke=min_stroke(brush.engrave), brush_gap=min_gap(brush.engrave),
                web=min(min_web(p.shape) for p in ps))


def unit_cost(ps, n, price=PRICE):
    v = fab(ps)
    laser = max(v * n, PONOKO_MIN) / n
    return laser + EXTRAS[0] + price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1], v


def _components():
    pal_top = PH - 0.0 + PAL_Z
    return [Component("felt_dot", "cyl", (4.0, 1.0), "black_metal",
                      [Pose((s * FOOT_X, y, -1.0)) for s in (-1, 1) for y in (-FOOT_FRONT + 8, FOOT_D - FOOT_FRONT - 8)],
                      note="included: 4 felt dots under the feet"),
            Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                      [Pose((-20.0, TP, pal_top - 35.0))], note="included: self-adhesive sawtooth hanger (wall option)")]


HEAD = """Niche kit (art league shows, build by 2027-02; MODEL_QUEUE row 87; build_priority_70 rank 5, BUILD at $89, ceiling ~$111). Concept: `09_Ideabook/image_queue/out/concept/art-league-palette-award/main.png`.

Design: a walnut 3.2 mm artist's palette (260 x 200, thumb hole, bay notch) engraved with the award title, event / date and name in bold capitals; five raised cast-acrylic paint dabs (white, red, yellow, blue, green) round the left / top edge and a raised birch paintbrush across the bottom (customer glues them on, placement card); stands on two slot-in birch feet, or hangs from the included sawtooth hanger. Everything on ONE Ponoko order (vendors {"*": "Ponoko"}); costing.py Pololu-route rates used as the Ponoko proxy, Ponoko $50 floor applied. Indoor use."""


@product
def art_league_palette_award(title=TITLE, event=EVENT, name=NAME):
    ps, info = parts(title, event, name)
    prod = Product(
        SLUG, "Art League Palette Award", PRICE, "corporate",
        f"Art show award, {PW:.0f} x {PH:.0f} mm ({PW / 25.4:.1f} x {PH / 25.4:.1f} in), {FOOT_D:.0f} mm deep on its "
        f"feet: a walnut artist's palette with a thumb hole, engraved \"{A.norm(title)}\" / \"{A.norm(event)}\" / "
        f"\"{A.norm(name)}\", five raised gloss acrylic paint dabs (white, red, yellow, blue, green) and a raised "
        f"birch paintbrush. Stands on two slot-in feet or hangs on the wall.",
        ps, components=_components(), camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["1 x wood-glue sachet, ~3 ml", "4 x felt dots 8 mm (under the feet)",
                  "Self-adhesive sawtooth hanger (wall display, optional)",
                  "Printed placement card: palette outline full size with the dab and brush positions"],
        assembly=[
            "Peel the protective film off the five acrylic dabs.",
            "Lay the walnut palette face up and put the placement card over it (thumb hole and bay line up). Glue "
            "each dab in its marked spot: a thin film of glue kept 3 mm in from the dab's edge; wipe squeeze-out "
            "at once with a damp cloth.",
            "Glue the birch brush along the bottom: bristles at the lower left, handle rising toward the thumb hole.",
            "Leave it flat under a book for 1 hour.",
            "Shelf: stick a felt dot under each end of both feet, stand the palette up and push its two bottom slots "
            "down over the slots in the feet (longer end of each foot to the front). Wall: leave the feet off and "
            "stick the sawtooth hanger centred on the back, about 35 mm below the top. Indoor use only.",
        ],
        sample_text=f"{A.norm(title)} / {A.norm(event)} / {A.norm(name)}",
        personalization="Award title (14 mm caps, steps down to 10 mm; e.g. BEST IN SHOW, PEOPLE'S CHOICE, "
                        "HONORABLE MENTION), event / date (11 mm, steps to 10 mm, e.g. MAY 2027 or SPRING SHOW 2027) "
                        "and the artist's name (11 mm, steps to 10 mm, about 21 characters). ALL CAPS; A-Z 0-9 "
                        "space . , ' & - # /. Anything that does not fit goes to NEEDS_REVIEW.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(ps, 10)
    eng = sum(costing.engrave_sqin(p.engrave) * p.qty for p in ps)
    prod.process_notes = (HEAD + f"\n\n## Cost (costing.py rates, Ponoko only + $50 floor)\n\nFab ${v:.2f}; batch-10 "
                          f"unit ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}. Billed "
                          f"engraving {eng:.2f} sq in. EXTRAS = {EXTRAS}.\n")
    return prod


# ------------------------------------------------------------------ cost check (costing.py, filtered registry)
def cost_report(price=PRICE, verbose=True, **kw):
    import products as PR
    costing.EXTRAS[SLUG] = EXTRAS                     # runtime only; the coordinator adds it to costing.py

    def one():
        p = art_league_palette_award(**kw)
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
    nmat = len({r["material"] for r in prows})
    pol_min = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT["Pololu"] * (nmat - 1)
    u10_pol = max(var * 10, pol_min) / 10 + EXTRAS[0] + fee
    eng = sum(r["engrave_sqin"] * r["qty"] for r in prows)
    cut = sum(r["cut_in"] * r["qty"] for r in prows)
    res = dict(fab=var, u10=u10, m10=(price - u10) / price, u1=u1, m1=(price - u1) / price, eng=eng, cut=cut,
               nmat=nmat, pol_min=pol_min, u10_pol=u10_pol, m10_pol=(price - u10_pol) / price,
               c_m10=c["margin_pct_batch10"], rows=prows)
    if verbose:
        print(f"[{kw or 'default'}] ${price}: fab ${var:.2f}  Ponoko batch10 ${u10:.2f} -> {res['m10'] * 100:.1f}%  "
              f"(floor {'BINDS' if var * 10 < PONOKO_MIN else 'not binding'}: ${var * 10:.0f} vs $50)  single ${u1:.2f}"
              f" -> {res['m1'] * 100:.1f}%  engraved {eng:.2f} sq in  cut {cut:.1f} in")
        print(f"   per-material minimum check (costing.py Pololu-route: $25 + $15 x {nmat - 1} extra materials = "
              f"${pol_min:.0f}/order): batch10 ${u10_pol:.2f} -> {res['m10_pol'] * 100:.1f}%; costing.product_costs "
              f"b10 {c['margin_pct_batch10']}%")
        for r in prows:
            cc, br = costing.part_cost(r)
            print(f"   {r['part']:10s} {r['material']:20s} x{r['qty']} {r['w_in']}x{r['h_in']} in cut {r['cut_in']} in "
                  f"eng {r['engrave_sqin']} -> ${cc:.2f} " + " ".join(f"{k}={v:.2f}" for k, v in br.items() if v))
    return res


if __name__ == "__main__" and "--cost" in sys.argv:
    for kw in ({}, LONG):
        cost_report(**kw)
        ps, info = parts(**kw)
        print("   caps:", info["caps"])
        print("   checks:", {k: round(v, 2) for k, v in checks(ps).items()}, "layout:", check_layout(ps) or "OK")
