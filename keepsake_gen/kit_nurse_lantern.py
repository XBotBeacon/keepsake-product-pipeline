"""Kit: nurse appreciation lantern (concept round7 #54, `54-nurse-lantern.png`).

A Florence-Nightingale-style lantern, about 164 x 164 x 405 mm, flat-pack:

  base     finger-jointed open walnut box (deck + 4 aprons with bracket-foot cut-outs)
  body     4 walnut 6.4 frame walls, finger-jointed at the corners (the joints are the
           corner posts), tabbed down into the base deck. On each wall, outside -> in:
             walnut 3.2 arch trim  |  maple 3.2 face (2 arched windows, engraved band)
             | walnut 6.4 frame | frosted acrylic 3 pane
           held together by 4 brass 3 x 16 mm pins per wall (press fit in the walnut).
  lid      lifts off as one unit: eaves plate (locates on the wall top tabs), two
           cross-halved diagonal hip fins, 4 maple roof panels, cupola floor,
           finger-jointed walnut cupola, stepped cap, bail + brass ring.
  light    bought-in battery LED tealight standing on the deck; lift the lid to swap it.

Engraving (top face only): a heartbeat line round all four faces and the inscription
split on the em dash: front "THANK YOU FOR CARING", right "3 WEST ICU", then repeated
on the back and left so it reads all the way round. Change INSCRIPTION (or call
nurse_lantern(text=...)) and re-run.

World axes: X right, -Y toward the viewer, Z up. Body centred on the origin.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials
MATERIALS.setdefault("acrylic_satin_3", dict(
    t=3.0, label='Cast acrylic, frosted / satin white 3 mm (1/8"), LED-diffusing',
    render="cream", laser=True))

W6, W3, MP, AC = "walnut_6", "walnut_3", "maple_3", "acrylic_satin_3"
T6, T3, TA = MATERIALS[W6]["t"], MATERIALS[W3]["t"], MATERIALS[AC]["t"]   # 6.4, 3.2, 3.0

INSCRIPTION = "THANK YOU FOR CARING — 3 WEST ICU"

# ---------------------------------------------------------------- key sizes (mm)
S = 130.0          # body outer square (walnut frame walls)
HS = S / 2
HW = 224.0         # wall height (deck top -> eaves underside)
BL, BH = 164.0, 44.0   # base square / height
E = 152.0          # eaves plate square
CF = 66.0          # cupola floor square
CW, CH = 54.0, 40.0    # cupola walls: outer square, height
CAP = (76.0, 60.0, 42.0)   # stepped cap plates
PIN_R_PRESS, PIN_R_SLIP = 1.45, 1.6     # 3 mm pin: press in walnut, slip in maple/acrylic
TAB_W = 20.0
TAB_X = (35.0, 95.0)       # wall tab centres along the wall
LID_CLR = 0.4              # extra clearance on the eaves mortises so the lid lifts off easily

# layer placements in wall-local coordinates (x along the wall from its left end, z up from deck)
FACE = dict(x=10.0, z=8.0, w=110.0, h=208.0)            # maple face
PANE = dict(x=10.0, z=46.0, w=110.0, h=174.0)           # acrylic pane (inside)
OPEN = (19.0, 58.0, 111.0, 206.0)                       # opening in the walnut frame
PINS = [(14.5, 52.0), (115.5, 52.0), (14.5, 212.0), (115.5, 212.0)]
ARCH_W, ARCH_H, ARCH_Z = 40.0, 136.0, 56.0              # in maple-face coords
ARCH_X = (12.0, 58.0)
TRIM_W = 3.2

# roof
Z_DECK = BH
Z_EAVES = BH + HW                  # eaves underside
Z_E = Z_EAVES + T6                 # eaves top
PITCH = math.radians(38.0)
A0 = E / 2 - 3.0                   # roof-panel underside bottom edge (half distance)
A1 = CF / 2                        # roof-panel top edge = cupola floor edge
H_R = (A0 - A1) * math.tan(PITCH)
H_T = H_R + T3 / math.cos(PITCH)   # cupola floor underside above the eaves top
FIN_PROUD = 2.5
Z_CF = Z_E + H_T                   # cupola floor underside

SIDES = {   # rot (Blender XYZ deg), along-wall unit u, outward normal n
    "front": ((90, 0, 0), (1, 0), (0, -1)),
    "right": ((90, 0, 90), (0, 1), (1, 0)),
    "back":  ((90, 0, 180), (-1, 0), (0, 1)),
    "left":  ((90, 0, -90), (0, -1), (-1, 0)),
}
ORDER = ["front", "right", "back", "left"]
RANK = {"front": 0, "back": 1, "right": 2, "left": 3}
NEIGH = {"front": ("left", "right"), "right": ("front", "back"),
         "back": ("right", "left"), "left": ("back", "front")}


def wall_pose(side, half, D, t, u0, z0):
    """Pose of a flat layer parallel to a wall of a square of half-size `half`.
    D = distance of the layer's OUTER face from the centre; u0 = start along the wall
    (0 = the wall's left end seen from outside); z0 = world z of local y = 0."""
    rot, u, n = SIDES[side]
    a = -half + u0
    x = n[0] * (D - t) + u[0] * a
    y = n[1] * (D - t) + u[1] * a
    return Pose((x, y, z0), rot)


def box_side_panel(side, A, B, t, edges_v=(None, None)):
    """Finger panel for a 4-wall ring (+ optional top/bottom neighbours by rank)."""
    left, right = NEIGH[side]
    edges = {"u0": RANK[side] < RANK[left], "u1": RANK[side] < RANK[right],
             "v0": edges_v[0], "v1": edges_v[1]}
    corners = {}
    for cu, nb in (("u0", left), ("u1", right)):
        for cv, ev in (("v0", edges_v[0]), ("v1", edges_v[1])):
            # a top/bottom neighbour (base deck) always owns the 3-way corner cube
            corners[(cu, cv)] = (RANK[side] < RANK[nb]) if ev is None else False
    return G.finger_panel(A, B, t, edges, corners)


# ================================================================ engraving
def heartbeat(x0, x1, y, spikes, w=1.1):
    """ECG trace from x0 to x1 at baseline y with QRS complexes at the given x."""
    pts = [(x0, y)]
    for sx in sorted(spikes):
        for dx, dy in ((-16, 0), (-13, 1.6), (-10, 0), (-4, 0), (-2.5, -2.2), (0, 12.0),
                       (2.4, -6.0), (4.2, 0), (9, 0), (12, 2.6), (16, 2.6), (19, 0)):
            pts.append((sx + dx, y + dy))
    pts.append((x1, y))
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=4)


