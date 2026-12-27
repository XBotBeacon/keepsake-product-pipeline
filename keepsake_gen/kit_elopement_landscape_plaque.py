"""Niche kit (2026-12, elopements / micro-weddings): elopement landscape plaque.

Concept: 09_Ideabook/image_queue/out/concept/elopement-landscape-plaque/main.png: a landscape birch panel (about
300 x 200 mm) with a layered walnut mountain-and-lake scene across the bottom (snow-capped peaks, a lake, tall
pines at the left, small pines at the right) and the couple's names ("Ana & Chris", big script) over the place and
date ("Lake Tahoe  09.21.2026", bold sans) engraved above.

Distinct from national-parks-plaque (one engraved walnut plaque with a line-drawn panorama and a park checklist),
couples-plaque (walnut + gold plate, text only) and lake-house-sign (engraved sign, no scene): here the hero is a
raised cut walnut landscape silhouette on birch, personalised for an elopement (names, place, date).

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  board      birch 3, 210 x 140 mm, R6 corners. Names line + place/date line engraved (per order).   (Ponoko)
  landscape  walnut 3.2, ~200 x 75 mm, ONE layer: mountains, snow caps and hillsides traced from the concept
             (perspective-corrected, colour-thresholded, potrace); the 7 pines (tiered conifers) and the
             lake (one smooth shoreline with the long spit) drawn over it (rev 2, coordinator review). Lake
             and snow caps cut through so the birch shows. Never changes per order. Glued on.       (Ponoko)
Bought: glue sachet, 4 felt dots, sawtooth hanger. The customer glues the landscape on; nothing assembled by us.

Step 0 simplifications (BUILD_NOTES): one walnut layer instead of two (the ridge-overlap shadow lines are lost),
board 210 x 140 (0.70 of the concept), names in Outfit SemiBold mixed case at 15 mm caps (13.5 min) instead of a big script
(script strokes / counters close under the 2 mm / 1.5 mm rule), place + date in caps at 10.3 mm (lower-case e / s
need ~14 mm caps to keep a 1.5 mm gap at 2 mm strokes). Price $57 (not $45: $45 tops out at ~43%).

Landscape options (desert, coast, forest) are NOT built: v1 is mountains + lake only (LANDSCAPE flag reserved).

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "elopement-landscape-plaque"
NAME1, NAME2, PLACE, DATE = "Ana", "Chris", "Lake Tahoe", "09.21.2026"     # concept text
AMP = " & "
SEP = "  "                      # double space between place and date, like the concept

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
FONT = "clean_bold"             # geom.FONTS: Outfit SemiBold (OFL), round heavy sans
LANDSCAPE = "mountains"         # v1 has one scene; desert / coast / forest are future options (not built)

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 210.0, 140.0, 6.0  # concept ~300 x 200 (rectified); 0.70 scale for the Step 0 budget
S = BW / 300.0                  # concept mm -> board mm
INSET = 5.0                     # landscape stops 5 mm inside the board's sides and bottom (the concept's frame lip)
N_CAP, N_W, N_BASE = 15.0, 186.0, 104.0     # names line: cap, max width, baseline (cap-centre kept on shrink)
N_MIN_CAP = 13.5                # names may shrink to 13.5 mm, no further: lower-case e / s close under 1.5 mm
P_CAP, P_W, P_BASE = 10.3, 192.0, 85.0      # place + date line (caps)
N_TRACK, P_TRACK = 1.0, 0.6     # letter spacing (mm): letter gaps stay >= 1.5 mm (caps line: 0.5 is the floor)
MIN_STROKE = 2.0
MIN_GAP = 1.5                   # inner gaps (counters, arm gaps, letter spacing) >= 1.5 mm
BOLDS = tuple(i * 0.01 for i in range(0, 61))
EDGE = 8.0                      # engraving stays 8 mm inside the board edge
CLEAR = 3.0                     # engraving stays 3 mm clear of the walnut

# landscape (traced; art/elopement-landscape-plaque/landscape.png = the concept rectified to 300 x 200 mm at
# 6 px/mm with a 20 px white pad, walnut = black)
ART = os.path.join(HERE, "art", "elopement-landscape-plaque", "landscape.json")
PX_MM, PX_PAD = 6.0, 20.0
R_CLOSE = 1.2                   # closing radius: cut-through gaps / holes >= 2.4 mm wide (no slivers)
R_OPEN = 1.05                   # opening radius: every web and tip >= 2.1 mm
MIN_HOLE = 100.0                # holes smaller than this (mm^2) are filled: only the lake + snow caps stay
HOLE_GROW = 0.6                 # snow caps grown 0.6 mm so their thin fingers survive the closing ...
RIM = 2.2                       # ... then trimmed to leave >= 2.2 mm of walnut between them and the outline
SHORE = 3.0                     # solid foreground shore along the bottom (keeps the lake closed)

PRICE = 57
# EXTRAS (ESTIMATES): wood-glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15, flat kraft mailer
# ~250 x 180 with stiffener + printed card 1.80
HW_COST = 0.65
BOX = 1.80
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 250 x 180 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

PONOKO_MIN = 50.0               # Ponoko per-order floor (task rule 2026-12-15)


# ------------------------------------------------------------------ measuring (same tests as first-fish / drive-safe)
def min_stroke(geom, lo=0.5, hi=1.8):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces)."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_gap(geom, lo=0.3, hi=3.0):
    """Narrowest unengraved gap inside the lettering (mm): counters, arm gaps and letter spacing."""
    if geom is None or geom.is_empty:
        return 99.0
    around = unary_union([G.rect(q.bounds[2] - q.bounds[0] + 8, q.bounds[3] - q.bounds[1] + 8,
                                 q.bounds[0] - 4, q.bounds[1] - 4) for q in G.polys(geom.buffer(3.0))])
    return min_stroke(around.difference(geom), lo, hi)


def min_web(piece, lo=0.8, hi=3.0):
    """Narrowest material web / tip of a cut piece (opening test with 0.6 mm^2 corner allowance)."""
    return min_stroke(piece, lo, hi)


# ------------------------------------------------------------------ text
def _bold_line(s, cap, x, y, track):
    """One centred line, baseline at y, emboldened just enough for >= 2 mm strokes (inner gaps stay >= 1.5)."""
    g0 = G.text(s, FONT, cap, x=x, y=y, align="center", tracking=track)
    for b in BOLDS:
        g = g0.buffer(b, join_style=1) if b else g0
        if min_stroke(g) >= MIN_STROKE:
            if min_gap(g) < MIN_GAP:
                raise ValueError(f"line '{s}': inner gaps close up under {MIN_GAP} mm at {cap:.1f} mm caps")
            return g
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


def width(s, cap, track):
    return G.text_width(s, FONT, cap) + track * max(len(s) - 1, 0)


def names_line(name1=NAME1, name2=NAME2):
    a, b = (name1 or "").strip(), (name2 or "").strip()
    return a + AMP + b if a and b else a or b


def place_line(place=PLACE, date=DATE):
    return SEP.join(x.strip().upper() for x in (place, date) if x and x.strip())


def text_geom(name1=NAME1, name2=NAME2, place=PLACE, date=DATE):
    ln, lp = names_line(name1, name2), place_line(place, date)
    if not ln or not lp:
        raise ValueError("names and place/date lines are required")
    wn = width(ln, N_CAP, N_TRACK)
    cn = N_CAP * min(1.0, N_W / wn)
    if cn < N_MIN_CAP - 1e-6:
        raise ValueError(f"names line '{ln}' too long: letters would be {cn:.1f} mm (< {N_MIN_CAP} mm)")
    wp = width(lp, P_CAP, P_TRACK)
    if wp > P_W + 1e-6:
        raise ValueError(f"place line '{lp}' too long: {wp:.0f} mm at {P_CAP} mm letters (max {P_W:.0f} mm, "
                         f"no shrinking)")
    cx = BW / 2
    return (unary_union([_bold_line(ln, cn, cx, N_BASE + (N_CAP - cn) / 2, N_TRACK),
                         _bold_line(lp, P_CAP, cx, P_BASE, P_TRACK)]), (cn, P_CAP))


# ------------------------------------------------------------------ landscape (traced from the concept)
def _raw():
    with open(ART, encoding="utf-8") as f:
        d = json.load(f)
    g = unary_union([Polygon(s["outer"], s.get("holes", [])).buffer(0) for s in d["shapes"]])
    g = affinity.translate(g, -PX_PAD, -PX_PAD)
    return affinity.scale(g, S / PX_MM, S / PX_MM, origin=(0, 0))      # board mm, origin bottom-left


# Pines, drawn (the traced ones are blurry): (centre x, tip y, lowest-tier y, width, tiers) in concept mm, read off
# the rectified concept. Left: tall pine + 2 smaller, overlapping the mountain base; right edge: cluster of 3;
# plus the small pine at the lake's right end.
PINES = [(26.0, 115.8, 52.0, 32.0, 5), (39.0, 93.0, 50.0, 28.0, 4), (65.0, 57.0, 26.0, 22.0, 4),
         (281.0, 97.0, 60.0, 22.0, 5), (268.0, 92.0, 60.0, 21.0, 4), (254.0, 86.0, 58.0, 20.0, 4),
         (236.0, 34.0, 19.0, 18.0, 3)]
# Neighbouring pines overlap by about a third, so each one's inner branch tips are buried in its neighbour's body
# (no tip nearly touching another tip, which is what made the pin-hole pockets); the outer sides show every tier.
# traced tree blobs removed inside these outlines (concept mm); their lower edges run just under the traced hill /
# mountain-foot line and pass behind the pines' bodies, so no step or slot shows
TREE_ZONES = [[(-5.0, 52.0), (44.0, 52.0), (48.0, 70.0), (66.0, 77.0), (66.0, 210.0), (-5.0, 210.0)],
              [(244.0, 78.0), (250.0, 70.0), (258.0, 62.0), (305.0, 58.0), (305.0, 210.0), (244.0, 210.0)]]
NECK_R = 1.6                    # tree zones: necks narrower than 3.2 mm are closed (pocket -> hole -> filled)

# Lake, drawn as one smooth shoreline (the traced one had blobs and slivers): points read off the concept, in
# concept mm (x right, y up), bottom shore lifted (LAKE_LIFT) so the walnut under it stays solid. Clockwise from the
# left end; the long spit (>= 3.8 mm thick on the board) enters from the right with a round-ended water arm above it
# (5.5 mm wide on the board, no taper to a sliver); the small pine stands on the bottom shore at the right end, its
# tip 2.5 mm under the spit, and the left end of the lake shows the right-hand tiers of the small left pine.
LAKE = [(63.0, 38.5), (80.0, 40.0), (100.0, 40.2), (131.7, 40.3), (134.7, 44.7), (150.0, 45.8), (166.7, 46.2),
        (183.3, 46.2), (200.0, 46.0), (212.0, 45.4), (218.0, 43.0), (216.5, 39.8), (208.0, 38.6), (195.0, 38.4),
        (184.0, 37.6), (177.5, 35.5), (179.5, 33.2), (192.0, 33.0), (216.7, 34.5), (232.0, 37.4), (241.7, 37.8),
        (252.0, 36.5), (258.5, 31.0), (256.0, 25.5), (249.0, 21.0), (237.0, 17.0), (216.7, 13.0), (191.7, 9.2),
        (166.7, 8.2), (150.0, 9.2), (133.3, 13.6), (116.7, 18.6), (100.0, 23.0), (86.7, 26.2), (72.0, 27.5),
        (64.5, 31.5)]
LAKE_LIFT = (30.0, 0.75)        # y below 30 is pulled up: y' = 30 - (30 - y) * 0.75 (>= 4.5 mm of walnut under it)
SNOW_X = (60.0, 255.0)          # traced holes in this x band and above y 52 (concept mm) are the snow caps


def pine(cx, tip, base, w, n):
    """Conifer silhouette (concept mm): pointed top, n stepped tiers. Each tier is a wide triangle whose bottom edge
    rises to the trunk, so its outer branch tips point sharply down; the next tier starts only a quarter of the way
    up the one above and is only a little wider, so every step is a deep, clear notch. Short trunk."""
    h = tip - base
    th = h / (n * 0.72 + 0.28)                   # tier height (tiers overlap by 28 %)
    droop = 0.2 * th
    tw_ = max(0.14 * w, 3.6)
    out = [G.rect(tw_, 0.12 * h + 0.5 * th, cx - tw_ / 2, base - 0.12 * h)]
    for k in range(n):
        top = tip - k * 0.72 * th
        bot = top - th
        hw = w / 2 * (0.62 + 0.38 * k / max(n - 1, 1))
        out.append(Polygon([(cx, top), (cx - hw, bot - droop), (cx - 0.35 * hw, bot + 0.1 * th),
                            (cx + 0.35 * hw, bot + 0.1 * th), (cx + hw, bot - droop)]))
    return unary_union(out)


def _chaikin(pts, n=3):
    for _ in range(n):
        q = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                  (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = q
    return pts


def lake_shape():
    y0, k = LAKE_LIFT
    pts = [(x, y if y >= y0 else y0 - (y0 - y) * k) for x, y in LAKE]
    return affinity.scale(Polygon(_chaikin(pts)).buffer(0), S, S, origin=(0, 0))


def landscape_shape():
    """Walnut scene in board coords: traced silhouette (mountains, snow caps, hillsides), with the pines and the lake
    drawn, clipped 5 mm inside the sides and bottom, closed (gaps / holes >= 2.4 mm) and opened (webs >= 2.1 mm)."""
    clip = box(INSET, INSET, BW - INSET, BH)
    raw = _raw()
    solid = unary_union([Polygon(q.exterior) for q in G.polys(raw)])       # traced lake + tree gaps filled
    snow = [Polygon(h) for q in G.polys(raw) for h in q.interiors]
    snow = unary_union([h for h in snow if SNOW_X[0] * S < h.centroid.x < SNOW_X[1] * S and h.centroid.y > 52 * S])
    snow = snow.buffer(HOLE_GROW, join_style=1).intersection(solid.buffer(-RIM, join_style=1))
    zones = affinity.scale(unary_union([Polygon(z) for z in TREE_ZONES]), S, S, origin=(0, 0))
    trees = affinity.scale(unary_union([pine(*t) for t in PINES]), S, S, origin=(0, 0))
    g = solid.difference(snow).difference(zones).difference(lake_shape())
    g = unary_union([g, trees]).intersection(clip)
    g = unary_union([g, box(INSET, INSET, BW - INSET, INSET + SHORE)])
    g = g.buffer(R_CLOSE, join_style=1).buffer(-R_CLOSE, join_style=1)
    g = g.buffer(-R_OPEN, join_style=1).buffer(R_OPEN, join_style=1).intersection(clip)
    # pin-hole pockets (a round birch pocket behind a narrow neck, where a tier tip nearly meets a neighbour or the
    # hill): inside the tree zones necks under 2 x NECK_R are closed, which turns each pocket into a small hole, and
    # holes under MIN_HOLE are filled below
    tz = affinity.scale(unary_union([box(-5.0, 20.0, 75.0, 210.0), box(240.0, 20.0, 305.0, 210.0)]), S, S,
                        origin=(0, 0))
    g = unary_union([g, g.buffer(NECK_R, join_style=1).buffer(-NECK_R, join_style=1).intersection(tz)])
    g = g.intersection(clip)
    p = max(G.polys(g), key=lambda q: q.area)
    p = Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > MIN_HOLE])
    return p.simplify(0.05, preserve_topology=True)


def board_shape():
    return G.rrect(BW, BH, BR)


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(name1=NAME1, name2=NAME2, place=PLACE, date=DATE):
    board = board_shape()
    eng, caps = text_geom(name1, name2, place, date)
    land = landscape_shape()
    if not board.buffer(-EDGE).contains(eng):
        raise ValueError("engraving runs within 8 mm of the board edge")
    if land.buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the walnut landscape")
    x0 = -BW / 2
    lx0, ly0 = land.bounds[:2]
    parts = [
        Part("board", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 board: names line + place/date line engraved (top face)."),
        Part("landscape", MW, affinity.translate(land, -lx0, -ly0), poses=[upright(x0 + lx0, -tb, ly0)],
             note="Walnut 3.2 mountain-and-lake scene, lake and snow caps cut through. Glue to the board, "
                  "5 mm in from the sides and bottom."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - 22.0))], note="included: self-adhesive sawtooth hanger")]
    return parts, comps, caps


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
    return rows


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, v


# longest orders that still fit (both lines about full: worst billed engraving)
LONG = dict(name1="Jennifer", name2="Gregory", place="Glacier NP", date="08.28.2027")      # both lines ~full
LONG2 = dict(name1="Gwen", name2="Maximilian", place="Big Sur CA", date="10.14.2027")


@product
def elopement_landscape_plaque():
    parts, comps, caps = build()
    board, land = parts
    ms, mg, mw = min_stroke(board.engrave), min_gap(board.engrave), min_web(land.shape)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    assert mg >= MIN_GAP, f"inner gap {mg:.2f} mm < {MIN_GAP} mm"
    assert mw >= 2.0, f"landscape web {mw:.2f} mm < 2 mm"
    lw, lh = land.shape.bounds[2], land.shape.bounds[3]
    prod = Product(
        SLUG, "Elopement Landscape Plaque", PRICE, "wedding",
        f"Elopement keepsake plaque, {BW:.0f} x {BH:.0f} x {tb + tw:.1f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in): "
        f"birch panel with a raised walnut mountain-and-lake scene ({lw:.0f} x {lh:.0f} mm, lake and snow caps cut "
        f"through) along the bottom, \"{names_line()}\" / \"{place_line()}\" engraved above. Leans on a shelf or "
        f"hangs on a wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)"],
        assembly=[
            f"Lay the birch board face up. Dry-fit the walnut landscape along the bottom: its bottom edge and both "
            f"ends {INSET:.0f} mm in from the board's bottom and side edges (a ruler or the edge of the mailer "
            f"card makes an even margin).",
            "Spread a thin layer of glue on the back of the landscape, 3 mm clear of the edges, the lake and the "
            "snow-cap openings; press it in place and wipe off any squeeze-out with a damp cloth.",
            "Put a book on top for 1 hour.",
            "Wall: stick the sawtooth hanger centred on the back, about 22 mm below the top edge. Shelf: stick "
            "the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{names_line()} / {place_line()}",
        personalization=f"Two first names (joined with \" & \", engraved as typed, mixed case), place and date "
                        f"(engraved in capitals, e.g. LAKE TAHOE  09.21.2026). Names line up to {N_W:.0f} mm "
                        f"(about 18 characters with the &), place + date line up to {P_W:.0f} mm (about 22 "
                        f"characters). Letters are fixed ({N_CAP:.0f} / {P_CAP} mm, bold 2 mm strokes); longer "
                        f"orders go to review.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    longs = []
    for L in (LONG, LONG2):
        lp = build(**L)[0]
        cl, vl = unit_cost(lp, 10, PRICE)
        longs.append(f"{names_line(L['name1'], L['name2'])} / {place_line(L['place'], L['date'])}: fab ${vl:.2f}, "
                     f"batch 10 ${cl:.2f}, {(PRICE - cl) / PRICE * 100:.1f}%")
    prod.process_notes = (
        f"Niche list: elopement / micro-wedding keepsakes (build_priority_43, market $35-60). Price ${PRICE}, an "
        f"estimate.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm, names {caps[0]:.1f} mm caps, place/date {caps[1]:.1f} mm "
        f"(Outfit SemiBold, OFL). Raised walnut 3.2 landscape {lw:.0f} x {lh:.0f} mm traced from the approved "
        f"concept (no Codex, no image API). Narrowest engraved stroke {ms:.2f} mm, narrowest inner gap {mg:.2f} mm, "
        f"narrowest landscape web {mw:.2f} mm. Billed engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long text: " + "; ".join(longs) + f". EXTRAS = {EXTRAS}.\n")
    return prod
