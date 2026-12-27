"""Advanced flat-pack kit: crossed hockey sticks and puck trophy on a walnut rink base.

Concept: 09_Ideabook/concepts/round5/38-hockey.png (round5/PROMPT.md concept 38).

Two crossed layered hockey sticks (walnut face with tape windows / maple tape layer with
engraved wrap lines / walnut core) stand in a laminated walnut base shaped like a rink with
rounded corners. Each stick's heel tab drops into a deck slot between two walnut posts and is
pinned through with a brass dowel. The sticks cross face to face (front stick = blade left)
and are located there by a hidden brass dowel. A 4-layer gloss-black acrylic puck with an
engraved year stands on the centre-ice circle; its two middle discs have a tab into the deck.
A maple plate on the front of the base carries the plate text.

All engraving is on the TOP face of each part (no mirrored files).

Upright 2D frame: x across (0 = centre), y up, y = 0 = deck top. World: front faces -Y.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ------------------------------------------------------------------ extra material
# Same definition as kit_controller_trophy.py (setdefault: whichever module loads first wins).
model.MATERIALS.setdefault("acrylic_black_6", dict(
    t=6.0, label='Cast acrylic, gloss black 6 mm (1/4")', render="black_metal", laser=True))

tW3, tW6, tM3, tB6 = T("walnut_3"), T("walnut_6"), T("maple_3"), T("acrylic_black_6")
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "ICE HAWKS — LEAGUE CHAMPIONS 2026"
PUCK_YEAR = "2026"

# ------------------------------------------------------------------ key dimensions (mm)
BASE_L, BASE_D, BASE_R = 320.0, 140.0, 45.0      # rink: 200 x 85 ft at 1.6 mm/ft, 28 ft corners
BASE_YC = -10.0                                  # rink centre line (world y)
BASE_LAYERS = [("base_solid", "walnut_6"), ("base_solid", "walnut_6"), ("base_solid", "walnut_6"),
               ("base_stripe", "maple_3"), ("base_slotted", "walnut_6"), ("base_deck", "walnut_6")]
BASE_Z = []
_z = 0.0
for _n, _m in BASE_LAYERS:
    BASE_Z.append(_z)
    _z += T(_m)
ZD = _z                                          # deck top, 35.2 mm
TENON = tW6 + tW6 - 0.4                          # tabs reach through deck + slotted layer

# sticks (left stick = blade on the left = FRONT stick; right stick is its mirror, behind)
ANG = math.radians(32.0)                         # shaft lean from vertical
U = (math.sin(ANG), math.cos(ANG))               # shaft direction (up and inwards)
N = (math.cos(ANG), -math.sin(ANG))              # shaft normal
SHAFT_W = 25.0
P0 = (-52.0, 26.0)                               # shaft centre line start (left stick, near heel)
SHAFT_L = 300.0
BLADE_Y0, BLADE_H = 18.0, 34.0                   # blade bottom above the deck, blade height
TOE_X = -146.0
TX = -52.0                                       # heel tab / post centre x (left stick)
TAB_W = 20.0
POST_W, POST_H = 26.0, 46.0
PIN_Y = 33.0                                     # post pin height above the deck
STICK_T = tW3 + tM3 + tW6                        # 12.8 mm per stick

# depth planes (world y): front stick [-12.8, 0], rear stick [0, 12.8]
Y_FRONT_STICK_BACK = 0.0
Y_REAR_STICK_BACK = STICK_T

# puck
PUCK_R = 38.0
PUCK_N = 4
PUCK_Y_BACK = -14.5                              # just in front of the front stick
PUCK_TAB_W = 20.0


def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def mirror_x(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def largest(g):
    return max(G.polys(g), key=lambda p: p.area)


def along(s, d=0.0):
    """Point on the left stick's shaft: s along the centre line, d across (+ = toward N)."""
    return (P0[0] + U[0] * s + N[0] * d, P0[1] + U[1] * s + N[1] * d)


