"""Niche kit (2026-12, apartment communities / realtors): move-in day giant key photo prop (MODEL_QUEUE row 95,
build_priority_70 row 12).

Concept: 09_Ideabook/image_queue/out/concept/move-in-giant-key-prop/main.png: an oversized walnut key (round bow,
plain shaft, a simple two-tooth bit hanging under the shaft near the tip) with a raised gold mirror acrylic ring on
the bow round a mirror centre, and WELCOME HOME / MAPLE COMMONS engraved in bold capitals along the shaft. Propped on
a sideboard; in use it is held in both hands for new-resident photos.

Overlap (05_3D_Models top level): santas-key / santas-key-lite are the same "giant key" form but a vertical ornate
door key (three-lobe filigree bow, collars, ward-cut bit); reused from it: the sheet-fit check (305 x 508 mm, 8 mm
margin), "gold mirror on walnut with an even walnut reveal" and its stiffness lesson (its lite variant went from
6.4 to 3.2 mm only because it hangs on a door). closing-key-holder holds real keys (no key artwork). The silhouette
here is drawn fresh: the concept's key is a plain round-bow key, not a filigree one.

Step-0 cost study (costing.py rates, batch 10, $99, budget fab <= $42.93): the concept build (3.2 walnut key with a
bow hole + a 3.2 walnut backer for stiffness + gold ring + recessed gold disc) is fab $51.14 at this kit's text
sizes (41.7% margin; 39.8% at the first, larger 22 / 12 mm text): two 480 mm walnut outlines are 110 in of cut. A
single 6.4 mm walnut key (the same stiffness as the glued pair, one outline, no hole) with the gold disc glued flat
inside the ring is $9.84 cheaper and clears 50% (two_layer_fab() keeps the comparison live).

Parts (3 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  key     walnut 6.4, 480 x 160: round bow, shaft, two-tooth bit; greeting + name engraved along the shaft.
  ring    gold mirror acrylic 3, OD 122 / ID 91, glued on the bow (raised 3 mm, as the concept).
  disc    gold mirror acrylic 3, 78 mm, glued in the middle of the ring with a 6.5 mm walnut band showing between
          (the concept's mirror centre inside the walnut wall). Nest it inside the ring on the sheet.
  (A ring-drop-out centring jig was tried and dropped: as its own part it adds ~$4 of cut + sheet in costing.py.)
Bought: gel glue sachet, long rigid flat mailer, printed placement card.

Lettering engine (glyph / run / flat_line / fit) copied from kit_key_to_city_display_plaque.py (itself from
award_plaque_common.py); min_gap / min_stroke / min_web from kit_drive_safe_keychain.py.

World: key in the XZ plane, front toward -Y, standing on its bottom edge (bow + bit) on a desk at z = 0 and leaning
back LEAN deg against the wall; mm. Key coords: bow centre (BOW_R, BOW_R), shaft along +x, y up.
"""
import math
import os
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T  # noqa: E402
from kit_drive_safe_keychain import min_gap, min_stroke, min_web  # noqa: E402,F401  (personalize hooks use these)
from model import Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "move-in-giant-key-prop"
GREETINGS = ("WELCOME HOME", "HOME SWEET HOME", "WELCOME TO", "OUR FIRST HOME", "WELCOME NEIGHBOR")
GREETING, NAME = "WELCOME HOME", "Maple Commons"                     # concept text
LONG = dict(greeting="WELCOME HOME", name="The Residences at Willowbrook")       # long community name (29)
LONG2 = dict(greeting="HOME SWEET HOME", name="The Residences at Willowbrook")    # + the longest greeting
PRICE = 99
CEILING = 108.0

MK, MG = "walnut_6", "acrylic_gold_3"      # both have costing.py rates (Pololu-route proxy for Ponoko)
tk, tg = T(MK), T(MG)
FONT = "clean_bold"                         # Outfit SemiBold, the award_plaque_common lettering

