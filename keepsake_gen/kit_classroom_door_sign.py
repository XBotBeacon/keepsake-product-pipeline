"""Retail kit (round 14, #183): classroom door sign, a cut-out pencil with a cut-out apple resting on it,
engraved "MRS. LOPEZ — 3RD GRADE".

REBUILT 2026-10-29 (audit AUDIT_5 #180 scored 2/5: "the apple on the end of the pencil reads as an acoustic
guitar": apple = body, pencil = neck, ferrule notches = frets). The old module is in
`_replaced/kit_classroom_door_sign_pre_rebuild.py`.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 183 (text only; round 14 has no picture): a classroom
door sign with a cut-out apple and pencil and engraved "MRS. LOPEZ — 3RD GRADE".

Art: TRACED Codex line art (art/classroom-door-sign/PROMPT.md, log codex_classroom-door-sign.log):
  apple.png   solid apple with stem and leaf; white lines = the highlight stroke and the leaf vein
  pencil.png  hexagonal pencil, eraser left, point right; white lines = eraser/ferrule line, 2 crimp
              bands, the 2 hexagon facet edges, the scalloped paint/wood edge and the graphite line
The black silhouettes are the cut outline; their white lines are ENGRAVED (nothing detailed is cut), and
the graphite tip is engraved solid.

Composition (the guitar fix): the pencil is a long horizontal bar with a straight body, rounded eraser and a
sharpened point; the apple sits ON TOP of the pencil, left of centre, overlapping its top edge by a few mm so
the sign is one piece. Nothing hangs off the pencil's end, the ferrule bands are engraved lines (no notches),
and the eraser is the pencil's own rounded end.

One laser part, birch ply 3 mm (Pololu): outline cut; detail lines, graphite tip and the text engraved.
Text: one line "MRS. LOPEZ — 3RD GRADE" on the pencil body between the facet lines, like the printing on a
real pencil; the em dash is a short engraved bar.
Mounting: two pairs of removable picture-hanging strips (no holes in the school door).

Personalised (teacher name + grade): parameters NAME / GRADE, with a CSV batch:
    python kit_classroom_door_sign.py --csv teachers.csv [--name school-2026]   # columns name, grade [, order_id]

World: sign on the door plane, front toward -Y, bottom of the sign at z = 0, mm.
"""
import sys

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_home as H
from builders import upright
from model import Component, Part, Pose, Product
from products import product
from trace_art import art

SLUG = "classroom-door-sign"
NAME = "MRS. LOPEZ"
GRADE = "3RD GRADE"
MAT = "birch_3"
FONT = "sans_bold"

PEN_W, PEN_H = 316.0, 52.0              # pencil drawing scaled to this box (mm)
APPLE_W = 100.0                         # apple width
APPLE_X = -58.0                         # apple centre x (pencil centre = 0)
APPLE_SINK = 6.5                        # apple overlaps the pencil's top edge by this much
CAP = 10.0                              # text cap height
DASH_W, DASH_GAP = 12.0, 4.5            # em-dash bar and the space either side
LINE_W = 2.3                            # facet-line width (>= 2 mm engraving rule)
GRAPHITE = 17.0                         # engraved graphite point length
PRICE = 49                              # was $44 (maple, no detail engraving); see process_notes
HW_COST = 0.80                          # ESTIMATE: 2 pairs of removable picture-hanging strips
BOX = 4.0


def filled(g):
    return unary_union([Polygon(p.exterior) for p in G.polys(g)])


