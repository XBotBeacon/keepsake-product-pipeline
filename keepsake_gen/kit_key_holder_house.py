"""Profit kit (round 14, #173): house-shaped key holder, one walnut panel with a CUT-OUT heart window, "HOME"
engraved, and 4 brass hooks.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 173 (built from the text): a walnut house-shaped key holder
with 4 brass hooks and a cut-out heart window, engraved "HOME", by the front door.

  panel  x1, walnut 3.2, a house (walls, gable roof with eaves, chimney), a heart window cut through in the gable,
         HOME engraved on the wall, 4 hook holes along the bottom and 1 fixing hole under the heart.
  hooks  4 bought brass single-prong hooks; each one's screw goes through the panel into a wall plug, so the hooks
         also hold the panel to the wall (plus 1 brass round-head screw at the top).

Not personalised (HOME on every panel), so no CSV batch.
Different from `closing-key-holder` (round 7: a 10-part layered realtor gift with a mail shelf and a personalised
family/address engraving): this is one part, not personalised.
World: panel on the wall plane y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r13_home as H
import r14_family as F
from builders import T, upright
from model import Component, Pose, Part, Product
from products import product

SLUG = "key-holder-house"
WORD = "HOME"
MAT = "walnut_3"
t = T(MAT)
BW, WALL_H = 210.0, 108.0        # wall width, height of the walls (eaves line)
EAVE = 12.0                      # roof overhang each side
ROOF_H = 76.0                    # eaves to ridge
ROOF_T = 16.0                    # roof band depth at the eaves (the overhang)
CHIM = (136.0, 24.0, 46.0)       # chimney x (from the left wall), width, height above its roof foot
HEART_W = 40.0
WORD_CAP = 16.0
HOOK_Z = 24.0
HOOK_D = 4.4                     # #8 screw clearance
PRICE = 46.0
HW_COST = 4 * 0.85 + 5 * 0.06 + 0.12 + 0.10   # ESTIMATE: 4 brass single-prong hooks + screws, 5 wall plugs, 1 brass screw, bag
BOX = 4.0
W_ALL = BW + 2 * EAVE


def outline():
    x0 = EAVE                                         # walls from x0 to x0 + BW
    walls = G.rect(BW, WALL_H + 1.0, x0, 0.0)
    ridge = (W_ALL / 2, WALL_H + ROOF_H)
    roof = Polygon([(0.0, WALL_H - ROOF_T * 0.6), (W_ALL, WALL_H - ROOF_T * 0.6), (W_ALL, WALL_H),
                    ridge, (0.0, WALL_H)])
    cx, cw, chh = CHIM
    # roof height at the chimney's left edge (right slope)
    xl = x0 + cx
    zr = WALL_H + ROOF_H * (W_ALL - xl - cw) / (W_ALL / 2)
    chim = G.rect(cw, chh + 20.0, xl, zr - 20.0)
    g = unary_union([walls, roof, chim]).buffer(1.5, join_style="round").buffer(-1.5, join_style="round")
    return g


def cutouts():
    heart = G.heart(W_ALL / 2, WALL_H + ROOF_H * 0.44, HEART_W)
    hooks = [G.circle(EAVE + BW * f, HOOK_Z, HOOK_D / 2, 32) for f in (0.14, 0.38, 0.62, 0.86)]
    top = G.circle(W_ALL / 2, WALL_H - 6.0, HOOK_D / 2, 32)
    return unary_union([heart, top] + hooks)


def hook_xs():
    return [EAVE + BW * f for f in (0.14, 0.38, 0.62, 0.86)]


def engrave():
    g, _ = H.bold_text(WORD, "serif_bold", WORD_CAP, W_ALL / 2, 0.0, tracking=6.0)
    return G.fit_block_center(g, W_ALL / 2, 66.0)


NOTES_HEAD = """Profit-designed round 14 kit: ONE walnut part. The heart window is CUT (round 14 rule: prefer cut shapes); only HOME is engraved (Georgia Bold 16 mm caps, one ~2.8 sq in block). The 4 brass hooks are the fixing: each hook's screw passes through a 4.4 mm hole in the panel into a wall plug, and one brass round-head screw just under the eaves line, below the heart, holds the top. No spacer layers, no glue.

Wording exact: "HOME".

Related catalog item: `closing-key-holder` (round 7) is a 10-part layered realtor gift (panel, maple trims, slot-together mail shelf, keyhole strips) with a personalised family name and address. This kit is the simple one-part retail version.

