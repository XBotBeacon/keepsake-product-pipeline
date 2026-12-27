"""Niche kit (2026-12, 911 dispatchers / public-safety telecommunicators): headset desk sign.

Concept: 09_Ideabook/image_queue/out/concept/dispatcher-headset-desk-sign/main.png: a birch upright cut as a
headset outline (headband arch, two ear cups, a mic boom) around the dispatcher's name, standing in a walnut base.
Engraved "JORDAN", a small heartbeat line and "THE CALM IN THE CHAOS". No agency seals, badges or flag graphics.

Distinct from callsign-desk-sign (rectangular walnut panel with raised cut letters) and desk-nameplate (one
engraved plate): here the whole upright IS the headset silhouette and the name is engraved inside it.

Parts (2 laser materials, 4 parts / 5 pieces, no finger joints):
  upright  birch 3, headset silhouette (arch + ear cups + name plaque with a bubble top round the name),
           two tabs under it. Engraved name, heartbeat, tagline. Per order (the name changes the bubble).
  mic      birch 3, mic capsule + boom in one piece, glued on the front (raised, like the concept).
  pad x2   walnut 3.2, ear-cup cushions glued on the ear cups (dark, as the concept's dark cup rims).
  base     walnut 3.2, rounded slab with two through-slots for the tabs.

Budget choices (Step 0, BUILD_NOTES.md): name at 22 mm condensed caps (concept ~38 mm would be ~$9.60 of engraving alone),
compact heartbeat, cut pads/mic instead of engraved rings/grooves, 3.2 mm base.

World: upright centred on x = 0, front face toward -Y, base on the desk (z = 0), mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import r12_corp as R  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "dispatcher-headset-desk-sign"
NAME = "JORDAN"
TAG = "THE CALM IN THE CHAOS"

MU, MM, MP, MB = "birch_3", "birch_3", "walnut_3", "walnut_3"
tu, tb = T(MU), T(MB)
FONT = "clean_bold"            # Outfit SemiBold (OFL, bundled), emboldened below

# ------------------------------------------------------------------ dimensions (mm, upright coords: y 0 = base top)
S = 0.95                           # overall scale on the 240 mm layout (Step 0 budget: cut length + engraving)
W = 240.0 * S
CX = W / 2
# ear cups: cup body + outer cushion bump (stepped profile like the concept)
CUP_X0, CUP_X1, CUP_Y0, CUP_Y1, CUP_R = 7.0 * S, 40.0 * S, 5.0 * S, 86.0 * S, 15.0 * S
CUSH_X0, CUSH_X1, CUSH_Y0, CUSH_Y1, CUSH_R = 0.0, 22.0 * S, 16.0 * S, 75.0 * S, 10.0 * S
# name plaque
BODY_X0, BODY_X1, BODY_TOP, BODY_R = 26.0 * S, W - 26.0 * S, 62.0, 6.0
# headband (upper half ellipse band)
HB_CY, HB_RX, HB_RY, HB_W = 72.0, 99.0, 66.0, 11.5
# text (caps are design sizes; the minimum allowed after fitting is 6 mm)
NAME_CAP, NAME_BOLD, NAME_BASE, NAME_MAXW, NAME_TRACK, NAME_SQUEEZE = 22.0, 1.2, 59.0, 140.0 * S, 0.5, 0.82
BUBBLE = 5.5
TAG_CAP, TAG_BOLD, TAG_BASE, TAG_MAXW, TAG_SQUEEZE, TAG_TRACK = 6.1, 0.6, 27.0, 140.0 * S, 0.8, 1.0
HEART_Y, HEART_W, HEART_H, HEART_STROKE = 43.6, 56.0, 10.0, 2.2
# tabs / base
TAB_W, TAB_X = 24.0, 58.0          # tab width, tab centre in from each end
BW, BD, BR = 216.0, 40.0, 5.0
SLOT_Y = 4.0                       # slot centre behind the base centre line
# mic (capsule + boom), upright coords
MIC_CX, MIC_CY, MIC_W, MIC_H = 144.0, 11.5, 34.0, 12.5
BOOM_W = 3.4
# ear pads (walnut)
PAD_W, PAD_H, PAD_R = 17.0, 58.0, 8.5
USE_PADS = True

PRICE = 56
HW_COST = 0.50      # ESTIMATE: wood-glue sachet 0.30 + 4 felt dots 0.20
BOX = 1.75          # ESTIMATE: flat kraft mailer ~270 x 190 + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


# ------------------------------------------------------------------ helpers
def min_stroke(geom, lo=0.3, hi=3.0):
    """Narrowest engraved stroke (mm): largest 2r such that an opening with radius r loses only corner tips."""
    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def _text(s, cap, base, max_w, bold, track=0.0, squeeze=1.0):
    """Centred text: shrunk to max_w (measured after the squeeze), emboldened. Returns (geom, cap actually used)."""
    w = G.text_width(s, FONT, cap) * squeeze + track * max(len(s) - 1, 0)
    k = min(1.0, (max_w - 2 * bold) / w) if w else 1.0
    c = cap * k
    g = G.text(s, FONT, c, CX, base, "center", track * k)
    if squeeze != 1.0:
        g = affinity.scale(g, squeeze, 1.0, origin=(CX, base))
    return g.buffer(bold, join_style="round"), c


def name_geom(name=NAME):
    return _text(name.upper(), NAME_CAP, NAME_BASE, NAME_MAXW, NAME_BOLD, NAME_TRACK, NAME_SQUEEZE)


def tag_geom(tag=TAG):
    return _text(tag.upper(), TAG_CAP, TAG_BASE, TAG_MAXW, TAG_BOLD, TAG_TRACK, TAG_SQUEEZE)


def heartbeat():
    """ECG trace: flat, small P bump, Q dip, tall R spike, S dip, T bump, flat. One 2.2 mm stroke."""
    x0, h = CX - HEART_W / 2, HEART_H
    m = HEART_W / 2 - 12.0                     # flat lead-in either side of the 24 mm complex
    pts = [(0, 0), (m, 0), (m + 2.5, 2.0), (m + 5, 0), (m + 7, 0), (m + 8.5, -3.0), (m + 11.5, h - 3.0),
           (m + 14.5, -(h - 6.5)), (m + 17, 2.0), (m + 18.5, 0), (m + 20, 0), (m + 22.5, 2.6), (m + 25, 0),
           (HEART_W, 0)]
    line = LineString([(x0 + x, HEART_Y + y) for x, y in pts])
    return line.buffer(HEART_STROKE / 2, join_style="round", cap_style="round")


def headband():
    outer = G.ellipse(CX, HB_CY, HB_RX, HB_RY, 160)
    inner = G.ellipse(CX, HB_CY, HB_RX - HB_W, HB_RY - HB_W, 160)
    upper = G.rect(W + 20, HB_RY + 5, -10, HB_CY)
    return outer.difference(inner).intersection(upper)


def cups():
    out = []
    for mirror in (False, True):
        g = unary_union([G.rrect(CUP_X1 - CUP_X0, CUP_Y1 - CUP_Y0, CUP_R, CUP_X0, CUP_Y0),
                         G.rrect(CUSH_X1 - CUSH_X0, CUSH_Y1 - CUSH_Y0, CUSH_R, CUSH_X0, CUSH_Y0)])
        out.append(affinity.scale(g, -1, 1, origin=(CX, 0)) if mirror else g)
    return out


def mic_shape():
    cap = G.rrect(MIC_W, MIC_H, MIC_H / 2, MIC_CX - MIC_W / 2, MIC_CY - MIC_H / 2)
    # boom: from the capsule's right end, curving up to the right ear cup's lower front
    xr = W - (CUP_X0 + CUP_X1) / 2 - 2          # right ear cup centre
    pts = [(MIC_CX + MIC_W / 2 - 4, MIC_CY), (MIC_CX + MIC_W / 2 + 11, MIC_CY + 3.0), (xr - 24, MIC_CY + 8.5),
           (xr - 12, MIC_CY + 14.5), (xr - 4, MIC_CY + 21.0)]
    boom = LineString(pts).buffer(BOOM_W / 2, join_style="round", cap_style="round")
    return unary_union([cap, boom]).buffer(0.4).buffer(-0.4)


def pad_shape():
    return G.rrect(PAD_W, PAD_H, PAD_R)


def pad_pos(right):
    """Lower-left of a pad, upright coords: centred on the ear cup body."""
    cx = (CUP_X0 + CUP_X1) / 2 + 1.0
    cy = (CUP_Y0 + CUP_Y1) / 2 + 0.5
    if right:
        cx = W - cx
    return cx - PAD_W / 2, cy - PAD_H / 2


def upright_part(name=NAME, tag=TAG):
    """Returns (shape, engraving, info) in upright coords (x 0..W, y 0 = base top; tabs below 0)."""
    ng, ncap = name_geom(name)
    tg, tcap = tag_geom(tag)
    hb = heartbeat()
    body = G.rrect(BODY_X1 - BODY_X0, BODY_TOP + BODY_R, BODY_R, BODY_X0, -BODY_R).intersection(
        G.rect(W, BODY_TOP + 1, 0, 0))
    bubble = ng.buffer(BUBBLE, join_style="round").buffer(2.0).buffer(-2.0)     # soft bubble round the name
    tabs = [G.rect(TAB_W, tb + 0.5, x - TAB_W / 2, -(tb + 0.5)) for x in (TAB_X, W - TAB_X)]
    shape = unary_union([body, bubble, headband()] + cups() + tabs)
    shape = shape.buffer(0.6).buffer(-0.6)                                      # fillet inside corners
    shape = G.drop_small_holes(shape, 4.0)
    eng = unary_union([ng, tg, hb])
    info = dict(name_cap=ncap, tag_cap=tcap, min_stroke=round(min_stroke(eng), 2),
                inside=eng.difference(shape.buffer(-2.0)).area < 0.01)
    return shape, eng, info


def base_shape():
    sw, sl = tu + SLOT_CLEARANCE, TAB_W + SLOT_CLEARANCE
    yc = BD / 2 + SLOT_Y
    off = (BW - W) / 2
    slots = [G.rect(sl, sw, off + x - sl / 2, yc - sw / 2) for x in (TAB_X, W - TAB_X)]
    return G.rrect(BW, BD, BR).difference(unary_union(slots))


def _local(shape):
    b = shape.bounds
    return affinity.translate(shape, -b[0], -b[1]), b[0], b[1]


# ------------------------------------------------------------------ assembly
def build(name=NAME, tag=TAG):
    xl = -W / 2
    ys = SLOT_Y
    y_back = ys + tu / 2
    y_front = ys - tu / 2
    shape, eng, info = upright_part(name, tag)
    s, ox, oy = _local(shape)
    e = affinity.translate(eng, -ox, -oy)
    parts = [Part("upright", MU, s, engrave=e, poses=[upright(xl + ox, y_back, tb + oy)],
                  note=f"Birch 3 headset upright, engraved \"{name.upper()}\", heartbeat, \"{tag.upper()}\". "
                       "Two tabs drop through the base slots.")]
    m = mic_shape()
    ms, mx, my = _local(m)
    parts.append(Part("mic", MM, ms, poses=[upright(xl + mx, y_front, tb + my)],
                      note="Birch 3 mic capsule + boom, glued on the front (boom end on the right ear cup)."))
    ps = pad_shape()
    poses = []
    for right in (False, True):
        px, py = pad_pos(right)
        poses.append(upright(xl + px, y_front, tb + py))
    if USE_PADS:
        parts.append(Part("ear_pad", MP, ps, poses=poses,
                          note="Walnut 3.2 ear-cup cushion, x2, glued centred on each ear cup."))
    parts.append(Part("base", MB, base_shape(), poses=[flat(-BW / 2, ys - BD / 2 - SLOT_Y, 0.0)],
                      note="Walnut 3.2 base, two 24 mm through-slots for the upright's tabs."))
    comps = [Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                       [Pose((sx * (BW / 2 - 16), sy * (BD / 2 - 9), 0.0))
                        for sx in (-1, 1) for sy in (-1, 1)], note="included")]
    return parts, comps, info


NOTES = """Niche list: 911 dispatchers / public-safety telecommunicators (individual signs US$40-60, median $45; bulk desk items $15-25). Built from the 2026-12 concept image. Price ${price} is an estimate (median +24%).

