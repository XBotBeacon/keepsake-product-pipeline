"""Advanced flat-pack kit: film-festival clapperboard trophy.

Concept: 09_Ideabook/concepts/round5/34-clapperboard.png (round5/PROMPT.md concept 34).

A layered walnut / maple / walnut slate board (gold-filled engraving) stands in a slotted
walnut base with a gold mirror-acrylic accent layer. On top sits the fixed lower clapper bar
and, hinged at its left end on a brass Chicago screw, the swinging upper clapper stick. Both
sticks are the same 4-layer stack (back to front): walnut 3 / maple 3 spine / white acrylic 3 /
black acrylic 3 with slanted windows, so the white layer shows through as the stripes.
Two walnut hinge cheeks sandwich the left ends of both sticks; the screw passes through the
front cheek, the upper stick and the back cheek, so the stick swings and holds its angle by
friction.

Rotation proof: the upper stick's pivot end is a semicircle centred on the pin with radius =
half the stick height, and the pin sits at the stick's mid-height, so when the stick swings up
(CCW) no part of it ever passes below the top edge of the lower bar.

2D frames: board parts x across (0 = centre), y up from the base top. Stick/bar parts are
defined with their own origin (see each function). World: front faces -Y.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import model
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ------------------------------------------------------------------ materials
# Same definition as kit_controller_trophy.py (setdefault: whichever kit imports first wins,
# they are identical), plus a 3 mm version of the same gloss-black cast acrylic.
model.MATERIALS.setdefault("acrylic_black_6", dict(
    t=6.0, label='Cast acrylic, gloss black 6 mm (1/4")', render="black_metal", laser=True))
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (1/8")', render="black_metal", laser=True))
# white acrylic: the existing acrylic_white_3 (also used by kit_drum_kit_trophy.py)

tW3, tW6, tM3 = T("walnut_3"), T("walnut_6"), T("maple_3")
tK3, tH3, tG3 = T("acrylic_black_3"), T("acrylic_white_3"), T("acrylic_gold_3")

# ------------------------------------------------------------------ parameters
BOARD_TEXT = "SILVER SAGE FILM FESTIVAL — BEST SHORT FILM 2026"
OPEN_ANGLE = 13.0             # display angle of the clapper stick (degrees)

# ------------------------------------------------------------------ key dimensions (mm)
BOARD_W, BOARD_H = 250.0, 150.0
NOTCH_D, NOTCH_H, NOTCH_N = 3.0, 9.0, 5          # decorative side notches (maple shows)
BOARD_TAB_W, BOARD_TAB_X = 44.0, 72.0            # 2 tabs into the base, centred at +-X

BASE_L, BASE_D = 300.0, 84.0
STEP_L, STEP_D = 282.0, 68.0
# base stack bottom -> top: walnut 6, walnut 6, gold mirror 3, walnut 6 (slotted), walnut 6 step (slotted)
Z_BASE = [0.0, tW6, 2 * tW6, 2 * tW6 + tG3, 3 * tW6 + tG3]
Z0 = 4 * tW6 + tG3                                # base top = board bottom (28.6)
TAB_DEPTH = 2 * tW6 - 0.5                        # tab stops 0.5 mm above the gold layer

BAR_X0, BAR_X1 = -140.0, 135.0                   # lower bar extent (world x)
BAR_H = 32.0
STICK_H = 30.0
PIN_X = -122.0
FRAME = 2.6                                      # black rim above/below the stripes
STRIPE_W, STRIPE_SLANT = 20.0, 30.0              # stripe width (horizontal), slant from vertical
SPINE_TAB_W, SPINE_TAB_D, SPINE_TAB_X = 30.0, 10.0, 70.0

CHEEK_X0, CHEEK_W = -141.0, 47.0
CHEEK_H = BAR_H + STICK_H + 2.0
PIN_HOLE_CHEEK, PIN_HOLE_STICK = 5.2, 5.7        # 3/16 in (4.8-5.0 mm) Chicago-screw post

# depth stack (world y = back face of each layer; thickness goes toward -Y)
Y_CORE = tM3 / 2                                  # board core / stick spine plane (centred on y=0)
Y_BOARD_BACK = Y_CORE + tW6
Y_BOARD_FRONT = Y_CORE - tM3
Y_ST_BACK = Y_CORE + tW3                          # stick walnut back layer
Y_ST_WHITE = Y_CORE - tM3
Y_ST_BLACK = Y_ST_WHITE - tH3
Y_ST_FRONT = Y_ST_BLACK - tK3                     # front face of the sticks
Y_CHEEK_F = Y_ST_FRONT                            # front cheek back face
Y_CHEEK_B = Y_ST_BACK + tW6                       # back cheek back face
STACK = Y_CHEEK_B - (Y_CHEEK_F - tW6)             # what the Chicago screw clamps (~25.2 mm)

Z_BAR = Z0 + BOARD_H                              # lower bar bottom (world z)
Z_PIN = Z_BAR + BAR_H + STICK_H / 2


# ------------------------------------------------------------------ helpers
def wrap_text(s, font, max_w, max_h, max_lines=5, cap_max=19.0, cap_min=7.0):
    """Greedy word-wrap + largest cap height that fits a max_w x max_h block.
    An em dash stays at the end of the line before it."""
    words = s.split()
    toks = []
    for w in words:
        if w in ("—", "-", "–") and toks:
            toks[-1] += " " + w
        else:
            toks.append(w)
    cap = cap_max
    while cap >= cap_min:
        lines, cur = [], ""
        for tk in toks:
            trial = (cur + " " + tk).strip()
            if cur and G.text_width(trial, font, cap) > max_w:
                lines.append(cur)
                cur = tk
            else:
                cur = trial
        lines.append(cur)
        gap = cap * 0.62
        block_h = len(lines) * cap + (len(lines) - 1) * gap
        if (len(lines) <= max_lines and block_h <= max_h
                and all(G.text_width(l, font, cap) <= max_w for l in lines)):
            return lines, cap, gap
        cap -= 0.5
    raise ValueError(f"board text too long to fit: {s!r}")


def stripe_windows(x0, x1, h, slant_sign):
    """Slanted parallelogram windows inside the band x0..x1, y FRAME..h-FRAME.
    Only windows that are (nearly) whole are kept, so no slivers are cut."""
    y0, y1 = FRAME, h - FRAME
    band = G.rect(x1 - x0, y1 - y0, x0, y0)
    sh = slant_sign * (y1 - y0) * math.tan(math.radians(STRIPE_SLANT))
    out = []
    x = x0 - abs(sh)
    while x < x1 + abs(sh):
        p = Polygon([(x, y0), (x + STRIPE_W, y0), (x + STRIPE_W + sh, y1), (x + sh, y1)])
        c = p.intersection(band)
        if c.area > 0.8 * p.area:
            out.append(c)
        x += 2 * STRIPE_W
    return unary_union(out)


def stick_layers(prefix, outline, windows, hole, spine, label):
    """4-layer stick stack. Returns (parts, (y_back per layer))."""
    blk = outline.difference(unary_union([windows, hole]) if hole is not None else windows)
    o = outline.difference(hole) if hole is not None else outline
    return [
        Part(f"{prefix}_back", "walnut_3", o,
             note=f"{label}: rear walnut layer."),
        Part(f"{prefix}_spine", "maple_3", spine,
             note=f"{label}: maple spine (light line on the edge)."),
        Part(f"{prefix}_white", "acrylic_white_3", o,
             note=f"{label}: white layer, shows through the black layer's windows as the stripes."),
        Part(f"{prefix}_black", "acrylic_black_3", blk,
             note=f"{label}: gloss-black front layer with slanted stripe windows."),
    ]


# ------------------------------------------------------------------ board
def board_parts(board_text):
    W, H = BOARD_W, BOARD_H
    body = G.rect(W, H, -W / 2, 0)
    pitch = H / NOTCH_N
    notches = unary_union([G.rect(NOTCH_D, NOTCH_H, sx, pitch * (i + 0.5) - NOTCH_H / 2)
                           for i in range(NOTCH_N) for sx in (-W / 2, W / 2 - NOTCH_D)])
    tabs = unary_union([G.rect(BOARD_TAB_W, TAB_DEPTH + 0.5, sx * BOARD_TAB_X - BOARD_TAB_W / 2, -TAB_DEPTH)
                        for sx in (-1, 1)])
    panel = unary_union([body.difference(notches), tabs])
    pockets = unary_union([G.rect(SPINE_TAB_W + SLOT_CLEARANCE, SPINE_TAB_D + 0.5,
                                  sx * SPINE_TAB_X - (SPINE_TAB_W + SLOT_CLEARANCE) / 2, H - SPINE_TAB_D - 0.5)
                           for sx in (-1, 1)])
    core = unary_union([body, tabs]).difference(pockets)

    font = "sans"
    lines, cap, gap = wrap_text(board_text, font, W - 2 * 24 - 2 * NOTCH_D, H - 2 * 18)
    block_h = len(lines) * cap + (len(lines) - 1) * gap
    y = H / 2 + block_h / 2
    txt = []
    for ln in lines:
        y -= cap
        txt.append(G.text(ln, font, cap, 0, y, "center", tracking=cap * 0.06))
        y -= gap
    eng = G.fit_block_center(unary_union(txt), 0, H / 2)
    eng = eng.intersection(panel.buffer(-1.0))

    return [
        Part("board_front", "walnut_6", panel, engrave=eng, engrave_render="eng_gold",
             poses=[upright(0, Y_BOARD_FRONT, Z0)],
             note="Engraved front of the slate. Engraving is done THROUGH the masking (leave the mask on); "
                  "the customer rubs gold into it, then peels the mask. Notched side edges show the maple core."),
        Part("board_core", "maple_3", core,
             poses=[upright(0, Y_CORE, Z0)],
             note="Maple core. The two notches in its top edge become pockets for the lower bar's spine tabs."),
        Part("board_back", "walnut_6", panel,
             poses=[upright(0, Y_BOARD_BACK, Z0)],
             note="Plain back of the slate (the same outline as the front)."),
    ], lines, cap


# ------------------------------------------------------------------ clapper bar + stick
def lower_bar_parts():
    """Shapes in world-x coordinates, y = 0 at the bar bottom."""
    L = BAR_X1 - BAR_X0
    outline = G.rrect(L, BAR_H, 2.0, BAR_X0, 0)
    win = stripe_windows(CHEEK_X0 + CHEEK_W + 3, BAR_X1 - 4, BAR_H, +1)
    tabs = unary_union([G.rect(SPINE_TAB_W, SPINE_TAB_D + 0.5, sx * SPINE_TAB_X - SPINE_TAB_W / 2, -SPINE_TAB_D)
                        for sx in (-1, 1)])
    spine = unary_union([outline, tabs])
    parts = stick_layers("lower_bar", outline, win, None, spine, "Fixed lower clapper bar")
    ys = [Y_ST_BACK, Y_CORE, Y_ST_WHITE, Y_ST_BLACK]
    for p, yb in zip(parts, ys):
        p.poses = [upright(0, yb, Z_BAR)]
    parts[1].note += " Its two tabs drop into the pockets in the top of the board core."
    return parts


def upper_stick_parts():
    """Shapes with the origin at the pin centre; the stick runs along +x.
    Posed by rotating about the pin (world Y axis) by OPEN_ANGLE."""
    r = STICK_H / 2
    L = BAR_X1 - PIN_X
    outline = unary_union([G.circle(0, 0, r, 64), G.rrect(L, STICK_H, 2.0, 0, -r)])
    hole = G.circle(0, 0, PIN_HOLE_STICK / 2, 32)
    # windows in a frame whose y runs 0..STICK_H -> shift down by r
    win = affinity.translate(stripe_windows(CHEEK_X0 + CHEEK_W + 3 - PIN_X, L - 4, STICK_H, -1), 0, -r)
    parts = stick_layers("clapper_stick", outline, win, hole, outline.difference(hole), "Swinging clapper stick")
    ys = [Y_ST_BACK, Y_CORE, Y_ST_WHITE, Y_ST_BLACK]
    for p, yb in zip(parts, ys):
        p.poses = [Pose((PIN_X, yb, Z_PIN), (90, -OPEN_ANGLE, 0))]
    return parts


def cheek_parts():
    """Two walnut hinge cheeks; shapes in world-x coords, y = 0 at the bar bottom."""
    x0, w, h = CHEEK_X0, CHEEK_W, CHEEK_H
    ch = 18.0
    poly = Polygon([(x0, 0), (x0 + w, 0), (x0 + w, h - ch), (x0 + w - ch, h), (x0, h)])
    poly = poly.buffer(-2.5, join_style="round").buffer(2.5, join_style="round", quad_segs=8)
    pin_y = BAR_H + STICK_H / 2
    hole = G.circle(PIN_X, pin_y, PIN_HOLE_CHEEK / 2, 32)
    slots = unary_union([G.rrect(3.2, 10.0, 1.5, x0 + 5.5, yy) for yy in (pin_y - 22, pin_y + 6)]
                        + [G.rrect(3.2, 10.0, 1.5, x0 + w - 8.7, yy) for yy in (5.0, 19.0)])
    front = poly.difference(unary_union([hole, slots]))
    back = poly.difference(hole)
    return [
        Part("hinge_cheek_front", "walnut_6", front,
             poses=[upright(0, Y_CHEEK_F, Z_BAR)],
             note="Front hinge plate; glue to the lower bar's black face only (its lower part)."),
        Part("hinge_cheek_back", "walnut_6", back,
             poses=[upright(0, Y_CHEEK_B, Z_BAR)],
             note="Rear hinge plate; glue to the lower bar's walnut back only."),
    ]


# ------------------------------------------------------------------ base
def base_parts():
    outer = G.rrect(BASE_L, BASE_D, 3.0, -BASE_L / 2, -BASE_D / 2)
    step = G.rrect(STEP_L, STEP_D, 3.0, -STEP_L / 2, -STEP_D / 2)
    sw = BOARD_TAB_W + SLOT_CLEARANCE
    sd = 2 * tW6 + tM3 + SLOT_CLEARANCE
    yc = (Y_BOARD_BACK + (Y_BOARD_FRONT - tW6)) / 2       # board stack centre (world y)
    slots = unary_union([G.rect(sw, sd, sx * BOARD_TAB_X - sw / 2, yc - sd / 2) for sx in (-1, 1)])
    gold = G.rrect(BASE_L, BASE_D, 3.0, -BASE_L / 2, -BASE_D / 2)
    return [
        Part("base_layer_solid", "walnut_6", outer,
             poses=[Pose((0, 0, Z_BASE[0])), Pose((0, 0, Z_BASE[1]))],
             note="2 identical bottom layers."),
        Part("base_gold_accent", "acrylic_gold_3", gold,
             poses=[Pose((0, 0, Z_BASE[2]))],
             note="Gold mirror acrylic accent layer (the gold line round the base). Peel both films."),
        Part("base_layer_slotted", "walnut_6", outer.difference(slots),
             poses=[Pose((0, 0, Z_BASE[3]))],
             note="Slotted layer above the gold line."),
        Part("base_step_slotted", "walnut_6", step.difference(slots),
             poses=[Pose((0, 0, Z_BASE[4]))],
             note="Smaller top step, same slots."),
    ]


def components():
    comps = []
    # Chicago screw: post through the stack, a domed-look head on each side
    comps.append(Component("chicago_screw_post", "cyl", (2.4, STACK), "brass",
                           [Pose((PIN_X, Y_CHEEK_B, Z_PIN), (90, 0, 0))]))
    comps.append(Component("chicago_screw_head_front", "cyl", (5.5, 2.2), "brass",
                           [Pose((PIN_X, Y_CHEEK_F - tW6, Z_PIN), (90, 0, 0))]))
    comps.append(Component("chicago_screw_head_back", "cyl", (5.5, 2.2), "brass",
                           [Pose((PIN_X, Y_CHEEK_B + 2.2, Z_PIN), (90, 0, 0))]))
    return comps


# ------------------------------------------------------------------ product
def build(board_text=BOARD_TEXT):
    bparts, lines, cap = board_parts(board_text)
    parts = bparts + lower_bar_parts() + upper_stick_parts() + cheek_parts() + base_parts()
    a = math.radians(OPEN_ANGLE)
    L = BAR_X1 - PIN_X
    tip_top = Z_PIN + L * math.sin(a) + (STICK_H / 2) * math.cos(a)
    total_h = max(tip_top, Z_BAR + CHEEK_H)
    width = max(BASE_L, BAR_X1 - CHEEK_X0)
    summary = (f"Film-festival clapperboard trophy, {width:.0f} mm wide x {total_h:.0f} mm tall (clapper open "
               f"{OPEN_ANGLE:.0f} deg) x {BASE_D:.0f} mm deep. Layered walnut / maple / walnut slate "
               f"({BOARD_W:.0f} x {BOARD_H:.0f} mm) with gold-filled engraving, a fixed lower clapper bar and a "
               f"swinging clapper stick in black and white striped acrylic on walnut and maple, hinged on a solid "
               f"brass Chicago screw, standing in a slotted walnut base with a gold mirror-acrylic line. "
               f"Board text: \"{' / '.join(lines)}\".")
    hardware = [
        f"1 x solid brass Chicago screw (binding post), 3/16 in post (~5 mm), 1 in barrel (25.4 mm) for the "
        f"{STACK:.1f} mm hinge stack, with a ~10-11 mm head on each half",
        "4 x clear self-adhesive bumper feet, 10 mm dia x 2-3 mm (3M Bumpon SJ5302 or similar)",
        "Wood glue (Titebond II), 1 small bottle: walnut and maple layers",
        "Medium CA glue, 5 g: acrylic-to-acrylic and acrylic-to-wood layers in the sticks",
        "Gold fill for the engraving: 1 tube Rub 'n Buff 'Gold Leaf' (or a gold paint marker), plus 2 cotton swabs",
    ]
    assembly = [
        "Leave the paper masking on the walnut board front. Peel the masking film from every acrylic "
        "part, including both faces of the gold mirror layer.",
        "Gold-fill the engraving: rub a little Rub 'n Buff (or gold paint marker) into the engraved letters "
        "through the mask with a cotton swab. Let it dry 15 minutes, then peel the mask off. Wipe stray gold "
        "with a dry cloth.",
        "Base: glue the two solid walnut layers together, then the gold acrylic layer (CA dots), then the slotted "
        "walnut layer and finally the smaller slotted step, centred. Line up the two slots through both top "
        "layers with a spare tab. Clamp or weight it for 30 minutes. Stick the 4 bumper feet underneath.",
        "Slate board: glue the maple core to the back of the engraved front panel (thin coat of wood glue, edges "
        "and tabs aligned, the two pockets at the top). Glue the plain walnut back panel behind it. Clamp flat "
        "for 30 minutes and wipe any squeeze-out out of the top pockets.",
        "Lower clapper bar: glue the walnut back layer to the maple spine (wood glue), then the white acrylic "
        "layer and the black striped layer on the front with CA dots, all outlines aligned. The spine's two tabs "
        "hang below. Do the swinging stick the same way, lining up the pivot holes with the Chicago-screw post.",
        "Push the lower bar's tabs into the pockets on top of the board and glue (wood glue on the tabs). The "
        "hinge end (left) overhangs the board.",
        "Hinge: glue the back hinge cheek on the back of the bar's left end and the front cheek (the one with "
        "slots) on the front, bottom edges level with the bar bottom. Keep glue BELOW the bar's top edge so the "
        "stick can turn. Let it set 30 minutes.",
        "Slide the clapper stick's round end between the two cheeks, push the Chicago-screw post through the "
        "front cheek, the stick and the back cheek, and screw the other half in from behind. Tighten until the "
        "stick holds any angle you set (a drop of wax on the stick's round end makes it smoother).",
        "Push the board's two tabs into the base slots. Leave it dry-fit or add a drop of glue in each slot.",
    ]
    process = (
        "Price $129 is a guess at retail for a 300 mm walnut-and-acrylic trophy kit with a brass hinge; it needs a "
        "costing pass. "
        "BOARD TEXT is a parameter: build(board_text=...) in kit_clapperboard.py (module constant BOARD_TEXT). It "
        "is word-wrapped automatically (an em dash stays on the line before it) and sized to the largest cap height "
        f"that fits; the sample wraps to {len(lines)} lines at {cap:.1f} mm caps in Bahnschrift. "
        "ENGRAVING is on the board's TOP (front) face only, so no mirrored files are needed. "
        "GOLD LETTERS: the concept shows gold text on walnut. Engraved walnut is dark brown, so the gold is a "
        "mask-and-fill by the customer: the fabricator engraves through the paper masking and leaves it on; the "
        "customer rubs gold wax in and peels the mask (recipe in the assembly). Without the fill the letters read "
        "dark brown (still legible). Alternative with zero customer finishing: a gold mirror acrylic text inlay, "
        "but that is many tiny letter parts. "
        "STRIPES are flat: the black 3 mm front layer has slanted windows and the white 3 mm layer behind shows "
        "through (stripes sit 3 mm recessed). Upper and lower stripes slant opposite ways like a real slate. "
        "HINGE: the stick's pivot end is a semicircle on the pin, so it can swing up without touching the lower "
        "bar. Friction from the Chicago screw holds the angle; the stick stack is the same thickness as the gap "
        f"between the cheeks ({STACK - 2 * tW6:.1f} mm). NEEDS A TEST CUT: check the screw clamp (3.2 mm ply "
        "and 3 mm acrylic both vary) and that the stick neither binds nor flops; a paper or PTFE washer fixes "
        "either. "
        "Sheets: walnut 6 mm (board front/back, cheeks, 4 base layers: 2 sheets), walnut 3, "
        "maple 3, white acrylic 3, black acrylic 3, gold mirror acrylic 3. Largest part: base layer 300 x 84 mm; "
        "board 250 x 162 mm with tabs; sticks 275 x 32 mm.")
    process += (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all parts, leave the paper mask ON the engraved board front, pack the sheets with a "
        "printed assembly sheet / QR | Fabricator (e.g. Pololu) | Everything comes off the laser finished: no "
        "sanding, staining or gluing by us. Personalization is only the board front file (one SVG per order) |\n"
        "| Chicago screw, bumper feet, glue, Rub 'n Buff | Hardware supplier (e.g. Amazon / McMaster / "
        "Tandy Leather for Chicago screws) | Pre-counted bag drop-shipped to the fabricator or straight to "
        "the customer |\n"
        "| Gold-filling the engraving (10 min) | Customer | Recipe in the assembly steps; optional (letters stay "
        "dark brown without it) |\n"
        "| Laminating board, base and sticks, fitting the hinge (about 1 h + glue drying) | Customer | Video via QR |\n"
        "| Order intake: type the board text, run `python run_kits.py clapperboard`, send the board SVG | Andrew | "
        "Remove it with a web form that writes BOARD_TEXT, runs the generator and emails the file to the "
        "fabricator |\n"
        "| First-batch test cut (hinge friction, slot fit, gold fill) | Andrew (once) | Ask Pololu for one sample "
        "before listing |\n"
        "| Bagging hardware with the boards | Andrew (only if the fabricator will not stock bags) | Ask Pololu to "
        "stock pre-counted bags, or ship the bag separately from the supplier |\n"
    )
    return Product(
        "clapperboard", "Clapperboard Trophy (Film Festival)", 129, "award", summary, parts,
        components=components(), hardware=hardware, assembly=assembly,
        sample_text=board_text,
        personalization="Board text: festival / award / year, up to about 60 characters (wraps to 2-5 lines "
                        "automatically).",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


@product
def clapperboard():
    return build(BOARD_TEXT)
