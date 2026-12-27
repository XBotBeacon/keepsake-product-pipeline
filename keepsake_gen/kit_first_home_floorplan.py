"""Round 17 kit (#214): first-home floor plan, "Your first home, from above."

Concept (09_Ideabook/concepts/round17/PROMPT.md #214, written, no image): the customer's floor plan, redrawn from
their room list, built as layered walls: walnut 3.2 wall strips raised on a birch 6 base panel of about 10 x 8 in.
The walls are ONE connected piece, door gaps open, window marks engraved; room names engraved small in the rooms; a
small heart engraved in the room of the customer's choice; a title strip "OUR FIRST HOME · 1418 MAPLE COURT · EST.
2026". Stands on a walnut foot.

  panel   Baltic birch 6 mm (Pololu), 254 x 203 mm (10 x 8 in), two 50 mm tabs. Front engraving: room names (+ sizes),
          window glass lines, the heart, the title strip, four drafting corner ticks that locate the wall piece.
  walls   Walnut 3.2 mm (Ponoko): the whole wall network of the plan as ONE piece (exterior 5 mm, interior 3.2 mm,
          door gaps cut, windows narrowed to a 2.4 mm glazing strip). The customer glues it on the panel.
  rail    Walnut 6.4 mm (Ponoko), the upper step of the foot, two slots.
  base    Walnut 6.4 mm (Ponoko), the lower step, two slots (the tabs pass through both), 4 felt pads.

THE CUSTOM INPUT IS THE PRODUCT:
  --plan plan.json   rooms as rectangles in FEET (x, y = south-west corner, north up), doors and windows as
                     (wall "room.S|N|E|W", offset from the west/south end, width), labels, groups (rectangles of one
                     space, no wall between them) and the heart room. Scaled to fit; walls merged with shapely into
                     one network; a plan that would fall apart into several wall pieces is refused with a message.
Fields: TITLE (or HEADLINE / ADDRESS / EST), HEART room id, DIMS on/off.

    python kit_first_home_floorplan.py --plan plan.json --address "1418 MAPLE COURT" --est 2026 --order 1043
    python kit_first_home_floorplan.py --csv orders.csv [--batch name]
        columns: order_id, plan, headline, address, est, title, heart, dims
    python kit_first_home_floorplan.py --cost

Blender (studio build, then this module re-dresses the scene: a sideboard, a plaster wall, the house keys):
    blender -b --factory-startup --python blender_build.py -- --no-render first-home-floorplan
    blender -b --factory-startup --python kit_first_home_floorplan.py -- --samples 64 first-home-floorplan
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "first-home-floorplan"


# ================================================================== Blender side (scene dressing + render)
def _blender_main():
    import bpy
    import bmesh
    from mathutils import Vector
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        sc = bpy.context.scene
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        for o in objs:
            for s in o.material_slots:
                m = s.material
                if m and m.name.startswith("engrave"):
                    b = m.node_tree.nodes.get("Principled BSDF")
                    if b is not None:
                        b.inputs["Base Color"].default_value = (0.10, 0.055, 0.03, 1)
                        b.inputs["Roughness"].default_value = 0.9
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        ob = bpy.data.objects.get("_backdrop")
        if ob is not None:
            bpy.data.objects.remove(ob)

        def mesh_obj(name, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(name, me)
            sc.collection.objects.link(o)
            o.location = Vector(loc)
            o.rotation_euler = rot
            o.data.materials.append(mat)
            return o

        def slab(name, size, loc, mat, rot=0.0):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
            return mesh_obj(name, bm, mat, loc, (0, 0, math.radians(rot)))
        z0 = lo.z
        top = BB.wood("fh_sideboard", (0.42, 0.30, 0.19), (0.30, 0.20, 0.12), scale=1.0, rough=0.5, coat=0.05)
        slab("_sideboard", (1.6, 0.9, 0.03), (0.05, -0.15, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("fh_wall", (0.72, 0.68, 0.60), rough=0.95)                   # warm cream plaster
        slab("_wall", (2.4, 0.02, 1.4), (0.05, hi.y + 0.18, z0 + 0.6), wall)
        # the keys to the new house, on a ring, lying front-right
        brass = bpy.data.materials.new("fh_brass")
        brass.use_nodes = True
        pb = brass.node_tree.nodes.get("Principled BSDF")
        pb.inputs["Base Color"].default_value = (0.80, 0.60, 0.30, 1)
        pb.inputs["Metallic"].default_value = 1.0
        pb.inputs["Roughness"].default_value = 0.32
        steel = bpy.data.materials.new("fh_steel")
        steel.use_nodes = True
        ps = steel.node_tree.nodes.get("Principled BSDF")
        ps.inputs["Base Color"].default_value = (0.75, 0.75, 0.76, 1)
        ps.inputs["Metallic"].default_value = 1.0
        ps.inputs["Roughness"].default_value = 0.25
        kx, ky = hi.x + 0.028, lo.y + 0.004
        bpy.ops.mesh.primitive_torus_add(major_radius=0.013, minor_radius=0.0011, major_segments=48,
                                         minor_segments=10, location=(kx, ky, z0 + 0.0011))
        bpy.context.active_object.name = "_keyring"
        bpy.context.active_object.data.materials.append(steel)

        def key(name, ang, mat, length):
            bm = bmesh.new()
            # bow: a flat rounded head with a hole, blade with a few cuts
            bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.0115, radius2=0.0115, depth=0.0022)
            blade = bmesh.new()
            bmesh.ops.create_cube(blade, size=1.0)
            bmesh.ops.scale(blade, vec=Vector((length, 0.0075, 0.0020)), verts=blade.verts)
            bmesh.ops.translate(blade, vec=Vector((0.0115 + length / 2 - 0.002, 0, 0)), verts=blade.verts)
            me_b = bpy.data.meshes.new(name + "_b")
            blade.to_mesh(me_b)
            blade.free()
            bm.from_mesh(me_b)
            for i in range(4):
                t = bmesh.new()
                bmesh.ops.create_cube(t, size=1.0)
                bmesh.ops.scale(t, vec=Vector((0.0030, 0.0030, 0.0020)), verts=t.verts)
                bmesh.ops.translate(t, vec=Vector((0.0115 + 0.006 + i * 0.0055, 0.0045 + (i % 2) * 0.0009, 0)),
                                    verts=t.verts)
                me_t = bpy.data.meshes.new(name + f"_t{i}")
                t.to_mesh(me_t)
                t.free()
                bm.from_mesh(me_t)
            ang_r = math.radians(ang)
            off = Vector((math.cos(ang_r), math.sin(ang_r), 0)) * 0.020
            return mesh_obj(name, bm, mat, (kx + off.x, ky + off.y, z0 + 0.0011), (0, 0, ang_r))
        key("_key_front", -18, brass, 0.034)
        key("_key_back", 38, steel, 0.030)
        # soft window light from the left
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 34.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.88)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 1.0, lo.y - 0.6, z0 + 0.9)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.08)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        right = kx + 0.05
        tgt = Vector(((lo.x + right) / 2 - 0.01, (lo.y + hi.y) / 2 - 0.03, z0 + (hi.z - z0) * 0.42))
        az, el = math.radians(-14), math.radians(16)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (right - lo.x) * 1.12
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.5
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry once, then the CPU
            print("GPU render failed, retry:", e, flush=True)
            try:
                bpy.ops.render.render(write_still=True)
            except RuntimeError:
                sc.cycles.device = "CPU"
                bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROD_DIR = os.path.join(ROOT, "06_Production_Files", SLUG)

# ------------------------------------------------------------------ personalisation (defaults = the concept)
HEADLINE, ADDRESS, EST = "OUR FIRST HOME", "1418 MAPLE COURT", "2026"

# The sample: a believable 2-bed / 1-bath bungalow, 34 x 26 ft = 884 sq ft, north up, front door on the south.
SAMPLE_PLAN = {
    "name": "Sample: 2-bed / 1-bath bungalow, 34 x 26 ft (884 sq ft)",
    "units": "ft",
    "_help": ("Rooms are rectangles in feet: x, y = the room's south-west (bottom-left) corner, w = east-west, "
              "h = north-south, north at the top of the plan. Rooms with the same 'group' are one space (no wall "
              "between them). Doors and windows sit on a room wall: 'wall' = '<room id>.<S|N|E|W>', 'offset' = feet "
              "from the wall's west (S/N walls) or south (E/W walls) end to the opening, 'width' = opening in feet. "
              "Windows go on outside walls. 'label' is engraved in the room ('' = no label); 'dims': false hides "
              "that room's size line. 'heart' = the room id that gets the little engraved heart."),
    "rooms": [
        {"id": "living", "label": "LIVING", "x": 0, "y": 0, "w": 16, "h": 14},
        {"id": "kitchen", "label": "KITCHEN", "x": 0, "y": 14, "w": 16, "h": 12},
        {"id": "coat", "label": "", "x": 16, "y": 0, "w": 4, "h": 4},
        {"id": "hall", "label": "", "x": 16, "y": 4, "w": 4, "h": 14},
        {"id": "hall2", "group": "hall", "label": "", "x": 20, "y": 13, "w": 4, "h": 5},
        {"id": "bedroom", "label": "BEDROOM", "x": 20, "y": 0, "w": 14, "h": 13},
        {"id": "nursery", "label": "NURSERY", "x": 24, "y": 13, "w": 10, "h": 13},
        {"id": "bath", "label": "BATH", "x": 16, "y": 18, "w": 8, "h": 8},
    ],
    "doors": [
        {"wall": "living.S", "offset": 11.5, "width": 3.0, "note": "front door"},
        {"wall": "kitchen.N", "offset": 1.5, "width": 3.0, "note": "back door"},
        {"wall": "living.N", "offset": 5.0, "width": 7.0, "note": "cased opening to the kitchen"},
        {"wall": "living.E", "offset": 7.0, "width": 3.0, "note": "to the hall"},
        {"wall": "coat.N", "offset": 0.75, "width": 2.5, "note": "coat closet, from the hall"},
        {"wall": "hall.E", "offset": 3.5, "width": 2.75, "note": "bedroom"},
        {"wall": "hall.N", "offset": 0.75, "width": 2.5, "note": "bath"},
        {"wall": "hall2.E", "offset": 1.0, "width": 2.75, "note": "nursery"},
    ],
    "windows": [
        {"wall": "living.S", "offset": 3.0, "width": 6.0},
        {"wall": "living.W", "offset": 4.0, "width": 5.0},
        {"wall": "kitchen.W", "offset": 4.0, "width": 4.0},
        {"wall": "kitchen.N", "offset": 8.0, "width": 4.0},
        {"wall": "bedroom.S", "offset": 4.5, "width": 5.0},
        {"wall": "bedroom.E", "offset": 4.0, "width": 4.0},
        {"wall": "nursery.E", "offset": 4.5, "width": 4.0},
        {"wall": "nursery.N", "offset": 3.5, "width": 3.5},
        {"wall": "bath.N", "offset": 3.0, "width": 2.0},
    ],
    "heart": "nursery",
    "dims": True,
}

# ------------------------------------------------------------------ dimensions (mm)
C = SLOT_CLEARANCE
PW, PH, PR = 254.0, 203.2, 4.0         # birch panel 10 x 8 in
TP = model.MATERIALS["birch_6"]["t"]    # 6.0
TF = model.MATERIALS["walnut_6"]["t"]   # 6.4
TW = model.MATERIALS["walnut_3"]["t"]   # 3.2 (wall height off the panel)
TAB_W, TAB_X = 50.0, 82.0
TAB_D = TF - 0.4                        # through the rail, resting 0.4 mm above the base
RAIL = (236.0, 26.0, 5.0)
BASE = (250.0, 60.0, 8.0)
RAIL_Y = 7.0                            # rail centre behind the base centre (more step in front)
T_EXT, T_INT = 5.0, 3.2                 # wall thickness (mm, fixed by the material, not by the scale)
GLAZE = 2.4                             # walnut glazing strip left across a window (>= 2 mm web)
WIN_ENG = T_EXT + 1.2                   # engraved window band under/either side of the strip
PLAN_BOX = (206.0, 150.0)               # the plan (walls included) must fit this box
PLAN_CY = 116.0                         # its centre height on the panel
TITLE_CAP, TITLE_Y = 5.6, 15.0
LABEL_CAP, LABEL_MIN = 3.6, 2.6
DIM_CAP = 2.4
STEM = 0.62                             # small engraved caps thickened to this stem
HEART_W = 7.0
TICK = (6.0, 1.2, 2.5)                  # corner tick arm, stroke, gap from the wall corner


def title_line(headline=HEADLINE, address=ADDRESS, est=EST, title=None):
    if title:
        return title.upper().strip()
    bits = [headline.upper().strip(), address.upper().strip()]
    if est:
        bits.append(f"EST. {str(est).strip()}")
    return " · ".join(b for b in bits if b)


# ------------------------------------------------------------------ the plan
class PlanError(ValueError):
    pass


def load_plan(path_or_dict):
    if isinstance(path_or_dict, dict):
        return copy.deepcopy(path_or_dict)
    with open(path_or_dict, encoding="utf-8") as f:
        return json.load(f)


def _side(r, side):
    """(start, end) of a room rectangle's side, in feet; start = west end (S/N) or south end (E/W)."""
    x, y, w, h = r["x"], r["y"], r["w"], r["h"]
    return {"S": ((x, y), (x + w, y)), "N": ((x, y + h), (x + w, y + h)),
            "W": ((x, y), (x, y + h)), "E": ((x + w, y), (x + w, y + h))}[side]


