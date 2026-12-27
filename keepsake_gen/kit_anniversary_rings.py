"""Kit: anniversary spinning rings ("J & M - 5 YEARS"), concept round4 #28
(09_Ideabook/concepts/round4/28-anniversary-rings.png).

A gimbal of nested flat rings, one ring per year (walnut / maple alternating),
with an engraved centre disc, on a slot-together walnut stand.

How it works
------------
* Every ring (and the centre disc) is a 3-layer lamination of 3.2 mm hardwood
  ply that the customer glues: FRONT face (year engraved) / CORE / BACK face.
  The core layer has the pin channels cut in it, so after gluing each ring has
  real radial holes in its edge, 3.2 mm tall - something a laser cannot drill.
* Each ring hangs inside the next on a pair of 3/32 in brass pins. The pivot
  axes alternate by 90 deg from level to level, like a real gimbal:
  stand -> ring 0 on the horizontal (X) axis, ring 0 -> ring 1 on the vertical
  axis, ring 1 -> ring 2 horizontal, ... -> centre disc.
* A pin is FIXED in the parent ring: it is pushed in from the parent's outer
  edge through a through-channel (press fit + a drop of thin CA), crosses the
  gap inside a 1/4 in brass round spacer (keeps the child centred and is the
  brass "barrel" of the concept picture) and ends in a BLIND channel in the
  child's edge, where it turns freely. Because the through-channels split the
  core into two identical halves, each core is cut as 2 half-rings.
* Rings are sized so each child's swept sphere stays inside its parent's bore:
  every ring spins all the way round, in any pose.
* Stand: two walnut uprights joined by two rails with through tenons. The
  outer ring turns on two pins pressed through the uprights; a brass spacer on
  the outside of each upright is the decorative "knob".

Customise: change YEARS (one ring per year, 1-7 rings) and the DISC lines.
"""
import math

from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union

import geom as G
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ------------------------------------------------------------------ order data
YEARS = [2022, 2023, 2024, 2025, 2026]          # one ring per year, outermost first
DISC_LINES = ["J & M —", "5 YEARS"]             # centre disc text (concept prompt)
# display pose (deg): turn of each body about its own pivot axis.
# index 0 = outer ring on the stand ... last = centre disc
POSE_ANGLES = [6.0, 22.0, 16.0, -30.0, -14.0, 18.0, 15.0, -15.0]

# ------------------------------------------------------------------ constants
T3, T6 = 3.2, 6.4                   # 1/8 in and 1/4 in hardwood ply
NL = 3                              # layers per ring (front / core / back)
STACK = NL * T3                     # 9.6 mm ring thickness
PIN_D = 2.38                        # 3/32 in brass rod
CH_PRESS = 2.25                     # through-channel width in the parent (press + CA)
CH_FREE = 2.90                      # blind channel width in the child (pin turns)
HOLE_PRESS = 2.25                   # pin hole in the stand uprights
SPACER_OD, SPACER_L = 6.35, 6.35    # 1/4 in OD x 1/4 in long brass round spacer, #4 bore
GAP = SPACER_L + 0.65               # radial gap between rings (spacer + clearance)
UP_GAP = GAP                        # gap between the outer ring and an upright
PIN_LENGTHS = [28.575, 25.4]        # 1-1/8 in, 1 in (stock lengths, choose per ring count)
OD_MAX = 300.0                      # biggest ring, keeps every part inside a 305 x 508 sheet

WOODS = ("walnut_3", "maple_3")


