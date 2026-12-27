"""Advanced flat-pack kit: large layered pickleball-paddle trophy with a flat-pack acrylic ball.

Concept: 09_Ideabook/concepts/round3/12-pickleball.png (round3/PROMPT.md concept #12).

Paddle = 3 laminations glued by the customer: walnut back, birch core (full silhouette incl.
the handle, with notched edge so the side shows dark "windows" like an edge guard), and a
front layer made of a birch edge-guard ring + engraved walnut face that fit together like a
jigsaw. Birch grip plates on both sides of the handle carry engraved wrap lines. The grip
drops 22 mm deep into a socket in a laminated walnut/birch base and is flanked by two
dowel-pinned cheek blocks. The ball is a 90 mm clear-acrylic sliceform lattice sphere
(6 half-meridian ribs + 3 horizontal rings, holes through every piece like a pickleball),
resting in a walnut cradle. FIX 2026-10-29 (audit 1 #12): the old 2-disc cross + ring ball read
as a gyroscope; maple replaced by birch.

Paddle 2D coordinates: x across the paddle (0 = centre line), y up from the grip bottom.
World: front faces -Y, base bottom at z = 0.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

tW3, tW6, tB3, tB6, tA3 = (T("walnut_3"), T("walnut_6"), T("birch_3"), T("birch_6"),
                           T("acrylic_clear_3"))
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ key dimensions (mm)
HANDLE_HW = 15.0          # handle half-width (30 mm grip)
GRIP_TOP = 112.0          # top of the birch grip plates
HEAD_W, HEAD_Y0, HEAD_Y1, HEAD_R = 176.0, 140.0, 370.0, 34.0
RIM = 7.0                 # birch edge-guard width on the front

BASE_L, BASE_D = 290.0, 120.0
BASE_Z = [0.0]            # filled below: z of each base layer bottom
PX, PY = 58.0, 14.0       # paddle centre line x, paddle mid-plane y
CX, CY = -80.0, -14.0     # ball / cradle centre x, y
BALL_R = 45.0             # 90 mm ball (rib outer radius)
RIB_W = 10.0              # radial width of each meridian rib
N_RIBS = 6                # half-meridian ribs (C shapes), 60 deg apart
RIB_PHASE = 15.0          # so no rib is edge-on to the front camera
RING_MID = [-24.0, 0.0, 24.0]   # ring mid-heights from the ball centre
RING_W_IN = 4.5           # ring material inside the slot split r_mid
RING_PROTRUDE = 0.6
BALL_RO = BALL_R + RING_PROTRUDE
HOLE_D = 4.4              # pickleball holes through ribs and rings
CRADLE_S = 14.1           # half gap between the cradle plates (inner faces)
ROD_L = 45.0              # brass rod through both cradle plates (2 mm proud each side)

# base stack bottom -> top
BASE_LAYERS = [("base_bottom", "birch_3"), ("base_ring", "walnut_6"), ("base_ring", "walnut_6"),
               ("base_stripe", "birch_3"), ("base_deck", "walnut_6")]
_z = 0.0
BASE_Z = []
for _n, _m in BASE_LAYERS:
    BASE_Z.append(_z)
    _z += T(_m)
ZD = _z                   # deck top (25.6 mm)
Z_GRIP = T("birch_3")     # grip bottom rests on the bottom plate
BALL_ZC = ZD + 6.0 + BALL_RO + 0.3


# ------------------------------------------------------------------ helpers
def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def mirror_x(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def both_sides(g):
    return unary_union([g, mirror_x(g)])


# ------------------------------------------------------------------ paddle outlines
def paddle_outline():
    head = G.rrect(HEAD_W, HEAD_Y1 - HEAD_Y0, HEAD_R, -HEAD_W / 2, HEAD_Y0)
    handle = G.rect(2 * HANDLE_HW, HEAD_Y0, -HANDLE_HW, 0)
    throat = Polygon([(-HANDLE_HW, 100), (HANDLE_HW, 100), (62, HEAD_Y0 + 14), (-62, HEAD_Y0 + 14)])
    out = unary_union([head, handle, throat])
    out = out.buffer(-6, quad_segs=8).buffer(6, quad_segs=8)       # round convex corners a bit
    out = out.buffer(9, quad_segs=8).buffer(-9, quad_segs=8)       # concave fillets at the throat
    # keep the handle bottom square (it sits in the socket)
    return out.intersection(box(-200, 0, 200, 500)).union(G.rect(2 * HANDLE_HW, 20, -HANDLE_HW, 0))


OUT = paddle_outline()
UPPER = OUT.intersection(box(-200, GRIP_TOP, 200, 500))           # head + throat (layers 1 and 3)
WINDOWS = both_sides(LineString([(19, 121), (40, 136)]).buffer(3.6, quad_segs=8))


def face_shape():
    inset = OUT.buffer(-RIM, quad_segs=8).intersection(box(-200, GRIP_TOP + RIM, 200, 500))
    face = inset.difference(WINDOWS.buffer(3.0, quad_segs=8))
    face = fillet(face, 1.0)
    return max(G.polys(face), key=lambda p: p.area)


FACE = face_shape()


def edge_notches():
    """Rectangular pockets in the core's side edges: between the walnut back and the birch
    front they read as the dark windows of an edge guard (as in the concept)."""
    out = []
    for y in range(int(HEAD_Y0) + 40, int(HEAD_Y1) - 38, 24):
        out.append(G.rect(8, 9, HEAD_W / 2 - 4, y - 4.5))
        out.append(G.rect(8, 9, -HEAD_W / 2 - 4, y - 4.5))
    return unary_union(out)


# ------------------------------------------------------------------ face engraving
def ball_icon(cx, cy, r):
    ring = G.ring(G.circle(cx, cy, r, 64), G.circle(cx, cy, r - 2.2, 64))
    dots = [G.circle(cx, cy, 2.4, 24)]
    for k in range(6):
        a = math.radians(90 + 60 * k)
        dots.append(G.circle(cx + 0.55 * r * math.cos(a), cy + 0.55 * r * math.sin(a), 2.3, 24))
    for k in range(6):
        a = math.radians(120 + 60 * k)
        dots.append(G.circle(cx + 0.82 * r * math.cos(a), cy + 0.82 * r * math.sin(a), 1.4, 16))
    return unary_union([ring] + dots)


def swooshes(cx, cy, r):
    """Speed lines either side of the ball icon (tapered arcs)."""
    out = []
    for side in (-1, 1):
        for k, (dy, L, w) in enumerate([(5.0, 46, 1.6), (-1.0, 40, 1.4), (-7.0, 32, 1.2)]):
            pts = []
            for i in range(25):
                u = i / 24
                x = cx + side * (r + 4 + u * L)
                y = cy + dy - 9 * u * u + 8 * u
                pts.append((x, y))
            line = LineString(pts)
            # taper: union of shrinking circles
            out.append(line.buffer(w * 0.6, quad_segs=6))
    return unary_union(out)


def face_engraving():
    eng = []
    icx, icy, ir = 0.0, 326.0, 17.0
    eng.append(ball_icon(icx, icy, ir))
    eng.append(swooshes(icx, icy, ir))
    txt, bottom = G.text_lines([
        dict(t="DINK MASTERS", font="sans_bold", cap=15.5, max_w=138, gap=8.5),
        dict(t="OPEN 2026 —", font="sans_bold", cap=13.0, max_w=118, gap=9.0),
        dict(t="CHAMPION", font="sans_bold", cap=21.0, max_w=142, tracking=0.6),
    ], 0.0, 296.0)
    eng.append(txt)
    eng.append(G.line_rect(-62, bottom + 13.5, 62, bottom + 13.5, 1.4))
    # dark accent stripes across the lower-right corner (like the concept's inlaid bands)
    ang = math.radians(28)
    dx, dy = math.cos(ang), math.sin(ang)
    stripes = []
    for off, w in ((0.0, 4.5), (8.5, 2.2), (14.5, 4.5), (23.0, 2.2)):
        x0, y0 = -10, 150 + off / math.cos(ang)
        stripes.append(LineString([(x0 - 200 * dx, y0 - 200 * dy), (x0 + 200 * dx, y0 + 200 * dy)])
                       .buffer(w / 2, cap_style="flat"))
    zone = FACE.buffer(-3.0).intersection(box(-30, 0, 200, 230))
    eng.append(unary_union(stripes).intersection(zone))
    g = unary_union(eng).intersection(FACE.buffer(-1.0))
    return g


# ------------------------------------------------------------------ paddle parts
def paddle_parts():
    parts = []
    y_core_back = PY + tB6 / 2
    back = Part("paddle_back", "walnut_3", UPPER.difference(WINDOWS),
                poses=[upright(PX, y_core_back + tW3, Z_GRIP)],
                note="Layer 1 (rear) of the paddle head. Glue to the back of the birch core, "
                     "outline and throat windows aligned.")
    core = Part("paddle_core", "birch_6", OUT.difference(unary_union([WINDOWS, edge_notches()])),
                poses=[upright(PX, y_core_back, Z_GRIP)],
                note="Layer 2: full-length birch spine incl. the handle. The notches in the side edge "
                     "become the edge-guard windows once the layers are glued.")
    ring = UPPER.difference(FACE.buffer(0.15, join_style="mitre")).difference(WINDOWS)
    ring = max(G.polys(ring), key=lambda p: p.area)
    edge = Part("edge_guard", "birch_3", ring,
                poses=[upright(PX, y_core_back - tB6, Z_GRIP)],
                note="Layer 3a: birch edge-guard ring on the front; the walnut face drops into it.")
    face = Part("paddle_face", "walnut_3", FACE, engrave=face_engraving(),
                poses=[upright(PX, y_core_back - tB6, Z_GRIP)],
                note="Layer 3b: engraved walnut face, sits inside the edge-guard ring.")
    parts += [back, core, edge, face]

    # grip plates with wrap lines (front plate engraved on its front, back plate on its back)
    grip = G.rrect(2 * HANDLE_HW, GRIP_TOP, 1.0, -HANDLE_HW, 0)

    def wrap(sign):
        lines = []
        y = ZD - Z_GRIP + 4.0
        while y < GRIP_TOP - 4:
            lines.append(G.line_rect(-HANDLE_HW - 2, y - sign * 4.0, HANDLE_HW + 2, y + sign * 4.0, 1.1))
            y += 9.0
        return unary_union(lines).intersection(grip.buffer(-0.4))

    parts.append(Part("grip_front", "birch_3", grip, engrave=wrap(1),
                      poses=[upright(PX - 0 * HANDLE_HW, PY - tB6 / 2, Z_GRIP)],
                      note="Glue on the front of the handle, bottom edges flush. Wrap lines face out."))
    parts.append(Part("grip_back", "birch_3", grip, engrave=wrap(1), engrave_face="bottom",
                      poses=[upright(PX, PY + tB6 / 2 + tB3, Z_GRIP)],
                      note="Glue on the back of the handle. Wrap lines engraved on the back face "
                           "(file is mirrored)."))
    return parts


# ------------------------------------------------------------------ base, cheeks, cradle
CHEEK_W, CHEEK_H, CHEEK_TEN = 24.0, 36.0, 12.0
CHEEK_X = [PX + HANDLE_HW + 0.3, PX - HANDLE_HW - 0.3 - CHEEK_W]   # x_left of right / left cheek
GRIP_T = tB6 + 2 * tB3                                              # 12.8 mm grip stack
CRADLE_HW, CRADLE_H, CRADLE_TEN_X, CRADLE_TEN_W = 54.0, 28.0, 31.0, 14.0
NOTCH_R = math.sqrt(BALL_RO ** 2 - CRADLE_S ** 2)
ROD_Z = 12.0


def cheek_shape():
    body = G.rrect(CHEEK_W, CHEEK_H + 8, 9.0, 0, -8).intersection(box(-1, 0, CHEEK_W + 1, CHEEK_H + 1))
    ten = G.rect(CHEEK_TEN, tW6, (CHEEK_W - CHEEK_TEN) / 2, -tW6)
    hole = G.circle(CHEEK_W / 2, 22.0, 2.975, 32)
    return unary_union([body, ten]).difference(hole)


def cradle_shape():
    zc = BALL_ZC - ZD
    body = G.rect(2 * CRADLE_HW, CRADLE_H, -CRADLE_HW, 0)
    body = body.difference(G.circle(0, zc, NOTCH_R, 128))
    body = fillet(body, 2.5)
    ears = body
    tens = [G.rect(CRADLE_TEN_W, tW6, s * CRADLE_TEN_X - CRADLE_TEN_W / 2, -tW6) for s in (-1, 1)]
    holes = [G.circle(s * 43.0, ROD_Z, 2.975, 32) for s in (-1, 1)]
    return unary_union([ears] + tens).difference(unary_union(holes))


def base_parts():
    sl = SC / 2
    outer = G.rrect(BASE_L, BASE_D, 6.0, -BASE_L / 2, -BASE_D / 2)
    grip_slot = G.rect(2 * HANDLE_HW + SC, GRIP_T + SC, PX - HANDLE_HW - sl, PY - GRIP_T / 2 - sl)
    # ring layers: 16 mm frame + a bridge under the paddle that carries the socket
    inner = G.rrect(BASE_L - 32, BASE_D - 32, 3.0, -BASE_L / 2 + 16, -BASE_D / 2 + 16)
    bridge = G.rect(84, BASE_D, PX - 42, -BASE_D / 2)
    ring = outer.difference(inner.difference(bridge)).difference(grip_slot)
    # deck: socket + cheek and cradle mortises
    morts = [grip_slot]
    for x0 in CHEEK_X:
        morts.append(G.rect(CHEEK_TEN + SC, GRIP_T + SC, x0 + (CHEEK_W - CHEEK_TEN) / 2 - sl,
                            PY - GRIP_T / 2 - sl))
    for yb in (CY - CRADLE_S - tW6, CY + CRADLE_S):
        for s in (-1, 1):
            morts.append(G.rect(CRADLE_TEN_W + SC, tW6 + SC, CX + s * CRADLE_TEN_X - CRADLE_TEN_W / 2 - sl,
                                yb - sl))
    deck = outer.difference(unary_union(morts))
    parts = [
        Part("base_bottom", "birch_3", outer, poses=[flat(0, 0, BASE_Z[0])],
             note="Base layer 1 (bottom, birch stripe). The paddle grip stands on it."),
        Part("base_ring", "walnut_6", ring, poses=[flat(0, 0, BASE_Z[1]), flat(0, 0, BASE_Z[2])],
             note="Base layers 2 and 3 (same part). Hollow frame; the bridge carries the grip socket."),
        Part("base_stripe", "birch_3", ring, poses=[flat(0, 0, BASE_Z[3])],
             note="Base layer 4: birch stripe, same outline as the walnut rings."),
        Part("base_deck", "walnut_6", deck, poses=[flat(0, 0, BASE_Z[4])],
             note="Base layer 5 (top deck): grip socket plus mortises for the cheeks and the cradle."),
        Part("grip_cheek", "walnut_6", cheek_shape(),
             poses=[upright(x0, yb, ZD) for x0 in CHEEK_X for yb in (PY, PY + tW6)],
             note="4 pieces = 2 cheek blocks of 2 plates each, pinned together by a brass dowel; "
                  "they flank the grip."),
        Part("ball_cradle", "walnut_6", cradle_shape(),
             poses=[upright(CX, CY - CRADLE_S, ZD), upright(CX, CY + CRADLE_S + tW6, ZD)],
             note="Front and back cradle plates (same part), joined by 2 brass rods."),
    ]
    return parts


# ------------------------------------------------------------------ flat-pack ball
# Sliceform lattice sphere (same method as kit_soccer_trophy.py): 6 half-meridian clear ribs
# cross 5 horizontal clear ring annuli. Each crossing is split at r_mid: ribs are slotted from
# their INNER edge, rings from their OUTER edge, so every rib slides radially onto the stacked
# rings. Round holes through ribs and rings give the pickleball's perforated look.
def _span(shape, z):
    seg = LineString([(-1, z), (1000, z)]).intersection(shape)
    b = seg.bounds
    return b[0], b[2]


def ball_geometry():
    P = G.circle(0, 0, BALL_R, 128)
    band = P.difference(G.circle(0, 0, BALL_R - RIB_W, 128))
    rib = band.intersection(box(6.0, -BALL_R - 1, BALL_R + 1, BALL_R + 1))
    rib = rib.buffer(-0.6, quad_segs=6).buffer(0.6, quad_segs=6)
    rib = max(G.polys(rib), key=lambda p: p.area).simplify(0.02)
    rings = []
    for zm in RING_MID:
        z = zm - tA3 / 2
        zs = [z - SC / 2 + (tA3 + SC) * k / 8 for k in range(9)]
        ins, outs = zip(*[_span(rib, zz) for zz in zs])
        r_mid = (max(ins) + min(outs)) / 2
        rings.append(dict(zm=zm, z=z, r_mid=r_mid, r_out=max(outs) + RING_PROTRUDE,
                          r_in=r_mid - RING_W_IN, key="AB"[int(round(abs(zm) / 24.0))]))
    slots = unary_union([box(-1, rg["z"] - SC / 2, rg["r_mid"], rg["z"] + tA3 + SC / 2) for rg in rings])
    # holes on the rib centre line, half-way between the rings (and above / below the last ring)
    rc = BALL_R - RIB_W / 2
    hz = [-38.0, -12.0, 12.0, 38.0]
    holes = [G.circle(math.sqrt(max(rc * rc - z * z, 0.0)), z, HOLE_D / 2, 24)
             for z in hz if math.sqrt(max(rc * rc - z * z, 0.0)) > 6.0 + HOLE_D / 2 + 2.2]
    rib = rib.difference(slots).difference(unary_union(holes))
    return max(G.polys(rib), key=lambda p: p.area), rings


def rib_angle(i):
    return RIB_PHASE + 360.0 * i / N_RIBS


def ball_parts():
    rib, rings = ball_geometry()
    poses = []
    for i in range(N_RIBS):
        th = rib_angle(i)
        n = (math.sin(math.radians(th)), -math.cos(math.radians(th)))
        poses.append(Pose((CX - tA3 / 2 * n[0], CY - tA3 / 2 * n[1], BALL_ZC), (90, 0, th)))
    parts = [Part("ball_rib", "acrylic_clear_3", rib, poses=poses,
                  note="6 identical half-meridian ribs (C shapes) with pickleball holes; slots open on the inner edge.")]
    by_key = {}
    for rg in rings:
        by_key.setdefault(rg["key"], []).append(rg)
    for key in "AB":
        rg = by_key[key][0]
        sh = G.circle(0, 0, rg["r_out"], 96).difference(G.circle(0, 0, rg["r_in"], 96))
        notches = [affinity.rotate(box(rg["r_mid"], -(tA3 + SC) / 2, rg["r_out"] + 2, (tA3 + SC) / 2),
                                   rib_angle(i), origin=(0, 0)) for i in range(N_RIBS)]
        sh = sh.difference(unary_union(notches))
        rh = (rg["r_in"] + rg["r_out"]) / 2
        if rg["r_out"] - rg["r_in"] >= HOLE_D + 4.4:
            sh = sh.difference(unary_union([
                G.circle(rh * math.cos(math.radians(rib_angle(i) + 30)), rh * math.sin(math.radians(rib_angle(i) + 30)),
                         HOLE_D / 2, 24) for i in range(N_RIBS)]))
        sh = max(G.polys(sh), key=lambda p: p.area)
        where = "equator" if key == "A" else f"{abs(rg['zm']):.0f} mm above and below the equator"
        parts.append(Part(f"ball_ring_{key}", "acrylic_clear_3", sh,
                          poses=[Pose((CX, CY, BALL_ZC + r["z"]), (0, 0, 0)) for r in by_key[key]],
                          note=f"Ring {key} ({where}): 6 notches, one per rib, and 6 pickleball holes."))
    return parts


def hardware_components():
    comps = []
    # cheek dowels: 6 x 16 mm, flush at the back, 3.2 mm proud at the front
    comps.append(Component("cheek_dowel", "cyl", (3.0, 16.0), "brass",
                           [Pose((x0 + CHEEK_W / 2, PY + tW6, ZD + 22.0), (90, 0, 0)) for x0 in CHEEK_X]))
    comps.append(Component("cradle_rod", "cyl", (3.0, ROD_L), "brass",
                           [Pose((CX + s * 43.0, CY + ROD_L / 2, ZD + ROD_Z), (90, 0, 0)) for s in (-1, 1)]))
    comps.append(Component("felt_bumper", "cyl", (5.0, 1.0), "rubber",
                           [Pose((sx * (BASE_L / 2 - 14), sy * (BASE_D / 2 - 14), -1.0))
                            for sx in (-1, 1) for sy in (-1, 1)]))
    return comps


FULFILMENT = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all 15 laser part files (5 sheet types: walnut 3.2/6.4, birch 3/6, clear acrylic 3) | Fabricator (Ponoko, one order) | Send the `.svg` files. Leave parts tabbed in the sheets; no sanding, no finish. Peel nothing: acrylic film stays on for shipping. |
| Pack the sheets + hardware bag + QR assembly card | Fabricator | Flat box about 400 x 300 x 40 mm. |
| Brass dowels, brass rods, felt bumpers, glue | Hardware supplier (drop-ship) or stocked by the fabricator | All catalog items: 6 x 16 mm brass dowel pins x2, 6 mm brass rod cut to 45 mm x2, 10 mm felt bumpers x4, 20 ml wood glue, 2 g clear CA gel. |
| Glue the paddle laminations and base layers, build the ball, assemble | Customer | About 50 min + 1 h clamp time. No finish of any kind. |
| Personalisation (event / year / title) | Andrew | Edit the 3 text lines in `kit_pickleball_trophy.py` and run `python run_kits.py pickleball-trophy` (~3 s), then send the new `paddle_face` file. |
| Test cut of the ball pieces (slot fit) and the paddle face/ring fit | Andrew, once | One-time check of the 3.15 mm acrylic slots and the 0.15 mm face/ring gap on the fabricator's machine. |

Still needs Andrew's hands: (1) the per-order text edit + file send (idea: a web form that writes the text into the generator and emails the face SVG to the fabricator automatically, or offer "DINK MASTERS"-style fixed event batches where only the face part changes); (2) the one-time test cut (idea: ask the fabricator to cut the tolerance comb plus the 9 ball parts as the first paid order).

No paint, stain, oil or solvent work by anyone: the walnut/birch contrast comes from the stock.
"""