def _opening(rooms, spec, kind):
    try:
        rid, side = spec["wall"].rsplit(".", 1)
        r = rooms[rid]
        side = side.upper()
        (x0, y0), (x1, y1) = _side(r, side)
    except (KeyError, ValueError):
        raise PlanError(f"{kind} {spec}: 'wall' must be '<room id>.S|N|E|W' with a known room id")
    L = math.hypot(x1 - x0, y1 - y0)
    o, w = float(spec["offset"]), float(spec["width"])
    if o < 0 or o + w > L + 1e-6 or w <= 0:
        raise PlanError(f"{kind} on {spec['wall']}: offset {o} + width {w} ft runs off a {L:g} ft wall")
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    return (x0 + ux * o, y0 + uy * o), (x0 + ux * (o + w), y0 + uy * (o + w)), side


def plan_geometry(plan):
    """Walls (one polygon), window engraving, labels/heart anchors, scale. All in panel mm."""
    rooms = {}
    for r in plan["rooms"]:
        for k in ("id", "x", "y", "w", "h"):
            if k not in r:
                raise PlanError(f"room {r}: missing '{k}'")
        if r["w"] <= 0 or r["h"] <= 0:
            raise PlanError(f"room {r['id']}: w and h must be positive")
        if r["id"] in rooms:
            raise PlanError(f"room id '{r['id']}' used twice")
        rooms[r["id"]] = r
    rects = {rid: box(r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]) for rid, r in rooms.items()}
    # overlaps (beyond a hair) are a typo in the room list
    ids = list(rects)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if rects[a].intersection(rects[b]).area > 0.05:
                raise PlanError(f"rooms '{a}' and '{b}' overlap")
    foot_ft = unary_union(list(rects.values()))
    if foot_ft.geom_type != "Polygon":
        raise PlanError("the rooms do not touch: the plan must be one connected footprint per floor")
    fx0, fy0, fx1, fy1 = foot_ft.bounds
    # scale: walls included, the plan fits PLAN_BOX
    k = min((PLAN_BOX[0] - T_EXT) / (fx1 - fx0), (PLAN_BOX[1] - T_EXT) / (fy1 - fy0))
    ox, oy = -(fx0 + fx1) / 2 * k, PLAN_CY - (fy0 + fy1) / 2 * k

    def P(g):
        return affinity.affine_transform(g, [k, 0, 0, k, ox, oy])

    def pt(p):
        return (p[0] * k + ox, p[1] * k + oy)

    groups = {}
    for rid, r in rooms.items():
        groups.setdefault(r.get("group", rid), []).append(rid)
    spaces = {g: unary_union([rects[i] for i in m]) for g, m in groups.items()}
    foot = P(foot_ft)
    lines = unary_union([P(s).boundary for s in spaces.values()])
    walls = unary_union([lines.buffer(T_INT / 2, cap_style="square", join_style="mitre"),
                         foot.exterior.buffer(T_EXT / 2, cap_style="square", join_style="mitre")])
    D = T_EXT / 2 + 0.4                 # cutter depth either side of the wall's centre line

    def strip(a, b, half):
        (ax, ay), (bx, by) = pt(a), pt(b)
        if abs(ay - by) < 1e-9:
            return box(min(ax, bx), ay - half, max(ax, bx), ay + half)
        return box(ax - half, min(ay, by), ax + half, max(ay, by))

    report = {"doors": 0, "windows": 0, "notes": []}
    for d in plan.get("doors", []):
        a, b, _ = _opening(rooms, d, "door")
        if d["width"] < 2.0:
            raise PlanError(f"door on {d['wall']}: {d['width']} ft is narrower than 2 ft")
        walls = walls.difference(strip(a, b, D))
        seg = LineString([pt(a), pt(b)])
        if seg.buffer(0.2).within(foot.exterior.buffer(0.5)) and d.get("threshold", True):
            # an outside door keeps a thin walnut threshold (sill) line, like a drawn plan: it also keeps the
            # wall ring in one piece when front door, back door and an inside opening line up
            walls = walls.union(strip(a, b, GLAZE / 2))
        report["doors"] += 1
    win_eng = []
    for w in plan.get("windows", []):
        a, b, side = _opening(rooms, w, "window")
        seg = LineString([pt(a), pt(b)])
        if not seg.buffer(0.2).within(foot.exterior.buffer(0.5)):
            raise PlanError(f"window on {w['wall']}: windows go on an OUTSIDE wall")
        walls = walls.difference(strip(a, b, D)).union(strip(a, b, GLAZE / 2))
        win_eng.append(strip(a, b, WIN_ENG / 2))
        report["windows"] += 1
    walls = G.drop_small_holes(walls.buffer(0), 4.0)
    pieces = G.polys(walls)
    if len(pieces) != 1:
        bad = sorted(pieces, key=lambda p: p.area)[:-1]
        where = "; ".join(f"near ({(p.centroid.x - ox) / k:.1f}, {(p.centroid.y - oy) / k:.1f}) ft" for p in bad)
        raise PlanError(f"the walls fall apart into {len(pieces)} pieces ({where}): move or narrow an opening so "
                        "every wall stub stays joined to the network")
    # labels, sizes, heart
    eng = []
    heart_room = plan.get("heart")
    if heart_room and heart_room not in rooms:
        raise PlanError(f"heart room '{heart_room}' is not a room id")
    show_dims = plan.get("dims", True)
    for g, members in groups.items():
        anchor = max(members, key=lambda i: rects[i].area)
        r = rooms[anchor]
        label = next((rooms[i].get("label") for i in members if rooms[i].get("label")), "")
        heart_here = heart_room in members
        if not label and not heart_here:
            continue
        inner = P(rects[anchor]).buffer(-(T_EXT / 2 + 1.6), join_style="mitre")
        if inner.is_empty:
            report["notes"].append(f"{g}: too small for a label")
            continue
        ix0, iy0, ix1, iy1 = inner.bounds
        cx = (ix0 + ix1) / 2 + float(r.get("lx", 0)) * k
        cy = (iy0 + iy1) / 2 + float(r.get("ly", 0)) * k
        dims = show_dims and r.get("dims", True) and label
        block = []
        cap = LABEL_CAP
        if label:
            while cap >= LABEL_MIN and G.text_width(label, "engrave_sans", cap) + 0.7 * cap * len(label) * 0.12 \
                    > (ix1 - ix0):
                cap -= 0.2
            if cap < LABEL_MIN:
                report["notes"].append(f"{g}: label '{label}' does not fit, left off")
                label, dims = "", False
        # stack: label, size line, heart; centred on the room
        rows = []
        if label:
            rows.append(("label", cap))
        if dims:
            rows.append(("dims", DIM_CAP))
        if heart_here:
            rows.append(("heart", HEART_W * 0.85))
        gap = 3.0
        total = sum(h for _, h in rows) + gap * (len(rows) - 1)
        if total > (iy1 - iy0):
            report["notes"].append(f"{g}: label block taller than the room, size line left off")
            rows = [x for x in rows if x[0] != "dims"]
            total = sum(h for _, h in rows) + gap * (len(rows) - 1)
        y = cy + total / 2
        for kind, h in rows:
            y -= h
            if kind == "label":
                t = G.text(label, "engrave_sans", cap, cx, y, "center", tracking=0.7)
                block.append(_thicken(t, 0.16 * cap))
            elif kind == "dims":
                s = f"{_ft(r['w'])} x {_ft(r['h'])}"
                t = G.text(s, "clean", DIM_CAP, cx, y, "center", tracking=0.35)
                block.append(_thicken(t, 0.11 * DIM_CAP))
            else:
                block.append(G.heart(cx, y + h / 2, HEART_W).simplify(0.03))
            y -= gap
        eng.append(unary_union(block))
    report["scale_mm_per_ft"] = round(k, 3)
    report["sq_ft"] = round(foot_ft.area)
    report["size_ft"] = [round(fx1 - fx0, 2), round(fy1 - fy0, 2)]
    return walls, unary_union(win_eng), unary_union(eng), report