# ------------------------------------------------------------------ helpers
def _matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _matvec(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def _rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    if axis == "x":
        return [[1, 0, 0], [0, c, -s], [0, s, c]]
    if axis == "y":
        return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def _euler_xyz(R):
    """Blender XYZ euler (R = Rz @ Ry @ Rx) in degrees."""
    sy = max(-1.0, min(1.0, -R[2][0]))
    b = math.asin(sy)
    if abs(sy) < 0.99999:
        a = math.atan2(R[2][1], R[2][2])
        g = math.atan2(R[1][0], R[0][0])
    else:
        a = math.atan2(-R[1][2], R[1][1])
        g = 0.0
    return tuple(round(math.degrees(x), 5) for x in (a, b, g))


def _pose(R, loc):
    return Pose(tuple(round(c, 4) for c in loc), _euler_xyz(R))


def _z_to(d):
    """Rotation whose local +Z points along unit vector d."""
    z = d
    helper = [1, 0, 0] if abs(z[0]) < 0.9 else [0, 1, 0]
    x = [helper[1] * z[2] - helper[2] * z[1], helper[2] * z[0] - helper[0] * z[2],
         helper[0] * z[1] - helper[1] * z[0]]
    n = math.sqrt(sum(c * c for c in x))
    x = [c / n for c in x]
    y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
    return [[x[0], y[0], z[0]], [x[1], y[1], z[1]], [x[2], y[2], z[2]]]


def arc_text(s, font, cap, radius, center_deg=90.0, tracking=0.6):
    """Text along the top of a circle (baseline radius `radius`), left to right."""
    from geom import _cap_height, _glyph_geom
    sc = cap / _cap_height(font)
    advs = [(_glyph_geom(font, ch)[1] * sc + tracking) for ch in s]
    total = sum(advs) - tracking
    a = center_deg + math.degrees(total / radius) / 2
    out = []
    for ch, adv in zip(s, advs):
        mid = a - math.degrees(adv / 2 / radius)
        if ch != " ":
            g = G.text(ch, font, cap, 0, 0, "center")
            g = affinity.rotate(g, mid - 90, origin=(0, 0))
            out.append(affinity.translate(g, radius * math.cos(math.radians(mid)),
                                          radius * math.sin(math.radians(mid))))
        a -= math.degrees(adv / radius)
    return unary_union(out)


def _layout(n):
    """Pick ring width, disc radius and pin length so n rings fit OD_MAX."""
    for w, r_disc in ((14.0, 26.0), (13.0, 25.0), (12.0, 22.0), (11.0, 20.0)):
        for L in PIN_LENGTHS:
            d = L - w - GAP                     # blind-channel depth in the child
            if not (5.0 <= d <= w - 3.0):
                continue
            ro_out = r_disc + n * (w + GAP)
            if 2 * ro_out <= OD_MAX:
                return w, r_disc, L, d
    raise ValueError(f"{n} rings do not fit a {OD_MAX:.0f} mm outer ring on a 305 x 508 mm sheet; "
                     "use at most 7 years (or engrave two years per ring)")


def _channel(angle_deg, r0, r1, width):
    """Radial slot from radius r0 to r1 at angle (local ring coords)."""
    c, s = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    return affinity.rotate(box(r0, -width / 2, r1, width / 2), angle_deg, origin=(0, 0)) \
        if True else (c, s)


# ------------------------------------------------------------------ product
def build(years=YEARS, disc_lines=None, pose_angles=POSE_ANGLES):
    years = [str(y) for y in years]
    n = len(years)
    if n < 1:
        raise ValueError("need at least one year")
    disc_lines = disc_lines or ["J & M —", f"{n} YEARS"]
    W, R_DISC, PIN_L, D_BLIND = _layout(n)

    # radii, outermost ring = level 0
    rings = []
    ro = R_DISC + n * (W + GAP)
    for k in range(n):
        rings.append((ro, ro - W))
        ro -= W + GAP
    R0 = rings[0][0]

    # ---- stand geometry (world: X right, Y back, Z up; front = -Y)
    RAIL_Z0, RAIL_H = 6.0, 34.0
    RAIL_Y = 40.0
    sweep = math.hypot(R0, STACK / 2)
    HC = RAIL_Z0 + RAIL_H + math.sqrt(max(sweep ** 2 - (RAIL_Y + T6 / 2) ** 2, 0)) + 10.0
    HC = max(HC, RAIL_Z0 + RAIL_H + 10.0)
    X_IN = R0 + UP_GAP                  # inner face of each upright
    X_OUT = X_IN + T6
    TENON_OUT = 4.0
    TEN_Z0, TEN_H = RAIL_Z0 + 8.0, 18.0
    UP_D = 130.0                        # upright depth at the foot
    UP_TOP_R = 20.0
    centre = (0.0, 0.0, HC)

    # ---- body rotations (body k = ring k, body n = disc)
    B = _rot("x", 90.0)                 # ring local XY -> world XZ, local +Z -> world -Y (front)
    axes = ["x" if k % 2 == 0 else "y" for k in range(n + 1)]
    Rs, R = [], B
    for k in range(n + 1):
        R = _matmul(R, _rot(axes[k], pose_angles[k % len(pose_angles)]))
        Rs.append(R)
    axis_angle = {"x": 0.0, "y": 90.0}   # in-plane angle of each local axis

    def place(Rk, z_local, extra=None):
        Rf = Rk if extra is None else _matmul(Rk, extra)
        off = _matvec(Rk, [0, 0, z_local])
        return _pose(Rf, [centre[i] + off[i] for i in range(3)])

    z_layers = {"front": T3 / 2, "core": -T3 / 2, "back": -1.5 * T3}

    parts, comps = [], []
    pin_poses, spacer_poses = [], []

    def add_pin(Rparent_or_world, axis, sign, r_start, length, spacer_r0):
        """Pin along local `axis` of frame R, from radius r_start inward."""
        u = _matvec(Rparent_or_world, [1, 0, 0] if axis == "x" else [0, 1, 0])
        u = [sign * c for c in u]
        start = [centre[i] + u[i] * r_start for i in range(3)]
        pin_poses.append(_pose(_z_to([-c for c in u]), start))
        s0 = [centre[i] + u[i] * spacer_r0 for i in range(3)]
        spacer_poses.append(_pose(_z_to(u), s0))

    for k in range(n + 1):
        is_disc = k == n
        mat = WOODS[k % 2]
        wood = "walnut" if mat.startswith("walnut") else "maple"
        Rk = Rs[k]
        a_par = axis_angle[axes[k]]
        if is_disc:
            ro, ri = R_DISC, None
            outer = G.circle(0, 0, ro, 96)
            tag = "centre_disc"
        else:
            ro, ri = rings[k]
            outer = G.circle(0, 0, ro, 180).difference(G.circle(0, 0, ri, 180))
            tag = f"ring{k + 1}_{years[k]}"
        # front face: engraving
        if is_disc:
            cap = 5.6
            eng = unary_union([
                G.text(disc_lines[0], "serif_bold", cap, 0, 2.6, "center", 0.3, max_w=2 * ro - 14),
                G.text(disc_lines[1], "serif_bold", cap, 0, -2.6 - cap, "center", 0.3,
                       max_w=2 * ro - 12),
                G.circle(0, 0, ro - 2.6, 96).difference(G.circle(0, 0, ro - 3.2, 96)),
            ])
        else:
            cap = W * 0.5
            eng = arc_text(years[k], "serif_bold", cap, (ro + ri) / 2 - cap / 2, 90.0, 0.6)
        eng = eng.intersection(outer.buffer(-0.8))
        parts.append(Part(f"{tag}_front", mat, outer, engrave=eng,
                          poses=[place(Rk, z_layers["front"])],
                          note=f"{wood.title()} front face, engraved side out. Glue onto the core"))
        parts.append(Part(f"{tag}_back", mat, outer, poses=[place(Rk, z_layers["back"])],
                          note="Back face. Glue onto the core (grain the same way as the front)"))
        # core: blind channels for this body's own pivot (free fit)
        cuts = [_channel(a_par + s, ro - D_BLIND, ro + 1, CH_FREE) for s in (0, 180)]
        if not is_disc:
            a_child = axis_angle[axes[k + 1]]
            cuts += [_channel(a_child + s, ri - 1, ro + 1, CH_PRESS) for s in (0, 180)]
        core = outer.difference(unary_union(cuts))
        if is_disc:
            parts.append(Part(f"{tag}_core", mat, core, poses=[place(Rk, z_layers["core"])],
                              note="Core: the two slots are the pin bearings - keep them clear of glue"))
        else:
            halves = sorted(G.polys(core), key=lambda p: -p.area)
            half = halves[0]
            parts.append(Part(f"{tag}_core_half", mat, half,
                              poses=[place(Rk, z_layers["core"]),
                                     place(Rk, z_layers["core"], _rot("z", 180.0))],
                              note="2 identical halves. The gaps between them are the pin channels for the "
                                   "next ring in; the notch in the middle of each half is this ring's bearing"))
        # pins of this body's pivot (fixed in the parent / stand, free in this body)
        if k == 0:
            # through the uprights, brass spacer as an outside cap
            for sgn in (1, -1):
                add_pin(B, "x", sgn, X_OUT + SPACER_L, PIN_L, X_OUT)
            for sgn in (1, -1):         # spacers in the gap between upright and ring
                u = [sgn, 0, 0]
                spacer_poses.append(_pose(_z_to(u), [centre[0] + sgn * (ro + 0.325), 0, HC]))
        else:
            r_par_o = rings[k - 1][0]
            for sgn in (1, -1):
                add_pin(Rs[k - 1], axes[k], sgn, r_par_o, PIN_L, ro + 0.325)

    # ---- stand
    up = unary_union([box(-UP_D / 2, 0, UP_D / 2, 1), G.circle(0, HC, UP_TOP_R, 64)]).convex_hull
    up = up.buffer(-3, quad_segs=8).buffer(3, quad_segs=8)
    # arch cut-out between the feet (lighter look, as in the concept stand)
    up = up.difference(G.ellipse(0, 0, UP_D / 2 - 26, 22, 64))
    slots = [G.rect(T6 + SLOT_CLEARANCE, TEN_H + SLOT_CLEARANCE,
                    s * RAIL_Y - (T6 + SLOT_CLEARANCE) / 2, TEN_Z0 - SLOT_CLEARANCE / 2)
             for s in (-1, 1)]
    up = up.difference(unary_union(slots)).difference(G.circle(0, HC, HOLE_PRESS / 2, 24))
    R_up = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]   # local X -> world Y, local Y -> world Z, local Z -> world X
    parts.append(Part("stand_upright", "walnut_6", up,
                      poses=[_pose(R_up, (X_IN, 0, 0)), _pose(R_up, (-X_OUT, 0, 0))],
                      note="2 identical. The small hole near the top is the pivot (press fit for the pin)"))
    L_body = X_IN
    rail = unary_union([G.rect(2 * L_body, RAIL_H, -L_body, RAIL_Z0)] +
                       [G.rect(T6 + TENON_OUT, TEN_H, s * L_body - (T6 + TENON_OUT if s < 0 else 0),
                               TEN_Z0) for s in (-1, 1)])
    rail = rail.buffer(-0.8, quad_segs=4).buffer(0.8, quad_segs=4)
    parts.append(Part("stand_rail", "walnut_6", rail,
                      poses=[Pose((0, -RAIL_Y + T6 / 2, 0), (90, 0, 0)),
                             Pose((0, RAIL_Y + T6 / 2, 0), (90, 0, 0))],
                      note="2 identical (front and back). Through tenons, a drop of wood glue in each slot"))

    comps.append(Component("brass_pin_3_32in", "cyl", (PIN_D / 2, PIN_L), "brass", pin_poses))
    comps.append(Component("brass_spacer_1_4in", "cyl", (SPACER_OD / 2, SPACER_L), "brass", spacer_poses))

    # ---- texts
    n_pins = 2 * (n + 1)
    n_spacers = n_pins + 2
    width = 2 * (X_OUT + SPACER_L)
    height = HC + R0
    pin_in = "1-1/8" if PIN_L > 26 else "1"
    yrs = ", ".join(years)
    summary = (f"Anniversary spinning rings, about {width / 25.4:.1f} in wide x {height / 25.4:.1f} in tall x "
               f"{UP_D / 25.4:.1f} in deep ({width:.0f} x {height:.0f} x {UP_D:.0f} mm). {n} nested flat "
               f"rings ({2 * R0:.0f} mm outer ring), alternating walnut and maple, each engraved with a year "
               f"({yrs}), spin inside one another on brass pins with the axes alternating by 90 degrees like "
               f"a gimbal. Engraved centre disc \"{' '.join(disc_lines)}\". Slot-together walnut stand.")
    hardware = [
        f"{n_pins} x brass rod 3/32 in (2.38 mm) dia, {pin_in} in ({PIN_L:.1f} mm) long, ends deburred - pivot "
        "pins (metal supplier cut-to-length, e.g. OnlineMetals / McMaster 360 brass rod)",
        f"{n_spacers} x round unthreaded spacer, brass, 1/4 in OD x 1/4 in long, for #4 screw (0.115 in ID) - "
        f"{n_pins - 2 + 2} in the gaps between rings/stand, 2 as caps outside the uprights (McMaster 92320-type)",
        "1 x thin CA glue (super glue), 3 g tube - locks each pin in its parent ring / upright",
        "Wood glue (e.g. Titebond, 1 oz) - laminating the ring layers and the stand tenons",
    ]
    ring_list = ", ".join(f"ring {k + 1} = {years[k]} ({'walnut' if k % 2 == 0 else 'maple'})" for k in range(n))
    assembly = [
        f"Pop all parts out of the sheets. Sort them by ring: {ring_list}, then the centre disc "
        f"({'walnut' if n % 2 == 0 else 'maple'}). Each ring has a front (engraved), a back and two core halves.",
        "Glue each ring: spread a thin film of wood glue on the back face, lay the two core halves on it so their "
        "outer and inner edges line up with the face (the two gaps between the halves and the two notches must "
        "stay clear of glue), then glue the front face on top, year at the top. Use a spare pin pushed into "
        "each channel while clamping so glue cannot close it. Glue the centre disc the same way. Clamp or weigh "
        "down flat for 1 hour.",
        "Check every channel with a pin: it must slide in freely at the notches (bearings) and snugly at the "
        "gaps between the core halves (through-channels). Wipe a pencil lead or a little wax into the "
        "bearing notches.",
        "Start in the middle. Hold the centre disc inside the innermost ring with its notches lined up with the "
        "ring's through-channels. Push a pin into the through-channel from the ring's outer edge, slide a brass "
        "spacer onto it in the gap (tweezers help), and push on until the pin enters the disc's notch and its "
        "outer end is flush with the ring's edge. Repeat on the opposite side. The disc should spin freely.",
        "Put a drop of thin CA glue on each pin end at the ring's outer edge (only there) so the pin stays in "
        "the ring. Do not let glue reach the spacer or the inner ring.",
        "Work outwards: place the finished assembly inside the next ring (its bearing notches at the next "
        "ring's through-channels - turned 90 degrees to the pins you just fitted) and pin it the same way. "
        "Tip the inner assembly sideways to get your fingers in. Repeat until the outer ring is done.",
        "Stand: push the two rails' tenons through the slots of one upright, then fit the other upright. Add a "
        "drop of wood glue in each slot and stand it on a flat table to dry square.",
        "Hang the rings: hold the outer ring between the uprights, notches at the pivot holes. From the outside "
        "of each upright, slide a pin through a brass spacer (the decorative cap), through the upright, through "
        "a second spacer in the gap and into the ring's notch. Push home until the cap touches the upright and "
        "lock with a drop of CA at the cap.",
        "Give each ring a flick: every ring turns fully on its own pins, each axis at 90 degrees to the next.",
    ]
    process = (
        f"Retail price $149 is an estimate (a guess from the material - four 3.2 mm hardwood sheets of walnut "
        f"and maple plus one 6.4 mm walnut sheet - about {sum(p.qty for p in parts)} laser pieces, "
        f"{n_pins + n_spacers} brass parts and comparable laser-cut kinetic gifts); confirm against a Pololu "
        "quote.\n\nSheet use (305 x 508 mm, Pololu): every ring and the disc are cut nested inside each other "
        "(each ring's bore leaves room for the ring two levels in), so one 'nest' per layer. Walnut 3.2 mm: 2 "
        "sheets; maple 3.2 mm: 2 sheets (with 5 years); walnut 6.4 mm: 1 sheet (2 uprights + 2 rails). "
        f"Largest part: the outer ring layers, {2 * R0:.0f} mm diameter; the rails are {2 * L_body + 2 * (T6 + TENON_OUT):.0f} mm "
        "long. All parts fit 305 x 508 mm.\n\n"
        "Personalization: the YEARS list (one ring per year, 1-7 rings; the generator picks ring width, "
        "disc size and pin length so the outer ring stays within 300 mm) and the two disc lines. Change them "
        "in kit_anniversary_rings.py and re-run run_kits.py.\n\n"
        "Needs one test cut: the pin channels are 3.2 mm tall (the core layer thickness) and laser-cut "
        f"{CH_FREE} mm wide (bearing, free) / {CH_PRESS} mm wide (through, press + CA) for a 3/32 in "
        "(2.38 mm) pin. The real ply thickness and the vendor's kerf decide whether the bearings turn freely "
        "and the press end grips; adjust CH_FREE / CH_PRESS / HOLE_PRESS after the test. Years are engraved on "
        "the front face only (the back stays plain); engraving the back too is a cheap upsell but needs a "
        "separately mirrored back-layer file."
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all sheets, leave parts tabbed in the sheets, pack boards + printed assembly sheet/QR | "
        "Fabricator (e.g. Pololu) | No finishing: hardwood ply comes off the laser finished. Personalization "
        "is only the ring front faces + disc front (one SVG set per order) |\n"
        f"| {n_pins} brass pins cut to {pin_in} in, {n_spacers} brass spacers, CA + wood glue | Hardware supplier "
        "(e.g. OnlineMetals cut-to-length rod, McMaster spacers) | Pre-counted bag drop-shipped to the "
        "fabricator (or straight to the customer) |\n"
        "| Laminating the rings, pinning the gimbal, building the stand (about 1.5 h + glue drying) | Customer | "
        "Video via QR |\n"
        "| Optional finish (Danish oil or paste wax) | Customer (optional) | Recipe on the assembly sheet: wipe "
        "one coat of Danish oil, wait 15 min, wipe off, dry 8 h. Keep oil out of the channels |\n"
        "| Order intake: enter years + disc text, re-run the generator, send the SVGs | Andrew | Remove it with a "
        "web form that runs run_kits.py and emails the files to the fabricator |\n"
        "| Combining the hardware bag with the boards | Andrew (only if the fabricator will not stock bags) | "
        "Ask Pololu to stock pre-counted bags, or ship hardware separately from the supplier |\n"
    )
    return Product(
        "anniversary-rings", "Anniversary Spinning Rings", 149, "kit", summary,
        parts, components=comps, hardware=hardware, assembly=assembly,
        sample_text=f"Rings: {yrs}. Centre disc: \"{disc_lines[0]}\" / \"{disc_lines[1]}\"",
        personalization="One engraved year per ring (1-7 rings) and two short lines on the centre disc "
                        "(initials and the anniversary)",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


@product
def anniversary_rings():
    return build(YEARS, DISC_LINES)
