"""Advanced flat-pack kit: layered electric-guitar trophy in a slot-in walnut A-frame base.

Concept: 09_Ideabook/concepts/round1/01-guitar.png (round1/PROMPT.md concept #1).
REBUILD 2026-10-28 (audit 1, kit #1: filigree was ~12 chunky blobs, stiff body, paddle headstock).
The previous version is in _replaced/kit_guitar_trophy_pre_rebuild.py.

Traced line art (art/guitar-trophy/, Codex drawings traced with trace_art.py):
  body.png       offset double-cut body outline
  headstock.png  six-in-line headstock outline (original, not a brand shape)
  filigree.png   acanthus scroll lace + treble clef for the bass-side wing

Guitar = three full-length laminations glued by the customer:
  back   walnut 3.2  full silhouette + the 6 tuning-key paddles (integral)
  core   birch 3     full silhouette; in the bass wing it IS the filigree lace (cut through,
                     the dark walnut back shows through the holes)
  front  walnut 3.2  body + fretboard; the wing is an open window, so the light lace sits
                     3.2 mm below the walnut face (layered depth like the carved concept).
                     Fret slots and inlay pockets are cut through: the birch core shows as
                     light frets and block inlays.
Small parts on the front: birch pickguard (engraved), clear pickups, gold knobs, walnut
bridge + gold saddle comb, birch nut and headstock face, walnut key caps.

Guitar 2D coordinates: x across the guitar (0 = centre line), y up from the body bottom.
World: front faces -Y, body bottom at z = Z0.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import art

# ------------------------------------------------------------------ materials (sourcing)
# All parts are cut at Ponoko (one vendor): solid walnut 3.2 / 6.4, birch ply 3 / 6,
# clear cast acrylic 3 and gold mirror acrylic 3 (2 acrylic colours).
W3, W6, B3, B6, A3, GOLD = "walnut_3", "walnut_6", "birch_3", "birch_6", "acrylic_clear_3", "acrylic_gold_3"
tW3, tW6, tB3, tB6, tA3, tG3 = T(W3), T(W6), T(B3), T(B6), T(A3), T(GOLD)

# ------------------------------------------------------------------ key dimensions (mm)
Z0 = 36.0            # body bottom above the table (rests on the base deck)
BODY_W = 150.0       # body width (traced outline scaled to this)
NUT_Y = 316.0        # nut line
HEAD_W = 27.0        # headstock width (traced outline scaled to this)
NECK_Y0 = 150.0      # fretboard starts under the pickguard
NECK_HW0, NECK_HW1 = 11.8, 10.3    # neck half-width at the body / at the nut
FRET_END_Y = 172.0   # last fret
N_FRETS = 15
INLAY_FRETS = (3, 5, 7, 9, 12)
INLAY_W, INLAY_H = 9.0, 4.6
PICKUP_Y = (90.0, 113.0, 136.0)
TEXT_X, TEXT_Y, TEXT_CAP, TEXT_MAXW = 47.0, (61.0, 53.0, 45.0), 4.6, 35.5   # pickguard text (lower bout)
KNOBS = ((44.5, 36.0), (58.0, 40.0), (54.0, 27.5))
SWITCH = (24.0, 93.0, 30.0, 103.0)
BRIDGE_Y = 57.0
STRING_X_BRIDGE = [-12.5 + 5.0 * i for i in range(6)]
STRING_X_NUT = [-8.5 + 3.4 * i for i in range(6)]

GUITAR_T = tW3 + tB3 + tW3          # 9.4 mm laminate
Y_BACK = GUITAR_T / 2               # back face of the back layer
Y_CORE = Y_BACK - tW3               # back face of the core
Y_FRONTL = Y_CORE - tB3             # back face of the front layer
Y_FRONT = -GUITAR_T / 2             # front face of the front layer


# ------------------------------------------------------------------ helpers
def chaikin(pts, n=4, closed=True):
    for _ in range(n):
        new = []
        m = len(pts) if closed else len(pts) - 1
        for i in range(m):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = new
    return pts


def fillet(g, r):
    """Round convex and concave corners with radius r."""
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def close_concave(g, r):
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def neck_hw(y):
    return NECK_HW0 + (NECK_HW1 - NECK_HW0) * (y - NECK_Y0) / (NUT_Y - NECK_Y0)


def fret_y(n):
    scale = (NUT_Y - FRET_END_Y) / (1 - 2 ** (-N_FRETS / 12))
    return NUT_Y - scale * (1 - 2 ** (-n / 12))


# ------------------------------------------------------------------ outlines (traced art)
def body_outline():
    b = art("guitar-trophy/body", width=BODY_W)
    return largest(affinity.translate(b, 0, -b.bounds[1]))


BODY = body_outline()
POCKET_Y = max(y for x, y in BODY.exterior.coords if abs(x) < 6)       # neck joint (flat top)


def neck_strip(y0, y1):
    return Polygon([(-neck_hw(y0), y0), (neck_hw(y0), y0), (neck_hw(y1), y1), (-neck_hw(y1), y1)])


def headstock_outline():
    h = largest(art("guitar-trophy/headstock", width=HEAD_W))
    x0, y0, _, _ = h.bounds
    # bottom-left corner of the drawing on the bass edge of the neck at the nut
    h = affinity.translate(h, -NECK_HW1 - x0, NUT_Y - y0)
    hs = unary_union([h, neck_strip(NUT_Y - 1.0, NUT_Y + 8.0)])
    return close_concave(hs, 5.0).intersection(box(-60, NUT_Y, 60, NUT_Y + 200))


HEAD = headstock_outline()
TOP_Y = HEAD.bounds[3]
FULL = close_concave(unary_union([BODY, neck_strip(POCKET_Y - 8, NUT_Y + 0.5), HEAD]), 2.0)
FRONT_OUT = FULL.intersection(box(-200, -10, 200, NUT_Y))   # body + fretboard up to the nut


def head_left_x(y):
    strip = HEAD.intersection(box(-60, y - 0.5, 60, y + 0.5))
    return strip.bounds[0]


PEG_Y = [NUT_Y + 9.0 + 9.0 * k for k in range(6)]
PEG_EDGE = [head_left_x(y) for y in PEG_Y]
POST_X = [x + 6.0 for x in PEG_EDGE]


def peg_shape(k):
    """Tuning key paddle at peg k: short stem out of the bass edge + rounded walnut button."""
    x, y = PEG_EDGE[k], PEG_Y[k]
    stem = G.rect(6.0, 3.6, x - 5.0, y - 1.8)
    knob = G.rrect(8.5, 6.4, 2.6, x - 12.5, y - 3.2)
    return fillet(unary_union([stem, knob]), 0.6)


PEGS = unary_union([peg_shape(k) for k in range(6)])


# ------------------------------------------------------------------ pickguard + wing panel
def pickguard_outline():
    region = Polygon(chaikin([(-21, 200), (-21, 110), (-20, 84), (-12, 76), (24, 76), (28, 58),
                              (33, 40), (44, 26), (62, 10), (130, 0), (130, 260)], 3))
    pg = largest(BODY.buffer(-5.0).intersection(region))
    return fillet(pg, 2.5)


PICKGUARD = pickguard_outline()


def wing_panel():
    inner = Polygon(chaikin([(-24, 175), (-25, 140), (-26, 105), (-27, 80), (-29, 58), (-27, 40),
                             (-12, 32), (10, 24), (28, 14), (40, 4), (40, -20), (-140, -20),
                             (-140, 260), (-26, 260)]))
    return largest(BODY.buffer(-6.0).intersection(inner))


WING = wing_panel()


def mask_canvas_art(name, k=12.0, pad=40.0):
    """Traced drawing made on the wing_mask.png canvas (12 px/mm, 40 px margin, top-left of the
    mask = wing bounds): map its pixels straight back to guitar mm."""
    from trace_art import _load
    data = _load(name)
    h = data["size_px"][1]
    x0, _, _, y1 = WING.bounds

    def tr(ring):
        return [(x0 + (x - pad) / k, y1 - (h - y - pad) / k) for x, y in ring]
    ps = []
    for item in data["shapes"]:
        q = Polygon(tr(item["outer"]), [tr(r) for r in item.get("holes", [])])
        ps.append(q if q.is_valid else q.buffer(0))
    return unary_union(ps).simplify(0.05)


SCROLL_BOLD = 0.15     # mm added round the traced strokes
CLEF_HALO = 3.5      # dark ring round the clef (mm)
HOLE_MARGIN = 0.6     # cut holes stay this far from the light strokes (web >= 2 mm)
CLEF_BOX = (-64.0, 42.0, -31.0, 100.0)     # treble clef sits in the wide lower part of the wing


def filigree():
    """The wing lace in the birch core, from the traced art (scrolls drawn on the wing-mask canvas
    + treble clef + a 2.5 mm frame band). Light = birch strokes exactly as drawn. Everything dark
    in the drawing becomes either
      * a cut-through hole (where the dark space is wide enough: shrunk 1 mm from the strokes so
        every web is >= 2 mm and opened so no hole is narrower than 2.2 mm; the walnut back
        layer shows through, 3 mm deeper), or
      * engraving (the 1 mm margins and the gaps too fine to cut): it reads as the same dark
        ground, so the fine acanthus detail survives without fragile webs.
    Returns (holes, engrave)."""
    scrolls = mask_canvas_art("guitar-trophy/scrolls").buffer(SCROLL_BOLD, quad_segs=6)
    cx0, cy0, cx1, cy1 = CLEF_BOX
    clef = art("guitar-trophy/clef", height=cy1 - cy0, cx=(cx0 + cx1) / 2, cy=(cy0 + cy1) / 2)
    frame = WING.difference(WING.buffer(-2.5))
    # The drawing leaves the clef's box empty; the clef sits in a dark halo there and the rest
    # of the box stays plain birch, so the clef reads cleanly against the scrollwork.
    box_g = box(cx0 - 8, cy0 - 1, cx1 + 6, cy1 + 1)
    halo = clef.buffer(CLEF_HALO + 3.0, quad_segs=8).buffer(-3.0, quad_segs=8)
    plain = box_g.intersection(WING).difference(halo)
    lace = unary_union([scrolls.difference(halo.union(box_g)).intersection(WING), plain, clef, frame])
    dark = WING.difference(lace)
    holes = dark.buffer(-HOLE_MARGIN, quad_segs=6)
    holes = holes.buffer(-1.0, quad_segs=6).buffer(1.0, quad_segs=6)
    holes = unary_union([p for p in G.polys(holes) if p.area >= 6.0])
    core = largest(FULL.difference(holes))                      # no lace island can fall out
    holes = FULL.difference(core)
    eng = dark.difference(holes.buffer(0.05))
    eng = unary_union([p for p in G.polys(eng.buffer(-0.2).buffer(0.2)) if p.area >= 0.5])
    return holes, eng.intersection(core.buffer(-0.3))


LACE_HOLES, LACE_ENGRAVE = filigree()


# ------------------------------------------------------------------ parts
def guitar_parts():
    parts = []
    back = Part("guitar_back", W3, unary_union([FULL, PEGS]),
                poses=[upright(0, Y_BACK, Z0)],
                note="Layer 1 of 3 (rear, walnut) with the 6 tuning-key paddles. Shows through the "
                     "filigree holes as the dark background.")
    core = Part("guitar_core", B3, FULL.difference(LACE_HOLES), engrave=LACE_ENGRAVE,
                poses=[upright(0, Y_CORE, Z0)],
                note="Layer 2 of 3 (birch). Its bass wing is the cut-through filigree lace; elsewhere "
                     "it shows as a light stripe on the edge and through the fret slots and inlays.")
    inlay_pockets = []
    for n in INLAY_FRETS:
        yc = (fret_y(n - 1) + fret_y(n)) / 2
        inlay_pockets.append(G.rect(INLAY_W, INLAY_H, -INLAY_W / 2, yc - INLAY_H / 2))
    fret_slots = []
    for n in range(1, N_FRETS + 1):
        y = fret_y(n)
        hw = neck_hw(y) - 2.3
        fret_slots.append(G.rrect(2 * hw, 1.1, 0.5, -hw, y - 0.55))
    knot_pocket = G.rrect(30, 10, 2, -15, BRIDGE_Y - 5)
    front_shape = FRONT_OUT.difference(unary_union(inlay_pockets + fret_slots + [knot_pocket, WING]))
    parts.append(back)
    parts.append(core)
    parts.append(Part("guitar_front", W3, front_shape,
                      poses=[upright(0, Y_FRONTL, Z0)],
                      note="Layer 3 of 3 (front, walnut): fretboard + body. The wing window frames the "
                           "birch lace; fret slots and block-inlay windows show the birch core."))
    face_shape = HEAD.difference(unary_union([G.circle(POST_X[k], PEG_Y[k], 1.525, 24) for k in range(6)]))
    parts.append(Part("headstock_face", B3, face_shape,
                      poses=[upright(0, Y_FRONTL, Z0)],
                      note="Glue on the core above the nut, level with the fretboard; brass posts press in."))
    parts.append(Part("key_cap", W3, peg_shape(0), poses=[
        upright(PEG_EDGE[k] - PEG_EDGE[0], Y_CORE, Z0 + PEG_Y[k] - PEG_Y[0]) for k in range(6)],
        note="Glue one on the front of each tuning-key paddle: 6.4 mm thick walnut keys."))
    nut = G.rrect(2 * NECK_HW1, 4.0, 0.8, -NECK_HW1, NUT_Y - 2.0)
    parts.append(Part("nut", B6, nut, poses=[upright(0, Y_FRONT, Z0)],
                      note="Glue across the top of the fretboard; the strings rest on it."))

    # pickguard (birch 3), engraved
    pg_eng = []
    tx = TEXT_X
    for line, y in zip(("BATTLE OF", "THE BANDS", "2026"), TEXT_Y):
        pg_eng.append(G.text(line, "serif_bold", TEXT_CAP, tx, y, "center", 0.2, TEXT_MAXW))
    pg_eng.append(ornament(tx - 4.0, TEXT_Y[0] + 12.5, 26))
    pg_eng.append(G.line_rect(SWITCH[0], SWITCH[1], SWITCH[2], SWITCH[3], 2.0).union(
        G.circle(SWITCH[2], SWITCH[3], 1.8, 16)))                                   # selector
    ring = PICKGUARD.buffer(-3.2).exterior
    keep_clear = unary_union(pg_eng).buffer(3.0)
    for k in range(12):
        pt = ring.interpolate(k / 12, normalized=True)
        if not keep_clear.contains(pt):
            pg_eng.append(G.circle(pt.x, pt.y, 1.1, 16))
    pg_eng = unary_union(pg_eng).intersection(PICKGUARD.buffer(-0.5))
    parts.append(Part("pickguard", B3, PICKGUARD, engrave=pg_eng,
                      poses=[upright(0, Y_FRONT, Z0)],
                      note="Glue on the body front (thin coat of wood glue)."))
    pu = G.rrect(32, 8.5, 4.2)
    pu_eng = unary_union([G.circle(16 + (sx * 0.95), 4.25, 1.2, 16) for sx in STRING_X_BRIDGE])
    parts.append(Part("pickup", A3, pu, engrave=pu_eng,
                      poses=[upright(-16, Y_FRONT - tB3, Z0 + y - 4.25) for y in PICKUP_Y],
                      note="Glue on the pickguard with clear CA gel."))
    knob = G.circle(5.5, 5.5, 5.5, 32)
    parts.append(Part("knob", GOLD, knob,
                      poses=[upright(x - 5.5, Y_FRONT - tB3, Z0 + y - 5.5)
                             for x, y in KNOBS],
                      note="Glue on the pickguard."))
    # bridge: walnut 6 base + gold saddle comb; strings go through, knots hide in the pocket
    bb = G.rrect(42, 20, 2.5, -21, BRIDGE_Y - 10)
    holes = unary_union([G.circle(x, BRIDGE_Y - 3.0, 0.8, 16) for x in STRING_X_BRIDGE])
    parts.append(Part("bridge_base", W6, bb.difference(holes),
                      poses=[upright(0, Y_FRONT, Z0)],
                      note="Thread the strings through, knot them in the pocket behind, then glue down."))
    comb = G.rrect(36, 9, 1.0, -18, BRIDGE_Y - 7.5)
    teeth = unary_union([G.rrect(3.4, 6.5, 0.8, x - 1.7, BRIDGE_Y - 0.5) for x in STRING_X_BRIDGE])
    saddle = fillet(unary_union([comb, teeth]), 0.4).difference(holes)
    parts.append(Part("bridge_saddles", GOLD, saddle,
                      poses=[upright(0, Y_FRONT - tW6, Z0)],
                      note="Glue on the bridge base; strings come up through the holes and over the saddles."))
    return parts


def ornament(cx, cy, w):
    """Engraved pickguard flourish: centre diamond, two S-waves ending in curls, two leaves."""
    out = []
    half = []
    # gentle S-wave from the centre outward, ending in an inward curl
    L = w / 2
    pts = []
    for i in range(30):
        u = i / 29
        pts.append((3.5 + (L - 7) * u, 1.6 * math.sin(math.pi * u)))
    # curl: circle centre above the wave end
    ex, ey = pts[-1]
    r0 = 3.8
    c = (ex, ey + r0)
    for i in range(1, 40):
        u = i / 39
        a = -math.pi / 2 + 1.45 * math.pi * u
        r = r0 * (1 - 0.5 * u)
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    half.append(LineString(pts).buffer(0.85, quad_segs=6))
    half.append(Point(pts[-1]).buffer(1.25, quad_segs=8))
    # small leaf under the wave
    leaf = G.ellipse(L * 0.45, -2.4, 3.2, 1.1, res=24, angle=-20)
    half.append(leaf)
    h = unary_union(half)
    both = unary_union([h, affinity.scale(h, -1, 1, origin=(0, 0)),
                        Polygon([(-2.6, 0), (0, 3.0), (2.6, 0), (0, -3.0)])])
    return affinity.translate(both, cx, cy)


def base_parts():
    """Slot-together A-frame base: 2 walnut ends, front walnut rail, back birch rail, birch deck,
    gold-framed name plate."""
    hw = max(abs(BODY.bounds[0]), BODY.bounds[2])
    XI = round(hw - 4.5, 1)
    gap = GUITAR_T + 0.4
    rail_y0 = gap / 2
    rail_z0, rail_z1 = 4.0, Z0 + 12.0
    proud = 3.0
    span = 2 * XI
    tenon_len = tW6 + proud
    ten_z0, ten_z1 = 9.0, rail_z1 - 6.0

    def rail(t):
        return fillet(unary_union([G.rect(span, rail_z1 - rail_z0, -XI, rail_z0),
                                   G.rect(t + proud, ten_z1 - ten_z0, -XI - t - proud, ten_z0),
                                   G.rect(t + proud, ten_z1 - ten_z0, XI, ten_z0)]), 0.5)
    deck_hw = gap / 2
    ten_hw = 4.0
    deck = unary_union([G.rect(span, 2 * deck_hw, -XI, -deck_hw),
                        G.rect(tenon_len, 2 * ten_hw, -XI - tenon_len, -ten_hw),
                        G.rect(tenon_len, 2 * ten_hw, XI, -ten_hw)])
    sc = SLOT_CLEARANCE / 2
    foot, top_hw = 48.0, 19.0
    band = BODY.intersection(box(XI - 0.5, -50, 400, 400)).union(
        BODY.intersection(box(-400, -50, -XI + 0.5, 400)))
    y_lo = band.bounds[1]
    end_h = Z0 + 36.0
    end = Polygon([(-foot, 0), (foot, 0), (top_hw, end_h), (-top_hw, end_h)])
    end = end.difference(G.rrect(2 * foot - 30, 6, 2, -foot + 15, -2))
    end = fillet(end, 1.5)
    cradle = G.rect(gap, end_h - (Z0 + y_lo - 2) + 5, -gap / 2, Z0 + max(y_lo - 2, 4))
    # rail mortises: front rail walnut 6.4, back rail birch 6
    mort_f = G.rect(tW6 + SLOT_CLEARANCE, ten_z1 - ten_z0 + SLOT_CLEARANCE,
                    -(rail_y0 + tW6 / 2) - (tW6 + SLOT_CLEARANCE) / 2, ten_z0 - sc)
    mort_b = G.rect(tB6 + SLOT_CLEARANCE, ten_z1 - ten_z0 + SLOT_CLEARANCE,
                    (rail_y0 + tB6 / 2) - (tB6 + SLOT_CLEARANCE) / 2, ten_z0 - sc)
    mort_deck = G.rect(2 * ten_hw + SLOT_CLEARANCE, tB6 + SLOT_CLEARANCE, -ten_hw - sc, Z0 - tB6 - sc)
    end = end.difference(unary_union([cradle, mort_f, mort_b, mort_deck]))
    # name plate: gold mirror frame + engraved birch label
    gold = G.rrect(84, 22, 2.5)
    label = G.rrect(77, 15, 1.5)
    label_eng = unary_union([G.text("1ST PLACE", "serif_bold", 7.5, 38.5, 7.5 - 3.75, "center", 0.8, 68),
                             G.border_line(77, 15, 1.4, 0.6, r=1.0)])
    plate_z = (rail_z0 + Z0) / 2 - 11 + 2
    parts = [
        Part("base_end", W6, end,
             poses=[Pose((XI, 0, 0), (90, 0, 90)), Pose((-XI - tW6, 0, 0), (90, 0, 90))],
             note="A-frame end. Rail and deck tenons go through the mortises (the wider one takes the "
                  "front walnut rail); the guitar body edge drops into the top cradle."),
        Part("base_rail_front", W6, rail(tW6), poses=[upright(0, -rail_y0, 0)],
             note="Front rail (walnut). The name plate goes on it."),
        Part("base_rail_back", B6, rail(tB6), poses=[upright(0, rail_y0 + tB6, 0)],
             note="Back rail (birch, behind the guitar)."),
        Part("base_deck", B6, deck, poses=[Pose((0, 0, Z0 - tB6))],
             note="Floor the guitar stands on, between the rails (hidden)."),
        Part("plate_frame", GOLD, gold, poses=[upright(-42, -rail_y0 - tW6, plate_z)],
             note="Gold mirror frame: stick on the front rail with the supplied 3M tape."),
        Part("plate_label", B3, label, engrave=label_eng,
             poses=[upright(-38.5, -rail_y0 - tW6 - tG3, plate_z + 3.5)],
             note="Engraved label: glue centred on the gold frame (CA gel)."),
    ]
    dims = dict(XI=XI, outer_x=XI + tW6 + proud, foot=foot, end_h=end_h)
    return parts, dims


def strings_and_posts():
    comps = []
    y_bridge = Y_FRONT - tW6 - tG3 - 0.35
    y_nut = Y_FRONT - tB6 - 0.35
    post_front = Y_FRONT - 7.0

    def seg(name, p0, p1, r=0.25):
        dx, dy, dz = (p1[i] - p0[i] for i in range(3))
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        b = math.degrees(math.asin(-dy / L))
        a = math.degrees(math.atan2(dx, dz))
        return Component(name, "cyl", (r, L), "brushed_alu", [Pose(tuple(p0), (b, a, 0))])

    for i in range(6):
        pb = (STRING_X_BRIDGE[i], y_bridge, Z0 + BRIDGE_Y + 5.5)
        pn = (STRING_X_NUT[i], y_nut, Z0 + NUT_Y)
        pp = (POST_X[i], post_front + 2.5, Z0 + PEG_Y[i])
        comps.append(seg(f"string_{i + 1}", pb, pn))
        comps.append(seg(f"string_{i + 1}_head", pn, pp))
    comps.append(Component("string_post", "cyl", (1.5, 12.0), "brass",
                           [Pose((POST_X[k], Y_FRONTL + 3.0, Z0 + PEG_Y[k]), (90, 0, 0)) for k in range(6)]))
    return comps


FULFILMENT_TOUCH = """