def _ft(v):
    v = float(v)
    ft = int(v)
    inch = round((v - ft) * 12)
    if inch == 12:
        ft, inch = ft + 1, 0
    return f"{ft}'" if inch == 0 else f"{ft}'{inch}\""


def _thicken(g, stem):
    return g.buffer((STEM - stem) / 2, quad_segs=4) if stem < STEM else g


def corner_ticks(walls):
    """Four drafting ticks just outside the wall piece's bounding-box corners: where the walls go."""
    a, w, gap = TICK
    x0, y0, x1, y1 = walls.bounds
    out = []
    for (x, y, sx, sy) in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x0, y1, -1, 1), (x1, y1, 1, 1)):
        cx, cy = x + sx * gap, y + sy * gap
        out.append(G.line_rect(cx, cy, cx - sx * a, cy, w))
        out.append(G.line_rect(cx, cy, cx, cy - sy * a, w))
        out.append(box(cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2))
    return unary_union(out)


# ------------------------------------------------------------------ parts
def panel_shape():
    body = G.rrect(PW, PH, PR, -PW / 2, 0.0)
    tabs = [G.rect(TAB_W, TAB_D + 0.6, x - TAB_W / 2, -TAB_D) for x in (-TAB_X, TAB_X)]
    return unary_union([body] + tabs).buffer(0)


