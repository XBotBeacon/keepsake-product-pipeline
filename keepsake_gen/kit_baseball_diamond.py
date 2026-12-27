"""Advanced flat-pack kit: baseball diamond trophy (concept round6 #46, `46-baseball.png`).

A finger-jointed walnut plinth carries a two-layer walnut "field" (back edge an
outfield arc, front corners chamfered along the foul lines). The field's top layer
is cut through in a diamond; a 14 mm birch base-path ring and a walnut infield square drop
into it as a flush inlay. Chunky raised birch bases (on walnut under-pads) sit at first,
second and third, and a birch home plate at the front. Two interlocking clear acrylic
ring plates (cross-halving joint) form a simple ring cradle on the pitcher's mound that
holds the customer's own ball. A birch bat on a walnut shadow layer lies across the front
ledge, and a gold mirror acrylic plate on the plinth front carries PLATE_TEXT.

Parameters: PLATE_TEXT (engraved line) and BALL ("baseball" 73-75 mm, or "softball"
12 in, 96-98 mm). Only the two cradle plates and the cradle tab holes in the infield
change with BALL. Switch without editing the file:
    set KEEPSAKE_BALL=softball   (PowerShell: $env:KEEPSAKE_BALL="softball")
    python run_kits.py baseball-diamond

World axes: X right, -Y toward the viewer, Z up, mm. Plinth centred on the origin,
bottom at z = 0. Every part is engraved on its top face only.

Blender post-step (after blender_build.py has built the model): swaps the ball
stand-in for a stitched baseball, re-renders, saves and re-exports the Draco GLB:
  blender -b --factory-startup --python kit_baseball_diamond.py -- --samples 64
"""
import math
import os
import sys

SLUG = "baseball-diamond"

BALLS = {   # name: (nominal diameter for the render, max diameter the cradle must take)
    "baseball": (74.0, 75.0),     # official 9-9.25 in circumference = 73-75 mm
    "softball": (97.0, 98.0),     # 12 in softball, 11.88-12.13 in = 96-98 mm
}
BALL = os.environ.get("KEEPSAKE_BALL", "baseball").strip().lower()
if BALL not in BALLS:
    BALL = "baseball"


# ------------------------------------------------------------------ Blender post-step
def _blender_post():
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    leather = BB.plain("ball_leather", (0.88, 0.85, 0.78), rough=0.55)
    nt = leather.node_tree
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 900.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    red = BB.plain("ball_stitch_red", (0.55, 0.03, 0.03), rough=0.6)
    red.diffuse_color = (0.55, 0.03, 0.03, 1)
    leather.diffuse_color = (0.88, 0.85, 0.78, 1)
    n = 0
    for o in list(objs):
        if not o.name.startswith("ball_customer"):
            continue
        r = o.dimensions.x / 2
        c = o.matrix_world @ Vector((0, 0, r / o.matrix_world.to_scale().z))
        bpy.data.objects.remove(o)
        objs.remove(o)
        # sphere + stitches in one bmesh (one object, two materials)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=r)
        for f in bm.faces:
            f.material_index = 0
            f.smooth = True
        a, b = 0.68, 0.32
        k = 2 * math.sqrt(a * b)

        def seam(t):
            return Vector((a * math.cos(t) + b * math.cos(3 * t),
                           a * math.sin(t) - b * math.sin(3 * t), k * math.sin(2 * t)))
        N = 120
        sw, sl, sh = 0.0011, 0.0042, 0.0007     # stitch size (m)
        for i in range(N):
            t = 2 * math.pi * i / N
            p = seam(t).normalized()
            tan = (seam(t + 1e-3) - seam(t - 1e-3)).normalized()
            side = p.cross(tan).normalized()
            for s in (-1, 1):
                # V-shaped stitch: each half leans 35 deg off the across-seam direction
                d = (side * s * math.cos(math.radians(35)) + tan * math.sin(math.radians(35))).normalized()
                ctr = p * (r + sh * 0.35) + d * (sl * 0.5) + side * s * 0.0006
                ret = bmesh.ops.create_cube(bm, size=1.0)
                vs = ret["verts"]
                z = p
                x = d
                y = z.cross(x).normalized()
                M = Matrix((x * sl, y * sw, z * sh)).transposed()
                for v in vs:
                    v.co = M @ v.co + ctr
                for f in {f for v in vs for f in v.link_faces}:
                    f.material_index = 1
        me = bpy.data.meshes.new("ball_customer")
        bm.to_mesh(me)
        bm.free()
        s = bpy.data.objects.new("ball_customer", me)
        bpy.context.scene.collection.objects.link(s)
        me.materials.append(leather)
        me.materials.append(red)
        # tilt so a seam horseshoe faces the camera, as in the concept picture
        view = Vector((math.sin(math.radians(-28)), -math.cos(math.radians(-28)), 0.0))
        s.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(90), 4, view) \
            @ Matrix.Rotation(math.radians(90), 4, "Y") \
            @ Matrix.Rotation(math.radians(35), 4, "Z")
        mw = s.matrix_world.copy()
        s.parent = root
        s.matrix_world = mw
        s["component"] = True
        objs.append(s)
        n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"POST {SLUG}: {n} ball(s) replaced, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T, finger_box, flat, upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# AUDIT FIX 2026-10-29: simple 2-piece ring cradle, wider base-path inlay and chunkier bases; maple ->
