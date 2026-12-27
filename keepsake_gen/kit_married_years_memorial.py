"""Niche kit (2026-12, loss of a spouse): married-years memorial heart with a wedding-band slot.

Concept: 09_Ideabook/image_queue/out/concept/married-years-memorial/main.png - a freestanding walnut heart
plaque on a walnut base, a raised birch heart glued on its face engraved "ROBERT HALE" / "MARRIED 52 YEARS" /
"1951 - 2026" in bold dark sans caps, and the late spouse's gold wedding band standing in a slot in the walnut
between the two lobes, just above the birch heart's cleft.

Distinct from memorial-candle-block (candle block), memorial-shadow-box (framed photo box), anniversary-rings
(spinning rings for living couples) and wood-anniversary-plaque (tree plaque): this is a spouse memorial that
displays the customer's own wedding band.

Parts (4 pieces, 3 layers):
  back    walnut 3.2, 150 x 120 mm heart (lobes on top, sides tapering into the base), two 24 mm tabs; the
          ring notch is cut down from the cleft between the lobes.
  cheek   walnut 3.2, 32 mm piece glued behind the notch: it doubles the walnut to 6.4 mm there, so the ring
          rests in a two-layer cradle (front and back edges 6.4 mm apart) instead of on a 3 mm knife edge.
  face    birch 3, 128 x 108 mm heart glued on the back; the three engraved lines.
  base    walnut 3.2, 140 x 44 mm, two tab slots.

RING SLOT (band not supplied, customer's own). The ring stands upright across the plaque: its plane runs
front-to-back, so the band's WIDTH lies along the notch and its circle straddles the 6.4 mm cradle. Notch
profile (in the plaque plane): a straight 2.6 mm slot 3.5 mm deep at the bottom, then a V that opens to 9.0 mm
at the cleft 6.5 mm higher. A 2-2.4 mm band drops into the straight slot and stands upright (it can lean
< 6 deg); a 2.6-8.8 mm band wedges in the V at the height where the V is as wide as the band, held at both
edges, so the same notch self-centres any band from 2 to ~8.8 mm. Front-to-back the ring rests on the cradle's
two edges 6.4 mm apart (ring centred over them, it must climb to roll off). Ring sizes 4-13 (ID 14.9-22.2 mm)
all clear the birch heart below. The walnut is unfinished-but-oiled wood: no metal contact, no scratching.

World: plaque centred on x = 0, front toward -Y, base on z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import costing
import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "married-years-memorial"
NAME, LINE2, DATES = "ROBERT HALE", "MARRIED 52 YEARS", "1951 - 2026"
MAT_W, MAT_B = "walnut_3", "birch_3"
tw, tb = T(MAT_W), T(MAT_B)

# back (walnut heart), local coords: x 0..BW, y = world z (tabs 0..tw, body from tw up)
BW, BH = 150.0, 120.0                  # width, height above the base top
LOBE_R, LOBE_DX = 40.0, 35.0           # back lobes
FOOT_W = 96.0                          # back width where it meets the base
TAB_W, TAB_DX = 24.0, 28.0             # two tabs at x = centre +- TAB_DX
# face (birch heart), local coords 0..FW x 0..FH
FW, FH = 128.0, 108.0
F_LOBE_R, F_LOBE_DX = 33.0, 31.0
FACE_Z = tw + 2.0                      # birch heart tip sits 2 mm above the base top
# base
BASE_W, BASE_D, BASE_R = 140.0, 44.0, 6.0
BASE_Y0 = -30.0                        # world y of the base front edge (back face sits at y 0..tw)
# ring notch
SLOT_W, SLOT_H = 2.6, 3.5              # straight lower slot (thin bands)
V_TOP = 9.0                            # V width at the cleft
CHEEK_W, CHEEK_BELOW = 26.0, 6.0

# lettering: Outfit SemiBold (OFL), stems thickened so every stroke is >= 2 mm
FONT = "clean_bold"
STEM = 0.165                           # Outfit SemiBold stem / cap height (measured)
MIN_STROKE = 2.0
# (key, cap mm, baseline y in face coords, max width mm)
LINES = [("name", 12.5, 64.0, 112.0), ("line2", 7.5, 47.0, 96.0), ("dates", 9.0, 30.0, 70.0)]

HW_COST = 0.50                         # ESTIMATE: wood-glue sachet $0.30 + 4 felt dots $0.20
BOX_COST = 1.75                        # ESTIMATE: kraft gift box + printed card
PRICE = 45.0


# ------------------------------------------------------------------ shapes
def _heart(w, lobe_r, lobe_dx, top, tip, closing=5.0, tip_round=4.0, bulge=None):
    """Fat heart, centred on x = w / 2: two lobe circles hulled to a rounded tip, cleft rounded.
    bulge = (r, dx, y): an extra circle per half that makes the lower sides convex, like the concept."""
    cx, cy = w / 2, top - lobe_r
    tip_pt = G.circle(cx, tip + tip_round, tip_round, 32)
    halves = []
    for s in (-1, 1):
        bits = [G.circle(cx + s * lobe_dx, cy, lobe_r, 128), tip_pt]
        if bulge:
            bits.append(G.circle(cx + s * bulge[1], tip + bulge[2], bulge[0], 128))
        halves.append(unary_union(bits).convex_hull)
    h = unary_union(halves)
    return h.buffer(closing, quad_segs=16).buffer(-closing, quad_segs=16)


def back_body():
    """Walnut back above the base top (local y = world z)."""
    cx, cy = BW / 2, tw + BH - LOBE_R
    lobes = [G.circle(cx + s * LOBE_DX, cy, LOBE_R, 128) for s in (-1, 1)]
    # sides: from the foot (FOOT_W wide, vertical at the base) curving out to the lobes' widest point
    side = []
    n = 24
    for i in range(n + 1):
        u = i / n
        side.append((FOOT_W / 2 + (BW / 2 - FOOT_W / 2) * math.sin(u * math.pi / 2) ** 1.6, tw + (cy - tw) * u))
    pts = [(cx + x, y) for x, y in side] + [(cx, cy)] + [(cx - x, y) for x, y in reversed(side)]
    body = unary_union(lobes + [Polygon(pts)])
    body = body.buffer(6, quad_segs=16).buffer(-6, quad_segs=16)
    return body.intersection(G.rect(BW + 2, BH + 10, -1, tw))


def _cleft_z(shape, x):
    """z of the top of the material at x inside the cleft (lowest top edge near the centre)."""
    ln = LineString([(x, -1), (x, 500)])
    seg = shape.intersection(ln)
    return max(g.bounds[3] for g in G.polys(seg.buffer(0.01)))


def face_shape():
    return _heart(FW, F_LOBE_R, F_LOBE_DX, FH, 0.0, closing=4.0, tip_round=5.0, bulge=(36.0, 17.0, 56.0))


def notch_geom():
    """Ring notch in back coords: straight slot + V opening to the cleft."""
    cx = BW / 2
    z_top = _cleft_z(back_body(), cx)
    z_v = z_top - 6.5
    z_bot = z_v - SLOT_H
    slot = G.rect(SLOT_W, SLOT_H + 0.5, cx - SLOT_W / 2, z_bot)
    v = Polygon([(cx - SLOT_W / 2, z_v), (cx + SLOT_W / 2, z_v), (cx + V_TOP / 2, z_top + 0.01),
                 (cx + V_TOP / 2 + 6, z_top + 8), (cx - V_TOP / 2 - 6, z_top + 8), (cx - V_TOP / 2, z_top + 0.01)])
    n = unary_union([slot, v])
    return n, z_bot, z_v, z_top


def back_shape():
    body = back_body()
    tabs = [G.rect(TAB_W, tw + 0.01, BW / 2 + s * TAB_DX - TAB_W / 2, 0.0) for s in (-1, 1)]
    n, *_ = notch_geom()
    return unary_union([body] + tabs).difference(n)


def cheek_shape():
    n, z_bot, _, _ = notch_geom()
    cx = BW / 2
    box_ = G.rect(CHEEK_W, 40.0, cx - CHEEK_W / 2, z_bot - CHEEK_BELOW)
    c = back_body().intersection(box_).difference(n)
    c = c.buffer(1.0, quad_segs=8).buffer(-1.0, quad_segs=8)
    return max(G.polys(c), key=lambda p: p.area)


def base_shape():
    s = G.rrect(BASE_W, BASE_D, BASE_R, 0, 0, res=12)
    y_slot = -BASE_Y0 - SLOT_CLEARANCE / 2
    holes = [G.rect(TAB_W + SLOT_CLEARANCE, tw + SLOT_CLEARANCE,
                    BASE_W / 2 + s_ * TAB_DX - (TAB_W + SLOT_CLEARANCE) / 2, y_slot) for s_ in (-1, 1)]
    return s.difference(unary_union(holes))


# ------------------------------------------------------------------ lettering
def stem_bold(cap):
    """Offset (mm per side) that brings the thinnest stem to >= MIN_STROKE + 0.2 at this cap height."""
    return max(0.12, (MIN_STROKE + 0.25 - STEM * cap) / 2)


def line_geom(text, cap, y, max_w):
    cx = FW / 2
    w = G.text_width(text, FONT, cap)
    k = min(1.0, (max_w - 2 * stem_bold(cap)) / w) if w else 1.0
    c = cap * k
    g = G.text(text, FONT, c, cx, y + (cap - c) / 2, "center")
    return g.buffer(stem_bold(c), quad_segs=4), c


def face_engrave(name=NAME, line2=LINE2, dates=DATES):
    vals = {"name": name, "line2": line2, "dates": dates}
    out, caps = [], {}
    for key, cap, y, mw in LINES:
        t = (vals[key] or "").strip().upper()
        if not t:
            continue
        g, c = line_geom(t, cap, y, mw)
        out.append(g)
        caps[key] = c
    eng = unary_union(out)
    return eng, caps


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
RING_TUBE, RING_R, RING_W = 1.0, 9.9, 5.0    # display ring: 5 mm band, ring size ~9 (ID 19.0 mm)
RING_N = 9                                    # band drawn as 9 overlapping tori (smooth flat band)


def build(name=NAME, line2=LINE2, dates=DATES):
    eng, caps = face_engrave(name, line2, dates)
    face = face_shape()
    if not eng.is_empty and not face.buffer(-3.0).contains(eng):
        raise ValueError("engraving runs closer than 3 mm to the heart edge")
    n, z_bot, z_v, z_top = notch_geom()
    parts = [
        Part("back", MAT_W, back_shape(), poses=[upright(-BW / 2, tw, 0.0)],
             note=("Walnut 3.2 heart back with two tabs; the notch between the lobes holds the customer's wedding "
                   "band. No engraving.")),
        Part("cheek", MAT_W, cheek_shape(), poses=[upright(-BW / 2, 2 * tw, 0.0)],
             note="Walnut 3.2 cradle cheek, glued behind the notch (notches and top edges flush)."),
        Part("face", MAT_B, face, engrave=eng, engrave_render="eng_dark",
             poses=[upright(-FW / 2, 0.0, FACE_Z)],
             note="Birch 3 raised heart; engrave the three lines on the top (front) face, solid fill, dark pass."),
        Part("base", MAT_W, base_shape(), poses=[flat(-BASE_W / 2, BASE_Y0, 0.0)],
             note="Walnut 3.2 base with two tab slots."),
    ]
    # customer's own wedding band, shown standing in the notch (axis along x, circle across the 6.4 mm cradle)
    w = RING_W
    z_contact = z_v + (w - SLOT_W) / (V_TOP - SLOT_W) * (z_top - z_v) if w > SLOT_W else z_bot
    zc = z_contact + RING_R + RING_TUBE
    comps = []
    for i in range(RING_N):
        dx = -w / 2 + RING_TUBE + (w - 2 * RING_TUBE) * i / (RING_N - 1)
        comps.append(Component(f"wedding_band_customers_own_{i}", "torus", (RING_R, RING_TUBE), "brass",
                               [Pose((dx, tw, zc), (0, 90, 0))],
                               note="customer's own wedding band - NOT included"))
    for i, (x, y) in enumerate([(-58, BASE_Y0 + 8), (58, BASE_Y0 + 8), (-58, BASE_Y0 + BASE_D - 8),
                                (58, BASE_Y0 + BASE_D - 8)]):
        comps.append(Component(f"felt_dot_{i}", "cyl", (4.5, 1.0), "black_metal", [Pose((x, y, -1.0))],
                               note="felt dot under the base, bought part"))
    return parts, comps, caps, (z_bot, z_v, z_top)


costing.EXTRAS.setdefault(SLUG, (HW_COST + BOX_COST, "wood-glue sachet, 4 felt dots, kraft gift box + card"))


NOTES = """Spouse memorial (loss of a husband or wife; buyers: friends, adult children, church groups). Niche band $30-55, median $42; our price ${price:.0f} (an ESTIMATE, +{over:.0f}% over the median, inside the +25% ceiling).

