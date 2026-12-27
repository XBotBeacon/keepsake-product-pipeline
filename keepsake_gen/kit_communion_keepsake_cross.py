"""Niche kit (2026-12, First Communion and Confirmation keepsakes): two-layer standing communion cross.

Concept: 09_Ideabook/image_queue/out/concept/communion-keepsake-cross/main.png - a chunky walnut cross with
gently flared arms and rounded corners, a light birch cross glued on its face leaving an even walnut border, a
chalice with the host (a disc with a cross) above it in the upper arm, "Sofia" / "First Holy Communion" /
"May 3, 2026" in a bold dark sans (mixed case) across the cross-bar, standing in a slot in a walnut block stand.

Distinct from baptism-cross (one-layer walnut WALL cross with a cut-out dove and a caps name): this is a
two-tone, two-layer TABLE cross on a stand, with a chalice-and-host motif and mixed-case lettering.

Parts (3 pieces, 2 layers + stand):
  back    walnut 3.2, 140 x 206 mm flared cross, one 38 mm tab under the stem. No engraving.
  face    birch 3, the back's outline inset by an 8.5 mm border; the chalice and host are CUT THROUGH it so the
          walnut behind shows as a dark chalice (the host is a disc split by a 3 mm cross into four quarter
          holes, so the cross stays attached to the birch). Name / occasion / date engraved, dark, solid fill.
  base    walnut 3.2, 104 x 44 mm stand with a tab slot.

Personalisation: name, occasion line (default "First Holy Communion"; Confirmation wording via the same field),
date. Each line shrinks to fit the cross-bar, never below 6 mm caps; strokes are thickened to >= 2 mm.

World: cross centred on x = 0, front toward -Y, base on z = 0, mm.
"""
import math

from shapely.geometry import Polygon
from shapely.ops import unary_union

import costing
import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "communion-keepsake-cross"
NAME, OCCASION, DATE = "Sofia", "First Holy Communion", "May 3, 2026"
MAT_W, MAT_B = "walnut_3", "birch_3"
tw, tb = T(MAT_W), T(MAT_B)

# back (walnut cross), local coords: x 0..CW, y = world z (tab 0..tw, cross body from tw up)
CW, CH = 140.0, 206.0                  # overall cross width, height above the base top
STEM, BAR = 56.0, 70.0                 # arm widths at the crossing
FLARE = 4.5                            # each arm widens this much per side toward its end
UPPER = 54.0                           # upper arm length above the bar's top edge (at the root)
R_OUT, R_IN = 7.0, 5.0                 # outer corner radius, inner (crossing) fillet
BORDER = 8.5                           # walnut border around the birch face
TAB_W = 38.0
# base
BASE_W, BASE_D, BASE_R = 104.0, 44.0, 5.0
BASE_Y0 = -22.0                        # world y of the base front edge; back face of the walnut at y = tw

# lettering: Outfit SemiBold (OFL), mixed case like the concept, stems thickened to >= 2 mm
FONT = "clean_bold"
STEM_RATIO = 0.165                     # Outfit SemiBold stem / cap height (measured, married-years kit)
MIN_STROKE = 2.0
# (key, cap mm, baseline offset from the bar centre, max width mm, extra weight mm per side)
# the name gets extra weight: the concept's "Sofia" is a heavy bold, heavier than the small lines
LINES = [("name", 14.5, 8.0, 96.0, 0.45), ("occasion", 7.5, -6.0, 112.0, 0.0), ("date", 7.5, -20.5, 84.0, 0.0)]

HW_COST = 0.50                         # ESTIMATE: wood-glue sachet $0.30 + 4 felt dots $0.20
BOX_COST = 1.75                        # ESTIMATE: 9 x 12 in rigid flat mailer + printed card
PRICE = 52.0


# ------------------------------------------------------------------ shapes
def _bar_cy():
    return tw + CH - UPPER - BAR / 2


