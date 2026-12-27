"""B2B kit (round 12, #131): donor recognition board with slide-in name plates.

FIX 2026-10-30 (audit 131: "cut face/spacer/back as one piece each (588 x 431 fits the 24 x 48 bed)"; 9 large
walnut parts with lapped seams the render hid). Ponoko's largest solid-walnut part is 295 x 508 mm, so a
one-piece 588 x 431 mm walnut layer cannot be bought anywhere in our vendor set. The board is therefore
Baltic birch 3 mm at Pololu (24 x 48 in bed): face, spacer and back are ONE piece each (no seams). The face
is UV colour printed at Pololu in a deep walnut brown with the header in cream (one printed part instead of
engraving 500 mm of header), and the plates are birch 3 mm, engraved dark (was maple, which Pololu does not
stock): pale plates on a dark board, as in the concept. One vendor. The sectioning code below is kept for
boards wider than the bed.


Concept: 09_Ideabook/concepts/round12/131-donor-wall.png (round12/PROMPT.md concept 131):
header "THANK YOU TO OUR SUPPORTERS", rows of small engraved maple name plates, school lobby.

The board (588 x 430 mm default, 2 columns x 4 rows) is wider than the 508 mm sheet limit, so it is built
from LAPPED SECTIONS: three glued layers whose seams never line up.
  face    walnut 3.2, 2 sections. One window per plate; the header is engraved on the top (front) face.
          Its seam is stepped: it runs up the gap between the plate columns, then jogs to pass between
          two header words, so no letter is cut.
  spacer  walnut 3.2: a comb (left section) + loose bars on the right. The gaps between the bars are the
          plate channels, open at the RIGHT edge of the board.
  back    walnut 3.2, 3 sections (walnut so an empty slot shows walnut, not plywood).
  plates  maple 3.2, 254 x 60 mm, name engraved; they slide in from the right edge, under the face's right
          margin, and butt end to end; each shows through its window. Adding or replacing a donor = slide.
Mounting: 4 corner screws through all layers with black screw caps.

Recurring add-on: `donor-wall-plate` (one engraved plate, mailed) is a second product in this module.
Plate generator:
    python kit_donor_wall.py --csv donors.csv [--name spring-2027] [--nest]
writes one plate file per donor (+ manifest), and with --nest also tightly nested 12 x 20 in sheets of
all the plates for the fabricator. CSV columns: name [, line2, order_id].
Board size: COLS / ROWS (and PLATE_W) parameters; the sections and seams follow.
Export both products: python run_kits.py donor-wall donor-wall-plate

World: board hanging on the wall plane y = T_TOTAL, front toward -Y, bottom edge at z = 0, mm.
"""
import os
import sys

from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r12_corp as R
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "donor-wall"
PLATE_SLUG = "donor-wall-plate"
HEADER = "THANK YOU TO OUR SUPPORTERS"
NAMES = ["EMMA WILSON", "OLIVIA REED", "LIAM PARKER", "ETHAN CLARKE",
         "NOAH BENNETT", "MIA TURNER", "AVA MORGAN", "LUCAS HAYES"]      # row by row, left to right
COLS, ROWS = 2, 4
import model  # noqa: E402
MAT_FACE = "birch_3_uv"
MAT_SPACER = MAT_BACK = "birch_3"
MAT_PLATE = "birch_3"
model.MATERIALS.setdefault(MAT_FACE, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed (Pololu): walnut-brown field, cream header",
    render="birch", laser=True))
UV_BROWN, UV_CREAM = (58, 36, 24), (236, 226, 204)
R.RATE_ALIAS.setdefault(MAT_FACE, "birch_3")      # cut/material rate of the printed face = birch 3 mm
t = T(MAT_FACE)
T_TOTAL = 3 * t

PLATE_W, PLATE_H = 254.0, 60.0
HIDE_X, LIP_Y = 12.0, 6.5            # plate hidden under the face at each end / top and bottom
CH_H = PLATE_H + 1.0                 # channel height (0.5 mm play top and bottom)
PITCH = 80.0                         # row pitch
M_SIDE, M_BOT = 40.0, 40.0           # side margin (left = plate stop) and bottom margin
HEAD_GAP, HEAD_CAP, M_TOP = 30.0, 22.0, 38.0
HOLE_D, HOLE_IN = 5.0, 18.0          # mounting holes
SHEET_LONG = 1219.0                  # Pololu bed 24 x 48 in: one-piece layers (was our 508 mm nest limit)
PLATE_CAP = 8.0
HW_COST = 4 * 0.35 + 0.30            # ESTIMATE: 4 screws + anchors + black caps, removable putty
PLATE_MAILER = 1.00                  # ESTIMATE: rigid mailer for an add-on plate
TIERS = [(1, 749), (2, 699), (5, 649), (10, 599)]
PLATE_TIERS = [(1, 59), (10, 25), (25, 22), (50, 21), (100, 20)]