# birch; the gold/black plastic plate -> gold mirror acrylic (reverse-engraved).

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "DESERT SOX — 2026 LEAGUE CHAMPIONS"   # exact text from round6/PROMPT.md #46

SHEET = (305.0, 508.0)        # Pololu sheet limit
W6, W3, A3 = T("walnut_6"), T("walnut_3"), T("acrylic_clear_3")
SC = SLOT_CLEARANCE
INLAY_CLR = 0.05              # per side, inlay pieces vs. their pocket (kerf adds the rest)

# plinth (finger-jointed box with a lift-off top)
L, W, H = 260.0, 240.0, 50.0
OX, OY = -L / 2, -W / 2
Z_LID = H + W6                # top of the plinth lid

# field (two stacked layers on the lid)
F_FRONT = -92.0               # front edge of the field
F_FRONT_HW = 72.0             # half width of the front edge
F_HW = 125.0                  # half width at the sides
F_SIDE_Y = 40.0               # where the straight sides meet the outfield arc
F_BACK = 113.0                # back of the outfield arc (centre line)
Z_RISER = Z_LID
Z_TOP = Z_RISER + W6          # bottom of the inlay layer
Z_FIELD = Z_TOP + W3          # playing surface

# diamond (square rotated 45 deg); vertices: home, 1st, 2nd, 3rd
HOME_Y = -80.0
DO = 88.0                     # outer half-diagonal (home to centre)
PATH_W = 14.0                 # base-path band width (bold, as in the concept)
DI = DO - PATH_W * math.sqrt(2)
CX, CY = 0.0, HOME_Y + DO     # diamond centre = pitcher's mound

# bat (birch on a walnut shadow layer, lying on the front ledge)
BAT_L = 224.0
BAT_SHADOW = 2.2
BAT_Y = (OY + F_FRONT) / 2    # centre line of the ledge


def _diamond(h, cx=CX, cy=CY):
    return Polygon([(cx, cy - h), (cx + h, cy), (cx, cy + h), (cx - h, cy)])


def field_outline():
    # circle through (+-F_HW, F_SIDE_Y) and (0, F_BACK)
    d = F_BACK - F_SIDE_Y
    R = (F_HW ** 2 + d ** 2) / (2 * d)
    cyc = F_BACK - R
    a0 = math.atan2(F_SIDE_Y - cyc, F_HW)
    pts = [(-F_FRONT_HW, F_FRONT), (F_FRONT_HW, F_FRONT),
           (F_HW, F_FRONT + (F_HW - F_FRONT_HW)), (F_HW, F_SIDE_Y)]
    n = 64
    for i in range(1, n):
        a = a0 + (math.pi - 2 * a0) * i / n
        pts.append((R * math.cos(a), cyc + R * math.sin(a)))
    pts += [(-F_HW, F_SIDE_Y), (-F_HW, F_FRONT + (F_HW - F_FRONT_HW))]
    poly = Polygon(pts)
    return poly.buffer(-3, join_style="round").buffer(3, join_style="round"), (R, cyc)


