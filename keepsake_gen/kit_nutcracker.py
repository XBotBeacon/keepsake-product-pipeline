"""Round 13 Christmas kit #142: flat-pack nutcracker soldier - maple front, hidden walnut rear fin, walnut hat/boots.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 142 (no concept picture yet; built from the text).
A generic toy soldier (tall shako hat with plume and brim lip, wide jaw/beard block, epaulettes, arms at the
sides, belt, two legs, boots), not a licensed design. QA redo: the face and body are one unbroken piece.

  front  maple 3.2: the whole soldier seen from the front (arms cut free of the body, a real gap between the
         legs). Engraved: eyes, brows, moustache, jaw line, 6 buttons, belt. A short 3.35 mm slot runs up from
         the top of the leg gap to just under the belt (the cross-lap), nothing above it.
  fin    walnut 3.2: a low rear fin + long foot, running front-back BEHIND the front. It crosses the front only
         below the belt: its slot (down from the top) hugs the front at the hips, the 6 mm nub in front of the
         lap reads as a fly/buckle strip, and its foot sticks out front and back so the soldier stands.
  hat    walnut 3.2 overlay glued on the front's shako (star badge cut through: maple shows as the badge).
  boot   walnut 3.2 overlay x 2 glued on the front's boots.

World: figure centred on the z axis, standing at z = 0, front toward -Y, mm.
"""
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "nutcracker"
MAT_F, MAT_W = "maple_3", "walnut_3"
tf, tw = T(MAT_F), T(MAT_W)
S = 0.9                    # drawn on a 320 mm grid, cut at 90% (about 288 mm tall)
CX = 60.0                  # front piece centre (grid x)
GAP = 10.0                 # visible gap between the legs (grid)
GAP_TOP = 104.0            # top of the leg gap (grid y)
MLAP = 114.0 * S           # cross-lap height (real mm): front slot up to here, fin slot down to here
FIN_TOP = 140.0 * S        # fin top = just over the belt (real mm)
CF = 40.0                  # fin: local x of the front plane
PRICE = 59.0
HW_COST = 0.25             # ESTIMATE: 4 felt dots + 3 glue dots for the overlays


def sc(g):
    return affinity.scale(g, S, S, origin=(0, 0))


def hat_grid():
    c = CX
    shako = X.poly([(c - 23, 250), (c + 23, 250), (c + 26, 300), (c - 26, 300)])
    lip = G.rrect(58, 9, 2, c - 29, 246)
    top = G.rrect(54, 6, 2, c - 27, 296)
    return X.smooth(unary_union([shako, lip, top]), 0.8)


def boot_grid(s):
    c = CX
    x0 = c + GAP / 2 if s > 0 else c - 28
    boot = G.rrect(28 - GAP / 2, 38, 4, x0, 10)
    cuff = G.rrect(28 - GAP / 2 + 4, 9, 2, x0 - 2, 42)
    return X.smooth(unary_union([boot, cuff]), 0.8)


def front_grid():
    c = CX
    parts = [
        G.rrect(116, 12, 3, c - 58, 0),                                        # base
        boot_grid(-1), boot_grid(1),
        *[G.rect(18, 76, c + s * (GAP / 2 + 9) - 9, 46) for s in (-1, 1)],     # legs
        X.poly([(c - 36, 114), (c + 36, 114), (c + 30, 138), (c + 31, 192), (c + 34, 200),
                (c - 34, 200), (c - 31, 192), (c - 30, 138)]),                # jacket
        *[G.rrect(13, 72, 5, c + s * 39.5 - 6.5, 128) for s in (-1, 1)],       # arms (free of the body)
        *[Point(c + s * 38, 124).buffer(8.5) for s in (-1, 1)],                # hands
        *[G.ellipse(c + s * 37, 200, 15, 6.5) for s in (-1, 1)],               # epaulettes
        G.rect(28, 10, c - 14, 196),                                           # collar
        G.rrect(52, 36, 11, c - 26, 190),                                      # jaw / beard block
        G.rrect(42, 46, 7, c - 21, 208),                                       # head
        hat_grid(),
        G.ellipse(c, 308, 8, 12),                                              # plume
    ]
    g = X.smooth(unary_union(parts), 1.0)
    return g.difference(G.rect(GAP, GAP_TOP + 1, c - GAP / 2, -1))            # gap between the legs


