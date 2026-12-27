"""Advanced flat-pack kit: weighted mantel stocking holders, sold as a set of names.

Concept: 09_Ideabook/concepts/round8/67-stocking-holders.png (round8/PROMPT.md concept #67): four holders on
a mantel, each a stepped walnut base (big lower block, smaller upper block) with a light wood snowflake post,
a brass name plate (EMMA, LIAM, MOM, DAD) and a brass hook.

REBUILT 2026-10-29 (audit AUDIT_2 #65 scored 3/5: chunky pixel-like snowflake, unusable preview with blocky
boots on a beam, and it LOST MONEY: ~$78 laser + $12 hardware per holder against $49, from 28 laminated walnut
layers and a 770 g steel bar per set member). The old module is in
`_replaced/kit_stocking_holders_pre_rebuild.py`.

Each holder (cost pass: 4 laser parts instead of 12, no steel):
* Lower block: a BOUGHT solid walnut block 5 x 4-1/2 x 1-1/2 in (the audit's fix). It is also the weight
  (~350 g): no laminated layers, no pocket, no steel bar. Not lasered at all.
* Upper block: two walnut 6.4 mm slabs (front and back) with the snowflake's own foot between them, glued
  face to face: 96 x 18.8 x 26 mm. The birch foot shows as a thin light line across the block's top and ends,
  like the old design's maple accent line.
* Snowflake post: ONE birch 6 mm part, traced Codex line art (art/stocking-holders/snowflake.png). The
  outline is cut (no fine cut detail beyond the drawing's branches; the drawing's centre ring is left out). Its
  foot is the middle of the upper block.
* Name plate: gold mirror acrylic 3 mm with the name CUT THROUGH as stencil letters (bridged counters), glued on
  the front slab: the dark walnut shows through the letters, so the name reads dark on gold like an engraved
  brass plate (gold mirror engraves pale, so it is not engraved).
* Brass cup hook (bought), screwed into a pilot hole in the front of the block.

World: x to the right, -Y faces the camera, z up, mantel top at z = 0, holder fronts at y = 0.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_home as H
from builders import T, flat, upright
from model import MATERIALS, Component, Part, Pose, Product
from products import product
from trace_art import art

NAMES = ["EMMA", "LIAM", "MOM", "DAD"]

MATERIALS.setdefault("walnut_block_127x114x38", dict(
    t=38.1, label="Solid walnut block 5 x 4-1/2 x 1-1/2 in, eased edges, one 3/32 in pilot hole in the front "
                  "(bought blank, not lasered)", render="walnut", laser=False))
BLOCK_MAT, SLAB_MAT, FLAKE_MAT, PLATE_MAT = "walnut_block_127x114x38", "walnut_6", "birch_6", "acrylic_gold_3"
BLOCK_COST = 8.50         # ESTIMATE: solid walnut block blank, 10+ qty, with the pilot hole drilled to spec
HW_COST_EACH = 1.80       # ESTIMATE: solid brass cup hook 1-1/4 in ($1.10), 4 felt pads ($0.30), glue share ($0.40)
BOX_SET = 9.00            # ESTIMATE: box + inserts + printed card for a set of 4 (heavy: ~2.3 kg)

SHEET = (305.0, 508.0)
tS, tF, tP = T(SLAB_MAT), T(FLAKE_MAT), T(PLATE_MAT)

# ------------------------------------------------------------------ dimensions
PITCH = 160.0                      # holder spacing in the display (x)
BW, BD, BH = 127.0, 114.3, 38.1    # bought lower block (5 x 4-1/2 x 1-1/2 in)
UW, UH = 88.0, 26.0                # upper block width / height
U_SET = 14.0                       # upper block set back from the block front
U_D = 2 * tS + tF                  # upper block depth (front slab + flake foot + back slab) = 18.8
FLAKE_W = 96.0                     # snowflake width
FLAKE_SINK = 9.0                   # snowflake's bottom arm tip buried this far into the foot
PLATE_W, PLATE_H = 68.0, 17.0
NAME_CAP = 9.0
PLATE_FONT = "sans_bold"             # serif feet nearly close the A (thin plate webs); bold sans cuts clean
TRACK = 2.6                        # extra letter spacing on the stencil plate (webs >= 2 mm)
KEY = 6.0                          # engraved corner keys on the front slab (the concept's dark corner joints)

# hook (bought brass cup hook) - path in (y forward negative, z) from the rosette on the block face
Z_HOOK = BH / 2
HOOK_R = 1.9
HOOK_LOAD_Y = 13.0                 # stocking loop sits in the bottom of the cup, ahead of the block face


def _hook_path():
    pts = [(-2.0, 0.0), (-5.0, 0.0)]
    for i in range(1, 7):                          # quarter bend down, radius 4
        th = math.radians(90 * i / 6)
        pts.append((-5.0 - 4 * math.sin(th), -4 + 4 * math.cos(th)))
    pts.append((-9.0, -14.0))                      # straight drop
    for i in range(1, 10):                         # cup: half circle forward and up, radius 5
        ph = math.radians(180 * i / 9)
        pts.append((-14.0 + 5 * math.cos(ph), -14.0 - 5 * math.sin(ph)))
    pts.append((-19.0, -8.0))                      # tip
    return pts


# ------------------------------------------------------------------ geometry
def filled(g):
    return unary_union([Polygon(p.exterior) for p in G.polys(g)])


def snowflake():
    """(outline incl. foot, engraving) in local coords: x centred on 0, foot bottom at y = 0."""
    fl = art("stocking-holders/snowflake", width=FLAKE_W)
    fh = fl.bounds[3] - fl.bounds[1]
    fl = affinity.translate(fl, 0, UH - FLAKE_SINK + fh / 2)
    fl_f = filled(fl)
    # cost pass: the drawing's white hexagon ring is NOT engraved (it would add ~$1.30 of billed engraving
    # per holder for a detail the concept does not have); the centre is filled solid
    foot = G.rect(UW, UH, -UW / 2, 0)
    g = unary_union([fl_f, foot]).buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)   # fillet the join
    g = G.drop_small_holes(g)
    return g, None


def slab(front):
    s = G.rect(UW, UH, -UW / 2, 0)
    if not front:
        return s, None
    # small engraved "bow-tie keys" at the two upper corners: the concept's dark corner joints
    k = Polygon([(0, 0), (KEY, 0), (KEY * 0.7, KEY * 0.5), (KEY, KEY), (0, KEY), (KEY * 0.3, KEY * 0.5)])
    keys = [affinity.translate(k, -UW / 2 + 3.0, UH - KEY - 3.0), affinity.translate(k, UW / 2 - KEY - 3.0, UH - KEY - 3.0)]
    return s, unary_union(keys)


def name_plate(name):
    """Gold plate with the name cut through as one connected stencil piece."""
    plate = G.rrect(PLATE_W, PLATE_H, 2.0)
    room = plate.buffer(-3.5)
    cap = NAME_CAP
    while True:
        letters, w = H.bold_text(name, PLATE_FONT, cap, PLATE_W / 2, PLATE_H / 2 - cap / 2, tracking=TRACK)
        if letters.within(room) or cap < 5.5:
            break
        cap -= 0.25
    # counters too small to keep as a stencil island (the A's tiny triangle at 9 mm caps) are cut away with the
    # letter; bigger ones (O, D) stay, bridged to the plate
    # close every plate sliver narrower than 2.2 mm (the V inside M, serif gaps): it is cut away with the letter
    letters = letters.buffer(1.1, quad_segs=6).buffer(-1.1, quad_segs=6)
    keep = []
    for p in G.polys(letters):
        holes = [r for r in p.interiors if not Polygon(r).buffer(-1.8).is_empty]
        keep.append(Polygon(p.exterior, holes))
    cut = H.stencil(unary_union(keep), bridge=2.2)
    shape = plate.difference(cut).buffer(0)
    return shape, cap / NAME_CAP


def xs(n):
    return [(i - (n - 1) / 2) * PITCH for i in range(n)]


# ------------------------------------------------------------------ tipping check
DENS = {"walnut": 0.64, "birch": 0.68}   # g/cm3 (solid walnut ~0.64, birch ply ~0.68)


def tipping_check(load_kg=(1.0, 2.0)):
    """Moments about the front bottom edge of the block (the mantel edge)."""
    items = [("walnut block", BW * BD * BH / 1000 * DENS["walnut"], BD / 2)]
    s = slab(False)[0]
    items.append(("upper slabs x2", 2 * s.area * tS / 1000 * DENS["walnut"], U_SET + U_D / 2))
    f = snowflake()[0]
    items.append(("snowflake post", f.area * tF / 1000 * DENS["birch"], U_SET + tS + tF / 2))
    items.append(("brass hook", 12.0, -9.0))
    mass = sum(m for _, m, _ in items)
    m_res = sum(m * y for _, m, y in items) / 1000.0
    out = {"items": items, "mass_g": mass, "cg_y": m_res * 1000 / mass, "resist_kgmm": m_res, "sf": {}}
    for L in load_kg:
        out["sf"][L] = m_res / (L * HOOK_LOAD_Y)
    out["max_load_kg"] = m_res / HOOK_LOAD_Y
    return out


# ------------------------------------------------------------------ 3D-only components
def hook_components(n):
    xs_ = xs(n)
    comps = [Component("brass_hook_rosette", "cyl", (4.5, 2.0), "brass",
                       [Pose((x, 0.0, Z_HOOK), (90, 0, 0)) for x in xs_],
                       note="bought-in brass cup hook: shoulder")]
    pts = _hook_path()
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(pts, pts[1:])):
        dy, dz = y1 - y0, z1 - z0
        L = math.hypot(dy, dz)
        a = math.degrees(math.atan2(-dy, dz))
        comps.append(Component(f"brass_hook_seg{i:02d}", "cyl", (HOOK_R, L + 0.6), "brass",
                               [Pose((x, y0 - 0.3 * dy / L, Z_HOOK + z0 - 0.3 * dz / L), (a, 0, 0)) for x in xs_]))
    return comps


def display_props(n):
    """Render-only scene: the front edge of a mantel shelf, just wider than the row (no toy stockings)."""
    span = n * PITCH + 40
    return [Component("display_mantel", "box", (span, BD + 40, 45), "pine",
                      [Pose((-span / 2, -2.0, -45.0))], note="display only, not supplied")]


# ------------------------------------------------------------------ product
PRICE_EACH, PRICE_SET4 = 75, 289
SINGLE_COST = 0.0


def build(names=None):
    names = [s.strip().upper() for s in (names or NAMES)]
    n = len(names)
    X = xs(n)
    flake, ring = snowflake()
    s_front, keys = slab(True)
    s_back, _ = slab(False)
    zt = BH
    y_front_slab = U_SET + tS                       # upright(): y_back, thickness toward -Y
    y_flake = y_front_slab + tF
    y_back_slab = y_flake + tS
    parts = [
        Part("walnut_block", BLOCK_MAT, G.rect(BW, BD), thickness=BH, cut=False,
             poses=[flat(x - BW / 2, 0.0, 0.0) for x in X],
             note="BOUGHT solid walnut block 5 x 4-1/2 x 1-1/2 in with one 3/32 in pilot hole, 1/2 in deep, centred "
                  "on a 5 in face 3/4 in up (that face is the FRONT). Outline = reference only, not cut."),
        Part("upper_front", SLAB_MAT, s_front, engrave=keys, poses=[upright(x, y_front_slab, zt) for x in X],
             note="Front slab of the upper block; two small corner keys engraved on the front face."),
        Part("snowflake_post", FLAKE_MAT, flake, engrave=ring, poses=[upright(x, y_flake, zt) for x in X],
             note="Birch 6 mm snowflake with its foot (the middle of the upper block). Cut only."),
        Part("upper_back", SLAB_MAT, s_back, poses=[upright(x, y_back_slab, zt) for x in X],
             note="Back slab of the upper block (plain)."),
    ]
    fits = []
    for nm, x in zip(names, X):
        shape, fit = name_plate(nm)
        fits.append(fit)
        parts.append(Part(f"name_plate_{nm}", PLATE_MAT, shape,
                          poses=[upright(x - PLATE_W / 2, U_SET, zt + (UH - PLATE_H) / 2)],
                          note=f"Gold mirror plate, '{nm}' cut through as stencil letters (one piece). Glue centred "
                               f"on the front slab: the walnut shows through the letters."))
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        w, h = sorted((x1 - x0, y1 - y0))
        if p.cut and (w > SHEET[0] or h > SHEET[1]):
            raise ValueError(f"{p.name} larger than the sheet")

    comps = hook_components(n) + display_props(n)
    tip = tipping_check()
    pieces = sum(p.qty for p in parts)
    flake_top = BH + flake.bounds[3]
    price = PRICE_SET4 if n == 4 else PRICE_EACH * n
    name_list = ", ".join(names)
    summary = (f"Weighted mantel stocking holders, one per name ({name_list}). Each holder is "
               f"{BW:.0f} x {BD:.0f} mm and {flake_top:.0f} mm tall: a solid walnut block, a {UW:.0f} x {U_D:.0f} x "
               f"{UH:.0f} mm walnut upper block with a birch accent line, a {FLAKE_W:.0f} mm birch snowflake post, a "
               f"gold name plate with the name cut through and a solid brass cup hook. About "
               f"{tip['mass_g'] / 1000:.2f} kg each; holds a {tip['max_load_kg']:.1f} kg stocking before tipping. "
               f"${PRICE_EACH} per holder, ${PRICE_SET4} for a set of 4. {len(parts)} distinct parts, {pieces} "
               f"pieces for {n} holders (5 per holder, 4 of them laser-cut).")
    tip_rows = "\n".join(f"| {lbl} | {m:.0f} | {y:.1f} | {m * y / 1000:.1f} |" for lbl, m, y in tip["items"])
    tipping = (
        "## Tipping check (per holder)\n\n"
        f"Tipping edge = the front bottom edge of the block, flush with the mantel edge. The stocking loop sits in "
        f"the bottom of the cup hook, {HOOK_LOAD_Y:.0f} mm in front of that edge.\n\n"
        "| Item | Mass (g) | CG behind edge (mm) | Moment (kg mm) |\n|---|---|---|---|\n" + tip_rows +
        f"\n| **Total** | **{tip['mass_g']:.0f}** | **{tip['cg_y']:.1f}** | **{tip['resist_kgmm']:.1f}** |\n\n"
        "Safety factor: " + ", ".join(f"{L:.0f} kg stocking -> {sf:.2f}" for L, sf in tip["sf"].items()) +
        f". It tips at about {tip['max_load_kg']:.1f} kg hanging still, so the listing says 'stockings up to "
        "1 kg (2 lb)'; a tug adds load, so tell customers to lift heavy stockings off. The old design held ~3.8 kg "
        "thanks to a 770 g steel bar; that bar (and its 3 pocket layers) was a large part of the loss. If Andrew wants "
        "a heavier rating, a 1/4 x 3 x 4 in steel plate under the block (foam tape, set 6 mm in from the front) "
        "adds ~$3.50 and raises the limit to about 3 kg.\n")
    return Product(
        "stocking-holders", "Weighted Stocking Holders (per name)", price, "seasonal", summary, parts,
        components=comps, hardware=HARDWARE(n), assembly=ASSEMBLY, camera="front_3q", priority=1,
        sample_text="Names: " + name_list,
        personalization="One name per holder, up to ~6 letters at 9 mm caps (longer names shrink to fit; the "
                        "plate letters are a cut-through stencil); any number of holders, priced per holder or "
                        "per set of 4.",
        process_notes=None), tipping, fits


def HARDWARE(n):
    return [
        f"{n} x solid walnut block 5 x 4-1/2 x 1-1/2 in (127 x 114 x 38 mm), eased edges, finished (oil), with one "
        "3/32 in pilot hole 1/2 in deep in the centre of one long face, 3/4 in up (ordered to spec from a wood-blank "
        "supplier); ESTIMATE $8.50 each",
        f"{n} x solid brass cup hook, 1-1/4 in (32 mm), screw shank about 10 mm; one per holder",
        f"{4 * n} x 12 mm self-adhesive felt pads (4 per holder)",
        "Wood glue (Titebond II), about 15 ml per set of 4, in a small bottle",
    ]


ASSEMBLY = [
    "Sort the parts into one pile per holder: a walnut block, two small walnut slabs (one with little engraved "
    "corner marks = the FRONT slab), a birch snowflake and a gold name plate.",
    "Spread a thin film of glue on the back of the front slab and press it onto the front of the snowflake's "
    "rectangular foot, edges flush on all sides (engraved corner marks facing out). Glue the plain slab onto the "
    "back of the foot the same way. Clamp or hold for 2 minutes and wipe off squeeze-out: this is the upper block.",
    "Find the small pilot hole on one long face of the walnut block: that is the FRONT. Glue the upper block onto the "
    "top of the block, centred side to side, front face 14 mm (about 1/2 in) back from the front edge, snowflake "
    "facing the same way as the pilot hole. Put a book on top for 20 minutes.",
    "Put a few small dots of glue on the back of the name plate (not near the letters) and press it centred on the "
    "front slab.",
    "Screw the brass cup hook into the pilot hole by hand until the shoulder is tight and the cup opens upward. "
    "Stick 4 felt pads under the block.",
    "Place each holder with the FRONT EDGE FLUSH with the mantel edge so the hook hangs clear. Hang stockings up to "
    "about 1 kg (2 lb); lift heavy ones off rather than pulling them.",
]

VENDOR = (
    "Vendor split: ONE laser vendor, Ponoko, in one order: solid walnut 6.4 mm (the 2 upper-block slabs; Pololu has "
    "no walnut), birch ply 6 mm (the snowflake; Ponoko also stocks birch, so no Pololu order is needed) and gold "
    "mirror acrylic 3 mm (the name plates). Engraving: only the 2 small corner keys on each front slab. "
    "Not lasered: the walnut block (wood-blank supplier, drop-shipped, pilot hole drilled to spec) and the brass hooks "
    "and felt pads (hardware supplier, drop-shipped).")

FULFIL = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the walnut slabs, birch snowflakes and gold name plates; engrave the corner keys | Fabricator (Ponoko) | Shared parts are one file each with quantity N; only the name plates change per order |
| Walnut blocks with the pilot hole | Wood-blank supplier, drop-shipped | Order to spec (size, oil finish, one 3/32 in hole). If the supplier will not drill, the fallback is a printed hole template + the customer drills one 3/32 in hole: decide before launch |
| Brass cup hooks, felt pads, glue | Hardware supplier, drop-shipped | Catalog items |
| Names -> plate files | Andrew (per order) | Edit NAMES or call `build([...])`, run `python run_kits.py stocking-holders`, send the `name_plate_*` files; an order form removes this step |
| Gluing the upper block, plate, hook, pads | Customer | ~15 min per set of 4 |
| First article | Andrew (once) | Check the stencil plate letters (2.2 mm bridges) in gold mirror, and that the slab + birch foot stack is flush |
"""


