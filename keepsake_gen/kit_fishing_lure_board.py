"""Profit kit (round 11, #120): walnut fishing-lure wall board, engraved bass and "GONE FISHIN' — TOM'S LURES".

FIX 2026-10-30 (AUDIT_4 #120): the procedural cartoon fish (lattice body, crown dorsal, small closed mouth) is
replaced by a traced largemouth-bass drawing (art/fishing-lure-board/bass.png -> bass.json): huge open jaw,
spiny dorsal, lateral stripe as knock-out. bass() below is the old procedural fish, kept for reference only.
Previous version: _replaced/kit_fishing_lure_board_pre_fix.py.

Concept: 09_Ideabook/concepts/round11/120-fishing-lure-board.png (round11/PROMPT.md concept 120).

NO laser-cut parts. The board is a BOUGHT solid walnut plaque 14 x 10 x 3/4 in; the fabricator engraves
the top (front) face only: a bold filled largemouth bass (our own geometry, 2 mm knock-out detail), HEADLINE, a short rule, LINE2,
and a small locator dot where each hook goes. The hooks are BOUGHT solid-brass single robe hooks (1 screw
each); the customer screws them on at the dots and hangs their own lures. A sawtooth hanger hangs it.

Parameters: HEADLINE, LINE2, N_HOOKS (3-7).
World: board hanging on the wall plane y = PT, front face toward -Y, bottom edge at z = 0, mm.
Rebuild: run_kits.py, then blender_build.py, then this module in Blender (lure shapes, see below).
"""
import os
import sys


