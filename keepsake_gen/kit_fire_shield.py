"""Advanced flat-pack kit: firefighter honor shield wall plaque ("CAPT. D. ROMERO — 25 YEARS OF SERVICE").

Concept: 09_Ideabook/concepts/round5/40-fire-shield.png (round5/PROMPT.md concept 40).

Front view coordinates (mm): x across the plaque (0 = left edge), z up (0 = bottom edge). Every
part is a flat layer glued (and partly screwed) onto the one behind it; the plaque hangs on the
wall facing -Y, its back at y = 0.

  plaque      walnut 3 back plate with a keyhole hanger / walnut 6 base plate with the screw-head
              pocket behind the keyhole / walnut 6 face plate, inset 7 mm (stepped edge).
  axes        two crossed pick-head axes behind the shield. Each axe: a walnut 3 backer (shows as a
              3 mm dark outline) carrying a birch 3 handle with a cut-through stripe (the walnut
              backer shows through), a white acrylic head UV-printed red with a silver-grey edge, all
              in one plane. The axes stop at the shield edge, so each axe is an upper piece (head +
              handle) and a lower piece (handle butt). The left axe uses the right axe's parts
              turned over (all axe parts are symmetric through the thickness), so one set of files
              is cut twice.
  shield      generic helmet-front shield (no real department insignia): walnut 6 base,
              gold mirror acrylic plate (shows as a thin gold border), red acrylic shield, and
              on top a gold mirror rocker (engraved rocker text, on an arc) and a gold mirror number
              panel with raised gold numerals on a walnut shadow layer.
  plate       two-tone brushed gold / black engraving plastic name plate on a walnut 3 backer.
  hardware    7 brass round-head wood screws (shield 3, axe heads 2, plate 2) clamp the layers.

Personalisation: ROCKER_TEXT, NUMBER and PLATE_TEXT below (or call build(...) with your own).
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import model
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "fire-shield"

# ------------------------------------------------------------------ personalisation
ROCKER_TEXT = "CAPTAIN"                                 # "" = plain gold rocker (as in the concept)
NUMBER = "27"
PLATE_TEXT = "CAPT. D. ROMERO — 25 YEARS OF SERVICE"
FONT = "serif_book_bold"                                # Palatino Linotype Bold (rocker, plate)
NUM_FONT = "sans_bold"                                  # bold block numerals (concept: collegiate block)

# ------------------------------------------------------------------ extra materials
# Same red acrylic definition as the poker-tower kit, at 3 mm. It renders with the existing
# "burgundy_photo" key (deep red, matte); the real cast sheet is glossy translucent red.
# AUDIT FIX 2026-10-29: red / silver / gold-line colour is UV-printed on white acrylic (Pololu) instead of
# red cast + silver mirror + two-tone plastic; gold mirror (Ponoko, the only colour acrylic) stays for the
# rocker, number panel, numerals and the reverse-engraved name plate. Maple -> birch.
import os  # noqa: E402

import fixkit_post  # noqa: E402

UVW = "acrylic_white_3_uv"
model.MATERIALS.setdefault(UVW, dict(
    t=3.0, label='Cast acrylic, white 3 mm, UV colour printed (Pololu)', render="cream", laser=True))
INK_RED, INK_SILVER, INK_GOLD = (178, 18, 24), (196, 199, 204), (205, 160, 62)
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", "fire-shield")

tW3, tW6, tM3 = T("walnut_3"), T("walnut_6"), T("birch_3")
tR3, tF3, tG3, tP = T(UVW), T(UVW), T("acrylic_gold_3"), T("acrylic_gold_3")

# ------------------------------------------------------------------ key dimensions
W, H = 300.0, 300.0          # plaque (back + base plates)
CORNER_R = 24.0              # concave corner notches
FACE_INSET = 7.0             # face plate is inset this much -> stepped edge
CX = W / 2

SH_Y0 = 80.0                 # shield bottom (red layer)
SH_BORDER = 6.0              # walnut base border around the red shield
SH_GOLD = 2.2                # gold line between walnut and red

PLATE_W, PLATE_H, PLATE_Y = 236.0, 26.0, 18.0
PLATE_BACK = 4.0             # walnut backer border around the plate
PLATE_SCREW_DX = PLATE_W / 2 - 9.0

AXE_ANGLE = 47.0             # handle angle from horizontal
AXE_C = (CX, 166.0)          # crossing point of the handle centre lines
AXE_LC = 146.0               # butt -> crossing point along the handle
AXE_LH = 282.0               # butt -> top of the head eye
AXE_BACK = 3.0               # walnut backer border around each axe
HANDLE_W = 15.0
HEAD_S = 0.80               # head scale (procedural fallback only)
STRIPE_W = 6.0

SCREW_HOLE_R = 2.2           # #8 wood screw clearance (4.4 mm)
PILOT_R = 1.25               # 2.5 mm pilot hole in the face plate (hidden under the parts)
SCREW_HEAD_R, SCREW_HEAD_H = 4.0, 2.8

STRICT = True
LAYOUT_ISSUES = []
KEY_Z = 268.0                # keyhole circle centre (back plate)

# y stack (toward the viewer = -y)
Y_BACK = 0.0
Y_BASE = Y_BACK - tW3
Y_FACE = Y_BASE - tW6
Y_FRONT = Y_FACE - tW6                      # front surface of the face plate
Y_SHB = Y_FRONT                             # shield walnut base
Y_SHG = Y_SHB - tW6                         # (gold line is now printed on the red shield)
Y_SHR = Y_SHG                               # UV-printed red shield with gold border
Y_PANB = Y_SHR - tR3                        # rocker / number backers (walnut 3)
Y_PAN = Y_PANB - tW3                        # rocker / number panel (gold)
Y_NUMB = Y_PAN - tG3                        # numeral shadow (walnut 3)
Y_NUM = Y_NUMB - tW3                        # gold numerals
Y_TOPMOST = Y_NUM - tG3


# ------------------------------------------------------------------ helpers
def smooth(g, r=1.0):
    """Round convex and concave corners by r (keeps the size)."""
    return g.buffer(r, quad_segs=6).buffer(-2 * r, quad_segs=6).buffer(r, quad_segs=6)


def locator(fp, inset=2.0, w=0.5):
    """Hidden placement line: a thin engraved ring just inside a part's footprint."""
    return fp.buffer(-inset).difference(fp.buffer(-inset - w))


