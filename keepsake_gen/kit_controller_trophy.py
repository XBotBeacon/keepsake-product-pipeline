"""Advanced flat-pack kit: esports controller trophy, really lit from inside, on a black acrylic LED base.

Concept: 09_Ideabook/concepts/round2/08-controller-trophy.png (round2/PROMPT.md concept 08).
REBUILT 2026-10-28 (audit AUDIT_1 #7, scored 2/5). The old module is in
_replaced/kit_controller_trophy_pre_rebuild.py.

What changed against the old flat slab:
  * outline and grip contours are traced line art (art/controller-trophy/outline.png and
    grip_contours.png, drawn by Codex from the concept, traced with trace_art.py);
  * a laminated edge band: walnut / clear / birch / clear / birch, the birch ring
    notched in a staggered finger-joint rhythm;
  * sculpted grips: three stacked contour layers (birch, walnut, walnut) on each grip;
  * D-pad, four face buttons, touchpad, menu pills, home button, sticks (3 collars + clear
    column), bumpers and triggers are all separate layered parts;
  * REAL light: the body is hollow. A 9 mm LED cavity (between the back plate and a clear
    bed layer) holds an addressable RGB strip. It back-lights every clear control (they are
    press-fitted through the walnut face and stand on the frosted clear bed), and it
    edge-lights the clear 6 mm glow ring, its two legs and the clear bumpers. A second strip
    in the base lights the two clear bottom layers of the base (glowing band + pool of light).
  * no solvent welding anywhere: the body stack is held by 10 brass pins pressed into the two
    walnut skins; controls and fascia are press-fits / slots; only wood-to-wood joints are glued.

2D frame of the upright parts: x across (0 = centre), y up, y = 0 = top surface of the base.
World: front faces -Y.

Blender post-step (glow, UV-print colours, dark "desk" lighting):
  blender -b --factory-startup --python kit_controller_trophy.py -- --samples 96
"""
import os
import sys

SLUG = "controller-trophy"


# ====================================================================== Blender post-step
def _blender_glow():
    """blender_build.py has no emissive material. This turns the clear light-path parts into
    a purple->cyan glowing acrylic (gradient across X, like the concept), colours the UV-printed
    areas, dims the studio to a dark desk look, re-renders the preview, saves the .blend and
    re-exports the GLB (with an emissive, non-procedural acrylic so the web model glows too)."""
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene

    VIOLET, CYAN = (0.55, 0.12, 1.0), (0.05, 0.75, 1.0)

    def glow_mat(name, strength, trans=0.6, rough=0.25):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (0.25, 0.22, 0.35, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Transmission Weight"].default_value = trans
        b.inputs["IOR"].default_value = 1.49
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = -0.16
        mr.inputs["From Max"].default_value = 0.16
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        e = ramp.color_ramp.elements
        e[0].color = (*VIOLET, 1)
        e[1].color = (*CYAN, 1)
        e[0].position, e[1].position = 0.25, 0.8
        nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = strength
        m.diffuse_color = (0.45, 0.35, 1.0, 1)
        return m

    def flat_mat(name, color, emit=0.0, rough=0.3, trans=0.0):
        m = BB.plain(name, color, rough=rough, trans=trans)
        b = m.node_tree.nodes.get("Principled BSDF")
        if emit:
            b.inputs["Emission Color"].default_value = (*color, 1)
            b.inputs["Emission Strength"].default_value = emit
        return m

    glow_core = glow_mat("ct_glow_core", 3.2, trans=0.3)       # edge band rings, legs, base band
    glow_pipe = glow_mat("ct_glow_pipe", 1.6, trans=0.5, rough=0.35)   # light pipes (frosted tops)
    glow_bed = glow_mat("ct_glow_bed", 1.5, trans=0.6)
    prints = {
        "face_button_violet": flat_mat("ct_uv_violet", (0.50, 0.10, 1.0), emit=3.0),
        "face_button_cyan": flat_mat("ct_uv_cyan", (0.02, 0.70, 1.0), emit=3.0),
        "face_button_magenta": flat_mat("ct_uv_magenta", (0.95, 0.10, 0.75), emit=3.0),
        "face_button_blue": flat_mat("ct_uv_blue", (0.10, 0.25, 1.0), emit=3.0),
        "base_fascia": flat_mat("ct_uv_gold", (0.85, 0.62, 0.25), rough=0.35),
    }
    diffuser = glow_mat("ct_glow_diffuser", 2.6, trans=0.1, rough=0.6)
    for k in ("dpad", "touchpad", "home_button", "stick_column_top"):
        prints[k] = diffuser
    print_black = BB.plain("ct_uv_black", (0.012, 0.012, 0.014), rough=0.12, coat=0.6)
    glossy_black = BB.plain("ct_black_acrylic", (0.008, 0.008, 0.01), rough=0.06, coat=1.0)

    CORE = ("glow_ring", "bed_layer", "base_1_clear", "base_2_clear", "bumper")
    PIPES = ("dpad", "face_button", "touchpad", "menu_pill", "home_button", "stick_column")
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    for o in objs:
        name = o.name.split(".")[0]
        key = o.get("material", "")
        for slot in o.material_slots:
            mn = slot.material.name if slot.material else ""
            if mn.startswith("photo"):
                for k, m in prints.items():
                    if name.startswith(k):
                        slot.material = m
            elif name.startswith(CORE) and mn.startswith(("acrylic", "engrave_frost")):
                slot.material = glow_bed if name.startswith("bed_layer") else glow_core
            elif name.startswith(PIPES) and mn.startswith(("acrylic", "engrave_frost")):
                slot.material = glow_pipe
            elif key == "acrylic_black_3" and mn.startswith("black"):
                slot.material = glossy_black
            elif name.startswith("base_fascia") and mn.startswith("black"):
                slot.material = print_black
    # dark desk: dim the studio, darken the sweep, add a faint violet/cyan wash behind
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.30
    for m in bpy.data.materials:
        if m.name.startswith("backdrop"):
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (0.05, 0.045, 0.06, 1)
            b.inputs["Roughness"].default_value = 0.35
    if sc.world:
        bg = sc.world.node_tree.nodes.get("Background")
        bg.inputs["Color"].default_value = (0.05, 0.04, 0.10, 1)
        bg.inputs["Strength"].default_value = 0.3
    sc.view_settings.exposure = 0.0
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)

    # web model: non-procedural emissive materials (exported as glTF emissive), baked wood
    web_core = flat_mat("ct_glow_web", (0.42, 0.35, 1.0), emit=2.0, rough=0.2, trans=0.3)
    for o in objs:
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith("ct_glow_"):
                slot.material = web_core
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"GLOW {SLUG}: GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_glow()
        raise SystemExit(0)

