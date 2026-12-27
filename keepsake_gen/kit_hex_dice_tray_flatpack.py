"""Niche kit (2026-12, niche list: tabletop RPG players): flat-pack hexagonal dice-rolling tray.

Concept: 09_Ideabook/image_queue/out/concept/hex-dice-tray-flatpack/main.png (+ in-use.png).

Seven laser parts, two materials, no hardware but a glue sachet and bumper feet:
  base   Baltic birch 3 mm, a regular hexagon 165 mm across the corners. 6 notches in its edge take the walls'
         tabs. Engraved: a bold d20 outline (own geometry, drawn to the concept's stylised face layout) with
         "THORIN" / "LEVEL 7 CLERIC" in the d20's central face.
  wall   Solid walnut 3.2 mm (Ponoko), 6 identical walls 82.5 x 35 mm above the base. Each wall has 1 centred tab that
         slides into a base edge notch, and 120-degree finger joints at both ends (4 bands: one end owns
         bands 1/3, the other bands 2/4), so every corner shows the concept's alternating walnut fingers.
The dice are props (customer's own, not included).

World: tray centred on the origin, flat front edge toward -Y, base bottom at z = 0, mm.
"""
import json
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import model
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "hex-dice-tray-flatpack"
NAME, CLASS_LINE = "THORIN", "LEVEL 7 CLERIC"
PRICE = 59

R = 82.5                 # base circumradius = outer wall corner (165 mm across the corners)
SIDE = R                 # hexagon side = outer face length of a wall
H = 35.0                 # wall height above the base
WALL_MAT = "walnut_3"    # walnut_3 (Ponoko) or birch_3 (Pololu, one vendor)
TB = 3.0                 # birch_3 base
NBANDS = 4               # finger bands per corner
TAB_W = 24.0             # one centred tab per wall (outer-face coords)

D20_R = 40.0             # circumradius of the engraved d20 hexagon (mm)
STROKE = 2.5             # d20 line width when fill-engraved (>= 2 mm)
D20_MODE = "fill"        # "score" = d20 lines vector-engraved (one pass along the line), "fill" = raster fill
SCORE_W = 1.0            # visible width of a defocused vector-engrave line (render + proof), mm
FONT = "clean_bold"      # Outfit SemiBold (OFL, bundled)
NAME_CAP, CLASS_CAP = 11.0, 6.5
CLASS_BELOW = 0          # 1 = class line under the d20 instead of inside it (cheaper engraving, less faithful)
ROT = -22.0              # whole tray turned about z for the shared top_3q camera, so the text reads level
HW_COST = 2.30           # glue sachet, 6 bumper feet, flat kit mailer + card


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def tw():
    return model.MATERIALS[WALL_MAT]["t"]


def fdepth():
    return tw() / math.sin(math.radians(60)) + 0.06    # short finger set-back so the neighbour's finger clears


# ------------------------------------------------------------------ geometry
def rot(x, y, a=None):
    a = math.radians(ROT if a is None else a)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


def hexagon(r, rot=0.0, cx=0.0, cy=0.0):
    return Polygon([(cx + r * math.cos(math.radians(rot + 60 * k)),
                     cy + r * math.sin(math.radians(rot + 60 * k))) for k in range(6)])


def edges():
    """(outward normal angle phi, midpoint) of the 6 base edges; vertices at 0, 60, ... deg, so edges face
    -90 (front), -30, 30, 90, 150, 210."""
    a = R * math.cos(math.radians(30))
    return [(phi, (a * math.cos(math.radians(phi)), a * math.sin(math.radians(phi))))
            for phi in (-90, -30, 30, 90, 150, 210)]


def tab_x():
    return [(SIDE - TAB_W) / 2]


