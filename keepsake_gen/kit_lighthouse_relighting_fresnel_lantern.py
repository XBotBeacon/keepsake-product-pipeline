"""Kit: Lighthouse Relighting Fresnel Lantern (MODEL_QUEUE row 124, PREMIUM tier). Rework 2 (2026-12-24).

Concept: 09_Ideabook/image_queue/out/concept/lighthouse-relighting-fresnel-lantern/main.png (+ in-use.png).
A lighthouse lantern room as a lit, turning desk piece, 150 W x 150 D x 240 H mm (README size):

  base     two stepped birch base plates (144 / 138 sq) under a 130 mm birch plinth box with a 134 mm top
           lip; the walnut gallery deck (150 sq) overhangs the plinth. The name is engraved straight into the
           plinth's front wall (HERON POINT LIGHT / RELIT 1874-2027, customer text) at a light burn.
  gallery  walnut deck with parallel plank score lines, 16 walnut balusters and a walnut top-rail ring.
  lantern  six slim open walnut posts with corbels (no glazing), six scrolled walnut spandrels, a two-layer
           walnut cornice.
  dome     nine walnut discs graded as a smooth parabolic dome (radius steps 0.7 -> 4.6 mm) under six raised
           walnut ribs that give it a smooth outline; a laminated walnut finial (collar, neck, 6-layer ball).
  lens     EIGHT 6 mm clear acrylic discs with three engraved prism rings each, on brass spacers and a 3 mm brass
           rod between two set-screw collars. The lower collar rides on a brass washer on a 6 mm clear acrylic
           light window; the rod runs up through the cornice and dome (upper bearing) into the finial: turn the
           finial and the Fresnel stack turns. A battery LED puck under the window lights the stack.

World axes: X right, -Y toward the viewer, Z up; the lantern axis is the Z axis.
"""
import math
import os
import re

from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import polylabel, unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from award_plaque_common import min_gap, min_stroke  # noqa: F401  (personalization geometry checks)

SLUG = "lighthouse-relighting-fresnel-lantern"

W3, B3, A6 = "walnut_3", "birch_3", "acrylic_clear_6"
TW, TB3, TA6 = (MATERIALS[k]["t"] for k in (W3, B3, A6))   # 3.2, 3.0, 6.0
CL = SLOT_CLEARANCE
PIN_SLIP = 3.3 / 2        # 3 mm brass rod, running clearance 0.3 mm
PIN_PRESS = 2.9 / 2       # press fit (finial)

LINE1, LINE2 = "HERON POINT LIGHT", "RELIT 1874-2027"

# ------------------------------------------------------------------ key sizes (mm)
DECK = 150.0                     # gallery deck square (the widest part)
DECK_R = 20.0
PL = 130.0                       # plinth wall square (outer); the deck overhangs it 10 mm a side
TOP = 134.0                      # plinth top lip
BASE1, BASE2 = 144.0, 138.0      # stepped base plates (bottom, upper)
WALL_H = 40.0
Z_BASE_TOP = 2 * TB3             # 6
Z_TOPPLATE = Z_BASE_TOP + WALL_H # 46
Z_DECK = Z_TOPPLATE + TB3        # 49
Z_DECK_TOP = Z_DECK + TW         # 52.2
Z_TOP = 240.0

# posts / lantern
N_POST = 6
POST_R0, POST_R1 = 34.0, 41.0    # radial extent of a post (walnut strip standing radially)
CORNICE_R = 46.0                 # cornice (ceiling) plate
POST_TAB = (35.5, 39.5)
POST_ANG = [-85.0 + 60.0 * k for k in range(N_POST)]   # a gap faces the 3/4 camera (about -110 deg)
ARC_W, ARC_H = 34.0, 17.0        # scrolled spandrel between posts
ARC_R_IN = 35.0

# rail
N_BAL = 16
BAL_R0, BAL_R1 = 67.0, 71.0
BAL_H = 24.0
RAIL_RO, RAIL_RI = 73.0, 65.0