def pick(geoms, pt):
    """The polygon of a (multi)polygon that contains point pt (or the nearest one)."""
    from shapely.geometry import Point
    ps = G.polys(geoms)
    return min(ps, key=lambda p: p.distance(Point(pt)))


def plaque_outline():
    g = G.rect(W, H).difference(unary_union([G.circle(x, y, CORNER_R, 32) for x in (0, W) for y in (0, H)]))
    return smooth(g, 1.5)


SH_HEIGHT = 186.0


def shield_outline():
    """Generic helmet-front shield, bottom centre at (CX, SH_Y0). Red layer outline.
    Traced Codex art (art/fire-shield/shield.png): pointed peak, shoulder notches, bulging sides."""
    if os.path.exists(os.path.join(ART, "shield.json")):
        from trace_art import art
        g = art("fire-shield/shield", height=SH_HEIGHT, cx=CX, cy=0)
        g = affinity.translate(g, 0, SH_Y0 - g.bounds[1])
        return smooth(G.largest(g) if hasattr(G, "largest") else max(G.polys(g), key=lambda q: q.area), 1.2)
    half = [(0, 176), (33, 153), (39, 157), (53, 142), (59, 146), (73, 126), (77, 102), (76, 74),
            (70, 48), (58, 26), (40, 11), (20, 3.5), (0, 0)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    g = Polygon([(CX + x, SH_Y0 + y) for x, y in pts]).buffer(0)
    return smooth(g, 1.2)


def chamfer_rect(w, h, c, x, y):
    return Polygon([(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c), (x + w - c, y + h),
                    (x + c, y + h), (x, y + h - c), (x, y + c)])


NUM_PANEL = smooth(chamfer_rect(96.0, 90.0, 12.0, CX - 48.0, SH_Y0 + 26.0), 0.8)
ROCK_CY, ROCK_RI, ROCK_RO, ROCK_HALF = SH_Y0 + 127.0 - 150.0, 150.0, 168.0, 50.0


def rocker_outline():
    c = (CX, ROCK_CY)
    band = G.circle(*c, ROCK_RO, 256).difference(G.circle(*c, ROCK_RI, 256))
    # radial end cuts at +-ROCK_HALF (measured on the inner arc)
    a = math.asin(ROCK_HALF / ROCK_RI)
    far = 400.0
    wedge = Polygon([c, (c[0] + far * math.sin(-a), c[1] + far * math.cos(-a)),
                     (c[0] + far * math.sin(a), c[1] + far * math.cos(a))])
    return smooth(band.intersection(wedge), 1.5)


def arc_text(s, font, cap, cx, cy, r, tracking=0.0):
    """Text set along a circle (centre cx, cy), baseline middle at radius r, reading left to right
    across the top of the arc."""
    if not s:
        return Polygon()
    sc = cap / G._cap_height(font)
    advs = [G._glyph_geom(font, ch)[1] * sc + tracking for ch in s]
    total = sum(advs) - tracking
    out, pos = [], -total / 2
    for ch, adv in zip(s, advs):
        mid = pos + (adv - tracking) / 2
        pos += adv
        g = G.text(ch, font, cap, 0, 0, "center")
        if g.is_empty:
            continue
        th = math.pi / 2 - mid / r
        g = affinity.rotate(g, math.degrees(th) - 90, origin=(0, 0))
        out.append(affinity.translate(g, cx + r * math.cos(th), cy + r * math.sin(th)))
    return unary_union(out)


# ------------------------------------------------------------------ axe (right-hand axe, local frame)
def axe_local():
    """Handle along +y (butt at y=0), blade toward +x. Returns dict of shapes.
    Traced Codex art (art/fire-shield/axe.png) when present: big flared blade + pick, full handle."""
    if os.path.exists(os.path.join(ART, "axe.json")):
        return axe_local_art()
    return axe_local_proc()


AXE_TOTAL = 290.0            # traced axe, butt to blade tip along the handle


def axe_local_art():
    from shapely.geometry import box as _box
    from trace_art import art
    g = art("fire-shield/axe", width=AXE_TOTAL, cx=0, cy=0)
    g = affinity.rotate(g, 90, origin=(0, 0))                 # head up, blade toward +x
    x0, y0, x1, y1 = g.bounds
    g = affinity.translate(g, 0, -y0)
    hy = AXE_TOTAL * 0.83                                     # bottom of the blade
    hx = 0.0
    hs = g.intersection(_box(-200, AXE_TOTAL * 0.4, 200, AXE_TOTAL * 0.6))   # handle mid section
    hx = (hs.bounds[0] + hs.bounds[2]) / 2
    g = affinity.translate(g, -hx, 0)
    head = max(G.polys(g.intersection(_box(-200, hy, 200, 999))), key=lambda q: q.area)
    head = smooth(head, 1.0)
    handle = unary_union([G.rrect(HANDLE_W, hy + 6.0 - 4.0, HANDLE_W / 2, -HANDLE_W / 2, 4.0),
                          G.ellipse(0, 9.0, 10.5, 9.0),
                          g.intersection(_box(-200, 0, 200, hy)).buffer(1.0)])
    handle = smooth(handle, 2.0)
    edge = head.difference(affinity.translate(head, -12.0, 0)).intersection(_box(HANDLE_W / 2 + 6, -1, 200, 999))
    edge = unary_union([q for q in G.polys(edge.buffer(-0.6).buffer(0.6)) if q.area > 20])
    red = head.difference(edge)
    stripe = G.rrect(STRIPE_W, hy - 60.0, STRIPE_W / 2, -STRIPE_W / 2, 20.0)
    rivet = (0.0, hy + (head.bounds[3] - hy) * 0.45)
    return dict(handle=handle.difference(head.buffer(0.1)), head=head, red=red, edge=edge,
                stripe=stripe, rivet=rivet, all=unary_union([handle, head]))


def axe_local_proc():
    L = AXE_LH
    handle = unary_union([G.rrect(HANDLE_W, L - 6.0, HANDLE_W / 2, -HANDLE_W / 2, 4.0),
                          G.ellipse(0, 9.0, 10.5, 9.0)])
    handle = smooth(handle, 2.0)
    eye = G.rrect(24.0, 38.0, 3.0, -12.0, L - 36.0)
    ec = (-22.0, L - 24.0)        # centre of the cutting-edge arc
    R = 82.0
    a_top, a_bot = math.radians(27.0), math.radians(-29.0)
    arc = [(ec[0] + R * math.cos(a_top + (a_bot - a_top) * i / 40),
            ec[1] + R * math.sin(a_top + (a_bot - a_top) * i / 40)) for i in range(41)]
    blade = Polygon([(8.0, L - 2.0), (30.0, L + 4.0)] + arc + [(38.0, L - 50.0), (24.0, L - 40.0),
                                                               (8.0, L - 33.0)]).buffer(0)
    pick_ = Polygon([(-8.0, L - 2.0), (-28.0, L - 3.5), (-44.0, L - 8.0), (-54.0, L - 15.0),
                     (-40.0, L - 15.5), (-26.0, L - 19.0), (-8.0, L - 24.0)]).buffer(0)
    head = smooth(unary_union([eye, blade, pick_]), 1.2)
    edge = head.intersection(G.circle(*ec, R + 5, 256).difference(G.circle(*ec, R - 13.0, 256)))
    org = (0.0, L - 18.0)
    head = affinity.scale(head, HEAD_S, HEAD_S, origin=org)
    edge = affinity.scale(edge, HEAD_S, HEAD_S, origin=org)
    red = head.difference(edge)
    stripe = G.rrect(STRIPE_W, L - 70.0, STRIPE_W / 2, -STRIPE_W / 2, 20.0)
    rivet = (0.0, L - 18.0)
    return dict(handle=handle.difference(head.buffer(0.1)), head=head, red=red, edge=edge,
                stripe=stripe, rivet=rivet, all=unary_union([handle, head]))


def to_plaque(g):
    """Right-hand axe: local frame -> front-view plaque coordinates."""
    g = affinity.translate(g, 0, -AXE_LC)
    g = affinity.rotate(g, AXE_ANGLE - 90.0, origin=(0, 0))
    return affinity.translate(g, *AXE_C)


def to_plaque_pt(p):
    from shapely.geometry import Point
    q = to_plaque(Point(p))
    return (q.x, q.y)


# ------------------------------------------------------------------ poses
def up(y_back, flip=False, t=0.0):
    """Upright pose for a part whose shape is in front-view plaque coordinates.
    flip=True turns the part over (mirror about the plaque centre line)."""
    if flip:
        return Pose((W / 2, y_back - t, 0.0), (90, 0, 180))
    return Pose((-W / 2, y_back, 0.0), (90, 0, 0))


def mirror_pt(p):
    return (W - p[0], p[1])


# ------------------------------------------------------------------ build
def build(rocker_text=ROCKER_TEXT, number=NUMBER, plate_text=PLATE_TEXT):
    parts, comps = [], []
    fixkit_post.reset(SLUG)
    outline = plaque_outline()
    face = smooth(outline.buffer(-FACE_INSET, join_style="round"), 1.0)

    # ---- shield geometry
    S = shield_outline()
    SB = S.buffer(SH_BORDER, quad_segs=12)
    SG = S.buffer(SH_GOLD, quad_segs=12)
    rocker = rocker_outline()
    rocker_b = rocker.buffer(1.6, quad_segs=8)
    panel = NUM_PANEL
    panel_b = panel.buffer(1.6, quad_segs=8)
    pc = panel.centroid
    digits = G.text(number, NUM_FONT, 64.0, 0, 0, "center", 2.0, max_w=84.0)
    digits = G.fit_block_center(digits, pc.x, pc.y)
    shadow = digits.buffer(1.8, quad_segs=8)
    shield_screws = [(CX, SH_Y0 + 161.0), (CX - 64.0, SH_Y0 + 96.0), (CX + 64.0, SH_Y0 + 96.0)]

    # ---- axes (right-hand axe in plaque coords; the left axe is the same parts flipped)
    ax = axe_local()
    keep = face.buffer(-3.0).difference(SB.buffer(0.6))       # axes stop 0.6 mm short of the shield
    back_all = to_plaque(ax["all"].buffer(AXE_BACK, quad_segs=8)).intersection(keep)
    rivet = to_plaque_pt(ax["rivet"])
    head_pt = rivet
    butt_pt = to_plaque_pt((0.0, 9.0))
    backer_up = pick(back_all, head_pt)
    backer_lo = pick(back_all, butt_pt)
    handle_all = to_plaque(ax["handle"]).intersection(keep)
    stripe = to_plaque(ax["stripe"])

    def striped(piece):
        """Closed stripe slot inside a handle section (>= 4 mm of maple at each end)."""
        sl = stripe.intersection(piece.buffer(-4.0, quad_segs=8))
        if sl.is_empty or sl.area < STRIPE_W * 12.0:
            return piece
        return piece.difference(sl)
    handle_up = striped(pick(handle_all, to_plaque_pt((0.0, ax["rivet"][1] - 40.0))))
    handle_lo = striped(pick(handle_all, butt_pt))
    head_red = to_plaque(ax["red"])
    edge = to_plaque(ax["edge"])

    # ---- plate
    plate = G.rrect(PLATE_W, PLATE_H, 2.0, CX - PLATE_W / 2, PLATE_Y)
    plate_b = G.rrect(PLATE_W + 2 * PLATE_BACK, PLATE_H + 2 * PLATE_BACK, 3.5,
                      CX - PLATE_W / 2 - PLATE_BACK, PLATE_Y - PLATE_BACK)
    plate_screws = [(CX - PLATE_SCREW_DX, PLATE_Y + PLATE_H / 2), (CX + PLATE_SCREW_DX, PLATE_Y + PLATE_H / 2)]
    txt_w = 2 * PLATE_SCREW_DX - 2 * SCREW_HEAD_R - 10.0
    plate_txt = G.text(plate_text, FONT, 6.6, 0, 0, "center", 0.3, max_w=txt_w)
    plate_txt = G.fit_block_center(plate_txt, CX, PLATE_Y + PLATE_H / 2)
    plate_eng = unary_union([plate_txt, G.border_line(PLATE_W, PLATE_H, 2.6, 0.5, CX - PLATE_W / 2, PLATE_Y, 1.0)])

    # ---- sanity checks (layout)
    bad = []
    for nm, g in [("shield base", SB), ("plate backer", plate_b), ("axe upper", backer_up),
                  ("axe lower", backer_lo), ("head", head_red.union(edge))]:
        if not g.within(face):
            bad.append(f"{nm} runs off the face plate")
    axe_fp = unary_union([backer_up, backer_lo])
    axe_fp_l = affinity.scale(axe_fp, -1, 1, origin=(CX, 0))
    if axe_fp.distance(plate_b) < 1.0:
        bad.append("axe butt hits the name plate")
    if axe_fp.intersection(axe_fp_l).area > 1e-6:
        bad.append("the two axes overlap outside the shield")
    if not head_red.union(edge).within(backer_up.buffer(0.01)):
        bad.append("axe head is cut by the shield or the face edge")
    if bad and STRICT:
        raise ValueError("; ".join(bad))
    LAYOUT_ISSUES[:] = bad

    holes = lambda pts, r: unary_union([G.circle(x, y, r, 32) for x, y in pts])
    axe_screws = [rivet, mirror_pt(rivet)]
    all_screws = shield_screws + axe_screws + plate_screws

    # ---- plaque
    keyhole = unary_union([G.circle(CX, KEY_Z, 5.0, 32), G.rrect(5.2, 18.6, 2.6, CX - 2.6, KEY_Z)])
    pocket = G.rrect(13.0, 28.0, 6.5, CX - 6.5, KEY_Z - 7.0)
    face_shape = face.difference(holes(all_screws, PILOT_R))
    guides = unary_union([locator(SB), locator(plate_b), locator(backer_up), locator(backer_lo),
                          locator(affinity.scale(backer_up, -1, 1, origin=(CX, 0))),
                          locator(affinity.scale(backer_lo, -1, 1, origin=(CX, 0)))])
    guides = guides.intersection(face_shape.buffer(-0.3))
    parts += [
        Part("plaque_back_keyhole", "walnut_3", outline.difference(keyhole), poses=[up(Y_BACK)],
             note="Back plate with the keyhole hanger (round end DOWN). Glue to the base plate."),
        Part("plaque_base", "walnut_6", outline.difference(pocket), poses=[up(Y_BASE)],
             note="Base plate; the slot at the top is the screw-head pocket behind the keyhole."),
        Part("plaque_face", "walnut_6", face_shape, engrave=guides, poses=[up(Y_FACE)],
             note="Face plate, 7 mm smaller all round (stepped edge). Light engraved lines show where "
                  "the shield, axes and plate go; all of them end up hidden under those parts. "
                  "7 small pilot holes for the brass screws."),
    ]

    # ---- axes (cut 2 of each; the second set is turned over for the left-hand axe)
    def axe_part(name, mat, g, y_back, note, extra_holes=None):
        if extra_holes is not None:
            g = g.difference(extra_holes)
        t = T(mat)
        return Part(name, mat, g, poses=[up(y_back), up(y_back, flip=True, t=t)], note=note)

    rivet_hole = holes([rivet], SCREW_HOLE_R)
    y_ax = Y_FRONT - tW3
    parts += [
        axe_part("axe_backer_upper", "walnut_3", backer_up, Y_FRONT,
                 "Axe outline, head end (dark 3 mm border). Cut 2; turn one over for the left axe.", rivet_hole),
        axe_part("axe_backer_lower", "walnut_3", backer_lo, Y_FRONT,
                 "Axe outline, handle butt. Cut 2; turn one over for the left axe."),
        axe_part("axe_handle_upper", "birch_3", handle_up, y_ax,
                 "Birch handle, upper section; the slot shows the walnut backer as a dark stripe. Cut 2."),
        axe_part("axe_handle_lower", "birch_3", handle_lo, y_ax,
                 "Birch handle, butt section with knob. Cut 2."),
    ]
    # axe heads: one white acrylic piece each, UV-printed red with a silver-grey cutting edge. The print is
    # on one face, so the left head is its own (mirrored) part instead of the right one turned over.
    head = head_red.union(edge).difference(rivet_hole)
    mir = lambda g: affinity.scale(g, -1, 1, origin=(CX, 0))
    for side, hg, eg in (("right", head, edge), ("left", mir(head), mir(edge))):
        nm = f"axe_head_{side}"
        fixkit_post.uv_print(SLUG, nm, hg, [(hg, INK_RED), (eg, INK_SILVER)])
        parts.append(Part(nm, UVW, hg, photo=hg.buffer(-0.01), poses=[up(y_ax)],
                          note=f"White acrylic axe head ({side} axe), UV-printed red with a silver-grey cutting "
                               f"edge (uv_print/{nm}_600dpi.png), printed on the top face."))

    # ---- shield
    sh_holes = holes(shield_screws, SCREW_HOLE_R)
    fixkit_post.uv_print(SLUG, "shield_red", SG.difference(sh_holes), [(SG, INK_GOLD), (S, INK_RED)])
    red_guides = unary_union([locator(rocker_b, 1.6), locator(panel_b, 1.6)]).intersection(S.difference(sh_holes))
    parts += [
        Part("shield_base", "walnut_6", SB.difference(sh_holes), poses=[up(Y_SHB)],
             note="Walnut shield base (6 mm border round the red shield)."),
        Part("shield_red", UVW, SG.difference(sh_holes), engrave=red_guides, photo=SG.buffer(-0.01),
             poses=[up(Y_SHR)],
             note="White acrylic shield, UV-printed red with a 2 mm gold-ink border (uv_print/shield_red_600dpi"
                  ".png). Two light locator lines (hidden under the rocker and number panel backers) are "
                  "engraved on the top face after printing."),
        Part("rocker_backer", "walnut_3", rocker_b, poses=[up(Y_PANB)],
             note="Walnut outline under the gold rocker."),
        Part("rocker", "acrylic_gold_3", rocker,
             engrave=arc_text(rocker_text, FONT, 9.0, CX, ROCK_CY, (ROCK_RI + ROCK_RO) / 2 - 4.5, 1.6)
             if rocker_text else None,
             poses=[up(Y_PAN)], note="Gold mirror rocker; rocker text engraved (frosted) on the top face."),
        Part("number_backer", "walnut_3", panel_b, poses=[up(Y_PANB)],
             note="Walnut outline under the gold number panel."),
        Part("number_panel", "acrylic_gold_3", panel, engrave=locator(shadow, 1.5, 0.4).intersection(panel),
             poses=[up(Y_PAN)],
             note="Gold mirror number panel; a hidden locator line shows where the numerals go."),
        Part("numeral_shadow", "walnut_3", shadow, poses=[up(Y_NUMB)],
             note=f"Walnut shadow layer under the numerals ({len(G.polys(shadow))} piece(s))."),
        Part("numerals", "acrylic_gold_3", digits, poses=[up(Y_NUM)],
             note=f"Gold mirror numerals '{number}' ({len(G.polys(digits))} pieces); glue centred on the "
                  "walnut shadow layer."),
    ]

    # ---- plate
    parts += [
        Part("plate_backer", "walnut_3", plate_b.difference(holes(plate_screws, SCREW_HOLE_R)),
             poses=[up(Y_FRONT)], note="Walnut frame under the name plate."),
        Part("name_plate", "acrylic_gold_3", plate.difference(holes(plate_screws, SCREW_HOLE_R)),
             engrave=plate_eng, engrave_render="eng_dark", poses=[up(Y_FRONT - tW3)],
             note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK "
                  "face (mirror the engraving layer) so the letters show the dark walnut backer: dark text "
                  "on gold."),
    ]

    # ---- 3D hardware
    def screw_poses(pts, y_surf):
        return [Pose((x - W / 2, y_surf, z), (90, 0, 0)) for x, z in pts]
    comps += [
        Component("brass_screw_shield", "cyl", (SCREW_HEAD_R, SCREW_HEAD_H), "brass",
                  screw_poses(shield_screws, Y_SHR - tR3)),
        Component("brass_screw_axe", "cyl", (SCREW_HEAD_R, SCREW_HEAD_H), "brass",
                  screw_poses(axe_screws, y_ax - tR3)),
        Component("brass_screw_plate", "cyl", (SCREW_HEAD_R, SCREW_HEAD_H), "brass",
                  screw_poses(plate_screws, Y_FRONT - tW3 - tP)),
    ]
    return parts, comps, dict(digits=len(G.polys(digits)), shadow=len(G.polys(shadow)))


@product
def fire_shield():
    parts, comps, n = build()
    depth = -Y_TOPMOST
    n_pieces = sum(p.qty for p in parts) + (n["digits"] - 1) + (n["shadow"] - 1)
    summary = (f"Firefighter honor shield wall plaque, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in), "
               f"about {depth:.0f} mm deep at the numerals. A stepped walnut plaque with a hidden keyhole hanger "
               f"carries two crossed laser-cut axes (walnut, birch, UV-printed red/silver acrylic heads) behind "
               f"a layered generic pointed helmet-front shield: walnut base, UV-printed red acrylic with a gold "
               f"border, a gold mirror rocker engraved \"{ROCKER_TEXT}\" and a gold number panel with raised gold "
               f"block numerals \"{NUMBER}\". A gold mirror name plate reads \"{PLATE_TEXT}\". {n_pieces} laser pieces, 7 brass screws.")
    return Product(
        SLUG, "Firefighter Honor Shield Plaque", 149, "plaque", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=[
            '3 x #8 x 3/4 in brass slotted round-head wood screws (shield)',
            '4 x #8 x 1/2 in brass slotted round-head wood screws (axe heads, name plate)',
            '1 x #8 x 1-1/4 in pan-head wood screw + 1 drywall anchor (keyhole hanger; heads 3 mm proud of the wall)',
            'Wood glue (Titebond II), 30 ml - wood-to-wood layers',
            'Clear 5-minute epoxy (2 x 4 ml syringe) or clear gel CA - acrylic layers',
            '4 x clear self-adhesive bumper pads 8 mm (back corners, keep the plaque square to the wall)',
        ],
        assembly=[
            "Peel the masking film from every acrylic part (the printed heads and shield have film on the "
            "back only; gold mirror parts on both sides). Lay all parts out on the parts sheet.",
            "Plaque: glue the walnut back plate (keyhole) to the base plate, edges flush, so the keyhole's round "
            "end sits at the bottom of the base plate's slot. Glue the face plate on the front, centred (7 mm "
            "step all round, engraved guide lines facing you). Weight it flat for 30 minutes.",
            "Axes, backers: glue the two upper and two lower walnut axe outlines inside the guide lines on the "
            "face plate. The right axe's parts go engraved/marked side up; the left axe uses the same parts "
            "turned over (head at top left).",
            "Axes, fill-in: on each backer glue the birch handle sections (stripe slot along the middle), "
            "then the printed red head (right head on the right axe, left head on the left). Use wood glue "
            "for birch, a thin layer of epoxy for acrylic. Do not screw yet.",
            "Shield: glue the walnut shield base inside its guide line (the axes stop just short of it). "
            "Glue the printed red shield on it (an even walnut edge shows round the gold border), lining up "
            "the 3 screw holes.",
            "On the red shield, glue the walnut rocker backer and number backer inside their engraved guide "
            "lines, then the gold rocker and the gold number panel on them.",
            "Numerals: glue the walnut shadow layer inside the guide line on the number panel, then the gold "
            "numerals centred on it (an even 1.8 mm walnut edge shows all round).",
            "Name plate: glue the walnut plate backer inside its guide line, then the gold name plate on it.",
            "Screws: drive the 3 long brass screws through the shield and the 4 short ones through the axe heads "
            "and the name plate into the pilot holes. Snug, not tight (acrylic cracks if over-tightened). "
            "Turn all the slots the same way.",
            "Hang: drive the pan-head screw (with an anchor in drywall) leaving its head 3 mm out from the wall. "
            "Stick the 4 bumper pads on the back corners, hook the keyhole over the screw and slide the plaque down.",
        ],
        sample_text=f"{ROCKER_TEXT} / {NUMBER} / {PLATE_TEXT}",
        personalization="Rocker text (one word, up to ~10 letters, e.g. CAPTAIN, ENGINE, LIEUTENANT, RESCUE), "
                        "station / engine number (1-3 digits) and a one-line plate (rank, name, years of service; "
                        "up to ~40 characters). Change ROCKER_TEXT, NUMBER and PLATE_TEXT in kit_fire_shield.py "
                        "(or call build()) and re-run `python run_kits.py fire-shield`.",
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #38): the shield is redrawn as a pointed helmet-front (traced Codex "
            "line art, art/fire-shield/shield.png: sharp peak, shoulder notches, bulging sides) instead of the "
            "rounded egg; the axes are traced art too (art/fire-shield/axe.png), with bigger flared heads and "
            "longer handles; the numerals are bold block sans (Arial Bold) instead of Palatino serif. "
            "Colour: the red cast acrylic, silver mirror, gold line plate and gold/black plastic plate (4 "
            "non-Pololu materials) are replaced by white acrylic UV-printed red / silver-grey / gold ink (one "
            "fixed layout: 2 axe heads + shield, $50 setup once; they never change per order) and gold mirror "
            "acrylic for the rocker, number panel, numerals and the reverse-engraved name plate. The left axe "
            "head is its own mirrored part because the print is on one face. Maple -> birch. "
            "Vendor split: Pololu UV-prints and cuts the 3 white acrylic parts (white acrylic and UV print are "
            "Pololu stock). Ponoko cuts the walnut plaque layers, axe backers and shield base (Pololu has no "
            "walnut), the birch handles (kept on the same order) and the gold mirror parts (the one Ponoko "
            "acrylic colour; the per-order parts: rocker, numerals, plate). No paint, stain or solvent work by "
            "anyone. Price $149 is a retail guess. DESIGN: generic shield, no Maltese cross or real insignia; "
            "rocker text is a parameter (ROCKER_TEXT = \"\" for the concept's plain rocker). The axes stop at the "
            "shield edge (upper + lower piece per axe). NEEDS A TEST CUT: butt joint printed head / birch "
            "handle, screw torque on 3 mm acrylic.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| UV-print + cut the white acrylic shield and 2 axe heads (fixed layout) | Pololu |\n"
            "| Cut + engrave walnut 6, walnut 3, birch 3 and gold mirror acrylic 3, leave masking on, bag per kit "
            "with a printed parts sheet | Ponoko |\n"
            "| Hardware bag: 7 brass round-head screws (2 lengths), 1 pan-head screw + anchor, glue, epoxy, bumper "
            "pads (all standard catalog items) | Hardware supplier (e.g. McMaster-Carr / Bolt Depot), drop-shipped "
            "to the fabricator as pre-packed bags, or stocked by the fabricator |\n"
            "| Personalisation: edit ROCKER_TEXT / NUMBER / PLATE_TEXT, re-run `python run_kits.py fire-shield`, "
            "send the rocker, numerals, numeral_shadow, number_panel and name_plate SVGs | Andrew (about 3 minutes "
            "per order) |\n"
            "| All gluing, screwing and hanging | Customer |\n\n"
            "Still needs Andrew's hands: (1) the per-order text and number edit - remove it with a web order form "
            "that writes the three parameters and runs the generator automatically; (2) matching the hardware bag to "
            "the fabricator's parts - remove it by having the supplier ship pre-packed bags to the fabricator in "
            "bulk. No staining, sanding, painting or gluing is done by us; every part comes off the laser finished."),
    )