def wall_shape():
    """Local x along the outer face 0..SIDE, y up (0 = base top), thickness extruded +z (inward)."""
    band = H / NBANDS
    w = G.rect(SIDE, H)
    cut = []
    for i in range(NBANDS):
        y0, y1 = i * band, (i + 1) * band
        if i % 2 == 1:      # left end owns bands 0, 2, 4
            cut.append(G.rect(fdepth(), y1 - y0, 0, y0))
        else:               # right end owns bands 1, 3
            cut.append(G.rect(fdepth(), y1 - y0, SIDE - fdepth(), y0))
    w = w.difference(unary_union(cut))
    tabs = [G.rect(TAB_W, TB, x, -TB) for x in tab_x()]
    import shapely
    return shapely.set_precision(unary_union([w] + tabs).buffer(0), 0.001)


def base_shape():
    b = hexagon(R)
    notches = []
    depth = tw() + SLOT_CLEARANCE
    for phi, (mx, my) in edges():
        n = (math.cos(math.radians(phi)), math.sin(math.radians(phi)))
        d = (math.sin(math.radians(phi)), -math.cos(math.radians(phi)))     # wall local +x direction
        o = (mx - SIDE / 2 * d[0], my - SIDE / 2 * d[1])                    # wall local origin (outer face)
        for x in tab_x():
            x0, x1 = x - SLOT_CLEARANCE / 2, x + TAB_W + SLOT_CLEARANCE / 2
            pts = []
            for (u, v) in ((x0, -1.0), (x1, -1.0), (x1, depth), (x0, depth)):
                pts.append((o[0] + u * d[0] - v * n[0], o[1] + u * d[1] - v * n[1]))
            notches.append(Polygon(pts))
    return b.difference(unary_union(notches))


def d20(r=None, s=None):
    """Stylised d20 face layout after the concept: pointy-top hexagon, a top triangle and a bottom triangle on
    the upper / lower chords, and a wide central face (where the text goes) whose upper corners sit just inside
    the upper side vertices."""
    r, s = r or D20_R, s or STROKE
    c30 = math.cos(math.radians(30))
    V = [(0, r), (c30 * r, 0.5 * r), (c30 * r, -0.5 * r), (0, -r), (-c30 * r, -0.5 * r), (-c30 * r, 0.5 * r)]
    A, B = (-0.30 * r, 0.5 * r), (0.30 * r, 0.5 * r)          # top triangle base on the upper chord
    C, D = (-0.30 * r, -0.5 * r), (0.30 * r, -0.5 * r)        # bottom triangle base on the lower chord
    UL, UR = (-0.78 * r, 0.27 * r), (0.78 * r, 0.27 * r)      # central face upper corners
    segs = [(V[i], V[(i + 1) % 6]) for i in range(6)]
    segs += [(V[5], V[1]), (V[4], V[2]),                      # upper and lower chords
             (V[0], A), (V[0], B), (V[3], C), (V[3], D),      # top / bottom triangles
             (A, UL), (B, UR), (V[5], UL), (V[1], UR),        # strip under the upper chord
             (UL, UR), (UL, V[4]), (UR, V[2])]                # central face
    g = unary_union([LineString(p).buffer(s / 2, cap_style="round", join_style="round") for p in segs])
    return g, (UL, UR, V[4], V[2]), segs


def engraving(name=NAME, line2=CLASS_LINE, report=None):
    return artwork(name, line2, report)[0]