def _arm(x0, y0, x1, y1, w0, flare, n=24):
    """Arm from (x0, y0) (root, width w0) to (x1, y1) (end, width w0 + 2 * flare), sides a concave curve."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    left, right = [], []
    for i in range(n + 1):
        u = i / n
        h = w0 / 2 + flare * u ** 2.2
        px, py = x0 + dx * u, y0 + dy * u
        left.append((px + nx * h, py + ny * h))
        right.append((px - nx * h, py - ny * h))
    return Polygon(left + right[::-1])


def _body_unclipped():
    """Walnut cross above the base top (local y = world z). The lower stem is drawn 20 mm past the foot and
    clipped, so the foot corners stay square where it stands on the base."""
    cx, cy = CW / 2, _bar_cy()
    low = cy - tw
    arms = [
        _arm(cx, cy, cx, tw + CH, STEM, FLARE),                                    # upper
        _arm(cx, cy, cx, tw - 20.0, STEM, FLARE * (low + 20.0) / low),             # lower stem (extended)
        _arm(cx, cy, 0.0, cy, BAR, FLARE),                                         # left
        _arm(cx, cy, CW, cy, BAR, FLARE),                                          # right
    ]
    g = unary_union(arms)
    g = g.buffer(-R_OUT, quad_segs=16).buffer(R_OUT, quad_segs=16)           # round the outer corners
    g = g.buffer(R_IN, quad_segs=16).buffer(-R_IN, quad_segs=16)             # fillet the inner corners
    return g


def back_body():
    return _body_unclipped().intersection(G.rect(CW + 20, CH + 20, -10, tw)).buffer(0)


def back_outline():
    return back_body()


def back_shape():
    tab = G.rect(TAB_W, tw + 0.01, CW / 2 - TAB_W / 2, 0.0)
    return unary_union([back_outline(), tab])


FACE_FOOT = 3.0                        # the birch runs down to 3 mm above the stand, like the concept


def face_outline():
    """Birch face: the walnut outline inset by BORDER, except at the foot where it runs down to FACE_FOOT."""
    f = _body_unclipped().buffer(-BORDER, quad_segs=16)
    return f.intersection(G.rect(CW + 20, CH + 20, -10, tw + FACE_FOOT)).buffer(0)


# chalice + host (own geometry, cut through the birch)
HOST_R, HOST_WEB = 8.0, 3.0
CUP_W, CUP_H = 30.0, 13.0
RIM_H = 2.6


def chalice_holes(cx, base_y):
    """Chalice (cup, knop stem, foot) and host above it, as cut-through holes. base_y = foot bottom."""
    foot_h, foot_w_top, foot_w = 5.0, 7.0, 20.0
    stem_h, stem_w = 6.5, 5.0
    y = base_y
    foot = Polygon(G.rrect(foot_w, 2.4, 1.0, cx - foot_w / 2, y).exterior.coords).union(
        Polygon([(cx - foot_w / 2 + 1.5, y + 2.0), (cx + foot_w / 2 - 1.5, y + 2.0),
                 (cx + foot_w_top / 2, y + foot_h), (cx - foot_w_top / 2, y + foot_h)]))
    y += foot_h
    stem = G.rect(stem_w, stem_h + 1.0, cx - stem_w / 2, y - 0.5)
    knop = G.ellipse(cx, y + stem_h * 0.45, 4.6, 2.2, 32)
    y += stem_h
    # cup: a bowl (lower half of an ellipse, slightly tulip) with a flat rim on top
    pts = []
    n = 40
    for i in range(n + 1):
        a = math.pi + math.pi * i / n                       # pi..2pi: lower half
        px = cx + (CUP_W / 2) * math.cos(a)
        py = y + CUP_H + CUP_H * math.sin(a)
        pts.append((px, py))
    bowl = Polygon(pts + [(cx + CUP_W / 2, y + CUP_H), (cx - CUP_W / 2, y + CUP_H)])
    rim = G.rrect(CUP_W + 2.0, RIM_H, 0.8, cx - CUP_W / 2 - 1.0, y + CUP_H - 0.6)
    chal = unary_union([foot, stem, knop, bowl, rim]).buffer(0.4, quad_segs=8).buffer(-0.4, quad_segs=8)
    cup_top = y + CUP_H - 0.6 + RIM_H
    # host: disc split by a cross into four quarter holes (the cross stays attached to the birch)
    hy = cup_top + 3.0 + HOST_R
    disc = G.circle(cx, hy, HOST_R, 96)
    cross = unary_union([G.rect(HOST_WEB, 2 * HOST_R + 4, cx - HOST_WEB / 2, hy - HOST_R - 2),
                         G.rect(2 * HOST_R + 4, HOST_WEB, cx - HOST_R - 2, hy - HOST_WEB / 2)])
    host = disc.difference(cross)
    host = unary_union([q.buffer(-0.6, quad_segs=6).buffer(0.6, quad_segs=6) for q in G.polys(host)])
    return unary_union([chal, host]), (base_y, hy + HOST_R)


def motif_holes():
    """Chalice + host centred in the birch upper arm (between the bar's top inner edge and the arm's top)."""
    f = face_outline()
    top = f.bounds[3]
    bar_top_inner = _bar_cy() + BAR / 2 - BORDER
    _, (y0, y1) = chalice_holes(0.0, 0.0)
    h = y1 - y0
    base_y = bar_top_inner + (top - bar_top_inner - h) / 2 - 1.0
    holes, _ = chalice_holes(CW / 2, base_y)
    return holes


def face_shape():
    return face_outline().difference(motif_holes())


def base_shape():
    s = G.rrect(BASE_W, BASE_D, BASE_R, 0, 0, res=12)
    y_slot = -BASE_Y0 - SLOT_CLEARANCE / 2
    hole = G.rect(TAB_W + SLOT_CLEARANCE, tw + SLOT_CLEARANCE, BASE_W / 2 - (TAB_W + SLOT_CLEARANCE) / 2, y_slot)
    return s.difference(hole)


# ------------------------------------------------------------------ lettering
def stem_bold(cap):
    """Offset (mm per side) that brings the thinnest stem to >= MIN_STROKE + 0.4 at this cap height."""
    return max(0.12, (MIN_STROKE + 0.4 - STEM_RATIO * cap) / 2)


def line_geom(text, cap, y, max_w, extra=0.0):
    cx = CW / 2
    w = G.text_width(text, FONT, cap)
    k = min(1.0, (max_w - 2 * (stem_bold(cap) + extra)) / w) if w else 1.0
    c = cap * k
    g = G.text(text, FONT, c, cx, y + (cap - c) / 2, "center")
    return g.buffer(stem_bold(c) + extra, quad_segs=4), c


def face_engrave(name=NAME, occasion=OCCASION, date=DATE):
    vals = {"name": name, "occasion": occasion, "date": date}
    cy = _bar_cy()
    out, caps = [], {}
    for key, cap, dy, mw, extra in LINES:
        t = (vals[key] or "").strip()
        if not t:
            continue
        g, c = line_geom(t, cap, cy + dy, mw, extra)
        out.append(g)
        caps[key] = c
    return unary_union(out), caps


def min_stroke(geom, lo=0.5, hi=2.0):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces)."""
    if geom is None or geom.is_empty:
        return 0.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