def title_geom(line):
    g = G.text(line, "engrave_sans", TITLE_CAP, 0, TITLE_Y, "center", tracking=1.3, max_w=PW - 34)
    return _thicken(g, 0.16 * TITLE_CAP)


def panel_part(walls, win_eng, labels, line):
    eng = unary_union([win_eng, labels, title_geom(line), corner_ticks(walls)])
    yb = RAIL_Y + TP / 2
    return Part("panel", "birch_6", panel_shape(), engrave=eng, poses=[upright(0, yb, 2 * TF)],
                note=(f"Baltic birch 6 mm, {PW:.0f} x {PH:.1f} mm, two {TAB_W:.0f} x {TAB_D:.1f} mm tabs. FRONT "
                      f"engrave (one raster job): room names, window glass bands, the heart, the title \"{line}\" "
                      f"({TITLE_CAP} mm caps), 4 corner ticks that locate the wall piece."))


def walls_part(walls):
    yb = RAIL_Y + TP / 2 - TP
    x0, y0, x1, y1 = walls.bounds
    return Part("walls", "walnut_3", walls, poses=[upright(0, yb, 2 * TF)],
                note=(f"Walnut 3.2 mm, ONE piece {x1 - x0:.0f} x {y1 - y0:.0f} mm: the plan's whole wall network "
                      f"(exterior {T_EXT} mm, interior {T_INT} mm, door gaps cut, {GLAZE} mm glazing strip across "
                      "each window). Cut only, no engraving. Customer glues it on the panel inside the corner ticks."))