def drawing():
    """(outline, detail-line engraving, body text box) in sign coordinates, origin at the bottom-left."""
    pen = art("classroom-door-sign/pencil", width=PEN_W, height=PEN_H, cx=0.0, cy=PEN_H / 2)
    pen_f = filled(pen)
    pen_lines = pen_f.difference(pen)
    # graphite tip: everything right of the short line across the cone
    tip_line = max(G.polys(pen_lines), key=lambda p: p.bounds[0])
    # (cost pass: only the last GRAPHITE mm of the point is filled, not the drawing's longer tip, and the
    # drawing's own tip line is dropped, so the billed engraving box is small)
    tip_x = pen_f.bounds[2]
    graphite = pen_f.intersection(G.rect(100, 200, tip_x - GRAPHITE, -50))
    pen_lines = pen_lines.difference(tip_line.buffer(0.5))
    # pencil body between the two long facet lines (text box)
    facets = sorted((p for p in G.polys(pen_lines) if p.bounds[2] - p.bounds[0] > 100), key=lambda p: p.bounds[1])
    body = (facets[0].bounds[0], facets[0].bounds[3], facets[0].bounds[2], facets[1].bounds[1])
    # end the facet lines 6 mm before the scalloped wood edge: engraving is billed per block bounding box,
    # and lines that touch the scallop make one 230 x 54 mm block (~$15) instead of three thin ones (~$3)
    scallop = [p for p in G.polys(pen_lines) if p.bounds[0] > body[2] and p is not tip_line]
    cut_x = min(p.bounds[0] for p in scallop) - 6.0
    ferrule = [p for p in G.polys(pen_lines) if p.bounds[2] < body[0]]
    start_x = max(p.bounds[2] for p in ferrule) + 6.0
    pen_lines = pen_lines.difference(G.rect(body[2] + 0.5 - cut_x, PEN_H + 10, cut_x, -5))
    pen_lines = pen_lines.difference(G.rect(start_x - body[0] + 0.5, PEN_H + 10, body[0] - 0.5, -5)
                                     .difference(unary_union(ferrule).buffer(0.5)))
    body = (start_x, body[1], cut_x, body[3])
    # cost pass: thin the long facet lines to LINE_W (billed box = line + 2 mm each side) and keep 2 of the
    # 3 ferrule lines (the eraser line and one crimp band)
    thin = []
    for p in G.polys(pen_lines):
        h = p.bounds[3] - p.bounds[1]
        if p.bounds[2] - p.bounds[0] > 100 and h > LINE_W:
            p = p.buffer(-(h - LINE_W) / 2, join_style="round")
        thin.append(p)
    ferrule = sorted(ferrule, key=lambda p: p.bounds[0])
    pen_lines = unary_union(thin).difference(ferrule[1].buffer(0.5))

    ap = art("classroom-door-sign/apple", width=APPLE_W)
    ah = ap.bounds[3] - ap.bounds[1]
    ap = affinity.translate(ap, APPLE_X, PEN_H - APPLE_SINK + ah / 2)
    ap_f = filled(ap)
    ap_lines = ap_f.difference(ap)
    # cost pass: keep the apple's highlight stroke, drop the leaf vein (the leaf reads from its outline)
    ap_lines = max(G.polys(ap_lines), key=lambda p: p.area) if not ap_lines.is_empty else ap_lines

    # fill the dimple between the apple's two bottom lobes down to the pencil, so the join has no notch
    ab = ap_f.bounds
    seat = ap_f.intersection(G.rect(300, 16.0, ab[0] - 50, ab[1])).convex_hull
    g = unary_union([pen_f, ap_f, seat]).buffer(0)
    g = g.buffer(2.5, quad_segs=8).buffer(-2.5, quad_segs=8)       # fillet the apple/pencil joins
    # the apple sits just above the top facet line, which runs on unbroken underneath it
    pen_eng = unary_union([pen_lines, graphite])
    eng = unary_union([pen_eng, ap_lines]).intersection(g.buffer(-0.4))
    minx, miny = g.bounds[0], g.bounds[1]
    sh = lambda x: affinity.translate(x, -minx, -miny)
    return sh(g), sh(eng), (body[0] - minx, body[1] - miny, body[2] - minx, body[3] - miny)


def text_line(name, grade, body):
    """'NAME — GRADE' on one line, centred in the body box, shrunk to fit its length."""
    x0, y0, x1, y1 = body
    room = (x1 - x0) - 16.0
    cap = CAP
    while True:
        wn = G.text_width(name, FONT, cap)
        wg = G.text_width(grade, FONT, cap)
        total = wn + wg + DASH_W + 2 * DASH_GAP
        if total <= room or cap < 6.0:
            break
        cap -= 0.25
    cx = (x0 + x1) / 2
    left = cx - total / 2
    yb = (y0 + y1) / 2 - cap / 2
    l1, _ = H.bold_text(name, FONT, cap, left + wn / 2, yb)
    bar = H.rule(left + wn + DASH_GAP + DASH_W / 2, yb + cap / 2, DASH_W, 2.4)
    l2, _ = H.bold_text(grade, FONT, cap, left + wn + 2 * DASH_GAP + DASH_W + wg / 2, yb)
    return unary_union([l1, bar, l2]), cap / CAP


def sign(name=NAME, grade=GRADE, poses=None):
    g, eng, body = drawing()
    txt, fit = text_line(name, grade, body)
    return Part("sign", MAT, g, engrave=unary_union([eng, txt]), poses=poses or [upright(0.0, 0.0, 0.0)],
                note="Birch 3 mm pencil-and-apple sign, one piece: cut the outline; engrave the detail lines, "
                     "the graphite tip and the name line on the top (front) face."), fit


