"""Advanced flat-pack kit: military service flag plaque with a challenge-coin slot
("SGT. M. NGUYEN — 20 YEARS OF SERVICE").

Concept: 09_Ideabook/concepts/round7/58-service-plaque.png (round7/PROMPT.md concept 58).
Generic: no real branch emblem, seal or insignia anywhere.

Front view coordinates (mm): x across the plaque (0 = left edge), z up (0 = bottom edge). Every part
is a flat layer glued onto the one behind it; the plaque hangs on the wall facing -Y, wall at y = 0.

  wall pads   4 small walnut 3 pads on the back: the two upper ones carry the KEYHOLE hangers, the
              two lower ones keep the plaque parallel to the wall.
  base        walnut 6 board, 560 x 380 mm. Wider than the 508 mm sheet, so it is cut in 3 SECTIONS
              joined by hidden dovetail keys. The frame rails, the flag stripes and the plate backer
              are glued ACROSS the seams (a lapped / staggered lamination), so no seam runs through
              the whole stack. The base carries the screw-head pockets behind the keyholes and light
              engraved locator lines (all hidden under the parts).
  frame       walnut 6 stiles (2) and rails (4 identical halves; the rail seam is over the middle
              base section, away from the base seams) -> raised border, like the concept's tray.
  flag        a waving flag of 13 stripes cut along shared wave curves: 7 walnut 3 stripes and
              6 birch 6 stripes (so the light bands stand ~3 mm proud of the walnut = layered
              relief), 1.2 mm shadow gaps between all bands, plus a walnut 3 canton with the 50
              stars cut through over a birch 3 backer (light stars on dark walnut). Stars follow
              the wave.
FIX 2026-10-29 (audit 2 #57: "stripes are thin flat strips on a flat field"): deeper wave
(amplitude 4-13 mm, was 2-8), 1.2 mm shadow gaps so every band reads as a separate raised board,
cut-out star canton instead of a field engrave, maple -> birch, base 3.2 mm, corner-tick locators.
Old module: _replaced/kit_service_plaque_pre_fix.py.
  coin        an arched walnut bezel over the lower stripes: walnut 6 spacer with a 45.8 mm pocket,
              walnut 3 retainer with a bottom lip (the ledge) and a walnut 3 turn button on a brass
              screw at the top. Holds a standard 1.75 in (44.45 mm) challenge coin up to ~5 mm thick,
              swappable any time.
  plate       birch 3 name plate engraved with PLATE_TEXT on a walnut 3 backer.

Personalisation: PLATE_TEXT below (or call build(plate_text=...)).
"""
import math

import shapely
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "service-plaque"

# ------------------------------------------------------------------ personalisation
PLATE_TEXT = "SGT. M. NGUYEN — 20 YEARS OF SERVICE"
FONT = "serif"                       # geom.FONTS key (Georgia today; swap the table, not this file)

# FIX 2026-10-29: maple -> birch (Ponoko/Pololu stock); base board walnut 3.2 (was 6.4).
B3, B6, BASE_M = "birch_3", "birch_6", "walnut_3"
tW3, tW6, tM3, tM6 = T("walnut_3"), T("walnut_6"), T(B3), T(B6)
tBASE = T(BASE_M)

# ------------------------------------------------------------------ sheet limits
SHEET_W, SHEET_L, SHEET_MARGIN = 305.0, 508.0, 8.0

# ------------------------------------------------------------------ key dimensions
W, H = 560.0, 380.0                  # overall plaque (22.0 x 15.0 in)
CORNER_R = 4.0
RAIL = 24.0                          # frame border width
BASE_SEAMS = (187.0, 373.0)          # base section seams (3 sections, each < 289 mm wide)
DOVETAIL_Z = (175.0, 285.0)          # hidden dovetail keys on each seam (under the flag)
RAIL_SEAM = W / 2                    # rail halves meet over the middle base section

