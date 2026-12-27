"""Price-policy-B kit (2026-12-24): ski-rental HOW TALL height ruler, simplified to fit 1.5x the $79 niche band ($119).

Separate kit from the held ski-rental-height-ruler (MODEL_QUEUE row 128), which is untouched. Design source:
09_Ideabook/reshoot_b/RESHOOT_B_ski-rental-height-ruler.md. Look target: the held concept
(09_Ideabook/image_queue/out/concept/ski-rental-height-ruler/_rejected_1797992480_main.png; no main.png exists),
as changed by the B brief and the midcheck review (scratchpad midcheck_ski_b.md):
  * two PALE BIRCH 3 strips butted on a plain tight seam (see JOINT below);
  * HOW TALL as RAISED WALNUT CUT LETTERS, 30 mm caps, vertical (cut letters are billed by perimeter, engraving by
    bounding box, so the type can be bigger for less);
  * engraved numerals 18 mm caps (90 / 110 / 130 / 150 / 170), engraved
    17 x 2 mm 10 cm bars, scored 10 mm 5 cm ticks: a true scale;
  * relief in the lower ~300 mm, between the 90 and 110 numerals and at least 9 mm clear of every numeral, bar and
    tick: a walnut kid skier (traced body from the concept, separate skis at ~26 deg, two poles, a raised birch face
    under the goggle band, pale seam slits) on a hidden birch 6 spacer, carving down ONE connected snow run: a walnut
    swoosh with a birch swoosh stacked on it, offset so a walnut edge shows. No sun, no mountains.

Layer stack (back to front, y toward the viewer):
  L0 birch 3 strips (0 .. 3.0)
  L1 walnut 3.2 swoosh + walnut 3.2 HOW TALL letters (3.0 .. 6.2)
  L2 birch 3 swoosh on the walnut swoosh (6.2 .. 9.2); birch 6 pads under the skier's body (3.0 .. 9.0)
  L3 walnut 3.2 skis (on the birch swoosh) and walnut 3.2 skier body + poles (on the pads) (9.2 .. 12.4)
  L4 birch 3 face on the walnut head (12.4 .. 15.4)
The birch run stops at z 160 with a round end; below it the walnut run runs alone out through the bottom edge.

WIDTH: the B brief says 100 mm, but 30 mm-cap letters (31 mm wide when vertical) and 18 mm numerals ("150" and
"170" are 40 mm wide) cannot share 100 mm. 110 mm gives a 5 mm gap and costs about $1 more.

JOINT: the held kit's dovetail key showed on the face (midcheck review). 3 mm ply can't hide a key (no half-lap, no
pins in ply edges, rule 12), and a back splice would hold the joint 3 mm off the wall. So the strips meet on a plain
butt seam: height is set by butting the edges, side alignment by the plumb line the installer already draws (both
strips' left edges on it). Accuracy is unchanged (about +/-0.3 mm at the seam, +/-1 mm installed).

Relief art: the skier body is the held kit's TRACED concept silhouette, copied verbatim into
ski_rental_height_ruler_b_art.py (the held module is read only and is not imported). Skis, poles, face and
seam slits are drawn over the same concept image.

World: strips' back on y = 0 (the wall), front toward -Y, x from 0 (left edge), z from 0 (bottom edge), mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import ski_rental_height_ruler_b_art as ART  # noqa: E402  (verbatim copy of the held kit's traced art)
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "ski-rental-height-ruler-b"
FONT = "outfit_bold"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))

MW, MB, MB6 = "walnut_3", "birch_3", "birch_6"
TW, TB, TB6 = T(MW), T(MB), T(MB6)

# ------------------------------------------------------------------ board + scale (mm)
W, H, JOINT = 110.0, 1000.0, 501.0
Z90, CM = 125.0, 10.0                     # 90 cm graduation height above the bottom edge; mm per cm
H_LO, H_HI = 90, 170
BAR_X0, BAR_X1, BAR_T = W - 23.0, W - 6.0, 2.0       # 10 cm engraved bars (17 x 2)
MID_X0, TICK_X1 = W - 16.0, W - 6.0                  # 5 cm scored ticks (10 mm)
NUM_CAP, NUM_RIGHT = 18.0, W - 30.0   # 5 mm to the bars so each engraving box stays separate
HT, HT_CAP, HT_TOP, HT_X = "HOW TALL", 30.0, 962.0, 4.5
SCREWS = {"upper": [(12.0, 986.0), (W - 12.0, 986.0), (12.0, 514.0)],
          "lower": [(12.0, 488.0), (W - 12.0, 488.0), (W - 12.0, 14.0), (9.0, 14.0)]}
SCREW_HOLE, HEAD_R, HEAD_H = 4.6, 4.2, 2.6           # #8 pan head on a 4.6 mm clearance hole
RELIEF_CLEAR = 9.0                                    # relief to any numeral / bar / tick

# skier: concept panel px (x right, y down) -> mm at SK_S mm/px, rotated SK_ROT deg, then placed
SK_S, SK_ROT = 0.5, 7.0
SK_TOP, SK_LEFT = 303.0, 3.0              # helmet top z and leftmost x (pole basket) after placement
SKI_W, SKI_GAP = 4.0, 2.4                 # each ski 4 mm wide, 2.4 mm pale gap between them
BIRCH_END_Z = 160.0                        # birch run ends here (cost); the walnut run carries on to the bottom edge

PRICE = 119
HW_COST = 1.25      # ESTIMATE: 7 black pan-head #8 x 1-1/4 screws + 7 anchors 0.85, glue sachet 0.40
BOX = 4.10          # ESTIMATE: rigid flat kraft mailer 540 x 180 x 30 + printed install / placement card
EXTRAS = (round(HW_COST + BOX, 2), "7 screws + anchors, glue sachet, 540x180 flat mailer + install/placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def zcm(h):
    return Z90 + (h - H_LO) * CM


def inside_lines(lines, shape, inset=1.0, min_len=3.0):
    out = []
    for ln in lines:
        g = ln.intersection(shape.buffer(-inset))
        for l in getattr(g, "geoms", [g]):
            if isinstance(l, LineString) and l.length >= min_len:
                out.append(l)
    return out


def polys(g):
    return [p for p in getattr(g, "geoms", [g]) if isinstance(p, Polygon) and not p.is_empty]


def clean(g, min_area=4.0):
    return unary_union([p for p in polys(g) if p.area > min_area])


# ------------------------------------------------------------------ scale
def graduations():
    eng, cuts = [], []
    for h in range(H_LO, H_HI + 1, 5):
        z = zcm(h)
        if h % 10 == 0:
            eng.append(box(BAR_X0, z - BAR_T / 2, BAR_X1, z + BAR_T / 2))
            if (h - H_LO) % 20 == 0:
                num = G.text(str(h), FONT, NUM_CAP, NUM_RIGHT, 0, "right")
                b = num.bounds
                eng.append(affinity.translate(num, 0, z - (b[1] + b[3]) / 2))
        else:
            cuts.append(LineString([(MID_X0, z), (TICK_X1, z)]))
    return unary_union(eng), cuts


def scale_zone():
    """everything the relief must stay clear of: numeral and bar boxes, tick lines."""
    eng, ticks = graduations()
    return unary_union([box(*g.bounds) for g in polys(eng)] + ticks)


def how_tall():
    """raised walnut cut letters, reading bottom to top up the left edge."""
    t = G.text(HT, FONT, HT_CAP, 0, 0, "left", tracking=1.0)
    t = affinity.rotate(t, 90, origin=(0, 0))
    b = t.bounds
    return affinity.translate(t, HT_X - b[0], HT_TOP - b[3])


def screw_holes(which):
    return unary_union([G.circle(x, z, SCREW_HOLE / 2, 32) for x, z in SCREWS[which]])


# ------------------------------------------------------------------ skier (panel px space first)
def _pp(pts):
    """panel px -> unplaced mm (x right, z up)."""
    return [(x * SK_S, -y * SK_S) for x, y in pts]


def _line(pts, r):
    return LineString(_pp(pts)).buffer(r, cap_style=1)


# boot-sole line in panel px (just under both boots), and the ski direction along it
SOLE_A, SOLE_B = (30.0, 529.0), (80.0, 512.5)


def _skier_raw():
    """(body incl. glove + poles, skis, face window, seam slits) before rotation/placement, mm."""
    body = Polygon(_pp(ART.SKIER_BODY)).buffer(0)
    # cut the traced ski tails / ski front off the body: keep what is above the sole line, and drop the tails left
    # of the back boot
    (ax, ay), (bx, by) = _pp([SOLE_A, SOLE_B])
    d = (bx - ax, by - ay)
    n = math.hypot(*d)
    ux, uy = d[0] / n, d[1] / n
    far = 400.0
    below = Polygon([(ax - ux * far, ay - uy * far), (ax + ux * far, ay + uy * far),
                     (ax + ux * far + uy * far, ay + uy * far - ux * far),
                     (ax - ux * far + uy * far, ay - uy * far - ux * far)])
    body = body.difference(below).difference(box(-10, -560 * SK_S, 29.5 * SK_S, -505 * SK_S))
    # clean head (the traced head was ragged round the goggles): round helmet + face profile, drawn over the concept
    head_zone = Polygon(_pp([(60.0, 370.0), (110.0, 370.0), (110.0, 423.0), (66.0, 423.0), (60.0, 405.0)]))
    helmet = Point(*_pp([(82.0, 387.0)])[0]).buffer(19.0 * SK_S, 64)
    face = Polygon(_pp([(66.0, 396.0), (99.5, 396.5), (99.5, 404.0), (97.0, 409.0), (97.5, 412.5), (95.0, 415.0),
                        (93.0, 419.0), (86.0, 421.5), (76.0, 422.0), (68.0, 418.0)]))
    body = unary_union([body.difference(head_zone), helmet, face, body.intersection(head_zone).difference(
        box(70 * SK_S, -425 * SK_S, 120 * SK_S, -360 * SK_S))])
    glove = Point(*_pp([(93.5, 451.5)])[0]).buffer(3.0, 48)
    hand_link = _line([(84.0, 447.5), (92.0, 451.0)], 1.8)
    # two poles trailing behind, 2.6 mm wide, 3 mm pale gap, each ending in a small basket ring (solid disc)
    poles = []
    for dy in (0.0, 11.0):
        a, b = (91.0, 454.0 + dy * 0.25), (6.0 + dy * 0.6, 483.0 + dy)
        poles.append(_line([a, b], 1.3))
        poles.append(Point(*_pp([b])[0]).buffer(2.3, 32))
    body = unary_union([body, glove, hand_link] + poles).buffer(0.5).buffer(-0.5)
    # skis: parallel to the sole line, 0.3 mm under it; lower ski offset forward like the concept
    skis = []
    for k, (back, front) in enumerate(((-6.0, 42.0), (-2.0, 47.0))):
        off = 0.3 + k * (SKI_W + SKI_GAP)
        ox, oy = uy * off, -ux * off                       # normal pointing below the sole line
        p0 = (ax + ux * back + ox, ay + uy * back + oy)
        p1 = (ax + ux * front + ox, ay + uy * front + oy)
        mid0 = (p0[0] + uy * SKI_W / 2, p0[1] - ux * SKI_W / 2)
        mid1 = (p1[0] + uy * SKI_W / 2, p1[1] - ux * SKI_W / 2)
        shaft = LineString([mid0, mid1]).buffer(SKI_W / 2, cap_style=2)
        tail = Point(mid0).buffer(SKI_W / 2, 24)
        # upturned tip: a short arc bending up off the ski line
        ang = math.atan2(uy, ux)
        tip_pts = [mid1]
        for i in range(1, 7):
            t = i / 6.0
            a2 = ang + math.radians(38) * t
            prev = tip_pts[-1]
            tip_pts.append((prev[0] + 1.3 * math.cos(a2), prev[1] + 1.3 * math.sin(a2)))
        tip = LineString(tip_pts).buffer(SKI_W / 2 - 0.4, cap_style=1)
        skis.append(unary_union([shaft, tail, tip]).buffer(0.3).buffer(-0.3))
    skis = unary_union(skis)
    body = body.difference(skis.buffer(0.8))
    body = Polygon(max(polys(body), key=lambda p: p.area).exterior)   # one piece, no stray trace holes
    # birch face piece glued on the walnut head under the goggle band (pale face, crisp profile), and 2 mm seam slits
    face = face.intersection(box(0, -500 * SK_S, 200 * SK_S, -405.5 * SK_S))
    slits = [_line(p, 1.0) for p in (
        [(49.0, 436.5), (60.0, 439.5), (70.0, 444.0)],         # arm / jacket seam
        [(25.5, 461.5), (38.0, 462.6), (52.0, 462.0)],         # jacket hem
        [(50.5, 486.0), (48.0, 497.0), (46.0, 507.0)],         # back-leg / front-leg split
    )]
    return body, skis, face, slits


def skier_parts():
    body, skis, face, slits = _skier_raw()
    geo = [body, skis, face] + slits
    geo = [affinity.rotate(g, SK_ROT, origin=(0, 0)) for g in geo]
    allg = unary_union(geo[:2])
    b = allg.bounds
    dx, dz = SK_LEFT - b[0], SK_TOP - b[3]
    body, skis, face, *slits = [affinity.translate(g, dx, dz) for g in geo]
    inner = body.buffer(-2.2)                                # 2 mm web around every window / slit
    holes = clean(unary_union([s.intersection(inner) for s in slits]), 1.5)
    body = body.difference(holes)
    face = face.intersection(Polygon(body.exterior).buffer(-0.7)).buffer(-0.4).buffer(0.4)
    return body, skis, holes, face


def ski_angle_deg():
    (ax, ay), (bx, by) = _pp([SOLE_A, SOLE_B])
    return round(math.degrees(math.atan2(by - ay, bx - ax)) + SK_ROT, 1)


# ------------------------------------------------------------------ snow run
def _smooth(pts, n=4):
    for _ in range(n):
        out = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        out.append(pts[-1])
        pts = out
    return pts


def snow_run(skis):
    """one connected walnut swoosh from under the skis down to the bottom edge, birch swoosh stacked on it.
    A tapering crescent: a platform that carries both skis, then one long curve down the left of the 90 numeral,
    widening again as it runs out through the bottom edge."""
    sb = skis.bounds
    outer = _smooth([(sb[0] + 2.0, sb[1] + 8.0), (7.0, sb[1] - 16.0), (5.0, 158.0), (8.0, 112.0), (17.0, 64.0),
                     (29.0, 22.0), (35.0, -6.0)], 4)
    inner = _smooth([(sb[0] + 34.0, sb[1] - 1.0), (27.0, sb[1] - 20.0), (19.0, 164.0), (20.0, 120.0), (29.0, 80.0),
                     (45.0, 36.0), (64.0, -6.0)], 4)
    tail = Polygon(outer + inner[::-1]).buffer(0)
    platform = skis.convex_hull.buffer(6.6)
    band = unary_union([tail, platform]).buffer(5.0).buffer(-5.0).simplify(0.2)
    walnut = band.intersection(box(0, 0, W, H)).difference(scale_zone().buffer(RELIEF_CLEAR))
    walnut = clean(walnut.buffer(-0.8).buffer(0.8), 20.0)
    # birch on top: the same run moved 4 mm down and 1.2 mm in, so a walnut edge shows above it
    birch = affinity.translate(walnut, 0.0, -4.0).intersection(walnut.buffer(-1.2))
    # the birch layer stops part-way down with a rounded end, so the walnut run steps out alone to the floor edge
    birch = birch.intersection(box(0, BIRCH_END_Z, W, H)).buffer(-4.0).buffer(4.0)
    birch = clean(birch.intersection(box(0, 0, W, H)).buffer(-0.8).buffer(0.8), 20.0)
    return walnut, birch


def spacer(body, holes, run):
    """hidden birch 6 pads under the body (not the poles): carry it 6 mm off the strip and sit right behind the
    seam slits, so they read pale. One convex pad per cluster of windows (head, torso, leg): low cut length."""
    g = unary_union([p.convex_hull for p in polys(holes.buffer(2.7))]).buffer(-0.5)
    g = g.intersection(Polygon(body.exterior).buffer(-1.0)).difference(run.buffer(0.6))
    return clean(g.buffer(-0.8).buffer(0.8).simplify(0.5), 20.0)


# ------------------------------------------------------------------ assembly
def build():
    eng, ticks = graduations()
    ht = how_tall()
    lo_box, up_box = box(0, 0, W, JOINT), box(0, JOINT, W, H)
    lower = lo_box.difference(screw_holes("lower"))
    upper = up_box.difference(screw_holes("upper"))
    eng_lo = eng.intersection(lo_box.buffer(-1))
    eng_up = eng.intersection(up_box.buffer(-1))
    tk_lo = [t for t in ticks if t.coords[0][1] < JOINT]
    tk_up = [t for t in ticks if t.coords[0][1] > JOINT]

    body, skis, holes, face = skier_parts()
    keep_off = unary_union([G.circle(x, z, HEAD_R + 2.0, 48) for w in SCREWS for x, z in SCREWS[w]])
    walnut, birch = snow_run(skis)
    walnut, birch = (clean(g.difference(keep_off)) for g in (walnut, birch))
    sp = spacer(body, holes, walnut)
    y1 = -TB                    # back face of L1 (on the strip)
    y2 = y1 - TW                # back face of L2 (on the walnut swoosh)
    y3 = y2 - TB                # back face of L3 (skis on the birch swoosh; body on the 6 mm spacer)
    parts = [
        Part("strip_lower", MB, lower, engrave=eng_lo, open_cuts=tk_lo, poses=[upright(0, 0.0, 0)],
             note="Birch 3 lower strip, 110 x 501: graduations 90-127 cm (scored 5 cm ticks, engraved 10 cm bars, "
                  "90 / 110 numerals), plain butt edge at the top, 4 screw holes."),
        Part("strip_upper", MB, upper, engrave=eng_up, open_cuts=tk_up, poses=[upright(0, 0.0, 0)],
             note="Birch 3 upper strip, 110 x 499: graduations 128-170 cm, 130 / 150 / 170 numerals, 3 screw holes."),
        Part("how_tall_letters", MW, ht, poses=[upright(0, y1, 0)],
             note="Walnut 3.2 cut letters H-O-W-T-A-L-L, 30 mm caps (Outfit Bold), glued up the left edge from the "
                  "placement card, reading bottom to top."),
        Part("swoosh_walnut", MW, walnut, poses=[upright(0, y1, 0)],
             note="Walnut 3.2 snow run (L1): one swoosh from under the skis down to the bottom edge."),
        Part("swoosh_birch", MB, birch, poses=[upright(0, y2, 0)],
             note="Birch 3 snow run (L2) stacked on the walnut one, 4 mm lower so a walnut edge shows, ending in a round step "
                  "part-way down (the walnut run carries on alone to the floor edge)."),
        Part("skier_spacer", MB6, sp, poses=[upright(0, y1, 0)],
             note="Hidden birch 6 pads under the skier's body (6 mm float; pale behind the face window and slits)."),
        Part("skis", MW, skis, poses=[upright(0, y3, 0)],
             note=f"Walnut 3.2 pair of skis with upturned tips, {ski_angle_deg()} deg, glued on the birch run."),
        Part("skier_face", MB, face, poses=[upright(0, y3 - TW, 0)],
             note="Birch 3 face (L4) glued on the walnut head under the goggle band: the pale kid's face."),
        Part("skier", MW, body, poses=[upright(0, y3, 0)],
             note="Walnut 3.2 kid skier (traced from the concept) with two poles and pale seam slits (arm, jacket hem, "
                  "leg split) backed by the birch pads; boots meet the skis."),
    ]
    heads = [Pose((x, 0.0, z), (90, 0, 0)) for which in SCREWS for x, z in SCREWS[which]]
    comps = [Component("screw_head_black", "cyl", (HEAD_R, HEAD_H), "black_metal", heads)]
    return parts, comps


def checks():
    parts, _ = build()
    by = {p.name: p.shape for p in parts}
    relief = unary_union([by[n] for n in ("swoosh_walnut", "swoosh_birch", "skis", "skier", "skier_spacer", "skier_face")])
    eng, _ = graduations()
    nums = {}
    for h in (90, 110, 130, 150, 170):
        t = G.text(str(h), FONT, NUM_CAP, NUM_RIGHT, 0, "right")
        b = t.bounds
        nums[str(h)] = box(*affinity.translate(t, 0, zcm(h) - (b[1] + b[3]) / 2).bounds)
    out = {"screw_clear_mm": {f"{x:.0f},{z:.0f}": round(unary_union([relief, by["how_tall_letters"]]).distance(
               Point(x, z)) - HEAD_R, 1) for w in SCREWS for x, z in SCREWS[w]},
           "relief_to_scale_mm": round(relief.distance(scale_zone()), 1),
           "letters_to_170_mm": round(by["how_tall_letters"].distance(nums["170"]), 1),
           "letters_to_150_mm": round(by["how_tall_letters"].distance(nums["150"]), 1),
           "letters_top_margin_mm": round(H - by["how_tall_letters"].bounds[3], 1),
           "letters_to_top_screw_head_mm": round(by["how_tall_letters"].distance(Point(SCREWS["upper"][0])) - HEAD_R, 1),
           "ski_angle_deg": ski_angle_deg(),
           "skier_h_mm_incl_skis": round(unary_union([by["skier"], by["skis"]]).bounds[3]
                                         - unary_union([by["skier"], by["skis"]]).bounds[1], 1),
           "skis_on_birch_frac": round(by["skis"].intersection(by["swoosh_birch"]).area / by["skis"].area, 3),
           "parts": {p.name: [round(v, 1) for v in p.shape.bounds] for p in parts}}
    return out


NOTES = """Niche list: ski and snowboard rental shops, kids' HOW TALL wall ruler at the rental counter (typical $79 single,
NICHE_MARKET_LIST.md line 6136, estimate). Price policy B: 1.5x the band top = $118.50, priced $119 (quote pending,
rule 42: costing.py rates are estimates). Separate kit from the held ski-rental-height-ruler (row 128).