@product
def classroom_door_sign():
    g = drawing()[0]
    W, Hh = g.bounds[2], g.bounds[3]
    part, fit = sign(poses=[upright(-W / 2, -1.6, 0.0)])
    door = [Component("classroom_door", "box", (W + 140, 44.0, Hh + 150), "navy_photo",
                      [Pose((-W / 2 - 70, 0.0, -80.0))]),
            Component("hanging_strip", "box", (16.0, 1.6, 24.0), "paper",
                      [Pose((x, -1.6, z)) for x, z in ((APPLE_X - 8, 70.0), (W / 2 - 110, 15.0))])]
    prod = Product(
        SLUG, "Classroom Door Sign", PRICE, "home",
        f"Classroom door sign, {W:.0f} x {Hh:.0f} mm ({W / 25.4:.1f} x {Hh / 25.4:.1f} in), birch ply 3 mm: a "
        f"cut-out hexagonal pencil with an apple resting on top, engraved \"{NAME} — {GRADE}\" along the pencil.",
        [part], components=door, camera="wall", stand="wall", priority=1,
        hardware=["2 pairs of removable picture-hanging strips (medium, e.g. Command-type), no holes in the door"],
        assembly=[
            "Wipe the door where the sign will go with rubbing alcohol and let it dry.",
            "Press the hanging-strip pairs together, peel one side and stick one behind the apple and one behind the "
            "pencil body near the point, on the back of the sign.",
            "Peel the other liners, line the sign up level and press it on the door for 30 seconds. To take it down "
            "at the end of the year, pull the strip tabs straight down slowly.",
        ],
        sample_text=f"{NAME} — {GRADE}",
        personalization="NAME and GRADE on one line (about 24 characters in total at 10 mm caps; longer lines "
                        "shrink to fit, e.g. ROOM 12, KINDERGARTEN). The CSV batch flags any line shrunk below 85%.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = fit
    notes, m10, _ = H.profit_notes(prod, PRICE, "personalised wooden teacher / classroom door signs sell for "
                                   "about $25-55 on Etsy (most $35-50 for a shaped, personalised sign); back-to-school "
                                   "and Teacher Appreciation Week are the peaks", box=BOX, hw_note="(hanging strips) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


NOTES_HEAD = """REBUILD 2026-10-29 (audit AUDIT_5 #180, 2/5: the apple on the end of the pencil read as a guitar). Fixes: the apple now rests ON TOP of a long horizontal pencil instead of forming its end; the pencil has a rounded eraser, engraved ferrule bands (no notches), two engraved hexagon facet lines, a scalloped sharpened-wood edge and an engraved graphite tip. Both shapes are traced Codex line art (art/classroom-door-sign/apple.png and pencil.png, prompt in PROMPT.md, log codex_classroom-door-sign.log); their white detail lines are engraved, so only the simple outline is cut.

Material: maple -> birch ply 3 mm, because Pololu has no maple. Price is a guess.

Vendor split: ONE vendor, Pololu (birch ply 3 mm, cutting and engraving in one order); no Ponoko part. Hanging strips are drop-shipped.

Text: the concept's "MRS. LOPEZ — 3RD GRADE" is ONE line along the pencil body, like the printing on a real pencil, between the facet lines; the em dash is an engraved bar. Bold sans (geom FONTS `sans_bold`), 10 mm caps, strokes >= 2 mm. Mounting is removable strips because most schools do not allow screws or nails in doors.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the birch sign, pack flat with the strips | Fabricator (Pololu) | Birch comes off the laser clean; no finish needed indoors |
| Hanging strips | Hardware supplier, drop-shipped to the fabricator | Stock retail item |
| Teacher name + grade -> sign file | Andrew (per order) | `python kit_classroom_door_sign.py --csv teachers.csv` (a school can order a whole hallway in one CSV); an order form that writes the CSV removes this step |
| Stick it on the door | Customer | |
"""


def _make(r):
    p, fit = sign(r["name"].upper(), r["grade"].upper())
    return p, f"{r['name']}-{r['grade']}", fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Classroom door sign: one sign file per teacher from a CSV")
    ap.add_argument("--csv", required=True, help="columns name, grade [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name", "grade"], _make, ["name", "grade"],
                               shared_note="Plus {n} x 2 pairs of hanging strips.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