def front_shape():
    g = sc(front_grid()).difference(X.lap_slot(CX * S, -1.0, MLAP, tw))
    return X.opening(g, 2.2)


def fin_shape():
    """Low rear fin in its own plane (local x = depth, CF = the front plane). Below the crotch its front edge is
    flush with the front face (it fills the back of the leg gap); from just under the crotch to FIN_TOP it
    stands 6 mm proud (the nub in front of the lap). Foot 36 mm forward and 48 mm back."""
    h = tf / 2 + 0.075
    g = X.poly([(CF - 36, 0), (CF + 48, 0), (CF + 48, 13), (CF + 32, 34), (CF + 16, 96), (CF + 9, FIN_TOP),
                (CF - h - 6.2, FIN_TOP), (CF - h - 6.2, GAP_TOP * S - 8), (CF - h, GAP_TOP * S - 14), (CF - h, 13),
                (CF - 36, 13)])
    g = X.smooth(g, 0.8)
    g = g.difference(X.lap_slot(CF, MLAP, FIN_TOP + 1, tf))
    return X.opening(g, 2.2)


def hat_shape():
    g = sc(hat_grid())
    return g.difference(G.star(CX * S, 274 * S, 7.5, 3.4, 5, 90))


def boot_shape():
    return sc(boot_grid(-1))


def engraving():
    c = CX
    face = [
        *[G.ellipse(c + s * 8.5, 236, 3.0, 3.6) for s in (-1, 1)],                     # eyes
        *[X.stroke([(c + s * 4, 244), (c + s * 14, 246)], 2.6) for s in (-1, 1)],      # brows
        X.poly([(c, 224), (c + 7, 226), (c + 17, 221), (c + 13, 218), (c + 5, 220), (c, 219),
                (c - 5, 220), (c - 13, 218), (c - 17, 221), (c - 7, 226)]),           # moustache
        G.rrect(34, 2.8, 1.3, c - 17, 209),                                           # jaw line (the "mouth")
    ]
    buttons = [Point(c + s * 12, y).buffer(3.3) for s in (-1, 1) for y in (150, 168, 186)]
    belt = G.rect(60, 7, c - 30, 124)
    g = sc(unary_union(face + buttons + [belt]))
    return g.intersection(front_shape().buffer(-0.8))


HEAD = """Round 13 profit kit, QA redo. Concept text: "a flat-pack nutcracker soldier figure made of 2 cross-slotted walnut and maple pieces (cut silhouette, engraved buttons and face), about 30 cm tall, on a shelf". No concept picture yet; built from the text.

Design: a generic toy soldier, not a licensed character. The maple front is the whole figure in one unbroken piece: tall shako with a plume and brim lip, a wide jaw/beard block, epaulettes, arms cut free of the body, two legs with a 9 mm gap, boots. Engraved on the maple: eyes, brows, moustache, jaw line, 6 buttons and the belt (~{eng} sq in, small separate blocks). Walnut gives the colour contrast without large engraved fills: a hat overlay (star badge cut through, so the maple shows as the badge) and two boot overlays that the customer glues on with the supplied glue dots.

Standing: a low walnut rear fin cross-laps with the front only BELOW the belt (front slot up from the leg gap, fin slot down from the hips). Above the belt nothing crosses the front. The fin's 6 mm nub in front of the lap shows as a short walnut strip at the fly; its foot runs 32 mm forward and 43 mm back, and the front's base runs 104 mm side to side.

Pieces: 5 (front, fin, hat, 2 boots), 4 part files, 2 materials. A 2-piece version (no overlays, all maple figure) costs ~$2 less but reads less like a nutcracker.

Test cut: the 3.35 mm lap must be snug; with ~23 mm of lap height, check that the 29 cm figure does not rock forward. If it does, raise FIN_TOP (the nub then shows over the lower jacket)."""