**Vendor split.** One Ponoko/Pololu order: birch 3 (strips, birch run), birch 6 (hidden spacer) and walnut 3.2
(letters, skier, skis, walnut run). No acrylic.

**Layer stack.** L0 birch strips; L1 walnut run + walnut letters; L2 birch run (on the walnut run) and the birch 6
pads (on the strip); L3 walnut skis (on the birch run) and walnut skier (on the pads); L4 birch face. About 15.4 mm
deep at the skier's head.

**Seam.** Plain butt seam, no key (3 mm ply can't hide one): the installer's plumb line aligns both strips' left edges.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave + score both strips, cut the letters and relief parts, pack flat | Fabricator (Ponoko) | Off the laser finished; no stain, no paint. Same files every order (no personalisation) |
| 7 screws + anchors, glue sachet, printed install / placement card | Hardware supplier, drop-shipped to the fabricator | Stock catalog items |
| Glue the letters and relief (placement card), hang with the 90 bar on a 900 mm level line | Customer / shop (~20 min + 1 h glue) | Install card explains the 900 mm datum and the plumb line |
| Andrew | none | |
"""


@product
def ski_rental_height_ruler_b():
    parts, comps = build()
    prod = Product(
        SLUG, "Ski Rental HOW TALL Height Ruler (birch)", PRICE, "business",
        f"Kids' height ruler for a ski / snowboard rental counter, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x "
        f"{H / 25.4:.1f} in), about 15 mm deep at the skier: two pale birch strips screwed flat to the wall, a true "
        "metric scale from 90 to 170 cm (5 cm scored ticks, 10 cm engraved bars, numerals every 20 cm), HOW TALL in "
        "raised walnut letters up the side, and a layered relief of a walnut kid skier carving down a stepped "
        "walnut-and-birch snow run.",
        parts, components=comps, camera="front_3q", stand="wall", priority=1,
        hardware=["7 black pan-head #8 x 1-1/4 in screws + 7 wall anchors",
                  "Wood glue sachet (~5 ml)",
                  "Printed install / placement card (900 mm datum, plumb line, letter + relief placement)"],
        assembly=[
            "Lay both strips face up on the floor, upper above lower, butt edges pressed together, and line up their "
            "left edges with a straightedge.",
            "Lay the placement card on the upper strip and glue the walnut letters H-O-W-T-A-L-L up the left edge, "
            "reading bottom to top.",
            "Glue the walnut snow run on the lower strip (its wide end flush with the bottom edge), then the birch "
            "run on top of it, 4 mm lower so a walnut edge shows. Glue the three hidden birch 6 pads where the card "
            "shows them.",
            "Glue the walnut skis on the birch run, then the walnut skier on the pads with its boots on the skis, "
            "and the small birch face on the skier's head under the goggle band. Weigh everything down for 1 hour.",
            "Hang it: draw a level pencil line exactly 900 mm above the floor and a plumb line through it. Hold the "
            "ruler so the centre of the 90 bar sits on the level line and both strips' left edges sit on the plumb "
            "line, mark and drill the 7 holes, fit the anchors and drive the screws snug (not tight).",
            "Check: the 170 bar centre must be 1700 mm above the floor (tape measure). Read a child's height at "
            "the centre of the nearest tick, level with the top of the head.",
        ],
        sample_text="HOW TALL / 90 / 110 / 130 / 150 / 170",
        personalization="None (same files every order; no shop or resort names).",
    )
    prod.process_notes = NOTES + "\n" + TOUCH
    return prod


if __name__ == "__main__":
    import json
    print(json.dumps(checks(), indent=1))