def rail_part():
    L, D, r = RAIL
    sh = G.rrect(L, D, r, -L / 2, -D / 2)
    for x in (-TAB_X, TAB_X):
        sh = sh.difference(G.rect(TAB_W + C, TP + C, x - (TAB_W + C) / 2, -(TP + C) / 2))
    return Part("rail", "walnut_6", sh, poses=[flat(0, RAIL_Y, TF)],
                note=f"Walnut 6.4 mm, {L:.0f} x {D:.0f} mm, two {TAB_W + C:.2f} x {TP + C:.2f} mm through slots. "
                     "Upper step of the foot; glue on the base with the slots lined up.")


def base_part():
    L, D, r = BASE
    return Part("base", "walnut_6", G.rrect(L, D, r, -L / 2, -D / 2), poses=[flat(0, 0, 0)],
                note=f"Walnut 6.4 mm, {L:.0f} x {D:.0f} mm, plain. Lower step of the foot; 4 felt pads under.")


# ------------------------------------------------------------------ cost
FELT_COST, BOX_COST = 0.60, 4.50
PRICE = 129
MARKET = ("custom floor-plan gifts on Etsy: engraved/printed floor-plan signs $35-70, layered 3D wood floor plans "
          "and first-home keepsakes with a stand $75-140")

TOUCH = [
    ("Customer sends the floor plan (listing image, builder PDF or a hand sketch with rough sizes), the address, the "
     "year and which room gets the heart", "Customer", "Order form; a sketch needs room sizes to the nearest foot"),
    ("Redraw it as plan.json (fill in the example: one line per room, door and window), run the module, email the "
     "proof PNG for a yes", "Andrew", "~10-15 min per plan; the only real hand step. Idea: a form that writes the "
     "JSON, or a VA trained on the example"),
    ("Cut + engrave the birch panel", "Pololu", "One raster job + cut, 10 x 8 in"),
    ("Cut the walnut wall piece, rail and base", "Ponoko", "Cut only, no engraving on walnut"),
    ("Felt pads, glue sachet, kit box + card", "Hardware supplier / packer", "Drop-shipped; Pololu parcel and "
     "Ponoko parcel meet at the packer (or ask Ponoko to ship to Pololu)"),
    ("Glue the walls inside the corner ticks; glue rail on base; stand the panel in the slots", "Customer",
     "Wood glue, 20 min under a book"),
]


