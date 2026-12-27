"""Round 13 Christmas kit #137: nativity silhouette (stable, Mary, Joseph, manger, star) on two curved feet.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 137 (no concept picture yet; built from the text).

Profit-first: ONE cut piece of walnut 3.2 (the whole scene is a single silhouette, figures standing on a
low ground line inside an open stable, the star resting on the roof peak) + two small curved cross-lap
feet from the same sheet. No engraving at all: the scene reads by its cut outline. Respectful, no faces.

World: panel centred on x = 0 and y = 0, standing on the mantel at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r11_life as L
import r13_xmas_a as X
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "nativity"
MAT = "walnut_3"
t = T(MAT)
W = 230.0                 # panel width
GROUND = 16.0             # ground strip height (the feet slots live in it)
FOOT_L, FOOT_H = 78.0, 20.0
FOOT_X = 27.0             # foot centre in from each end
PRICE = 54.0
HW_COST = 0.15            # ESTIMATE: 4 felt dots


def figure(pts, r=2.0):
    """Closed smoothed silhouette from rough points."""
    return X.smooth(X.poly(A.chaikin(pts, 3, closed=True)), r)


def scene():
    """Drawn on a 250 mm grid, then scaled to W."""
    c = 125.0
    # ground: a long low mound
    ground = unary_union([G.rect(250, 12, 0, 0), G.ellipse(c, 12, 123, 6.0, res=96)])
    ground = ground.intersection(G.rect(250, 19, 0, 0))
    # stable: two posts, a lintel beam and a solid pitched gable with overhanging eaves
    posts = [G.rect(14, 146, x, 0) for x in (17.0, 250 - 31.0)]
    eave_y, peak_y = 142.0, 192.0
    gable = X.poly([(2, eave_y - 4), (c, peak_y), (248, eave_y - 4), (248, eave_y - 10), (2, eave_y - 10)])
    gable = unary_union([gable, LineString([(2, eave_y - 6), (c, peak_y), (248, eave_y - 6)]).buffer(
        6.0, cap_style="flat", join_style="mitre", mitre_limit=3.0)])
    # star of Bethlehem: long 4-point sparkle + short diagonal rays, its long bottom ray resting on the peak
    sy = peak_y + 31
    star = unary_union([L.star4(c, sy, 28, 0.24), affinity.rotate(L.star4(c, sy, 15, 0.3), 45, origin=(c, sy)),
                        Point(c, sy).buffer(5.5), G.rect(5, 14, c - 2.5, peak_y - 2)])
    # manger with the Child
    mx = c + 11
    trough = X.poly([(mx - 25, 41), (mx + 25, 41), (mx + 16, 28), (mx - 16, 28)])
    legs = unary_union([X.stroke([(mx - 19, 14), (mx + 12, 33)], 5.0),
                        X.stroke([(mx + 19, 14), (mx - 12, 33)], 5.0)])
    child = unary_union([G.ellipse(mx + 3, 44, 18, 7.0), Point(mx - 16, 46.5).buffer(6.5)])
    manger = unary_union([trough, legs, child])
    # Joseph: standing at left, facing the manger, hooded, one hand on a shepherd's staff
    jx = 58.0
    joseph = figure([(jx - 2, 14), (jx + 36, 14), (jx + 35, 40), (jx + 33, 62), (jx + 35, 72),
                     (jx + 44, 76), (jx + 46, 82), (jx + 38, 84), (jx + 32, 88), (jx + 31, 98), (jx + 27, 108),
                     (jx + 19, 113), (jx + 11, 110), (jx + 7, 101), (jx + 6, 90), (jx + 3, 68), (jx + 0, 40)])
    sx = jx + 50
    staff = unary_union([X.stroke([(sx, 14), (sx, 106)], 4.4),
                         X.stroke([(sx, 106), (sx - 1, 112), (sx - 6, 116), (sx - 11, 113), (sx - 12, 107)], 4.4)])
    hand = G.ellipse(sx - 3, 80, 6.5, 4.5)
    # Mary: kneeling at right, veiled, bowed toward the manger, hands folded
    m = 184.0
    mary = figure([(m - 18, 14), (m + 27, 14), (m + 26, 26), (m + 20, 42), (m + 16, 58),
                   (m + 12, 70), (m + 6, 79), (m - 2, 83), (m - 9, 81), (m - 13, 74), (m - 13, 67),
                   (m - 19, 63), (m - 22, 57), (m - 17, 52), (m - 12, 46), (m - 15, 30)])
    g = unary_union([ground, *posts, gable, star, manger, joseph, staff, hand, mary])
    g = X.smooth(g, 1.0)
    g = g.intersection(G.rect(250, 300, 0, -1))
    k = W / 250.0
    g = affinity.scale(g, k, k, origin=(0, 0))
    # cross-lap slots for the two feet (up from the bottom edge, inside the ground strip)
    slots = unary_union([L.panel_slot(x, FOOT_H, t) for x in (FOOT_X, W - FOOT_X)])
    return X.opening(g.difference(slots), 2.2)


HEAD = f"""Round 13 profit kit. Concept text: "a walnut nativity silhouette (stable, Mary, Joseph, manger and star) cut as one piece and slotted into a curved walnut foot". No concept picture yet (Codex rate-limited); built from the text.