def panel_texts(text):
    segs = [s.strip(" -–—") for s in text.split("—") if s.strip(" -–—")]
    segs = segs or [text]
    return [segs[i % len(segs)] for i in range(4)]


TEXT_FONT, TEXT_CAP_MAX, TEXT_TRACK = "sans", 8.0, 0.3


def text_cap(labels):
    """One cap height for all four faces: the largest that fits the longest label."""
    max_w = FACE["w"] - 10
    return min([TEXT_CAP_MAX] + [TEXT_CAP_MAX * max_w / G.text_width(l, TEXT_FONT, TEXT_CAP_MAX)
                                 for l in labels if l.strip()]) * 0.97


def face_engraving(label, cap):
    w = FACE["w"]
    eng = [heartbeat(12.0, w - 12.0, 34.0, (w * 0.28, w * 0.68), w=1.5),
           G.text(label, TEXT_FONT, cap, w / 2, 12.0, "center", tracking=TEXT_TRACK)]
    return unary_union(eng)


# ================================================================ body
def arches():
    return unary_union([G.arch_top(ARCH_W, ARCH_H, x, ARCH_Z, rise=ARCH_W / 2) for x in ARCH_X])


def wall_frame(side):
    shape = box_side_panel(side, S, HW, T6)
    tabs = [box(c - TAB_W / 2, -T6, c + TAB_W / 2, 0.01) for c in TAB_X] + \
           [box(c - TAB_W / 2, HW - 0.01, c + TAB_W / 2, HW + T6) for c in TAB_X]
    holes = [G.circle(x, z, PIN_R_PRESS, 24) for x, z in PINS]
    return unary_union([shape] + tabs).difference(unary_union([box(*OPEN)] + holes))


