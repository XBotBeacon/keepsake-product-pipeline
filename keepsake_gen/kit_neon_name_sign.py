"""Kit (round 15, #198): neon-look name sign "Sofia & Mateo".

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 198 (built from the WRITTEN concept, no concept image;
no Codex): script "Sofia & Mateo" cut from fluorescent pink acrylic, edge-lit by a slim LED base so the edges
glow like neon, with a clear acrylic arch backer and a small engraved "EST. 2026"
(polish 2026-10-31: Yellowtail script + Josefin caps, arch backer, bedroom-dresser evening render).

How the light really gets in (honest physics):
  * Fluorescent ("neon") cast acrylic is loaded with a dye that absorbs light hitting its FACE and re-emits it
    inside the sheet; most of that light is trapped and leaves at the CUT EDGES. That is why the edges of
    fluorescent acrylic glow even in daylight. Light fed straight into a cut edge travels along the sheet the same way.
  * So the pink script is ONE connected piece whose bottom is a neon "underline" swash with a tab that drops into
    the base slot and sits directly ON a 5 mm pink COB LED strip. The LED feeds the swash edge; the light runs up
    through the 3 mm sheet into every letter (all letters are joined by >= 2.6 mm bridges, the same path the
    light takes) and leaves at the cut edges and the bevelled glyph edges: pink neon outline.
  * Behind it, the clear 3 mm backer (a shallow arch with soft shoulders round the script) stands in the same slot on
    the same strip. Clear acrylic is edge-lit: light stays inside until it meets an engraving or an edge, so the
    "EST. 2026" engraved on its back face glows and its top contour edge shows a thin pink line. Where the
    pink script touches the backer (it is held by 4 clear glue dots) the backer also lights the script's back face,
    which excites the dye a second time.
  * Expect: edges and the swash brightest, the top of line 1 dimmer than the bottom (light fades along a long
    3 mm path); in a dim room it reads as pink neon outline, NOT as a solid glowing tube like real neon or LED
    flex neon. The fluorescent edges also glow in daylight with the strip off. Test cut decides the strip.

Construction (flat-pack, customer assembled, no solvent, no paint):
  neon_script     fluorescent pink cast acrylic 3 mm (Ponoko stock "neon"/fluoro pink), one connected piece
  clear_backer    clear cast acrylic 3 mm (Pololu), arch backboard, "EST. 2026" engraved on the BACK face
  base_top        walnut 6.4 (Ponoko), 6.3 mm slot
  base_middle     walnut 3.2, same slot + hidden cable channel to the back edge
  base_bottom     walnut 3.2, solid; the strip is stuck on it inside the slot
  Bought: pink 5 V USB COB LED strip 5 mm x 0.3 m with inline switch, 4 clear glue dots, glue sachet, 4 feet.

Fixed size: the script is fitted into one fixed box, so the base, slot and strip are ONE stock size for every
order (base cut in batches); only the script and the backer change per name.

Parameters: name1, name2, year. Limits: each name 2-12 characters (letters, spaces, hyphen, apostrophe,
accents in the font); the longer line is shrunk to fit 262 mm (backer stays within the 300 mm base), and an order whose letters would fall below
26 mm cap height is rejected (about 12 script characters per line; fewer for wide letters such as M/W). The script stays one connected piece
for any name: islands (i-dots, accents, the '&') are joined by bridges to their nearest neighbour.

    python run_kits.py neon-name-sign
    python kit_neon_name_sign.py --csv orders.csv [--name nov-orders]   # columns: name1, name2 [, year, order_id]

Blender:
    blender -b --factory-startup --python blender_build.py -- --samples 64 neon-name-sign
    blender -b --factory-startup --python neon_name_sign_lit.py -- --samples 96
  (the second step keeps the studio render as _day.png, renders the evening glow as _preview.png + _lit.png and
   re-exports the GLB with the emissive pink.)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import nearest_points, unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from geom import polys  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "neon-name-sign"

# ------------------------------------------------------------------ materials
model.MATERIALS.setdefault("acrylic_neon_pink_3", dict(
    t=3.0, label="Cast acrylic, fluorescent (neon) pink 3 mm, Ponoko stock colour", render="pink_photo",
    laser=True))
# coloured Ponoko acrylic: costed at the mirror/coloured acrylic estimate ($9/sq ft), not the $5 clear rate
R.RATE_ALIAS.setdefault("acrylic_neon_pink_3", "acrylic_gold_3")

PINK, CLEAR, WAL6, WAL3 = "acrylic_neon_pink_3", "acrylic_clear_3", "walnut_6", "walnut_3"

# ------------------------------------------------------------------ parameters
NAME1, NAME2, YEAR = "Sofia", "Mateo", "2026"
FONT = "script_neon"          # geom.FONTS (Yellowtail, OFL): connected brush script, thickened into "tubes"
AMP_FONT, AMP_SCALE, AMP_FAT, AMP_GAP = "script_fine", 1.15, 0.038, 0.22   # see script_layout: the '&'
EST_FONT = "engrave_sans"     # geom.FONTS (Josefin Sans SemiBold, OFL): quiet tracked caps companion
CAP_MAX, CAP_MIN = 46.0, 26.0
BOX_W, BOX_H = 262.0, 150.0   # the script (incl. swash) is fitted into this box
FAT = 0.45                    # outward buffer: rounder "tube" strokes, kills hairlines
BRIDGE = 2.8                  # bridge width between islands (>= 2 mm web)
SWASH_H, SWASH_END = 4.5, 2.4 # visible underline swash height (middle / ends)
LINE2_INDENT = 0.30           # line 2 starts this fraction of line 1's width in
LINE_STEP = 0.98              # baseline-to-baseline distance / cap
SHEET = (305.0, 508.0)

# base / slot (fixed stock size)
TAB_W = 270.0                 # bottom edge of the backer = slot length - clearance
SLOT_L = TAB_W + 0.3
SLOT_W = 2 * 3.0 + 2 * SLOT_CLEARANCE   # pink + clear side by side
BASE_L, BASE_D, BASE_R = 300.0, 50.0, 8.0
STRIP_W, STRIP_T, STRIP_L = 5.0, 2.0, 260.0
CABLE_W = 4.5
tP, tC, t6, t3 = T(PINK), T(CLEAR), T(WAL6), T(WAL3)
Z_TOP = 2 * t3 + t6           # 12.8 mm: base height
Z_SEAT = t3 + STRIP_T         # acrylic bottoms rest on the strip
ENG = Z_TOP - Z_SEAT          # 7.6 mm of acrylic inside the slot
GAP = 0.05                    # render-only gap between the two acrylics

PRICE = 99.0
HW = 5.30                     # ESTIMATE: pink 5 V USB COB strip 5 mm x 0.3 m + switch $4.20, glue dots $0.20,
#                               wood-glue sachet $0.40, 4 bumper feet $0.30, assembly card $0.20
BOX = 5.0                     # long flat kit box (~360 x 200 x 40 mm) + card


# ------------------------------------------------------------------ script geometry
def _check_names(n1, n2):
    for n in (n1, n2):
        n = n.strip()
        if not 2 <= len(n) <= 12:
            raise ValueError(f"name '{n}': 2-12 characters")


def bridge_all(g, w=BRIDGE):
    """Join every island to the main piece with a round-ended bridge at the nearest points (MST-like).
    Islands are joined largest-first to whatever they are nearest to, so bridges stay short."""
    comps = sorted(polys(g), key=lambda p: -p.area)
    main, rest = comps[0], comps[1:]
    while rest:
        best = min(rest, key=lambda c: main.distance(c))
        p, q = nearest_points(main, best)
        d = p.distance(q)
        if d < 1e-6:
            br = p.buffer(w / 2, quad_segs=8)
        else:
            dx, dy = (q.x - p.x) / d, (q.y - p.y) / d
            br = LineString([(p.x - dx * 0.8, p.y - dy * 0.8), (q.x + dx * 0.8, q.y + dy * 0.8)]).buffer(
                w / 2, quad_segs=8)
        main = unary_union([main, best, br]).buffer(0)
        if main.geom_type != "Polygon":          # numerical sliver: take the joined body
            main = max(polys(main.buffer(0.01)), key=lambda p: p.area)
        rest.remove(best)
    return main


def _swash(x0, x1, y0):
    """Underline swash from x0 to x1, flat bottom at y0, top bowed (thicker in the middle, pointed-ish ends)."""
    n = 60
    top = []
    for i in range(n + 1):
        t = i / n
        h = SWASH_END + (SWASH_H - SWASH_END) * (1 - (2 * t - 1) ** 2)
        top.append((x0 + (x1 - x0) * t, y0 + h))
    return Polygon([(x0, y0)] + top + [(x1, y0)]).buffer(0)


def script_layout(name1=NAME1, name2=NAME2):
    """Returns dict(script=pink outline incl. tab, art=visible script, cap, lines...). Local coords: y=0 is the
    base top surface, the tab runs down to y=-ENG; the slot (tab) is centred on x = 0."""
    _check_names(name1, name2)
    l1, l2 = f"{name1.strip()} &", name2.strip()
    cap = CAP_MAX

    def line1(cap):
        # Yellowtail's own '&' is an 'Et' ligature that turns into a blot once thickened, so the ampersand is the
        # fine monoline script '&' (Sacramento) drawn up to the same tube weight: it reads like one bent tube.
        n = G.text(name1.strip(), FONT, cap, 0, 0, "left")
        a = G.text("&", AMP_FONT, cap * AMP_SCALE, 0, 0, "left").buffer(cap * AMP_FAT, quad_segs=6)
        a = affinity.translate(a, n.bounds[2] + cap * AMP_GAP - a.bounds[0], cap * 0.02)
        return unary_union([n, a])

    def build(cap):
        t1 = line1(cap)
        t2 = G.text(l2, FONT, cap, 0, 0, "left")
        w1 = t1.bounds[2] - t1.bounds[0]
        x2 = LINE2_INDENT * w1
        t2 = affinity.translate(t2, x2 - t2.bounds[0], 0)
        t1 = affinity.translate(t1, -t1.bounds[0], cap * LINE_STEP)
        g = unary_union([t1, t2])
        return g, t1, t2

    while True:
        g, t1, t2 = build(cap)
        x0, y0, x1, y1 = g.bounds
        k = min(BOX_W / (x1 - x0), (BOX_H - SWASH_H - 2.0) / (y1 - y0), 1.0)
        if k >= 0.999:
            break
        cap = cap * k
        if cap < CAP_MIN:
            raise ValueError(f"'{l1}' / '{l2}' needs a {cap:.1f} mm cap (< {CAP_MIN:.0f} mm): names too long")
    # baseline of line 2 sits on the swash; lowest descender of line 2 decides how high
    x0, y0, x1, y1 = g.bounds
    cx = (x0 + x1) / 2
    low2 = t2.bounds[1]                         # line-2 descenders (if any) hang into the swash
    base2 = SWASH_H - 1.2                       # baseline: letters fuse into the swash top
    lift = max(base2, SWASH_H * 0.5 - low2)
    g = affinity.translate(g, -cx, lift)
    t1 = affinity.translate(t1, -cx, lift)
    t2 = affinity.translate(t2, -cx, lift)
    g = g.buffer(FAT, quad_segs=6)
    g = G.drop_small_holes(g.buffer(-1.05, quad_segs=6).buffer(1.05, quad_segs=6), 4.0)   # webs >= 2.1 mm
    gx0, _, gx1, _ = g.bounds
    sw = _swash(gx0 + 6.0, gx1 - 2.0, 0.0)
    tab_x0, tab_x1 = gx0 + 14.0, gx1 - 10.0
    tab_x0, tab_x1 = max(tab_x0, -TAB_W / 2 + 4), min(tab_x1, TAB_W / 2 - 4)
    tab = box(tab_x0, -ENG, tab_x1, 0.5)
    art = bridge_all(unary_union([g, sw]))
    art = art.buffer(0.8, quad_segs=6).buffer(-0.8, quad_segs=6)   # fill cusps where letters graze the swash
    script = unary_union([art, tab]).buffer(0)
    script = G.drop_small_holes(script, 4.0)
    return dict(script=script, art=art, cap=cap, l1=l1, l2=l2, t1=t1, t2=t2, base1=lift + cap * LINE_STEP,
                base2=lift)


# ------------------------------------------------------------------ backer
EST_CAP, EST_TRACK = 6.5, 1.6       # Josefin caps, tracked out ~25 %: the quiet companion to the script
ARCH_PAD = 13.0                     # clear margin round the script inside the backer
ARCH_RISE = 0.16                    # arch rise / backer width: a shallow segmental arch, not a wavy blob
ARCH_R = 12.0                       # shoulder radius where the arch meets the straight sides
BACK_W_MAX = BASE_L - 12.0


def est_text(year):
    return G.text(f"EST. {year}", EST_FONT, EST_CAP, 0, 0, "left", tracking=EST_TRACK).buffer(0.3, quad_segs=4)


def _arch(w, hs, rise):
    """Flat-bottomed backboard: straight sides of height hs, a circular segment of `rise` on top, soft shoulders."""
    import math
    half = w / 2
    R = (half ** 2 + rise ** 2) / (2 * rise)
    cy = hs + rise - R
    n = 90
    a0 = math.asin(half / R)
    top = [(R * math.sin(-a0 + 2 * a0 * i / n), cy + R * math.cos(-a0 + 2 * a0 * i / n)) for i in range(n + 1)]
    poly = Polygon([(-half, 0)] + top + [(half, 0)]).buffer(0)
    return poly.buffer(-ARCH_R, quad_segs=12).buffer(ARCH_R, quad_segs=12).union(box(-half, 0, half, ARCH_R))


def _place_est(L, et):
    """Type system: EST. sits on line 2's baseline, left-aligned with the first letter of line 1."""
    art = L["art"]
    keep_out = art.buffer(4.0)
    ew, eh = et.bounds[2] - et.bounds[0], et.bounds[3] - et.bounds[1]
    x = L["t1"].bounds[0] + FAT + 1.0
    base2 = L["base2"]
    for y in [base2 + i * 1.0 for i in range(0, 30)]:
        if not box(x, y, x + ew, y + eh).intersects(keep_out):
            return x, y
    # short names: same baseline, set to the left of the script with one tube-gap of air
    x = art.bounds[0] - 9.0 - ew
    if x > -BACK_W_MAX / 2 + ARCH_PAD and not box(x, base2, x + ew, base2 + eh).intersects(keep_out):
        return x, base2
    # no room under line 1: tuck it after line 1 (right of the '&', above line 2)
    t1 = L["t1"]
    x, y = t1.bounds[2] + FAT + 6.0, L["base1"]
    while box(x, y, x + ew, y + eh).intersects(keep_out) and y < t1.bounds[3]:
        y += 1.0
    return x, y