# ------------------------------------------------------------------ build
def build(name=NAME, occasion=OCCASION, date=DATE):
    eng, caps = face_engrave(name, occasion, date)
    face = face_shape()
    if not eng.is_empty and not face_outline().buffer(-2.5).contains(eng):
        raise ValueError("engraving runs closer than 2.5 mm to the birch cross's edge")
    if not eng.is_empty and eng.intersects(motif_holes().buffer(2.0)):
        raise ValueError("engraving runs into the chalice cut-out")
    if caps and min(caps.values()) < 6.0:
        raise ValueError(f"a line had to shrink below 6 mm caps: {caps}")
    parts = [
        Part("back", MAT_W, back_shape(), poses=[upright(-CW / 2, tw, 0.0)],
             note="Walnut 3.2 cross with one tab under the stem. No engraving."),
        Part("face", MAT_B, face, engrave=eng, engrave_render="eng_dark",
             poses=[upright(-CW / 2, 0.0, 0.0)],
             note=("Birch 3 face cross: chalice and host CUT THROUGH (walnut shows behind); engrave the three "
                   "lines on the top (front) face, solid fill, dark pass.")),
        Part("base", MAT_W, base_shape(), poses=[flat(-BASE_W / 2, BASE_Y0, 0.0)],
             note="Walnut 3.2 stand with one tab slot."),
    ]
    comps = []
    for i, (x, y) in enumerate([(-42, BASE_Y0 + 8), (42, BASE_Y0 + 8), (-42, BASE_Y0 + BASE_D - 8),
                                (42, BASE_Y0 + BASE_D - 8)]):
        comps.append(Component(f"felt_dot_{i}", "cyl", (4.5, 1.0), "black_metal", [Pose((x, y, -1.0))],
                               note="felt dot under the stand, bought part"))
    return parts, comps, caps


costing.EXTRAS.setdefault(SLUG, (HW_COST + BOX_COST, "wood-glue sachet, 4 felt dots, rigid flat mailer + card"))