TOUCH = [
    ("Cut front (maple 3.2, engraved) + fin, hat, 2 boots (walnut 3.2), pack flat with felt + glue dots",
     "Fabricator (Pololu)", "Two materials in one order. Comes off the laser finished."),
    ("Felt dots, glue dots", "Hardware supplier / fabricator stock", "Standard 8 mm felt, 10 mm glue dots"),
    ("Assembly: glue on hat + boots, slide the front down onto the fin", "Customer", "2 minutes"),
    ("First article", "Andrew (once)", "Check the lap fit and that it stands; stock SKU after that"),
]


@product
def nutcracker():
    f, fin, hat, boot = front_shape(), fin_shape(), hat_shape(), boot_shape()
    eng = engraving()
    xo = -CX * S
    over = Pose((xo, -tf / 2, 0.0), (90, 0, 0))            # overlays sit on the front face
    dx_right = (GAP / 2 + 28.0) * S                         # left boot (c-28..c-5) -> right boot (c+5..c+28)
    parts = [
        Part("front", MAT_F, f, engrave=eng, poses=[Pose((xo, tf / 2, 0.0), (90, 0, 0))],
             note="Maple front, one unbroken piece; slot up from the leg gap to just under the belt. Face, buttons, "
                  "belt engraved."),
        Part("fin", MAT_W, fin, poses=[Pose((-tw / 2, -CF, 0.0), (90, 0, 90))],
             note="Walnut rear fin + foot; slot down from its top hugs the front at the hips."),
        Part("hat", MAT_W, hat, poses=[over],
             note="Walnut hat overlay, glued on the front's shako; star badge cut through."),
        Part("boot", MAT_W, boot, poses=[over, Pose((xo + dx_right, -tf / 2, 0.0), (90, 0, 0))],
             note="Walnut boot overlay x 2 (symmetric, one file), glued on the front's boots."),
    ]
    H = f.bounds[3]
    comps = [Component("felt_dot", "cyl", (4.0, 0.3), "rubber",
                       [Pose((sx * 44.0, 0.0, -0.3)) for sx in (-1, 1)] + [Pose((0.0, -28.0, -0.3)),
                                                                          Pose((0.0, 40.0, -0.3))])]
    W, D = f.bounds[2] - f.bounds[0], fin.bounds[2] - fin.bounds[0]
    summary = (f"Flat-pack nutcracker soldier, {W:.0f} W x {D:.0f} D x {H:.0f} mm H ({W / 25.4:.1f} x {D / 25.4:.1f} x "
               f"{H / 25.4:.1f} in): a maple front (engraved face, buttons, belt) with glue-on walnut hat and boots, "
               "standing on a hidden walnut rear fin. 5 pieces.")
    prod = Product(
        SLUG, "Flat-Pack Nutcracker Soldier", PRICE, "christmas", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 8 mm (base ends)", "3 x glue dots 10 mm (hat and boot overlays)"],
        assembly=["Peel a glue dot onto the back of the walnut hat and press it onto the maple hat, edges lined up. "
                  "Do the same with the two walnut boots.",
                  "Stand the walnut fin up, its short slotted end toward you.",
                  "Hold the soldier face toward you and lower it so the fin passes up through the gap between the "
                  "legs; the fin's slot slides onto the soldier just below the belt, until both bases sit flat.",
                  "Stick the felt dots under the base ends."],
        sample_text="(no text)", personalization="None (stock item).",
    )
    prod._hw_cost = HW_COST
    import costing
    return X.finish(prod, PRICE, HEAD.replace("{eng}", f"{costing.engrave_sqin(eng):.1f}"), TOUCH,
                    market="wooden nutcracker decor sells for about $30-80; flat/slot-together ones $25-60",
                    hw_note="(felt + glue dots) ")