def backer_layout(L, year=YEAR):
    art = L["art"]
    et = est_text(year)
    ex, ey = _place_est(L, et)
    et = affinity.translate(et, ex - et.bounds[0], ey - et.bounds[1])
    content = unary_union([art, et]).buffer(ARCH_PAD, quad_segs=8).intersection(box(-1e3, 0, 1e3, 1e3))
    cx0, _, cx1, cy1 = content.bounds
    w = min(max(2 * max(-cx0, cx1), TAB_W), BACK_W_MAX)
    if 2 * max(-cx0, cx1) > BACK_W_MAX:                      # never wider than the base: trim the side pad
        content = content.intersection(box(-w / 2, 0, w / 2, 1e3))
    rise = ARCH_RISE * w
    hs = max(cy1 - rise, 20.0)
    while not content.within(_arch(w, hs, rise)):
        hs += 1.0
    c = _arch(w, hs, rise)
    c = unary_union([c, box(-TAB_W / 2, -ENG, TAB_W / 2, 0.5)]).buffer(0)
    c = G.drop_small_holes(c, 1e9)     # no holes in the backer
    return c, et


def layout(name1=NAME1, name2=NAME2, year=YEAR):
    L = script_layout(name1, name2)
    L["backer"], L["est"] = backer_layout(L, year)
    for nm, g in (("script", L["script"]), ("backer", L["backer"])):
        b = g.bounds
        w, h = sorted((b[2] - b[0], b[3] - b[1]))
        assert w <= SHEET[0] - 6 and h <= SHEET[1] - 6, f"{nm} {w:.0f} x {h:.0f} mm exceeds the sheet"
        assert len(polys(g)) == 1, f"{nm} is not one piece"
    return L