# ------------------------------------------------------------------ dimensions (mm)
L_KEY = 480.0
BOW_R = 80.0                                # bow disc, centre (80, 80): key is 480 x 160
SHAFT_H = 74.0                              # shaft band, centred on the bow centre line
SHAFT_Y0 = BOW_R - SHAFT_H / 2
TIP_R = 12.0                                # rounded tip corners
NECK_R = 10.0                               # concave fillet where the shaft meets the bow
BIT_X0, BIT_X1 = 332.0, 440.0               # bit (teeth) under the shaft, down to y = 0 (bow bottom line)
BIT_R = 4.0
NOTCH_X0, NOTCH_X1, NOTCH_TOP = 374.0, 398.0, 21.0   # gap between the two teeth
RING_RO, RING_RI = 61.0, 45.5               # gold ring on the bow
DISC_R = 39.0                               # gold disc inside the ring: 6.5 mm walnut band between
SHEET_W, SHEET_L, SHEET_MARGIN = 305.0, 508.0, 8.0   # house sheet limit used by every kit (as santas-key)

EDGE = 8.0                                  # engraving keeps this far inside the key outline
TEXT_X0, TEXT_X1 = BOW_R + RING_RO + 16.0, L_KEY - 12.0   # text runs between the gold ring and the tip
TEXT_W = TEXT_X1 - TEXT_X0
TEXT_CX = (TEXT_X0 + TEXT_X1) / 2

LEAN = 6.0                                  # deg the key leans back against the wall in the render

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0
STROKE_TARGET = 2.03
BOLDS = tuple(round(0.05 * i, 2) for i in range(0, 13))
GAP = 1.7
WORD = 0.28
RIGHT_OPEN, LEFT_OPEN = set("TFPLYVWAKX7'"), set("TYVWAJX'")
COND_SX = 0.8
SX_FIX = {"A": 1.0, "M": 0.88, "W": 0.88, "8": 0.88, "&": 1.0, "4": 1.1}
CAP_STEP = 0.25

# line layouts: key, nominal cap, min cap, centre line of the caps (key coords), fit modes
LAYOUT = [("greeting", 20.0, 15.0, 94.0, ("wide", "cond")),
          ("name", 12.0, 10.0, 60.0, ("wide", "cond"))]

HW_COST = 0.30      # ESTIMATE: clear gel glue sachet (ring + disc)
BOX = 3.10          # ESTIMATE: 530 x 230 rigid flat mailer + stiffener 2.80, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "gel glue sachet, 530 x 230 rigid flat mailer + stiffener, placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0

# stiffness (handheld at 480 mm): walnut along the grain
E_WALNUT = 11000.0  # N/mm^2 (black walnut MOE ~11.6 GPa; plywood / veneer-core sheets run lower)
RHO_WALNUT = 0.65e-6  # kg/mm^3


# ------------------------------------------------------------------ lettering (copied from key_to_city / award_plaque_common)
def norm(s):
    return " ".join((s or "").upper().replace("’", "'").split())


def glyph_sx(ch, mode):
    if mode == "cond":
        return SX_FIX.get(ch, COND_SX)
    return max(1.0, SX_FIX.get(ch, 1.0))


@lru_cache(maxsize=None)
def glyph(ch, cap, mode):
    sc = cap / G._cap_height(FONT)
    g, adv = G._glyph_geom(FONT, ch)
    sx = glyph_sx(ch, mode)
    if g.is_empty:
        return g, adv * sc * sx
    g = affinity.scale(g, sc * sx, sc, origin=(0, 0))
    for b in BOLDS:
        gb = g.buffer(b, join_style=1) if b else g
        if min_stroke(gb) >= STROKE_TARGET:
            return gb, adv * sc * sx
    raise ValueError(f"glyph {ch!r} stays under {MIN_STROKE} mm strokes at {cap} mm caps")


def run(s, cap, mode, track=GAP):
    out, right, prev, pend = [], None, None, 0.0
    for ch in s:
        if ch == " ":
            pend += WORD * cap
            continue
        g, _ = glyph(ch, round(cap, 3), mode)
        if g.is_empty:
            continue
        gx0, _, gx1, _ = g.bounds
        if right is None:
            pos = -gx0
        else:
            pos = right + track + pend - gx0
            if not pend and prev[0] in RIGHT_OPEN and ch in LEFT_OPEN:
                lo, hi = pos - 0.25 * cap, pos
                if prev[1].distance(affinity.translate(g, lo, 0.0)) >= track:
                    pos = lo
                else:
                    for _ in range(14):
                        m = (lo + hi) / 2
                        if prev[1].distance(affinity.translate(g, m, 0.0)) >= track:
                            hi = m
                        else:
                            lo = m
                    pos = hi
        gg = affinity.translate(g, pos, 0.0)
        out.append((ch, gg, pos + (gx0 + gx1) / 2))
        right = max(right if right is not None else -1e9, pos + gx1)
        prev, pend = (ch, gg), 0.0
    return out, (right or 0.0)