# ====================================================================== generator side
import math  # noqa: E402

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

# ------------------------------------------------------------------ extra materials (sourcing)
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (Ponoko stock colour)', render="black_metal", laser=True))
model.MATERIALS.setdefault("acrylic_clear_3_uv", dict(
    t=3.0, label='Cast acrylic, clear 3 mm, UV colour printed (Pololu)', render="acrylic_clear", laser=True))
model.MATERIALS.setdefault("acrylic_clear_6_uv", dict(
    t=6.0, label='Cast acrylic, clear 6 mm, UV colour printed (Pololu)', render="acrylic_frost", laser=True))
model.MATERIALS.setdefault("walnut_3_ponoko", dict(
    t=3.2, label='Solid walnut 3.2 mm (Ponoko)', render="walnut", laser=True))

W3, B3, C3, C6, K3 = "walnut_3_ponoko", "birch_3", "acrylic_clear_3", "acrylic_clear_6", "acrylic_black_3"
tW3, tB3, tC3, tC6, tK3 = T(W3), T(B3), T(C3), T(C6), T(K3)

# ------------------------------------------------------------------ key dimensions (mm)
WIDTH = 300.0                 # controller body width
LIFT = 26.0                   # grip bottoms sit this far above the base top
RIM = 14.0                    # width of the ring layers round the LED cavity
PIN_R_WOOD, PIN_R_CLEAR = 1.45, 1.65     # 3 mm brass pins: press in walnut, clearance elsewhere
PRESS = 0.05                  # control holes in the walnut face are this much smaller (press fit)

BASE_L, BASE_D, LIP = 330.0, 104.0, 4.0
FOOT_H = 8.0
N_BLACK_SLOTTED = 4           # black layers above the channel layer (3 slotted + top)
FASCIA_T = T("acrylic_clear_3_uv")


def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    return max(G.polys(g), key=lambda p: p.area)


def filled(p):
    return Polygon(p.exterior)


# ------------------------------------------------------------------ traced art
def _outline():
    g = art("controller-trophy/outline", width=WIDTH)
    g = filled(largest(g.buffer(0.6).buffer(-0.6)))
    g = g.buffer(-1.5, quad_segs=10).buffer(1.5, quad_segs=10)          # smooth tiny trace jitter
    sym = unary_union([g, affinity.scale(g, -1, 1, origin=(0, 0))])     # enforce symmetry
    sym = sym.intersection(affinity.scale(sym, -1, 1, origin=(0, 0)))
    g = largest(sym)
    k = WIDTH / (g.bounds[2] - g.bounds[0])
    return affinity.scale(g, k, k, origin=(0, 0))


def _contours():
    """Nested contour loops -> filled levels, sorted big to small."""
    g = art("controller-trophy/grip_contours", width=WIDTH)
    loops = sorted((filled(p) for p in G.polys(g) if p.area > 50), key=lambda p: -p.area)
    return loops


_O = _outline()
_DY = LIFT - _O.bounds[1]
OUTLINE = affinity.translate(_O, 0, _DY)
TOP_Y = OUTLINE.bounds[3]
BOT_Y = OUTLINE.bounds[1]
CAVITY = largest(OUTLINE.buffer(-RIM, quad_segs=12))
CONTOURS = [affinity.translate(c, 0, _DY) for c in _contours()]

# ------------------------------------------------------------------ controls layout (relative to top)
CY = TOP_Y
DPAD_C = (-86.0, CY - 66.0)
BTN_C = (86.0, CY - 66.0)
BTN_OFF, BTN_R = 21.0, 9.5
BTN_COLOURS = ["violet", "cyan", "magenta", "blue"]          # top, right, bottom, left
TOUCH_C, TOUCH_W, TOUCH_H = (0.0, CY - 42.0), 84.0, 44.0
PILL_C = [(-56.0, CY - 24.0), (56.0, CY - 24.0)]
STICK_C = [(-42.0, CY - 104.0), (42.0, CY - 104.0)]
STICK_R = 12.0                                               # clear column radius
COLLAR_R = [22.0, 19.5, 16.5]                                # walnut, birch, walnut collars
HOME_C, HOME_R = (0.0, CY - 100.0), 6.5