# ------------------------------------------------------------------ base
def base_shapes():
    """Local coords: base outline 0..BASE_L x 0..BASE_D; slot centred at (BASE_L/2, SLOT_Y)."""
    out = G.rrect(BASE_L, BASE_D, BASE_R)
    sy = BASE_D / 2 - 4.0                     # slot a little behind centre: more base in front of the glow
    slot = box(BASE_L / 2 - SLOT_L / 2, sy - SLOT_W / 2, BASE_L / 2 + SLOT_L / 2, sy + SLOT_W / 2)
    # hidden cable channel in the middle layer: from the right slot end to the back edge
    cx = BASE_L / 2 + STRIP_L / 2 + 2.0
    chan = unary_union([box(cx - CABLE_W / 2, sy, cx + CABLE_W / 2, BASE_D + 1),
                        box(BASE_L / 2 + SLOT_L / 2 - 1, sy - CABLE_W / 2, cx + CABLE_W / 2, sy + CABLE_W / 2)])
    top = out.difference(slot)
    mid = out.difference(unary_union([slot, chan])).buffer(0)
    return out, top, mid, sy


# ------------------------------------------------------------------ product
TOUCH = [
    ("Cut the walnut base layers (3 per kit, one stock size) in batches; cut the pink script per order",
     "Ponoko", "Solid walnut 6.4 / 3.2 mm + fluorescent pink 3 mm in ONE Ponoko order; no engraving on Ponoko parts"),
    ("Cut + back-engrave the clear backer per order", "Pololu",
     "Contour + 'EST. year' engraving; only per-order Pololu part"),
    ("Pink COB USB strip, glue dots, glue sachet, feet", "Hardware supplier (drop-ship)", "Pre-counted bag by SKU"),
    ("Per-order files: `python kit_neon_name_sign.py --csv orders.csv` writes script + backer per order and a "
     "manifest; proof PNG to the customer", "Andrew", "~5 min per batch; an order form that writes the CSV removes it"),
    ("Pairing Ponoko pink + walnut with the Pololu backer and the bag", "Andrew (today)",
     "Remove it: move the backer to Ponoko too (Ponoko also cuts/engraves clear acrylic) so ONE vendor packs the kit"),
    ("Glue the 3 base layers (once, 1 h), stick the strip, stand the two acrylics, 4 glue dots", "Customer",
     "~15 min + glue time; printed card"),
    ("First article: slot fit with real kerf, strip height, glow reach to the top of line 1, pink vs white LED",
     "Andrew (once)", "Fold into the batched test-cut order"),
]