# ------------------------------------------------------------------ stick outline (left)
def stick_outline():
    hw = SHAFT_W / 2
    shaft = Polygon([along(-40, -hw), along(-40, hw), along(SHAFT_L, hw), along(SHAFT_L, -hw)])
    # blade: bottom edge rises slightly to the toe, rounded toe, top edge a gentle curve
    pts = []
    for i in range(21):
        u = i / 20
        x = TX + 14 - u * (TX + 14 - TOE_X)
        pts.append((x, BLADE_Y0 + 5.0 * u * u))
    top = []
    for i in range(21):
        u = i / 20
        x = TOE_X + u * (TX + 4 - TOE_X)
        top.append((x, BLADE_Y0 + BLADE_H + 3.0 * (1 - u) ** 2 - 1.0 * u))
    blade = Polygon(pts + top)
    blade = blade.buffer(-8, quad_segs=10).buffer(8, quad_segs=10)       # round the toe
    g = unary_union([shaft, blade, G.rect(30, 18, TX - 12, BLADE_Y0)])
    g = g.intersection(box(-400, BLADE_Y0, 400, 600))                    # flat heel bottom
    g = g.buffer(12, quad_segs=10).buffer(-12, quad_segs=10)             # throat fillet
    g = g.buffer(-1.5, quad_segs=8).buffer(1.5, quad_segs=8)
    g = g.intersection(box(-400, BLADE_Y0, 400, 600))
    # square-ish butt end with small radius
    end = Polygon([along(SHAFT_L - 0.01, -40), along(SHAFT_L - 0.01, 40), along(SHAFT_L + 40, 40),
                   along(SHAFT_L + 40, -40)])
    g = g.difference(end)
    tab = G.rect(TAB_W, BLADE_Y0 + TENON + 2.0, TX - TAB_W / 2, -TENON)
    return largest(unary_union([g, tab]))


OUT = stick_outline()
CROSS_S = (0 - P0[0]) / U[0]                       # shaft parameter where x = 0
CROSS_Y = P0[1] + U[1] * CROSS_S                   # crossing height
STICK_TOP = OUT.bounds[3]

PIN_HOLE = G.circle(TX, PIN_Y, 1.5, 32)            # 3 mm post pin (press-fit, kerf tightens it)
CROSS_HOLE = G.circle(0.0, CROSS_Y, 1.5, 32)       # hidden 3 mm alignment dowel


def tape_windows():
    inner = OUT.buffer(-2.6, quad_segs=8)
    blade_win = inner.intersection(box(TOE_X - 10, BLADE_Y0, TX - POST_W / 2 - 5, BLADE_Y0 + 60))
    blade_win = blade_win.buffer(-1.0, quad_segs=6).buffer(1.0, quad_segs=6)
    k0, k1 = SHAFT_L - 62.0, SHAFT_L - 3.0
    knob = Polygon([along(k0, -20), along(k0, 20), along(k1, 20), along(k1, -20)])
    knob_win = inner.intersection(knob)
    return unary_union([largest(blade_win), largest(knob_win)])


WIN = tape_windows()


def wrap_lines():
    """Tape-wrap separation lines on the maple layer, seen through the windows."""
    lines = []
    x = TX - POST_W / 2 - 5 - 11.0
    while x > TOE_X:
        lines.append(G.line_rect(x, 0, x, 80, 1.1))
        x -= 11.0
    s = SHAFT_L - 62.0 + 12.0
    while s < SHAFT_L - 5:
        lines.append(LineString([along(s, -20), along(s, 20)]).buffer(0.55, cap_style="flat"))
        s += 12.0
    # thin outline of the tape just inside the window edge (reads as the tape edge)
    edge = WIN.buffer(0.8).difference(WIN.buffer(-0.2))
    return unary_union(lines).intersection(WIN.buffer(0.6)).union(edge).intersection(OUT.buffer(-0.4))