## Vendor split

- **Ponoko (everything, one order):** solid walnut 3.2 mm (back + front guitar layers, key caps), solid walnut 6.4 mm (base ends, front rail, bridge), birch ply 3 mm (core with the filigree lace, pickguard, headstock face, plate label), birch ply 6 mm (back rail, deck, nut), clear cast acrylic 3 mm (pickups) and gold mirror acrylic 3 mm (knobs, saddle comb, plate frame). The largest walnut part (guitar back, about 150 x 360 mm) is inside Ponoko's 295 x 508 mm walnut limit.
- **Why not Pololu:** Pololu has no walnut and no gold mirror; the dark walnut / light lace contrast is the look of the concept. Splitting the birch and clear acrylic off to Pololu would save little and add a second shipment to pair with the walnut, so the kit stays at one vendor.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all parts (6 sheet types: walnut 3.2 / 6.4, birch 3 / 6, clear 3, gold mirror 3), film left on the acrylic, pack flat | Fabricator (Ponoko) | All engraving on the top face. The birch core (lace) is the slowest cut |
| 6 brass rod posts 3 x 12 mm, 6 plain-steel guitar strings .010 in, wood glue, CA gel, 3M 300LSE tape, felt bumpers | Hardware supplier (catalog items) | Pre-counted bag, drop-shipped or stocked with the fabricator |
| Assembly (about 1.5 h + glue time) | Customer | Printed assembly card / QR video in the box |
| Per-order text: edit the personalised text, run `python run_kits.py guitar-trophy`, proof and send the pickguard and plate-label SVGs | Andrew | Remove it with the shared order form: it writes the text fields, runs the generator and emails the changed SVG + proof PNG; Andrew (or the customer) only approves the proof |
| First article / test cut (birch lace core, fret slots, key paddles) | Andrew (once) | Fold it into the batched test-cut order and record the fits |