def dpad_shape(cx, cy):
    arm, w = 40.0, 13.5
    p = unary_union([G.rrect(arm, w, 2.5, cx - arm / 2, cy - w / 2),
                     G.rrect(w, arm, 2.5, cx - w / 2, cy - arm / 2)])
    return fillet(p, 1.5)


def btn_centres():
    cx, cy = BTN_C
    return [(cx, cy + BTN_OFF), (cx + BTN_OFF, cy), (cx, cy - BTN_OFF), (cx - BTN_OFF, cy)]


def pill_shape(cx, cy):
    return G.rrect(14, 6.5, 3.2, cx - 7, cy - 3.25)


def touch_shape(cx, cy):
    return G.rrect(TOUCH_W, TOUCH_H, 7.0, cx - TOUCH_W / 2, cy - TOUCH_H / 2)


CONTROLS = unary_union(
    [dpad_shape(*DPAD_C), touch_shape(*TOUCH_C), G.circle(*HOME_C, HOME_R)]
    + [G.circle(x, y, BTN_R) for x, y in btn_centres()] + [pill_shape(*c) for c in PILL_C]
    + [G.circle(x, y, STICK_R, 64) for x, y in STICK_C])


# ------------------------------------------------------------------ grips (sculpted contour layers)
def grip_zone(side, shrink=0.0):
    """Soft elliptical zone over one grip (long axis leaning in toward the top, like the grip)."""
    return G.ellipse(side * 110.0, BOT_Y + 52.0, 44.0 - shrink, 70.0 - shrink, res=96, angle=side * 18.0)


def grip_layers():
    """Four stacked levels per grip from the traced contour loops, clipped to the grip zone:
    1 walnut (outer body loop), 2 birch (second loop), 3 walnut (level 2 less 3.5 mm, so only a
    thin birch line shows, like the concept's light laminate lines), 4 walnut peak (the traced
    teardrop). Returns the 4 levels (both grips each)."""
    pins = unary_union([G.circle(x, y, 4.5) for x, y in PIN_PTS])
    keep = unary_union([CONTROLS.buffer(8.0)] + [G.circle(x, y, COLLAR_R[0] + 5) for x, y in STICK_C])
    tear = unary_union(CONTOURS[3:5]) if len(CONTOURS) >= 5 else CONTOURS[-1].buffer(-12)
    zone = lambda k: unary_union([grip_zone(s, k) for s in (-1, 1)])      # noqa: E731
    l1 = CONTOURS[1].intersection(zone(0)).difference(keep).difference(pins)
    l2 = CONTOURS[2].intersection(zone(7)).intersection(l1.buffer(-3.5))
    l3 = l2.buffer(-3.5)
    l4 = tear.buffer(3.0).intersection(l3.buffer(-3.0))
    levels = []
    for g in (l1, l2, l3, l4):
        g = fillet(g, 2.5)
        levels.append(unary_union([p for p in G.polys(g) if p.area > 150]))
    return levels


# ------------------------------------------------------------------ brass pins (through the stack rim)
def _pin_points(n=4):
    """n pins per side on the rim mid-line, mirrored, skipping the bumper pockets."""
    mid = OUTLINE.buffer(-RIM / 2, quad_segs=12).exterior
    pts, k = [], 0
    while len(pts) < n and k < 400:
        p = mid.interpolate(k / 400, normalized=True)
        k += 1
        if p.x > -8 or (p.y > TOP_Y - 30 and -132 < p.x < -70):
            continue
        if all(math.hypot(p.x - x, p.y - y) > mid.length / (2.4 * n) for x, y in pts):
            pts.append((round(p.x, 2), round(p.y, 2)))
    return pts + [(-x, y) for x, y in pts]


PIN_PTS = _pin_points()


# ------------------------------------------------------------------ bumpers / triggers
def shoulder_piece(rise, depth_in, x0, x1):
    """Strip that follows the top edge between |x| = x0..x1, standing `rise` above it and
    reaching `depth_in` below it. Both sides."""
    out = []
    for s in (-1, 1):
        lo, hi = sorted((s * x0, s * x1))
        up = affinity.translate(OUTLINE, 0, rise)
        band = up.difference(OUTLINE.buffer(-depth_in)).intersection(box(lo, TOP_Y - 45, hi, TOP_Y + 30))
        band = band.intersection(box(lo, TOP_Y - 24, hi, TOP_Y + 30))
        out.append(fillet(largest(band), 1.2))
    return out


BUMPERS = shoulder_piece(4.0, 8.0, 80, 122)      # clear 6, in the glow-ring plane
TRIGGERS = shoulder_piece(8.0, 20.0, 86, 116)   # walnut 3, glued on the back plate


# ------------------------------------------------------------------ legs
def _leg(side):
    half = OUTLINE.intersection(box(0, -10, 400, 400) if side > 0 else box(-400, -10, 0, 400))
    low = half.intersection(box(-400, BOT_Y - 1, 400, BOT_Y + 3))
    gx = (low.bounds[0] + low.bounds[2]) / 2
    fx = gx - side * 6.0
    cap = half.intersection(box(gx - 26, BOT_Y - 1, gx + 26, BOT_Y + 22))
    foot = G.rect(44.0, 1.0, fx - 22.0, 0)
    return unary_union([cap, foot]).convex_hull, fx