# ------------------------------------------------------------------ stick parts
def stick_parts():
    parts = []
    # front (left) stick: face [-12.8,-9.6], tape [-9.6,-6.4], core [-6.4,0]
    yb = Y_FRONT_STICK_BACK
    parts.append(Part(
        "stick_left_face", "walnut_3", OUT.difference(unary_union([WIN, PIN_HOLE])),
        poses=[upright(0, yb - tW6 - tM3, ZD)],
        note="Front stick (blade left), front layer. The two windows show the maple tape layer."))
    parts.append(Part(
        "stick_left_tape", "maple_3", OUT.difference(PIN_HOLE), engrave=wrap_lines(),
        poses=[upright(0, yb - tW6, ZD)],
        note="Front stick, middle layer: maple 'tape' with engraved wrap lines (engraved face to the front)."))
    parts.append(Part(
        "stick_left_core", "walnut_6", OUT.difference(unary_union([PIN_HOLE, CROSS_HOLE])),
        poses=[upright(0, yb, ZD)],
        note="Front stick, back layer: walnut core with the heel tab and the hidden crossing-dowel hole."))
    # rear (right) stick = mirror image: face [0,3.2], tape [3.2,6.4], core [6.4,12.8]
    yb = Y_REAR_STICK_BACK
    m = mirror_x
    parts.append(Part(
        "stick_right_face", "walnut_3", m(OUT.difference(unary_union([WIN, PIN_HOLE]))).difference(CROSS_HOLE),
        poses=[upright(0, yb - tW6 - tM3, ZD)],
        note="Rear stick (blade right), front layer, with the crossing-dowel hole (hidden behind the front stick)."))
    parts.append(Part(
        "stick_right_tape", "maple_3", m(OUT.difference(PIN_HOLE)).difference(CROSS_HOLE),
        engrave=m(wrap_lines()),
        poses=[upright(0, yb - tW6, ZD)],
        note="Rear stick, middle layer: maple tape with engraved wrap lines (engraved face to the front)."))
    parts.append(Part(
        "stick_right_core", "walnut_6", m(OUT.difference(PIN_HOLE)),
        poses=[upright(0, yb, ZD)],
        note="Rear stick, back layer: walnut core with the heel tab."))
    return parts


# ------------------------------------------------------------------ posts
def post_shape(cx):
    body = G.rrect(POST_W, POST_H + 6, 5.0, cx - POST_W / 2, -6).intersection(box(-400, 0, 400, 400))
    ten = G.rect(TAB_W, TENON, cx - TAB_W / 2, -TENON)
    return unary_union([body, ten]).difference(G.circle(cx, PIN_Y, 1.5, 32))


def post_parts():
    left, right = post_shape(TX), post_shape(-TX)
    f0 = Y_FRONT_STICK_BACK - STICK_T            # front face of the front stick
    r0 = Y_REAR_STICK_BACK - STICK_T             # front face of the rear stick
    return [Part(
        "heel_post", "walnut_6", left,
        poses=[upright(0, f0, ZD), upright(0, Y_FRONT_STICK_BACK + tW6, ZD),
               upright(-2 * TX, r0, ZD), upright(-2 * TX, Y_REAR_STICK_BACK + tW6, ZD)],
        note="4 identical posts: one in front of and one behind each stick heel. A brass dowel goes "
             "through post, stick and post.")]


# ------------------------------------------------------------------ puck
def puck_parts():
    cy = PUCK_R
    disc = G.circle(0, cy, PUCK_R, 160)
    tab = G.rect(PUCK_TAB_W, TENON + 4.0, -PUCK_TAB_W / 2, -TENON)
    mid = unary_union([disc, tab])
    year = G.text(PUCK_YEAR, "sans_bold", 15.0, 0, cy - 7.5, "center", 1.0, 50)
    ring = G.ring(G.circle(0, cy, PUCK_R - 3.0, 160), G.circle(0, cy, PUCK_R - 4.0, 160))
    y = PUCK_Y_BACK
    ys = [y - (i + 1) * tB6 + tB6 for i in range(PUCK_N)]   # back face of each disc, back to front
    return [
        Part("puck_disc_mid", "acrylic_black_6", mid,
             poses=[upright(0, ys[1], ZD), upright(0, ys[2], ZD)],
             note="2 middle puck discs with the tab that stands in the deck slot."),
        Part("puck_disc_back", "acrylic_black_6", disc, poses=[upright(0, ys[0], ZD)],
             note="Rear puck disc (plain)."),
        Part("puck_disc_front", "acrylic_black_6", disc, engrave=unary_union([year, ring]),
             engrave_render="eng_frost", poses=[upright(0, ys[3], ZD)],
             note="Front puck disc: engraved year and rim ring (engraving frosts white on black)."),
    ]


PUCK_Y_FRONT = PUCK_Y_BACK - PUCK_N * tB6


# ------------------------------------------------------------------ base
def rink(inset=0.0):
    return G.rrect(BASE_L - 2 * inset, BASE_D - 2 * inset, max(BASE_R - inset, 1.0),
                   -BASE_L / 2 + inset, BASE_YC - BASE_D / 2 + inset, res=24)


def slots():
    s = []
    for cx, y0 in ((TX, Y_FRONT_STICK_BACK - STICK_T - tW6), (-TX, Y_REAR_STICK_BACK - STICK_T - tW6)):
        w, d = TAB_W + SC, STICK_T + 2 * tW6 + SC
        s.append(G.rect(w, d, cx - w / 2, y0 - SC / 2))
    w, d = PUCK_TAB_W + SC, 2 * tB6 + SC
    s.append(G.rect(w, d, -w / 2, PUCK_Y_BACK - 3 * tB6 - SC / 2))
    return unary_union(s)