def notes_head(L):
    return f"""Round 15 kit #198, built from the WRITTEN concept (no concept image, no Codex): the script is `geom.FONTS["script_neon"]` (Yellowtail, OFL) thickened {FAT} mm into rounded "tubes", the ampersand is the monoline `script_fine` "&" drawn up to the same tube weight, and "EST. year" is `engrave_sans` (Josefin Sans SemiBold) tracked caps set on line 2's baseline, left-aligned with line 1. The clear backer is a shallow segmental arch with soft shoulders (not a wavy offset blob); every island (i-dot, '&', separate letters) is joined to its nearest neighbour by a {BRIDGE} mm round-ended bridge, so the script is ONE connected piece for any name (also the light path). Cap height {L['cap']:.1f} mm for "{L['l1']} / {L['l2']}".

**Be honest about the glow.** Fluorescent pink acrylic glows at its cut edges because its dye re-emits light that is trapped inside the sheet (it does this a little even in daylight). The script's bottom is a neon underline swash with a 7.6 mm tab that stands 7.6 mm deep in the base slot directly ON a pink 5 V COB LED strip, so the light enters the swash edge and runs up into the letters through the joins; the clear backer stands on the same strip and its back-engraved "EST. year" glows, as does its top contour edge. Result in a dim room: pink outline glow brightest along the swash and line 2, fading toward the top of line 1. It is NOT a solid glowing tube like real neon or LED flex-neon; listings must say "neon-look edge glow". Render: the evening `_preview.png` shows that edge glow (the studio daylight render is `_day.png`).

**Vendor split.** Ponoko: fluorescent pink 3 mm (Pololu has no coloured acrylic) and the solid walnut base layers (Pololu has no hardwood), in one Ponoko order. Pololu: the clear 3 mm backer with the back-face engraving (clear acrylic + engraving is Pololu stock and keeps the per-order engraving local). Option to remove a touch point: let Ponoko cut the backer too (one vendor); costing below uses Pololu rates for every laser part (costing.py has no Ponoko rate table), so the walnut and pink lines are ESTIMATES.

**Customer uploads / order fields:** name1, name2 (2-12 characters each), year. Nothing else. Limit: line "name1 &" and line "name2" must fit 262 mm at >= {CAP_MIN:.0f} mm cap (about 12 script characters per line; fewer for wide letters such as M/W); longer names are rejected by the generator.

**Hardware choice for Andrew:** pink COB strip (cohesive pink glow, backer edge pink too) vs a cool-white COB strip (excites the dye just as well; the backer engraving then glows white). Default: pink."""