# dome + finial
DOME_RADII = [33.0, 32.3, 31.0, 29.2, 26.8, 23.8, 20.2, 16.0, 11.4]
N_DOME = len(DOME_RADII)
RIB_PROUD = 2.2
RIB_ANG = [-85.0 + 60.0 * k for k in range(6)]          # six ribs, one over each post
BALL_R = 9.6
FINIAL_R = [6.5, 4.0] + [round(math.sqrt(BALL_R ** 2 - ((k - 2.5) * TW) ** 2), 2) for k in range(6)]
WASHER = 0.5

# vertical stack from the top down
Z_FINIAL = Z_TOP - len(FINIAL_R) * TW               # 214.4
Z_DOME_TOP = Z_FINIAL - WASHER
Z_DOME = Z_DOME_TOP - N_DOME * TW
Z_CEIL = Z_DOME - TW                                # 181.9 (cornice underside = post tops)
POST_H = Z_CEIL - Z_DECK_TOP                        # 129.7

# rod + lens stack
ROD_L = 200.0
ROD_TOP = Z_TOP - TW - 0.3                          # just under the solid top layer of the finial
ROD_BOT = ROD_TOP - ROD_L                           # the lower end hangs free inside the plinth
WINDOW_R = 28.0                                     # 6 mm clear acrylic light window in the deck hole
DECK_HOLE_R = 28.5
TOP_HOLE_R = 24.0
BASE_HOLE_R = 39.0                                  # puck stands on the table through the base plates
LENS_N = 8
LENS_R = 24.0
LENS_RINGS = (8.0, 14.0, 20.0)
RING_W = 0.6
SPACER_L, SPACER_OD = 8.0, 6.0
COLLAR_OD, COLLAR_W = 8.0, 5.0
Z_WASHER0 = Z_DECK + TA6                            # 55: thrust washer on the light window
Z_COLLAR0 = Z_WASHER0 + WASHER                      # 55.5: the lower collar rides on the washer
Z_LENS0 = Z_COLLAR0 + COLLAR_W                      # 60.5
LENS_PITCH = TA6 + SPACER_L                         # 14
LENS_Z = [Z_LENS0 + i * LENS_PITCH for i in range(LENS_N)]
Z_COLLAR1 = LENS_Z[-1] + TA6                        # 164.5 (top collar ends 9 mm under the ceiling)

# name (engraved on the plinth front wall)
FONT = "display_semibold"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-SemiBold.ttf"))
CAP = 9.5
LINE_GAP = 5.5
TEXT_BOX_W = 122.0
TRACK = 0.3                 # mm between letters (opens the letter gaps before condensing)
MIN_SCALE = 0.83            # horizontal condensing floor: keeps stems >= 1.7 / gaps >= 0.7 mm
CROTCH_R = 0.35
MIN_STEM, MIN_HAIR, MIN_GAP = 1.7, 0.5, 0.7
DENY = ("UNIVERSITY", "COLLEGE", "STATE PARK", "INSTITUTE", "ACADEMY", "U OF ", "COAST GUARD", "USCG",
        "NATIONAL PARK", "NPS", "SCHOOL", "CLUB", "ASSOCIATION", "SOCIETY", "FOUNDATION", "INC", "LLC")


# ================================================================ helpers
def vpose(psi_deg, x, y, z):
    """Vertical part: local x runs along direction psi (deg from +X), local y is world Z,
    thickness runs along (sin psi, -cos psi)."""
    return Pose((x, y, z), (90.0, 0.0, psi_deg))


def radial_pose(phi_deg, t, z):
    """Vertical part standing in the radial plane at angle phi; its local x is the radius, centred on its thickness."""
    a = math.radians(phi_deg)
    return vpose(phi_deg, -t / 2 * math.sin(a), t / 2 * math.cos(a), z)


def radial_mortise(phi_deg, r0, r1, t):
    """Mortise (plate coords, centred on the axis) for a radial tab spanning r0..r1, thickness t."""
    m = box(r0 - CL / 2, -(t + CL) / 2, r1 + CL / 2, (t + CL) / 2)
    return affinity.rotate(m, phi_deg, origin=(0, 0))


