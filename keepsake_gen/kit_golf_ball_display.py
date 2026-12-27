"""Profit kit (round 11, #119): birch golf-ball wall display, 12 ball holes, "COURSES CONQUERED".

Concept: 09_Ideabook/concepts/round11/119-golf-ball-display.png (round11/PROMPT.md concept 119).

FIX 2026-10-30 (AUDIT_4 #119): the bought walnut backboard and the CNC-drilled walnut shelf strips (custom
millwork, no supplier) are replaced by an all-laser Pololu kit:
  backboard  Baltic birch 3 mm, 14 x 10 in: TITLE and the course names engraved, ledge and gusset slots and two
             keyhole hangers cut.
  ledge      2 x Baltic birch 3 mm, 13 in x 50 mm, 6 ball holes 36 mm, 2 tabs through the backboard (glued).
  gusset     6 x Baltic birch 3 mm right-angle brackets, 3 under each ledge, tabbed into the backboard.
Previous version: _replaced/kit_golf_ball_display_pre_fix.py.

Parameters: TITLE and COURSES (a list of up to 12 names, filled hole by hole, upper ledge left to right
first; missing names leave a hole unmarked for a course still to come).
World: backboard on the wall plane, front face y = 0 toward -Y, bottom edge at z = 0, mm.
Rebuild: run_kits.py, then blender_build.py, then this module in Blender (smooth golf balls, see below).
"""
import os
import sys