@product
def neon_name_sign(name1=NAME1, name2=NAME2, year=YEAR):
    L = layout(name1, name2, year)
    out, top, mid, sy = base_shapes()
    bx0, by0 = -BASE_L / 2, -sy                  # world origin = slot centre line
    # acrylics: pink in front (y from -tP to 0), clear behind (0..tC)
    y_mid = 0.0
    sx0 = L["script"].bounds[0]
    bk0 = L["backer"].bounds[0]
    parts = [
        Part("neon_script", PINK, affinity.translate(L["script"], -sx0, 0),
             poses=[upright(sx0, y_mid - GAP / 2, Z_TOP)],
             note="Fluorescent pink 3 mm. ONE piece. The bottom tab stands in the slot on the LED strip; "
                  "leave the laser-cut edges as cut (they are what glows)"),
        Part("clear_backer", CLEAR, affinity.translate(L["backer"], -bk0, 0),
             engrave=affinity.translate(L["est"], -bk0, 0), engrave_face="bottom",
             poses=[upright(bk0, y_mid + GAP / 2 + tC, Z_TOP)],
             note="Clear 3 mm, engrave the BACK face (mirrored file) so 'EST.' glows when edge-lit; peel film"),
        Part("base_top", WAL6, top, poses=[flat(bx0, by0, 2 * t3)],
             note="Walnut 6.4, slot for both acrylics. Best face up"),
        Part("base_middle", WAL3, mid, poses=[flat(bx0, by0, t3)],
             note="Walnut 3.2, slot + hidden cable channel to the back edge"),
        Part("base_bottom", WAL3, out, poses=[flat(bx0, by0, 0.0)],
             note="Walnut 3.2, solid; the LED strip is stuck on it inside the slot"),
    ]
    comps = [
        Component("led_strip", "box", (STRIP_L, STRIP_W, STRIP_T), "cream",
                  [Pose((-STRIP_L / 2, -STRIP_W / 2, t3))]),
        Component("usb_cable", "cyl", (1.5, 45.0), "rubber",
                  [Pose((STRIP_L / 2 + 2.0, BASE_D - sy - 6.0, t3 + 1.6), (-90, 0, 0))]),
    ]
    bw = L["backer"].bounds
    H_all = Z_TOP + bw[3]
    size_in = f"{BASE_L / 25.4:.1f} x {BASE_D / 25.4:.1f} x {H_all / 25.4:.1f} in"
    summary = (f"Neon-look name sign, {BASE_L:.0f} x {BASE_D:.0f} x {H_all:.0f} mm overall ({size_in}). "
               f"\"{L['l1']} {L['l2']}\" in flowing script ({L['cap']:.0f} mm caps) cut as one piece from "
               f"fluorescent pink 3 mm acrylic with a neon underline, standing in front of a clear acrylic "
               f"arch backboard engraved \"EST. {year}\". Both stand in a slim {Z_TOP:.0f} mm "
               f"walnut base on a pink USB LED strip, so the pink edges glow like neon in the evening.")
    prod = Product(
        SLUG, "Neon-Look Name Sign", PRICE, "family", summary, parts, components=comps,
        priority=1, camera="front_3q", stand="table",
        hardware=[
            f"1 x pink 5 V USB COB LED strip, {STRIP_W:.0f} mm wide, adhesive-backed, cut to {STRIP_L / 10:.0f} cm, "
            "1.5 m round USB cable max 3 mm dia with inline on/off switch (any USB phone charger powers it)",
            "4 x clear removable glue dots, 10 mm (hold the script against the backer)",
            "1 x wood glue sachet, 10 ml (base layers)",
            "4 x self-adhesive clear bumper feet, 8 mm",
        ],
        assembly=[
            "Peel the protective film off both sides of the pink script and the clear backer. Handle them by the edges.",
            "Glue the base: bottom layer (thin, solid), then the middle layer (slot + cable channel, channel toward the "
            "back), then the top layer (slot only, best face up). Line up the slots, wipe any glue out of the slot, "
            "weigh it down flat for 1 hour. Stick the 4 feet underneath.",
            "Peel the LED strip backing and press it into the bottom of the slot, lit side up, starting at the left "
            "end; lead the cable along the hidden channel and out of the back.",
            "Stand the clear backer in the slot first, at the BACK of the slot (engraved side away from you).",
            "Put 4 glue dots on the back of the pink script (on the swash and three letters high up) and stand it in "
            "the front half of the slot, pressing it against the backer.",
            "Plug into a USB charger, switch on and dim the lights: the pink edges glow like neon.",
        ],
        sample_text=f"{L['l1']} {L['l2']} / EST. {year}",
        personalization="Two first names (2-12 characters each, script) and the year (EST. ####). Names that would "
                        f"need less than {CAP_MIN:.0f} mm letters are rejected (about 12 characters per line).",
    )
    prod._hw_cost = HW
    market = ("custom neon-look / LED name signs sell for about $59-99 on Etsy (LED flex-neon on acrylic, "
              "or edge-lit acrylic on a wood base); $99 is the top of that band")
    prod = XA.finish(prod, PRICE, notes_head(L), TOUCH, box=BOX, market=market,
                     hw_note=f"(pink COB strip + switch, glue dots, glue, feet) ")
    p50 = XA.price_for(prod, 0.5, 10, BOX)
    rows = {p.name: v for _, v, _, p in R._part_rows(prod)}
    base = sum(v for k, v in rows.items() if k.startswith("base_"))
    prod.process_notes += (
        f"\n**Price decision (FLAG FOR ANDREW).** ${PRICE:.0f} is the top of the $59-99 neon-look band; 50% at the "
        f"costing.py rates would need ${p50:.0f}. The cost is CUT LENGTH at the estimated $/inch rates: the script "
        f"outline alone is {L['script'].boundary.length / 1000:.1f} m of cut (${rows['neon_script']:.2f}), the "
        f"backer ${rows['clear_backer']:.2f}, the 3-layer base ${base:.2f}. Material already cut: base shrunk to "
        f"{BASE_L:.0f} x {BASE_D:.0f} mm, middle layer 3.2 mm instead of 6.4 (saves ~$5.40), no engraving except "
        f"'EST.', no standoffs/screws. Rejected: a 2-layer base (~41% margin) leaves only 4.4 mm of acrylic in the "
        f"slot, so the sign leans and wobbles; a smaller script (36 mm caps) saves ~$3 but reads as a desk toy. "
        f"The real lever is a machine-time quote: Ponoko prices by laser time, not $/inch, and the base is ONE "
        f"stock part that can be cut 20-up. Get a Ponoko quote for 10 kits before listing.\n"
        f"\nPrice for 50% at batch 10: ${p50:.0f}. Test cut: slot fit (6.3 mm for two 3 mm "
                           f"sheets with real thickness variance), glow reach to the top of line 1, pink vs white "
                           f"strip, glue-dot hold.\n")
    return prod