def artwork(name=NAME, line2=CLASS_LINE, report=None):
    """(fill engraving, d20 score segments, both centred on the base). In "score" mode the fill holds only the
    two text lines and the d20 is a list of line segments for vector engraving."""
    score = D20_MODE == "score"
    sw = SCORE_W if score else STROKE
    g, (UL, UR, LL, LR), segs = d20(s=sw)
    STROKE_ = sw
    face_top, face_bot = UL[1] - STROKE_ / 2, LL[1] + STROKE_ / 2

    def half_w(y):      # inner half-width of the central face at height y, kept 1.2 mm off the side lines
        k = (UL[1] - y) / (UL[1] - LL[1])
        return -(UL[0] + (LL[0] - UL[0]) * k) - STROKE_ / 2 - 0.9

    if CLASS_BELOW:
        y_name = face_bot + (face_top - face_bot - NAME_CAP) / 2
        y_cls = -D20_R - STROKE_ / 2 - 5.0 - CLASS_CAP
        w2 = 140.0
    else:
        y_cls = face_bot + 2.6                      # class line just above the lower chord (widest part)
        w2 = 2 * half_w(y_cls + CLASS_CAP)
        y_name = y_cls + CLASS_CAP + 0.42 * NAME_CAP
    t2 = G.text(line2, FONT, CLASS_CAP, 0, y_cls, "center", 0.0, max_w=w2)
    w1 = 2 * half_w(y_name + NAME_CAP)
    t1 = G.text(name, FONT, NAME_CAP, 0, y_name, "center", 0.3, max_w=w1)
    if report is not None:
        report["class_cap"] = CLASS_CAP * min(1.0, w2 / max(G.text_width(line2, FONT, CLASS_CAP), 1e-6))
        report["name_cap"] = NAME_CAP * min(1.0, w1 / max(t1.bounds[2] - t1.bounds[0], 1e-6))
        report["name_top_clear"] = face_top - (y_name + NAME_CAP)
    text = unary_union([t1.buffer(0.4), t2.buffer(0.3)])
    b = unary_union([g, text]).bounds
    dy = -(b[1] + b[3]) / 2                                      # centre the whole artwork on the base
    if score:
        fill = G.drop_small_holes(affinity.translate(text, 0, dy), 0.6)
        return fill, [((a[0], a[1] + dy), (c[0], c[1] + dy)) for a, c in segs]
    return G.drop_small_holes(affinity.translate(unary_union([g, text]), 0, dy), 0.6), []


def score_length(segs):
    return sum(math.dist(a, b) for a, b in segs)


def score_cost(segs=None):
    """costing.py has no vector-engrave / score rate: price the d20 lines by length at the base material's
    cut rate ($/in), the closest rate it has (a vector engrave is the same head path as a cut, one pass)."""
    import costing
    segs = artwork()[1] if segs is None else segs
    return score_length(segs) / 25.4 * costing.RATES["birch_3"][2]


def write_score_files(base, segs):
    """Extra production file for the d20 vector engrave (export.py has no score layer): DXF with the base
    outline on REFERENCE and the lines on SCORE, placed exactly like the base's own DXF (lower-left at 0, 0),
    plus a JSON copy (base-local coordinates) for the Blender post-step."""
    import ezdxf
    minx, miny = base.bounds[0], base.bounds[1]
    pdir = os.path.join(ROOT, "06_Production_Files", SLUG)
    mdir = os.path.join(ROOT, "05_3D_Models", SLUG)
    if os.path.isdir(pdir):
        doc = ezdxf.new("R2010", setup=False)
        doc.header["$INSUNITS"] = 4
        doc.layers.add("REFERENCE", color=8).description = "base outline - do not cut, for alignment"
        doc.layers.add("SCORE", color=1).description = "vector engrave (one pass, defocused ~1 mm) - do not cut"
        msp = doc.modelspace()
        for ring in [base.exterior] + list(base.interiors):
            msp.add_lwpolyline([(x - minx, y - miny) for x, y in ring.coords], close=True,
                               dxfattribs={"layer": "REFERENCE"})
        for a, b in segs:
            msp.add_line((a[0] - minx, a[1] - miny), (b[0] - minx, b[1] - miny), dxfattribs={"layer": "SCORE"})
        doc.saveas(os.path.join(pdir, f"{SLUG}__base__SCORE-d20-vector-engrave.dxf"))
    if os.path.isdir(mdir):
        with open(os.path.join(mdir, f"{SLUG}.score.json"), "w", encoding="utf-8") as f:
            json.dump({"width_mm": SCORE_W, "segments": segs}, f)


