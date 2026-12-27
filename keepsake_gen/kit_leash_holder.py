"""Profit kit (round 13, #153): walnut leash holder: wall panel with a CUT-OUT paw, engraved "WALK TIME" and 3 brass
hooks.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 153 (no concept picture yet; built from the text).

ONE laser part: walnut ply 6.4 mm panel with a cut-through paw print (toes + pad), "WALK TIME" engraved in bold sans,
3 hook screw holes and 2 mounting holes. 3 bought solid-brass single-prong hooks screw THROUGH the panel into wall
plugs, so the hooks' load goes into the wall, not into the ply.

Parameters: WORDS ("WALK TIME").
World: panel on the wall plane y = 0, front toward -Y, bottom at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import r13_home as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "leash-holder"
WORDS = "WALK TIME"
MAT = "walnut_6"
PW, PH = 230.0, 95.0            # 9.1 x 3.7 in
PAW_C, PAW_S = (44.0, 47.5), 60.0
HOOK_X, HOOK_Z = (112.0, 154.0, 196.0), 28.0
MOUNT = [(14.0, PH - 14.0), (PW - 14.0, PH - 14.0)]
SCREW_D = 4.5
CAP = 12.0
PRICE = 52
HW_COST = 3 * 1.25 + 5 * 0.10 + 0.30   # ESTIMATE: 3 solid-brass single hooks (bulk), 5 screws + wall plugs, card


def panel_shape():
    paw = H.paw(*PAW_C, PAW_S)
    holes = [G.circle(x, HOOK_Z, SCREW_D / 2, 24) for x in HOOK_X] + [G.circle(x, z, SCREW_D / 2, 24) for x, z in MOUNT]
    return G.rrect(PW, PH, 8.0).difference(unary_union([paw] + holes))


def engrave(words=WORDS):
    cx = (HOOK_X[0] + HOOK_X[-1]) / 2
    g, _ = H.bold_text(words, "sans_bold", CAP, cx, 58.0, max_w=PW - 105, tracking=1.5)
    return g


def hook(x, z, y0):
    """Brass single-prong hook (render): round rose, arm angled up 30 degrees, ball end."""
    import math
    arm = 34.0
    a = math.radians(30)
    tip = (x, y0 - 6.0 - arm * math.cos(a), z + arm * math.sin(a))
    return [Component("hook_rose", "cyl", (8.0, 6.0), "brass", [Pose((x, y0, z), (90, 0, 0))]),
            Component("hook_arm", "cyl", (2.6, arm), "brass", [Pose((x, y0 - 6.0, z), (60, 0, 0))]),
            Component("hook_ball", "cyl", (4.0, 5.0), "brass", [Pose((tip[0], tip[1] + 2.5, tip[2]), (60, 0, 0))])]


NOTES_HEAD = """Profit-designed round 13 kit: ONE flat part plus 3 catalog hooks. The paw is CUT through (the wall shows
through it); only the two words are engraved (one ~2.4 sq in block).

**Hooks:** 3 x solid-brass single-prong wall hooks with a round rose (about 18 mm rose, 35-40 mm projection, one
centre screw), the common "brass robe/coat hook" catalog item. Their screws (supplied with plugs) go through the
panel into the wall, so the panel only spaces and positions them; a 4.5 mm hole is cut for each.

**Indoor product** (by the door). No finish needed; raw walnut.

**Differences from the concept / decisions:** concept size not given: 9.1 x 3.7 in, 6.4 mm walnut so it looks solid
on the wall. 3.2 mm walnut would cost ~$5 less but looks flimsy next to brass hooks.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the panel (walnut 6.4 mm), pack with the hardware bag | Fabricator (e.g. Pololu) | One part, one material, no finish |
| Brass hooks, screws, wall plugs | Hardware supplier, drop-shipped to the fabricator | All standard catalog items |
| Optional dog's name instead of WALK TIME | Andrew | Default wording needs no step; a web form that writes WORDS and re-runs `python run_kits.py leash-holder` removes it |
| Drill, plug, screw the hooks through the panel | Customer (10 minutes) | The panel is the drilling template |
"""


@product
def leash_holder(words=WORDS):
    t = T(MAT)
    z0 = 0.0
    panel = Part("leash_panel", MAT, panel_shape(), engrave=engrave(words), poses=[upright(-PW / 2, 0.0, z0)],
                 note="Walnut ply 6.4 mm: paw print CUT THROUGH, WALK TIME engraved on the top (front) face, 3 hook "
                      "holes + 2 mounting holes (4.5 mm).")
    comps = []
    for x in HOOK_X:
        comps += hook(x - PW / 2, HOOK_Z + z0, -t)
    # three leashes hanging from the hooks (render props): a handle loop over the hook arm, the strap below it
    import math
    for i, x in enumerate(HOOK_X):
        xx, col, R = x - PW / 2, ("leather", "navy", "leather")[i], 13.0
        yl = -t - 20.0
        zc = HOOK_Z + (20.0 - 6.0) * math.tan(math.radians(30)) + 2.6 - R
        comps.append(Component(f"leash_{i + 1}_loop", "torus", (R, 2.0), col, [Pose((xx, yl, zc), (90, 0, 0))]))
        comps.append(Component(f"leash_{i + 1}_strap", "box", (12.0, 2.5, 150.0), col,
                               [Pose((xx - 6.0, yl - 1.2, zc - R - 148.0), (0, 0, 0))]))
    summary = (f"Leash holder, {PW:.0f} x {PH:.0f} x {t:.1f} mm ({PW / 25.4:.1f} x {PH / 25.4:.1f} in) plus hooks: a "
               f"walnut wall panel with a cut-out paw print, \"{words}\" engraved and 3 solid-brass hooks.")
    prod = Product(
        SLUG, "Walk Time Leash Holder", PRICE, "pet", summary, [panel], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["3 x solid-brass single-prong wall hooks (round rose ~18 mm, ~38 mm projection) with 1 screw each",
                  "5 x #8 x 1-1/2 in wood screws (3 hook screws are the hooks' own if long enough) + 5 wall plugs"],
        assembly=[
            "Hold the panel level on the wall by the door and mark all 5 holes with a pencil through the panel.",
            "Take the panel away, drill the marks for the wall plugs (6 mm for most plugs) and tap the plugs in. "
            "On a stud you can skip the plugs.",
            "Screw the panel on through the 2 top corner holes.",
            "Screw each brass hook through its hole (rose against the walnut) into its plug until it sits firm and "
            "points up.",
        ],
        sample_text=words,
        personalization="WORDS: one line up to ~12 characters (WALK TIME by default, or a dog's name).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = PW
    notes, _, _ = H.profit_notes(prod, PRICE, "wooden dog-leash holders with hooks sell for about $25-55 on Etsy; "
                                 "hardwood with brass hooks $40-55", hw_note="(3 brass hooks, screws, plugs, card) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