# ------------------------------------------------------------------ Blender post-step
# The generator has no ellipsoid component, so the lures are exported as cylinder stand-ins (lure_body_N).
# Run after blender_build.py:  blender -b --factory-startup --python kit_fishing_lure_board.py -- --samples 64
# It swaps each stand-in for a smooth lure-shaped ellipsoid with a clear lip, re-renders and re-exports the GLB.
def _blender_post():
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    slug = "fishing-lure-board"
    out = os.path.join(BB.MODELS, slug)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
    BB.setup_render()
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    import math
    lip_mat = BB.plain("lure_lip_clear", (0.9, 0.92, 0.9), rough=0.05, trans=0.9)
    hook_mat = BB.plain("treble_steel", (0.08, 0.08, 0.09), rough=0.3, metal=1.0)
    eye_mat = BB.plain("lure_eye", (0.02, 0.02, 0.02), rough=0.2, coat=0.6)

    def adopt(q, smooth=True):
        for f in q.data.polygons:
            f.use_smooth = smooth
        mw = q.matrix_world.copy()
        q.parent = root
        q.matrix_world = mw
        q["component"] = True
        objs.append(q)

    def treble(x, y, z):
        """Treble hook hanging from (x, y, z): shank plus three curved points."""
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0005, depth=0.010, location=(x, y, z - 0.005))
        sh = bpy.context.active_object
        sh.data.materials.append(hook_mat)
        adopt(sh)
        for k in range(3):
            a = 2 * math.pi * k / 3
            bpy.ops.mesh.primitive_torus_add(major_radius=0.0028, minor_radius=0.00045, major_segments=24,
                                             minor_segments=8, location=(x + 0.0028 * math.cos(a),
                                                                         y + 0.0028 * math.sin(a), z - 0.010),
                                             rotation=(math.pi / 2, 0, a + math.pi / 2))
            t = bpy.context.active_object
            t.data.materials.append(hook_mat)
            adopt(t)

    n = 0
    for o in list(objs):
        if not o.name.startswith("lure_body"):
            continue
        mat = o.material_slots[0].material
        rx, ry, h = o.dimensions.x / 2, o.dimensions.y / 2, o.dimensions.z
        c = o.matrix_world.translation.copy()
        c.z += h / 2
        objs.remove(o)
        bpy.data.objects.remove(o)
        # tapered crankbait body, nose up (it hangs from the line tie on its lip)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=c)
        s = bpy.context.active_object
        for v in s.data.vertices:
            t = (v.co.z + 1.0) / 2.0                     # 0 at the tail, 1 at the nose
            k = 0.45 + 0.55 * math.sin(math.pi * (0.25 + 0.6 * t)) if t < 0.95 else 0.9
            v.co.x *= rx * 1.15 * k
            v.co.y *= ry * 0.9 * k
            v.co.z *= h / 2
        s.name = "lure_body"
        s.data.materials.append(mat)
        adopt(s)
        # clear diving lip under the nose, angled forward
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=1.0,
                                            location=(c.x, c.y - ry * 1.1, c.z + h * 0.42))
        lip = bpy.context.active_object
        lip.scale = (rx * 0.9, ry * 1.3, 0.0010)
        lip.rotation_euler = (-1.0, 0, 0)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        lip.name = "lure_lip"
        lip.data.materials.append(lip_mat)
        adopt(lip, smooth=False)
        for sx in (-1, 1):                                # eyes
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=rx * 0.22,
                                                 location=(c.x + sx * rx * 0.62, c.y - ry * 0.35, c.z + h * 0.3))
            e = bpy.context.active_object
            e.data.materials.append(eye_mat)
            adopt(e)
        treble(c.x, c.y - ry * 0.7, c.z - h * 0.02)       # belly treble
        treble(c.x, c.y, c.z - h / 2)                     # tail treble
        n += 1
    bpy.context.scene.render.filepath = os.path.join(out, f"{slug}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
    print(f"POST {slug}: {n} lures, GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

import math

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import geom as G
import model
import r10_art as A
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "fishing-lure-board"
HEADLINE = "GONE FISHIN'"
LINE2 = "TOM'S LURES"
N_HOOKS = 5
FONT = "serif_bold"

PW, PH, PT = 355.6, 254.0, 19.0          # 14 x 10 x 3/4 in bought plaque
HOOK_Z = 128.0                           # hook screw centres, from the bottom edge
HOOK_X0 = 60.0                           # first / last hook, in from each side
LW = 0.5
BLANK_COST = 14.00   # ESTIMATE: solid walnut plaque 14 x 10 x 3/4 in (LITE_VARIANTS: 12x12 = $14)
HOOK_COST = 0.60     # ESTIMATE: solid brass single robe hook with screw, wholesale
model.MATERIALS.setdefault("walnut_plaque_14x10_plain_blank", dict(
    t=PT, label="Solid walnut plaque 14 x 10 x 3/4 in, eased edges (bought blank; front face engraved only)",
    render="walnut", laser=False))

# bass profile in body units (x 0 = tail root, 1 = snout; y up), head to the right
_UP = [(0.0, 0.08), (0.12, 0.12), (0.28, 0.23), (0.46, 0.30), (0.62, 0.31), (0.77, 0.27), (0.89, 0.19),
       (0.97, 0.11), (1.0, 0.07)]
_LO = [(1.04, -0.06), (0.95, -0.13), (0.8, -0.21), (0.6, -0.25), (0.4, -0.22), (0.22, -0.16), (0.1, -0.11),
       (0.0, -0.075)]
BASS_W, BASS_CX, BASS_CY = 124.0, 96.0, 197.0   # traced bass size / centre on the plaque (mm)
KO = 2.0        # knock-out (reverse) line width, mm; every engraved stroke and gap is >= 2 mm


def bass(x0, y0, L=124.0, Hs=82.0):
    """Bold filled largemouth bass facing right, jaw open; (x0, y0) = tail root on the centre line.
    Body, tail and fins are FILLED engraving; detail is knocked out of the fill as >= 2 mm reverse lines:
    a diamond scale lattice, the gill-cover line, the eye ring, the jaw line and the fin rays."""
    def P(u, v):
        return (x0 + u * L, y0 + v * Hs)

    def poly(pts, n=3, closed=True):
        return Polygon(A.chaikin([P(*q) for q in pts], n, closed=closed)).buffer(0)

    def ko(pts, w=KO, n=2):
        return A.ln(A.chaikin([P(*q) for q in pts], n), w)

    body = poly(_UP + _LO)
    mouth = Polygon([P(1.06, 0.035), P(0.9, -0.005), P(1.08, -0.035)])                  # open jaw wedge
    body = body.difference(mouth)
    tail = poly([(0.03, 0.06), (-0.1, 0.17), (-0.22, 0.29), (-0.2, 0.12), (-0.15, 0.0), (-0.2, -0.12),
                 (-0.22, -0.27), (-0.1, -0.16), (0.03, -0.06)], 2)
    spiny = Polygon([P(0.44, 0.27), P(0.46, 0.44), P(0.5, 0.36), P(0.53, 0.47), P(0.57, 0.37), P(0.6, 0.45),
                     P(0.63, 0.34), P(0.66, 0.38), P(0.68, 0.27)])
    soft = poly([(0.18, 0.15), (0.21, 0.31), (0.29, 0.37), (0.38, 0.35), (0.43, 0.27)], 2)
    pect = poly([(0.72, -0.03), (0.6, 0.0), (0.55, -0.1), (0.68, -0.11)], 2)
    pelvic = poly([(0.62, -0.23), (0.56, -0.37), (0.49, -0.34), (0.5, -0.22)], 2)
    anal = poly([(0.32, -0.19), (0.25, -0.33), (0.17, -0.29), (0.16, -0.15)], 2)
    fins = unary_union([tail, spiny, soft, pelvic, anal])
    # fins sit behind the body: a 2 mm reverse gap where they meet it
    fill = unary_union([body, fins.difference(body.buffer(KO))])
    cuts = []
    # diamond scale lattice on the body behind the gill cover
    scale_zone = body.intersection(Polygon([P(0.06, 0.4), P(0.74, 0.4), P(0.74, -0.4), P(0.06, -0.4)])).buffer(-2.6)
    lattice = []
    for k in range(-12, 13):
        for sgn in (1, -1):
            x = x0 + k * 13.0
            lattice.append(A.ln([(x - 60.0, y0 - 60.0 * sgn * 0.75), (x + 60.0, y0 + 60.0 * sgn * 0.75)], KO))
    cuts.append(unary_union(lattice).intersection(scale_zone))
    cuts.append(ko([(0.79, 0.27), (0.745, 0.1), (0.75, -0.06), (0.81, -0.21)], KO * 1.2, 3))   # gill cover
    cuts.append(ko([(0.9, -0.005), (0.97, -0.06)], KO))                                       # jaw line
    ex, ey = P(0.885, 0.125)
    cuts.append(Point(ex, ey).buffer(5.6, quad_segs=16).difference(Point(ex, ey).buffer(3.4, quad_segs=16)))
    for v in (-0.15, 0.0, 0.15):                                                               # tail rays
        cuts.append(ko([(-0.035, v * 0.3), (-0.17, v * 1.1)], KO))
    cuts.append(ko([(0.24, 0.23), (0.3, 0.32)], KO))                                          # soft dorsal ray
    # pectoral fin lies over the body: a 2 mm reverse ring round it
    fish = fill.difference(unary_union(cuts)).difference(pect.buffer(KO)).union(pect)
    # drop slivers thinner than the 2 mm minimum
    return fish.buffer(-0.9).buffer(0.9)


def bass_art(width=BASS_W, cx=BASS_CX, cy=BASS_CY):
    """FIX 2026-10-30: traced Codex drawing art/fishing-lure-board/bass.png (largemouth bass, head right, jaw
    wide open, spiny + soft dorsal, lateral stripe, gill plates, fin rays, all as >= 2 mm knock-outs)."""
    from trace_art import art
    g = art("fishing-lure-board/bass", width=width, cx=cx, cy=cy)
    g = G.drop_small_holes(g, 2.0)
    return g.buffer(-0.5).buffer(0.5)          # drop slivers under the 1 mm web


def hook_xs(n):
    return [HOOK_X0 + (PW - 2 * HOOK_X0) * i / (n - 1) for i in range(n)]


def engrave(headline=HEADLINE, line2=LINE2, n_hooks=N_HOOKS):
    out = [bass_art()]
    tx = 270.0
    out.append(G.text(headline, FONT, 18.0, tx, 205.0, "center", 0.8, max_w=150))
    out.append(G.rect(44.0, 2.2, tx - 22.0, 189.0))                                      # bold rule
    out.append(G.text(line2, FONT, 11.0, tx, 165.0, "center", 1.0, max_w=150))
    out += [Point(x, HOOK_Z).buffer(1.2, quad_segs=8) for x in hook_xs(n_hooks)]        # hook locator dots
    return unary_union(out)


NOTES = """Profit-designed round 11 kit. Price $89 is a guess (raised from $79 for the bold filled bass) (personalised fishing-lure display boards retail ~$50-100).

No laser cutting: a bought walnut plaque engraved on the front face only.

FIX 2026-10-30 (AUDIT_4 #120, fidelity 3, action "replace the fish with a proper bass silhouette (big mouth, spiny dorsal), filled, with knock-out detail"): the bass is now a traced drawing (Codex, art/fishing-lure-board/bass.png, traced with trace_art.py) instead of procedural geometry: a realistic largemouth side view, head right, jaw wide open with the white mouth inside, 10-spine dorsal plus a rounded soft dorsal, forked tail, the dark lateral stripe framed by two wavy knock-out lines, gill-plate arcs, an eye ring, crescent scale marks and fin rays. All filled engraving with >= 2 mm knock-outs; 124 x 57 mm (the same footprint as the old fish, so the engraving cost hardly moves). Text unchanged (GONE FISHIN' 18 mm, TOM'S LURES 11 mm). The concept's 4 corner screws are replaced by a sawtooth hanger on the back (no holes to drill).

Hooks: N_HOOKS (default 5) bought solid-brass single robe hooks, 1 screw each. The laser engraves a 2.4 mm locator dot at each screw position (a dot, not a hole: the laser cannot drill). The customer starts each screw with a 2 mm drill or the supplied awl.

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): plaque $14.00 (ESTIMATE) + engraving (bass $11.72, text, dots) + 5 hooks $3.00 + hanger/awl/card $0.80 + box $4 + card fee = $44.35 per kit, **50.2% margin at $89** (old procedural fish: $43.82, 50.8%; qty 1 the same).

Vendor split: neither Pololu nor Ponoko cuts anything. The bought walnut plaque goes from the blank supplier to an engraver that accepts customer blanks (trophy shop; ask Pololu first). Hooks, hanger and awl are drop-shipped. No colour acrylic, no paint or stain.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Plaques | Blank supplier (wholesale), shipped to the engraver in cases | Same 14 x 10 plaque as golf-ball-display (without its holes) |
| Engrave the front face, pack with the hardware bag, ship | Fabricator or trophy shop (must accept customer-supplied blanks) | |
| Brass robe hooks + screws, sawtooth hanger, awl | Hardware supplier, drop-shipped to the fabricator | |
| Per-order HEADLINE / LINE2 / N_HOOKS into the SVG | Andrew | A web order form that fills them and re-runs `python run_kits.py fishing-lure-board` removes it |
| Screw on the hooks at the dots, nail on the hanger, hang | Customer (10 minutes, a screwdriver) | Option: the blank supplier pre-drills the hook pilot holes (only if N_HOOKS stays fixed) |
"""


@product
def fishing_lure_board(headline=HEADLINE, line2=LINE2, n_hooks=N_HOOKS):
    if not 3 <= n_hooks <= 7:
        raise ValueError("N_HOOKS must be 3-7")
    xl = -PW / 2
    board = Part("walnut_plaque", "walnut_plaque_14x10_plain_blank", G.rrect(PW, PH, 4.0),
                 engrave=engrave(headline, line2, n_hooks), cut=False, poses=[upright(xl, PT, 0.0)],
                 note="BOUGHT walnut plaque 14 x 10 x 3/4 in: engrave the front face only (green outline = the "
                      "plaque). The small dots mark the hook screws.")
    xs = [xl + x for x in hook_xs(n_hooks)]
    lure_mats = ["forest_photo", "ivory_photo", "brushed_alu", "ochre_photo", "burgundy_photo", "ivory_photo",
                 "forest_photo"]
    comps = [
        Component("hook_plate", "cyl", (6.5, 3.0), "brass", [Pose((x, 0.0, HOOK_Z), (90, 0, 0)) for x in xs]),
        Component("hook_arm", "cyl", (2.3, 14.0), "brass", [Pose((x, -3.0, HOOK_Z), (90, 0, 0)) for x in xs]),
        Component("hook_curl", "torus", (5.5, 2.2), "brass",
                  [Pose((x, -17.0 + 5.5, HOOK_Z - 2.5), (0, 90, 0)) for x in xs]),
        Component("lure_ring", "torus", (3.0, 0.6), "brushed_alu",
                  [Pose((x, -13.0, HOOK_Z - 10.0), (0, 90, 0)) for x in xs]),
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brass", [Pose((-20.0, PT, PH - 25.0))]),
    ]
    comps += [Component(f"lure_body_{i + 1}", "cyl", (7.0 if i % 2 else 8.5, 58.0 if i % 2 else 48.0),
                        lure_mats[i], [Pose((x, -13.0, HOOK_Z - 13.0 - (58.0 if i % 2 else 48.0)))])
              for i, x in enumerate(xs)]
    summary = (f"Fishing-lure board, {PW:.0f} x {PH:.0f} x {PT:.0f} mm (14 x 10 x 3/4 in): a bought solid walnut "
               f"plaque engraved with a bold filled bass, \"{headline}\" and \"{line2}\", with {n_hooks} brass hooks "
               "for lures.")
    prod = Product(
        SLUG, "Fishing Lure Board", 89, "gift", summary, [board], components=[c for c in comps if c.poses],
        camera="wall", stand="wall", priority=1,
        hardware=["1 x solid walnut plaque 14 x 10 x 3/4 in (bought blank), engraved",
                  f"{n_hooks} x solid brass single robe hook ~1-1/4 in with its screw",
                  "1 x sawtooth picture hanger 40 mm with 2 nails", "1 x small awl (to start the hook screws)"],
        assembly=[
            "Lay the board face up on a towel. At each small engraved dot, press the awl in firmly and twist to "
            "start a hole (or drill 2 mm, 10 mm deep).",
            "Screw a brass hook onto each dot, hook pointing up, until its plate sits flat. Do not over-tighten.",
            "Turn the board over, centre the sawtooth hanger 25 mm below the top edge and tap in its nails.",
            "Hang it on a nail or picture hook, then hang a lure from each hook by its front ring.",
        ],
        sample_text=f"{headline} / {line2}",
        personalization="HEADLINE (up to ~14 characters), LINE2 (up to ~16, e.g. TOM'S LURES) and N_HOOKS (3-7).",
        process_notes=NOTES,
    )
    prod._hw_cost = n_hooks * HOOK_COST + 0.80
    prod._blank_cost = {"walnut_plaque_14x10_plain_blank": BLANK_COST}
    prod._max_mm = PW
    return prod
