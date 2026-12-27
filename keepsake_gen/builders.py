"""Reusable assemblies: layered plaques, finger-jointed boxes, stacked shadow
boxes, slotted bases. All return lists of Part / Component."""
from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union

from geom import finger_panel, rect, rrect
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose


def T(mat):
    return MATERIALS[mat]["t"]


def upright(x_left, y_back, z_bottom):
    """Pose for a flat part stood up facing the camera (-Y).
    Local X -> world X, local Y -> world Z, thickness goes toward -Y from y_back."""
    return Pose((x_left, y_back, z_bottom), (90, 0, 0))


def flat(x, y, z):
    return Pose((x, y, z), (0, 0, 0))


def easel(width, height, lean_back_y=0.0):
    """Small black plate-stand behind a table plaque (render only)."""
    w = min(width * 0.45, 110)
    return [Component("easel_ledge_L", "box", (14, 22, 10), "black_metal",
                      [Pose((-w / 2 - 7, -26, 0))]),
            Component("easel_ledge_R", "box", (14, 22, 10), "black_metal",
                      [Pose((w / 2 - 7, -26, 0))])]


def stacked_plaque(layers, overall_w, z0=0.0):
    """layers: list of (Part, x_offset_from_center, z_offset) from BACK to FRONT.
    Each part's shape has its lower-left at (0, 0). Sets upright poses."""
    y = 0.0
    for part, (w, dx, dz) in layers:
        part.poses = [upright(-w / 2 + dx, y, z0 + dz)]
        y -= part.t
    return [p for p, _ in layers]