# flag
FX0, FX1 = 44.0, 516.0               # hoist edge, fly edge
FZ0 = 112.0                          # nominal bottom of stripe 1
STRIPE = 17.0                        # nominal stripe height (13 stripes -> 221 mm hoist)
N_STRIPES = 13
CANTON_W = 0.40 * (FX1 - FX0)        # canton spans the top 7 stripes
STAR_R = 6.2
GAP = 1.2                            # FIX: shadow gap between the bands (the base shows as a dark line)

# coin bezel
COIN_D = 44.45                       # 1.75 in standard challenge coin
POCKET_R = 22.9                      # 45.8 mm pocket
LIP = 4.5                            # retainer lip over the bottom of the pocket (the ledge)
CX = W / 2
CZ = 116.0                           # pocket centre
BEZ_W = 68.0
BEZ_Z0 = CZ - POCKET_R - 8.0         # bezel bottom
BEZ_Z1 = CZ + POCKET_R + 27.0        # bezel top (semicircular arch)
PIVOT = (CX, CZ + POCKET_R + 4.5)    # turn-button screw
BTN_W, BTN_L, BTN_HOLE_OFF = 9.0, 14.0, 4.5
PILOT_R, BTN_HOLE_R = 1.0, 1.7       # #4 screw: 2.0 mm pilot, 3.4 mm clearance in the button

# plate
PLATE_W, PLATE_H = 300.0, 28.0
PLATE_BORDER = 4.0
PLATE_Z = 44.0                       # plate bottom

# keyholes / pads
KEY_X = (140.0, 420.0)
KEY_Z = 280.0
PAD = 60.0
LOW_PAD_X, LOW_PAD_Z = (62.0, W - 62.0), 52.0

# y stack (toward the viewer = -y)
Y_WALL = 0.0
Y_BASE = Y_WALL - tW3                # base back face (pads are between it and the wall)
Y_BF = Y_BASE - tBASE                # base front face: frame, stripes, spacer, plate backer sit here
Y_RET = Y_BF - tW6                   # retainer back face (on the spacer)
Y_BTN = Y_RET - tW3                  # button back face
Y_PLATE = Y_BF - tW3                 # name plate back face


# ------------------------------------------------------------------ helpers
def up(y_back):
    """Upright pose for a part drawn in front-view plaque coordinates."""
    return Pose((-W / 2, y_back, 0.0), (90, 0, 0))


def locator(fp, inset=2.0, w=0.5):
    """Hidden placement line: a thin engraved ring just inside a part's footprint."""
    return fp.buffer(-inset, join_style="mitre").difference(fp.buffer(-inset - w, join_style="mitre"))


def fits_sheet(g):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= SHEET_W - 2 * SHEET_MARGIN and b <= SHEET_L - 2 * SHEET_MARGIN


def snap(g):
    return shapely.set_precision(g.buffer(0), 0.001)


# ------------------------------------------------------------------ the waving flag
def wave(x, k):
    """Vertical displacement of stripe boundary k (0 = flag bottom, 13 = flag top) at x.
    Amplitude grows from the hoist to the fly; a small phase shift per boundary keeps it organic."""
    u = (x - FX0) / (FX1 - FX0)
    a = 4.0 + 9.0 * u                       # FIX: deeper wave (was 2 + 6u)
    return (a * math.sin(2 * math.pi * 1.35 * u + 0.5 + 0.10 * k)
            + 2.0 * u * math.sin(2 * math.pi * 3.1 * u + 1.3 + 0.15 * k))


def curve(k, xa, xb, step=2.0):
    n = max(2, int(math.ceil((xb - xa) / step)))
    return [(xa + (xb - xa) * i / n, FZ0 + k * STRIPE + wave(xa + (xb - xa) * i / n, k)) for i in range(n + 1)]


def band(k0, k1, xa, xb):
    lo, hi = curve(k0, xa, xb), curve(k1, xa, xb)
    return Polygon(lo + hi[::-1]).buffer(0)


def canton_x():
    return FX0 + CANTON_W