# ------------------------------------------------------------------ CSV batch
def run_batch(csv_path, batch_name=None):
    import csv as _csv
    batch_name = batch_name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(R.PROD_DIR, SLUG, "batch", batch_name)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        n1, n2, yr = r.get("name1", ""), r.get("name2", ""), r.get("year", "") or YEAR
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        rec = {"row": i, "order_id": oid, "name1": n1, "name2": n2, "year": yr, "cap_mm": "", "files": "",
               "status": ""}
        try:
            L = layout(n1, n2, yr)
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        base = f"{oid}_{R.tag(n1)}-{R.tag(n2)}"
        sx0, bk0 = L["script"].bounds[0], L["backer"].bounds[0]
        sp = Part("neon_script", PINK, affinity.translate(L["script"], -sx0, 0))
        bp = Part("clear_backer", CLEAR, affinity.translate(L["backer"], -bk0, 0),
                  engrave=affinity.translate(L["est"], -bk0, 0), engrave_face="bottom")
        R.write_part_files(sp, out, base + "__neon_script", f"{SLUG} - script - {n1} & {n2} - "
                           f"{model.MATERIALS[PINK]['label']}")
        R.write_part_files(bp, out, base + "__clear_backer__engrave-back-MIRRORED",
                           f"{SLUG} - backer - {n1} & {n2} - EST. {yr} - {model.MATERIALS[CLEAR]['label']}")
        from export import min_web
        web = min(min_web(sp.shape), min_web(bp.shape))
        rec.update(cap_mm=f"{L['cap']:.1f}", files=base + "__neon_script.svg; " + base + "__clear_backer...svg",
                   status=("CHECK: thin web" if web < 2.0 else
                           "OK" if L["cap"] >= 30 else "CHECK: small letters, review proof"))
        man.append(rec)
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = _csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
        f.write("\n# base layers + LED strip are one stock size for every order: cut them in batches "
                "from 06_Production_Files/neon-name-sign/.\n")
    return out, man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Neon-look name sign: per-order script + backer files")
    ap.add_argument("--csv", required=True, help="columns name1, name2 [, year, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:8]:9} {m['name1']:>12} & {m['name2']:12} cap {m['cap_mm']:>5}  {m['files']}")
    print("->", out)
    sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