def rink_markings():
    lw = 1.2
    o = []
    # boards line, goal lines, blue lines, red centre line
    o.append(rink(5.0).difference(rink(5.0 + lw)))
    y0, y1 = BASE_YC - BASE_D / 2 + 6, BASE_YC + BASE_D / 2 - 6
    gx = BASE_L / 2 - 11 * 1.6
    for s in (-1, 1):
        o.append(G.line_rect(s * gx, y0, s * gx, y1, lw))
        o.append(G.line_rect(s * 40.0, y0, s * 40.0, y1, 2.4))
    o.append(G.line_rect(0, y0, 0, y1, 2.4).difference(G.circle(0, BASE_YC, 24.0 + 1.5, 96)))
    # centre-ice circle + dot
    o.append(G.ring(G.circle(0, BASE_YC, 24.0, 128), G.circle(0, BASE_YC, 24.0 - lw, 128)))
    o.append(G.circle(0, BASE_YC, 2.2, 32))
    # end-zone faceoff circles with dots and hash marks, neutral-zone dots, goal creases
    for s in (-1, 1):
        for dy in (-35.0, 35.0):
            cx, cy = s * (BASE_L / 2 - 31 * 1.6), BASE_YC + dy
            o.append(G.ring(G.circle(cx, cy, 24.0, 128), G.circle(cx, cy, 24.0 - lw, 128)))
            o.append(G.circle(cx, cy, 2.4, 32))
            for hx in (-3.5, 3.5):
                o.append(G.line_rect(cx + hx, cy + 24.0, cx + hx, cy + 27.0, 0.9))
                o.append(G.line_rect(cx + hx, cy - 24.0, cx + hx, cy - 27.0, 0.9))
            o.append(G.circle(s * 50.0, cy, 2.0, 32))
        lo, hi = (s * gx - 12, s * gx) if s > 0 else (s * gx, s * gx + 12)
        crease = G.circle(s * gx, BASE_YC, 9.6, 64).intersection(box(lo, -400, hi, 400))
        o.append(crease.difference(crease.buffer(-lw)))
    g = unary_union(o)
    keep = rink(1.5).difference(slots().buffer(1.8, join_style="mitre"))
    return g.intersection(keep)


def base_parts():
    outer = rink()
    sl = slots()
    parts = [
        Part("base_solid", "walnut_6", outer,
             poses=[flat(0, 0, BASE_Z[i]) for i in range(3)],
             note="Base layers 1-3 (same part). Glue up with the stripe and slotted layers."),
        Part("base_stripe", "maple_3", outer, poses=[flat(0, 0, BASE_Z[3])],
             note="Base layer 4: maple accent stripe."),
        Part("base_slotted", "walnut_6", outer.difference(sl), poses=[flat(0, 0, BASE_Z[4])],
             note="Base layer 5: same three slots as the deck; the tabs bottom out on the maple stripe."),
        Part("base_deck", "walnut_6", outer.difference(sl), engrave=rink_markings(),
             poses=[flat(0, 0, BASE_Z[5])],
             note="Top deck: engraved rink markings (centre-ice circle, faceoff circles, blue / red / goal "
                  "lines, creases) and the three slots (2 stick heels + posts, 1 puck)."),
    ]
    return parts


PLATE_W, PLATE_H = 212.0, 24.0
PLATE_Z0 = 5.6
PLATE_PIN_X = PLATE_W / 2 - 8.0
PLATE_PIN_Z = 16.0 - PLATE_Z0                     # pins land in base layer 3 (12.8-19.2)


def plate_part(text=PLATE_TEXT):
    holes = unary_union([G.circle(PLATE_W / 2 + s * PLATE_PIN_X, PLATE_PIN_Z, 0.8, 24) for s in (-1, 1)])
    shape = G.rrect(PLATE_W, PLATE_H, 2.0).difference(holes)
    txt = G.text(text, "sans_bold", 8.0, PLATE_W / 2, PLATE_H / 2 - 4.0, "center", 0.3, PLATE_W - 34)
    border = G.border_line(PLATE_W, PLATE_H, 2.2, 0.5, r=1.0)
    eng = unary_union([txt, border]).intersection(shape.buffer(-0.3))
    return Part("name_plate", "maple_3", shape, engrave=eng,
                poses=[upright(-PLATE_W / 2, BASE_YC - BASE_D / 2, PLATE_Z0)],
                note="Maple name plate on the straight front of the base. Two brass escutcheon pins "
                     "go through its holes into the walnut.")