def line_width(s, cap, mode):
    return run(s, cap, mode)[1]


def flat_line(s, cap, mode, cx, mid):
    """Line centred on x = cx with its cap height centred on y = mid."""
    pieces, w = run(s, cap, mode)
    return affinity.translate(unary_union([g for _, g, _ in pieces]), cx - w / 2, mid - cap / 2)


def candidates(cap, cmin, modes):
    out = [(cap, m) for m in modes]
    c = cap - CAP_STEP
    while c >= cmin - 1e-6:
        out.append((round(c, 2), modes[-1]))
        c -= CAP_STEP
    return out


def fitting(s, cap, cmin, width, modes):
    """Every (cap, mode) candidate that fits the width, largest first."""
    return [(c, m) for c, m in candidates(cap, cmin, modes) if line_width(s, c, m) <= width + 1e-6]


# ------------------------------------------------------------------ shapes
def fits_sheet(g):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= SHEET_W - 2 * SHEET_MARGIN and b <= SHEET_L - 2 * SHEET_MARGIN


def _closing(g, r):
    return g.buffer(r, quad_segs=16).buffer(-r, quad_segs=16)


@lru_cache(maxsize=None)
def key_shape():
    """Key outline, key coords, 480 x 160: bow disc + shaft with rounded tip + two-tooth bit under the shaft."""
    bow = G.circle(BOW_R, BOW_R, BOW_R, 128)
    shaft = unary_union([box(BOW_R, SHAFT_Y0, L_KEY - TIP_R, SHAFT_Y0 + SHAFT_H),
                         G.rrect(4 * TIP_R, SHAFT_H, TIP_R, L_KEY - 4 * TIP_R, SHAFT_Y0)])
    body = _closing(unary_union([bow, shaft]), NECK_R)          # concave fillets at the neck
    bit = G.rrect(BIT_X1 - BIT_X0, SHAFT_Y0 + 2 * BIT_R, BIT_R, BIT_X0, 0.0)
    bit = bit.difference(G.rrect(NOTCH_X1 - NOTCH_X0, NOTCH_TOP + 10.0, 2.0, NOTCH_X0, -10.0))
    k = _closing(unary_union([body, bit]), 3.0)                 # small inside radii where the bit meets the shaft
    return k.simplify(0.02).segmentize(6.0)     # short edges: no long sliver triangles in the 3D top face


def ring_shape():
    return G.circle(RING_RO, RING_RO, RING_RO, 128).difference(G.circle(RING_RO, RING_RO, RING_RI, 128))


def disc_shape():
    return G.circle(DISC_R, DISC_R, DISC_R, 128)


def place(vals, gc, nc):
    geo = []
    for (key, _, _, mid, _), (c, m) in zip(LAYOUT, (gc, nc)):
        geo.append(flat_line(vals[key], c, m, TEXT_CX, mid))
    return unary_union(geo)


def key_text(greeting, name, budget=None):
    """Greeting + name lines. Each line takes the largest (cap, mode) that fits its width; if the parts would then
    cost more than `budget` (fab $), the name steps down first, then the greeting (long names engrave smaller)."""
    g, n = norm(greeting), norm(name)
    if g not in GREETINGS:
        raise ValueError(f"greeting must be one of {', '.join(GREETINGS)}")
    if not n:
        raise ValueError("name is required")
    vals = dict(greeting=g, name=n)
    (_, gcap, gmin, _, gmodes), (_, ncap, nmin, _, nmodes) = LAYOUT
    gf = fitting(g, gcap, gmin, TEXT_W, gmodes)
    nf = fitting(n, ncap, nmin, TEXT_W, nmodes)
    if not gf:
        raise ValueError(f"greeting '{g}' does not fit")
    if not nf:
        raise ValueError(f"name '{n}' too long for the {TEXT_W:.0f} mm line at >= {nmin:g} mm caps -> NEEDS_REVIEW")
    order = [(gf[0], c) for c in nf] + [(c, nf[-1]) for c in gf[1:]]
    for gc, nc in order:
        eng = place(vals, gc, nc)
        if budget is None or budget(eng):
            return eng, dict(greeting=gc, name=nc), vals
    raise ValueError(f"'{g}' / '{n}' engraving over the 50% margin budget even at the smallest caps -> NEEDS_REVIEW")


