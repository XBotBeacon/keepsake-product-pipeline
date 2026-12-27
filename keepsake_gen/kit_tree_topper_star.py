"""Round 13 Christmas kit #138: 3D birch tree-topper star, 2 cross-lapped 5-point stars, small "2026" on one arm.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 138 (no concept picture yet; built from the text).

Two Baltic birch 3 mm stars (Pololu stock; was maple, which Pololu does not stock) slot together at right
angles along the vertical axis:
  star_front  slot UP from the bottom notch to just above the centre; "2026" engraved along the left arm.
  star_side   slot DOWN from the top point to the same height. FIX 2026-10-30 (audit 138: "side star stops
              8 mm short"): the side star's top arm is drawn as a FORK: the slot splits its tip into two
              2.4 mm prongs that hug the front star's tip and stop 3 mm below it, instead of the old arm that
              was trimmed back ~8 mm (a 3 mm slot through a 36-degree point leaves slivers under the 2 mm web
              rule, so a fork is the closest a cross-lap can get to a full point).
The four lower legs straddle the tree's leader; two green twist ties through the leg holes hold it on.
The render shows it on a tree tip (the old render stood it on a black display pole that is not in the kit).

World: star centre on the z axis, bottom notch at z = Z0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "tree-topper-star"
MAT = "birch_3"
t = T(MAT)
R_OUT, R_IN = 82.0, 37.0       # star radii (tip / notch)
M = 8.0                        # lap meets at y = M (above the centre)
YEAR = "2026"
CAP = 8.0
PRICE = 39.0
HW_COST = 0.10                 # ESTIMATE: 2 green paper twist ties 150 mm
C = R_OUT                      # local centre (x and y) of each star shape, so the shapes sit at x, y >= 0


def star(cx=C, cy=C):
    return G.star(cx, cy, R_OUT, R_IN, 5, 90)


def tie_holes(cx=C, cy=C):
    """Two 3.5 mm holes in the lower legs, either side of the axis, for twist ties."""
    return unary_union([Point(cx + s * 14.0, cy - R_IN * 0.95 - 2.0).buffer(1.75, quad_segs=12) for s in (-1, 1)])


def year_art(cx=C, cy=C):
    """'2026' along the left arm (axis at 162 deg), reading from the tip toward the centre."""
    g = X.bold_text(YEAR, "sans_bold", CAP, 0, 0, "center", 0.4)
    g = X.centre_on(g, 0, 0)
    ang = 162.0
    r = 47.0
    g = affinity.rotate(g, ang - 180.0, origin=(0, 0))
    return affinity.translate(g, cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang)))


def front_shape():
    s = star().difference(X.lap_slot(C, C - R_IN - 1, C + M, t)).difference(tie_holes())
    return X.opening(X.smooth(s, 0.6), 2.2)


PRONG = 2.4                    # side-star fork prong width (>= 2 mm web)
PRONG_DROP = 3.0               # prongs stop this far below the front star's tip


def side_shape():
    w = t + 0.15 + 2 * PRONG
    fork = G.rect(w, R_OUT - PRONG_DROP - M, C - w / 2, C + M)
    s = star().union(fork.intersection(star().buffer(PRONG)))
    s = s.intersection(G.rect(4 * C, 2 * C + R_OUT - PRONG_DROP, -C, -C))   # prong tops level, below the tip
    s = s.difference(X.lap_slot(C, C + M, C + R_OUT + 1, t)).difference(tie_holes())
    return X.opening(X.smooth(s, 0.6), 2.2)


HEAD = f"""Round 13 profit kit. Concept text: "a 3D maple star tree topper made of 2 cross-lapped star pieces, with a small engraved "2026" on one arm". No concept picture yet; built from the text.

Design: two Baltic birch 3 mm stars ({2 * R_OUT:.0f} mm tip circle), slotted together at 90 degrees. Only "2026" is engraved ({CAP:.0f} mm bold caps, ~1.3 sq in), along the front star's left arm. The year is the personalisation (other years, or a short name, swap `YEAR`).

Mounting: the four lower legs sit over the tree's top leader and two twist ties go through the 3.5 mm leg holes. No spring or clip to buy. Weight ~40 g, so even a thin artificial-tree tip holds it.