def maple_face():
    holes = [G.circle(x - FACE["x"], z - FACE["z"], PIN_R_SLIP, 24) for x, z in PINS]
    return G.rect(FACE["w"], FACE["h"]).difference(unary_union([arches()] + holes))


def arch_trim():
    a = arches()
    t = unary_union([g.buffer(TRIM_W, join_style="mitre") for g in G.polys(a)])
    t = t.difference(a)
    minx, miny = t.bounds[:2]
    return affinity.translate(t, -minx, -miny), (minx, miny)


def acrylic_pane():
    holes = [G.circle(x - PANE["x"], z - PANE["z"], PIN_R_SLIP, 24) for x, z in PINS]
    return G.rect(PANE["w"], PANE["h"]).difference(unary_union(holes))


def body_parts(text):
    labels = panel_texts(text)
    cap = text_cap(labels)
    trim, (tx, tz) = arch_trim()
    frame = {s: Part(f"wall_{s}", W6, wall_frame(s), poses=[wall_pose(s, HS, HS, T6, 0, Z_DECK)],
                     note="Finger-jointed corners form the posts; tabs drop into the base deck")
             for s in ("front", "back", "right", "left")}
    # front/back and left/right frames are identical shapes: fold them into qty 2 each
    frame["front"].poses.append(wall_pose("back", HS, HS, T6, 0, Z_DECK))
    frame["front"].name = "wall_front_back"
    frame["right"].poses.append(wall_pose("left", HS, HS, T6, 0, Z_DECK))
    frame["right"].name = "wall_left_right"
    parts = [frame["front"], frame["right"]]
    for i, side in enumerate(ORDER):
        parts.append(Part(f"face_{side}", MP, maple_face(), engrave=face_engraving(labels[i], cap),
                          poses=[wall_pose(side, HS, HS + T3, T3, FACE["x"], Z_DECK + FACE["z"])],
                          note=f"Engraved band reads \"{labels[i]}\" with the heartbeat line"))
    parts.append(Part("arch_trim", W3, trim,
                      poses=[wall_pose(s, HS, HS + 2 * T3, T3, FACE["x"] + tx, Z_DECK + FACE["z"] + tz)
                             for s in ORDER],
                      note="Glue onto the maple face, lined up with the arched windows"))
    parts.append(Part("diffuser_pane", AC, acrylic_pane(),
                      poses=[wall_pose(s, HS, HS - T6, TA, PANE["x"], Z_DECK + PANE["z"]) for s in ORDER],
                      note="Peel the film; sits inside each wall, held by the 4 brass pins"))
    return parts


def pin_components():
    poses = []
    for s in ORDER:
        for x, z in PINS:
            rot, u, n = SIDES[s]
            a = -HS + x
            D0 = HS - T6 - TA
            poses.append(Pose((n[0] * D0 + u[0] * a, n[1] * D0 + u[1] * a, Z_DECK + z), rot))
    return [Component("brass_pin_3x16", "cyl", (1.5, 16.0), "brass", poses)]


# ================================================================ base
def base_parts():
    def mortise_ring(cx, cy, clr):
        """Wall-tab mortises (all four walls), in plate coords centred at (cx, cy)."""
        out = []
        for c in TAB_X:
            a = -HS + c
            L = TAB_W + clr
            Wd = T6 + clr
            for (x, y, lx, ly) in ((a, -HS + T6 / 2, L, Wd), (a, HS - T6 / 2, L, Wd),
                                   (-HS + T6 / 2, a, Wd, L), (HS - T6 / 2, a, Wd, L)):
                out.append(box(cx + x - lx / 2, cy + y - ly / 2, cx + x + lx / 2, cy + y + ly / 2))
        return unary_union(out)

    deck_edges = {"v0": True, "v1": True, "u0": True, "u1": True}
    deck = G.finger_panel(BL, BL, T6, deck_edges, {(a, b): True for a in ("u0", "u1") for b in ("v0", "v1")})
    deck = deck.difference(mortise_ring(BL / 2, BL / 2, SLOT_CLEARANCE))
    apron = box_side_panel("front", BL, BH, T6, (None, False))
    apron_side = box_side_panel("right", BL, BH, T6, (None, False))
    foot = G.rrect(BL - 52, 20, 7.0, 26, -10)
    apron, apron_side = apron.difference(foot), apron_side.difference(foot)
    hb = BL / 2
    parts = [
        Part("base_deck", W6, deck, poses=[Pose((-hb, -hb, BH - T6), (0, 0, 0))],
             note="Wall tabs drop into the 8 mortises; the tealight stands in the middle"),
        Part("base_apron_front_back", W6, apron,
             poses=[wall_pose("front", hb, hb, T6, 0, 0), wall_pose("back", hb, hb, T6, 0, 0)],
             note="Bracket-foot cut-out at the bottom"),
        Part("base_apron_left_right", W6, apron_side,
             poses=[wall_pose("right", hb, hb, T6, 0, 0), wall_pose("left", hb, hb, T6, 0, 0)]),
    ]
    return parts, mortise_ring