def dims(cols=COLS, rows=ROWS):
    W = 2 * M_SIDE + cols * PLATE_W
    top_ch = M_BOT + (rows - 1) * PITCH + CH_H
    H = top_ch + HEAD_GAP + HEAD_CAP + M_TOP
    return W, H, top_ch


def channel(k, W):
    y = M_BOT + k * PITCH
    return G.rect(W - M_SIDE + 5.0, CH_H, M_SIDE, y)           # runs out past the right edge


def window(c, k):
    x = M_SIDE + c * PLATE_W + HIDE_X
    y = M_BOT + k * PITCH + 0.5 + LIP_Y
    return G.rrect(PLATE_W - 2 * HIDE_X, PLATE_H - 2 * LIP_Y, 1.5, x, y)


def holes(W, H):
    return unary_union([G.circle(x, y, HOLE_D / 2, 24) for x in (HOLE_IN, W - HOLE_IN) for y in (HOLE_IN, H - HOLE_IN)])


def header_geom(W, top_ch, header=HEADER, dx=0.0):
    g, _ = R.fit_text(header, R.FONT_HEAD, HEAD_CAP, W / 2 + dx, top_ch + HEAD_GAP, W - 70, 0.8)
    return g


SHEET_SHORT = 609.6


def header_layout(W, top_ch, cols, header=HEADER):
    """(header geometry, face seam x, jog x, header shift). The face seam must leave both face pieces within
    the 305 mm sheet width, so the jog has to land in [W - 305, 305]; the header is shifted the few mm
    needed to put its nearest word gap there."""
    head = header_geom(W, top_ch, header)
    if W <= SHEET_LONG:
        return head, None, None, 0.0
    sx = face_seam_x(W, cols)
    lo, hi = W - SHEET_SHORT + 3.0, SHEET_SHORT - 3.0
    xs = sorted((p.bounds[0], p.bounds[2]) for p in G.polys(head))
    words = [(a[1] + b[0]) / 2 for a, b in zip(xs, xs[1:]) if b[0] - a[1] > 8.0]
    if not words:
        return head, sx, sx, 0.0
    gap = min(words, key=lambda g: abs(g - sx))
    dx = (lo - gap) if gap < lo else (hi - gap) if gap > hi else 0.0
    return header_geom(W, top_ch, header, dx), sx, gap + dx, dx


