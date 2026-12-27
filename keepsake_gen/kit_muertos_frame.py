"""Profit kit (round 10, #97): bought walnut 5 x 7 photo frame engraved for Día de Muertos.

Concept: 09_Ideabook/concepts/round10/97-dia-de-muertos-frame.png (round10/PROMPT.md concept 97).

NO laser-cut parts. The frame is a BOUGHT solid walnut 5 x 7 in (landscape) engraving frame with glass and an
easel back (wholesale blank). The fabricator engraves the front face only: four fine-line marigolds with
leaves in the corners, papel-picado lattice bands along the top and sides (engraved, NOT pierced) and the
inscription along the bottom border.

FIX 2026-10-30: the border is now dense traced art all round (see engrave() and NOTES); price $79.

Parameter: INSCRIPTION (default "SIEMPRE EN NUESTROS CORAZONES"). The photo is the customer's own.
World: frame standing on its easel, front toward -Y, bottom at z = 0, mm.
"""
import math

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import geom as G
import model
import r10_art as A
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "muertos-frame"
INSCRIPTION = "SIEMPRE EN NUESTROS CORAZONES"
FONT = "serif_book"
FW, FH, FT = 254.0, 203.0, 16.0          # outside 10 x 8 in, 5/8 in thick
OW, OH = 171.0, 121.0                    # front opening (5 x 7 photo, 3 mm lip)
BX, BY = (FW - OW) / 2, (FH - OH) / 2     # border widths ~41.5 / 41
BLANK_COST = 10.00   # ESTIMATE: solid walnut 5 x 7 in engraving photo frame with glass and easel back, wholesale
HW_COST = 0.30       # ESTIMATE: tissue + card
LW = 0.45
model.MATERIALS.setdefault("walnut_frame_blank", dict(
    t=FT, label="Solid walnut 5 x 7 in photo frame (landscape), 10 x 8 x 5/8 in, glass + easel back (bought blank; "
                "front engraved only)", render="walnut", laser=False))


def flag(cx, top, w=LW):
    """One papel-picado flag (engraved outline, scalloped hem, small diamond-and-dot motif)."""
    fw, fh = 17.0, 15.0
    pts = [(cx - fw / 2, top), (cx + fw / 2, top), (cx + fw / 2, top - fh + 2.0)]
    for i in range(9):
        x = cx + fw / 2 - fw * (i + 0.5) / 9
        pts.append((x, top - fh + (0.0 if i % 2 else 1.8)))
    pts.append((cx - fw / 2, top - fh + 2.0))
    out = [A.outline(Polygon(pts), w)]
    d = 3.2
    my = top - fh / 2 + 0.5
    out.append(A.outline(Polygon([(cx, my + d), (cx + d, my), (cx, my - d), (cx - d, my)]), w))
    out += [Point(cx + dx, my + dy).buffer(0.55) for dx, dy in ((-5.5, 3.5), (5.5, 3.5), (-5.5, -3.5), (5.5, -3.5))]
    return unary_union(out)


def corner(cx, cy, flip_x, flip_y, w=LW):
    """Marigold in a frame corner with one leaf along each border (never into the opening)."""
    out = [A.marigold(cx, cy, 12.5, w)]
    out.append(A.leaf(cx, cy + flip_y * 12.0, 90 * flip_y, 12.0, 0.34, w))             # along the side border
    out.append(A.leaf(cx + flip_x * 12.0, cy, 0 if flip_x > 0 else 180, 11.0, 0.34, w))  # along the top/bottom border
    return unary_union(out)


CORNER_W = 36.0     # traced marigold-with-leaves, mm
BAND_L = 118.0      # traced papel-picado band along the top border, mm
SIDE_L = 92.0       # the same band down each side border, mm


def engrave(inscription=INSCRIPTION):
    """FIX 2026-10-30 (audit 97, fidelity 2: 'covered all over in marigolds and papel-picado lattice' vs 4
    clip-art flowers): traced Codex art (art/muertos-frame/corner.png, band.png), bold filled marigolds with
    leaves in all four corners (mirrored), a solid papel-picado lattice band across the top and down both sides,
    and the inscription along the bottom. Webs >= 2 mm."""
    from shapely import affinity
    from trace_art import art
    out = []
    cm = art("muertos-frame/corner", width=CORNER_W, cx=0.0, cy=0.0)
    inset = 3.0 + CORNER_W / 2
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        g = affinity.scale(cm, -sx, sy, origin=(0, 0))       # stem/leaves trail toward the frame centre lines
        cx = inset if sx < 0 else FW - inset
        cy = FH - inset if sy > 0 else inset
        out.append(affinity.translate(g, cx, cy))
    band = art("muertos-frame/band", width=BAND_L, cx=0.0, cy=0.0)
    out.append(affinity.translate(band, FW / 2, FH - BY / 2))
    side = art("muertos-frame/band", width=SIDE_L, cx=0.0, cy=0.0)
    for sx in (-1, 1):
        g = affinity.rotate(side, -90 * sx, origin=(0, 0))   # scalloped edge faces the photo
        out.append(affinity.translate(g, FW / 2 + sx * (OW / 2 + BX / 2), FH / 2))
    out.append(G.text(inscription, FONT, 6.2, FW / 2, BY / 2 - 3.0, "center", 0.9, max_w=OW - 34.0))
    g = unary_union(out)
    assert g.within(frame_shape().buffer(-2.0)), "border art runs into the opening or off the frame"
    return g