def stars():
    """50 stars: 9 rows alternating 6 and 5, each displaced with the wave."""
    xa, xb = FX0, canton_x()
    out = []
    cw = xb - xa
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        zrow = FZ0 + 6 * STRIPE + (7 * STRIPE) * (r + 1) / 10.0
        for i in range(n):
            col = 2 * i + 1 if n == 6 else 2 * i + 2
            x = xa + cw * col / 12.0
            # interpolate the wave between the canton's bottom (k=6) and top (k=13) boundaries
            f = (r + 1) / 10.0
            z = zrow + (1 - f) * wave(x, 6) + f * wave(x, 13)
            out.append(G.star(x, z, STAR_R, STAR_R * 0.40))
    return unary_union(out)


def bezel():
    return G.arch_top(BEZ_W, BEZ_Z1 - BEZ_Z0, CX - BEZ_W / 2, BEZ_Z0, rise=BEZ_W / 2)


# ------------------------------------------------------------------ base sections
def seam_left_region(xs, flip=1):
    """Everything left of a vertical seam at xs with dovetail keys pointing right (+x)."""
    pts = [(-10.0, -10.0), (xs, -10.0)]
    for zb in DOVETAIL_Z:
        pts += [(xs, zb - 5.0), (xs + 8.0, zb - 8.0), (xs + 8.0, zb + 8.0), (xs, zb + 5.0)]
    pts += [(xs, H + 10.0), (-10.0, H + 10.0)]
    return Polygon(pts)


def base_sections(outline):
    a, b = (seam_left_region(x) for x in BASE_SEAMS)
    left = snap(outline.intersection(a))
    mid = snap(outline.intersection(b).difference(a))
    right = snap(outline.difference(b))
    return [left, mid, right]


# ------------------------------------------------------------------ sheet estimate
def sheet_estimate(parts):
    """Rough shelf-packing estimate of sheets per material (bounding boxes, 4 mm spacing)."""
    usable_w, usable_l = SHEET_W - 2 * SHEET_MARGIN, SHEET_L - 2 * SHEET_MARGIN
    by_mat = {}
    for p in parts:
        minx, miny, maxx, maxy = p.shape.bounds
        a, b = sorted((maxx - minx, maxy - miny))
        by_mat.setdefault(p.material, []).extend([(a, b)] * p.qty)
    out = {}
    for mat, items in by_mat.items():
        items.sort(key=lambda s: -s[0])
        sheets = []                          # each sheet: list of shelves [height, used_length]
        for a, b in items:                   # shelf height a (short side), length b along 492 mm
            placed = False
            for sh in sheets:
                for shelf in sh:
                    if shelf[0] >= a and shelf[1] + b + 4 <= usable_l:
                        shelf[1] += b + 4
                        placed = True
                        break
                if placed:
                    break
                used = sum(s[0] + 4 for s in sh)
                if used + a <= usable_w:
                    sh.append([a, b + 4])
                    placed = True
                    break
            if not placed:
                sheets.append([[a, b + 4]])
        out[mat] = len(sheets)
    return out