# ================================================================ lid (roof + cupola)
def z_top(w):
    """Roof top-surface height above the eaves top at horizontal distance w from centre."""
    return (A0 - w) * math.tan(PITCH) + T3 / math.cos(PITCH)


S1 = A1 * math.sqrt(2)                     # diagonal distance of the cupola-floor corner
S_END = A0 * math.sqrt(2) + 1.0            # fin outer end (diagonal distance)
FIN_TAB_BOT, FIN_TAB_TOP = 70.0, 22.0


def fin_shape(slot_from_top):
    pts = [(-S_END, 0.0)]
    n = 24
    for k in range(n + 1):                                    # left hip, outer -> S1
        s = -S_END + (S_END - S1) * k / n
        pts.append((s, z_top(-s / math.sqrt(2)) + FIN_PROUD))
    pts += [(-S1, H_T), (S1, H_T)]
    for k in range(n + 1):
        s = S1 + (S_END - S1) * k / n
        pts.append((s, z_top(s / math.sqrt(2)) + FIN_PROUD))
    pts.append((S_END, 0.0))
    fin = Polygon(pts).buffer(0)
    tabs = [box(s - 6, -T6, s + 6, 0.01) for s in (-FIN_TAB_BOT, FIN_TAB_BOT)] + \
           [box(s - 5, H_T - 0.01, s + 5, H_T + T6) for s in (-FIN_TAB_TOP, FIN_TAB_TOP)]
    fin = unary_union([fin] + tabs)
    sw = T6 + SLOT_CLEARANCE
    slot = box(-sw / 2, H_T / 2, sw / 2, H_T + 1) if slot_from_top else box(-sw / 2, -1, sw / 2, H_T / 2)
    fin = fin.difference(slot)
    return affinity.translate(fin, S_END, T6)                # local origin at lower-left


def fin_pose(deg):
    a = math.radians(deg)
    d = (math.cos(a), math.sin(a))
    tdir = (math.sin(a), -math.cos(a))                        # local +Z after Rz(deg)·Rx(90)
    x = -S_END * d[0] - T6 / 2 * tdir[0]
    y = -S_END * d[1] - T6 / 2 * tdir[1]
    return Pose((x, y, Z_E - T6), (90, 0, deg))


def diag_mortise(s, length, deg):
    a = math.radians(deg)
    r = box(-(length + SLOT_CLEARANCE) / 2, -(T6 + SLOT_CLEARANCE) / 2,
            (length + SLOT_CLEARANCE) / 2, (T6 + SLOT_CLEARANCE) / 2)
    r = affinity.rotate(r, deg, origin=(0, 0))
    return affinity.translate(r, s * math.cos(a), s * math.sin(a))


def roof_panel():
    k = T3 * math.sin(PITCH) + T6 / 2 * math.sqrt(2) + 0.3
    vt = (A0 - A1) / math.cos(PITCH)
    hw0 = A0 - k
    hw1 = A1 - k
    pts = [(0, 0), (2 * hw0, 0), (hw0 + hw1, vt), (hw0 - hw1, vt)]
    return Polygon(pts), hw0


