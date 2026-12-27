"""Kit: Lighthouse Relighting Fresnel Lantern B (price-policy-B simplified version, 2026-12-24).

Separate kit; the held original (lighthouse-relighting-fresnel-lantern, MODEL_QUEUE row 124) is untouched. Code is
copied from kit_lighthouse_relighting_fresnel_lantern.py, not imported.
Design: 09_Ideabook/reshoot_b/RESHOOT_B_lighthouse-relighting-fresnel-lantern.md, target $149, 116 x 116 x 180 mm (midcheck round 2).
Look target: 09_Ideabook/image_queue/out/concept/lighthouse-relighting-fresnel-lantern/main.png as changed by the B brief.

  base     one birch base plate (116 sq, r 30 corners) under a 100 mm birch plinth box (4 walls, 36 tall): a visible
           8 mm step. The walnut gallery deck (116 sq, r 30 corners) overhangs the plinth 8 mm a side. The name is
           engraved into the front wall on TWO lines (B-brief text: HERON POINT / RELIT 2027) at a light burn.
  gallery  plain walnut deck (no plank scores: their cut length paid for the dome), 6 walnut balusters standing
           between the posts (30 deg off) and a walnut rail ring.
  lantern  six plain slim open walnut posts (no glazing, no spandrels), a walnut cornice.
  dome     five graded walnut discs sampled on a half-ellipse at mid-layer height (stacked-contour look) under four
           walnut rib fins whose outer edge is the smooth curve; a 3-layer walnut ball finial.
  lens     FOUR 6 mm clear acrylic discs (40 dia, three engraved prism rings each) on brass spacers and a 3 mm brass
           rod between two set-screw collars. The lower collar rides on a brass washer on a 6 mm clear acrylic light
           window glued over the deck's light hole; the rod runs up through the cornice and dome (upper bearing) into
           the finial: turn the finial and the lens stack turns. A battery LED puck in the plinth lights it.

World axes: X right, -Y toward the viewer, Z up; the lantern axis is the Z axis.
"""
import math
import os
import re

from shapely import affinity
from shapely.geometry import Point, box
from shapely.ops import polylabel, unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from award_plaque_common import min_gap, min_stroke  # noqa: F401  (personalization geometry checks)

SLUG = "lighthouse-relighting-fresnel-lantern-b"

