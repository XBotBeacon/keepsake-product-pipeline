"""Profit kit (round 10, #89): walnut heart split into two interlocking puzzle halves.

Concept: 09_Ideabook/concepts/round10/89-valentine-puzzle.png (round10/PROMPT.md concept 89).

ONE laser part: a walnut 6.4 heart with ONE open cut line (a single puzzle-knob split) that separates it
into two interlocking halves, so the shared edge is cut once, not twice. The message is engraved on the top
face of the right half, clear of the split line.

Parameters: LINES (the message, up to 3 lines) and SIGNATURE (the "— A & J" line).
World: heart lying flat on a table, top face up, centred on the origin, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product
from r10_art import chaikin

SLUG = "valentine-puzzle-heart"
LINES = ["YOU ARE MY", "MISSING PIECE"]
SIGNATURE = "— A & J"
FONT = "serif"
SIZE = 150.0                 # heart width, mm
SPLIT_X = -8.0               # split line sits a little left of centre, as in the concept
KNOB_Y = 14.0                # height of the puzzle knob (heart centre = 0)
KNOB_R, NECK = 10.0, 6.5     # knob radius; neck half-width (narrower than the knob, so it locks)
HW_COST = 0.40   # ESTIMATE: organza gift bag / tissue $0.40 (no hardware)
tH = T("walnut_6")


def heart_shape(w=SIZE, h_ratio=0.92, lobe=0.275):
    """Symmetric two-lobe heart (audit 2026-10-28 FIX). The old parametric heart had concave flanks that pinch
    into a thin, skewed-looking point, and read lopsided in photos. This one is two equal round lobes with
    gently convex flanks to a softly rounded point, like the concept; the right half is built and mirrored,
    so it is exactly symmetric about x = 0. Centred on its bounding box."""
    from shapely.geometry import Polygon
    r = lobe * w
    a = w / 2 - r                                   # lobe centres at (+-a, 0)
    tip_y = -(w * h_ratio - r)
    cleft_y = math.sqrt(max(r * r - a * a, 0.0))
    # right half: tip -> convex flank (quadratic Bezier, control bulging outward) -> lobe -> cleft
    # the flank meets the lobe tangentially at angle a0 (below the lobe's widest point)
    a0 = math.radians(-35.0)
    tx, ty = a + r * math.cos(a0), r * math.sin(a0)
    # tangent direction at the join (going down the flank toward the tip) = (sin a0, -cos a0)
    tdx, tdy = math.sin(a0), -math.cos(a0)
    k = (ty - tip_y) * 0.55
    ctrl = (tx + tdx * k, ty + tdy * k)
    flank = []
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * 0.0 + 2 * (1 - t) * t * ctrl[0] + t * t * tx
        y = (1 - t) ** 2 * tip_y + 2 * (1 - t) * t * ctrl[1] + t * t * ty
        flank.append((x, y))
    a1 = math.pi - math.asin(cleft_y / r)
    arc = [(a + r * math.cos(a0 + (a1 - a0) * i / 120), r * math.sin(a0 + (a1 - a0) * i / 120)) for i in range(1, 121)]
    right = flank + arc + [(0.0, cleft_y)]
    left = [(-x, y) for x, y in reversed(right[1:-1])]
    poly = Polygon(right + left).buffer(0)
    poly = poly.buffer(-3.0, quad_segs=16).buffer(3.0, quad_segs=16)       # soften the point
    poly = poly.buffer(2.0, quad_segs=16).buffer(-2.0, quad_segs=16)       # soften the cleft
    minx, miny, maxx, maxy = poly.bounds
    s = w / (maxx - minx)
    poly = affinity.scale(poly, s, s, origin=(0, 0))
    minx, miny, maxx, maxy = poly.bounds
    return affinity.translate(poly, -(minx + maxx) / 2, -(miny + maxy) / 2)


def split_line():
    """Open cut from the top cleft to the bottom point with one locking knob pointing left."""
    h = heart_shape()
    minx, miny, maxx, maxy = h.bounds
    x = SPLIT_X
    kx = x - KNOB_R * 1.45                      # knob centre, left of the line
    # top: from the cleft (x = 0) easing over to the split column
    upper = chaikin([(0.0, maxy + 6), (0.0, 40.0), (x, 31.0), (x, KNOB_Y + NECK + 2)], 3)
    a0 = math.asin(NECK / KNOB_R)
    knob = [(kx + KNOB_R * math.cos(a), KNOB_Y + KNOB_R * math.sin(a))
            for a in (a0 + (2 * math.pi - 2 * a0) * i / 48 for i in range(49))]
    neck_in = [(x, KNOB_Y + NECK + 2), (x - 1.2, KNOB_Y + NECK), knob[0]]
    neck_out = [knob[-1], (x - 1.2, KNOB_Y - NECK), (x, KNOB_Y - NECK - 2)]
    # lower: an S wiggle that straightens into the bottom point (x = 0), so neither half gets a sliver tip
    lower = chaikin([(x, KNOB_Y - NECK - 2), (x, -6.0), (x + 9.0, -25.0), (x + 3.0, -42.0), (0.0, -55.0),
                     (0.0, miny - 6)], 3)
    line = LineString(upper[:-1] + neck_in + knob[1:-1] + neck_out + lower[1:])
    # clip to the heart (0.3 mm overshoot so the kerf surely separates the halves)
    cl = line.intersection(h.buffer(0.3))
    if cl.geom_type != "LineString":
        cl = max(getattr(cl, "geoms", [cl]), key=lambda g: g.length)
    return cl


def engrave(lines=LINES, signature=SIGNATURE):
    h = heart_shape()
    cut = split_line().buffer(4.0)
    # text block centred in the right half, kept clear of the split and the edge
    right = h.buffer(-7.0).difference(cut).difference(G.rect(400, 400, -400 + SPLIT_X + 4.0, -200))
    rows = list(lines) + ([signature] if signature else [])
    cap = 8.6
    for _ in range(30):
        g = []
        y = 26.0
        for i, s in enumerate(rows):
            c = cap * (0.92 if i == len(rows) - 1 and signature else 1.0)
            g.append(G.text(s, FONT, c, 0, y, "center", 0.4))
            y -= c * 1.75
        block = unary_union(g)
        pc = right.centroid
        block = G.fit_block_center(block, pc.x + 2.0, pc.y + 8.0)
        if block.within(right):
            return block
        cap *= 0.95
    raise ValueError("message too long for the right half - shorten LINES")


NOTES = 'Profit-designed round 10 kit. Price $34 is a guess (personalised wooden puzzle hearts retail ~$25-40).\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): laser $10.81 (one walnut 6.4 part incl. the split line) + gift bag $0.40 + box $4 + card fee $1.29 = $16.50 per kit, **51.5% margin at $34** (was 52.8%).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #89): the heart outline is redrawn with two equal round lobes and convex flanks to a softly rounded point, built as a mirrored half so it is exactly symmetric (the old parametric heart had pinched, concave flanks and read lopsided).\n\nVendor split: one Ponoko order (solid walnut 6.4 mm cut + engrave; Pololu has no walnut). Gift bag from the packaging supplier.\n\nThe split is ONE open cut line through one heart (cut once, not two outlines), with a single locking knob. Text sits on the right half, kept 4 mm clear of the split. Detail is engraved, top face only.\n\nTest cut: one heart, to check the knob holds with the kerf (Pololu 0.18-0.25 mm). If loose, raise KNOB_R by 0.3 mm or narrow NECK.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave, pack the two halves together in a gift bag | Fabricator (e.g. Pololu) | Comes off the laser finished |\n| Ship | Fabricator | Flat mailer |\n| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and re-runs `python run_kits.py valentine-puzzle-heart` removes it |\n'


@product
def valentine_puzzle_heart(lines=None, signature=SIGNATURE):
    lines = lines or LINES
    h = heart_shape()
    minx, miny, maxx, maxy = h.bounds
    part = Part("puzzle_heart", "walnut_6", h, engrave=engrave(lines, signature), open_cuts=[split_line()],
                poses=[Pose((0.0, 0.0, 0.0))],
                note="One walnut 6.4 heart. The blue open line through it is a single cut that splits it into two "
                     "interlocking halves (the shared edge is cut once). Message engraved on the top face.")
    comps = [Component("felt_dot", "cyl", (4.0, 0.8), "rubber",
                       [Pose((x, y, -0.8)) for x, y in ((-35, 20), (35, 20), (0, -40))])]
    W, H = maxx - minx, maxy - miny
    summary = (f"Puzzle heart, {W:.0f} x {H:.0f} x {tH} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): one walnut 6.4 "
               "mm heart split by a single cut into two interlocking halves, engraved \""
               + " ".join(lines) + f"\" / \"{signature}\" on the right half.")
    prod = Product(
        SLUG, "Valentine Puzzle Heart", 34, "gift", summary, [part], components=comps,
        camera="top_3q", priority=1,
        hardware=["None. 3 self-adhesive felt dots are optional (the customer's own); the heart ships in a gift bag."],
        assembly=[
            "Lift the two halves out of the packing and peel any masking from the faces.",
            "Fit the knob of the left half into the socket of the right half and press them together flat.",
            "Keep one half each, or display them joined.",
        ],
        sample_text=" / ".join(lines) + f" / {signature}",
        personalization="LINES (message, 1-3 short lines, about 14 characters each) and SIGNATURE (initials or "
                        "names, e.g. \"— A & J\"). Longer text shrinks to fit the right half.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = max(W, H)
    return prod