FIX 2026-10-30 (audit 138). (1) Maple -> Baltic birch 3 mm (Pololu stock; looks the same once engraved). (2) Side star tip: the lap slot from the top splits the side star's point, and a plain split leaves slivers under the 2 mm web rule (the old kit trimmed them, so the side star stopped ~8 mm short). The side star's top arm is now a fork: two 2.4 mm prongs hug the front star's tip and stop 3 mm below it, so the point reads complete from every side. (3) The render shows the star on a tree tip; the old render's black display pole and base were never in the kit.

Test cut: the 3.15 mm lap must be snug in 3 mm birch (glue optional); check the prongs are not fragile in the hand.

**Vendor split.** Both stars are Baltic birch 3 mm: one material at **Pololu** (Las Vegas), cut, engraved and packed there. Nothing from Ponoko. Twist ties are fabricator stock."""

TOUCH = [
    ("Cut 2 stars (birch 3 mm), engrave the year, pack flat with 2 twist ties", "Fabricator (Pololu)",
     "One material, comes off the laser finished. Stock SKU for the current year; 6 kits per sheet."),
    ("Twist ties", "Fabricator stock / hardware supplier", "Standard green paper twist ties"),
    ("Year change", "Andrew (once a year)", "Change `YEAR` and re-run; or sell an undated version (YEAR = '')."),
    ("Assembly: slide the two stars together, tie to the tree", "Customer", "1 minute"),
]


@product
def tree_topper_star():
    eng = year_art() if YEAR else None
    f, s = front_shape(), side_shape()
    if eng is not None and not eng.within(f.buffer(-2.0)):
        raise RuntimeError("year runs off the arm")
    z0 = 175.0                       # star centre height in the render (tree tip below)
    parts = [
        Part("star_front", MAT, f, engrave=eng, poses=[Pose((-C, t / 2, z0 - C), (90, 0, 0))],
             note=f"Front star: lap slot up from the bottom notch; '{YEAR}' engraved on the left arm."),
        Part("star_side", MAT, s, poses=[Pose((-t / 2, -C, z0 - C), (90, 0, 90))],
             note="Side star: lap slot down from the top point (its tip stops short; the front star's tip finishes it)."),
    ]
    # render only: the top of a Christmas tree (stacked green tiers + the leader between the lower legs)
    notch = z0 - R_IN
    tiers = [(70.0 - 9.0 * i, notch - 120.0 + 16.0 * i) for i in range(7)]
    comps = [
        Component("tree_tier", "cyl", (tiers[0][0], 14.0), "sage", [Pose((0.0, 0.0, tiers[0][1]))]),
    ]
    for i, (r, z) in enumerate(tiers[1:], 1):
        comps.append(Component(f"tree_tier_{i}", "cyl", (r, 14.0), "sage", [Pose((0.0, 0.0, z))]))
    comps += [
        Component("tree_leader", "cyl", (4.5, 120.0), "sage", [Pose((0.0, 0.0, notch - 121.0))]),
        Component("twist_tie", "torus", (8.0, 1.2), "sage", [Pose((0.0, 0.0, notch - 2.0))]),
    ]
    summary = (f"3D tree-topper star, {2 * R_OUT * math.cos(math.radians(18)):.0f} x {2 * R_OUT * math.cos(math.radians(18)):.0f}"
               f" x {R_OUT + R_IN * math.cos(math.radians(36)):.0f} mm (about 6 in): two birch 3 mm stars cross-lapped at "
               f"90 degrees, \"{YEAR}\" engraved on one arm. 2 pieces, no glue, ties on with 2 twist ties.")
    prod = Product(
        SLUG, "3D Birch Tree-Topper Star", PRICE, "christmas", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["2 x green paper twist ties 150 mm (tie the legs to the tree's leader)"],
        assembly=["Hold the star with \"2026\" facing you. Slide the second star down onto it from above, slot into "
                  "slot, until the centres line up. It is a snug fit; a drop of wood glue makes it permanent.",
                  "Set the star on the tree's top leader so the leader runs up between the four lower legs.",
                  "Thread a twist tie through the two holes in one pair of legs and round the leader; repeat with the "
                  "other pair. Twist snug."],
        sample_text=YEAR, personalization="YEAR (4 characters; a short name up to ~5 letters also fits the arm).",
    )
    prod._hw_cost = HW_COST
    return X.finish(prod, PRICE, HEAD, TOUCH, market="wooden tree-topper stars sell for about $25-50 on Etsy",
                    hw_note="(twist ties) ")