def cupola_wall(side):
    shape = box_side_panel(side, CW, CH, T3)
    tabs = [box(CW / 2 - 8, -T6, CW / 2 + 8, 0.01), box(CW / 2 - 8, CH - 0.01, CW / 2 + 8, CH + T6)]
    wins = [G.arch_top(7.0, 24.0, x, 8.0, rise=3.5) for x in (12.5, 23.5, 34.5)]
    return unary_union([shape] + tabs).difference(unary_union(wins))


def cupola_mortises(c, clr=SLOT_CLEARANCE):
    """Cupola-wall tab mortises in a plate centred at (c, c)."""
    h = CW / 2
    L, Wd = 16 + clr, T3 + clr
    out = []
    for (x, y, lx, ly) in ((0, -h + T3 / 2, L, Wd), (0, h - T3 / 2, L, Wd),
                           (-h + T3 / 2, 0, Wd, L), (h - T3 / 2, 0, Wd, L)):
        out.append(box(c + x - lx / 2, c + y - ly / 2, c + x + lx / 2, c + y + ly / 2))
    return unary_union(out)


def lid_parts(mortise_ring):
    parts = []
    # eaves plate
    he = E / 2
    eaves = G.rrect(E, E, 2.0)
    cut = [mortise_ring(he, he, SLOT_CLEARANCE + LID_CLR), G.rect(76, 76, he - 38, he - 38)]
    for deg in (45, 135):
        for s in (-FIN_TAB_BOT, FIN_TAB_BOT):
            cut.append(affinity.translate(diag_mortise(s, 12, deg), he, he))
    parts.append(Part("eaves_plate", W6, eaves.difference(unary_union(cut)),
                      poses=[Pose((-he, -he, Z_EAVES), (0, 0, 0))],
                      note="Lid base: sits loose on the wall-top tabs, so the whole lid lifts off"))
    # hip fins (cross-halved)
    parts.append(Part("hip_fin_a", W6, fin_shape(True), poses=[fin_pose(45)],
                      note="Slot from the top; crosses hip_fin_b at the centre"))
    parts.append(Part("hip_fin_b", W6, fin_shape(False), poses=[fin_pose(135)],
                      note="Slot from the bottom"))
    # roof panels
    rp, hw0 = roof_panel()
    th = math.degrees(PITCH)
    poses = []
    for psi in (0, 90, 180, -90):
        a = math.radians(psi)
        lx, ly = -hw0, -A0
        poses.append(Pose((lx * math.cos(a) - ly * math.sin(a), lx * math.sin(a) + ly * math.cos(a), Z_E),
                          (th, 0, psi)))
    parts.append(Part("roof_panel", MP, rp, poses=poses,
                      note="Rests on the eaves; glue its sloping edges to the hip fins"))
    # cupola floor
    hc = CF / 2
    floor = G.rrect(CF, CF, 1.5)
    cut = [cupola_mortises(hc), G.circle(hc, hc, 9.0, 48)]
    for deg in (45, 135):
        for s in (-FIN_TAB_TOP, FIN_TAB_TOP):
            cut.append(affinity.translate(diag_mortise(s, 10, deg), hc, hc))
    parts.append(Part("cupola_floor", W6, floor.difference(unary_union(cut)),
                      poses=[Pose((-hc, -hc, Z_CF), (0, 0, 0))],
                      note="Fin tabs and cupola-wall tabs pass through; centre hole lets the light up"))
    # cupola walls
    zc = Z_CF + T6
    hcw = CW / 2
    cw = {s: cupola_wall(s) for s in ("front", "right")}
    parts.append(Part("cupola_wall_front_back", W3, cw["front"],
                      poses=[wall_pose(s, hcw, hcw, T3, 0, zc) for s in ("front", "back")]))
    parts.append(Part("cupola_wall_left_right", W3, cw["right"],
                      poses=[wall_pose(s, hcw, hcw, T3, 0, zc) for s in ("right", "left")]))
    # stepped cap + bail
    z = zc + CH
    bail_slot = lambda c: box(c - (10 + SLOT_CLEARANCE) / 2, c - (T6 + SLOT_CLEARANCE) / 2,
                              c + (10 + SLOT_CLEARANCE) / 2, c + (T6 + SLOT_CLEARANCE) / 2)
    for i, (sz, mat) in enumerate(zip(CAP, (W6, W3, W3))):
        g = G.rrect(sz, sz, 1.5)
        if i == 0:
            g = g.difference(cupola_mortises(sz / 2))
        else:
            g = g.difference(bail_slot(sz / 2))
        parts.append(Part(f"cap_{i + 1}", mat, g, poses=[Pose((-sz / 2, -sz / 2, z), (0, 0, 0))],
                          note="Cupola-wall tabs pass through" if i == 0 else
                          "Glue centred on the layer below; the bail tab passes through"))
        z += MATERIALS[mat]["t"]
    bail = unary_union([G.rect(24, 16), G.circle(12, 16, 12, 48), G.rect(10, 2 * T3 + 0.01, 7, -2 * T3)])
    bail = bail.difference(G.circle(12, 17, 5.0, 48))
    bail = affinity.translate(bail, 0, 2 * T3)
    z_bail0 = z - 2 * T3
    parts.append(Part("cap_bail", W6, bail, poses=[Pose((-12, T6 / 2, z_bail0), (90, 0, 0))],
                      note="Tab goes through cap_3 and cap_2 onto cap_1; the brass ring hangs in the hole"))
    z_hole = z_bail0 + 2 * T3 + 17
    return parts, z_hole