# ------------------------------------------------------------------ Blender post-step
# The generator has no sphere component, so the balls are exported as torus stand-ins named golf_ball.
# Run after blender_build.py:  blender -b --factory-startup --python kit_golf_ball_display.py -- --samples 64
# It swaps each stand-in for a smooth dimpled sphere, re-renders the preview and re-exports the GLB.
def _blender_post():
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    slug = "golf-ball-display"
    out = os.path.join(BB.MODELS, slug)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
    BB.setup_render()
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    ball = BB.plain("golf_ball_white", (0.92, 0.92, 0.90), rough=0.32, coat=0.4)
    nt = ball.node_tree
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 16.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.0008
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    n = 0
    for o in list(objs):
        if not o.name.startswith("golf_ball"):
            continue
        r = o.dimensions.x / 2
        c = o.matrix_world.translation.copy()
        objs.remove(o)
        bpy.data.objects.remove(o)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=c)
        s = bpy.context.active_object
        s.name = "golf_ball"
        s.data.materials.append(ball)
        for f in s.data.polygons:
            f.use_smooth = True
        mw = s.matrix_world.copy()
        s.parent = root
        s.matrix_world = mw
        s["component"] = True
        objs.append(s)
        n += 1
    bpy.context.scene.render.filepath = os.path.join(out, f"{slug}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
    print(f"POST {slug}: {n} balls, GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "golf-ball-display"
TITLE = "COURSES CONQUERED"
COURSES = ["OAK HOLLOW", "CEDAR RIDGE", "LAKESIDE LINKS", "RED ROCK", "DESERT PINES", "EAGLE CREEK",
           "WILLOW BEND", "STONE BRIDGE", "SILVER LAKE", "MAPLE RUN", "COPPER CANYON", "HIDDEN VALLEY"]
FONT = "serif_bold"
FONT_N = "sans_bold"

# FIX 2026-10-30: every part is laser-cut Baltic birch at Pololu (no bought, CNC-drilled walnut blanks)
MAT_B, MAT_L = "birch_3", "birch_3"      # one sheet type: Baltic birch 3 mm (6 mm backboard cost +$9)
tB, tL = T(MAT_B), T(MAT_L)
BW_, BH = 355.6, 254.0                   # backboard 14 x 10 in
SL, LD = 330.2, 50.0                     # ledge: 13 in long, 50 mm deep (+ tabs through the backboard)
CUPS, PITCH = 6, 55.0                    # cups per ledge, centre pitch
HOLE_D = 36.0                            # ball hole: a 42.7 mm ball sits in it, centre 11.5 mm above the ledge
BALL_R = 21.35
SHELF_TOPS = (160.0, 70.0)               # z of the top of the upper / lower ledge
TITLE_CAP, TITLE_Y = 10.0, 212.0
NAME_CAP, NAME_DROP = 4.5, 26.0          # course names engraved on the backboard, this far below the ledge
TAB_W, TAB_X = 30.0, (50.0, SL - 50.0)   # ledge tabs (centres, from the ledge's left end)
GL = 40.0                                # gusset leg length
GUSSET_X = (4.0, SL / 2, SL - 4.0)       # gusset centre lines (from the ledge's left end), clear of the balls
GT0, GT1 = 0.3 * GL, 0.7 * GL            # gusset tab span (down from the ledge underside)
HW_COST = 0.60                           # ESTIMATE: 2 bumper pads $0.30 + wood-glue sachet $0.30 (keyholes: no D-rings)
SC = SLOT_CLEARANCE


def cup_x(i):
    """Hole centre from the left end of a ledge."""
    return SL / 2 + (i - (CUPS - 1) / 2) * PITCH


def ledge_shape():
    """Ledge, flat: local y = 0 is the front edge, y = LD the back edge; tabs stick out tB behind it."""
    body = G.rrect(SL, LD, 4.0).union(G.rect(SL, 6.0, 0, LD - 6.0))           # round front corners only
    tabs = [G.rect(TAB_W, tB, x - TAB_W / 2, LD - 0.01) for x in TAB_X]
    holes = [G.circle(cup_x(i), LD / 2, HOLE_D / 2, 72) for i in range(CUPS)]
    return unary_union([body] + tabs).difference(unary_union(holes))


def gusset_shape():
    """Right-triangle bracket. Local x 0..GL runs front -> back (x = GL is the backboard face), local y 0..GL
    runs bottom -> top (y = GL is the ledge underside); the tab goes through the backboard."""
    from shapely.geometry import Polygon
    tri = Polygon([(0.0, GL), (GL, GL), (GL, 0.0)])
    tri = tri.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")
    tab = G.rect(tB, GT1 - GT0, GL - 0.01, GL - GT1)
    return unary_union([tri, tab])


def backboard_shape():
    xl0 = (BW_ - SL) / 2                                 # ledge left end, in backboard x
    cuts = []
    for ztop in SHELF_TOPS:
        zb = ztop - tL
        cuts += [G.rect(TAB_W + SC, tL + SC, xl0 + x - (TAB_W + SC) / 2, zb - SC / 2) for x in TAB_X]
        cuts += [G.rect(tL + SC, GT1 - GT0 + SC, xl0 + x - (tL + SC) / 2, zb - GT1 - SC / 2) for x in GUSSET_X]
    # two keyhole hangers (screw head 9 mm, slot 4.5 mm) 24 mm below the top, 60 mm in from each side
    for x in (60.0, BW_ - 60.0):
        cuts += [G.circle(x, BH - 24.0, 4.5, 32), G.rrect(4.5, 12.0, 2.25, x - 2.25, BH - 24.0)]
    return G.rrect(BW_, BH, 6.0).difference(unary_union(cuts))


def board_engrave(title, courses):
    out = [G.text(title, FONT, TITLE_CAP, BW_ / 2, TITLE_Y, "center", 0.8, max_w=BW_ - 130)]
    xl0 = (BW_ - SL) / 2
    for k, ztop in enumerate(SHELF_TOPS):
        for i, n in enumerate(courses[k * CUPS:(k + 1) * CUPS]):
            if n:
                out.append(G.text(n, FONT_N, NAME_CAP, xl0 + cup_x(i), ztop - tL - NAME_DROP, "center", 0.3,
                                  max_w=PITCH - 12))
    return unary_union(out)


NOTES = """Profit-designed round 11 kit. Price $119 (was $89) is a guess (personalised golf-ball display shelves retail ~$60-130).

FIX 2026-10-30 (AUDIT_4 #119, make risk High: "bought shelf strips with 12 x 35 mm drilled cups are custom-milled parts, not a catalogue item"; action "replace the drilled strips with laser-cut ply ledges with cut ball holes, slot-tabbed into the backboard"). The kit is now laser-only and single-vendor:
- backboard: Baltic birch 3 mm, 14 x 10 in (the glued ledges and gussets stiffen it like ribs; a 6 mm backboard would add ~$9 of cutting), title engraved, the 12 course names engraved under the cups, slots for the ledge tabs and gusset tabs, and two keyhole hangers cut in (no D-rings to fit);
- 2 ledges: Baltic birch 3 mm, 13 in x 50 mm, six 36 mm ball holes each (a 42.7 mm ball sits in the hole like a cup), two tabs that go through the backboard;
- 6 gussets: 40 mm birch 3 mm brackets, three under each ledge (both ends and the middle, clear of the balls), tabbed into the backboard.
The customer glues the tabs (wood glue sachet supplied): standard flat-pack. The names moved from the shelf fronts (a 3 mm ledge has no front face) to the backboard right under each cup.

Material: birch instead of the concept's walnut (Pololu has no walnut; a Ponoko walnut version costs ~2x the cutting). No stain: the birch is left natural.

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): backboard $25.4 (cut $10.6, engraving ~$11.7: title 10 mm + 12 names 4.5 mm) + 2 ledges $18.6 (the 12 ball holes are ~$8 of it) + 6 gussets $5.2 + bumpers/glue $0.60 + box $4 + card fee = $57.33 per kit, **51.8% margin at $119** (qty 1 the same: one sheet type, the $25 minimum is covered). Old bought-blank build $43.37, 51.3% at $89 - but that relied on custom-milled walnut strips with no supplier. The laser build cannot reach 50% at $89 (the 12 holes alone are ~$7 of cutting), so the price goes to $119, still inside the $60-130 market.

Vendor split: ONE vendor, Pololu (Las Vegas): Baltic birch 3 mm for every part, cut + engraved in one order (one sheet type, one minimum). No Ponoko part, no colour acrylic, no paint or stain. Bumper pads and the glue sachet are drop-shipped hardware.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave backboard, ledges, gussets; pack flat with bumpers and glue | Fabricator (Pololu) | Comes off the laser finished |
| Bumper pads, glue sachets | Hardware supplier, drop-shipped to the fabricator | |
| Per-order TITLE and COURSES into the SVG | Andrew | A web order form that fills them and re-runs `python run_kits.py golf-ball-display` removes it |
| Glue the ledges and gussets in, hang on two screws, add balls | Customer (15 minutes + glue drying) | |
| First article | Andrew (once) | Test-hang a loaded board: if the 3 mm back bows, switch MAT_B to birch_6 (+$9, price $139) |
"""


@product
def golf_ball_display(title=TITLE, courses=None):
    courses = list(COURSES if courses is None else courses)
    if len(courses) > 2 * CUPS:
        raise ValueError("COURSES holds at most 12 names")
    courses += [""] * (2 * CUPS - len(courses))
    xl = -BW_ / 2
    sx = -SL / 2
    parts = [Part("backboard", MAT_B, backboard_shape(), engrave=board_engrave(title, courses),
                  poses=[upright(xl, tB, 0.0)],
                  note="Birch 6 mm backboard: title + course names engraved on the front; ledge/gusset slots and two "
                       "keyhole hangers cut.")]
    # ledges lie flat in front of the backboard (front face y = 0), tabs through it to y = tB
    parts.append(Part("ledge", MAT_L, ledge_shape(),
                      poses=[Pose((sx, -LD, zt - tL)) for zt in SHELF_TOPS],
                      note="Birch 3 mm ledge, 6 ball holes 36 mm; 2 tabs glue into the backboard slots. 2 per kit."))
    parts.append(Part("gusset", MAT_L, gusset_shape(),
                      poses=[Pose((sx + gx - tL / 2, -GL, zt - tL - GL), (90, 0, 90))
                             for zt in SHELF_TOPS for gx in GUSSET_X],
                      note="Birch 3 mm bracket under a ledge; tab glues into the backboard. 6 per kit."))
    lift = (BALL_R ** 2 - (HOLE_D / 2) ** 2) ** 0.5          # ball centre above the ledge top
    comps = [Component("golf_ball", "torus", (0.8, BALL_R - 0.8), "paper",
                       [Pose((sx + cup_x(i), -LD / 2, zt + lift)) for zt in SHELF_TOPS for i in range(CUPS)]),
             Component("bumper", "cyl", (5.0, 2.0), "rubber",
                       [Pose((x, tB, 20.0), (-90, 0, 0)) for x in (xl + 30.0, -xl - 30.0)])]
    named = [c for c in courses if c]
    summary = (f"Golf-ball display, {BW_:.0f} x {LD + tB:.0f} x {BH:.0f} mm (14 x 2-1/4 x 10 in): a Baltic birch "
               f"backboard engraved \"{title}\" with two laser-cut birch ledges of 6 ball holes each on tabbed "
               f"brackets, {len(named)} course names engraved under the cups. All laser-cut flat-pack.")
    prod = Product(
        SLUG, "Golf Ball Display", 119, "gift", summary, parts, components=comps,
        camera="front_3q", stand="wall", priority=1,
        hardware=["2 x clear bumper pads", "1 x wood-glue sachet (5 ml)"],
        assembly=[
            "Lay the backboard face down. Push the two tabs of a ledge through the two slots under a row of names "
            "from the front, holes up, flat side down. Add a little glue in the slots.",
            "Push three gussets into the small slots under that ledge (long edge up, right angle against the "
            "backboard) with a dot of glue; they hold the ledge level. Do the second ledge the same way (the "
            "first six courses are on the top row).",
            "Let the glue dry 1 hour. Stick the two bumpers near the bottom corners on the back.",
            "Hang it on two screws through the keyholes (60 mm in from each side), level. Sit one ball from each "
            "course in the hole above its name.",
        ],
        sample_text=f"{title} / " + " / ".join(named),
        personalization="TITLE (up to ~20 characters) and COURSES: a list of up to 12 course names (~14 characters "
                        "each); fewer than 12 leaves the last cups unmarked.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BW_
    return prod