**Design.** A birch 3 upright cut as a headset outline ({w:.0f} mm wide, {h:.0f} mm tall): headband arch, two stepped ear cups, and a name plaque whose top edge bubbles round the name. Engraved "{name}" ({ncap:.0f} mm caps, Outfit SemiBold emboldened), a 2.2 mm heartbeat line and "{tag}" ({tcap:.1f} mm caps, condensed). A small birch mic capsule + boom and two walnut ear-cup cushions are glued on the front (raised, like the concept). Walnut 3.2 base {bw:.0f} x {bd:.0f} mm with two slots. No agency seals, badges, stars or flag graphics; no brand names.

**Profit choices.** See BUILD_NOTES Step 0: smaller name than the concept (engraving is billed by box area), compact heartbeat, cut pads/mic instead of engraved rings and grooves, one upright layer (the concept's dark offset edge is the laser-burnt birch edge), 3.2 mm base.

**Vendor split.** Upright + mic (birch 3): Pololu. Base + 2 ear pads (walnut 3.2): Ponoko (Pololu has no walnut). Two orders, two shipments to the customer or a merge point. The Ponoko $50 order floor is spread over 10 units ($5.00/unit) and the walnut parts are priced against it in BUILD_NOTES. Option: send the birch to Ponoko as well for one shipment (Ponoko birch rate not in costing.py).

Test cut: the 3.15 mm slots must hold the 3 mm birch upright without glue.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> `personalize.py --csv` -> per-order upright DXF/SVG + packing slip | Store automation (personalize.py) | Name and tagline are fitted per order; risky orders go to NEEDS_REVIEW.csv |
| Cut + engrave the upright, cut the mic, pack flat | Pololu | Comes off the laser finished |
| Cut base + 2 ear pads (walnut), pack flat | Ponoko | Standard files, never change |
| Glue sachet, felt dots, mailer | Hardware supplier, drop-shipped | Stock items |
| Glue the pads and the mic on, push the tabs into the base | Customer (~5 min + 1 h glue) | |
| Two vendor parcels must meet | **Andrew today** (or ship two parcels) | Fix: all-Ponoko order once a Ponoko birch quote is in |
"""


@product
def dispatcher_headset_desk_sign():
    fixkit_post.reset(SLUG)
    parts, comps, info = build()
    up = parts[0].shape
    h = up.bounds[3] - up.bounds[1] - (tb + 0.5)
    prod = Product(
        SLUG, "Dispatcher Headset Name Desk Sign", PRICE, "office",
        f"911 dispatcher desk sign, {W:.0f} x {BD:.0f} x {h + tb:.0f} mm ({W / 25.4:.1f} x {BD / 25.4:.1f} x "
        f"{(h + tb) / 25.4:.1f} in): a birch headset-outline upright engraved \"{NAME}\", a heartbeat line and "
        f"\"{TAG}\", with a birch mic, walnut ear cushions and a walnut base.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)", "4 x self-adhesive felt dots 8 mm (under the base)"],
        assembly=[
            "Lay the birch headset upright face up, tabs toward you.",
            "Glue a walnut ear pad on each ear cup, centred on the cup (1 mm in from its inner edge).",
            "Glue the birch mic so the capsule sits right of centre near the bottom edge and the boom's end rests on "
            "the right ear cup, just below the ear pad.",
            "Weigh it down with a book for 1 hour.",
            "Stick a felt dot under each corner of the base. Push the upright's two tabs down through the base slots, "
            "engraving facing the wider front ledge. No glue needed; a drop in each slot makes it permanent.",
        ],
        sample_text=f"{NAME} / {TAG}",
        personalization="NAME (1-10 letters, shrunk to fit 150 mm, never below 6 mm) and TAGLINE (up to 24 "
                        "characters). Per-order files through personalize.py.",
    )
    prod._hw_cost = HW_COST
    prod._info = info
    c = R.cost_per_unit(prod, 10, PRICE, box=BOX)
    prod.process_notes = (NOTES.format(price=PRICE, w=W, h=h, name=NAME, ncap=info["name_cap"], tag=TAG,
                                       tcap=info["tag_cap"], bw=BW, bd=BD)
                          + f"\n## Cost (costing.py method, batch of 10, before the Ponoko floor)\n\nUnit cost "
                            f"${c:.2f}, margin **{(PRICE - c) / PRICE * 100:.1f}%** at ${PRICE}. "
                            f"EXTRAS = {EXTRAS}. Minimum engraved stroke {info['min_stroke']:.2f} mm.\n\n" + TOUCH)
    return prod