# ================================================================ product
FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave all parts (walnut 6.4 + 3.2, maple 3.2, frosted acrylic 3); engraving on the top face only; "
    "pack flat | Fabricator (e.g. Pololu) | 5 sheets of 12 x 20 in. No finishing by us |\n"
    "| Brass 3 x 16 mm pins (16 + 2 spare), 38 mm brass split ring, LED tealight, small bottle of wood glue | "
    "Hardware supplier (catalog) | Pre-counted bag; the LED tealight ships with its CR2032 battery |\n"
    "| Assembly (about 40 min + glue time for the lid) | Customer | Printed assembly card / QR video in the box |\n"
    "| Per-order text: edit INSCRIPTION, run `python run_kits.py nurse-lantern`, proof and send the 4 changed "
    "`face_*` SVGs | Andrew | Remove it with the shared order form: it writes the text, runs the generator and "
    "emails the changed SVGs + proof PNG to the fabricator; Andrew (or the customer) only answers yes/no on the proof |\n"
    "| Pairing the hardware bag with the fabricator's sheets | Andrew (only while the fabricator does not stock "
    "the bags) | Remove it: the supplier ships pre-counted bags labelled by kit SKU to the fabricator in bulk, "
    "or straight to the customer |\n"
    "| First article / test cut (pin press fit in walnut, finger-joint fit, lid lift-off fit, hip-fin angle) | "
    "Andrew (once) | Fold it into the single batched test-cut order (tolerance combs + coupons for every kit), "
    "record the fits and re-run the kit |\n\n"
    "No stain or paint by us. Optional finish (customer): one wipe of Danish oil or paste wax on the walnut.")