@product
def stocking_holders():
    prod, tipping, fits = build(NAMES)
    n = len(NAMES)
    prod._blank_cost = {BLOCK_MAT: BLOCK_COST}
    prod._hw_cost = HW_COST_EACH * n
    old = ("Old design (pre-rebuild): ~$78 laser + ~$12 hardware per holder at the same rates (28 walnut/maple layers "
           "per set plus a steel bar each) = a loss at $49.")
    notes, m10, _ = H.profit_notes(prod, prod.price, f"comparable personalised weighted holders sell for about "
                                   f"$30-60 each; ${PRICE_EACH} each / ${PRICE_SET4} for 4 is the top of that range, "
                                   "justified by solid walnut and a cut name plate", box=BOX_SET,
                                   hw_note="(brass hooks, pads, glue; walnut blocks are costed as blanks at "
                                           f"${BLOCK_COST:.2f} each) ")
    per = R.breakdown(prod)
    laser_one = sum(v for r, v in per.items() if r != "Blank supplier (no processing)") / n
    global SINGLE_COST
    SINGLE_COST = (laser_one + BLOCK_COST + HW_COST_EACH + 4.0 + PRICE_EACH * 0.029 + 0.30)
    prod.process_notes = (
        "REBUILD 2026-10-29 (audit AUDIT_2 #65, 3/5 and a money loser). Fixes: (1) the snowflake is traced Codex "
        "line art (art/stocking-holders/snowflake.png, prompt PROMPT.md, log codex_stocking-holders.log): crisp "
        "six arms with two pairs of square-cut branches and arrow tips like the concept, one birch 6 mm part; (2) the laminated 6-layer base + steel bar is replaced by a bought solid walnut block (the "
        "audit's fix); (3) the 3-layer upper block is 2 slabs sandwiching the snowflake's own foot; (4) the name plate "
        "is gold with the name cut through (dark walnut letters on gold, like the concept's brass plate), not pale "
        "engraved gold; (5) the preview shows the holders close up on a mantel with hooks, no toy boots. 4 laser parts "
        "+ 1 bought block per holder (was 12 laser parts + steel).\n\n"
        + VENDOR + "\n\n" + old + "\n\n" + notes + "\n"
        f"The catalog price is the set of {n} (${PRICE_SET4}, ${PRICE_SET4 / n:.2f} per holder). A single holder at "
        f"${PRICE_EACH}: about ${SINGLE_COST:.2f} at the same rates (laser parts for one holder, the block, hook and "
        f"pads, a $4 box, card fee) = {(PRICE_EACH - SINGLE_COST) / PRICE_EACH * 100:.0f}% margin. Old price $49 per "
        "holder / $179 per set, at a loss.\n\n"
        "Differences from the concept: the plate letters are bold sans cut through (bridged D and O counters) rather "
        "than engraved serif; the upper block is shallower (18.8 mm) than the concept's; the snowflake post is 6 mm thick, not "
        "the concept's chunky ~12 mm; the dark corner joints show only as engraved keys on the upper block (the bought "
        "lower block is plain). The mantel, garland and ribbon loops in the render are display props only. "
        "Prices are estimates.\n\n" + tipping + FULFIL)
    return prod


if __name__ == "__main__":
    t = tipping_check()
    for lbl, m, y in t["items"]:
        print(f"{lbl:20} {m:7.1f} g  y={y:6.1f}")
    print(f"total {t['mass_g']:.0f} g, cg {t['cg_y']:.1f} mm, SF {t['sf']}, max {t['max_load_kg']:.2f} kg")