# ------------------------------------------------------------------ build
def build(plate_text=PLATE_TEXT):
    parts, comps = [], []
    outline = G.rrect(W, H, CORNER_R)

    # ---- flag geometry
    xc = canton_x()
    flag = band(0, N_STRIPES, FX0, FX1)
    bez = bezel()
    bez_clear = bez.buffer(0.3, join_style="mitre")
    canton = band(6, N_STRIPES, FX0, xc)

    stripe_parts = []
    for k in range(N_STRIPES):
        xa = xc if k >= 6 else FX0
        s = band(k, k + 1, xa, FX1).buffer(-GAP / 2, join_style="mitre")
        s = s.difference(bez_clear)
        pieces = sorted([p for p in G.polys(s) if p.area > 60.0], key=lambda p: p.bounds[0])
        walnut = k % 2 == 0
        mat = "walnut_3" if walnut else B6
        for j, pc in enumerate(pieces):
            tag = f"stripe_{k + 1:02d}" + ("" if len(pieces) == 1 else "_" + "abc"[j])
            side = "" if len(pieces) == 1 else (" (left of the coin bezel)" if j == 0 else " (right of the coin bezel)")
            stripe_parts.append(Part(
                tag, mat, snap(pc), poses=[up(Y_BF)],
                note=(f"Stripe {k + 1} of 13 counted from the bottom{side}; "
                      + ("walnut, 3.2 mm (the lower band)" if walnut else "birch, 6 mm (the raised band)")
                      + ". Number pencilled on the back by the customer if wanted.")))

    # canton (FIX): a walnut field with the 50 stars CUT OUT, over a birch backer that shows through
    # the star holes (light stars on dark walnut, as in the concept; no 34 sq in field engrave)
    st = stars()
    canton = canton.buffer(-GAP / 2, join_style="mitre")
    canton_back = Part("canton_backer", B3, snap(canton), poses=[up(Y_BF)],
                       note="Birch canton backer: shows through the star holes as the 50 light stars.")
    canton_part = Part("canton_star_field", "walnut_3", snap(canton.difference(st)), poses=[up(Y_BF - tM3)],
                       note="Walnut canton with the 50 stars cut through; glue it on the birch backer, edges flush.")

    # ---- coin bezel
    pocket = G.circle(CX, CZ, POCKET_R, 96)
    opening = pocket.intersection(G.rect(200, 200, CX - 100, CZ - POCKET_R + LIP))
    pilot = G.circle(*PIVOT, PILOT_R, 24)
    spacer = snap(bez.difference(pocket).difference(pilot))
    retainer_shape = snap(bez.difference(opening).difference(pilot))
    ret_eng = opening.buffer(2.6, quad_segs=32).difference(opening.buffer(2.0, quad_segs=32)).intersection(
        retainer_shape.buffer(-1.0))
    btn = G.rrect(BTN_W, BTN_L, BTN_W / 2, PIVOT[0] - BTN_W / 2, PIVOT[1] - (BTN_L - BTN_HOLE_OFF))
    btn = snap(btn.difference(G.circle(*PIVOT, BTN_HOLE_R, 24)))
    coin_parts = [
        Part("coin_spacer", "walnut_6", spacer, poses=[up(Y_BF)],
             note="Arched bezel spacer: the 45.8 mm hole is the coin pocket (the walnut base is its back)."),
        Part("coin_retainer", "walnut_3", retainer_shape, engrave=ret_eng, poses=[up(Y_RET)],
             note="Bezel front: the straight lip at the bottom of the window is the ledge the coin sits behind. "
                  "Engraved ring round the window (top face)."),
        Part("coin_turn_button", "walnut_3", btn, poses=[up(Y_BTN)],
             note="Turn button on a #4 brass screw: point it down to hold the coin, turn it sideways to swap coins."),
    ]

    # ---- plate
    plate = G.rrect(PLATE_W, PLATE_H, 2.0, CX - PLATE_W / 2, PLATE_Z)
    plate_b = plate.buffer(PLATE_BORDER, join_style="round")
    txt = G.text(plate_text, FONT, 8.0, 0, 0, "center", 0.5, max_w=PLATE_W - 30.0)
    txt = G.fit_block_center(txt, CX, PLATE_Z + PLATE_H / 2)
    plate_eng = unary_union([txt, G.border_line(PLATE_W, PLATE_H, 2.5, 0.5, CX - PLATE_W / 2, PLATE_Z, 1.0)])
    plate_parts = [
        Part("plate_backer", "walnut_3", snap(plate_b), poses=[up(Y_BF)],
             note="Walnut frame behind the name plate (4 mm dark border); bridges both base seams."),
        Part("name_plate", B3, snap(plate), engrave=plate_eng, poses=[up(Y_PLATE)],
             note=f"Birch name plate, engraved '{plate_text}' (top face). Mask with transfer tape before "
                  "engraving so it comes off clean."),
    ]

    # ---- frame
    stile = G.rect(RAIL, H)
    rail_len = RAIL_SEAM - RAIL
    rail = G.rect(rail_len, RAIL)
    # the outer corners of the plaque are rounded r4: trim the stiles to the outline
    stile_l = snap(stile.intersection(outline))
    rail_poses = [Pose((-W / 2 + RAIL, Y_BF, 0.0), (90, 0, 0)),
                  Pose((-W / 2 + RAIL_SEAM, Y_BF, 0.0), (90, 0, 0)),
                  Pose((-W / 2 + RAIL, Y_BF, H - RAIL), (90, 0, 0)),
                  Pose((-W / 2 + RAIL_SEAM, Y_BF, H - RAIL), (90, 0, 0))]
    # right stile = left stile turned round 180 deg in plane
    stile_poses = [up(Y_BF), Pose((W / 2, Y_BF - tW6, 0.0), (90, 0, 180))]
    frame_parts = [
        Part("frame_stile", "walnut_6", stile_l, poses=stile_poses,
             note="Left and right frame stiles (cut 2; the right one is the same part turned over)."),
        Part("frame_rail", "walnut_6", snap(rail), poses=rail_poses,
             note="Top and bottom rail halves (cut 4, all the same). They meet at the centre line, "
                  "away from the base seams."),
    ]

    # ---- base sections, keyhole pockets, locators
    pockets = unary_union([G.rrect(13.0, 30.0, 6.5, x - 6.5, KEY_Z - 7.0) for x in KEY_X])
    base_all = outline.difference(pockets)
    secs = base_sections(base_all)
    # FIX (cost): corner ticks only instead of full locator rings (~$21 of engraving -> ~$4)
    rings = unary_union([locator(flag), locator(bez), locator(plate_b),
                         locator(G.rect(W - 2 * RAIL, H - 2 * RAIL, RAIL, RAIL), 1.5)])
    flag_corners = [(FX0, FZ0 + wave(FX0, 0)), (FX1, FZ0 + wave(FX1, 0)),
                    (FX0, FZ0 + N_STRIPES * STRIPE + wave(FX0, N_STRIPES)),
                    (FX1, FZ0 + N_STRIPES * STRIPE + wave(FX1, N_STRIPES))]
    pb = plate_b.bounds
    corner_pts = flag_corners + [(pb[0], pb[1]), (pb[2], pb[1]), (pb[0], pb[3]), (pb[2], pb[3]),
                                 (CX - BEZ_W / 2, BEZ_Z0), (CX + BEZ_W / 2, BEZ_Z0),
                                 (RAIL, RAIL), (W - RAIL, RAIL), (RAIL, H - RAIL), (W - RAIL, H - RAIL)]
    guides = rings.intersection(unary_union([G.circle(x, z, 10.0, 24) for x, z in corner_pts]))
    # stripe-end ticks: each band's outline for 8 mm at both ends (hidden once glued) sets the 1.2 mm gaps
    ends = unary_union([G.rect(8.0, H, FX0, 0), G.rect(8.0, H, FX1 - 8.0, 0), G.rect(8.0, H, xc + GAP / 2, 0)])
    ticks = unary_union([locator(p.shape, 0.4, 0.6) for p in stripe_parts]).intersection(ends)
    guides = unary_union([guides, ticks])
    names = ["base_left", "base_centre", "base_right"]
    notes = ["Left base section (keyhole pocket under the star field). Dovetail keys lock into the centre section.",
             "Centre base section; the coin pocket's back. Dovetail keys on both sides.",
             "Right base section (keyhole pocket under the top stripes)."]
    base_parts = []
    for nm, sec, nt in zip(names, secs, notes):
        g = guides.intersection(sec.buffer(-0.8))
        base_parts.append(Part(nm, BASE_M, sec, engrave=g if not g.is_empty else None,
                               poses=[up(Y_BASE)],
                               note=nt + " Light engraved corner ticks and stripe-end ticks (top face) show where the flag, "
                                         "coin bezel, plate and frame go; all end up hidden."))

    # ---- wall pads (keyhole hangers)
    keyhole = lambda x: unary_union([G.circle(x, KEY_Z, 5.0, 32), G.rrect(5.2, 17.6, 2.6, x - 2.6, KEY_Z)])
    pad_k = snap(G.rrect(PAD, PAD, 6.0, KEY_X[0] - PAD / 2, KEY_Z - PAD / 2 + 8.0).difference(keyhole(KEY_X[0])))
    pad_plain = snap(G.rrect(PAD, PAD, 6.0, LOW_PAD_X[0] - PAD / 2, LOW_PAD_Z - PAD / 2))
    dx_k = KEY_X[1] - KEY_X[0]
    dx_p = LOW_PAD_X[1] - LOW_PAD_X[0]
    pad_parts = [
        Part("wall_pad_keyhole", "walnut_3", pad_k,
             poses=[up(Y_WALL), Pose((-W / 2 + dx_k, Y_WALL, 0.0), (90, 0, 0))],
             note="Keyhole hanger pad (cut 2). Glue to the back, round end of the keyhole DOWN, over the "
                  "pocket in the base."),
        Part("wall_pad", "walnut_3", pad_plain,
             poses=[up(Y_WALL), Pose((-W / 2 + dx_p, Y_WALL, 0.0), (90, 0, 0))],
             note="Lower spacer pad (cut 2): keeps the plaque parallel to the wall."),
    ]

    parts = base_parts + pad_parts + frame_parts + stripe_parts + [canton_back, canton_part] + coin_parts + plate_parts

    # ---- checks
    bad = []
    for p in parts:
        if not fits_sheet(p.shape):
            b = p.shape.bounds
            bad.append(f"{p.name} ({b[2] - b[0]:.0f} x {b[3] - b[1]:.0f} mm) does not fit the 305 x 508 sheet")
    inner = G.rect(W - 2 * RAIL, H - 2 * RAIL, RAIL, RAIL)
    for nm, g in [("flag", flag), ("bezel", bez), ("plate backer", plate_b)]:
        if not g.within(inner):
            bad.append(f"{nm} runs under the frame")
    if bez.intersects(plate_b):
        bad.append("coin bezel hits the plate")
    if not pockets.within(unary_union([flag, canton]).buffer(-3)):
        bad.append("keyhole pocket is not hidden under the flag")
    if bad:
        raise ValueError("; ".join(bad))

    # ---- 3D hardware
    coin_z = CZ - POCKET_R + COIN_D / 2
    comps += [
        Component("challenge_coin_customer", "cyl", (COIN_D / 2, 3.3), "brass",
                  [Pose((CX - W / 2, Y_BF - 0.05, coin_z), (90, 0, 0))]),
        Component("brass_screw_button", "cyl", (3.4, 1.8), "brass",
                  [Pose((PIVOT[0] - W / 2, Y_BTN - tW3, PIVOT[1]), (90, 0, 0))]),
    ]
    return parts, comps