# ================================================================== LITE variant
# fire-shield-lite: the same crossed axes, red helmet-front shield, gold rocker and raised gold numerals,
# laid straight onto a BOUGHT 12 x 12 in solid walnut plaque that the trophy shop engraves with the name
# line (replaces the 3 laser-cut walnut plaque layers, the plate and its backer). Each axe is a birch
# handle + red head + silver edge (no walnut backer or stripe slot); the shield is gold border + red +
# rocker + numerals (no walnut base, backers, number panel or shadow layer). Glued, no screws.
model.MATERIALS.setdefault("walnut_plaque_blank", dict(
    t=19.0, label='Solid walnut plaque 12 x 12 x 3/4 in, routed edge, keyhole hanger slot (bought blank, '
                  'engraved only; trophy-shop stock)', render="walnut", laser=False))

LP = 305.0                           # bought plaque, 12 x 12 in, centred on the full kit's 300 mm layout
LP_T = 19.0
LITE_GOLD = 3.0                      # gold mirror border round the red shield
LITE_HW_COST = 3.0                   # ESTIMATE: epoxy, wood glue, 4 bumper pads, 1 hanger screw + anchor


def _lite_build(rocker_text=ROCKER_TEXT, number=NUMBER, plate_text=PLATE_TEXT):
    off = (LP - W) / 2
    blank = G.rrect(LP, LP, 6.0, -off, -off)
    S = shield_outline()
    SG = S.buffer(LITE_GOLD, quad_segs=12)
    rocker = rocker_outline()
    pc = NUM_PANEL.centroid
    digits = G.fit_block_center(G.text(number, NUM_FONT, 64.0, 0, 0, "center", 2.0, max_w=84.0), pc.x, pc.y)
    ax = axe_local()
    keep = blank.buffer(-10.0).difference(SG.buffer(0.6))
    handle_all = to_plaque(ax["handle"]).intersection(keep)
    handle_up = pick(handle_all, to_plaque_pt((0.0, ax["rivet"][1] - 40.0)))
    handle_lo = pick(handle_all, to_plaque_pt((0.0, 9.0)))
    head = to_plaque(ax["head"])
    if not head.within(keep.buffer(0.01)):
        raise ValueError("lite: axe head runs into the shield or off the plaque")
    left = lambda g: affinity.scale(g, -1, 1, origin=(CX, 0))
    if unary_union([handle_up, handle_lo, head]).intersection(
            left(unary_union([handle_up, handle_lo, head]))).area > 1e-6:
        raise ValueError("lite: the two axes overlap outside the shield")
    plate_txt = G.fit_block_center(G.text(plate_text, FONT, 7.5, 0, 0, "center", 0.3, max_w=230.0),
                                   CX, PLATE_Y + PLATE_H / 2)
    return dict(blank=blank, S=S, SG=SG, rocker=rocker, digits=digits, handle_up=handle_up,
                handle_lo=handle_lo, head=to_plaque(ax["red"]), edge=to_plaque(ax["edge"]), plate_txt=plate_txt,
                rocker_eng=arc_text(rocker_text, FONT, 9.0, CX, ROCK_CY, (ROCK_RI + ROCK_RO) / 2 - 4.5, 1.6)
                if rocker_text else None)