def face_seam_x(W, cols):
    """Seam up the gap between two plate columns nearest the centre."""
    c = max(1, cols // 2)
    return M_SIDE + c * PLATE_W


def split_x(shape, xs, H, steps=None):
    """Split a board-sized shape at vertical seams xs. steps: {i: (y_jog, x_top)} makes seam i stepped:
    vertical at xs[i] up to y_jog, then at x_top above it."""
    pieces, prev = [], None
    for i, x in enumerate(list(xs) + [None]):
        if x is None:
            right = None
        else:
            j = (steps or {}).get(i)
            if j:
                yj, xt = j
                right = Polygon([(x, -1), (1e4, -1), (1e4, H + 1), (xt, H + 1), (xt, yj), (x, yj)])
            else:
                right = G.rect(1e4, H + 2, x, -1)
        region = G.rect(1e4, H + 2, -1e3, -1) if prev is None else prev
        piece = region if right is None else region.difference(right)
        pieces.append(shape.intersection(piece).buffer(0))
        prev = right
    return pieces


def build(names=NAMES, header=HEADER, cols=COLS, rows=ROWS):
    W, H, top_ch = dims(cols, rows)
    board = G.rect(W, H)
    hl = holes(W, H)
    chans = unary_union([channel(k, W) for k in range(rows)])
    wins = unary_union([window(c, k) for c in range(cols) for k in range(rows)])
    head, sx, gx, _ = header_layout(W, top_ch, cols, header)

    # --- face: 1 seam (stepped through a header word gap) if wider than the sheet
    face = board.difference(unary_union([wins, hl]))
    if W > SHEET_LONG:
        faces = split_x(face, [sx], H, {0: (top_ch + 8.0, gx)})
    else:
        faces = [face]
    # --- back: seams at thirds (never on the face seam)
    back = board.difference(hl)
    n_back = 1 if W <= SHEET_LONG else 3
    back_xs = [W * i / n_back for i in range(1, n_back)]
    backs = split_x(back, back_xs, H)
    # --- spacer: comb on the left, loose pieces on the right of its seam
    spacer = board.difference(unary_union([chans, hl]))
    sp_x = W * 0.40 if W > SHEET_LONG else None
    if sp_x:
        sp_left, sp_right = split_x(spacer, [sp_x], H)
    else:
        sp_left, sp_right = spacer, None

    def up(x0, piece, yb, ref=None):
        """Parts keep their board coordinates, so the pose only shifts by the board's left edge (and, for a
        repeated part drawn at `ref`, by its offset from ref)."""
        if ref is None:
            return upright(x0, yb, 0.0)
        return upright(x0 + piece.bounds[0] - ref.bounds[0], yb, piece.bounds[1] - ref.bounds[1])

    xl = -W / 2
    parts = []
    import fixkit_post as FP
    FP.reset(SLUG)
    for i, f in enumerate(faces):
        nm0 = "face" if len(faces) == 1 else ("face_left", "face_right")[i] if len(faces) == 2 else f"face_{i + 1}"
        FP.uv_print(SLUG, nm0, f, [(f, UV_BROWN), (head.intersection(f.buffer(0.01)), UV_CREAM)], bg=UV_BROWN)
        eng = None if MAT_FACE == "birch_3_uv" else head.intersection(f.buffer(0.01))
        nm = "face" if len(faces) == 1 else ("face_left", "face_right")[i] if len(faces) == 2 else f"face_{i + 1}"
        parts.append(Part(nm, MAT_FACE, f, engrave=None if (eng is None or eng.is_empty) else eng, poses=[up(xl, f, t)],
                          note="Birch 3 mm face, ONE piece: plate windows and mounting holes cut; top (front) face UV "
                               "printed walnut brown with the header in cream (uv_print/face_600dpi.png)."))
    sp_pieces = [("spacer_comb", sp_left)]
    if sp_right is not None:
        loose = sorted(G.polys(sp_right), key=lambda p: p.bounds[1])
        bot, mids, top = loose[0], loose[1:-1], loose[-1]
        sp_pieces += [("spacer_bottom_right", bot), ("spacer_top_right", top)]
        if mids:
            m0 = mids[0]
            parts_bar = Part("spacer_bar_right", MAT_SPACER, m0, count=len(mids),
                             poses=[up(xl, m, 2 * t, m0) for m in mids],
                             note=f"Birch 3 mm spacer bar between two plate channels, {len(mids)} per board.")
    for nm, pc in sp_pieces:
        parts.append(Part(nm, MAT_SPACER, pc, poses=[up(xl, pc, 2 * t)],
                          note="Birch 3 mm spacer, one piece (a comb): the gaps are the plate channels (open at the right edge)."))
    if sp_right is not None and mids:
        parts.append(parts_bar)
    for i, b in enumerate(backs):
        nm = "back" if len(backs) == 1 else f"back_{('left', 'middle', 'right')[i] if len(backs) == 3 else i + 1}"
        parts.append(Part(nm, MAT_BACK, b, poses=[up(xl, b, 3 * t)],
                          note="Birch 3 mm back, one piece."))
    # --- plates
    for i, nmz in enumerate(names[:cols * rows]):
        c, k = i % cols, rows - 1 - i // cols
        parts.append(Part(f"plate_{i + 1:02d}", MAT_PLATE, plate_shape(), engrave=plate_engrave(nmz)[0],
                          poses=[upright(xl + M_SIDE + c * PLATE_W, 2 * t, M_BOT + k * PITCH + 0.5)],
                          note=f"Birch 3 mm donor plate '{nmz}', engraved on the top (front) face."))
    caps = [Component("screw_cap", "cyl", (6.0, 4.0), "black_metal",
                      [Pose((xl + x, 0.0, z), (90, 0, 0)) for x in (HOLE_IN, W - HOLE_IN) for z in (HOLE_IN, H - HOLE_IN)])]
    return parts, caps, (W, H)


def plate_shape():
    return G.rect(PLATE_W, PLATE_H)


def plate_engrave(name, line2=""):
    cx, cy = PLATE_W / 2, PLATE_H / 2
    maxw = PLATE_W - 2 * HIDE_X - 46
    if line2:
        g1, f1 = R.fit_text(name, R.FONT_HEAD, PLATE_CAP, cx, cy + 2.5, maxw, 0.5)
        g2, f2 = R.fit_text(line2, R.FONT_BODY, 6.0, cx, cy - 10.5, maxw, 0.4)
        g, f = unary_union([g1, g2]), min(f1, f2)
    else:
        g, f = R.fit_text(name, R.FONT_HEAD, PLATE_CAP, cx, cy - PLATE_CAP / 2, maxw, 0.5)
    dots = [G.circle(x, cy, 1.6, 20) for x in (HIDE_X + 9.0, PLATE_W - HIDE_X - 9.0)]
    return unary_union([g] + dots), f


NOTES_HEAD = """B2B kit for schools, churches, clinics and non-profits. Prices are guesses (laser-cut wood donor boards with name plates sell ~$600-1,500; add-on plates ~$15-40 each).

FIX 2026-10-30 (audit 131, fidelity 4, make risk High). The old board was 9 large walnut sections lapped in three glued layers so every part fitted our 305 x 508 mm nest limit; the render hid the seams the real board would show. The audit asked for one piece per layer on Pololu's 24 x 48 in bed. Solid walnut only comes from Ponoko, whose largest walnut part is 295 x 508 mm, so a one-piece {W:.0f} x {H:.0f} mm walnut layer is impossible. Now: face, spacer and back are each ONE piece of Baltic birch 3 mm cut at Pololu (no seams at all); the face is **UV colour printed** at Pololu in a deep walnut brown with the header in cream (no engraving on the face), and the 8 plates are birch 3 mm engraved dark. Pale plates on a dark board, like the concept. 3 board parts + plates (was 9 board parts + plates).

UV PRINT COST (included in the tier table below, with the hardware): face {uvsq:.2f} sq ft x $15 = ${uv:.2f} + $50 setup per layout (each school's header is its own layout) = ${uvt:.2f} per board. The header engraving it replaces was ~${hdr:.2f}.

Slide-in plates: birch 3 mm plates in birch 3 mm channels. Plate and spacer are the same nominal stock, so **test-fit first**: if a plate binds, cut the spacer from the thickest birch sheet in the batch (or 4 mm stock); a plate must slide with light finger pressure. A pea of removable putty behind the last plate in a row stops it walking out of the open edge.

Engraving: names 8 mm caps bold sans on the plates, with two 3.2 mm engraved dots per plate standing in for the concept's screw heads. The board includes the first {n} plates. The customer glues the three layers (wood glue, clamped flat with books for 1 hour).

**Vendor split.** Everything at **Pololu** (Las Vegas): birch 3 mm face (cut + UV print), spacer, back and plates (cut + engrave). Nothing at Ponoko: walnut cannot be bought in one piece this size, and one vendor keeps the recurring add-on plates simple. Screws, anchors, caps and putty come from a hardware supplier.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the 3 board layers, UV print the face, cut + engrave the first plates, pack flat | Pololu | One material (Baltic birch 3 mm) + UV print. No finishing |
| Screws, anchors, caps, putty | Hardware supplier, drop-shipped to the fabricator | Standard items |
| Donor list -> plate files (and nested sheets) | Andrew | `python kit_donor_wall.py --csv donors.csv --nest`. An order page where the school uploads its CSV and the script runs would remove this |
| Add-on plates (recurring) | Fabricator cuts, engraves and mails | Batch them monthly to spread the $25 minimum |
| Glue the layers, hang, slide plates in | Customer (1 hour + glue time) | Two people for hanging |
"""


@product
def donor_wall():
    parts, comps, (W, H) = build()
    names = ", ".join(NAMES[:COLS * ROWS])
    prod = Product(
        SLUG, "Donor Recognition Board", TIERS[0][1], "corporate",
        f"Donor recognition board, {W:.0f} x {H:.0f} x {T_TOTAL:.1f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): a "
        f"three-layer birch board, its face UV printed walnut brown with \"{HEADER}\" in cream, with {COLS * ROWS} slide-in birch name plates "
        f"({COLS} columns x {ROWS} rows).",
        parts, components=comps, camera="wall", stand="wall", priority=1,
        hardware=["4 x #8 x 1-1/2 in wood screws + 4 wall anchors", "4 x black screw-cover caps 12 mm",
                  "1 x pack removable mounting putty", "Wood glue (customer's own, ~30 ml)"],
        assembly=[
            "Lay the printed face, printed side down, on a clean floor.",
            "Spread wood glue thinly on the back of the face and lay the spacer (the comb) on it, its spine on the "
            "left edge. Line up the mounting holes and the outer edges. The gaps between the teeth are the plate "
            "channels; keep glue out of them.",
            "Glue the back on top, matching the outer edges and holes. Put a flat board and some books on it for "
            "1 hour.",
            "Hold the board on the wall, level it, mark the four holes, fit the anchors and screw it up. Press a "
            "cap over each screw.",
            "Slide the plates in from the right edge, engraved side out, one row at a time: the left-column "
            "plate first (push it until it stops), then the right-column plate. Press a pea of putty behind the "
            "right end of each row's last plate.",
            "To add a donor later, slide the row's plates out from the right and slide the new plate in.",
        ],
        sample_text=f"{HEADER} / {names}",
        personalization="HEADER (up to ~30 characters), NAMES (one per plate, up to ~20 characters; optional "
                        "second line via the CSV), COLS x ROWS board size.",
    )
    W, H, top_ch = dims()
    head, sx, gx, hdx = header_layout(W, top_ch, COLS)
    import costing
    uvsq = W * H / 92903.04
    hdr = costing.engrave_sqin(head) * costing.ENGRAVE_PER_SQIN
    uv = uvsq * costing.UV_SQFT
    prod._hw_cost = HW_COST + uv + costing.UV_SETUP      # UV print + its per-layout setup, charged to every board
    prod._max_mm = W
    notes, _ = R.cost_notes(prod, TIERS, box=7.0, unit="board", hw_note="(screws, anchors, caps, putty, UV print + setup) ",
                            box_note="kit box + printed card $7.00 (over 450 mm)")
    head_txt = NOTES_HEAD.format(W=W, H=H, uvsq=uvsq, uv=uv, uvt=uv + costing.UV_SETUP, hdr=hdr,
                                 delta=uv + costing.UV_SETUP - hdr, n=COLS * ROWS)
    plate_prod = plate_product()
    pnotes, _ = R.cost_notes(plate_prod, PLATE_TIERS, box=PLATE_MAILER, unit="plate", hw_note="",
                             box_note=f"rigid mailer ${PLATE_MAILER:.2f}")
    prod.process_notes = (head_txt + "\n" + notes + "\n### Add-on plates (recurring, product `donor-wall-plate`)\n\n"
                          + pnotes.split("\n", 2)[2] + "\n" + TOUCH)
    return prod


def plate_product(name="NEW DONOR NAME"):
    eng, fit = plate_engrave(name)
    pl = Part("plate", MAT_PLATE, plate_shape(), engrave=eng, poses=[upright(-PLATE_W / 2, t, 0.0)],
              note="Birch 3 mm add-on donor plate, engraved on the top (front) face.")
    prod = Product(PLATE_SLUG, "Donor Board Add-on Plate", PLATE_TIERS[1][1], "corporate",
                   f"Add-on donor plate, {PLATE_W:.0f} x {PLATE_H:.0f} x {t} mm birch, engraved; slides into the "
                   "donor-wall board.", [pl], camera="front_3q", stand="table", priority=1,
                   hardware=["Rigid mailer"],
                   assembly=["Slide the row's plates out of the board from the right edge, slide the new plate in "
                             "(engraved side out) and push the others back."],
                   sample_text=name, personalization="NAME (up to ~20 characters) [+ optional LINE2].")
    prod._hw_cost = 0.0
    prod._text_fit = fit
    prod._max_mm = PLATE_W
    return prod


@product
def donor_wall_plate():
    prod = plate_product("EMMA WILSON")
    notes, _ = R.cost_notes(prod, PLATE_TIERS, box=PLATE_MAILER, unit="plate",
                            box_note=f"rigid mailer ${PLATE_MAILER:.2f}")
    prod.process_notes = ("Recurring add-on for `donor-wall`: one engraved maple plate. Generate a batch with "
                          "`python kit_donor_wall.py --csv donors.csv --nest`.\n\n" + notes + "\n" + TOUCH)
    return prod


def _make(r):
    eng, fit = plate_engrave(r["name"], r.get("line2", ""))
    return Part("plate", MAT_PLATE, plate_shape(), engrave=eng), r["name"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Donor wall plate generator: one plate file per donor from a CSV")
    ap.add_argument("--csv", required=True, help="columns name [, line2, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    ap.add_argument("--nest", action="store_true", help="also write nested 12 x 20 in sheets of all plates")
    a = ap.parse_args()
    out, man = R.run_csv_batch(PLATE_SLUG, a.csv, a.name, ["name"], _make, ["name", "line2"],
                               shared_note="Baltic birch 3 mm, 254 x 60 mm each.")
    if a.nest:
        rows = [r for r in R.read_csv(a.csv) if r.get("name")]
        items = [_make(r)[0] for r in rows]
        n, s = R.write_nest(items, out, "plates", "Donor plates (birch 3 mm)", gap=1.5)
        print(f"nested {n} plates on {s} sheet(s)")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