def notes_head(line, rep, plan_name):
    return f"""Round 17 kit #214, built from the WRITTEN concept (no concept image, no Codex, no image API). The custom part is the product: the customer's own first home, from above.

## How an order is made
1. **The customer sends** their floor plan (a listing image, builder PDF or a hand sketch with rough room sizes), the street address, the year ("EST. 2026"), optionally a different headline ("OUR FIRST HOME", "WHERE IT ALL BEGAN"...) and the room that gets the heart ("NURSERY", "KITCHEN"...).
2. **We redraw it as `plan.json`.** Copy `plan_example.json` (in this folder) and fill it in: one line per room (x, y of its south-west corner, w, h, all in feet, north up), one per door and window (`"wall": "kitchen.N", "offset": 8, "width": 4`, feet from the wall's west or south end), the label engraved in each room, and `"heart": "<room id>"`. Rooms with the same `"group"` are one space with no wall between them (an L-shaped hall).
3. **Run:** `python kit_first_home_floorplan.py --plan plan.json --address "1418 MAPLE COURT" --est 2026 --order 1043` (or a week of orders: `--csv orders.csv`, see `orders_example.csv`). The module scales the plan to fit the {PLAN_BOX[0]:.0f} x {PLAN_BOX[1]:.0f} mm plan area, merges every room outline into one wall network with shapely (exterior {T_EXT} mm, interior {T_INT} mm, whatever the scale), cuts the door gaps, narrows each window to a {GLAZE} mm glazing strip over an engraved glass band, and REFUSES a plan whose walls would fall apart into separate pieces (it names the spot, in feet). Out come per-order DXF/SVG for the panel (CUT + ENGRAVE), the wall piece, rail and base, plus `proof.png` to email the customer.
4. **To the fabricators:** the panel file to Pololu (cut + one raster engrave); the walls, rail and base to Ponoko (cut only). Rail and base are the same for every order.

**This sample.** {plan_name}: {rep['doors']} door openings, {rep['windows']} windows, heart in the nursery. Scale {rep['scale_mm_per_ft']} mm per foot (about 1:{304.8 / rep['scale_mm_per_ft']:.0f}), {rep['sq_ft']} sq ft. Title: "{line}".{(' Notes: ' + '; '.join(rep['notes'])) if rep['notes'] else ''}

**Construction.** Panel: Baltic birch 6 mm, 10 x 8 in, engraved on the front, two {TAB_W:.0f} mm tabs that pass through a two-step walnut foot (a {RAIL[0]:.0f} x {RAIL[1]:.0f} mm rail glued on a {BASE[0]:.0f} x {BASE[1]:.0f} mm base, the rail slotted) so the tabs pass through the rail and its bottom edge rests on the rail, like a picture on a ledge. Walls: ONE walnut 3.2 mm piece glued flat on the panel, raised 3.2 mm, located by four engraved corner ticks.

**Vendor split.** Pololu: the birch panel (cut + engrave; Pololu stocks birch, not walnut). Ponoko: the walnut wall piece, rail and base (cut only). Two vendors because the concept pairs walnut walls with a birch panel; if Ponoko's 6 mm birch ply is confirmed, the panel can move to Ponoko too and the kit ships from one vendor. Felt pads and glue drop-shipped.

**Engraving.** Room names in Josefin SemiBold caps ({LABEL_CAP} mm, stems thickened to {STEM} mm) with a size line in Outfit ({DIM_CAP} mm); these are deliberately small, like a real plan, and read at arm's length, not across the room. The title strip is the hero line at {TITLE_CAP} mm caps. Window bands are {WIN_ENG:.1f} mm solid fills, the heart a {HEART_W:.0f} mm solid fill. No hairlines. Walnut is not engraved."""