Size: {bw:.0f} x {bh:.0f} mm walnut heart on a {basew:.0f} x {based:.0f} mm walnut base; overall {bw:.0f} W x {oh:.0f} H x {based:.0f} D mm. Birch heart {fw:.0f} x {fh:.0f} mm.

Lettering: Outfit SemiBold (OFL), caps {c1:.1f} / {c2:.1f} / {c3:.1f} mm, stems thickened so the thinnest stroke measures {ms:.2f} mm (>= 2 mm rule), dark engraving on birch.

Ring slot (customer's own band, not included): the notch between the walnut lobes is a 2.6 mm straight slot (3.5 mm deep) under a V that opens to 9 mm at the cleft. Thin bands (2-2.4 mm) stand in the straight slot; bands 2.6-8.8 mm wedge in the V where it is as wide as the band, held at both edges. A walnut cheek glued behind the notch makes the cradle 6.4 mm deep front-to-back, so the ring's circle rests on two edges and cannot roll off. Fits ring sizes 4-13 (ID 15-22 mm); bands wider than 8.8 mm do not fit (rare). The listing says: "Holds a wedding band 2-8 mm wide. Ring not included."

How it differs from the concept: walnut back and base are 3.2 mm (the concept's look ~6-8 mm); 6.4 mm walnut would add ~$4.50 of cut and need ~$53. The concept's ring lies in a deep pocket in thick wood; here it stands upright in a notch, the only way a 3 mm laser layer holds a ring safely. Letters are slightly smaller than the concept's.

**Vendor split.** Walnut back, cheek and base from **Ponoko** (Pololu has no walnut); birch heart from **Pololu** (3 mm Baltic birch, engraving). Option: Ponoko cuts and engraves the birch too (one vendor, one box). costing.py prices all parts at its Pololu-route rates (walnut rate ESTIMATE). No paint, no stain.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Name + lines -> files | Automated | `python personalize.py --csv orders.csv` writes the personalised birch-heart DXF/SVG and packing slip; failed or risky orders go to NEEDS_REVIEW.csv |
| Cut + engrave birch heart, pack flat | Fabricator (Pololu, or Ponoko for one box) | No finishing |
| Cut walnut back, cheek, base | Fabricator (Ponoko), standard files, same for every order | Ships to the customer with the heart, or Ponoko cuts all |
| Glue sachet, felt dots, gift box + card | Hardware supplier drop-ship to the fabricator | Card shows assembly and the ring-slot fit |
| Glue layers, set the base, place the ring | Customer (10 minutes + 1 hour glue cure, no tools) | Ring is the customer's own |
"""


@product
def married_years_memorial():
    parts, comps, caps, (z_bot, z_v, z_top) = build()
    face = [p for p in parts if p.name == "face"][0]
    ms = min_stroke(face.engrave)
    prod = Product(
        SLUG, "Married Years Memorial Heart", PRICE, "memorial",
        f"Spouse memorial, {BW:.0f} x {BH + tw:.0f} mm walnut heart on a walnut base with a raised birch heart "
        f"engraved \"{NAME}\" / \"{LINE2}\" / \"{DATES}\"; a slot between the lobes holds the customer's own "
        f"wedding band (2-8 mm wide, not included).",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["1 x wood-glue sachet (5 ml)", "4 x self-adhesive felt dot, 9 mm",
                  "1 x printed card: assembly + ring-slot fit"],
        assembly=[
            "Glue the walnut cheek (small piece with a notch) on the BACK of the walnut heart, notches and top "
            "edges lined up flush. A pencil through both notches keeps them aligned. Weigh down 30 minutes.",
            "Glue the engraved birch heart on the FRONT of the walnut heart, centred left to right, its tip 2 mm "
            "above the walnut's bottom edge (just above the tabs). Weigh it down for 1 hour.",
            "Put a drop of glue in each slot of the walnut base and push the heart's two tabs in, the birch side "
            "toward the long front part of the base. Stick the felt dots under the corners of the base.",
            "When dry, stand the wedding band upright in the notch between the lobes, its circle running front "
            "to back across the wood. A thin band drops into the narrow bottom; a wide band settles where it "
            "touches both sides.",
        ],
        sample_text=f"{NAME} / {LINE2} / {DATES}",
        personalization=("NAME (up to 16 characters), second line (up to 18), dates (up to 13); each line shrinks "
                         "to fit the heart, never below 6 mm caps."),
    )
    prod._hw_cost = HW_COST
    prod.process_notes = NOTES.format(
        price=PRICE, over=(PRICE / 42 - 1) * 100, bw=BW, bh=BH + tw, basew=BASE_W, based=BASE_D,
        oh=BH + tw, fw=FW, fh=FH, c1=caps.get("name", 0), c2=caps.get("line2", 0), c3=caps.get("dates", 0),
        ms=ms) + "\n" + TOUCH
    return prod