def bat_outline(shadow=0.0):
    """Bat along +X from the knob (x=0), centred on y=0. shadow > 0 grows it (walnut layer)."""
    prof = [(0.0, 8.0), (4.5, 8.0), (6.0, 4.6), (12.0, 4.4), (95.0, 5.0), (125.0, 7.5),
            (160.0, 10.5), (BAT_L - 11.0, 11.0)]
    top = [(x, r) for x, r in prof]
    pts = top + [(x, -r) for x, r in reversed(top)]
    body = Polygon(pts)
    body = unary_union([body, G.circle(BAT_L - 11.0, 0, 11.0, 48),
                        G.rrect(5.5, 16.0, 2.0, -0.5, -8.0)])
    body = body.buffer(0.8, join_style="round").buffer(-0.8, join_style="round")
    if shadow:
        body = body.buffer(shadow, join_style="round")
    return body


def cradle_plate(r_in, slot_from_bottom, tab_h):
    """Clear acrylic cradle plate in its own plane: local x across, local y up (y = 0 at the tab bottoms,
    y = tab_h at the infield surface). Concept shape: an open-top ring round the ball on one short stem with
    a foot bar; two plates cross-halve into a 4-arm ring."""
    ring_w = 7.0
    r_out = r_in + ring_w
    lift = 22.0                               # ball seat (ring inner bottom) above the infield
    yc = tab_h + lift + r_in
    foot = 0.62 * r_out
    ann = G.circle(0, yc, r_out, 120).difference(G.circle(0, yc, r_in, 120))
    top_y = yc + 0.55 * r_in                  # ring rises past the ball's equator, open at the top
    ann = ann.intersection(G.rect(4 * r_out, top_y - (yc - r_out) + 0.01, -2 * r_out, yc - r_out - 0.01))
    stem = G.rect(14.0, yc - r_out + 3 - tab_h, -7.0, tab_h)
    feet = G.rrect(2 * foot, 8.0, 3.0, -foot, tab_h)
    shape = unary_union([ann, stem, feet])
    shape = shape.buffer(2.0, join_style="round").buffer(-2.0, join_style="round")
    shape = shape.difference(G.circle(0, yc, r_in, 120))
    tab_x = foot - 9.0
    tabs = [G.rect(8.0, tab_h + 0.5, s * tab_x - 4.0, 0) for s in (-1, 1)]
    shape = unary_union([shape] + tabs)
    h_join = tab_h + 14.0
    if slot_from_bottom:
        slot = G.rect(A3 + SC, h_join + 1.0, -(A3 + SC) / 2, -1.0)
    else:
        slot = G.rect(A3 + SC, (yc - r_in) - h_join + 1.0, -(A3 + SC) / 2, h_join)
    shape = shape.difference(slot)
    info = dict(yc=yc, r_in=r_in, r_out=r_out, tab_x=tab_x, h=top_y, w=2 * r_out)
    return shape, info