def _parts(eng):
    x0 = -L_KEY / 2
    bx, by = x0 + BOW_R, BOW_R
    return [
        Part("key", MK, key_shape(), engrave=eng, poses=[_lean_pose(x0, 0.0, 0.0)],
             note=f"Walnut 6.4 key, {L_KEY:.0f} x {2 * BOW_R:.0f}: round bow, shaft, two-tooth bit; greeting and "
                  f"name engraved along the shaft (per order)."),
        Part("ring", MG, ring_shape(), poses=[_lean_pose(bx - RING_RO, by - RING_RO, tk)],
             note=f"Gold mirror acrylic 3 ring, OD {2 * RING_RO:.0f} / ID {2 * RING_RI:.0f}: glued on the bow, "
                  f"centred (an even {BOW_R - RING_RO:.0f} mm walnut border; placement card)."),
        Part("disc", MG, disc_shape(), poses=[_lean_pose(bx - DISC_R, by - DISC_R, tk)],
             note=f"Gold mirror acrylic 3 disc, {2 * DISC_R:.0f} mm: glued in the middle of the ring: an even "
                  f"{RING_RI - DISC_R:.1f} mm walnut band (circles on the placement card). Nest it inside the ring."),
    ]


def parts_for(greeting=GREETING, name=NAME):
    key = key_shape()

    def ok(eng):
        return fab(_parts(eng)) <= fab_max() + 1e-9
    eng, caps, vals = key_text(greeting, name, ok)
    if not key.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the key edge")
    if G.circle(BOW_R, BOW_R, RING_RO + 10.0).intersects(eng):
        raise ValueError("text runs into the gold ring")
    ms, mg = min_stroke(eng), min_gap(eng)
    mw = min(min_web(key), min_web(ring_shape()))
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return key, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _lean_pose(u, v, w):
    """Pose of a part lying on the key plane at key coords (u, v) on the face at depth w (0 = key rear face)."""
    a = math.radians(90.0 - LEAN)
    return Pose((u, v * math.cos(a) - w * math.sin(a), v * math.sin(a) + w * math.cos(a)), (90.0 - LEAN, 0.0, 0.0))


# ------------------------------------------------------------------ build
def build(greeting=GREETING, name=NAME):
    """Personalised parts (key, ring, disc) + info. Raises ValueError -> NEEDS_REVIEW."""
    key, eng, caps, vals, meas = parts_for(greeting, name)
    parts = _parts(eng)
    for p in parts:
        if not fits_sheet(p.shape):
            raise ValueError(f"{p.name} does not fit the {SHEET_W:.0f} x {SHEET_L:.0f} mm sheet")
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, [], dict(caps=caps, vals=vals, **meas)


# ------------------------------------------------------------------ cost (costing.py method x part quantity, Ponoko floor)


def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16   # disc counted on its own (it nests in the ring: conservative)
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, qty=q, material=p.material, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q, sqin=sqin * q))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def fab_max(price=PRICE):
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX)


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + HW_COST + BOX + fee, v


# ------------------------------------------------------------------ stiffness (cantilever along the shaft)
def stiffness():
    """Hold the bow in one hand, the shaft sticks out: tip deflection out of the plane (the weak way) under its own
    weight and under a 5 N side push at the tip (a second hand / a child grabbing it), for 3.2 and 6.4 mm walnut."""
    Lc = L_KEY - 2 * BOW_R + 25.0         # free shaft from the hand (gripping the bow) to the tip, mm
    out = {}
    for label, t in (("3.2", 3.2), ("6.4", 6.4)):
        I = SHAFT_H * t ** 3 / 12.0
        w = SHAFT_H * t * RHO_WALNUT * 9.81           # N/mm self weight per mm
        out[label] = dict(I=I, self=w * Lc ** 4 / (8 * E_WALNUT * I), push=5.0 * Lc ** 3 / (3 * E_WALNUT * I),
                          stress=(5.0 * Lc) * (t / 2) / I)
    return Lc, out