_LEGS = [_leg(-1), _leg(1)]
LEG_X = [fx for _, fx in _LEGS]
TAB_W = 32.0
BASE_TOP_Z = FOOT_H + 2 * tC3 + (1 + N_BLACK_SLOTTED) * tK3     # world z of the base top
TAB = N_BLACK_SLOTTED * tK3 + 1.5                                 # tabs reach 1.5 mm into the channel


def with_legs(shape):
    g = unary_union([shape] + [lg for lg, _ in _LEGS])
    g = fillet(g, 7.0) if False else g.buffer(8, quad_segs=10).buffer(-8, quad_segs=10)
    g = g.intersection(box(-400, 0, 400, 400))
    tabs = [G.rect(TAB_W, TAB + 0.5, lx - TAB_W / 2, -TAB) for lx in LEG_X]
    return unary_union([g] + tabs)


# ------------------------------------------------------------------ depth stack (world y, front = -Y)
# back -> front: trigger | back | birch ring | glow ring (+legs, bumpers) | birch ring | bed (+legs) | face | grips
STACK = [("back_plate", tB3), ("glow_ring", tC6),
         ("ring_birch_front", tB3), ("bed_layer", tC3), ("face", tW3)]
Y_BACK = 12.0
_ys, _y = {}, Y_BACK
for nm, t in STACK:
    _ys[nm] = _y                 # y_back of this layer
    _y -= t
Y_FACE_FRONT = _y
STACK_T = Y_BACK - Y_FACE_FRONT
LEG_PLANES = [(_ys["glow_ring"], tC6), (_ys["bed_layer"], tC3)]   # (y_back, t)
BASE_YC = (_ys["glow_ring"] + _ys["bed_layer"] - tC3) / 2         # base centred on the legs