@product
def nurse_lantern(text=INSCRIPTION):
    base, mortise_ring = base_parts()
    lid, z_hole = lid_parts(mortise_ring)
    parts = base + body_parts(text) + lid
    comps = pin_components() + [
        Component("led_tealight", "cyl", (19.0, 16.0), "cream", [Pose((0, 0, Z_DECK))]),
        Component("led_tealight_flame", "cyl", (3.2, 9.0), "brass", [Pose((0, 0, Z_DECK + 16))]),
        Component("brass_ring_38", "torus", (19.0 - 1.3, 1.3), "brass",
                  [Pose((0, 0, z_hole + 5.0 - 1.3 + 19.0 - 1.3), (0, 90, 0))]),
    ]
    top = z_hole + 5.0 - 1.3 + 2 * (19.0 - 1.3) + 1.3
    z_cap = Z_CF + T6 + CH + T6 + 2 * T3
    labels = panel_texts(text)
    return Product(
        "nurse-lantern", "Nurse Appreciation Lantern", 119, "gift",
        f"Florence-Nightingale-style flat-pack lantern, {BL:.0f} x {BL:.0f} mm base, {z_cap:.0f} mm "
        f"to the cap ({top:.0f} mm to the top of the brass ring); {BL / 25.4:.1f} x {BL / 25.4:.1f} x {top / 25.4:.1f} in. "
        f"Finger-jointed walnut frame walls on a walnut bracket-foot base, maple faces with arched windows "
        f"and walnut trim, frosted acrylic panes lit by a battery LED tealight, a heartbeat line and "
        f"\"{text}\" engraved round the four faces, and a lift-off hip roof with a cupola and brass ring.",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "16 x brass dowel pins 3 mm x 16 mm (plus 2 spare) - press fit in the walnut walls",
            "1 x warm-white flameless LED tealight, 38 mm dia, CR2032 battery (included), ideally with a 6 h timer",
            "1 x brass split ring 38 mm (1-1/2 in)",
            "Wood glue, 1 oz (for the lid / roof / cap and the arch trim)",
        ],
        assembly=[
            "Peel the protective film off the four frosted acrylic panes. Handle them by the edges.",
            "Base: push the four walnut aprons into the deck's finger joints (bracket-foot cut-outs at the "
            "bottom, the long aprons front and back) and into each other at the corners. Tap home with a block of wood.",
            "Walls: lay one maple face (engraved side up) on the table, glue a walnut arch trim on it so the "
            "trim lines up with the two arched windows, and let it set 15 min. Do the same for all four faces.",
            "Stack each wall from the outside in: maple face (engraving outward), walnut frame wall, acrylic pane. "
            "Push a brass pin through each of the 4 corner holes from the outside until it is flush with the inside "
            "of the pane (about 3 mm of brass stays proud on the outside). The pins are a press fit in the walnut.",
            "Join the four walls at their finger-jointed corners, in this order round the lantern: "
            f"\"{labels[0]}\" front, \"{labels[1]}\" right, then back and left. "
            "Drop the wall tabs into the 8 mortises in the base deck.",
            "Lid: slide the two hip fins together at their centre slots (an X) and stand their bottom tabs in the "
            "eaves plate's diagonal mortises. Put the cupola floor on the fins' top tabs. Glue.",
            "Lay the four maple roof panels on the eaves, sloping up to the cupola floor, and glue their sloping "
            "edges to the hip fins (the fins stand a little proud like roof ridges).",
            "Cupola: join the four small walnut walls at their corners and push their tabs into the cupola floor. "
            "Press cap_1 onto the top tabs, then glue cap_2 and cap_3 on top, centred. Push the bail's tab down "
            "through cap_3 and cap_2 and glue. Thread the brass ring through the bail hole. Let the lid dry 1 h.",
            "Switch the LED tealight on and stand it in the middle of the deck. Lower the lid onto the walls so the "
            "wall-top tabs drop into the eaves plate. To change the battery, lift the lid off by the ring.",
        ],
        sample_text=text,
        personalization="Inscription round the four faces (split at the em dash: front / right / back / left, "
                        "about 22 characters per face), e.g. a ward, unit or nurse's name",
        process_notes=(
            "Price $119 is an estimate, not a costed figure (layered wooden LED lanterns retail about $70-150; "
            "this one has 4 sheets of hardwood + 1 acrylic and brass hardware). "
            "Sheets (12 x 20 in): walnut 6.4 mm x 2 (4 walls on one; base, eaves, fins, cupola floor, cap, bail on "
            "the other), walnut 3.2 mm x 1 (4 arch trims, 4 cupola walls, 2 cap steps), maple 3.2 mm x 1-2 (4 faces + "
            "4 roof panels; a tight nest fits one sheet), frosted acrylic 3 mm x 1 (4 panes). "
            "All engraving is on the top (outward) face of the 4 maple faces only. "
            "The arch trim is a 3.2 mm walnut strip: cut it slowly and pack it flat in its sheet. "
            "Lid fit: the eaves mortises have 0.4 mm extra clearance so the lid lifts straight off. "
            "Pin holes are 2.9 mm in walnut (press fit) and 3.2 mm in maple/acrylic (slip). "
            "Needs a test cut: pin press fit, finger joints, the lid lift-off fit and the hip-fin roof angle. "
            "The 3D render shows the lantern unlit; the real one glows through the frosted panes."
            + FULFILMENT_TOUCH),
    )