def two_layer_fab(eng):
    """Step-0 alternative: 3.2 walnut key with a 91 mm bow hole + 3.2 walnut backer (outline 1.5 mm smaller) +
    gold ring + 89.6 mm gold disc recessed in the hole, same engraving."""
    k3 = key_shape().difference(G.circle(BOW_R, BOW_R, RING_RI, 128))
    alt = [Part("key", "walnut_3", k3, engrave=eng), Part("backer", "walnut_3", key_shape().buffer(-1.5)),
           Part("ring", MG, ring_shape()), Part("disc", MG, G.circle(0, 0, 44.8, 128))]
    return fab(alt)


# ------------------------------------------------------------------ product
NOTES = """Niche list: apartment communities / realtors (build_priority_70 row 12, BUILD, $99 at ~56.2%, ceiling ${ceil:.0f}; one Etsy comp ~$86). A giant walnut key for move-in day photos: leasing offices and agents hand it to new residents for the "we got the keys" photo, then reuse it. Price ${price}.

**Design.** A walnut 6.4 key ({lk:.0f} x {kh:.0f} mm: round {kh:.0f} mm bow, {sh:.0f} mm shaft with rounded tip, a simple two-tooth bit under the shaft near the tip). A gold mirror acrylic ring (OD {rod:.0f} / ID {rid:.0f}) is glued on the bow, raised 3 mm, with a {dd:.0f} mm gold mirror disc in its middle and a {band:.1f} mm walnut band between them (the concept's mirror centre inside a walnut wall; the concept's centre is recessed, here it is flat). Along the shaft, Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the greeting ({gcap}) and the community or family name ({ncap}). Greetings: {greets}. Names up to 30 characters condense, then shrink (to 10 mm caps) to fit the line and the cost budget.

**Stiffness (held in the hands at 480 mm).** {stiff}

**Vendor.** Ponoko only, one order (walnut 6.4 key, gold ring + disc), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_6 $10/sq ft + $0.25/in cut, acrylic_gold_3 $9/sq ft + $0.15/in, $1/sq in engraving); the disc nests inside the ring on the sheet but is costed on its own sheet area (conservative, as costing.build_rows). The {lk:.0f} x {kh:.0f} mm key fits the house 305 x 508 mm sheet limit with the 8 mm margin, so it fits Ponoko's sheets.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> greeting + name -> `personalize.py --csv` writes the key file (ring and disc are standard files) and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave the walnut 6.4 key, cut the gold ring + disc | Ponoko (one order) | Finished off the laser; gold film left on |
| Gel glue, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic |
| Glue the ring on, then the disc in its middle (placement card) | Customer (~5 min) | |
| Andrew touch | None in the routine flow | |
"""


