"""Niche kit (2026-12, amateur radio operators): ham radio call-sign desk sign.

Concept: 09_Ideabook/image_queue/out/concept/callsign-desk-sign/main.png: a long walnut panel standing in a
walnut base, the call sign "KD9XYZ" in big bold raised birch letters, a raised birch strip under it engraved
"MIKE - EXTRA CLASS", and a small red acrylic "ON AIR" bar below.

Distinct from desk-nameplate (one engraved walnut plate, no layers): here the call sign is CUT, not engraved,
and stands 3 mm proud of the walnut, with a coloured ON AIR accent.

Parts (3 laser materials + 1 acrylic colour, 4 parts, no finger joints):
  panel     walnut 3.2, 250 x 96 mm visible, rounded top corners, two tabs under it. Plain.
  callsign  birch 3, ONE piece: the six cut letters fused at their feet into the name strip, so the customer
            glues one part (letters stay aligned) and the strip carries "MIKE - EXTRA CLASS" engraved.
  on_air    red cast acrylic 3 (Ponoko stock colour), rounded bar, "ON AIR" engraved (frosts pale).
  base      walnut 3.2, 260 x 32 mm, two short through-slots for the panel tabs (6.4 mm was
            priced and costs ~$3 more per kit: it breaks the 50% margin at a niche-realistic price).

Cut, not engraved: big fill-engraving of a 44 mm call sign would cost more than cutting it (COSTING method:
$1/sq in of text box), so the only engraving is the two small text lines.

World: panel centred on x = 0, front face toward -Y, standing on the desk (z = 0), mm.

Per-order files:
    python kit_callsign_desk_sign.py --csv orders.csv [--name batch]
        columns: callsign, line2 (e.g. "MIKE - EXTRA CLASS") [, order_id]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "callsign-desk-sign"
CALL = "KD9XYZ"
LINE2 = "MIKE - EXTRA CLASS"
BAR_TEXT = "ON AIR"

model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
# costing.py has no coloured-acrylic rate: COSTING.md maps coloured cast acrylic 3 mm to $6/sq ft, $0.15/in
costing.RATES.setdefault("acrylic_red_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                           "https://www.ponoko.com/laser-cutting/acrylic"))

MP, MB, ML, MR = "walnut_3", "walnut_3", "birch_3", "acrylic_red_3"
tp, tb, tl, tr = T(MP), T(MB), T(ML), T(MR)
FONT = "clean_bold"            # Outfit SemiBold (OFL, bundled); letters are emboldened by BOLD below

# ------------------------------------------------------------------ dimensions (mm)
PW, PH, PR = 250.0, 96.0, 9.0          # panel visible face, top-corner radius
TAB_W, TAB_X = 26.0, 45.0              # tab width, tab centre in from each panel end
BW, BD, BR = 260.0, 32.0, 4.0          # base
SLOT_Y = 4.0                           # slot centre line behind the base centre (ledge in front)
CAP = 44.0                             # call-sign letter height (the width-fitted text is stretched to it)
BOLD = 2.0                             # outward offset on the letters: heavier, like the concept's black sans
TRACK = 11.0                            # call-sign letter spacing
BASELINE = 42.0                        # call-sign baseline, panel coords (0 = top of the base)
STRIP_W, STRIP_H, STRIP_R = 208.0, 16.0, 4.0
STRIP_TOP = BASELINE + 2.0             # letters overlap the strip 2 mm -> one fused part
L2_CAP = 7.5
BAR_W, BAR_H, BAR_R = 74.0, 15.0, 3.0
BAR_GAP = 2.5                          # walnut between strip and bar
BAR_CAP = 7.0

PRICE = 56
HW_COST = 0.50      # ESTIMATE: wood-glue sachet 0.30 + 4 felt dots 0.20
BOX = 1.75          # ESTIMATE: flat kraft mailer 280 x 120 + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


# ------------------------------------------------------------------ shapes
def panel_shape():
    body = G.rrect(PW, PH + PR, PR, 0, tb - PR).intersection(G.rect(PW, PH, 0, tb))   # round top corners only
    tabs = [G.rect(TAB_W, tb + 0.5, x - TAB_W / 2, 0.0) for x in (TAB_X, PW - TAB_X)]
    return unary_union([body] + tabs)


def base_shape():
    sw, sl = tp + SLOT_CLEARANCE, TAB_W + SLOT_CLEARANCE
    yc = BD / 2 + SLOT_Y
    off = (BW - PW) / 2
    slots = [G.rect(sl, sw, off + x - sl / 2, yc - sw / 2) for x in (TAB_X, PW - TAB_X)]
    return G.rrect(BW, BD, BR).difference(unary_union(slots))


def callsign_part(call=CALL, line2=LINE2):
    """Letters + strip, panel-x coords (0..PW), y = panel coords. Returns (shape, engraving, fit)."""
    letters, f1 = R.fit_text(call.upper(), FONT, CAP, PW / 2, BASELINE, STRIP_W - 6, tracking=TRACK)
    b = letters.bounds
    k = CAP / max(b[3] - BASELINE, 1e-6)            # wide font fitted to width: stretch to the concept's tall caps
    letters = affinity.scale(letters, 1.0, k, origin=(0, BASELINE))
    f1 = 1.0 if call.upper() == CALL else f1          # the default call sign is meant to fill the width
    letters = letters.buffer(BOLD, join_style="mitre", mitre_limit=2.0)
    strip = G.rrect(STRIP_W, STRIP_H, STRIP_R, (PW - STRIP_W) / 2, STRIP_TOP - STRIP_H)
    shape = unary_union([letters, strip]).buffer(0.3).buffer(-0.3)       # fillet the joins a hair
    shape = G.drop_small_holes(shape, 4.0) if hasattr(G, "drop_small_holes") else shape
    yb = STRIP_TOP - STRIP_H / 2 - L2_CAP / 2
    eng, f2 = R.fit_text(line2.upper(), FONT, L2_CAP, PW / 2, yb, STRIP_W - 24, tracking=1.3)
    return shape, eng.buffer(0.3, join_style="round"), min(f1, f2)


def bar_part():
    x0 = (PW - BAR_W) / 2
    y0 = STRIP_TOP - STRIP_H - BAR_GAP - BAR_H
    shape = G.rrect(BAR_W, BAR_H, BAR_R, x0, y0)
    eng, _ = R.fit_text(BAR_TEXT, FONT, BAR_CAP, PW / 2, y0 + BAR_H / 2 - BAR_CAP / 2, BAR_W - 14, tracking=0.8)
    return shape, eng.buffer(0.15, join_style="round")


def _local(shape, eng):
    """Shift a front-layer part so its own bounding box starts at (0, 0); return offset too."""
    from shapely import affinity
    b = shape.bounds
    s = affinity.translate(shape, -b[0], -b[1])
    e = affinity.translate(eng, -b[0], -b[1]) if eng is not None else None
    return s, e, b[0], b[1]


# ------------------------------------------------------------------ assembly
def build(call=CALL, line2=LINE2):
    xl = -PW / 2
    ys = SLOT_Y                                   # slot centre, world y
    y_front = ys - tp / 2                         # panel front face
    parts = [Part("panel", MP, panel_shape(), poses=[upright(xl, ys + tp / 2, 0.0)],
                  note="Walnut 3.2 back panel, plain. Two tabs drop through the base slots.")]
    cs, ce, fit = callsign_part(call, line2)
    s, e, ox, oy = _local(cs, ce)
    parts.append(Part("callsign", ML, s, engrave=e, poses=[upright(xl + ox, y_front, oy)],
                      note=f"Birch 3: call sign \"{call}\" cut out, fused to the strip engraved \"{line2}\". "
                           "Glue to the panel."))
    bs, be = bar_part()
    s, e, ox, oy = _local(bs, be)
    parts.append(Part("on_air", MR, s, engrave=e, engrave_render="eng_frost", poses=[upright(xl + ox, y_front, oy)],
                      note="Red cast acrylic 3 (Ponoko): ON AIR bar, engraved (frosted). Glue to the panel."))
    parts.append(Part("base", MB, base_shape(), poses=[flat(-BW / 2, ys - BD / 2 - SLOT_Y, 0.0)],
                      note="Walnut 3.2 base, two 26 mm through-slots for the panel tabs. No engraving."))
    comps = [Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                       [Pose((sx * (BW / 2 - 16), sy * (BD / 2 - 9), 0.0))
                        for sx in (-1, 1) for sy in (-1, 1)], note="included")]
    return parts, comps, fit


NOTES = """Niche list: amateur (ham) radio operators (typical price US$25-60; call-sign plaques sell at $20-35, LED ones ~$35). Built from the 2026-12 concept image. Price ${price} is an estimate.