@product
def fire_shield_lite():
    fixkit_post.reset("fire-shield-lite")
    g = _lite_build()
    y0 = -LP_T                                   # plaque front face
    yA = y0 - tM3                                # axes are one layer (birch handle / printed head side by side)
    yR = y0                                      # UV-printed red shield with gold border, on the plaque
    yT = yR - tR3                                # rocker + numerals on the red shield
    mir = lambda q: affinity.scale(q, -1, 1, origin=(CX, 0))
    heads = []
    for side, hg, eg in (("right", g["head"].union(g["edge"]), g["edge"]),
                         ("left", mir(g["head"].union(g["edge"])), mir(g["edge"]))):
        nm = f"lite_axe_head_{side}"
        fixkit_post.uv_print("fire-shield-lite", nm, hg, [(hg, INK_RED), (eg, INK_SILVER)])
        heads.append(Part(nm, UVW, hg, photo=hg.buffer(-0.01), poses=[up(y0)],
                          note=f"White acrylic axe head ({side}), UV-printed red with a silver-grey edge."))
    fixkit_post.uv_print("fire-shield-lite", "lite_shield", g["SG"], [(g["SG"], INK_GOLD), (g["S"], INK_RED)])

    def axe(name, mat, shape, note):
        return Part(name, mat, shape, poses=[up(y0), up(y0, flip=True, t=T(mat))], note=note)

    parts = [
        Part("walnut_plaque_blank", "walnut_plaque_blank", g["blank"], engrave=g["plate_txt"], thickness=LP_T,
             cut=False, poses=[up(0.0)],
             note="BOUGHT 12 x 12 in solid walnut plaque; the trophy shop engraves the name line on its front "
                  "(outline = reference only, not cut)."),
        axe("axe_handle_upper", "birch_3", g["handle_up"], "Birch handle, head end. Cut 2; turn one over for the left axe."),
        axe("axe_handle_lower", "birch_3", g["handle_lo"], "Birch handle butt with knob. Cut 2; turn one over."),
        *heads,
        Part("lite_shield", UVW, g["SG"], photo=g["SG"].buffer(-0.01), poses=[up(yR)],
             note="White acrylic shield, UV-printed red with a 3 mm gold-ink border."),
        Part("rocker", "acrylic_gold_3", g["rocker"], engrave=g["rocker_eng"], poses=[up(yT)],
             note="Gold mirror rocker, rocker text engraved (frosted) on the top face."),
        Part("numerals", "acrylic_gold_3", g["digits"], poses=[up(yT)],
             note=f"Gold mirror numerals '{NUMBER}' ({len(G.polys(g['digits']))} pieces), glued on the red shield."),
    ]
    summary = (f"LITE firefighter honor shield wall plaque, {LP:.0f} x {LP:.0f} mm (12 x 12 in): a bought solid "
               "walnut plaque engraved with the name line, two crossed axes (birch handles, UV-printed red/silver acrylic heads) "
               "behind a UV-printed red acrylic helmet-front shield with a gold border, a gold rocker engraved "
               f"\"{ROCKER_TEXT}\" and raised gold numerals \"{NUMBER}\". Name line: \"{PLATE_TEXT}\".")
    prod = Product(
        "fire-shield-lite", "Firefighter Honor Shield Plaque LITE", 149, "plaque", summary, parts,
        camera="wall", stand="wall", priority=1,
        hardware=[
            "1 x solid walnut plaque 12 x 12 x 3/4 in with keyhole slot (trophy-shop stock), name line engraved "
            "by the trophy shop",
            "Clear 5-minute epoxy (2 x 4 ml) for the acrylic parts; wood glue 10 ml for the birch handles",
            "4 x clear bumper pads 8 mm; 1 x pan-head screw + drywall anchor for the keyhole",
        ],
        assembly=[
            "Peel the film from every acrylic part. Lay the plaque flat, name line at the bottom.",
            "Glue the gold border plate centred on the plaque (its bottom point 80 mm above the plaque's lower "
            "edge, 150 mm from each side), then the red shield centred on it (an even 3 mm gold border).",
            "Glue the rocker at the top of the red shield and the numerals centred below it.",
            "Axes: glue the right axe's upper handle, red head, silver edge and lower handle so the handle runs from the "
            "lower left to the upper right behind the shield; the left axe uses the same parts turned over.",
            "Stick the bumper pads on the back corners and hang it on the keyhole.",
        ],
        sample_text=f"{ROCKER_TEXT} / {NUMBER} / {PLATE_TEXT}",
        personalization="Rocker text, station number (1-3 digits) and the name line (engraved on the plaque by "
                        "the trophy shop).",
        process_notes=(
            "LITE variant of fire-shield for outsourced production (see 09_Ideabook/LITE_VARIANTS.md). Price "
            "$149 as the full version (the code placeholder). Changes: the walnut back, base and stepped face "
            "plates (~$70 of walnut) become one bought walnut plaque; the gold/black name plate and its walnut "
            "backer become engraving on the plaque; each axe loses its walnut backer and stripe slot "
            "(10 pieces instead of 12); the shield loses its walnut base, rocker/number backers, number panel "
            "and numeral shadow (numerals are glued straight on the red); no brass screws. Sheets: birch 3, white "
            "acrylic 3 UV-printed (Pololu), gold mirror acrylic 3 (Ponoko).\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut the axes, shield, rocker and numerals (4 sheet types), engrave the rocker, pack flat | Fabricator (e.g. Pololu) |\n"
            "| Supply the walnut plaque and engrave the name line | Trophy shop (e.g. Abbott Trophies) |\n"
            "| Glues, pads, hanger screw (pre-counted bag) | Hardware supplier |\n"
            "| Assembly (about 30 min) | Customer |\n"
            "| Per-order rocker / numerals SVGs and name line | Andrew, until a web order form does it |\n"),
    )
    prod._hw_cost = LITE_HW_COST
    return prod