# ------------------------------------------------------------------ props (customer's own dice)
def dice():
    """Customer's own dice, render only: boxes, as the shared builder has no polyhedra."""
    z = TB + 0.01
    spec = [  # name, size, material, x, y, rot z
        ("die_d20_blue_customers_own", 19, "navy_photo", -50, 40, 20),
        ("die_d12_purple_customers_own", 17, "velvet", -4, 60, -12),
        ("die_d8_green_customers_own", 16, "forest_photo", 52, 44, 30),
        ("die_d10_teal_customers_own", 16, "navy_photo", -68, 10, -25),
        ("die_d6_amber_customers_own", 16, "ochre_photo", -44, -32, 12),
        ("die_d4_red_customers_own", 15, "burgundy_photo", 62, -8, 40),
    ]
    out = []
    for n, s, m, x, y, a in spec:
        k = R / 90.0
        px, py = rot(x * k - s / 2, y * k - s / 2)
        out.append(Component(n, "box", (s, s, s), m, [Pose((px, py, z), (0, 0, a + ROT))],
                             note="customer's own - not included"))
    return out


NOTES = """Niche list: tabletop RPG (D&D-style) players; typical price US$12-45 for engraved trays / boxes. Built from the 2026-12 concept image. No trademarked game names, logos or dice brands; the d20 is own geometry.

**Design.** A regular hexagon 165 mm across the corners (143 mm across the flats), 35 mm walls (the spec's 180 mm costs $3 more retail for the same margin; set R = SIDE = 90 to go back). Six identical 3.2 mm solid walnut walls stand on a 3 mm Baltic birch base; each wall's centred tab slides into a notch in the base edge (the tab end shows as a small walnut patch in the birch edge). The corners are 120-degree finger joints in 4 bands of 8.75 mm: one wall end owns bands 1/3 (from the base), the other 2/4, the short bands set back t / sin 60 so the neighbour's long finger clears. The customer glues the corner fingers (a ring of fingers is not self-locking at 120 degrees). d20: 80 mm tall (circumradius 40 mm), 2.5 mm fill-engraved strokes. Text: Outfit SemiBold (`geom.FONTS["clean_bold"]`, OFL, bundled), emboldened 0.3-0.4 mm; name 11 mm caps, class line 6.0 mm caps (the most that fits inside the d20's central face; 14 characters max at 6 mm).

**Price / cost (costing.py method, batch of 10).** $59 retail, unit cost $29.47 (fabrication $25.16: walls $10.96, base $14.20 incl. 10.2 sq in of fill engraving; extras $2.30; card fee $2.01), margin 50.0%. The niche's tray price is US$12-45, so $59 is ~31% above its top. Options tested in the 2026-12-15 cost pass (P50 = lowest price with 50% margin):

| Walls | Size | d20 | P50 | Fidelity |
|---|---|---|---|---|
| walnut | 180 mm | fill | $62 | 4/5 |
| walnut | 165 mm | fill (this build) | $59 | 4/5 |
| birch | 165 mm | fill | $57 | ~3/5 (no walnut/birch contrast) |
| walnut | 180 mm | vector-engraved | $54 | ~3.5/5 (1 mm d20 lines, not bold) |
| walnut | 165 mm | vector-engraved | $52 | ~3.5/5 |
| birch | 180 mm | vector-engraved | $51 | ~2.5-3/5 |
| birch | 165 mm | vector-engraved | $49 | ~2.5-3/5 |

costing.py has no score / vector-engrave rate: the vector option prices the d20's 25.9 in of line at the birch cut rate ($0.15/in = $3.89), added to the EXTRAS figure (closest supported option, no shared file edited). Module switches: `D20_MODE = "score"` (writes `06_Production_Files/hex-dice-tray-flatpack/hex-dice-tray-flatpack__base__SCORE-d20-vector-engrave.dxf`, a SCORE layer on the base outline, because export.py has no score layer), `WALL_MAT = "birch_3"`, `R = SIDE = 90.0`. Nothing reaches $49 at 4/5: the walnut walls cost ~$1.30 more than birch, and the bold d20 is only bold as a raster fill billed by its bounding box. A real Pololu quote on the fill engraving is the lever. A felt liner, if wanted, is a bought self-adhesive sheet (not in this price).

**Vendor split.** Ponoko: the 6 walnut walls (Pololu has no walnut). Pololu: the birch base, cut and engraved. To ship in one package, Ponoko can also cut and engrave the birch base (Ponoko stock); costing.py prices both at the same rates either way. With birch walls the whole kit is one Pololu material.

**Fulfilment / touch points**

| Step | Who |
|---|---|
| Cut the 6 walnut walls, pack flat | Fabricator (Ponoko) |
| Cut + engrave the birch base with the customer's name and class line, pack flat | Fabricator (Pololu, or Ponoko for one package) |
| Glue sachet, 6 clear bumper feet, flat mailer, care card | Hardware supplier / fabricator packs them with the kit |
| Assembly (slide walls into the base notches, glue the corner fingers) | Customer |
| Per-order name and class text into the base file | Andrew, until a web order form fills NAME / CLASS_LINE and re-runs `python run_kits.py hex-dice-tray-flatpack` |
"""