# ------------------------------------------------------------------ components
def components():
    comps = []
    y_post_front = {TX: Y_FRONT_STICK_BACK - STICK_T - tW6, -TX: Y_REAR_STICK_BACK - STICK_T - tW6}
    # cyl extrudes along local +Z; rot (90,0,0) points it to -Y, so loc = the pin's back end
    plen = STICK_T + 2 * tW6 - 0.6
    comps.append(Component("post_dowel", "cyl", (1.5, plen), "brass",
                           [Pose((cx, y_post_front[cx] + plen + 0.6, ZD + PIN_Y), (90, 0, 0))
                            for cx in (TX, -TX)]))
    comps.append(Component("cross_dowel", "cyl", (1.5, 12.0), "brass",
                           [Pose((0, 6.2, ZD + CROSS_Y), (90, 0, 0))]))
    py = BASE_YC - BASE_D / 2 - tM3
    comps.append(Component("plate_pin_head", "cyl", (1.6, 0.9), "brass",
                           [Pose((s * PLATE_PIN_X, py, PLATE_Z0 + PLATE_PIN_Z), (90, 0, 0)) for s in (-1, 1)]))
    comps.append(Component("felt_bumper", "cyl", (6.0, 1.0), "rubber",
                           [Pose((sx * (BASE_L / 2 - 30), BASE_YC + sy * (BASE_D / 2 - 22), -1.0))
                            for sx in (-1, 1) for sy in (-1, 1)]))
    return comps


FULFILMENT = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all laser parts (4 sheet types: walnut 3 / 6 mm, maple 3 mm, black acrylic 6 mm) | Fabricator (e.g. Pololu) | Send the `.svg` files. All engraving is on the top face (no flipping). Parts come off the laser finished: no sanding, stain or paint. Acrylic film stays on for shipping. |
| Pack the parts + hardware bag + QR assembly card | Fabricator | Flat box about 360 x 180 x 60 mm. |
| Brass dowels, escutcheon pins, felt bumpers, glue | Hardware supplier (drop-ship) or stocked by the fabricator | Catalog items: 3 x 25 mm brass (or stainless) dowel pins x2, 3 x 12 mm dowel pin x1, #18 x 1/2 in brass escutcheon pins x2 (+1 spare), 12 mm felt bumpers x4, 20 ml wood glue, 2 g CA gel. |
| Glue the stick layers, the base layers and the puck; assemble | Customer | About 40 min + 1 h clamp time. |
| Personalisation (plate text, puck year) | Andrew | Edit `PLATE_TEXT` / `PUCK_YEAR` in `kit_hockey_trophy.py` (or pass them to `hockey_trophy(plate_text=..., puck_year=...)`), run `python run_kits.py hockey-trophy` (~5 s) and send the new `name_plate` and `puck_disc_front` files. |
| Test cut of the slot fits (heel tabs, post tenons, puck tab) and the 3 mm dowel holes | Andrew, once | One-time check on the fabricator's machine; adjust SLOT_CLEARANCE / hole radius if needed. |

Still needs Andrew's hands: (1) the per-order text edit + file send (idea: a web order form that writes the two strings into the generator and emails the two personalised SVGs to the fabricator automatically; everything else is a stock, pre-cut kit the fabricator can batch); (2) the one-time test cut (idea: have the fabricator cut a tolerance comb + one heel post and one puck disc as the first paid job).