NOTES = """First Communion and Confirmation keepsakes (buyers: parents, godparents, grandparents; season Mar-May, Confirmation spring and fall). Market seen: Etsy olive-wood hand cross ~$14, The Catholic Company personalised wood cross $43.95, Etsy communion valet box ~$48. Median **$43.95** (the personalised wood cross, the direct comparable; ceiling +25% = $54.94). Our price ${price:.0f} is an ESTIMATE, +{over:.0f}% over the median, inside the ceiling: a two-tone, two-layer cross on a stand where the comparable is one layer.

Size: {cw:.0f} x {ch:.0f} mm walnut cross standing in a {bw:.0f} x {bd:.0f} mm walnut stand; overall {cw:.0f} W x {oh:.0f} H x {bd:.0f} D mm. Birch face cross {fw:.0f} x {fh:.0f} mm with an {border:.1f} mm walnut border.

Motif: chalice and host CUT THROUGH the birch, so the walnut behind shows as a dark chalice (own geometry; no engraving cost). The host is a disc split by a 3 mm cross into four quarter holes, so the cross stays part of the birch (no loose islands). Webs >= 3 mm.

Lettering: Outfit SemiBold (OFL), mixed case like the concept, caps {c1:.1f} / {c2:.1f} / {c3:.1f} mm, stems thickened so the thinnest stroke measures {ms:.2f} mm (>= 2 mm rule), dark engraving on birch. Confirmation wording: the occasion line is a field (e.g. "Confirmation", "Holy Confirmation"), same layout.

How it differs from the concept: walnut back and stand are 3.2 mm (the concept's look ~6 mm cross and a ~15 mm block stand); 6.4 mm walnut would add ~$4 of cut and need ~$60. The cross is ~7% smaller than the concept's ~150 x 220 to hold 50% at $52. The chalice is a simple cut silhouette (no engraved shading).

**Vendor split.** Walnut back and stand from **Ponoko** (Pololu has no walnut). Birch face: costing.py routes birch to **Pololu**, which is closed to new laser projects until early 2027 (MODEL_QUEUE vendor note). Recommended single-vendor route: **Ponoko cuts and engraves the birch face too** (Ponoko stocks 3 mm birch plywood and raster engraving), one order, one box, $50 floor not binding at batch 10 (walnut alone is ~$9.65 x 10). costing.py has no Ponoko route, so the margin below uses its Pololu-route rates for all three parts. No paint, no stain.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Name, occasion, date -> files | Automated | `python personalize.py --csv orders.csv` writes the personalised birch-face DXF/SVG and packing slip; failed or risky orders go to NEEDS_REVIEW.csv |
| Cut + engrave the birch face, cut the walnut back and stand, pack flat | Fabricator (Ponoko, one order; Pololu for birch only once it reopens) | No finishing; the walnut parts are the same for every order |
| Glue sachet, felt dots, mailer + card | Hardware supplier drop-ship to the fabricator | Card shows the 3 assembly steps |
| Glue the birch face on the walnut, slot into the stand | Customer (5 minutes + 1 hour glue cure, no tools) | |
| Andrew | None | Zero touches |
"""


@product
def communion_keepsake_cross():
    parts, comps, caps = build()
    face = [p for p in parts if p.name == "face"][0]
    ms = min_stroke(face.engrave)
    fb = face.shape.bounds
    prod = Product(
        SLUG, "First Communion Keepsake Cross", PRICE, "faith",
        f"Two-layer First Communion cross, {CW:.0f} x {CH:.0f} mm: a walnut cross with a birch face cross glued on "
        f"it, a chalice and host cut through the birch, \"{NAME}\" / \"{OCCASION}\" / \"{DATE}\" engraved; stands "
        f"in a slotted walnut stand ({CW:.0f} W x {CH + tw:.0f} H x {BASE_D:.0f} D mm overall).",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["1 x wood-glue sachet (5 ml)", "4 x self-adhesive felt dot, 9 mm", "1 x printed assembly card"],
        assembly=[
            "Glue the engraved birch cross on the FRONT of the walnut cross: centre it so the walnut border is even "
            "on the arms and top, its foot 3 mm above the walnut's bottom edge (just above the tab). Weigh it down "
            "for 1 hour.",
            "Put a drop of glue in the slot of the walnut stand and push the cross's tab in, the birch side toward "
            "the long front part of the stand. Check it stands upright.",
            "Stick the four felt dots under the corners of the stand.",
        ],
        sample_text=f"{NAME} / {OCCASION} / {DATE}",
        personalization=("NAME (up to 14 characters), occasion line (default \"First Holy Communion\"; Confirmation "
                         "wording allowed, up to 24), date (up to 18); each line shrinks to fit the cross-bar, never "
                         "below 6 mm caps."),
    )
    prod._hw_cost = HW_COST
    prod.process_notes = NOTES.format(
        price=PRICE, over=(PRICE / 43.95 - 1) * 100, cw=CW, ch=CH, bw=BASE_W, bd=BASE_D, oh=CH + tw,
        fw=fb[2] - fb[0], fh=fb[3] - fb[1], border=BORDER, c1=caps.get("name", 0), c2=caps.get("occasion", 0),
        c3=caps.get("date", 0), ms=ms) + "\n" + TOUCH
    return prod