Design: one 3.2 mm walnut silhouette, {W:.0f} mm wide: an open stable (two posts under a solid pitched gable) with the star of Bethlehem resting on the peak, Joseph standing with a shepherd's staff, the Child in the manger, Mary kneeling. Respectful flat silhouette: no faces, no engraving. The "curved foot" is two small arched cross-lap feet (the r11 foot) at the ends, from the same sheet: one material, one Pololu job, and the panel stands without glue.

No engraving keeps the cost down (engraving is $1/sq in). The cut length (~{{cut}} in) is the main cost.

Test cut: check the figure-to-ground and staff joints (4 mm staff) feel sturdy in 3.2 mm walnut ply, and that the feet slots (3.35 mm) hold the panel upright on a mantel."""

TOUCH = [
    ("Cut panel + 2 feet (walnut 3.2), pack flat with 4 felt dots", "Fabricator (Pololu)",
     "One material, no engraving, comes off the laser finished. Nest 2 kits per 305 x 508 sheet."),
    ("Felt dots", "Hardware supplier / fabricator stock", "Standard 8 mm self-adhesive dots"),
    ("Assembly: slide the two feet onto the slots", "Customer", "10 seconds, no glue"),
    ("First article", "Andrew (once)", "Check the 4 mm staff and the slot fit; after that nothing per order (stock item)."),
]


@product
def nativity():
    pan = scene()
    foot = L.foot_shape(FOOT_L, FOOT_H, t)
    parts = [
        Part("scene", MAT, pan, poses=[upright(-W / 2, t / 2, 0.0)],
             note="One-piece nativity silhouette (stable, star, Joseph, manger, Mary). Cut only."),
        Part("foot", MAT, foot, poses=[L.foot_pose(-W / 2 + x, FOOT_L, t) for x in (FOOT_X, W - FOOT_X)],
             note="Curved cross-lap foot, 2 per kit: slot down from the top onto the scene's bottom slots."),
    ]
    H = pan.bounds[3]
    comps = [Component("felt_dot", "cyl", (4.0, 0.3), "rubber",
                       [Pose((-W / 2 + x, s * (FOOT_L / 2 - 8), -0.3)) for x in (FOOT_X, W - FOOT_X) for s in (-1, 1)])]
    summary = (f"Nativity silhouette, {W:.0f} W x {FOOT_L:.0f} D x {H:.0f} mm H ({W / 25.4:.1f} x {FOOT_L / 25.4:.1f} x "
               f"{H / 25.4:.1f} in): one-piece walnut 3.2 mm scene (stable, star, Joseph, manger with the Child, Mary) "
               "standing in two curved walnut feet. 3 pieces, no glue, no engraving.")
    prod = Product(
        SLUG, "Walnut Nativity Silhouette", PRICE, "christmas", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 8 mm (under the feet)"],
        assembly=["Stick two felt dots under each foot.",
                  "Hold the scene upright. Push one foot's slot up onto the slot under the left post area, so the "
                  "foot runs front to back, until the bottom edges are level. Repeat on the right.",
                  "Stand it on the mantel. To store, slide the feet off and keep it flat."],
        sample_text="(no text)", personalization="None (stock item).",
    )
    prod._hw_cost = HW_COST
    cut = (pan.boundary.length + 2 * foot.boundary.length) / 25.4
    return X.finish(prod, PRICE, HEAD.replace("{cut}", f"{cut:.0f}"), TOUCH,
                    market="walnut nativity silhouettes sell for about $30-65 on Etsy", hw_note="(felt dots) ")