def build(ball=BALL):
    ball_d, ball_max = BALLS[ball]
    r_in = ball_max / 2 + 0.5
    parts, comps = [], []

    # ---- plinth
    plate_w, plate_h = 206.0, 30.0
    plate_x0, plate_z0 = -plate_w / 2, H / 2 - plate_h / 2
    pin_xs = (plate_x0 + 7.0, plate_x0 + plate_w - 7.0)
    box = finger_box(L, W, H, "walnut_6", name="plinth", lid=True, lid_clear=0.6)
    for p in box:
        if p.name == "plinth_front":
            pil = unary_union([G.circle(x - OX, plate_z0 + plate_h / 2, 0.6, 16) for x in pin_xs])
            p.shape = p.shape.difference(pil)
            p.note = "Two 1.2 mm pilot holes for the plate's escutcheon pins."
        elif p.name == "plinth_lid_top":
            p.note = "Top of the plinth; the field layers are glued on it."
        elif p.name == "plinth_lid_lip":
            p.note = ("Glue centred under the lid top. Glue the lid into the box, or leave it dry as a "
                      "lift-off hidden compartment (lineup card, ticket stubs).")
    parts += box

    # ---- field: riser (6.4) + inlay layer (3.2) with a diamond pocket
    field, (R_arc, cy_arc) = field_outline()
    parts.append(Part("field_riser", "walnut_6", field, poses=[flat(0, 0, Z_RISER)],
                      note="Lower field layer; glue it on the plinth top, front edge 26 mm behind the plinth front."))
    pocket = _diamond(DO)
    track = field.buffer(-7.0).exterior.buffer(0.45)            # engraved warning-track line
    track = track.intersection(G.rect(2 * L, 200, -L, F_SIDE_Y - 30))
    foul = unary_union([LineString([(CX, HOME_Y), (CX + s * 300, HOME_Y + 300)]).buffer(0.45, cap_style="flat")
                        for s in (-1, 1)])
    foul = foul.intersection(field.buffer(-7.0)).difference(_diamond(DO + 6))
    eng_top = unary_union([track, foul]).intersection(field.buffer(-1.0))
    parts.append(Part("field_top", "walnut_3", field.difference(pocket), engrave=eng_top,
                      poses=[flat(0, 0, Z_TOP)],
                      note="Top field layer with the diamond pocket; engraved warning track and foul lines."))
    paths = _diamond(DO - INLAY_CLR).difference(_diamond(DI + INLAY_CLR))
    parts.append(Part("inlay_base_paths", "birch_3", paths, poses=[flat(0, 0, Z_TOP)],
                      note="Birch base-path ring (14 mm wide); drops into the diamond pocket flush with the field top."))

    # cradle plates and their tab holes in the infield
    plate_a, ci = cradle_plate(r_in, True, W3)
    plate_b, _ = cradle_plate(r_in, False, W3)
    holes = []
    for s in (-1, 1):
        tx = s * ci["tab_x"]
        holes.append(G.rect(8.0 + SC, A3 + SC, CX + tx - (8.0 + SC) / 2, CY - (A3 + SC) / 2))   # plate A along X
        holes.append(G.rect(A3 + SC, 8.0 + SC, CX - (A3 + SC) / 2, CY + tx - (8.0 + SC) / 2))   # plate B along Y
    mound = G.circle(CX, CY, 21.0, 64).difference(G.circle(CX, CY, 20.0, 64))
    rubber = G.rect(9.0, 2.2, CX - 4.5, CY - 13.0)
    infield = _diamond(DI - INLAY_CLR)
    eng_in = unary_union([mound, rubber]).difference(unary_union(holes).buffer(1.5))
    parts.append(Part("inlay_infield", "walnut_3", infield.difference(unary_union(holes)), engrave=eng_in,
                      poses=[flat(0, 0, Z_TOP)],
                      note=f"Walnut infield; drops into the birch ring. Four slots take the cradle tabs ({ball})."))

    # bases: walnut under-pad + birch top, rotated 45 deg like the diamond
    bases = {"first": (CX + DO, CY), "second": (CX, CY + DO), "third": (CX - DO, CY)}
    for nm, (bx, by) in bases.items():
        inset = 13.0  # pull the bases onto the corner of the path
        dx, dy = CX - bx, CY - by
        dl = math.hypot(dx, dy)
        bx, by = bx + dx / dl * inset, by + dy / dl * inset
        under = affinity.rotate(G.rect(24.0, 24.0, bx - 12.0, by - 12.0), 45, origin=(bx, by))
        top = affinity.rotate(G.rect(18.0, 18.0, bx - 9.0, by - 9.0), 45, origin=(bx, by))
        parts.append(Part(f"base_{nm}_pad", "walnut_3", under, poses=[flat(0, 0, Z_FIELD)],
                          note=f"{nm.title()} base under-pad; glue on the corner of the birch path."))
        parts.append(Part(f"base_{nm}", "birch_3", top, poses=[flat(0, 0, Z_FIELD + W3)],
                          note=f"{nm.title()} base; glue centred on its pad."))
    hy = HOME_Y + 9.0

    def home(sz, yy):
        return Polygon([(-sz, yy + sz * 0.9), (sz, yy + sz * 0.9), (sz, yy),
                        (0, yy - sz), (-sz, yy)])
    parts.append(Part("home_plate_pad", "walnut_3", home(13.0, hy), poses=[flat(0, 0, Z_FIELD)],
                      note="Home plate under-pad; point toward the front."))
    parts.append(Part("home_plate", "birch_3", home(9.5, hy + 0.6), poses=[flat(0, 0, Z_FIELD + W3)],
                      note="Home plate; glue centred on its pad."))

    # ---- cradle (two clear plates, cross-halving joint)
    z_tab = Z_FIELD - W3
    parts.append(Part("cradle_plate_a", "acrylic_clear_3", plate_a,
                      poses=[upright(CX, CY + A3 / 2, z_tab)],
                      note=f"Cradle plate A (slot from the bottom), runs left-right. Sized for a {ball} "
                           f"up to {ball_max:.0f} mm."))
    parts.append(Part("cradle_plate_b", "acrylic_clear_3", plate_b,
                      poses=[Pose((CX - A3 / 2, CY, z_tab), (90, 0, 90))],
                      note="Cradle plate B (slot from the ball seat), runs front-back; drops onto plate A."))
    rb = ball_d / 2
    zc = z_tab + ci["yc"] - r_in + rb
    comps.append(Component("ball_customer", "cyl", (rb, ball_d), "paper", [Pose((CX, CY, zc - rb))]))

    # ---- bat + shadow layer on the front ledge
    bx0 = -BAT_L / 2
    shadow = affinity.translate(bat_outline(BAT_SHADOW), bx0, BAT_Y)
    batm = affinity.translate(bat_outline(), bx0, BAT_Y)
    grooves = unary_union([G.line_rect(bx0 + x, BAT_Y - 4.6, bx0 + x, BAT_Y + 4.6, 0.5) for x in (8.0, 10.5)])
    grooves = grooves.intersection(batm.buffer(-0.6))
    parts.append(Part("bat_shadow", "walnut_3", shadow, poses=[flat(0, 0, Z_LID)],
                      note="Walnut shadow layer under the bat; glue on the front ledge of the plinth."))
    parts.append(Part("bat", "birch_3", batm, engrave=grooves, poses=[flat(0, 0, Z_LID + W3)],
                      note="Birch bat; engraved knob rings. Glue centred on the shadow layer."))

    # ---- name plate
    eng = G.text(PLATE_TEXT, "serif_bold", 9.0, plate_w / 2, plate_h / 2 - 4.5, "center", 0.3,
                 max_w=plate_w - 2 * 17.0)
    border = G.border_line(plate_w, plate_h, 2.2, 0.5, r=2.0)
    pshape = G.rrect(plate_w, plate_h, 3.0).difference(
        unary_union([G.circle(x - plate_x0, plate_h / 2, 0.85, 16) for x in pin_xs]))
    parts.append(Part("name_plate", "acrylic_gold_3", pshape, engrave=unary_union([eng, border]),
                      engrave_render="eng_dark", poses=[upright(plate_x0, OY, plate_z0)],
                      note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK "
                           "face (mirror the engraving layer) so the text shows the dark walnut. VHB strip + 2 "
                           "escutcheon pins."))

    comps += [
        Component("plate_escutcheon_pins", "cyl", (1.2, 0.9), "brass",
                  [Pose((x, OY - 3.0, plate_z0 + plate_h / 2), (90, 0, 0)) for x in pin_xs]),
        Component("felt_pads", "cyl", (6.0, 1.5), "rubber",
                  [Pose((sx * (L / 2 - 16), sy * (W / 2 - 16), -1.5)) for sx in (-1, 1) for sy in (-1, 1)]),
    ]
    info = dict(ball_top=zc + rb, ball_d=ball_d, ball_max=ball_max, cradle=ci)
    return parts, comps, info