No stain, paint or solvent welding. Optional finish (customer): one wipe of Danish oil or paste wax on the wood."""


@product
def guitar_trophy():
    gparts = guitar_parts()
    bparts, d = base_parts()
    parts = gparts + bparts
    total_h = Z0 + TOP_Y
    W = 2 * d["outer_x"]
    summary = (f"Layered electric-guitar trophy, {total_h:.0f} mm ({total_h / 25.4:.1f} in) tall, in a slot-in "
               f"walnut A-frame base {W:.0f} x {2 * d['foot']:.0f} mm. Guitar {BODY_W:.0f} mm wide at the body, "
               f"{GUITAR_T:.1f} mm thick (walnut / birch / walnut laminate) with a cut-through acanthus "
               f"filigree and treble clef in the bass wing, recessed behind the walnut face; birch pickguard "
               f"engraved BATTLE OF THE BANDS 2026, light fret lines and block inlays, clear pickups, gold "
               f"knobs and bridge, six-in-line headstock with walnut keys and 6 steel strings. Gold-framed "
               f"plate: 1ST PLACE.")
    return Product(
        "guitar-trophy", "Guitar Trophy (Battle of the Bands)", 229, "award", summary, parts,
        components=strings_and_posts(), camera="front_3q", priority=1,
        hardware=[
            "6 x brass rod 3 mm dia x 12 mm (string posts), press-fit into the headstock face",
            "6 x single plain-steel guitar string .010 in (ball end), 450 mm used of each",
            "Wood glue (Titebond II), about 15 ml, for the three guitar layers and the small wood parts",
            "Clear CA gel (2 g) for the pickups, knobs, saddle comb and plate label",
            "3M 300LSE tape, 80 x 20 mm, for the gold plate frame",
            "4 x 10 mm felt bumpers under the base",
        ],
        assembly=[
            "Peel the masking film from all acrylic parts. Handle the birch core gently around the filigree wing.",
            "Glue the birch core onto the walnut back layer (thin even coat, outlines aligned, no glue squeezing "
            "into the filigree holes: keep the glue 2 mm back from the hole edges). The walnut shows through the lace.",
            "Glue the walnut front layer (fretboard + body with the open wing window) onto the core, outlines "
            "aligned. Clamp the stack flat between two boards for 1 hour; this laminate is what makes the neck stiff.",
            "Glue the birch headstock face on the core above the fretboard and press the 6 brass posts into its "
            "holes. Glue a walnut key cap on the front of each of the 6 key paddles on the back layer.",
            "Glue the birch nut across the top of the fretboard.",
            "Glue the birch pickguard on the body (an even 5 mm walnut border shows around it). Glue the 3 clear "
            "pickups on the pickguard, centred under the strings, and the 3 gold knobs at the lower right.",
            "Bridge: glue the gold saddle comb on the walnut bridge base, matching the 6 holes. Thread each string "
            "through a hole from the back so the ball end sits in the hidden pocket, then glue the bridge on the body.",
            "Run each string over the nut to its post (left string to the lowest post), wrap it twice, pull it snug "
            "and fix it with a drop of CA. Trim the ends.",
            "Base: push the front (walnut) and back (birch) rails' tenons through the matching mortises of one "
            "A-frame end, slide the deck's tenons in between the rails, then fit the second end. No glue needed.",
            "Glue the engraved label on the gold frame and stick the frame on the front rail with the 3M tape. Lower "
            "the guitar into the slot between the rails so its body edges drop into the cradles of both ends.",
        ],
        sample_text="BATTLE OF THE BANDS 2026 / 1ST PLACE",
        personalization="Pickguard: event name and year (3 short lines). Plate label: placing / award (1 line).",
        process_notes=(
            "REBUILD 2026-10-28 (audit 1 scored 3/5: blobby filigree, stiff body, paddle headstock). Outlines and "
            "lace are traced line art: art/guitar-trophy/body.png, headstock.png (an original six-in-line shape, "
            "no brand headstock) and filigree.png (acanthus scrolls + treble clef fitted to the wing panel), traced "
            "with trace_art.py. The lace is cut in the birch core and sits 3.2 mm below the walnut face (open "
            "window in the front layer): light carved scrolls on a dark walnut ground, as in the concept. Holes "
            "and webs are cleaned to >= 2 mm. No maple (Pololu/Ponoko route): light parts are birch. The fret "
            "slots and inlay windows are cut through the walnut so the birch core shows as light frets and block "
            "inlays (no separate inlay parts). Strings are now steel (the concept's metal strings). The clef is "
            "drawn as art, not a font glyph. "
            "PRICE (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed equal to the Pololu rates, "
            "$8 hardware/box): the old build cost about $110 at $119 (4 % margin). Material cuts in this rebuild: "
            "maple 6.4 core -> birch 3, back rail and deck -> birch 6, no separate inlay parts, lower A-frame ends. "
            "The rebuild still costs about $98 of cutting and engraving (+ $8 + card fee = about $112): the "
            "filigree core alone is about $23 (61 in of cut + the fine-gap engraving) and the three 15 in "
            "laminations about $55. 50 % margin needs $229, so the price is now $229 (a guess; get a real Ponoko "
            "quote, the cut and engrave rates are unverified). The $119 retail slot is the guitar-trophy-lite SKU." + FULFILMENT_TOUCH),
    )


# ================================================================== LITE variant
# guitar-trophy-lite: same guitar silhouette and engraved pickguard, built for outsourced
# production. One 6.4 mm walnut guitar (keys drawn into the outline, frets and marker dots
# engraved), a birch pickguard, a small walnut bridge + nut that lift the 6 real strings,
# standing in a BOUGHT pre-slotted solid walnut base that the trophy shop engraves.
model.MATERIALS.setdefault("walnut_base_slotted", dict(
    t=38.0, label='Solid walnut trophy base, pre-slotted for a 1/4" upright (bought blank, engraved only; '
                  'trophy-shop stock)', render="walnut", laser=False))

LITE_BASE_W, LITE_BASE_H, LITE_BASE_D = 203.0, 38.0, 76.0     # 8 x 1-1/2 x 3 in bought base
LITE_TAB_W, LITE_TAB_D = 60.0, 10.0                           # tab into the base's 1/4 in slot
LITE_HW_COST = 3.5     # ESTIMATE: 6 brass posts, 6 strings, glue, felt pads


def _lite_guitar_shape():
    tab = G.rect(LITE_TAB_W, LITE_TAB_D + 6.0, -LITE_TAB_W / 2, -LITE_TAB_D)
    g = fillet(unary_union([FULL, tab, PEGS]), 0.8)
    posts = [G.circle(POST_X[k], PEG_Y[k], 1.525, 24) for k in range(6)]
    knots = [G.circle(x, BRIDGE_Y - 3.0, 0.8, 16) for x in STRING_X_BRIDGE]
    return g.difference(unary_union(posts + knots))


def _lite_guitar_engrave(shape):
    eng = []
    for n in range(1, N_FRETS + 1):
        y = fret_y(n)
        hw = neck_hw(y) - 0.4
        eng.append(G.line_rect(-hw, y, hw, y, 0.6))
    for n in INLAY_FRETS:
        yc = (fret_y(n - 1) + fret_y(n)) / 2
        eng.append(G.circle(0, yc, 2.0, 24))
    return unary_union(eng).intersection(shape.buffer(-0.6))


def _lite_pickguard():
    eng = []
    for line, y in zip(("BATTLE OF", "THE BANDS", "2026"), TEXT_Y):
        eng.append(G.text(line, "serif_bold", TEXT_CAP, TEXT_X, y, "center", 0.2, TEXT_MAXW))
    for y in PICKUP_Y:
        pu = G.rrect(32, 8.5, 4.2, -16, y - 4.25)
        eng.append(pu.difference(pu.buffer(-0.6)))
    for x, y in KNOBS:
        eng.append(G.ring(G.circle(x, y, 5.5, 32), G.circle(x, y, 4.8, 32)))
    return unary_union(eng).intersection(PICKGUARD.buffer(-0.6))


@product
def guitar_trophy_lite():
    y_front = -tW6 / 2
    zb = LITE_BASE_H
    shape = _lite_guitar_shape()
    bridge_holes = unary_union([G.circle(x, BRIDGE_Y - 3.0, 0.8, 16) for x in STRING_X_BRIDGE])
    bridge = G.rrect(42, 20, 2.5, -21, BRIDGE_Y - 10).difference(bridge_holes)
    nut = G.rrect(2 * NECK_HW1, 4.0, 0.8, -NECK_HW1, NUT_Y - 2.0)
    base_eng = G.fit_block_center(G.text("1ST PLACE", "serif_bold", 9.0, 0, 0, "center", 1.0, 150),
                                  LITE_BASE_W / 2, LITE_BASE_H / 2)
    parts = [
        Part("guitar", W6, shape, engrave=_lite_guitar_engrave(shape),
             poses=[upright(0, tW6 / 2, zb)],
             note="One-piece walnut guitar: keys are part of the outline; frets and marker dots are "
                  "engraved on the front face. The bottom tab drops into the base slot."),
        Part("pickguard", B3, PICKGUARD, engrave=_lite_pickguard(),
             poses=[upright(0, y_front, zb)],
             note="Birch pickguard engraved with the event text, pickups and knobs. Glue on the body."),
        Part("bridge", W6, bridge, poses=[upright(0, y_front, zb)],
             note="Raised bridge; its 6 holes line up with the holes in the body. Glue on."),
        Part("nut", W6, nut, poses=[upright(0, y_front, zb)],
             note="Glue across the neck at the top of the fretboard; lifts the strings."),
        Part("base_slotted_walnut", "walnut_base_slotted", G.rect(LITE_BASE_W, LITE_BASE_H),
             engrave=base_eng, thickness=LITE_BASE_D, cut=False,
             poses=[upright(-LITE_BASE_W / 2, LITE_BASE_D / 2, 0)],
             note="BOUGHT solid walnut base 8 x 3 x 1-1/2 in with a 1/4 in slot; the trophy shop engraves "
                  "the front face (outline here = reference only, not cut)."),
    ]
    comps = []
    y_str = y_front - tW6 - 0.35

    def seg(name, p0, p1, r=0.3):
        dx, dy, dz = (p1[i] - p0[i] for i in range(3))
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        b = math.degrees(math.asin(-dy / L))
        a = math.degrees(math.atan2(dx, dz))
        return Component(name, "cyl", (r, L), "brushed_alu", [Pose(tuple(p0), (b, a, 0))])

    for i in range(6):
        pb = (STRING_X_BRIDGE[i], y_str, zb + BRIDGE_Y - 3.0)
        pn = (STRING_X_NUT[i], y_str, zb + NUT_Y)
        pp = (POST_X[i], y_front - 6.0, zb + PEG_Y[i])
        comps.append(seg(f"string_{i + 1}", pb, pn))
        comps.append(seg(f"string_{i + 1}_head", pn, pp))
    comps.append(Component("string_post", "cyl", (1.5, 12.0), "brass",
                           [Pose((POST_X[k], tW6 / 2, zb + PEG_Y[k]), (90, 0, 0)) for k in range(6)]))
    total_h = zb + TOP_Y
    summary = (f"LITE guitar trophy, {total_h:.0f} mm ({total_h / 25.4:.1f} in) tall: a one-piece 6.4 mm walnut "
               f"electric guitar ({BODY_W:.0f} mm wide) with engraved frets and marker dots, a birch pickguard "
               "engraved BATTLE OF THE BANDS 2026, raised walnut bridge and nut and 6 real strings, standing in "
               f"a bought solid walnut base {LITE_BASE_W:.0f} x {LITE_BASE_D:.0f} x {LITE_BASE_H:.0f} mm engraved "
               "1ST PLACE.")
    prod = Product(
        "guitar-trophy-lite", "Guitar Trophy LITE (Battle of the Bands)", 119, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "1 x solid walnut trophy base 8 x 3 x 1-1/2 in, pre-slotted for a 1/4 in upright, front engraved "
            "1ST PLACE by the trophy shop",
            "6 x brass rod 3 mm dia x 12 mm (string posts)",
            "6 x string, 0.6 mm clear or silver nylon line, 450 mm each",
            "Wood glue, 10 ml; 2 g clear CA gel",
            "4 x 10 mm felt bumpers under the base",
        ],
        assembly=[
            "Glue the birch pickguard onto the guitar body.",
            "Glue the walnut bridge on the body so its 6 holes line up with the holes through the body, and "
            "glue the walnut nut across the top of the fretboard.",
            "Press the 6 brass posts into the headstock holes from the back.",
            "Strings: thread each string from the back through the body and bridge, knot it, run it over the "
            "nut to its post, wrap twice, pull snug and fix with a drop of CA.",
            "Push the guitar's bottom tab into the slot of the walnut base. Stick the felt bumpers under the base.",
        ],
        sample_text="BATTLE OF THE BANDS 2026 / 1ST PLACE",
        personalization="Pickguard: event name and year (3 short lines). Base front: placing / award (1 line).",
        process_notes=(
            "LITE variant of guitar-trophy (see 09_Ideabook/LITE_VARIANTS.md); shares the traced outlines of the "
            "2026-10-28 rebuild. Price $119 is a guess. One 6.4 mm walnut guitar, birch pickguard offcut, bought "
            "pre-slotted walnut base engraved by a trophy shop.\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut + engrave guitar, bridge, nut (walnut 6.4) and pickguard (birch 3), pack flat | Fabricator (Ponoko) |\n"
            "| Supply + engrave the slotted walnut base | Trophy shop |\n"
            "| Posts, strings, glue, felt pads (pre-counted bag) | Hardware supplier |\n"
            "| Assembly (about 30 min) | Customer |\n"
            "| Per-order text | Andrew (a web order form can automate it) |\n"),
    )
    prod._hw_cost = LITE_HW_COST
    return prod