Load: keys hang on the hooks, and the hooks' screws go into the wall (plugs supplied for drywall), so the thin 3.2 mm panel only has to stay flat; it never carries the keys' weight.

Size and price decision: the first draft (10 in wide, 18 mm HOME) made 44% at $44. Cut length, the engraved block and the 4 brass hooks (~$3.90 a set) drive the cost, so the panel is 9.2 in wide (234 x 194 mm) with a 16 mm HOME: 50.5% at $46. Cheaper steel hooks would add ~4 points but lose the brass look the concept asks for.

Decision for Andrew: hooks. I specified plain brass single-prong (robe-style) hooks with one #8 screw each, about 1 in projection; any catalog brass hook with a single centre screw fits the 4.4 mm holes.
"""

TOUCH = [
    ("Cut and engrave the panel (walnut 3.2), bag the hooks, screws and plugs, pack with a card",
     "Fabricator (e.g. Pololu)", "One material, one part, same file every order"),
    ("Brass hooks, wall plugs, brass screw", "Hardware supplier, drop-shipped to the fabricator", "Stock items"),
    ("Nothing per order", "Andrew", "Not personalised"),
    ("Mark, drill, plug, screw on the hooks", "Customer", "Pencil, drill with a 6 mm bit, screwdriver"),
]


def hook(name, x, z):
    """Brass single-prong hook (render): round base plate on the panel front, arm out and up."""
    y0 = -t
    return [Component(f"{name}_base", "cyl", (7.0, 3.0), "brass", [Pose((x, y0, z), (90, 0, 0))]),
            Component(f"{name}_arm", "box", (5.0, 24.0, 5.0), "brass", [Pose((x - 2.5, y0 - 27.0, z - 2.5))]),
            Component(f"{name}_tip", "box", (5.0, 5.0, 13.0), "brass", [Pose((x - 2.5, y0 - 27.0, z - 2.5))])]


@product
def key_holder_house():
    shape = outline().difference(cutouts())
    part = Part("house_panel", MAT, shape, engrave=engrave(), poses=[upright(-W_ALL / 2, 0.0, 0.0)],
                note="Walnut 3.2 house panel: heart window cut through, HOME engraved on the front (top) face, 4 hook "
                     "holes + 1 fixing hole (4.4 mm).")
    comps = []
    for i, x in enumerate(hook_xs()):
        comps += hook(f"hook_{i + 1}", x - W_ALL / 2, HOOK_Z)
    comps.append(Component("top_screw_head", "cyl", (4.5, 2.0), "brass", [Pose((0.0, -t, WALL_H - 6.0), (90, 0, 0))]))
    # a key ring and key on hook 2 (render prop)
    kx = hook_xs()[1] - W_ALL / 2
    comps += [Component("key_ring", "torus", (11.0, 1.2), "brushed_alu", [Pose((kx, -t - 22.0, HOOK_Z - 9.0), (90, 0, 0))]),
              Component("key", "box", (12.0, 2.0, 38.0), "brass", [Pose((kx - 6.0, -t - 23.0, HOOK_Z - 58.0))])]
    zmax = shape.bounds[3]
    summary = (f"House key holder: one walnut panel {W_ALL:.0f} x {zmax:.0f} x {t} mm ({W_ALL / 25.4:.1f} x "
               f"{zmax / 25.4:.1f} in) with a heart window cut through, \"{WORD}\" engraved and 4 brass hooks that "
               "screw through it into the wall.")
    prod = Product(
        SLUG, "House Key Holder", PRICE, "home", summary, [part], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["4 x brass single-prong wall hooks, ~1 in (25 mm) projection, each with one #8 x 1-1/4 in brass screw",
                  "5 x wall plugs for #8 screws (drywall/masonry)",
                  "1 x #8 x 1-1/4 in brass round-head screw (top fixing)"],
        assembly=[
            "Hold the panel on the wall where it goes (about 1.4 m to the hook row), level it, and mark the 5 holes "
            "through the panel with a pencil.",
            "Drill the 5 marks for the plugs (6 mm bit for most plugs) and tap the plugs in flush.",
            "Fix the top: drive the brass round-head screw through the hole under the heart, snug, not tight.",
            "Screw each brass hook through its hole in the panel into its plug; stop when the hook is upright and the "
            "panel is held flat.",
        ],
        sample_text=WORD,
        personalization="None (HOME on every panel).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W_ALL
    return F.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=BOX,
                    market="wooden house-shaped key holders with 3-5 hooks sell for about $25-55 on Etsy; walnut with "
                           "brass hooks mostly $38-55",
                    hw_note="(4 brass hooks, plugs, screw) ")