**Design.** A walnut 3.2 panel ({pw:.0f} x {ph:.0f} mm visible) stands in a slotted walnut 3.2 base ({bw:.0f} x {bd:.0f} mm). On its face, one birch 3 part carries the call sign "{call}" as cut letters ({cap:.0f} mm caps, Outfit SemiBold emboldened {bold} mm) fused at their feet into a rounded strip engraved "{line2}" ({l2:.1f} mm caps). Below it a red acrylic bar engraved "ON AIR" (frosted). No ARRL or other organisation logos, no brand names.

**Profit choices.** The call sign is cut, not fill-engraved (a 44 mm fill-engraved call sign would be ~6-8 sq in of engraving = ~$6-8 at the COSTING rate, on top of a bigger panel). Letters + strip are ONE part, so no letter-by-letter gluing and less cut length (the strip top and letter feet merge). Engraving is limited to two short lines. Panel and base are plain walnut 3.2. The concept's thick base was priced as walnut 6.4: +$2.75 per kit, which drops the margin to ~46% at $56, so the base is 3.2 mm (the one visible difference from the concept; a 6.4 mm base is a ~$62 upgrade option for Andrew to decide).

**Vendor split.** Walnut panel + base and the birch call-sign part: Ponoko (Pololu has no walnut), so the wood is one order. Red acrylic ON AIR bar: Ponoko stock red cast acrylic 3 mm (1 acrylic colour). Whole kit = one Ponoko order and one shipment. costing.py prices walnut and birch at its Pololu-route rates (walnut is an ESTIMATE) and red acrylic at the COSTING.md coloured-acrylic estimate ($6/sq ft, $0.15/in).