def build(plan=None, headline=HEADLINE, address=ADDRESS, est=EST, title=None, heart=None, dims=None, price=PRICE,
          write_examples=True):
    plan = load_plan(plan if plan is not None else SAMPLE_PLAN)
    if heart:
        plan["heart"] = heart
    if dims is not None:
        plan["dims"] = dims
    line = title_line(headline, address, est, title)
    walls, win_eng, labels, rep = plan_geometry(plan)
    parts = [base_part(), rail_part(), panel_part(walls, win_eng, labels, line), walls_part(walls)]
    if write_examples:
        write_examples_files()
    H = 2 * TF + PH
    summary = (f"First-home floor plan, {BASE[0]:.0f} x {BASE[1]:.0f} x {H:.0f} mm ({BASE[0] / 25.4:.1f} x "
               f"{BASE[1] / 25.4:.1f} x {H / 25.4:.1f} in). The customer's own home from above: its walls cut as one "
               f"walnut piece raised on a 10 x 8 in birch panel, door gaps open, windows marked, room names and a "
               f"small heart engraved in the rooms, \"{line}\" along the bottom; it stands in a stepped walnut foot.")
    assembly = [
        "Glue the foot: spread a thin line of wood glue under the narrow walnut rail and centre it on the wide "
        "walnut base, slots running along the length (more of the base shows in front than behind). Weigh down "
        "with books for 10 minutes and wipe off squeeze-out with a damp cloth.",
        "Lay the birch panel flat, engraving up. Dry-fit the walnut wall piece: it sits inside the four small "
        "engraved corner ticks, with the room names inside their rooms and each window band under its thin walnut "
        "glazing strip.",
        "Lift the walls off, put small dots of wood glue on the underside every 3-4 cm (less is more: squeeze-out "
        "shows on birch), lower it straight down inside the ticks, and press flat under a book for 20 minutes. "
        "Lift any squeeze-out with a toothpick before it dries.",
        "Stick the 4 felt pads under the base, one near each corner.",
        "Push the panel's two tabs straight down into the rail's slots until its bottom edge sits on the "
        "rail. Dust with a dry soft brush.",
    ]
    prod = Product(SLUG, "First Home Floor Plan", price, "home", summary, parts, camera="front_3q", priority=1,
                   hardware=["4 x self-adhesive felt pads 12 mm x 3 mm (under the base)",
                             "Wood glue, small bottle or sachet (walls onto panel, rail onto base)"],
                   assembly=assembly, sample_text=line,
                   personalization=(
                       "PLAN = the customer's floor plan (listing image / PDF / sketch with sizes), redrawn by us as "
                       "plan.json (rooms, doors, windows, labels, heart room; see plan_example.json); HEADLINE "
                       "(default OUR FIRST HOME), ADDRESS, EST year (or a full TITLE, ~48 characters max), HEART "
                       "room, DIMS on/off. CSV batch: python kit_first_home_floorplan.py --csv orders.csv"))
    prod._hw_cost = FELT_COST + 0.40
    hw_note = f"(felt ${FELT_COST:.2f}, glue sachet $0.40) "
    prod = XA.finish(prod, price, notes_head(line, rep, plan.get("name", "Customer plan")), TOUCH, box=BOX_COST,
                     market=MARKET, hw_note=hw_note)
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += (f"\n**Price.** ${price} (a guess at the Etsy market: {MARKET}); 50% at batch 10 would need "
                           f"${p50:.0f}. The redraw is the labour: ~10-15 min of Andrew's time per order is not in "
                           f"the cost above.\n")
    prod._p50, prod._rep = p50, rep
    return prod


@product
def first_home_floorplan():
    return build()