@product
def pickleball_trophy():
    parts = paddle_parts() + base_parts() + ball_parts()
    total_h = Z_GRIP + HEAD_Y1
    summary = (f"Large layered pickleball-paddle trophy, {total_h:.0f} mm (14.7 in) tall, on a laminated "
               f"walnut/birch base {BASE_L:.0f} x {BASE_D:.0f} x {ZD:.0f} mm. Paddle {HEAD_W:.0f} mm wide, "
               f"{HEAD_Y1:.0f} mm long, 12.8 mm thick: walnut back, birch core with edge-guard windows, birch "
               f"edge-guard ring around an engraved walnut face (DINK MASTERS OPEN 2026 — CHAMPION, ball "
               f"icon with speed lines, accent stripes), birch grip with engraved wrap lines. The grip stands "
               f"in a 22 mm socket between two brass-pinned cheek blocks. Beside it a {2 * BALL_R:.0f} mm "
               f"clear-acrylic lattice ball (6 ribs + 3 rings, slot-together, pickleball holes) rests in a "
               f"walnut cradle with brass rods.")
    return Product(
        "pickleball-trophy", "Pickleball Paddle Trophy (Dink Masters)", 129, "award", summary, parts,
        components=hardware_components(), camera="front_3q", priority=1,
        hardware=[
            "2 x brass dowel pin 6 mm dia x 16 mm (cheek blocks), press-fit",
            "2 x brass round rod 6 mm dia, cut to 45 mm (cradle), press-fit",
            "4 x self-adhesive felt bumper 10 mm dia (under the base)",
            "Wood glue (Titebond II), about 20 ml, for the paddle laminations and base layers",
            "Clear CA gel, 2 g (optional: a drop on two rib/ring crossings if the ball feels loose)",
        ],
        assembly=[
            "Pop all parts out of the sheets. Peel the masking film from the 9 clear acrylic ball parts.",
            "Paddle: spread a thin coat of glue on the back of the birch core (the long piece with the handle) "
            "and lay the walnut back layer on it, outlines and the two throat windows aligned.",
            "Turn it over. Glue the birch edge-guard ring on the front, then drop the engraved walnut face into "
            "the ring (it only fits one way). Clamp the head flat between two boards for 1 hour.",
            "Glue the two birch grip plates on the front and back of the handle, bottom edges flush with the "
            "core and wrap lines facing out. Wipe off any squeeze-out.",
            "Base: glue the 5 base layers in this order, bottom up: birch bottom plate, walnut ring, walnut "
            "ring, birch stripe ring, walnut deck (the one with the slots). Line up the square socket holes "
            "by pushing the paddle grip down through them while the glue is wet, then lift it out and clamp "
            "or weigh the base down for 1 hour. Stick the 4 felt bumpers underneath.",
            "Cheek blocks: put two cheek plates back to back and press a 16 mm brass dowel through both holes, "
            "flush at the back. Make the second block the same way.",
            "Cradle: push the two 45 mm brass rods through the holes of one cradle plate, then onto the second "
            "plate, leaving the same 2 mm of brass showing on each side.",
            "Stand the paddle in the socket (grip down to the bottom plate). Press the two cheek blocks into "
            "their mortises either side of the grip, brass pins to the front. Press the cradle's 4 tenons "
            "into the mortises at the left of the deck.",
            "Ball: stack the 3 rings loosely (small ring B, big equator ring A, small ring B) with their "
            "notches lined up. Slide the first C-shaped rib onto all three rings from the outside: the "
            "rib's inner-edge slots drop over the ring notches. Add the other 5 ribs the same way, one per "
            "notch, working round the ball; the last rib locks the sphere.",
            "Rest the ball in the cradle; turn it so the holes face the front.",
        ],
        sample_text="DINK MASTERS / OPEN 2026 — / CHAMPION",
        personalization="Paddle face: event name (line 1), event + year (line 2), title (line 3, e.g. "
                        "CHAMPION, RUNNER-UP, MIXED DOUBLES).",
        process_notes=(
            "Price $129 kept (a guess; the audit suggests $89 against $40-80 Etsy pickleball awards, but at "
            "the costing.py rates this kit already costs far more than either price, so dropping to $89 only "
            "deepens the loss). Cost (cost_kit.py, costing.py method, unverified Pololu-type rates, Ponoko "
            "assumed equal, batch of 10, $8 hardware + box): before this fix $214.91 per unit (-66.6% margin "
            "at $129); after it $214.32 (-66.1%). The cost is driven by raster engraving at $1/sq in (paddle "
            "face $43) and by the long cut paths of the walnut base rings; neither can be cut further without "
            "changing the design. Get a real Ponoko quote before pricing.\n\n"
            "FIX 2026-10-29 (audit 1 #12): the ball is now a sliceform lattice sphere in clear acrylic 3 mm "
            "(same slot-from-intersection method as the soccer trophy): 6 identical C-shaped half-meridian "
            "ribs and 3 horizontal rings (equator A + two B rings at +/-24 mm), every piece drilled with "
            "4.4 mm pickleball holes. The rib/ring slots are 3.15 mm in 3.0 mm acrylic; test-cut the ball "
            "first. Maple is replaced by Baltic birch ply (3.0 / 6.0 mm): the grip stack is now 12.0 mm and "
            "the socket follows from MATERIALS. No paint, stain, oil or solvent by anyone (the old optional "
            "oil recipe is removed). Materials: walnut 3.2 and 6.4, birch 3 and 6, clear acrylic 3 "
            "(5 sheet types); largest part is the 370 mm birch core. The edge-guard windows are notches in "
            "the core's edge. The walnut face sits in the birch ring with a 0.15 mm gap per side.\n\n"
            "Vendor split: one order at Ponoko. Walnut (paddle face and back, base rings and deck, cheeks, "
            "cradle) must come from Ponoko (Pololu has no walnut; largest walnut part 290 x 120 mm, inside "
            "Ponoko's 295 x 508 mm), and Ponoko also stocks the birch ply and clear acrylic, so the whole kit "
            "ships as one box from one vendor. Fallback: birch + clear acrylic (core, guard, grips, base "
            "stripes, ball) at Pololu and walnut at Ponoko, at the cost of pairing two parcels."
            + FULFILMENT),
    )