Test cut: the 3.35 mm slots must hold the 3.2 mm panel upright without glue (as desk-nameplate).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> CSV -> `kit_callsign_desk_sign.py --csv` -> call-sign part file to Ponoko | **Store automation (not built yet; Andrew today)** | Call sign + line 2 are generated per order with a fit check (CHECK if text shrinks below 85%). Panel, base and ON AIR bar never change |
| Cut panel + base (walnut), cut + engrave the call-sign part (birch) and ON AIR bar (red acrylic), pack flat | Fabricator (Ponoko, one order) | Comes off the laser finished: no stain, paint or sanding |
| Glue sachet, felt dots | Hardware supplier, drop-shipped to the fabricator | Stock items |
| Glue the call-sign part and the ON AIR bar to the panel; push the panel into the base | Customer (~5 min + 1 h glue) | |
"""


@product
def callsign_desk_sign():
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {MR: ((0.30, 0.004, 0.008), 0.10, 0.4)})
    parts, comps, fit = build()
    prod = Product(
        SLUG, "Ham Radio Call Sign Desk Sign", PRICE, "hobby",
        f"Ham radio call-sign desk sign, {BW:.0f} x {BD:.0f} x {PH + tb:.0f} mm ({BW / 25.4:.1f} x {BD / 25.4:.1f} x "
        f"{(PH + tb) / 25.4:.1f} in): a walnut panel in a walnut base with the call sign \"{CALL}\" in raised cut "
        f"birch letters, \"{LINE2}\" engraved on a birch strip and a red acrylic ON AIR bar.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)", "4 x self-adhesive felt dots 8 mm (under the base)"],
        assembly=[
            "Lay the walnut panel face up, tabs toward you.",
            "Spread a thin layer of glue on the back of the birch call-sign part (letters and strip) and press it on, "
            "centred left to right, the strip's bottom edge about 26 mm above the panel's bottom edge (between the tabs).",
            "Glue the red ON AIR bar centred just under the strip (about 2.5 mm gap).",
            "Weigh it down with books for 1 hour.",
            "Stick a felt dot under each corner of the base. Push the panel's two tabs down through the base slots, "
            "letters facing the wider front ledge. No glue needed; a drop in each slot makes it permanent.",
        ],
        sample_text=f"{CALL} / {LINE2}",
        personalization="CALL SIGN (3-7 characters, letters and digits) and LINE 2 (name + licence class, up to ~22 "
                        "characters). Longer text is shrunk to fit; the CSV batch flags anything below 85%.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = fit
    c = R.cost_per_unit(prod, 10, PRICE, box=BOX)
    prod.process_notes = (NOTES.format(price=PRICE, pw=PW, ph=PH, bw=BW, bd=BD, call=CALL, cap=CAP, bold=BOLD,
                                       line2=LINE2, l2=L2_CAP)
                          + f"\n## Cost (costing.py method, batch of 10)\n\nUnit cost ${c:.2f}, margin "
                            f"**{(PRICE - c) / PRICE * 100:.1f}%** at ${PRICE}. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod


# ------------------------------------------------------------------ per-order CSV batch
def _make(r):
    call = r["callsign"].strip().upper()
    if not (3 <= len(call) <= 7 and call.isalnum()):
        raise ValueError(f"call sign {call!r} must be 3-7 letters/digits")
    cs, ce, fit = callsign_part(call, r.get("line2", "") or LINE2)
    s, e, _, _ = _local(cs, ce)
    return Part("callsign", ML, s, engrave=e), call, fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Call-sign desk sign: one call-sign part file per order")
    ap.add_argument("--csv", required=True, help="columns callsign, line2 [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["callsign"], _make, ["order_id", "callsign", "line2"],
                               shared_note="Plus {n} x panel, base (walnut) and on_air bar (red acrylic) from the "
                                           "standard files, and {n} x glue sachet + 4 felt dots.")
    R.print_manifest(out, man, "callsign")
    sys.exit(0 if all(m["file"] for m in man) else 1)