# ------------------------------------------------------------------ example files + per-order files + CSV batch
def write_examples_files():
    os.makedirs(PROD_DIR, exist_ok=True)
    with open(os.path.join(PROD_DIR, "plan_example.json"), "w", encoding="utf-8") as f:
        json.dump(SAMPLE_PLAN, f, indent=2, ensure_ascii=False)
    with open(os.path.join(PROD_DIR, "orders_example.csv"), "w", encoding="utf-8", newline="") as f:
        f.write("order_id,plan,headline,address,est,title,heart,dims\n"
                "1043,plan_example.json,OUR FIRST HOME,1418 MAPLE COURT,2026,,nursery,yes\n"
                "1044,plan_example.json,WHERE IT ALL BEGAN,22 BIRCH LANE,2025,,kitchen,no\n")


def write_order(prod, out):
    from export import proof_sheet
    os.makedirs(out, exist_ok=True)
    for p in prod.parts:
        R.write_part_files(p, out, p.name, f"{SLUG} - {p.name} - {model.MATERIALS[p.material]['label']}")
    proof_sheet(prod, os.path.join(out, "proof.png"))
    # the customer proof: walls laid on the panel, as it will look
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath

    def patch(g, **kw):
        verts, codes = [], []
        for poly in G.polys(g):
            for ring in [poly.exterior] + list(poly.interiors):
                pts = list(ring.coords)
                verts += pts
                codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 2) + [MPath.CLOSEPOLY]
        return PathPatch(MPath(verts, codes), **kw)
    pan = next(p for p in prod.parts if p.name == "panel")
    wal = next(p for p in prod.parts if p.name == "walls")
    fig, ax = plt.subplots(figsize=(8, 6.6))
    ax.add_patch(patch(pan.shape, facecolor="#E6D2AE", edgecolor="#8a7350", lw=0.6))
    ax.add_patch(patch(pan.engrave, facecolor="#4a3020", edgecolor="none"))
    ax.add_patch(patch(wal.shape, facecolor="#5a3b26", edgecolor="#2b1a10", lw=0.4))
    x0, y0, x1, y1 = pan.shape.bounds
    ax.set_xlim(x0 - 4, x1 + 4)
    ax.set_ylim(y0 - 4, y1 + 4)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(os.path.join(out, "customer_proof.png"), dpi=170, bbox_inches="tight")
    plt.close(fig)


def _yes(v, default=True):
    if v is None or str(v).strip() == "":
        return default
    return str(v).strip().lower() in ("1", "y", "yes", "true", "on")


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(PROD_DIR, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        plan = r.get("plan") or None
        if plan and not os.path.isabs(plan):
            plan = os.path.join(os.path.dirname(os.path.abspath(path)), plan)
        rec = {"row": i, "order_id": oid, "title": "", "sq_ft": "", "scale_mm_per_ft": "", "cost10": "",
               "status": ""}
        try:
            prod = build(plan, r.get("headline") or HEADLINE, r.get("address") or ADDRESS, r.get("est") or EST,
                         r.get("title") or None, r.get("heart") or None, _yes(r.get("dims")), write_examples=False)
            write_order(prod, os.path.join(out, f"{oid}_{R.tag(r.get('address') or ADDRESS)[:24]}"))
            rep = prod._rep
            rec.update(title=prod.sample_text, sq_ft=rep["sq_ft"], scale_mm_per_ft=rep["scale_mm_per_ft"],
                       cost10=round(prod._cost10, 2), status="OK" if not rep["notes"] else "CHECK: " +
                       "; ".join(rep["notes"]))
        except Exception as e:  # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:60]:8} {oid} {rec['title']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print(f"-> {out}")
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="First-home floor plan: per-order cut + engrave files")
    ap.add_argument("--plan", help="plan.json (see plan_example.json); omit for the sample bungalow")
    ap.add_argument("--headline", default=HEADLINE)
    ap.add_argument("--address", default=ADDRESS)
    ap.add_argument("--est", default=EST)
    ap.add_argument("--title", default=None, help="the whole title line (overrides headline/address/est)")
    ap.add_argument("--heart", default=None, help="room id that gets the heart (overrides the plan)")
    ap.add_argument("--no-dims", action="store_true", help="leave off the room size lines")
    ap.add_argument("--order", default=None, help="order id (output folder name)")
    ap.add_argument("--csv", help="columns order_id, plan, headline, address, est, title, heart, dims")
    ap.add_argument("--batch", default=None, help="batch folder name for --csv")
    ap.add_argument("--cost", action="store_true", help="cost + margin of the default order")
    a = ap.parse_args()
    try:
        if a.csv:
            man = run_csv(a.csv, a.batch)
            sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
        elif a.cost:
            p = build(write_examples=False)
            print(f"price ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%  50% at ${p._p50:.0f}")
        else:
            p = build(a.plan, a.headline, a.address, a.est, a.title, a.heart, False if a.no_dims else None,
                      write_examples=False)
            oid = R.tag(a.order or "") or "order"
            out = os.path.join(PROD_DIR, "orders", f"{oid}_{R.tag(p.sample_text)[:32]}")
            write_order(p, out)
            print(f"{p._rep}\nprice ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%\n-> {out}")
    except PlanError as e:
        print(f"PLAN ERROR: {e}")
        sys.exit(2)