@product
def service_plaque():
    parts, comps = build()
    depth = -(Y_BTN - tW3)
    n_pieces = sum(p.qty for p in parts)
    sheets = sheet_estimate(parts)
    sheet_txt = ", ".join(f"{k} x{v}" for k, v in sorted(sheets.items()))
    n_stripe = sum(1 for p in parts if p.name.startswith("stripe_"))
    summary = (f"Military service flag plaque, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in), about "
               f"{depth:.0f} mm deep at the coin bezel. A framed walnut board (3 lapped sections) carries a waving "
               f"flag of alternating walnut and raised birch stripe bands ({n_stripe} stripe pieces) with a walnut canton "
               f"with 50 cut-out stars over birch, an arched walnut coin bezel that holds a customer's "
               f"standard 1.75 in challenge coin behind a ledge and a turn button, and a birch name plate "
               f"\"{PLATE_TEXT}\". Two hidden keyhole hangers. {n_pieces} laser pieces. No branch emblems.")
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        f"| Cut + engrave all parts ({sheet_txt} sheets, estimate), parts left in the sheet on micro-tabs, "
        "transfer-tape masking on the birch name plate before engraving | Fabricator (Ponoko, one order) | Send the `.svg` files. "
        "Every part fits 305 x 508 mm (largest: the 187 x 380 mm base sections and the 472 mm bottom stripes). "
        "No stain, paint or sanding: the walnut / birch contrast is the stock itself and the stars are cut "
        "through the walnut canton. |\n"
        "| Pack the sheets flat with a printed assembly card + QR | Fabricator | Flat box about 520 x 330 x 50 mm. |\n"
        "| Hardware bag: 2 x #8 pan-head screws + anchors, 1 x #4 x 5/8 in brass round-head screw, wood glue | "
        "Hardware supplier (McMaster-Carr / Bolt Depot), drop-shipped pre-bagged to the fabricator | All "
        "standard catalog items. |\n"
        "| Challenge coin | Customer (their own coin) | Optional upsell: a generic stock 1.75 in coin. |\n"
        "| Gluing, hanging | Customer | About 1.5 h plus glue time. |\n"
        "| Per-order plate text: edit PLATE_TEXT, run `python run_kits.py service-plaque`, send the "
        "`name_plate` SVG | Andrew (about 2 min) | Remove it with a web order form that writes the text and "
        "runs the generator, so the fabricator gets the plate SVG directly. |\n"
        "| First test cut: stripe-to-stripe fit along the wave seams, dovetail key fit, coin pocket fit "
        "with a real coin | Andrew (once) | Fold into the batched tolerance-comb order. |\n\n"
        "Nothing needs Andrew's hands per order except the plate text (see above). No finish of any kind "
        "is needed: the parts come off the laser finished.")
    return Product(
        SLUG, "Service Flag Coin Plaque", 179, "plaque", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=[
            "2 x #8 x 1-1/4 in pan-head wood screws + 2 drywall anchors (keyhole hangers; heads 3 mm proud of the wall)",
            "1 x #4 x 5/8 in brass slotted round-head wood screw (coin turn button)",
            "Wood glue (Titebond II), 30 ml",
            "Challenge coin: customer-supplied, standard 1.75 in (44.45 mm) diameter, up to ~5 mm thick",
        ],
        assembly=[
            "Lay out the parts. Peel the masking tape from the name plate. "
            "Pencil the stripe number (stripe_01 = bottom) on the back of each stripe as you take it out.",
            "Base: lay the three walnut base sections face up (engraved lines on top) and push the dovetail keys "
            "together on a flat table. Glue the seams lightly. Do not move the board until step 4 is done.",
            "Frame: glue the two stiles along the left and right edges and the four rail halves along the top and "
            "bottom (they meet at the centre line). The frame bridges the base seams; keep the outer edges flush.",
            "Flag: glue the walnut stripe_01 inside the locator line at the bottom of the flag, then stripe_02 "
            "(birch) above it, its ends on the engraved ticks so a thin 1.2 mm shadow gap stays between the "
            "two wave edges, and so on up to stripe_06. Glue the coin spacer "
            "(arched walnut piece) inside its arch locator first so the cut stripes (a/b) butt against it. Then "
            "glue the birch canton backer (top left), the walnut star canton on it (edges flush; the birch shows "
            "through as the stars) and stripes 07-13 to the right of it, again on their ticks. The stripes bridge the "
            "base seams. Weight the board flat for 30 minutes.",
            "Coin bezel: glue the retainer (arched piece with the window and the straight bottom lip) on the "
            "spacer, edges flush, lip at the bottom. Keep glue away from the window.",
            "Plate: glue the walnut plate backer inside its locator line, then the birch name plate centred on it "
            "(an even 4 mm walnut border).",
            "Back: turn the plaque over on a towel. Glue the two keyhole pads over the slots in the base, round end "
            "of each keyhole DOWN, and the two plain pads at the lower corners. Leave 1 hour.",
            "Coin: tip the bottom edge of the coin in behind the lip, press the top in, and put the turn button "
            "over it with the brass screw (pointing down = locked). Turn it sideways to change coins.",
            "Hang: drive the two pan-head screws 280 mm apart, level, leaving 3 mm of each head out (anchors in "
            "drywall). Hook both keyholes over them and slide the plaque down.",
        ],
        sample_text=PLATE_TEXT,
        personalization="One-line plate: rank, name and years (up to ~40 characters), e.g. "
                        "\"SGT. M. NGUYEN — 20 YEARS OF SERVICE\". Change PLATE_TEXT in kit_service_plaque.py "
                        "(or call build(plate_text=...)) and re-run `python run_kits.py service-plaque`.",
        process_notes=(
            "FIX 2026-10-29 (audit 2 #57, fidelity 3: 'stripes are thin flat strips on a flat field; the concept's "
            "deep, waving raised bands are lost; looks engraved not layered'). Changes: every stripe is a full-width "
            "band (hoist to fly, or canton to fly) on a deeper wave (amplitude 4 mm at the hoist to 13 mm at the "
            "fly, was 2-8 mm) with a 1.2 mm shadow gap to its neighbours, so each band reads as its own board; heights "
            "alternate 3.2 mm walnut / 6 mm birch above the base. The canton is now a walnut layer with the 50 stars "
            "cut through over a birch backer (light stars on dark walnut, as in the concept) instead of a 34 sq in "
            "reverse field engrave. Maple -> birch (stripes, canton backer, name plate). The base is walnut 3.2 mm "
            "(was 6.4; the frame, flag and plate laminated across it stiffen it) and its locator lines are short "
            "corner and stripe-end ticks. "
            "Vendor split: everything goes to Ponoko in one order: walnut 3.2/6.4 (base, frame, walnut bands, "
            "canton, coin bezel, plate backer, pads; Pololu has no walnut) and birch ply 3/6 (raised bands, canton "
            "backer, name plate; Ponoko stocks birch, so no second vendor). No acrylic, no UV print. Every walnut "
            "part is inside Ponoko's 295 x 508 mm walnut limit (largest: the 187 x 380 mm base sections, the 472 mm "
            "bottom stripes). Nothing is painted, stained, oiled or solvent-glued. "
            "PRICE: kept at $179 (a guess at retail for a 22 x 15 in layered walnut/birch service plaque). costing.py "
            "rates (unverified $0.15-0.25/in cut + $1/sq in engraving, Ponoko assumed equal): fabrication about "
            "$297 -> about $238, + $8 hardware/box + card fee = about $251 per unit, -40% margin (old build "
            "-74%). 50% at these rates would need about $520, which a 22 in plaque would not sell at; most of the "
            "cost is cut length on a 560 mm piece cut in 3 sections. Get a real Ponoko quote (machine-time "
            "pricing) before listing; the next cut would be a 16 x 11 in one-piece version (no base sections). "
            f"Sheet estimate (shelf packing): {sheet_txt}. DESIGN: generic waving flag only, "
            "no branch emblem, seal or rank insignia. All engraving is on the top face (plate, bezel ring, hidden "
            "base ticks). SECTIONS: the board is 560 mm wide (more than 508 mm), so the base is cut in 3 sections "
            "(seams at x = 187 and 373 mm) with two hidden dovetail keys per seam; the frame rails (seam at the "
            "centre), all 13 flag stripes and the plate backer are glued across the base seams (lapped "
            "lamination). The base seams show only as fine hairlines in the narrow walnut margins between the "
            "flag/plate and the frame. Font: Georgia via geom FONTS['serif'] (the concept's plate serif is "
            "similar). DIFFERENCES FROM THE CONCEPT: the concept's frame looks like a box-jointed tray; here it is "
            "a flat raised border (no visible finger joints). The coin is centred under the flag instead of "
            "slightly right of centre. NEEDS A TEST CUT: the stripe-end ticks vs the 1.2 mm gaps, the star holes "
            "in the 3.2 mm walnut, the dovetail keys and the coin pocket with a real 1.75 in coin. 3D: after "
            "blender_build.py, run service_plaque_blender.py (flat-shades the coin prop, re-renders, re-exports the GLB)." + fulfil),
    )