@product
def move_in_giant_key_prop():
    parts, comps, info = build()
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    l2, _, l2info = build(**LONG2)
    c210, v2 = unit_cost(l2, 10)
    vals, caps = info["vals"], info["caps"]
    Lc, st = stiffness()
    s1, s2 = st["3.2"], st["6.4"]
    tl = two_layer_fab(parts[0].engrave)
    tlu = tl + HW_COST + BOX + PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    stiff = (f"Holding the bow with the shaft out ({Lc:.0f} mm free), the weak (face-on) way: a 3.2 mm walnut key "
             f"sags {s1['self']:.1f} mm under its own weight but moves {s1['push']:.0f} mm under a 5 N side push at "
             f"the tip: whippy, and the cross-grain bit and neck take the knocks. 3.2 mm alone is NOT enough. The "
             f"fix is 6.4 mm: 8x stiffer ({s2['self']:.2f} mm sag, {s2['push']:.1f} mm under 5 N, bending stress "
             f"{s2['stress']:.1f} MPa vs ~100 MPa for walnut). Doing it as a second 3.2 walnut layer (key with a bow "
             f"hole + a solid backer 1.5 mm smaller, the concept's recessed centre) is fab ${tl:.2f} (unit ${tlu:.2f}, "
             f"{(PRICE - tlu) / PRICE * 100:.1f}% at batch 10, same text); one 6.4 mm walnut part is the same "
             f"stiffness for ${tl - v:.2f} less, so the kit uses walnut 6.4.")

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    prod = Product(
        SLUG, "Move-In Day Giant Key Photo Prop", PRICE, "corporate",
        f"Giant move-in day photo prop key, {L_KEY:.0f} x {2 * BOW_R:.0f} x {tk + tg:.1f} mm ({L_KEY / 25.4:.1f} x "
        f"{2 * BOW_R / 25.4:.1f} in): a 6.4 mm walnut key with a raised gold mirror acrylic ring and gold mirror "
        f"centre on the round bow, and \"{vals['greeting']}\" / \"{vals['name']}\" engraved along the shaft. For "
        f"apartment communities and realtors' new-resident photos.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Clear gel glue sachet (gold ring and disc)",
                  "Printed placement card (generic): the bow at full size with the ring position"],
        assembly=[
            "Peel the back film off the gold ring and disc (keep the front film on until the end).",
            "Lay the key face up and the placement card on the bow, outlines together. Put 6 dots of gel glue on "
            "the back of the ring, slide the card out and press the ring on: an even 19 mm walnut border all round. "
            "Press 30 s.",
            "Put 4 dots of gel glue on the back of the disc and set it in the middle of the ring, mirror up, with "
            f"an even {RING_RI - DISC_R:.1f} mm walnut band all round (the card shows it). Press 30 s.",
            "Peel the front films off. Indoor use. Hold it by the bow and the shaft for photos; it also stands "
            "leaning against a wall.",
        ],
        sample_text=f"{vals['greeting']} / {vals['name']}",
        personalization="Greeting (" + ", ".join(GREETINGS) + ") and community or family name (up to 30 "
                        "characters). Bold capitals: greeting 20 mm, name 12 mm, condensing / shrinking to fit "
                        "(name down to 10 mm).",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    eng_2 = sum(r["eng_sqin"] for r in cost_rows(l2))
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        NOTES.format(ceil=CEILING, price=PRICE, lk=L_KEY, kh=2 * BOW_R, sh=SHAFT_H, rod=2 * RING_RO,
                     rid=2 * RING_RI, dd=2 * DISC_R, band=RING_RI - DISC_R, gcap=cs("greeting"), ncap=cs("name"),
                     greets=", ".join(GREETINGS), stiff=stiff)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['greeting']} / "
          f"{vals['name']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; "
          f"single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long ({linfo['vals']['greeting']} / "
          f"{linfo['vals']['name']}, greeting {cs('greeting', linfo['caps'])}, name {cs('name', linfo['caps'])}): "
          f"fab ${vl:.2f}, unit ${cl10:.2f}, margin **{(PRICE - cl10) / PRICE * 100:.1f}%**. Long + longest greeting "
          f"({l2info['vals']['greeting']}, {cs('greeting', l2info['caps'])}, name {cs('name', l2info['caps'])}): "
          f"fab ${v2:.2f}, unit ${c210:.2f}, margin **{(PRICE - c210) / PRICE * 100:.1f}%**. Floor at batch 10: "
          f"${v * 10:.0f} / ${vl * 10:.0f} of parts per order vs $50 (not binding). Engraved {eng:.2f} sq in billed "
          f"(long {eng_l:.2f}, long + longest greeting {eng_2:.2f}; pre-screen 7.5). EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    for nm, g in (("key", key_shape()), ("ring", ring_shape()), ("disc", disc_shape())):
        print(nm, [round(x, 1) for x in g.bounds], "web", round(min_web(g), 2), "cut in",
              round(g.boundary.length / 25.4, 1), "fits", fits_sheet(g))
    print("fab_max", round(fab_max(), 2))
    Lc, st = stiffness()
    print("stiffness free length", Lc, {k: {a: round(b, 2) for a, b in d.items()} for k, d in st.items()})
    for case in (dict(), LONG, LONG2, dict(greeting="WELCOME TO", name="Jo"),
                 dict(greeting="OUR FIRST HOME", name="The Smith Family")):
        try:
            p, _, info = build(**case)
        except ValueError as e:
            print(case, "FAIL", e)
            continue
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}")