Optional finish recipe (customer, after gluing, not done by us or the fabricator): wipe one thin coat of Danish oil or beeswax paste on the walnut, wait 10 min, wipe off. Keep oil off the maple tape and plate so the engraving stays crisp.
"""


@product
def hockey_trophy(plate_text=PLATE_TEXT, puck_year=PUCK_YEAR):
    global PUCK_YEAR
    _year, PUCK_YEAR = PUCK_YEAR, puck_year
    try:
        parts = stick_parts() + post_parts() + puck_parts() + base_parts() + [plate_part(plate_text)]
    finally:
        PUCK_YEAR = _year
    total_h = ZD + STICK_TOP
    total_w = max(BASE_L, -2 * OUT.bounds[0])
    summary = (f"Crossed hockey sticks and puck trophy, {total_w:.0f} mm wide x {BASE_D:.0f} mm deep x "
               f"{total_h:.0f} mm tall ({total_w / 25.4:.1f} x {BASE_D / 25.4:.1f} x {total_h / 25.4:.1f} in). "
               f"Two crossed layered sticks (walnut with maple tape-wrap windows and engraved wrap lines) "
               f"pinned in walnut heel posts; a {2 * PUCK_R:.0f} mm gloss-black acrylic puck engraved "
               f"{puck_year}; a laminated walnut/maple rink base ({BASE_L:.0f} x {BASE_D:.0f} x {ZD:.0f} mm, "
               f"rounded rink corners) with engraved centre-ice circle and rink lines; maple plate: "
               f"{plate_text}.")
    return Product(
        "hockey-trophy", "Hockey Stick & Puck Trophy (League Champions)", 119, "award", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            "2 x dowel pin 3 mm dia x 25 mm, brass (or stainless), press-fit: heel posts",
            "1 x dowel pin 3 mm dia x 12 mm (hidden): locates the stick crossing",
            "2 x brass escutcheon pin #18 x 1/2 in (round head): name plate (+1 spare)",
            "4 x self-adhesive felt bumper 12 mm dia (under the base)",
            "Wood glue (Titebond II), about 20 ml: stick layers, base layers, plate",
            "Medium CA gel, 2 g: puck discs and the stick crossing",
        ],
        assembly=[
            "Pop all parts out of the sheets. Peel the masking film off the 4 black puck discs.",
            "Base: glue the 6 base layers bottom up: the 3 plain walnut layers, the maple stripe, the walnut "
            "layer with 3 slots, then the engraved deck (slots lined up; push a heel post tenon through both "
            "slotted layers while the glue is wet to align them, then pull it out). Weigh the base down flat "
            "for 1 hour. Stick the 4 felt bumpers underneath.",
            "Left stick (blade to the left): glue the maple tape layer on the front of the walnut core, "
            "engraved wrap lines facing out, then glue the walnut face layer on top so the maple shows "
            "through its two windows. Line up the outlines and the heel holes. Clamp 30 min.",
            "Right stick: the same with the three right-stick layers.",
            "Stand the right stick in the right-hand slot (heel tab down, blade to the right) with a heel post "
            "in front of it and one behind it. Push a 25 mm brass dowel through post, stick and post.",
            "Put the 12 mm hidden dowel into the hole on the front of the right stick shaft (where the two "
            "sticks will cross), a drop of CA round it, and lower the left stick into the left slot in front "
            "of it so the dowel enters the hole in the back of the left stick. Add its two posts and the "
            "second 25 mm dowel.",
            "Puck: glue the 4 black discs into a stack with small dots of CA: plain disc at the back, the two "
            "tabbed discs in the middle, the engraved year disc at the front, tabs lined up. Stand it in the "
            "slot on the centre-ice circle.",
            "Name plate: glue it centred on the straight front of the base, 5.6 mm up from the bottom, then tap "
            "the two brass escutcheon pins through its holes into the walnut (pre-pierce with the spare pin).",
        ],
        sample_text=f"{plate_text} / puck: {puck_year}",
        personalization="Plate: team + title + year, one line (up to ~36 characters; shrinks to fit). "
                        "Puck: year or a short number (up to 4 characters).",
        process_notes=(
            "Price $119 is a guess at retail for a 13 in layered walnut kit with an acrylic puck; it needs a "
            "costing pass. Every part fits a 305 x 508 mm (12 x 20 in) sheet; the largest are the base layers "
            f"({BASE_L:.0f} x {BASE_D:.0f} mm, so 2 per sheet) and the stick layers "
            f"(about {OUT.bounds[2] - OUT.bounds[0]:.0f} x {OUT.bounds[3] - OUT.bounds[1]:.0f} mm). "
            "The concept's light tape-wrap bands are made as windows in the walnut face layer over a maple "
            "layer with engraved wrap lines, so the colour comes from the wood, not paint. The sticks cross "
            "face to face (front stick = blade left) instead of a half-lap, located by a hidden 3 mm dowel. "
            "Rink markings are engraved on the walnut deck (they read darker, not light like the concept's "
            "inlaid lines; a maple-veneer inlay would match the picture but adds a glued part). "
            "The concept's finger-joint-look base sides are left out; the base is a plain glued lamination "
            "with a maple stripe. All engraving is on the top face. Black acrylic definition copied from "
            "kit_controller_trophy.py." + FULFILMENT),
    )