# ------------------------------------------------------------------ boxes
def finger_box(L, W, H, mat, name="box", finger=None, lid=True,
               engrave_front=None, engrave_lid=None, dividers_x=(), dividers_y=(),
               lid_mat=None, lid_clear=0.6):
    """Open-top finger-jointed box, outer size L (x) x W (y) x H (z), plus a
    lift-off lid (top plate + locating lip). Box centred on the origin.
    engrave_* geometries are in the panel's own coordinates."""
    t = T(mat)
    ox, oy = -L / 2, -W / 2
    rank = {"bottom": 0, "front": 1, "back": 2, "left": 3, "right": 4}

    def own(a, b):
        return rank[a] < rank[b]

    def corner_owner(me, n1, n2):
        names = [n for n in (me, n1, n2) if n]
        return min(names, key=lambda n: rank[n]) == me

    spec = {
        "bottom": (L, W, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "front":  (L, H, {"v0": "bottom", "v1": None, "u0": "left", "u1": "right"}),
        "back":   (L, H, {"v0": "bottom", "v1": None, "u0": "left", "u1": "right"}),
        "left":   (W, H, {"v0": "bottom", "v1": None, "u0": "front", "u1": "back"}),
        "right":  (W, H, {"v0": "bottom", "v1": None, "u0": "front", "u1": "back"}),
    }
    poses = {
        "bottom": Pose((ox, oy, 0), (0, 0, 0)),
        "front":  Pose((ox, oy + t, 0), (90, 0, 0)),
        "back":   Pose((ox, oy + W, 0), (90, 0, 0)),
        "left":   Pose((ox, oy, 0), (90, 0, 90)),
        "right":  Pose((ox + L - t, oy, 0), (90, 0, 90)),
    }
    parts = []
    for pname, (A, B, nb) in spec.items():
        edges = {e: (own(pname, n) if n else None) for e, n in nb.items()}
        corners = {}
        for cu in ("u0", "u1"):
            for cv in ("v0", "v1"):
                corners[(cu, cv)] = corner_owner(pname, nb[cu], nb[cv])
        shape = finger_panel(A, B, t, edges, corners, finger)
        eng = engrave_front if pname == "front" else None
        parts.append(Part(f"{name}_{pname}", mat, shape, engrave=eng, poses=[poses[pname]]))

    for i, dx in enumerate(dividers_x):   # divider parallel to the YZ plane at x = dx
        d = rect(W - 2 * t - 0.4, H - t - 6)
        parts.append(Part(f"{name}_divider_x{i + 1}", mat, d,
                          poses=[Pose((ox + dx - t / 2, oy + t + 0.2, t), (90, 0, 90))],
                          note="Friction-fit / glued divider"))
    for i, dy in enumerate(dividers_y):   # divider parallel to XZ at y = dy
        d = rect(L - 2 * t - 0.4, H - t - 6)
        parts.append(Part(f"{name}_divider_y{i + 1}", mat, d,
                          poses=[Pose((ox + t + 0.2, oy + dy + t / 2, t), (90, 0, 0))],
                          note="Friction-fit / glued divider"))
    if lid:
        lm = lid_mat or mat
        lt = T(lm)
        top = rrect(L, W, 2.0)
        lip = rect(L - 2 * t - lid_clear, W - 2 * t - lid_clear)
        # lid plate rests on the wall tops; the lip hangs down inside the opening
        parts.append(Part(f"{name}_lid_top", lm, top, engrave=engrave_lid,
                          poses=[Pose((ox, oy, H), (0, 0, 0))]))
        parts.append(Part(f"{name}_lid_lip", mat, lip,
                          poses=[Pose((ox + t + lid_clear / 2, oy + t + lid_clear / 2, H - t), (0, 0, 0))],
                          note="Glue centred under the lid top; locates the lid in the box opening"))
    return parts


def hinge_open(parts, p0, angle):
    """Swing flat (unrotated) lid parts open about an X-parallel axis through p0
    (display only - the 3D shows the inside of the box)."""
    import math
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    for part in parts:
        for i, q in enumerate(part.poses):
            rx, ry, rz = (q.loc[0] - p0[0], q.loc[1] - p0[1], q.loc[2] - p0[2])
            part.poses[i] = Pose((p0[0] + rx, p0[1] + ry * c - rz * s, p0[2] + ry * s + rz * c),
                                 (angle, 0, 0))


# ------------------------------------------------------------------ shadow box
def shadow_box(Wo, Ho, mat="walnut_6", border=25.0, border_bottom=None, spacers=3,
               engrave_front=None, back_mat=None, name="frame"):
    """Stacked-layer shadow box, overall Wo x Ho, upright facing -Y, bottom at z=0.
    Layers back->front: back panel, `spacers` spacer rings, glazing retainer ring
    (3 mm) holding the acrylic glazing, front frame (engraved)."""
    bb = border_bottom or border
    t = T(mat)
    back_mat = back_mat or mat
    op_w, op_h = Wo - 2 * border, Ho - border - bb       # visible opening
    outer = rrect(Wo, Ho, 3.0)
    opening = rect(op_w, op_h, border, bb)
    glaze_w, glaze_h = op_w + 12, op_h + 12
    glaze_open = rect(glaze_w + 0.6, glaze_h + 0.6, border - 6.3, bb - 6.3)
    spacer_open = rect(op_w + 4, op_h + 4, border - 2, bb - 2)

    parts = []
    y = 0.0
    back = Part(f"{name}_back", back_mat, outer,
                engrave=None, note="Glue or screw on last; hang from sawtooth hanger")
    hang = unary_union([rect(30, 4, Wo / 2 - 15, Ho - 22)])   # sawtooth-hanger relief slot
    back.shape = outer.difference(hang)
    back.poses = [upright(-Wo / 2, y, 0)]
    parts.append(back)
    y -= T(back_mat)
    for i in range(spacers):
        p = Part(f"{name}_spacer", mat, outer.difference(spacer_open))
        p.poses = [upright(-Wo / 2, y, 0)]
        y -= t
        if i == 0:
            parts.append(p)
        else:
            parts[-1].poses.append(p.poses[0])
    ret = Part(f"{name}_glazing_retainer", "walnut_3", outer.difference(glaze_open))
    ret.poses = [upright(-Wo / 2, y, 0)]
    parts.append(ret)
    glaze = Part(f"{name}_glazing", "acrylic_clear_3", rect(glaze_w, glaze_h),
                 note="Peel film before assembly")
    glaze.poses = [upright(-Wo / 2 + border - 6, y, bb - 6)]
    parts.append(glaze)
    y -= T("walnut_3")
    front = Part(f"{name}_front", mat, outer.difference(opening), engrave=engrave_front)
    front.poses = [upright(-Wo / 2, y, 0)]
    parts.append(front)
    depth = -(y - t)
    interior = (op_w, op_h, spacers * t + T("walnut_3"))
    return parts, depth, interior


# ------------------------------------------------------------------ bases
def slotted_base(L, D, layers, mat, slot_len, slot_w, slot_layers=2, name="base", slots_x=(0.0,)):
    """Laminated base: `layers` copies of an L x D rectangle; the top `slot_layers`
    have a through-slot so an upright (acrylic / coaster) stands in it.
    Base centred on origin, bottom at z=0."""
    t = T(mat)
    solid = rrect(L, D, 2.0)
    slot = unary_union([rect(slot_len, slot_w + SLOT_CLEARANCE,
                             L / 2 + sx - slot_len / 2, D / 2 - (slot_w + SLOT_CLEARANCE) / 2)
                        for sx in slots_x])
    slotted = solid.difference(slot)
    n_solid = layers - slot_layers
    parts = [Part(f"{name}_layer_solid", mat, solid,
                  poses=[flat(-L / 2, -D / 2, i * t) for i in range(n_solid)],
                  note="Laminate with wood glue, clamp flat, sand edges flush")]
    parts.append(Part(f"{name}_layer_slotted", mat, slotted,
                      poses=[flat(-L / 2, -D / 2, (n_solid + i) * t) for i in range(slot_layers)]))
    return parts, layers * t, slot_layers * t