@product
def hex_dice_tray_flatpack(name=NAME, line2=CLASS_LINE):
    parts = []
    fill, segs = artwork(name, line2)
    base = base_shape()
    if segs:
        write_score_files(base, segs)
    else:                    # fill mode: drop score files left by an earlier score-mode run
        for f in (os.path.join(ROOT, "06_Production_Files", SLUG, f"{SLUG}__base__SCORE-d20-vector-engrave.dxf"),
                  os.path.join(ROOT, "05_3D_Models", SLUG, f"{SLUG}.score.json")):
            if os.path.exists(f):
                os.remove(f)
    parts.append(Part("base", "birch_3", base, engrave=fill,
                      poses=[Pose((0, 0, 0), (0, 0, ROT))],
                      note="Engrave face up. 6 edge notches take the wall tabs."))
    wposes = []
    for phi, (mx, my) in edges():
        d = (math.sin(math.radians(phi)), -math.cos(math.radians(phi)))
        o = (mx - SIDE / 2 * d[0], my - SIDE / 2 * d[1])
        wposes.append(Pose((*rot(*o), TB), (90, 0, phi - 90 + ROT)))
    parts.append(Part("wall", WALL_MAT, wall_shape(), poses=wposes,
                      note="6 identical walls. Tabs down; the finger pattern makes every corner complementary."))
    summary = (f"Flat-pack hexagonal dice-rolling tray, {2 * R:.0f} mm across the corners x {H + TB:.0f} mm tall "
               f"({2 * R / 25.4:.1f} x {(H + TB) / 25.4:.1f} in): six finger-jointed solid walnut walls tab into a "
               f"Baltic birch base engraved with a bold d20 outline and \"{name}\" / \"{line2}\". Dice not included.")
    prod = Product(
        SLUG, "Hex Dice Tray (Flat-Pack)", PRICE, "hobby", summary, parts, components=dice(),
        camera="top_3q", stand="table", priority=1,
        hardware=["Glue sachet (wood glue, ~3 ml) for the corner fingers",
                  "6 x clear self-adhesive bumper feet 8 mm (under the base corners)"],
        assembly=[
            "Peel any masking off the parts. Lay the engraved base face up.",
            "Take one wall, tab down, outside face toward you: its left end has a long finger at the bottom, its "
            "right end a long finger at the top. Slide its tab into an edge notch from the outside, so the wall's "
            "outer face is flush with the base edge.",
            "Fit the next wall to its right the same way: its left-end fingers drop between the first wall's "
            "right-end fingers. Work round the hexagon; the sixth wall closes the ring (slide it in from the outside).",
            "Lift the walls off one at a time, put a thin line of wood glue on the finger faces and the base under "
            "the wall, and push them back home. Wipe off squeeze-out with a damp cloth. Hold the ring with a rubber "
            "band or tape round the outside for 30 minutes.",
            "Stick the 6 bumper feet under the base corners. Roll for initiative.",
        ],
        sample_text=f"{name} / {line2}",
        personalization="NAME (line 1, up to ~7 characters at full 11 mm size; longer names shrink to fit, keep "
                        "them >= 6 mm, i.e. up to ~12 characters) and a class or title line (line 2, up to 14 "
                        "characters).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    return prod