def sheet_check(parts):
    """Every laser part must fit a 305 x 508 mm sheet (either way round)."""
    bad = []
    for p in parts:
        minx, miny, maxx, maxy = p.shape.bounds
        w, h = sorted((maxx - minx, maxy - miny))
        if w > SHEET[0] or h > SHEET[1]:
            bad.append(f"{p.name} {maxx - minx:.0f} x {maxy - miny:.0f}")
    if bad:
        raise ValueError("parts larger than the 305 x 508 mm sheet: " + ", ".join(bad))
    return max(parts, key=lambda p: (p.shape.bounds[2] - p.shape.bounds[0]) * (p.shape.bounds[3] - p.shape.bounds[1]))


FULFIL = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the walnut 6.4 mm plinth (6 panels) and field riser; cut + engrave the walnut 3.2 mm field top, infield, bat shadow and base pads; cut the birch 3 mm base-path ring, bat (engraved) and bases; cut the gold mirror plate | Ponoko | Pololu has no walnut or mirror acrylic. |
| Cut the 2 clear acrylic cradle plates | Pololu (or Ponoko on the same order) | Off the laser finished: no sanding, stain or paint by us. Engraving is on the top face only, so nothing is flipped. Leave the small bases and pads in their sheet on micro-tabs. |
| Cut the two clear 3 mm cast acrylic cradle plates | Fabricator | Leave the masking film on; the customer peels it. |
| Reverse-engrave the gold mirror name plate (back face, mirrored) | Ponoko | Same order as the walnut. |
| Pack sheets flat in the kit box with the printed assembly card / QR video | Fabricator | Small parts in a zip bag. |
| Hardware bag: 2 brass escutcheon pins #18 x 1/4 in, 4 felt pads 12 mm, 10 ml wood glue | Hardware supplier drop-ships, or the fabricator stocks pre-made bags | All standard catalogue items; nothing cut to length. |
| Baseball (or softball) | Customer | Their game ball. |
| Assemble (plinth, field layers, inlay, bases, bat, plate; cradle dry) | Customer | About 40 min plus 30 min glue set. No oil, paint or stain step. |
| Edit PLATE_TEXT (and BALL for softball), re-run the generator, send the plate (and for softball the two cradle plates + infield) | Andrew | ~5 min per order (`python run_kits.py baseball-diamond`). |