def notched(ring, phase):
    """Finger-joint rhythm: 3 mm deep x 8 mm notches round the outer edge, staggered per layer."""
    ext = OUTLINE.exterior
    n = int(ext.length // 40)
    cuts = []
    for i in range(n):
        p = ext.interpolate((i + phase) / n, normalized=True)
        if p.y > TOP_Y - 14 and any(b.buffer(4).contains(p) for b in BUMPERS):
            continue
        if any(math.hypot(p.x - x, p.y - y) < 9 for x, y in PIN_PTS):
            continue
        cuts.append(G.rect(8, 8, p.x - 4, p.y - 4).intersection(OUTLINE.exterior.buffer(3.0)))
    return ring.difference(unary_union(cuts).buffer(0.01))


def pin_holes(r):
    return unary_union([G.circle(x, y, r, 24) for x, y in PIN_PTS])


# ------------------------------------------------------------------ parts
def body_parts():
    parts = []
    z0 = BASE_TOP_Z
    up = lambda nm: upright(0, _ys[nm], z0)              # noqa: E731
    ring = OUTLINE.difference(CAVITY)

    # 1 face (walnut): press-fit holes for every clear control, engraved rings round the buttons
    holes = CONTROLS.buffer(-PRESS, join_style="mitre")
    face = OUTLINE.difference(unary_union([holes, pin_holes(PIN_R_WOOD)]))
    eng = unary_union([G.ring(G.circle(x, y, BTN_R + 4.5, 64), G.circle(x, y, BTN_R + 2.5, 64))
                       for x, y in btn_centres()]
                      + [G.ring(dpad_shape(*DPAD_C).buffer(4.5, join_style="round"),
                                dpad_shape(*DPAD_C).buffer(2.5, join_style="round"))]
                      )
    eng = eng.intersection(face.buffer(-0.3))
    parts.append(Part("face", W3, face, engrave=eng, poses=[up("face")],
                      note="Front skin. The clear controls press into its holes from the front and stand on "
                           "the clear bed behind it. Engraved rings frame the buttons and D-pad."))

    # 2 bed (clear 3, with legs)
    bed = with_legs(OUTLINE).difference(pin_holes(PIN_R_CLEAR))
    parts.append(Part("bed_layer", C3, bed, poses=[up("bed_layer")],
                      note="Clear bed + front pair of legs. The controls stand on it; its edge is the thin "
                           "front glow line."))

    # 3 / 5 birch rings, notched (finger-joint look), 6 = glow ring with legs and bumper pockets
    parts.append(Part("ring_birch_front", B3, notched(ring, 0.0).difference(pin_holes(PIN_R_CLEAR)),
                      poses=[up("ring_birch_front")], note="Edge-band layer (birch), notched."))
    glow = with_legs(OUTLINE).difference(CAVITY)
    pockets = unary_union([b.intersection(OUTLINE).buffer(SLOT_CLEARANCE / 2, join_style="mitre")
                           for b in BUMPERS])
    glow = glow.difference(unary_union([pockets, pin_holes(PIN_R_CLEAR)]))
    glow = unary_union([p for p in G.polys(glow) if p.area > 100])
    parts.append(Part("glow_ring", C6, glow, poses=[up("glow_ring")],
                      note="Clear 6 mm glow ring + rear legs. The LED cavity lights its inner edge; light "
                           "leaves at the outer edge (the bright band), runs down the legs and into the bumpers."))

    # back plate (birch, hidden) with a cable hole
    cable = G.circle(LEG_X[1] - 4, BOT_Y + 30, 3.5, 24)
    back = OUTLINE.difference(unary_union([pin_holes(PIN_R_WOOD), cable]))   # birch: light cavity floor
    parts.append(Part("back_plate", B3, back, poses=[up("back_plate")],
                      note="Back skin (birch: its pale face reflects the LED light round the cavity). The LED strip follows the printed strip template on its inside face; the "
                           "strip's lead exits through the small hole above the right leg."))

    # bumpers (clear 6, sit in the glow-ring pockets) and triggers (walnut, glued on the back)
    for nm, sh in (("bumper_left", BUMPERS[0]), ("bumper_right", BUMPERS[1])):
        bx = sh.centroid.x
        hole = G.circle(bx, TOP_Y - 3.0, PIN_R_CLEAR, 24) if False else None
        parts.append(Part(nm, C6, sh, poses=[up("glow_ring")],
                          note="Clear bumper: drops into the glow ring's shoulder pocket, trapped between the "
                               "two birch rings; lit through the ring."))
    for nm, sh in (("trigger_left", TRIGGERS[0]), ("trigger_right", TRIGGERS[1])):
        parts.append(Part(nm, W3, sh, poses=[upright(0, _ys["back_plate"] + tW3, z0)],
                          note="Trigger: glue to the back of the back plate, top edge standing 8 mm proud."))

    # sculpted grip layers on the face
    lv = grip_layers()
    yf = Y_FACE_FRONT
    for i, (g, mat) in enumerate(zip(lv, (W3, B3, W3, W3))):
        parts.append(Part(f"grip_layer_{i + 1}", mat, g, poses=[upright(0, yf, z0)],
                          note=f"Sculpted grip level {i + 1} (both grips in one file: two pieces). Wood-glue "
                               f"onto the level below, centred inside it (3 mm step all round)."))
        yf -= T(mat)
    return parts, lv


def strip_path():
    """LED strip centre line on the back plate: left grip -> under D-pad -> across under the
    touchpad -> buttons -> right grip -> back across under the sticks. Five runs, four folds."""
    from shapely.geometry import LineString
    return LineString([(-106.0, BOT_Y + 44), (-84.0, CY - 60.0), (84.0, CY - 60.0), (106.0, BOT_Y + 44),
                       (62.0, STICK_C[0][1]), (-62.0, STICK_C[0][1])])


def control_parts():
    parts = []
    z0 = BASE_TOP_Z
    yb = _ys["face"]                    # controls stand on the bed's front = face back plane
    P = lambda x, y: upright(x, yb, z0 + y)       # noqa: E731

    dp = dpad_shape(0, 0)
    bevel = G.ring(dp.buffer(-1.6, join_style="mitre"), dp.buffer(-3.2, join_style="mitre"))
    arrows = []
    for ang in (0, 90, 180, 270):
        t = Polygon([(15.0, 0), (10.5, 3.2), (10.5, -3.2)])
        arrows.append(affinity.rotate(t, ang, origin=(0, 0)))
    parts.append(Part("dpad", "acrylic_clear_6_uv", dp, photo=unary_union([bevel] + arrows),
                      poses=[P(*DPAD_C)], note="Clear D-pad light pipe, press-fit into the face; bevel line + arrows "
                                               "UV-printed in translucent white (diffuser ink)."))

    for (x, y), col in zip(btn_centres(), BTN_COLOURS):
        disc = G.circle(0, 0, BTN_R, 64)
        print_ring = G.ring(G.circle(0, 0, BTN_R - 0.4, 64), G.circle(0, 0, BTN_R - 3.2, 64))
        parts.append(Part(f"face_button_{col}", "acrylic_clear_6_uv", disc, photo=print_ring,
                          poses=[P(x, y)],
                          note=f"Clear 6 mm button, UV-printed translucent {col} ring on top (glows that colour). "
                               f"Press-fit into the face."))

    tp = touch_shape(0, 0)
    tp_eng = tp.buffer(-3.0, join_style="round")
    parts.append(Part("touchpad", "acrylic_clear_6_uv", tp, photo=tp_eng, poses=[P(*TOUCH_C)],
                      note="Clear 6 mm touchpad, face UV-printed translucent white (diffuser) inside a clear "
                           "3 mm border, press-fit; glows evenly."))
    parts.append(Part("menu_pill", C6, pill_shape(0, 0), poses=[P(x, y) for x, y in PILL_C],
                      note="2 small menu-button light pipes, press-fit."))
    parts.append(Part("home_button", "acrylic_clear_6_uv", G.circle(0, 0, HOME_R, 48),
                      photo=G.circle(0, 0, HOME_R - 2.2, 48), poses=[P(*HOME_C)],
                      note="Round home button light pipe (plain disc, white diffuser dot printed), press-fit."))

    # sticks: 2 clear columns stacked per stick; walnut / birch / walnut collars glued on the face
    col_eng = G.ring(G.circle(0, 0, STICK_R - 2.5, 64), G.circle(0, 0, STICK_R - 4.7, 64))
    parts.append(Part("stick_column", C6, G.circle(0, 0, STICK_R, 64),
                      poses=[P(x, y) for x, y in STICK_C], count=2,
                      note="Lower stick column (clear 6 mm), press-fit through the face onto the bed."))
    parts.append(Part("stick_column_top", "acrylic_clear_6_uv", G.circle(0, 0, STICK_R, 64), photo=col_eng,
                      poses=[upright(x, yb - tC6, z0 + y) for x, y in STICK_C], count=2,
                      note="Upper stick column with a UV-printed white diffuser ring, press-fit into the collars on top of the lower one."))
    y = Y_FACE_FRONT
    for i, (r, mat) in enumerate(zip(COLLAR_R, (W3, B3, W3))):
        bore = STICK_R - PRESS if i == 2 else STICK_R + 0.1     # top collar grips the upper column
        parts.append(Part(f"stick_collar_{i + 1}", mat, G.ring(G.circle(0, 0, r, 72), G.circle(0, 0, bore, 72)),
                          poses=[upright(x, y, z0 + yy) for x, yy in STICK_C], count=2,
                          note="Stick collar ring; wood-glue on the face / the collar below, centred on the column."))
        y -= T(mat)
    return parts


def base_parts():
    L, D = BASE_L, BASE_D
    yc = BASE_YC
    outer = G.rrect(L, D, 4.0, -L / 2, -D / 2)
    lipped = G.rrect(L, D + LIP, 4.0, -L / 2, -D / 2 - LIP)
    screws = unary_union([G.circle(sx * (L / 2 - 12), sy * (D / 2 - 12), 2.2, 24)
                          for sx in (-1, 1) for sy in (-1, 1)])
    ch_x0, ch_x1 = LEG_X[0] - TAB_W / 2 - 12, LEG_X[1] + TAB_W / 2 + 12
    # the legs' two planes in base-local y (base centred on yc)
    planes = [((yb - t) - yc, yb - yc) for yb, t in LEG_PLANES]
    ch_lo = min(p[0] for p in planes) - 3.0
    ch_hi = max(p[1] for p in planes) + 3.0
    # world y: front = -Y; base-local y = world y - yc, but the base is drawn with local +y = world +y
    channel = G.rrect(ch_x1 - ch_x0, ch_hi - ch_lo, 2.0, ch_x0, ch_lo)
    cable = G.rect(6.0, D / 2 - ch_hi + 1, ch_x1 - 14, ch_hi - 0.5)
    jumper = G.circle(LEG_X[1] - 4, ch_hi + 9.0, 3.0, 24)            # wire up to the controller
    slots = unary_union([G.rect(TAB_W + SLOT_CLEARANCE, (hi - lo) + SLOT_CLEARANCE,
                                lx - (TAB_W + SLOT_CLEARANCE) / 2, lo - SLOT_CLEARANCE / 2)
                         for lx in LEG_X for lo, hi in planes])
    fw = L - 24
    f_tabs = [(-fw / 2 + 40, 30.0), (fw / 2 - 70, 30.0)]
    fslots = unary_union([G.rect(w + SLOT_CLEARANCE, FASCIA_T + SLOT_CLEARANCE, x - SLOT_CLEARANCE / 2,
                                 -D / 2 - FASCIA_T - SLOT_CLEARANCE / 2 - 0.3) for x, w in f_tabs])
    z = [FOOT_H]
    mats = [C3, C3, K3] + [K3] * N_BLACK_SLOTTED
    for m in mats:
        z.append(z[-1] + T(m))
    pose = lambda i: Pose((0, yc, z[i]))      # noqa: E731
    holes_all = screws
    parts = [
        Part("base_1_clear", C3, lipped.difference(holes_all), poses=[pose(0)],
             note="Clear bottom layer (front lip). Glows at its edges; the LED strip sticks on it."),
        Part("base_2_clear", C3, lipped.difference(unary_union([holes_all, channel, fslots])), poses=[pose(1)],
             note="Clear layer with the LED channel: its channel walls take the light in, its edges glow. "
                  "Two slots at the front hold the fascia's bottom tabs."),
        Part("base_3_black", K3, outer.difference(unary_union([holes_all, channel, cable])), poses=[pose(2)],
             note="Black layer: LED channel + cable exit to the back."),
        Part("base_slotted", K3, outer.difference(unary_union([holes_all, slots, jumper])),
             poses=[pose(3 + i) for i in range(N_BLACK_SLOTTED - 1)],
             note="3 identical black layers with the 4 leg slots and the jumper-wire hole."),
        Part("base_top", K3, lipped.difference(unary_union([holes_all, slots, jumper, fslots])),
             poses=[pose(2 + N_BLACK_SLOTTED)],
             note="Black top layer with a front lip; its two front slots take the fascia's top tabs."),
    ]
    # fascia: UV printed, standing in front of the black layers between base_2 and base_top
    fh = N_BLACK_SLOTTED * tK3                       # visible height = black channel layer + slotted layers
    body = G.rect(fw, fh)
    tabs = unary_union([G.rect(w, tC3, x + fw / 2, -tC3) for x, w in f_tabs]
                       + [G.rect(w, tK3, x + fw / 2, fh) for x, w in f_tabs])
    fascia = unary_union([body, tabs])
    txt = G.text("LAN CHAMPION 2026", "sans_bold", 7.5, fw / 2, fh / 2 - 3.75, "center", 2.6, fw - 60)
    parts.append(Part("base_fascia", "acrylic_clear_3_uv", fascia, photo=txt,
                      poses=[upright(-fw / 2, yc - D / 2 - 0.3, z[2])],
                      note="Clear 3 mm, UV printed: solid gloss black field with gold-tone LAN CHAMPION 2026 "
                           "(green area = gold ink; the rest of the front is printed black). Tabs into the "
                           "slots of base_2_clear (bottom) and base_top (top)."))
    return parts, z, (ch_x0, ch_x1, ch_lo, ch_hi)


def components(base_z, ch):
    comps = []
    ch_x0, ch_x1, ch_lo, ch_hi = ch
    yc = BASE_YC
    # base LED strip on base_1 (top face) in the channel, LEDs up
    comps.append(Component("led_strip_base", "box", (ch_x1 - ch_x0 - 8, 10.0, 2.2), "cream",
                           [Pose((ch_x0 + 4, yc + (ch_lo + ch_hi) / 2 - 5.0, base_z[1]))]))
    # body LED strip: three runs lying on the back plate's front face inside the cavity
    pts = list(strip_path().coords)
    y_strip = _ys["back_plate"] - tB3                   # front face of the back plate
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        ln = math.hypot(x1 - x0, y1 - y0)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        # box: x = length, y = 2.2 (depth, toward -Y), z = 10 (width, up); rotate about Y by -ang
        a = math.radians(ang)
        ox, oz = x0 + 5.0 * math.sin(a), y0 - 5.0 * math.cos(a)
        comps.append(Component("led_strip_body", "box", (ln, 2.2, 10.0), "cream",
                               [Pose((ox, y_strip - 2.2, BASE_TOP_Z + oz), (0, -ang, 0))]))
    comps.append(Component("usb_cable", "cyl", (1.75, 60.0), "rubber",
                           [Pose((ch_x1 - 11, yc + BASE_DEPTH_HALF() + 50, base_z[1] + 1.8), (90, 0, 0))]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (BASE_L / 2 - 12), yc + sy * (BASE_D / 2 - 12)
            comps.append(Component("brass_screw_head", "cyl", (4.0, 2.4), "brass", [Pose((x, y, BASE_TOP_Z))]))
            comps.append(Component("brass_foot", "cyl", (7.0, FOOT_H), "brass", [Pose((x, y, 0))]))
    # brass pins through the body stack (flush with both skins)
    comps.append(Component("brass_pin", "cyl", (1.5, STACK_T - 0.4), "brass",
                           [Pose((x, Y_FACE_FRONT + 0.2, BASE_TOP_Z + y), (-90, 0, 0)) for x, y in PIN_PTS]))
    return comps


def BASE_DEPTH_HALF():
    return BASE_D / 2


FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave walnut and black acrylic parts | Ponoko | solid walnut 3.2 mm, black cast acrylic 3 mm |\n"
    "| Cut + engrave birch and clear acrylic parts; UV-print the 4 buttons and the fascia | Pololu | one UV layout ($50 setup) |\n"
    "| 2 addressable RGB strips + USB controller, jumper lead, 3 mm brass pins, M4 screws, brass feet, wood glue | Hardware supplier (catalog) | drop-ship to the customer or to Pololu |\n"
    "| Assembly (about 2 h + glue time) | Customer | printed card / QR video |\n"
    "| Per-order text: edit the fascia text, re-run `python run_kits.py controller-trophy`, send the new fascia print file | Andrew | shared order form can do this; Andrew only approves the proof |\n"
    "| Merging the Ponoko box, the Pololu box and the hardware bag | Andrew, until one vendor packs all | ask Pololu to receive the Ponoko parts and hardware and pack the kit, or ship 3 parcels to the customer |\n"
    "| First article / test cut: control press fits in walnut, pin press fit, LED brightness/hot spots | Andrew (once) | fold into the batched test-cut order |\n\n"
    "No stain, paint or solvent cement. Optional finish (customer): one wipe of Danish oil on the wood "
    "before assembly (keep it off the acrylic).")


@product
def controller_trophy():
    body, levels = body_parts()
    base, base_z, ch = base_parts()
    parts = body + control_parts() + base
    total_h = BASE_TOP_Z + TOP_Y + 10
    depth = STACK_T + sum(T(m) for m in (W3, B3, W3, W3)) + tW3
    summary = (f"Glowing esports controller trophy, {WIDTH:.0f} mm (12 in) wide x {total_h:.0f} mm tall, on a "
               f"{BASE_L:.0f} x {BASE_D + LIP:.0f} mm gloss-black base. Layered walnut body with a laminated "
               f"walnut / clear / birch / clear / birch edge band, sculpted 4-level grips (walnut / birch / walnut / walnut) and stacked stick collars "
               f"({depth:.0f} mm deep at the grips). The body is hollow: an RGB LED strip inside back-lights the "
               f"clear D-pad, 4 colour-printed buttons, touchpad, sticks and menu buttons and edge-lights the "
               f"glowing band, legs and bumpers; a second strip lights the base. Gold-on-black fascia: "
               f"LAN CHAMPION 2026. USB powered.")
    return Product(
        SLUG, "Controller Trophy (LAN Champion)", 149, "award", summary, parts,
        components=components(base_z, ch), camera="front_3q", priority=1,
        hardware=[
            "1 x 5 V addressable RGB LED strip (WS2812B type), 60 LED/m, 10 mm wide, IP30 (max 2.5 mm tall), "
            "1 m reel with adhesive back: cut into a 0.60 m body piece and a 0.30 m base piece at the cut marks",
            "1 x USB 5 V pixel controller with app/remote (SP110E type) + 3-pin JST-SM lead",
            "1 x 3-pin JST-SM extension lead, 30 cm (base strip -> body strip)",
            "8 x brass rod 3 mm dia, cut to 18 mm (body pins, press-fit in the walnut face and birch back)",
            "4 x M4 x 30 mm brass button-head screws + 4 x brass round feet 14 x 8 mm, M4 female thread",
            "Wood glue (Titebond II, 20 ml) for wood-to-wood layers only",
        ],
        assembly=[
            "Peel the film off every acrylic part. Don't sand any clear edge: the edges are where the light gets in and out.",
            "Body strip: stick the 0.60 m strip on the inside face of the birch back plate along the printed "
            "strip template (in the box), LEDs facing you, folding it flat at the four corners (a 45-degree fold, LEDs stay up). Push the lead "
            "out through the small hole above the right leg.",
            "Lay the clear glow ring on the back plate (no glue, outlines and pin holes aligned) and drop the two clear bumpers into its shoulder pockets. Lay the front birch ring on top.",
            "Lay the clear bed on the stack, then the walnut face. Line up the 8 pin holes and tap a brass pin through "
            "each one from the front with a mallet until flush; the pins press into both walnut skins and clamp the stack.",
            "Controls: press each clear part into its hole in the face until it touches the bed: D-pad (left), the four "
            "printed buttons (violet top, cyan right, magenta bottom, blue left), touchpad, 2 menu pills, home button and "
            "the two lower stick columns. Use thumb pressure or a block of wood and a light tap.",
            "Sticks: wood-glue the large walnut collar round each stick column on the face, then the birch collar, then "
            "the small walnut collar. Press an upper clear column into each collar stack so it sits on the lower one.",
            "Grips: wood-glue grip level 1 (walnut) onto each grip, then level 2 (birch), level 3 (walnut) and the small walnut peak, level 4, each "
            "centred inside the one below. Glue the two walnut triggers on the back plate behind the shoulders. Clamp or "
            "weight for 30 min.",
            "Base: put base_1 (clear) down, base_2 (clear, channel) on top, stick the 0.30 m strip in the channel with "
            "LEDs up and the controller lead out of the back notch of the black layer 3. Stand the printed fascia in "
            "base_2's two front slots, then stack black layer 3, the three slotted layers and the black top (its slots "
            "drop over the fascia's top tabs). Feed the jumper lead up through the hole by the right leg slots.",
            "Push the 4 brass screws down through the corner holes and thread the brass feet on underneath; finger-tight "
            "plus a quarter turn.",
            "Lower the controller's four clear leg tabs into the base slots until the shoulders sit on the base. Connect "
            "the jumper lead to the body strip's lead behind the controller, plug the USB into a 2 A USB charger and pick "
            "a scene in the app (purple-to-cyan gradient preset as photographed). Keep brightness at 60% or less on USB.",
        ],
        sample_text="LAN CHAMPION 2026",
        personalization="Fascia: event / title and year (one line, up to ~22 characters), UV printed gold-tone on "
                        "black. Optional: team or player name engraved on the back plate.",
        process_notes=(
            "Price $149 is a guess (old kit $139; now two LED strips + controller). At costing.py rates (cut $0.15-0.25 "
            "per inch dominates) the fabrication estimate is ~$208 per kit, about the same as the old slab kit (~$203 at "
            "the same rates), so neither version reaches a 50% margin at $139-149: the laser cut length of a "
            "multi-layer 12 in kit is the cost. Andrew should get a real Pololu/Ponoko quote before pricing. Cost "
            "cuts already made: no walnut where hidden (back plate birch, no rear ring), lighter base (7 layers instead of 9), "
            "UV diffuser print instead of large engraving, 8 pins. "
            "LIGHT PATH (no solvent welding): the body is a hollow stack. Between the walnut back plate and the "
            "clear bed there is a 9 mm cavity (clear glow ring 6 + birch ring 3, same inner cut-out). The body strip lies on the back plate inside it, LEDs facing forward. (1) Every "
            "clear control is a press-fit light pipe standing on the clear bed right in front of the LEDs; each control "
            "has a UV-printed white diffuser top (or colour ring) to hide the LED dots, so the D-pad, touchpad, sticks, menu pills, home "
            "button and the 4 UV-printed buttons glow. (2) The glow ring's inner edge faces the LEDs from 2-5 mm "
            "away, so light enters it, is trapped by total internal reflection and leaves at its outer edge (the "
            "bright band in the edge laminate) and down its two legs into the base; the bumpers sit in pockets of "
            "the ring and light up through the contact. (3) The base strip lies in a channel cut through the two "
            "clear base layers: their channel walls take the light in, their outer edges glow and the clear floor "
            "throws a soft pool on the desk. Black acrylic layers above stop leaks. "
            "Vendor split: Ponoko cuts the walnut (Pololu has no walnut) and the gloss-black 3 mm base layers "
            "(Ponoko stock colour; black is the kit's only coloured acrylic). Pololu cuts the birch and all clear "
            "acrylic (3 and 6 mm) and does the UV printing: the four buttons get translucent violet / cyan / "
            "magenta / blue rings and the fascia a black field with gold-tone text, all in one UV layout. "
            "Two vendors are needed because the concept is walnut and Pololu stocks no walnut and no black "
            "acrylic; a one-vendor Ponoko version is possible (Ponoko clear acrylic, buttons tinted by the LEDs "
            "instead of UV print). "
            "SILHOUETTE: generic modern gamepad traced from Codex line art (art/controller-trophy), broader body "
            "and rounder grips than any brand's pad; no PlayStation / Xbox symbols: buttons are plain colour rings, "
            "the home button a plain disc. "
            "NEEDS A TEST CUT: control press fits in Ponoko walnut (holes drawn 0.05 mm under size per side), pin "
            "press fit (2.9 mm holes), slot fits in black acrylic, LED hot spots under the buttons (6.5 mm from the "
            "strip; if spotty, add a sheet of diffuser film on the bed's back). The render's glow is added by the Blender post-step "
            "(`blender -b --factory-startup --python kit_controller_trophy.py -- --samples 96`)."
            + FULFILMENT_TOUCH),
    )