# OUTPUT PATHS rule: every folder this kit's files land in (written by run_kits / blender_build) is under ROOT.
_ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
for _d in (os.path.join(_ROOT, "06_Production_Files", SLUG), os.path.join(_ROOT, "05_3D_Models", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

W3, B3, A6 = "walnut_3", "birch_3", "acrylic_clear_6"
TW, TB3, TA6 = (MATERIALS[k]["t"] for k in (W3, B3, A6))   # 3.2, 3.0, 6.0
CL = SLOT_CLEARANCE
PIN_SLIP = 3.3 / 2        # 3 mm brass rod, running clearance 0.3 mm
PIN_PRESS = 2.9 / 2       # press fit (finial)

LINE1, LINE2, LINE3 = "HERON POINT", "", "RELIT 2027"   # B-brief text (two lines); line 2 is an optional extra

# ------------------------------------------------------------------ key sizes (mm)
DECK = 116.0                     # gallery deck square (the widest part)
DECK_R = 30.0                    # rounded like the concept's deck; keeps the 3/4 silhouette in band
PL = 100.0                       # plinth wall square (outer); the deck overhangs it 8 mm a side
BASE = 116.0                     # base plate: a visible 8 mm step around the plinth
BASE_R = 30.0
WALL_H = 36.0
Z_WALL = TB3                     # 3
Z_DECK = Z_WALL + WALL_H         # 39
Z_DECK_TOP = Z_DECK + TW         # 42.2
Z_TOP = 180.0

# posts / lantern
N_POST = 6
POST_R0, POST_R1 = 29.0, 34.0    # radial extent of a post (walnut strip standing radially)
CORNICE_R = 41.0
POST_TAB = (30.0, 33.0)
POST_ANG = [-85.0 + 60.0 * k for k in range(N_POST)]   # a gap faces the 3/4 camera (about -110 deg)

# rail: balusters sit between the posts (30 deg off), never in line with them
N_BAL = 6
BAL_ANG = [p + 30.0 for p in POST_ANG] if N_BAL == 6 else [p + 15.0 + 30.0 * j for p in POST_ANG for j in (0, 1)]
BAL_R0, BAL_R1 = 46.0, 50.0
BAL_H = 20.0
RAIL_RO, RAIL_RI = 51.0, 45.0

# dome + finial: five discs sampled on a half-ellipse at mid-layer height, four rib fins with the smooth outline
DOME_A, DOME_B = 37.5, 18.0
N_DOME = 5
DOME_RADII = [round(DOME_A * math.sqrt(1 - ((k + 0.5) * 3.2 / DOME_B) ** 2), 1) for k in range(N_DOME)]
RIB_ANG = [-65.0, 25.0, 115.0, -155.0]                  # 4 ribs, the two front ones 45 deg either side of the camera
RIB_A, RIB_B = 40.25, 22.5                              # fins' smooth outer half-ellipse: 2.06-2.48 mm over the disc corners
RIB_TOP = 2.0                                           # the fin's top end runs into the top disc 2 mm proud of it
RIB_R_IN = 19.0                                         # fins end just inside the top disc edge (r 22.5)
FINIAL_R = [4.0, 6.5, 4.0]                              # laminated ball (8 / 13 / 8)
WASHER = 0.5

# vertical stack from the top down
Z_FINIAL = Z_TOP - len(FINIAL_R) * TW               # 172.2
Z_DOME_TOP = Z_FINIAL - WASHER                      # 168.5
Z_DOME = Z_DOME_TOP - N_DOME * TW                   # 152.5
Z_CEIL = Z_DOME - TW                                # 149.3 (cornice underside = post tops)
POST_H = Z_CEIL - Z_DECK_TOP                        # 107.1

# rod + lens stack
DECK_HOLE_R = 12.0                                  # light hole in the deck, under the window
WINDOW_R = 18.0                                     # 6 mm clear light window glued on the deck
BASE_HOLE_R = 21.0                                  # the 40 mm puck stands on the table through the base plate
LENS_N = 4
LENS_R = 20.0
LENS_RINGS = ((5.0, 0.7), (8.0, 0.5), (11.0, 0.4))       # (radius, width): engraving is billed at 6x the inked
# area here (the cap binds, not the bounding box), so the width goes to the inner rings and stays within budget
SPACER_L, SPACER_OD = 18.0, 6.0
COLLAR_OD, COLLAR_W = 8.0, 5.0
Z_WINDOW = Z_DECK_TOP
Z_WASHER0 = Z_WINDOW + TA6                          # 48.2
Z_COLLAR0 = Z_WASHER0 + WASHER                      # 48.7
Z_LENS0 = Z_COLLAR0 + COLLAR_W                      # 53.7
LENS_PITCH = TA6 + SPACER_L                         # 24
LENS_Z = [Z_LENS0 + i * LENS_PITCH for i in range(LENS_N)]
Z_COLLAR1 = LENS_Z[-1] + TA6                        # 131.7 (top collar ends ~13 mm under the ceiling)
ROD_TOP = Z_FINIAL + 2 * TW - 0.3                   # ends inside finial layer 2 (layer 3 is solid)
ROD_L = 135.0
ROD_BOT = ROD_TOP - ROD_L                           # ~40.6: hangs just through the deck into the plinth

# name (engraved on the plinth front wall, two lines; an optional middle line fits only if the wall allows)
FONT = "display_semibold"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-SemiBold.ttf"))
CAP = 9.5
LINE_GAP = 4.5              # > 4 mm, so each line is its own engraving block
TEXT_BOX_W = 88.0           # 6 mm margins on the 100 mm wall
TRACK = 0.15                # the least tracking that keeps the 0.7 mm letter gap (0 gives 0.49)
MIN_SCALE = 0.85            # horizontal condensing floor: keeps stems >= 1.7 / gaps >= 0.7 mm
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
    a = math.radians(phi_deg)
    return vpose(phi_deg, -t / 2 * math.sin(a), t / 2 * math.cos(a), z)


def radial_mortise(phi_deg, r0, r1, t):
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


def check_text(s, label, required=True):
    if not s.strip():
        if required:
            raise ValueError(f"{label}: empty")
        return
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


def name_text(line1, line2, line3):
    """All lines share one horizontal scale (the longest sets it), centred on the front wall. line2 may be empty."""
    lines = [s for s in (line1, line2, line3) if s.strip()]
    k = min(line_scale(s) for s in lines)
    n = len(lines)
    block = CAP * n + LINE_GAP * (n - 1)
    if block > WALL_H - 8.0:
        raise ValueError(f"{n} lines need {block:.1f} mm; the {WALL_H:.0f} mm wall takes two lines")
    top = WALL_H / 2 + block / 2
    out = []
    for i, s in enumerate(lines):
        b = top - CAP - i * (CAP + LINE_GAP)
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
def wall_shape(length):
    """Plinth wall: a plain panel; the four walls are butt-glued into a box that is glued centred on the base."""
    return G.rect(length, WALL_H)


def front_wall(line1=LINE1, line2=LINE2, line3=LINE3):
    check_text(line1, "line1")
    check_text(line2, "line2", required=False)
    check_text(line3, "line3")
    eng, k = name_text(line1, line2, line3)
    st, hr, gp = min_stem(eng), min_stroke(eng), min_gap(eng)
    if st < MIN_STEM - 1e-6 or hr < MIN_HAIR - 1e-6 or gp < MIN_GAP - 1e-6:
        raise ValueError(f"engraving under the serif floor: stem {st:.2f} / hairline {hr:.2f} / gap {gp:.2f} mm")
    h = PL / 2
    txt = " / ".join(s for s in (line1, line2, line3) if s.strip())
    return Part("wall_front", B3, wall_shape(PL), engrave=eng, engrave_render="eng_burn",
                poses=[vpose(0, -h, -h + TB3, Z_WALL)],
                note=f"Name engraved \"{txt}\" ({CAP} mm serif caps, x{k:.2f} width) at a LIGHT burn "
                     "(tan-brown, not black)")


def plinth_parts(line1=LINE1, line2=LINE2, line3=LINE3):
    h = PL / 2
    side_len = PL - 2 * TB3
    return [
        Part("base_plate", B3,
             G.rrect(BASE, BASE, BASE_R, -BASE / 2, -BASE / 2).difference(disc(BASE_HOLE_R)),
             poses=[Pose((0, 0, 0))],
             note="Base step: glue the plinth box centred on it; the LED puck stands on the table in the hole"),
        front_wall(line1, line2, line3),
        Part("wall_back", B3, wall_shape(PL), poses=[vpose(180, h, h - TB3, Z_WALL)]),
        Part("wall_left_right", B3, wall_shape(side_len),
             poses=[vpose(90, h - TB3, -side_len / 2, Z_WALL), vpose(-90, -h + TB3, side_len / 2, Z_WALL)],
             note="Fit between the front and back walls"),
    ]


# ================================================================ gallery
def deck_parts():
    deck = G.rrect(DECK, DECK, DECK_R, -DECK / 2, -DECK / 2)
    cuts = [disc(DECK_HOLE_R)]
    cuts += [radial_mortise(p, *POST_TAB, TW) for p in POST_ANG]
    deck = deck.difference(unary_union(cuts))
    parts = [Part("gallery_deck", W3, deck, poses=[Pose((0, 0, Z_DECK))],
                  note="Overhangs the plinth; glue on the wall tops. Post tabs drop into it")]
    bal = G.rect(BAL_R1 - BAL_R0, BAL_H, BAL_R0, 0)
    parts.append(Part("baluster", W3, bal, poses=[radial_pose(a, TW, Z_DECK_TOP) for a in BAL_ANG],
                      note=f"{N_BAL} per kit, standing between the posts; glue on the deck, then glue the rail on "
                           "their tops"))
    parts.append(Part("top_rail", W3, disc(RAIL_RO).difference(disc(RAIL_RI)),
                      poses=[Pose((0, 0, Z_DECK_TOP + BAL_H))], note=f"Glue onto the {N_BAL} baluster tops"))
    parts.append(Part("light_window", A6, disc(WINDOW_R, PIN_SLIP), poses=[Pose((0, 0, Z_WINDOW))],
                      note="Clear 6 mm: glue centred over the deck's light hole; lower rod bearing"))
    return parts


# ================================================================ lantern
def post_shape():
    """Plain slim post with a tab at each end."""
    g = G.rect(POST_R1 - POST_R0, POST_H, POST_R0, 0)
    tabs = [box(POST_TAB[0], -TW, POST_TAB[1], 0.01), box(POST_TAB[0], POST_H - 0.01, POST_TAB[1], POST_H + TW)]
    return unary_union([g] + tabs)


def lantern_parts():
    parts = [Part("post", W3, post_shape(), poses=[radial_pose(p, TW, Z_DECK_TOP) for p in POST_ANG],
                  note="Six plain open posts (no glazing); tab into the deck and the cornice")]
    cornice = disc(CORNICE_R, PIN_SLIP).difference(unary_union(
        [radial_mortise(p, *POST_TAB, TW) for p in POST_ANG]))
    parts.append(Part("cornice", W3, cornice, poses=[Pose((0, 0, Z_CEIL))],
                      note="Ceiling: post tabs; upper rod bearing with the dome"))
    return parts


def dome_profile():
    """Stepped dome cross-section in (r, z) from the dome base (z = 0)."""
    return unary_union([box(0, i * TW, r, (i + 1) * TW) for i, r in enumerate(DOME_RADII)])


def rib_shape():
    """Rib fin: its outer edge is a smooth half-ellipse standing proud of the disc corners, its inner edge is
    notched to the disc steps, so it draws one smooth curve over the stacked contours."""
    a, b = RIB_A, RIB_B
    ell = affinity.scale(Point(0, 0).buffer(1.0, quad_segs=64), a, b, origin=(0, 0))
    z_cap = N_DOME * TW + RIB_TOP                       # taper: the fin's top flattens onto the top disc
    rib = ell.intersection(box(RIB_R_IN, 0.0, a + 1, z_cap)).difference(dome_profile())
    rib = max(G.polys(rib), key=lambda q: q.area)
    return rib.buffer(0.3).buffer(-0.3)


def dome_parts():
    parts = []
    for i, r in enumerate(DOME_RADII):
        parts.append(Part(f"dome_{i + 1}", W3, disc(r, PIN_SLIP), poses=[Pose((0, 0, Z_DOME + i * TW))],
                          note="Dome layer: glue centred (the rod keeps the stack concentric)"))
    for i, r in enumerate(FINIAL_R):
        hole = PIN_PRESS if i < 2 else None
        parts.append(Part(f"finial_{i + 1}", W3, disc(r, hole, res=64), poses=[Pose((0, 0, Z_FINIAL + i * TW))],
                          note="Finial: press onto the rod. Turn the finial to turn the lens"
                          if i == 0 else "Finial layer (glue the three layers first; layer 3 solid)"))
    parts.append(Part("dome_rib", W3, rib_shape(), poses=[radial_pose(a, TW, Z_DOME) for a in RIB_ANG],
                      note="Four rib fins: glue into the dome steps, notched edge inward, between the posts"))
    return parts


# ================================================================ lens
def lens_rings():
    return unary_union([disc(r + w / 2).difference(disc(r - w / 2)) for r, w in LENS_RINGS])


def lens_parts():
    return [Part("fresnel_lens", A6, disc(LENS_R, 3.1 / 2), engrave=lens_rings(),
                 poses=[Pose((0, 0, z)) for z in LENS_Z],
                 note="FOUR clear 6 mm lens discs; three engraved prism rings each (they catch the LED light)")]


def components():
    return [Component("brass_rod_3x135", "cyl", (1.5, ROD_L), "brass", [Pose((0, 0, ROD_BOT))]),
            Component("brass_spacer_6x18", "cyl", (SPACER_OD / 2, SPACER_L), "brass",
                      [Pose((0, 0, z + TA6)) for z in LENS_Z[:-1]]),
            Component("brass_collar_3mm", "cyl", (COLLAR_OD / 2, COLLAR_W), "brass",
                      [Pose((0, 0, Z_COLLAR0)), Pose((0, 0, Z_COLLAR1))]),
            Component("brass_washer_m3", "cyl", (3.5, WASHER), "brass",
                      [Pose((0, 0, Z_DOME_TOP)), Pose((0, 0, Z_WASHER0))]),
            # bought LED puck (warm white, battery, push switch): stands on the table inside the plinth
            Component("led_puck_light", "cyl", (20.0, 20.0), "cream", [Pose((0, 0, 0.5))])]


# ================================================================ product
EXTRAS_B = (9.0, "hardware bag (3 x 135 brass rod, 3 brass spacers 6 x 18, 2 brass shaft collars + hex key, "
                 "2 M3 washers), warm LED mini puck light (push switch, no remote), glue sachet, small kit box + card")

FULFILMENT = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut, score and engrave every part (walnut 3.2, birch 3, clear acrylic 6); pack flat by sheet | "
    "Fabricator (Pololu cuts birch + acrylic; walnut from Ponoko, or Pololu special order) | No finishing by us |\n"
    "| Hardware bag: 3 x 135 mm brass rod, 3 brass spacers 6 OD x 18 mm (3.2 bore), 2 brass shaft collars 3 mm "
    "bore with set screws + 1.5 mm hex key, 2 brass M3 washers, warm-white battery LED mini puck (about 40 mm dia, "
    "push switch), wood-glue sachet | Hardware supplier (catalog, drop-ship) | Pre-counted bag by kit SKU |\n"
    "| Assembly (about 40 min + glue time) | Customer | Printed card / QR video |\n"
    "| Per-order name (up to 3 lines on the front wall) | personalize.py --csv | Writes the wall_front DXF/SVG + "
    "packing slip; risky or over-long text goes to NEEDS_REVIEW.csv. Andrew only answers NEEDS_REVIEW rows |\n"
    "| First article / test cut (tab fits, rod running clearance 3.3 mm, finial press fit 2.9 mm, collar heights, "
    "light-burn engraving tone) | Andrew (once) | Fold into the batched test-cut order |\n\n"
    "No stain or paint. Optional customer finish: Danish oil on the walnut.")


def build(line1=LINE1, line2=LINE2, line3=LINE3):
    return lantern_relight_b(line1, line2, line3)


@product
def lantern_relight_b(line1=LINE1, line2=LINE2, line3=LINE3):
    parts = plinth_parts(line1, line2, line3) + deck_parts() + lantern_parts() + dome_parts() + lens_parts()
    txt = " / ".join(s for s in (line1, line2, line3) if s.strip())
    return Product(
        SLUG, "Lighthouse Relighting Fresnel Lantern (B)", 149, "gift",
        f"A compact lighthouse lantern room you can light and turn: {DECK:.0f} x {DECK:.0f} x {Z_TOP:.0f} mm "
        f"({DECK / 25.4:.1f} x {DECK / 25.4:.1f} x {Z_TOP / 25.4:.1f} in). Four 6 mm clear acrylic Fresnel lens "
        "discs with engraved prism rings on a brass rod, lit from below by an LED in the birch plinth and turned "
        "by the walnut finial; six slim open walnut posts, a walnut gallery deck and railing overhanging the plinth, "
        f"a stepped walnut dome with four smooth rib fins, and the name engraved on the plinth: \"{txt}\".",
        parts, components=components(), priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x brass round rod 3 mm x 135 mm",
            "3 x brass round spacer, unthreaded, 6 mm OD x 18 mm long, 3.2 mm bore",
            "2 x brass shaft collar, 3 mm bore, 8 mm OD x 5 mm, with set screw (+ 1.5 mm hex key)",
            "2 x brass flat washer M3 (lens thrust washer + finial washer)",
            "1 x warm-white (2700 K) battery LED mini puck light, about 40 mm dia x 20 mm or less, push switch",
            "Wood glue sachet",
        ],
        assembly=[
            "Plinth: glue the two side walls between the front (engraved) and back walls, square on the "
            "table. Glue the box centred on the base plate.",
            "Gallery: glue the walnut deck centred on the wall tops. Glue the clear light window centred over the "
            "deck's light hole (slide it onto the rod first to centre it, then take the rod out). Glue the "
            f"{N_BAL} balusters upright near the deck edge, each midway between two post slots, and glue the "
            "rail ring on their tops.",
            f"Lens: peel the film off the lenses. Slide collar 1 onto the rod and tighten its set screw with the "
            f"collar's lower face {Z_COLLAR0 - ROD_BOT:.0f} mm from the rod's lower end. Then add lens, spacer, "
            "lens ... ending with the fourth lens, and collar 2 (push it down on the stack and tighten).",
            "Lay one brass washer on the light window, centred on its hole, then lower the rod through the washer "
            "and the window until collar 1 rests on the washer: the stack stands on the window and turns freely.",
            "Stand the six posts in the inner deck slots around the lens stack. Glue the five dome "
            "layers on the cornice in order, centred on the rod hole (slide them over the rod to line them up), "
            "then glue the four rib fins into the steps, notched edge inward, each midway between two posts. "
            "Lower the roof over the rod onto the post tabs.",
            "Drop the second brass washer over the rod, then press the finial (three layers glued beforehand, the two "
            "holed layers at the bottom) onto the rod until it just clears the washer. Turn the finial: the lens stack turns.",
            "Light: switch the puck on, stand it on the table and lower the lantern over it so the puck sits in "
            "the base hole. Lift the lantern off to switch it off or change the batteries.",
        ],
        sample_text=txt,
        personalization="Name on the plinth front, two lines: line 1 = the light's name (up to about 12 characters), "
                        "line 2 = a short date line (e.g. RELIT 2027).",
        process_notes=(
            "Price-policy-B simplified version of the held lighthouse-relighting-fresnel-lantern ($299); price $149 "
            "set at Step 0 from cost to a 52% batch-10 margin (see BUILD_NOTES.md). "
            "Vendor split: birch 3 and clear acrylic 6 are Pololu stock; walnut 3.2 is Ponoko stock "
            "(costing.py prices it on Pololu's special-order estimate). "
            "Engraving: the name on wall_front at a LIGHT power setting (tan-brown) and the lens prism rings "
            "(frosted). "
            "Tolerances: rod holes 3.3 mm (running), finial 2.9 mm (press), lens 3.1 mm (slip, clamped by collars). "
            "Mechanism: lower bearing = 6 mm clear acrylic window + collar on a brass thrust washer; upper bearing = "
            "cornice + 5 dome layers (19 mm of walnut); axial stops = the washer below, the finial above. "
            "The 3D model shows the lens lit; the real LED lights it from below through the clear window."
            + FULFILMENT),
    )