**Still needs Andrew's hands:** (1) the per-order plate text edit and upload; (2) the softball switch; (3) pairing the hardware bag with the laser box if they ship from two places.
Ideas to remove them: (1) a web order form that writes PLATE_TEXT and sends only `baseball-diamond__name_plate.svg` to the fabricator (all other parts never change, so the fabricator can pre-cut them in batches); (2) have the fabricator keep both cradle/infield sets (baseball and softball) as stock SKUs, so the order form just picks one; (3) the fabricator holds pre-packed hardware bags so one box ships.
"""


@product
def baseball_diamond():
    parts, comps, info = build()
    big = sheet_check(parts)
    n_pieces = sum(p.qty for p in parts)
    top = info["ball_top"]
    ball = BALL
    summary = (f"Baseball diamond trophy, {L:.0f} x {W:.0f} mm footprint, about {top:.0f} mm tall to the top of "
               f"the ball ({L / 25.4:.1f} x {W / 25.4:.1f} x {top / 25.4:.1f} in). A finger-jointed walnut "
               f"plinth carries a two-layer walnut field (outfield arc, foul-line chamfers) with a flush birch "
               f"base-path inlay round a walnut infield, chunky raised birch bases and home plate, a two-piece clear "
               f"acrylic cradle on the pitcher's mound for the customer's own {ball} "
               f"({info['ball_max'] - 2:.0f}-{info['ball_max']:.0f} mm), and a birch bat on a walnut shadow "
               f"layer across the front ledge. Gold mirror front plate: {PLATE_TEXT}.")
    return Product(
        SLUG, "Baseball Diamond Trophy", 109, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "2 x brass escutcheon pin #18 x 1/4 in, round head (name plate)",
            "4 x 12 mm self-adhesive felt pads",
            "Wood glue (Titebond II), about 10 ml",
            f"Customer supplies: one {ball} ({info['ball_max'] - 2:.0f}-{info['ball_max']:.0f} mm)",
            "1 x 3M VHB strip 12 x 180 mm (name plate)",
        ],
        assembly=[
            "Peel the masking film off the two clear cradle plates and the gold name plate.",
            "Plinth: dry-fit the five finger-jointed panels, then glue the bottom, front, back, left and right "
            "together. Check it is square and let it set 30 minutes.",
            "Plinth top: glue the lid lip centred under the lid top (the lip is the smaller board). Set the top "
            "on the box, lip inside. Glue it down, or leave it dry as a lift-off hidden compartment.",
            "Field: glue the field riser (the large solid field shape) on the plinth top, centred left-right, its "
            "straight front edge 26 mm behind the plinth front and its arc at the back. Glue the field top "
            "(the same shape with the diamond opening) exactly on the riser.",
            "Inlay: drop the birch base-path ring into the diamond opening, then the walnut infield square into "
            "the ring (engraved mound up, small slots running left-right and front-back). Both finish flush. "
            "A thin film of glue under each holds them; press flat for a few minutes.",
            "Bases: glue each walnut pad on a corner of the birch path (first, second and third base), "
            "then a birch square centred on each pad. Glue the walnut home-plate pad at the front corner, point "
            "toward you, and the birch home plate on it.",
            "Bat: glue the walnut shadow layer on the front ledge, centred, then the birch bat centred on it "
            "(knob on the left).",
            "Name plate: stick the VHB strip on its back, line the plate's two holes up with the pilot holes in the "
            "plinth front, press it on and tap in the two brass escutcheon pins.",
            "Cradle: hold plate A (slot from the bottom) upright left-right, slide plate B (slot from the ball "
            "seat) down over it from above to make a cross. Press the four tabs into the slots in the infield. "
            "No glue: it lifts out for dusting.",
            "Stick the felt pads under the corners and set the ball in the cradle.",
        ],
        sample_text=PLATE_TEXT,
        personalization=("Name plate line (PLATE_TEXT), up to ~40 characters: team, year, title. Ball size: "
                         "BALL = 'baseball' (73-75 mm) or 'softball' (12 in, 96-98 mm); set KEEPSAKE_BALL=softball "
                         "and re-run. Softball changes only the two cradle plates and the infield slots."),
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #43): the six-leg clear cage cradle is now the concept's simple "
            "2-piece ring (each plate: an open-top ring round the ball on one short stem and foot bar, "
            "cross-halved); the base-path inlay is widened from 9 to 14 mm and the bases and home plate are "
            "about 40 % bigger, so the diamond reads bold. Maple -> birch; the gold/black plastic plate -> gold "
            "mirror acrylic, reverse-engraved; the customer oil step is dropped. Vendor split: Ponoko cuts the "
            "walnut (Pololu has no walnut), the birch inlay/bases/bat (same order) and the gold mirror plate (the "
            "one Ponoko acrylic colour); the clear cradle plates are Pololu stock (or add them to the Ponoko "
            "order for a single shipment). No paint, stain or solvent work. "
            f"Price $109 is a guess at retail for a premium personalised kit; not costed against a quote. "
            f"{n_pieces} pieces, {len(parts)} part files. Materials: walnut ply 6.4 mm (plinth, field riser), "
            "walnut ply 3.2 mm (field top, infield, bat shadow, base pads), birch ply 3 mm (base-path ring, "
            "bat, bases), clear cast acrylic 3 mm (cradle) and gold mirror acrylic 3 mm for the plate. Every part fits the 305 x 508 mm sheet (largest: "
            f"{big.name}, {big.shape.bounds[2] - big.shape.bounds[0]:.0f} x "
            f"{big.shape.bounds[3] - big.shape.bounds[1]:.0f} mm). Estimated sheets: walnut 6.4 x 3 (bottom + "
            "lid top; riser + lid lip; four walls), walnut 3.2 x 1, birch 3 x 1 (half sheet), acrylic 3 mm "
            "offcut (2 plates about 110 x 110 mm), one plate blank. All engraving is on the top face. The inlay "
            f"pieces are drawn {INLAY_CLR} mm under their pocket per side; kerf adds about 0.1 mm, so they "
            f"should press in snug. Cradle seat radius {info['ball_max'] / 2 + 0.5:.1f} mm ({BALL}). A test cut "
            "of the inlay (ring + infield in the field top) and the cradle cross-halving with a real ball is "
            "advised. The Blender post-step in this module swaps the ball stand-in for a stitched baseball."
            + FULFIL),
    )