def engrave_old(inscription=INSCRIPTION):
    out = []
    m = 20.0
    for (x, y, fx, fy) in ((m, FH - m, 1, -1), (FW - m, FH - m, -1, -1), (m, m + 6.0, 1, 1), (FW - m, m + 6.0, -1, 1)):
        out.append(corner(x, y, fx, fy))
    # papel picado string across the top border
    top = FH - BY / 2 + 9.0
    xs = [FW / 2 + (i - 3) * 20.0 for i in range(7)]
    string = [(xs[0] - 13.0, top + 1.5)] + [(x, top - 1.0 + 0.5 * abs(i - 3)) for i, x in enumerate(xs)] + [(xs[-1] + 13.0, top + 1.5)]
    out.append(A.ln(A.chaikin(string, 2), LW))
    out += [flag(x, top - 1.0 + 0.5 * abs(i - 3)) for i, x in enumerate(xs)]
    # side sprigs
    for side in (-1, 1):
        x = FW / 2 + side * (OW / 2 + BX / 2)
        out.append(A.branch([(x, FH / 2 - 26.0), (x - side * 3.0, FH / 2), (x, FH / 2 + 26.0)], 5, 10.0, LW, start=0.05))
    out.append(G.text(inscription, FONT, 6.2, FW / 2, BY / 2 - 3.0, "center", 0.9, max_w=OW - 34.0))
    return unary_union(out)


def frame_shape():
    return G.rrect(FW, FH, 3.0).difference(G.rect(OW, OH, BX, BY))


NOTES = "FIX 2026-10-30 (audit 97, fidelity 2, FIX (art)): the concept frame is covered all over in marigolds and papel-picado lattice; the old render had 4 clip-art flowers, a bunting row and 2 sprigs on a mostly bare frame. The border is now traced Codex art (art/muertos-frame/corner.png and band.png -> trace_art.py): a bold filled marigold with leaves in every corner (36 mm, mirrored so the stems trail inward), a solid papel-picado lattice band across the top (118 mm) and down both sides (92 mm, scallops toward the photo), and the inscription along the bottom. All webs >= 2 mm. Engraved only, nothing pierced.\n\nPRICE (a guess; costing.py rates, batch of 10): **$79, was $59** (the audit: accept the margin cap or raise the price). The dense border is ~$11.50 more engraving; at $59 it would be 35%. Cost: frame blank $10.00 (ESTIMATE) + engraving $21.94 + card $0.30 + box $4 + card fee $2.59 = $38.83, **50.9% margin at $79** (old kit: $26.76, 54.6% at $59). Engraved memorial frames retail ~$35-80.\n\n**Bought blank (kept, as the audit says: find the frame supplier).** A finished frame is not a flat-sheet job (Pololu engraves flat sheets only). Route: a wholesale solid-walnut 5 x 7 landscape engraving frame (~10 x 8 in, glass + easel back; supplier still to confirm, ~$10 ESTIMATE), engraved by **Abbott Trophies (Las Vegas)**, which engraves customer-supplied blanks; measure the real border and set FW/FH/OW/OH before the first order.\n\n**Vendor split.** No Pololu or Ponoko parts: the only made part is the engraved bought frame, so frame supplier -> Abbott Trophies (engrave, reassemble, pack, ship).\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Frames | Hardware supplier (wholesale blank) | To the engraver |\n| Remove glass/back, engrave, reassemble, ship | Abbott Trophies (object engraver) | ~2 min handling each |\n| Photo | Customer | Their own print |\n| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and re-runs `python run_kits.py muertos-frame` removes it |\n"


@product
def muertos_frame(inscription=INSCRIPTION):
    y_front = -FT
    frame = Part("walnut_frame", "walnut_frame_blank", frame_shape(), engrave=engrave(inscription), cut=False,
                 thickness=FT, poses=[upright(-FW / 2, 0.0, 0.0)],
                 note="BOUGHT walnut 5 x 7 frame; engrave the front face only (green = frame outline and opening, "
                      "for alignment). Take the glass and back out before engraving.")
    comps = [Component("photo_print", "photo", (OW + 6.0, OH + 6.0), "photo",
                       [Pose((-FW / 2 + BX - 3.0, -4.0, BY - 3.0), (90, 0, 0))]),
             Component("easel_back", "box", (OW + 20.0, 4.0, OH + 20.0), "hardboard",
                       [Pose((-FW / 2 + BX - 10.0, -3.0, BY - 10.0))]),
             Component("easel_leg", "box", (40.0, 4.0, 100.0), "hardboard", [Pose((-20.0, 52.0, 0.0), (30, 0, 0))])]
    summary = (f"Día de Muertos memorial frame, {FW:.0f} x {FH:.0f} x {FT:.0f} mm (10 x 8 in, holds a 7 x 5 in photo): a "
               "bought solid walnut frame engraved all round with bold marigolds and papel-picado lattice and "
               f"\"{inscription}\".")
    prod = Product(
        SLUG, "Día de Muertos Marigold Frame", 79, "memorial", summary, [frame], components=comps,
        camera="front_3q", priority=1, lean=0.0,
        hardware=["1 x solid walnut 5 x 7 in landscape photo frame with glass and easel back (wholesale engraving "
                  "blank), engraved"],
        assembly=["Open the back, put your 7 x 5 in photo behind the glass, close the clips and stand the frame on "
                  "its easel leg."],
        sample_text=inscription,
        personalization="INSCRIPTION (up to ~32 characters; e.g. SIEMPRE EN NUESTROS CORAZONES, or a name and "
                        "years). Longer lines shrink to fit the bottom border.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_frame_blank": BLANK_COST}
    prod._max_mm = FW
    return prod