def disc(r, hole_r=None, res=96):
    g = Point(0, 0).buffer(r, quad_segs=max(8, res // 4))
    if hole_r:
        g = g.difference(Point(0, 0).buffer(hole_r, quad_segs=12))
    return g


# ================================================================ lettering
def _run(s):
    g = G.text(s, FONT, CAP, 0.0, 0.0, "left", tracking=TRACK)
    return g.buffer(CROTCH_R, join_style=1).buffer(-CROTCH_R, join_style=1)


def _natural(s):
    g = _run(s)
    return 0.0 if g.is_empty else g.bounds[2] - g.bounds[0]


def check_text(s, label):
    if not s.strip():
        raise ValueError(f"{label}: empty")
    u = " " + " ".join(re.findall(r"[A-Z0-9]+", s.upper())) + " "
    for w in DENY:
        if " " + w.strip() + " " in u:
            raise ValueError(f"{label}: '{s}' contains '{w.strip()}' (institution / brand words go to NEEDS_REVIEW)")


def line_scale(s):
    w = _natural(s)
    k = min(1.0, TEXT_BOX_W / w) if w else 1.0
    if k < MIN_SCALE - 1e-6:
        raise ValueError(f"'{s}' is too long for the nameplate at {CAP} mm serif caps "
                         f"(needs {k:.2f} condensing, floor {MIN_SCALE})")
    return k


def name_text(line1, line2):
    """Both lines share one horizontal scale (the longer line sets it), centred on the front wall."""
    k = min(line_scale(line1), line_scale(line2))
    block = CAP * 2 + LINE_GAP
    base1 = WALL_H / 2 + block / 2 - CAP
    base2 = base1 - LINE_GAP - CAP
    out = []
    for s, b in ((line1, base1), (line2, base2)):
        g = affinity.scale(_run(s), k, 1.0, origin=(0, 0))
        minx, _, maxx, _ = g.bounds
        out.append(affinity.translate(g, PL / 2 - (minx + maxx) / 2, b))
    return unary_union(out), k


def min_stem(g):
    """Thinnest main stem (mm): each glyph's widest inscribed circle (tall glyphs only)."""
    ps = [p for p in G.polys(g) if p.area > 0]
    if not ps:
        return 99.0
    tall = max(p.bounds[3] - p.bounds[1] for p in ps)
    ws = [2 * polylabel(p, tolerance=0.02).distance(p.exterior) for p in ps
          if p.bounds[3] - p.bounds[1] >= 0.5 * tall]
    return min(ws) if ws else 99.0


# ================================================================ plinth
WTAB_W = 20.0


def wall_shape(length):
    """Plinth wall: one centred tab up into the top plate (locates the box square); butt-glued elsewhere."""
    g = G.rect(length, WALL_H)
    tab = box(length / 2 - WTAB_W / 2, WALL_H - 0.01, length / 2 + WTAB_W / 2, WALL_H + TB3)
    return unary_union([g, tab])


def wall_mortises(clr):
    h = PL / 2
    L, Wd = WTAB_W + clr, TB3 + clr
    return unary_union([box(-L / 2, -h, L / 2, -h + Wd), box(-L / 2, h - Wd, L / 2, h),
                        box(-h, -L / 2, -h + Wd, L / 2), box(h - Wd, -L / 2, h, L / 2)])


def front_wall(line1=LINE1, line2=LINE2):
    check_text(line1, "line1")
    check_text(line2, "line2")
    eng, k = name_text(line1, line2)
    st, hr, gp = min_stem(eng), min_stroke(eng), min_gap(eng)
    if st < MIN_STEM - 1e-6 or hr < MIN_HAIR - 1e-6 or gp < MIN_GAP - 1e-6:
        raise ValueError(f"engraving under the serif floor: stem {st:.2f} / hairline {hr:.2f} / gap {gp:.2f} mm")
    h = PL / 2
    return Part("wall_front", B3, wall_shape(PL), engrave=eng, engrave_render="eng_burn",
                poses=[vpose(0, -h, -h + TB3, Z_BASE_TOP)],
                note=f"Name engraved \"{line1} / {line2}\" ({CAP} mm serif caps, x{k:.2f} width) at a LIGHT burn "
                     "(tan-brown, not black)")


def plinth_parts(line1=LINE1, line2=LINE2):
    h = PL / 2
    side_len = PL - 2 * TB3
    return [
        Part("base_lower", B3, G.rrect(BASE1, BASE1, 2.0, -BASE1 / 2, -BASE1 / 2).difference(disc(BASE_HOLE_R)),
             poses=[Pose((0, 0, 0))], note="Bottom step; the LED puck stands on the table in the hole"),
        Part("base_upper", B3, G.rrect(BASE2, BASE2, 2.0, -BASE2 / 2, -BASE2 / 2).difference(disc(BASE_HOLE_R)),
             poses=[Pose((0, 0, TB3))], note="Second step: glue centred on base_lower"),
        front_wall(line1, line2),
        Part("wall_back", B3, wall_shape(PL), poses=[vpose(180, h, h - TB3, Z_BASE_TOP)]),
        Part("wall_left_right", B3, wall_shape(side_len),
             poses=[vpose(90, h - TB3, -side_len / 2, Z_BASE_TOP), vpose(-90, -h + TB3, side_len / 2, Z_BASE_TOP)],
             note="Fit between the front and back walls"),
        Part("top_plate", B3,
             G.rrect(TOP, TOP, 2.0, -TOP / 2, -TOP / 2).difference(
                 unary_union([wall_mortises(CL), disc(TOP_HOLE_R)])),
             poses=[Pose((0, 0, Z_TOPPLATE))],
             note="Top lip: the four wall tabs come through flush; the deck covers it"),
    ]


# ================================================================ gallery
def bal_angles():
    return [360.0 / N_BAL * (k + 0.5) for k in range(N_BAL)]


def deck_parts():
    deck = G.rrect(DECK, DECK, DECK_R, -DECK / 2, -DECK / 2)
    cuts = [disc(DECK_HOLE_R)]
    cuts += [radial_mortise(p, *POST_TAB, TW) for p in POST_ANG]
    cuts += [radial_mortise(a, BAL_R0 + 0.75, BAL_R1 - 0.75, TW) for a in bal_angles()]
    deck = deck.difference(unary_union(cuts))
    # parallel plank score lines (left-right), outside the post ring
    keep = deck.buffer(-2.5).difference(disc(POST_R1 + 2.0)).difference(
        unary_union([radial_mortise(b, BAL_R0, BAL_R1, TW).buffer(1.6) for b in bal_angles()] +
                    [radial_mortise(p, *POST_TAB, TW).buffer(1.6) for p in POST_ANG]))
    lines = []
    for k in range(-5, 6):
        y = 14.0 * k
        seg = LineString([(-80, y), (80, y)]).intersection(keep)
        for s in getattr(seg, "geoms", [seg]):
            if isinstance(s, LineString) and s.length > 3:
                lines.append(s)
    parts = [Part("gallery_deck", W3, deck, open_cuts=lines, poses=[Pose((0, 0, Z_DECK))],
                  note="Overhangs the plinth; post and baluster tabs drop into it; the light window sits in the hole")]
    bal = unary_union([G.rect(BAL_R1 - BAL_R0, BAL_H, BAL_R0, 0),
                       box(BAL_R0 + 0.75, -TW, BAL_R1 - 0.75, 0.01)])
    parts.append(Part("baluster", W3, bal, poses=[radial_pose(a, TW, Z_DECK_TOP) for a in bal_angles()],
                      note="16 per kit; tab into the deck, glue the top rail on their flat tops"))
    parts.append(Part("top_rail", W3, disc(RAIL_RO).difference(disc(RAIL_RI)),
                      poses=[Pose((0, 0, Z_DECK_TOP + BAL_H))], note="Glue onto the 16 baluster tops"))
    parts.append(Part("light_window", A6, disc(WINDOW_R, PIN_SLIP), poses=[Pose((0, 0, Z_DECK))],
                      note="Clear 6 mm: drops into the deck hole onto the plinth top; lower rod bearing"))
    return parts


# ================================================================ lantern
def post_shape():
    pts = [(POST_R0, 0.0), (POST_R1, 0.0), (POST_R1, POST_H - 14.0)]
    for k in range(1, 13):
        u = k / 12
        pts.append((POST_R1 + (CORNICE_R - 0.5 - POST_R1) * (1 - math.cos(u * math.pi / 2)) ** 0.8,
                    POST_H - 14.0 + 14.0 * math.sin(u * math.pi / 2)))
    pts.append((POST_R0, POST_H))
    g = Polygon(pts).buffer(0)
    tabs = [box(POST_TAB[0], -TW, POST_TAB[1], 0.01), box(POST_TAB[0], POST_H - 0.01, POST_TAB[1], POST_H + TW)]
    return unary_union([g] + tabs)


def arch_shape():
    """Scrolled spandrel: a top band, a pendant drop in the middle and two curled scroll ends."""
    W, H = ARC_W, ARC_H
    band = 4.0
    g = G.rect(W, H)
    # the big concave sweep from each scroll up to the band
    g = g.difference(affinity.scale(Point(W / 2, 0).buffer(1.0, quad_segs=48), W / 2 - 3.2, H - band - 0.5,
                                    origin=(W / 2, 0)))
    # scroll ends: round knobs with an eye, and a pendant drop under the band
    knob_r = 3.4
    for cx in (knob_r, W - knob_r):
        g = g.union(Point(cx, knob_r + 0.6).buffer(knob_r, quad_segs=16))
    g = g.union(Point(W / 2, H - band - 1.2).buffer(3.0, quad_segs=16))
    g = g.intersection(G.rect(W, H)).buffer(0)
    tab = box(W / 2 - 5, H - 0.01, W / 2 + 5, H + TW)
    return unary_union([g, tab])


def arch_poses():
    out = []
    for p in POST_ANG:
        phi = math.radians(p + 30.0)
        psi = p + 30.0 + 90.0
        tx, ty = -math.sin(phi), math.cos(phi)       # tangent
        cx, cy = ARC_R_IN * math.cos(phi), ARC_R_IN * math.sin(phi)
        out.append(vpose(psi, cx - tx * ARC_W / 2, cy - ty * ARC_W / 2, Z_CEIL - ARC_H))
    return out


def arch_mortise(p):
    phi = p + 30.0
    m = box(-(10 + CL) / 2, ARC_R_IN - CL / 2, (10 + CL) / 2, ARC_R_IN + TW + CL / 2)
    return affinity.rotate(m, phi - 90.0, origin=(0, 0))


def lantern_parts():
    parts = [Part("post", W3, post_shape(), poses=[radial_pose(p, TW, Z_DECK_TOP) for p in POST_ANG],
                  note="Six open posts (no glazing); tab into the deck and the cornice; corbel faces out")]
    parts.append(Part("spandrel_scroll", W3, arch_shape(), poses=arch_poses(),
                      note="Scrolled spandrel between two posts; its tab goes up into the cornice"))
    cornice = disc(CORNICE_R, PIN_SLIP).difference(unary_union(
        [radial_mortise(p, *POST_TAB, TW) for p in POST_ANG] + [arch_mortise(p) for p in POST_ANG]))
    parts.append(Part("cornice", W3, cornice, poses=[Pose((0, 0, Z_CEIL))],
                      note="Ceiling layer 1: post and spandrel tabs; upper rod bearing with the dome"))
    return parts


def dome_profile():
    """Stepped dome cross-section in (r, z) from the dome base (z = 0)."""
    return unary_union([box(0, i * TW, r, (i + 1) * TW) for i, r in enumerate(DOME_RADII)])


def rib_shape():
    """Raised rib: fills the dome's steps and stands RIB_PROUD outside a smooth curve through their corners."""
    corners = [(DOME_RADII[0], 0.0)] + [(r, (i + 1) * TW) for i, r in enumerate(DOME_RADII)] + [(0, N_DOME * TW)]
    hull = MultiPoint(corners + [(0, 0)]).convex_hull
    rib = hull.buffer(RIB_PROUD, quad_segs=16).difference(dome_profile())
    rib = rib.intersection(box(FINIAL_R[0] + 2.0, 0.0, 60.0, 60.0))
    rib = max(G.polys(rib), key=lambda p: p.area)
    return rib.buffer(0.3).buffer(-0.3)


def dome_parts():
    parts = []
    for i, r in enumerate(DOME_RADII):
        parts.append(Part(f"dome_{i + 1}", W3, disc(r, PIN_SLIP), poses=[Pose((0, 0, Z_DOME + i * TW))],
                          note="Dome layer: glue centred (the rod keeps the stack concentric)"))
    parts.append(Part("dome_rib", W3, rib_shape(), poses=[radial_pose(a, TW, Z_DOME) for a in RIB_ANG],
                      note="Six raised ribs: glue into the steps over the posts, stepped edge inward"))
    for i, r in enumerate(FINIAL_R):
        hole = None if i == len(FINIAL_R) - 1 else PIN_PRESS
        parts.append(Part(f"finial_{i + 1}", W3, disc(r, hole, res=64), poses=[Pose((0, 0, Z_FINIAL + i * TW))],
                          note="Finial collar: press onto the rod. Turn the finial to turn the lens"
                          if i == 0 else "Finial layer (glue the collar, neck and ball stack; top layer solid)"))
    return parts


# ================================================================ lens
def lens_rings():
    return unary_union([disc(r + RING_W / 2).difference(disc(r - RING_W / 2)) for r in LENS_RINGS])


def lens_parts():
    return [Part("fresnel_lens", A6, disc(LENS_R, 3.1 / 2), engrave=lens_rings(),
                 poses=[Pose((0, 0, z)) for z in LENS_Z],
                 note="EIGHT clear 6 mm lens discs; three engraved prism rings each (they catch the LED light)")]


def components():
    return [Component("brass_rod_3x200", "cyl", (1.5, ROD_L), "brass", [Pose((0, 0, ROD_BOT))]),
            Component("brass_spacer_6x8", "cyl", (SPACER_OD / 2, SPACER_L), "brass",
                      [Pose((0, 0, z + TA6)) for z in LENS_Z[:-1]]),
            Component("brass_collar_3mm", "cyl", (COLLAR_OD / 2, COLLAR_W), "brass",
                      [Pose((0, 0, Z_COLLAR0)), Pose((0, 0, Z_COLLAR1))]),
            Component("brass_washer_m3", "cyl", (3.5, WASHER), "brass",
                      [Pose((0, 0, Z_DOME_TOP)), Pose((0, 0, Z_WASHER0))]),
            # bought LED puck (warm white, battery, remote): stands on the table inside the plinth
            Component("led_puck_light", "cyl", (35.0, 24.0), "cream", [Pose((0, 0, 0.5))])]


# ================================================================ product
FULFILMENT = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut, score and engrave every part (walnut 3.2, birch 3, clear acrylic 6); pack flat by sheet | "
    "Fabricator (Pololu cuts birch + acrylic; walnut from Ponoko, or Pololu special order) | No finishing by us |\n"
    "| Hardware bag: 3 x 200 mm brass rod, 7 brass spacers 6 OD x 8 mm (3.2 bore), 2 brass shaft collars 3 mm "
    "bore with set screws + 1.5 mm hex key, 2 brass M3 washers, warm-white battery LED puck light with remote, "
    "wood-glue sachet | Hardware supplier (catalog, drop-ship) | Pre-counted bag by kit SKU |\n"
    "| Assembly (about 60 min + glue time) | Customer | Printed card / QR video |\n"
    "| Per-order name (2 lines on the front wall) | personalize.py --csv | Writes the wall_front DXF/SVG + packing "
    "slip; risky or over-long text goes to NEEDS_REVIEW.csv. Andrew only answers NEEDS_REVIEW rows |\n"
    "| First article / test cut (tab fits, rod running clearance 3.3 mm, finial press fit 2.9 mm, collar heights, "
    "light-burn engraving tone) | Andrew (once) | Fold into the batched test-cut order |\n\n"
    "No stain or paint. Optional customer finish: Danish oil on the walnut.")


def build(line1=LINE1, line2=LINE2):
    return lantern_relight(line1, line2)


@product
def lantern_relight(line1=LINE1, line2=LINE2):
    parts = plinth_parts(line1, line2) + deck_parts() + lantern_parts() + dome_parts() + lens_parts()
    return Product(
        SLUG, "Lighthouse Relighting Fresnel Lantern", 299, "gift",
        f"A lighthouse lantern room you can light and turn: {DECK:.0f} x {DECK:.0f} x {Z_TOP:.0f} mm "
        f"({DECK / 25.4:.1f} x {DECK / 25.4:.1f} x {Z_TOP / 25.4:.1f} in). Eight 6 mm clear acrylic Fresnel lens "
        "discs with engraved prism rings on a brass rod, lit from below by an LED in the stepped birch plinth and "
        "turned by the walnut finial; six slim open walnut posts with scrolled spandrels, a walnut gallery deck and "
        "railing overhanging the plinth, a ribbed walnut dome, and the name engraved on the plinth: "
        f"\"{line1} / {line2}\".",
        parts, components=components(), priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x brass round rod 3 mm x 200 mm",
            "7 x brass round spacer, unthreaded, 6 mm OD x 8 mm long, 3.2 mm bore",
            "2 x brass shaft collar, 3 mm bore, 8 mm OD x 5 mm, with set screw (+ 1.5 mm hex key)",
            "2 x brass flat washer M3 (lens thrust washer + finial washer)",
            "1 x warm-white (2700 K) battery LED puck light, about 70 mm dia x 24 mm or less, with remote",
            "Wood glue sachet",
        ],
        assembly=[
            "Base: glue base_upper centred on base_lower (the holes line up).",
            "Plinth: glue the two side walls between the front (engraved) and back walls, tabs up, square on the "
            "table. Fit the four wall tabs into the top plate and glue. Glue the box centred on the base.",
            "Gallery: glue the walnut deck centred on the top plate. Push the 16 balusters into the deck and glue "
            "the top rail on their tops. Drop the clear light window into the deck hole.",
            f"Lens: peel the film off the lenses. Slide collar 1 onto the rod and tighten its set screw with the "
            f"collar's lower face {Z_COLLAR0 - ROD_BOT:.0f} mm from the rod's lower end. Then add lens, spacer, "
            "lens ... ending with the eighth lens, and collar 2 (push it down on the stack and tighten).",
            "Lay one brass washer on the light window, centred on its hole, then lower the rod through the washer "
            "and the window until collar 1 rests on the washer: the stack stands on the window and turns freely.",
            "Stand the six posts in the deck (corbels outward) around the lens stack. Glue the six scrolled "
            "spandrels into the cornice, then glue the nine dome layers on it in order, centred on the "
            "rod hole (slide them over the rod to line them up), and the six ribs into the steps, one above each post. "
            "Lower the roof over the rod onto the post tabs.",
            "Drop the second brass washer over the rod, then press the finial (collar, neck and ball glued "
            "beforehand, solid layer on top) onto the rod until it just clears the washer. Turn the finial: the "
            "lens stack turns.",
            "Light: switch the puck on with its remote, stand it on the table and lower the lantern over it so the "
            "puck sits in the base hole. Lift the lantern off to change the batteries.",
        ],
        sample_text=f"{line1} / {line2}",
        personalization="Name on the plinth front: line 1 = the light's name (up to about 18 characters), "
                        "line 2 = a short date line (e.g. RELIT 1874-2027).",
        process_notes=(
            "PREMIUM tier; price set at Step 0 from cost to a 50% margin (see BUILD_NOTES.md). "
            "Vendor split: birch 3 and clear acrylic 6 are Pololu stock; walnut 3.2 is Ponoko stock "
            "(costing.py prices it on Pololu's special-order estimate). "
            "Engraving: the name on wall_front at a LIGHT power setting (tan-brown) and the lens prism rings "
            "(frosted). Deck planks are vector score lines. "
            "Tolerances: rod holes 3.3 mm (running), finial 2.9 mm (press), lens 3.1 mm (slip, clamped by collars). "
            "Mechanism: lower bearing = 6 mm clear acrylic window + collar on a brass thrust washer; upper bearing = "
            "cornice + 9 dome layers (32 mm of walnut); axial stops = the washer below, the finial above. "
            "The 3D model shows the lens lit; the real LED lights it from below through the clear window."
            + FULFILMENT),
    )
