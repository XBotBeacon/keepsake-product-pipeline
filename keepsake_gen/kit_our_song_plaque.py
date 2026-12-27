"""Round 15 kit (#200): "our song" plaque, "AT LAST — OUR FIRST DANCE".

Concept (09_Ideabook/concepts/round15/PROMPT.md #200, written, no image): a clear acrylic panel UV printed with a
custom album-cover-style photo of a couple, the song title "AT LAST — OUR FIRST DANCE", a printed generic
music-player progress bar and the date 06.14.2025, standing in a slotted walnut base, on a nightstand.

TWO parts, lean on purpose (the market is $29-59):
  panel  Clear cast acrylic 3 mm (Pololu), 128 x 157 mm visible + a 64 mm tab, rounded corners. UV printed on
         the FRONT: a WHITE underlayer exactly under the ink (so the photo and text are opaque, not see-through),
         then full colour. Everything else stays clear. Print: a 104 mm square "album cover" (the couple's photo),
         the title line with a heart, the date as the "artist" line, a progress bar with a knob and a GENERIC set
         of player controls (shuffle, previous, pause, next, repeat) drawn as our own geometry. No streaming-
         service logos, scan codes, fonts or layouts.
  base   ONE walnut slab 6.4 mm (Ponoko), 144 x 46 mm rounded plate with a slot for the tab. Plain (no
         engraving: engraving is priced per square inch and the panel already carries the words).
         4 felt pads under it.

Placeholder "photo" for the render and the proof (round 15 polish, 2026-10-31): a flat four-ink screen-print
album cover (cream, terracotta, sage, ink navy): the dancing couple as one navy silhouette before a big
terracotta sun with three print gaps, sage ridges, navy water. Type: Fraunces SemiBold (song, title case) +
Outfit Regular (tracked caption/date, times). Pre-polish version: _replaced/kit_our_song_plaque_pre_polish.py.

Personalisation (every field a parameter; CSV batch):
    TITLE (line 1, default "AT LAST — OUR FIRST DANCE"), DATE (line 2, default "06.14.2025"), PHOTO (path to the
    customer's photo, cropped square automatically; empty = the illustration), PROGRESS (0-1, where the knob sits),
    HEART (yes/no).
    python kit_our_song_plaque.py --csv orders.csv [--name batch]
        columns: order_id, title, date, photo, progress, heart, length (song length m:ss, default 3:02)
    python kit_our_song_plaque.py --cost      (cost + margin)
    python kit_our_song_plaque.py --proof out.png   (flat proof of the print on a grey check = "clear")

Blender (after run_kits.py):
    blender -b --factory-startup --python blender_build.py -- --no-render our-song-plaque
    blender -b --factory-startup --python kit_our_song_plaque.py -- --samples 64 our-song-plaque
  maps the print on the panel (clear where unprinted, white underlayer seen from behind), writes the GLB
  and renders the nightstand scene as <slug>_preview.png.

World: panel upright in XZ, x right, z up, printed face toward -Y; local part coords: base top at y = 0.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "our-song-plaque"
PANEL = "panel"


# ====================================================================== Blender side
def _blender_main():
    import bpy
    import bmesh
    from mathutils import Vector
    import blender_build as BB
    slug = SLUG
    out = os.path.join(BB.MODELS, slug)
    meta = json.load(open(os.path.join(out, "uv", "print.json"), encoding="utf-8"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    panels = [o for o in objs if o.name.split(".")[0] == PANEL]
    x0, y0, x1, y1 = [v * 0.001 for v in meta["bounds"]]
    me = panels[0].data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="UVMap")
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))

    def img(name):
        im = bpy.data.images.load(os.path.join(out, "uv", name), check_existing=True)
        im.alpha_mode = "STRAIGHT"
        return im

    def set_blend(m):
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except Exception:
                pass

    # ---- GLB materials (names end in _gltf so export_glb keeps them): print with alpha, white back, clear edge
    def glb_mat(name, file, rough):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img(file)
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
        m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = rough
        m.diffuse_color = (0.9, 0.9, 0.9, 1)
        set_blend(m)
        return m
    g_front = glb_mat("panel_print_gltf", meta["glb_front"], 0.25)
    g_back = glb_mat("panel_back_gltf", meta["glb_back"], 0.35)
    g_edge = bpy.data.materials.new("panel_edge_gltf")
    g_edge.use_nodes = True
    eb = g_edge.node_tree.nodes.get("Principled BSDF")
    eb.inputs["Base Color"].default_value = (0.80, 0.93, 0.90, 1)
    eb.inputs["Alpha"].default_value = 0.45
    eb.inputs["Roughness"].default_value = 0.05
    g_edge.diffuse_color = (0.80, 0.93, 0.90, 1)
    set_blend(g_edge)
    while len(me.materials) < 3:
        me.materials.append(g_edge)
    me.materials[0], me.materials[1], me.materials[2] = g_front, g_back, g_edge
    for poly in me.polygons:
        poly.material_index = 0 if poly.normal.z > 0.9 else (1 if poly.normal.z < -0.9 else 2)
    BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
    print(f"GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)

    # ---- render materials: clear acrylic where unprinted, opaque ink over a white underlayer where printed
    pimg = img(meta["tex"])

    def node_mat(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")

    def glass(nt, tint=(1, 1, 1)):
        g = nt.nodes.new("ShaderNodeBsdfPrincipled")
        g.inputs["Base Color"].default_value = (*tint, 1)
        g.inputs["Transmission Weight"].default_value = 1.0
        g.inputs["Roughness"].default_value = 0.015
        g.inputs["IOR"].default_value = 1.49
        return g

    def printed(name, white_only):
        m, nt, mo = node_mat(name)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = pimg
        tex.interpolation = "Cubic"
        ink = nt.nodes.new("ShaderNodeBsdfPrincipled")
        if white_only:
            ink.inputs["Base Color"].default_value = (0.86, 0.86, 0.85, 1)
            ink.inputs["Roughness"].default_value = 0.5
        else:
            gam = nt.nodes.new("ShaderNodeGamma")     # studio light washes prints out
            gam.inputs["Gamma"].default_value = 1.15
            nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
            nt.links.new(gam.outputs["Color"], ink.inputs["Base Color"])
            ink.inputs["Roughness"].default_value = 0.38
            ink.inputs["Coat Weight"].default_value = 0.25
            ink.inputs["Coat Roughness"].default_value = 0.08
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Alpha"], mx.inputs["Fac"])
        nt.links.new(glass(nt).outputs[0], mx.inputs[1])
        nt.links.new(ink.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], mo.inputs["Surface"])
        return m
    r_edge, nt, mo = node_mat("panel_edge_render")
    nt.links.new(glass(nt, (0.80, 0.95, 0.92)).outputs[0], mo.inputs["Surface"])
    me.materials[0] = printed("panel_print_render", False)
    me.materials[1] = printed("panel_back_render", True)
    me.materials[2] = r_edge

    # ---- nightstand scene (render only)
    for o in list(bpy.data.objects):
        if o.name.startswith("_backdrop") or (o.type == "LIGHT"):
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    z0 = lo.z

    def boxo(name, size, loc, mat, bevel=0.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
        if bevel:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, affect="EDGES")
        m2 = bpy.data.meshes.new(name)
        bm.to_mesh(m2)
        bm.free()
        ob = bpy.data.objects.new(name, m2)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    def cyl(name, r1, r2, h, loc, mat, segs=64, ends=True):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=ends, segments=segs, radius1=r1, radius2=r2, depth=h)
        m2 = bpy.data.meshes.new(name)
        bm.to_mesh(m2)
        bm.free()
        ob = bpy.data.objects.new(name, m2)
        sc.collection.objects.link(ob)
        ob.location = Vector((loc[0], loc[1], loc[2] + h / 2))
        ob.data.materials.append(mat)
        for f in m2.polygons:
            f.use_smooth = True
        return ob

    top_w = BB.wood("nightstand_oak", (0.70, 0.55, 0.38), (0.50, 0.36, 0.22), scale=2.6, rough=0.42)
    wall = BB.plain("bedroom_wall", (0.74, 0.72, 0.68), rough=0.92)
    linen = BB.plain("headboard_linen", (0.55, 0.50, 0.46), rough=0.95)
    boxo("_nightstand", (0.62, 0.42, 0.03), (0.05, 0.08, z0 - 0.015 - 0.0002), top_w, bevel=0.003)
    boxo("_wall", (3.0, 0.02, 1.6), (0.0, 0.36, z0 + 0.5), wall)
    boxo("_headboard", (1.0, 0.06, 0.55), (-0.92, 0.30, z0 + 0.05), linen, bevel=0.02)
    # lamp to the right: ceramic body, linen shade glowing warm
    cer = BB.plain("lamp_ceramic", (0.78, 0.72, 0.62), rough=0.3, coat=0.3)
    cyl("_lamp_body", 0.045, 0.030, 0.16, (0.25, 0.20, z0), cer)
    cyl("_lamp_neck", 0.008, 0.008, 0.05, (0.25, 0.20, z0 + 0.16), BB.plain("brass", (0.8, 0.6, 0.3), 0.3, 1.0))
    shade = bpy.data.materials.new("lamp_shade")
    shade.use_nodes = True
    snt = shade.node_tree
    sb = snt.nodes.get("Principled BSDF")
    sb.inputs["Base Color"].default_value = (0.95, 0.88, 0.75, 1)
    sb.inputs["Roughness"].default_value = 0.9
    sb.inputs["Emission Color"].default_value = (1.0, 0.72, 0.42, 1)
    sb.inputs["Emission Strength"].default_value = 0.0     # daytime: lamp off
    cyl("_lamp_shade", 0.095, 0.065, 0.13, (0.25, 0.20, z0 + 0.195), shade, ends=False)
    bulb = bpy.data.lights.new("_lamp_bulb", "POINT")
    bulb.energy = 0.0
    bulb.color = (1.0, 0.70, 0.42)
    bulb.shadow_soft_size = 0.03
    lb = bpy.data.objects.new("_lamp_bulb", bulb)
    sc.collection.objects.link(lb)
    lb.location = (0.25, 0.20, z0 + 0.25)
    # a small stack of books + a ring dish on the left
    books = [((0.15, 0.21, 0.024), (0.36, 0.18, 0.16)), ((0.14, 0.20, 0.020), (0.72, 0.62, 0.48)),
             ((0.135, 0.19, 0.018), (0.44, 0.22, 0.20))]
    zb = z0
    for i, (s, c) in enumerate(books):
        ob = boxo(f"_book{i}", s, (-0.205, 0.07, zb + s[2] / 2), BB.plain(f"book{i}", c, rough=0.75), 0.001)
        ob.rotation_euler = (0, 0, math.radians(8 - 7 * i))
        zb += s[2]
    cyl("_dish", 0.035, 0.042, 0.012, (-0.20, 0.07, zb), BB.plain("dish", (0.92, 0.90, 0.86), 0.2, coat=0.5))
    # lights: warm key from the lamp side, cool soft fill from the room, a dim world
    key = bpy.data.lights.new("_key", "AREA")
    key.energy = 55.0         # a big soft window to the left: daylight
    key.size = 1.4
    key.color = (1.0, 0.97, 0.92)
    ko = bpy.data.objects.new("_key", key)
    sc.collection.objects.link(ko)
    ko.location = Vector((-0.75, -0.45, z0 + 0.55))
    ko.rotation_euler = (Vector((0, 0, z0 + 0.08)) - ko.location).to_track_quat("-Z", "Y").to_euler()
    fill = bpy.data.lights.new("_fill", "AREA")
    fill.energy = 14.0
    fill.size = 1.6
    fill.color = (0.92, 0.95, 1.0)
    fo = bpy.data.objects.new("_fill", fill)
    sc.collection.objects.link(fo)
    fo.location = Vector((0.8, -0.9, z0 + 0.45))
    fo.rotation_euler = (Vector((0, 0, z0 + 0.08)) - fo.location).to_track_quat("-Z", "Y").to_euler()
    w = sc.world
    if w.use_nodes and w.node_tree.nodes.get("Background"):
        w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.64, 0.66, 1)
        w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    cam = sc.camera
    tgt = (lo + hi) / 2
    tgt.z = z0 + (hi.z - z0) * 0.50
    tgt.x += 0.012
    az, el = math.radians(-17), math.radians(9)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.data.lens = 60
    span = (hi.z - z0) * 1.85
    dist = span * 0.5 / (cam.data.sensor_width / 2 / 60) * 1.0
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (tgt - cam.location).length
    cam.data.dof.aperture_fstop = 4.0
    sc.render.resolution_x, sc.render.resolution_y = 1200, 1500
    sc.view_settings.exposure = -0.4
    sc.cycles.transparent_max_bounces = 32
    sc.cycles.transmission_bounces = 16
    sc.cycles.max_bounces = 24
    sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
    print("PREVIEW", sc.render.filepath, flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ====================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

MAT_PANEL, MAT_BASE = "acrylic_clear_3_uvw", "walnut_6"
model.MATERIALS.setdefault(MAT_PANEL, dict(
    t=3.0, label="Cast acrylic, clear 3 mm, UV printed white underlayer + colour (Pololu)", render="acrylic_clear",
    laser=True))
R.RATE_ALIAS.setdefault(MAT_PANEL, "acrylic_clear_3")

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


# ------------------------------------------------------------------ shape helpers (own copies: no kit imports)
def chaikin(pts, n=3, closed=True):
    pts = [tuple(p) for p in pts]
    for _ in range(n):
        o = []
        m = len(pts)
        if not closed:
            o.append(pts[0])
        for i in (range(m) if closed else range(m - 1)):
            a, b = pts[i], pts[(i + 1) % m]
            o.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            o.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        if not closed:
            o.append(pts[-1])
        pts = o
    return pts


def blob(pts, n=3):
    return Polygon(chaikin(pts, n)).buffer(0)


def ell(cx, cy, rx, ry, ang=0.0):
    return G.ellipse(cx, cy, rx, ry, 48, ang)


def disc(cx, cy, r):
    return Point(cx, cy).buffer(r, 32)


def stroke(pts, w, n=3, cap="round"):
    pts = chaikin(pts, n, closed=False) if len(pts) > 2 else pts
    return LineString(pts).buffer(w / 2, cap_style=cap, join_style="round")


def taper(pts, w0, w1, n=3):
    """A limb: a stroke whose width goes from w0 at the first point to w1 at the last (round ends)."""
    pts = chaikin(pts, n, closed=False) if len(pts) > 2 else list(pts)
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tot = L[-1] or 1.0
    segs = []
    for (a, b), la, lb in zip(zip(pts, pts[1:]), L, L[1:]):
        wa = w0 + (w1 - w0) * la / tot
        wb = w0 + (w1 - w0) * lb / tot
        segs.append(unary_union([disc(a[0], a[1], wa / 2), disc(b[0], b[1], wb / 2)]).convex_hull)
    return unary_union(segs)


def _bez(p0, p1, p2, t):
    a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


def strand(p0, p2, w, bend=0.0, kind="tuft", n=14):
    """Tapered curved stroke p0 -> p2 ('tuft' = wide at p0, pointed at p2; 'lens' = pointed both ends)."""
    dx, dy = p2[0] - p0[0], p2[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    p1 = ((p0[0] + p2[0]) / 2 + nx * bend * L, (p0[1] + p2[1]) / 2 + ny * bend * L)
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        x, y = _bez(p0, p1, p2, t)
        xa, ya = _bez(p0, p1, p2, min(1, t + 1e-3))
        xb, yb = _bez(p0, p1, p2, max(0, t - 1e-3))
        tx, ty = xa - xb, ya - yb
        tl = math.hypot(tx, ty) or 1e-6
        qx, qy = -ty / tl, tx / tl
        h = w / 2 * (math.sin(math.pi * t) ** 0.75 if kind == "lens" else (1 - t) ** 0.9)
        left.append((x + qx * h, y + qy * h))
        right.append((x - qx * h, y - qy * h))
    return Polygon(left + right[::-1]).buffer(0)


def _rand(seed, i):
    v = math.sin(seed * 12.9898 + i * 78.233) * 43758.5453
    return v - math.floor(v)


def lerp_stops(stops, y):
    """stops: [(y, rgb)] sorted by y; linear interpolation."""
    if y <= stops[0][0]:
        return stops[0][1]
    for (ya, ca), (yb, cb) in zip(stops, stops[1:]):
        if y <= yb:
            t = (y - ya) / (yb - ya)
            return tuple(int(round(a + (b - a) * t)) for a, b in zip(ca, cb))
    return stops[-1][1]


def bands(y0, y1, stops, n, x0=-5.0, x1=105.0):
    out = []
    h = (y1 - y0) / n
    for i in range(n):
        ya = y0 + i * h
        out.append((box(x0, ya - 0.06, x1, ya + h + 0.06), lerp_stops(stops, ya + h / 2)))
    return out


def heart(cx, cy, s):
    """Heart about s wide, centred at (cx, cy)."""
    pts = []
    for i in range(120):
        t = 2 * math.pi * i / 120
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 34, cy + (y + 2.5) * s / 34))
    return Polygon(pts).buffer(0)


# ------------------------------------------------------------------ the placeholder album cover (0..100 units)
# Round 15 polish: a four-ink screen-print look (no gradients, no glow, no clip-art filler).
NAVY = (31, 42, 68)          # ink navy  #1F2A44
TERRA = (196, 106, 74)       # terracotta #C46A4A
SAGE = (138, 154, 123)       # sage #8A9A7B
CREAM = (242, 235, 221)      # cream #F2EBDD
SAGE_D = (104, 120, 98)      # sage, one step darker (near ridge)
INK = NAVY
SUN = (57.0, 51.0, 22.0)


def couple():
    """The dancing couple as one silhouette (he twirls her under his raised arm)."""
    g = []
    # --- him (facing right, leaning in)
    g += [ell(43.0, 61.4, 3.25, 4.0, -12), ell(42.4, 62.9, 3.45, 3.1, -12), ell(44.6, 64.5, 1.6, 1.0, -20),
          Polygon([(45.9, 62.0), (47.2, 60.5), (45.8, 60.0)]), ell(44.6, 58.8, 1.7, 1.2),
          Polygon([(41.2, 59.0), (44.4, 59.0), (44.6, 55.4), (41.0, 55.4)]),
          Polygon([(45.9, 62.2), (47.0, 60.6), (46.5, 60.1), (46.65, 59.5), (46.3, 58.9), (46.45, 58.4), (45.6, 57.4), (44.0, 57.4), (44.0, 62.2)])]
    g.append(blob([(37.2, 55.0), (40.2, 56.8), (45.2, 56.6), (48.4, 55.0), (48.2, 50.5), (47.0, 45.0), (47.4, 37.2),
                   (42.2, 36.4), (38.0, 37.0), (37.4, 45.0), (36.6, 50.5)], 2))
    g.append(taper([(40.4, 39.0), (38.6, 29.0), (36.2, 20.2)], 4.7, 3.2))
    g.append(taper([(45.0, 39.0), (48.0, 29.6), (48.8, 19.8)], 4.7, 3.3))
    g += [ell(35.2, 19.4, 2.6, 1.1, -14), ell(50.2, 18.9, 2.9, 1.15)]
    g.append(taper([(46.8, 54.2), (50.4, 61.6)], 3.0, 2.6))
    g.append(taper([(50.4, 61.6), (53.0, 68.8), (54.3, 75.3)], 2.6, 2.0))
    g.append(ell(54.6, 76.5, 1.35, 1.75, -15))
    g.append(taper([(44.0, 53.0), (51.4, 49.4), (57.8, 48.8)], 2.8, 2.1))    # his hand on her waist
    # --- her (facing left, twirling)
    g += [ell(61.4, 58.4, 3.0, 3.7, 14), ell(62.1, 59.5, 3.2, 3.2, 14), ell(64.4, 61.2, 2.2, 2.0),
          Polygon([(58.6, 59.1), (57.5, 57.9), (58.6, 57.3)]), ell(59.4, 56.1, 1.3, 1.0),
          Polygon([(59.8, 55.9), (62.0, 55.9), (61.6, 52.6), (60.0, 52.6)]),
          Polygon([(58.6, 59.2), (57.6, 58.0), (58.1, 57.6), (58.0, 57.1), (58.3, 56.6), (58.6, 56.0), (59.4, 55.3), (60.8, 56.4), (60.2, 59.2)])]
    g.append(blob([(63.0, 61.6), (66.6, 61.8), (70.2, 59.6), (72.6, 56.4), (73.4, 53.0), (71.6, 54.6), (69.6, 55.2),
                   (70.6, 52.6), (68.0, 54.2), (65.4, 55.8), (63.2, 57.4)], 3))     # hair flying out in the twirl
    g.append(blob([(57.6, 53.2), (60.6, 54.0), (63.6, 53.0), (63.6, 50.0), (62.4, 46.6), (58.6, 46.6), (57.2, 49.6)],
                  2))
    g.append(taper([(58.0, 52.6), (54.0, 59.5)], 2.1, 1.85))
    g.append(taper([(54.0, 59.5), (53.4, 67.5), (54.6, 75.2)], 1.85, 1.55))
    g.append(taper([(63.4, 52.6), (68.0, 51.4)], 1.9, 1.6))
    g.append(taper([(68.0, 51.4), (72.4, 53.6), (75.0, 55.8)], 1.6, 1.25))
    g.append(ell(75.6, 56.4, 1.15, 0.7, 35))
    dress = blob([(58.2, 47.4), (62.6, 47.4), (64.4, 44.0), (67.6, 38.4), (72.6, 32.6), (78.4, 28.4), (82.8, 26.6),
                  (80.4, 25.2), (77.6, 25.0), (75.6, 23.2), (72.4, 22.6), (69.6, 20.8), (66.2, 20.6), (62.6, 19.2),
                  (58.4, 19.4), (54.6, 19.6), (51.4, 20.8), (49.0, 22.4), (51.0, 27.0), (53.8, 34.0), (56.2, 41.0),
                  (57.4, 45.0)], 3)
    g.append(dress)
    g.append(ell(56.6, 18.7, 1.9, 0.8))
    return unary_union(g).buffer(0.05).buffer(-0.05)


def cover_art():
    """[(geom, rgb)] in 0..100 cover units, y up. Flat mid-century print: cream sky, a big terracotta sun cut by
    three horizontal gaps, two sage ridges, still navy water with a few terracotta reflection strokes, and the
    couple as one navy silhouette standing on the near shore. Four inks, one focal point."""
    L = []
    frame = box(0, 0, 100, 100)
    L.append((frame, CREAM))
    sx, sy, sr = SUN
    sun = disc(sx, sy, sr)
    for k, (y, h) in enumerate([(46.4, 0.8), (42.6, 1.15), (38.8, 1.5)]):     # print-style gaps low on the sun
        sun = sun.difference(box(-5, y, 105, y + h))
    L.append((sun, TERRA))
    far = Polygon(chaikin([(-2, 27.0), (-2, 36.0), (9, 39.4), (19, 37.2), (30, 42.6), (38, 40.4), (46, 38.0),
                           (60, 36.8), (72, 40.8), (84, 37.4), (94, 39.6), (102, 38.2), (102, 27.0)], 3))
    L.append((far, SAGE))
    near = Polygon(chaikin([(-2, 27.0), (-2, 32.0), (12, 33.6), (24, 31.4), (36, 33.0), (48, 31.6), (60, 31.0),
                            (74, 33.8), (88, 31.6), (102, 32.6), (102, 27.0)], 3))
    L.append((near, SAGE_D))
    L.append((box(-5, -5, 105, 28.6), NAVY))                                     # water
    refl = []                                                                    # the sun on the water
    for i, (y, hw) in enumerate([(26.4, 21.0), (24.4, 16.5), (22.5, 12.0)]):
        off = (-1.6, 1.2, -0.6)[i]
        refl.append(G.rrect(2 * hw, 0.85, 0.42, sx + off - hw, y))
    L.append((unary_union(refl), TERRA))
    edge = chaikin([(-4, 15.0), (14, 17.2), (30, 18.6), (44, 19.6), (58, 19.8), (72, 19.0), (86, 17.4),
                    (104, 15.6)], 3, closed=False)
    L.append((LineString(edge).buffer(0.32, cap_style="flat"), CREAM))                # a thin lit shore line
    L.append((couple(), NAVY))
    return [(g.intersection(frame), col) for g, col in L if g is not None and not g.is_empty]


# ------------------------------------------------------------------ the panel layout (part-local mm)
W, H, RC = 128.0, 157.0, 7.0        # visible panel (above the base top), corner radius
S = 100.0                           # album cover square
CX0, CY0 = -S / 2, H - 9.0 - S      # cover lower-left
COVER_R = 2.5
TAB_W = 64.0
TW = 6.4                            # walnut base thickness
TAB_D = TW - 0.4
C = SLOT_CLEARANCE
BASE_W, BASE_D, BASE_R = 144.0, 46.0, 10.0
CHAR = NAVY
GREY = (112, 118, 134)       # navy at ~60%: the quiet companion line
LIGHT = (206, 204, 198)      # progress track (warm light grey)
WHITE = CREAM
F_HERO, F_QUIET = "display", "clean"     # Fraunces SemiBold + Outfit Regular (open licence)
TEX_PX_MM, PROD_DPI, GLB_PX_MM = 9.0, 600, 5.0
BED = (305.0, 508.0)

TITLE, DATE, PROGRESS, LENGTH = "AT LAST — OUR FIRST DANCE", "06.14.2025", 0.42, "3:02"


def split_title(title):
    """'AT LAST — OUR FIRST DANCE' -> ('At Last', 'OUR FIRST DANCE'). The song is set in title case in the serif,
    the caption in tracked caps in the sans."""
    t = title.strip()
    for sep in (" — ", " – ", " - ", "—", "–"):
        if sep in t:
            song, cap = t.split(sep, 1)
            break
    else:
        song, cap = t, ""
    small = {"a", "an", "and", "the", "of", "to", "in", "on", "at", "for", "my", "me", "you", "by", "or"}
    words = song.strip().lower().split()
    out = []
    for i, w in enumerate(words):
        if i and w in small:
            out.append(w)
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out), cap.strip().upper()


def _secs(s):
    try:
        m, sec = str(s).split(":")
        return int(m) * 60 + int(sec)
    except Exception:
        return 182


def _mmss(n):
    return f"{int(n) // 60}:{int(n) % 60:02d}"


def controls(cy):
    """Quiet transport row centred on y = cy: previous, pause (playing), next. Our own geometry; no shuffle or
    repeat (less clutter, less like any one app)."""
    L = [(disc(0, cy, 5.2), CHAR),
         (unary_union([G.rrect(1.15, 3.9, 0.35, -1.75, cy - 1.95), G.rrect(1.15, 3.9, 0.35, 0.6, cy - 1.95)]), WHITE)]
    for sgn in (-1, 1):
        x = 17.0 * sgn
        tri = Polygon([(x - 1.9 * sgn, cy + 2.3), (x - 1.9 * sgn, cy - 2.3), (x + 1.9 * sgn, cy)]).buffer(0.2)
        bar = G.rrect(0.85, 4.6, 0.3, x + 1.9 * sgn - (0 if sgn > 0 else 0.85), cy - 2.3)
        L.append((unary_union([tri, bar]), CHAR))
    return L


def heart_outline(cx, cy, s, w=0.5):
    h = heart(cx, cy, s)
    return h.difference(h.buffer(-w))


def print_layers(title=TITLE, date=DATE, progress=PROGRESS, heart_on=True, length=LENGTH):
    """[(geom, rgb/rgba)] in panel-local mm (base top at y = 0)."""
    cover = G.rrect(S, S, COVER_R, CX0, CY0)
    L = [(cover, CREAM)]
    for g, c in cover_art():
        g = affinity.translate(affinity.scale(g, S / 100, S / 100, origin=(0, 0)), CX0, CY0)
        L.append((g.intersection(cover), c))
    song, caption = split_title(title)
    tx_max = S - (8.0 if heart_on else 0.0)
    cap = 6.2
    while G.text_width(song, F_HERO, cap) > tx_max and cap > 3.4:
        cap -= 0.05
    yb = CY0 - 6.0 - cap
    L.append((G.text(song, F_HERO, cap, CX0, yb, "left"), CHAR))
    if heart_on:
        L.append((heart_outline(CX0 + S - 3.0, yb + cap * 0.42, 5.6, 0.6), TERRA))
    sub = " · ".join(x for x in (caption, date) if x)
    scap = 2.5
    while G.text_width(sub, F_QUIET, scap) + 0.5 * len(sub) * scap / 2.5 > S and scap > 1.8:
        scap -= 0.05
    L.append((G.text(sub, F_QUIET, scap, CX0, yb - 6.2, "left", tracking=0.5 * scap / 2.5), GREY))
    by = yb - 14.0
    p = max(0.02, min(0.98, float(progress)))
    L.append((G.rrect(S, 0.7, 0.35, CX0, by - 0.35), LIGHT))
    L.append((G.rrect(S * p, 0.7, 0.35, CX0, by - 0.35), CHAR))
    L.append((disc(CX0 + S * p, by, 1.45), CHAR))
    tot = _secs(length)
    L.append((G.text(_mmss(tot * p), F_QUIET, 1.8, CX0, by - 5.0, "left", tracking=0.2), GREY))
    L.append((G.text("-" + _mmss(tot - round(tot * p)), F_QUIET, 1.8, CX0 + S, by - 5.0, "right", tracking=0.2),
              GREY))
    L += controls(by - 11.5)
    return L, cover, cap


def panel_outline():
    body = G.rrect(W, H, RC, -W / 2, 0)
    tab = G.rect(TAB_W, TAB_D + 0.6, -TAB_W / 2, -TAB_D)
    return unary_union([body, tab]).buffer(0)


# ------------------------------------------------------------------ painting (RGBA, alpha layers)
def paint(layers, bounds, px_mm, path=None, ss=1, bg=None, pastes=()):
    """Composite layers into an RGBA image covering bounds; transparent where nothing is printed.
    pastes: [((x0, y0, x1, y1), image_path, clip_geom)] photos pasted (cropped to fill) before the layers that
    follow index `after` - simplified: pasted first, then the layers on top that are not cover art."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = bounds
    k = px_mm * ss
    Wp, Hp = max(2, int(round((x1 - x0) * k))), max(2, int(round((y1 - y0) * k)))
    im = Image.new("RGBA", (Wp, Hp), (255, 255, 255, 0) if bg is None else tuple(bg) + (255,))

    def draw(g, rgba):
        gx0, gy0, gx1, gy1 = g.bounds
        ox, oy = max(0, int((gx0 - x0) * k) - 2), max(0, int((y1 - gy1) * k) - 2)
        mw, mh = min(Wp, int((gx1 - x0) * k) + 3) - ox, min(Hp, int((y1 - gy0) * k) + 3) - oy
        if mw <= 0 or mh <= 0:
            return
        mk = Image.new("L", (mw, mh), 0)
        md = ImageDraw.Draw(mk)
        for p in G.polys(g):
            md.polygon([((x - x0) * k - ox, (y1 - y) * k - oy) for x, y in p.exterior.coords], fill=255)
            for r in p.interiors:
                md.polygon([((x - x0) * k - ox, (y1 - y) * k - oy) for x, y in r.coords], fill=0)
        a = rgba[3] if len(rgba) > 3 else 1.0
        if a < 1.0:
            mk = mk.point(lambda v: int(v * a))
        src = Image.new("RGBA", (mw, mh), tuple(int(v) for v in rgba[:3]) + (0,))
        src.putalpha(mk)
        im.alpha_composite(src, (ox, oy))

    for item in layers:
        if item[0] == "PASTE":
            _, (bx0, by0, bx1, by1), f, clip = item
            from PIL import ImageOps
            ph = Image.open(f).convert("RGBA")
            size = (max(1, int(round((bx1 - bx0) * k))), max(1, int(round((by1 - by0) * k))))
            ph = ImageOps.fit(ph, size)
            mk = Image.new("L", size, 0)
            md = ImageDraw.Draw(mk)
            for p in G.polys(clip):
                md.polygon([((x - bx0) * k, (by1 - y) * k) for x, y in p.exterior.coords], fill=255)
            ph.putalpha(mk)
            im.alpha_composite(ph, (int(round((bx0 - x0) * k)), int(round((y1 - by1) * k))))
            continue
        g, rgba = item
        if g is None or g.is_empty:
            continue
        draw(g, rgba)
    if ss > 1:
        im = im.convert("RGBa").resize((Wp // ss, Hp // ss), Image.LANCZOS).convert("RGBA")
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    return im


def white_mask(im, path=None):
    """Spot-white underlayer from the print's alpha: black = white ink, white = no ink (UV RIP convention)."""
    from PIL import Image
    a = im.getchannel("A").point(lambda v: 0 if v >= 96 else 255)
    m = Image.merge("RGB", (a, a, a))
    if path:
        m.save(path)
    return m


def build_layers(title, date, progress, heart_on, photo, length=LENGTH):
    L, cover, cap = print_layers(title, date, progress, heart_on, length)
    if photo:
        b = cover.bounds
        L = [L[0], ("PASTE", b, photo, cover)] + [it for it in L[1:] if not it[0].within(cover.buffer(0.01))]
    return L, cover, cap


def write_prints(layers, out_dir, tag="panel"):
    """Production print files (600 dpi): colour RGBA (transparent = clear) + spot-white mask."""
    b = panel_outline().bounds
    im = paint(layers, b, PROD_DPI / 25.4, os.path.join(out_dir, f"{tag}_colour_600dpi.png"))
    white_mask(im, os.path.join(out_dir, f"{tag}_white_underlayer_600dpi.png"))
    return im


def write_textures(layers):
    """3D textures: render RGBA + GLB front (alpha floor 0.18 = clear acrylic) + GLB back (white underlayer)."""
    from PIL import Image
    b = panel_outline().bounds
    d = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
    os.makedirs(d, exist_ok=True)
    paint(layers, b, TEX_PX_MM, os.path.join(d, "panel_print.png"), ss=2)
    g = paint(layers, b, GLB_PX_MM, None, ss=2)
    a = g.getchannel("A").point(lambda v: int(46 + v * (255 - 46) / 255))
    rgb = Image.new("RGB", g.size, (226, 240, 238))
    rgb.paste(g.convert("RGB"), (0, 0), g.getchannel("A"))
    front = rgb.copy()
    front.putalpha(a)
    front.save(os.path.join(d, "glb_front.png"), optimize=True)
    back = Image.new("RGB", g.size, (226, 240, 238))
    back.paste(Image.new("RGB", g.size, (236, 236, 234)), (0, 0), g.getchannel("A"))
    back.putalpha(a)
    back.save(os.path.join(d, "glb_back.png"), optimize=True)
    json.dump({"bounds": list(b), "tex": "panel_print.png", "glb_front": "glb_front.png", "glb_back": "glb_back.png"},
              open(os.path.join(d, "print.json"), "w"), indent=1)


def gang_bed(entries, out_dir, tag="bed"):
    """Nest orders' panels (rows, 4 mm gaps) on 12 x 20 in beds: one $50 UV setup per bed (6 panels per bed).
    entries: [(order_id, layers)]. Writes <tag>_<n>_colour/white_600dpi.png + <tag>_<n>_cut.svg."""
    ol = panel_outline()
    b = ol.bounds
    w, h = b[2] - b[0], b[3] - b[1]
    nx, ny = int((BED[0] - 4) // (w + 4)), int((BED[1] - 4) // (h + 4))
    per = max(1, nx * ny)
    beds = [entries[i:i + per] for i in range(0, len(entries), per)]
    os.makedirs(out_dir, exist_ok=True)
    for n, bed in enumerate(beds, 1):
        layers, cuts = [], []
        for j, (oid, L) in enumerate(bed):
            dx = 4 + (j % nx) * (w + 4) - b[0]
            dy = BED[1] - 4 - (j // nx + 1) * (h + 4) + 4 - b[1]
            for it in L:
                if it[0] == "PASTE":
                    _, bb, f, clip = it
                    layers.append(("PASTE", (bb[0] + dx, bb[1] + dy, bb[2] + dx, bb[3] + dy), f,
                                   affinity.translate(clip, dx, dy)))
                else:
                    layers.append((affinity.translate(it[0], dx, dy), it[1]))
            cuts.append((oid, affinity.translate(ol, dx, dy)))
        im = paint(layers, (0, 0, BED[0], BED[1]), PROD_DPI / 25.4, os.path.join(out_dir, f"{tag}_{n}_colour_600dpi.png"))
        white_mask(im, os.path.join(out_dir, f"{tag}_{n}_white_underlayer_600dpi.png"))
        with open(os.path.join(out_dir, f"{tag}_{n}_cut.svg"), "w", encoding="utf-8") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{BED[0]}mm" height="{BED[1]}mm" '
                     f'viewBox="0 0 {BED[0]} {BED[1]}">\n')
            for oid, g in cuts:
                for p in G.polys(g):
                    d = "M" + " L".join(f"{px:.3f},{BED[1] - py:.3f}" for px, py in p.exterior.coords) + " Z"
                    fh.write(f'<path id="{oid}" d="{d}" fill="none" stroke="red" stroke-width="0.1"/>\n')
            fh.write("</svg>\n")
    return len(beds), per


def per_bed():
    b = panel_outline().bounds
    w, h = b[2] - b[0], b[3] - b[1]
    return max(1, int((BED[0] - 4) // (w + 4)) * int((BED[1] - 4) // (h + 4)))


# ------------------------------------------------------------------ parts
def base_part():
    plate = G.rrect(BASE_W, BASE_D, BASE_R, -BASE_W / 2, -BASE_D / 2)
    slot = G.rect(TAB_W + C, 3.0 + C, -(TAB_W + C) / 2, -(3.0 + C) / 2)
    return Part("base", MAT_BASE, plate.difference(slot), poses=[flat(0, 0, 0)],
                note=f"Walnut 6.4 mm (Ponoko), {BASE_W:.0f} x {BASE_D:.0f} mm rounded plate (r {BASE_R:.0f}), "
                     f"{TAB_W + C:.2f} x {3 + C:.2f} mm through-slot centred for the panel tab. No engraving. "
                     f"4 felt pads underneath")


def panel_part(cover, cap):
    ol = panel_outline()
    yb = CY0 - 6.0 - cap - 14.0 - 11.5 - 5.2 - 0.5    # lowest ink: the pause disc
    pr = G.rect(S, CY0 + S - yb, CX0, yb)       # printed region (guide): cover + text + controls
    return Part(PANEL, MAT_PANEL, ol, photo=pr, poses=[upright(0, 1.5, TW)],
                note=f"Clear cast acrylic 3 mm, {W:.0f} x {H:.0f} mm visible + {TAB_W:.0f} x {TAB_D:.1f} mm tab, "
                     f"r {RC:.0f} corners. UV printed on the FRONT: spot-white underlayer under all ink, then colour "
                     f"(panel_colour_600dpi.png + panel_white_underlayer_600dpi.png). {S:.0f} mm square cover, "
                     f"title {cap:.1f} mm caps. Unprinted acrylic stays clear")


# ------------------------------------------------------------------ cost
FELT_COST, BOX_COST = 0.60, 3.50
MARKET = ("custom 'our song' / album-cover acrylic plaques with a music-player bar sell for about $29-59 on Etsy "
          "(most $35-49 at ~5x7 in; wood-base versions sit at the upper end)")
PRICE = 49

TOUCH = [
    ("Customer uploads 1 photo (any size, cropped square automatically) + types title and date; run `--csv`, "
     "email the proof", "Andrew", "~3 min per order; an order form with a live preview would remove it"),
    ("UV print the week's ganged bed (6 panels per 12 x 20 in clear sheet: white underlayer + colour), then cut the "
     "outlines registered to the print", "Pololu", "bed_N_colour/white_600dpi.png + bed_N_cut.svg from the batch"),
    ("Cut the walnut base (same file every order, no personalisation)", "Ponoko",
     "Order in stock batches of 20+; no per-order file"),
    ("Felt pads", "Hardware supplier", "Drop-shipped to the packer"),
    ("Peel the back film, push the tab into the slot", "Customer", "No glue, no tools"),
]


def uv_cost(parts):
    sq = sum(p.photo.area for p in parts if p.material == MAT_PANEL) / 92903.04
    nb = per_bed()
    return sq * costing.UV_SQFT + costing.UV_SETUP / nb, sq, nb


def notes_head(title, date, cap, sq, nb, photo):
    return f"""Round 15 kit #200, built from the WRITTEN concept (no concept image, no Codex). Two parts on purpose: the market for "our song" plaques is $29-59, so the kit is one printed clear panel in one plain walnut base.

**Design.** A {W:.0f} x {H:.0f} mm clear acrylic panel (5 x 6.2 in, the common Etsy size) stands in a {BASE_W:.0f} x {BASE_D:.0f} x 6.4 mm walnut base. The print reads like a music player: a {S:.0f} mm square "album cover" (the couple's photo; it reads across a room), the song set in title case in Fraunces SemiBold ({cap:.1f} mm caps) with a thin terracotta outline heart, the caption and date "{date}" as one tracked-caps line in Outfit Regular (navy at 60%), a hairline progress bar with a small knob at {PROGRESS:.0%} and elapsed / remaining times from the song LENGTH, and a quiet previous / pause / next row drawn as our own geometry. Two typefaces, ink navy #1F2A44 + terracotta #C46A4A only. No streaming-service logos, scan codes, brand fonts or layouts (trade dress); no shuffle / repeat icons (round 15 polish: less clutter, less like any one app).

**White underlayer.** Clear acrylic + colour ink alone is see-through (a ghostly photo). The print file is two layers: `panel_white_underlayer_600dpi.png` (spot white, exactly under all ink, black = ink) printed first, then `panel_colour_600dpi.png` (RGBA, transparent = no ink). So the photo, text and controls are solid and opaque; everything else, the {(W - S) / 2:.0f} mm margins and the gaps between the lines, stays crystal clear, and the nightstand shows through round the edge. Printed on the FRONT face (no mirroring). Option for a test: reverse (second-surface) print on the back, mirrored, colour first then white: glossier and scratch-proof; ask Pololu.

**Placeholder photo (render + proof).** Hand-drawn album cover {"(this order uses the customer's photo)" if photo else ""} in a flat four-ink mid-century screen-print manner (cream, terracotta, sage, ink navy; no gradients, glows or filler): the couple dancing as one navy silhouette in front of a big terracotta sun cut by three horizontal print gaps, two sage ridges, still navy water with three terracotta reflection strokes, a thin cream shore line. Drawn in shapely (Chaikin splines, tapered strokes). The real product prints the customer's photo, cropped square automatically.

**Vendor split.** Pololu: the panel (clear acrylic, UV print white + colour, registered cut). Ponoko: the walnut base (Pololu has no walnut); it carries NO personalisation, so it is a stock part bought 20+ at a time. Felt pads drop-shipped. No coloured acrylic.

**UV print + ganging.** {sq:.2f} sq ft printed per panel; {nb} panels fit one 12 x 20 in clear sheet, so the $50 UV setup is spread over {nb} orders (`--csv` writes the ganged beds). A lone rush order carries the whole $50 and loses money: batch weekly.

**Needs a test.** Pololu white-underlayer opacity on clear (one or two white passes), print-to-cut registration (the cover sits {(W - S) / 2:.0f} mm in from the edge, so ~1 mm drift is invisible), tab fit of 3 mm acrylic in the {3 + C:.2f} mm walnut slot (a {H:.0f} mm panel in a 6.4 mm deep slot: check it stands without wobble; if it rocks, Ponoko 6.4 + a glued 3.2 walnut under-layer gives 9.6 mm of slot)."""


def build(title=TITLE, date=DATE, progress=PROGRESS, heart_on=True, photo=None, price=PRICE, write=True,
          prod_dir=None, length=LENGTH):
    layers, cover, cap = build_layers(title, date, progress, heart_on, photo, length)
    parts = [base_part(), panel_part(cover, cap)]
    pdir = prod_dir or os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")
    os.makedirs(pdir, exist_ok=True)
    write_prints(layers, pdir)
    if write:
        write_textures(layers)
    Ht = H + TW
    summary = (f"\"Our song\" plaque \"{title}\", {BASE_W:.0f} x {BASE_D:.0f} x {Ht:.0f} mm ({BASE_W / 25.4:.1f} x "
               f"{BASE_D / 25.4:.1f} x {Ht / 25.4:.1f} in). A clear acrylic panel UV printed like a music player: "
               f"the couple's photo as a {S:.0f} mm square album cover, the song title, the date {date}, a progress "
               f"bar and player controls, over a white underlayer so the print is solid while the rest of the "
               f"acrylic stays clear. It stands in a slotted solid-walnut base.")
    assembly = [
        "Stick the 4 felt pads under the walnut base, one near each corner.",
        "Peel the protective film off the back of the acrylic panel (the printed front has no film).",
        "Hold the panel by its edges and push the tab under it straight down into the slot until the panel's "
        "bottom edge sits flat on the walnut. The print faces front.",
        "Dust with a dry microfibre cloth (no glass cleaner: alcohol and ammonia craze acrylic); keep out of "
        "strong direct sun so the print stays bright.",
    ]
    prod = Product(SLUG, "Our Song Plaque", price, "wedding", summary, parts, camera="front_3q", priority=1,
                   hardware=["4 x self-adhesive felt pads 12 mm x 3 mm (under the base)"], assembly=assembly,
                   sample_text=f"{title} / {date}",
                   personalization=(
                       "TITLE (line 1, the song or 'SONG — CAPTION', up to ~28 characters, shrinks to fit), DATE "
                       "(line 2, any short text), PHOTO (1 photo, any size, cropped square automatically; a couple "
                       "photo, a wedding photo, a first-dance shot), PROGRESS (where the knob sits, 0-1), HEART "
                       "yes/no. CSV batch: python kit_our_song_plaque.py --csv orders.csv"))
    uvc, sq, nb = uv_cost(parts)
    prod._hw_cost = FELT_COST + uvc
    hw_note = (f"(felt ${FELT_COST:.2f}; UV print {sq:.2f} sq ft x ${costing.UV_SQFT:.0f} = "
               f"${sq * costing.UV_SQFT:.2f}; UV setup ${costing.UV_SETUP:.0f} / {nb} panels per ganged bed) ")
    prod = XA.finish(prod, price, notes_head(title, date, cap, sq, nb, photo), TOUCH, box=BOX_COST, market=MARKET,
                     hw_note=hw_note)
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += (f"\n**Price.** ${price} (market $29-59); 50% at batch 10 needs ${p50:.0f}. The walnut base "
                           f"is the biggest cost after the UV setup share.\n")
    prod._p50, prod._layers = p50, layers
    return prod


@product
def our_song_plaque():
    return build()


# ------------------------------------------------------------------ CSV batch
def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man, gang = [], []
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        title = (r.get("title") or TITLE).upper()
        date = r.get("date") or DATE
        photo = r.get("photo") or None
        if photo and not os.path.isabs(photo):
            photo = os.path.join(os.path.dirname(os.path.abspath(path)), photo)
        rec = {"row": i, "order_id": oid, "title": title, "date": date, "photo": photo or "", "status": ""}
        try:
            if photo and not os.path.exists(photo):
                raise FileNotFoundError(photo)
            d = os.path.join(out, f"{oid}_{R.tag(title)[:24]}")
            prod = build(title, date, float(r.get("progress") or PROGRESS),
                         (r.get("heart") or "yes").lower() not in ("no", "n", "false", "0"), photo,
                         write=False, prod_dir=d, length=r.get("length") or LENGTH)
            for p in prod.parts:
                R.write_part_files(p, d, p.name, f"{SLUG} - {p.name} - {title} - {model.MATERIALS[p.material]['label']}")
            gang.append((oid, prod._layers))
            rec["status"] = "OK"
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:60]:8} {oid} {title} {date}")
    beds, per = gang_bed(gang, os.path.join(out, "uv_beds")) if gang else (0, per_bed())
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print(f"-> {out}  ({beds} UV bed layout(s), {per} panels per bed)")
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Our song plaque: per-order cut + print files")
    ap.add_argument("--csv", help="columns order_id, title, date, photo, progress, heart, length")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--proof", help="write a flat proof PNG of the print (grey check = clear acrylic)")
    ap.add_argument("--cost", action="store_true", help="cost + margin")
    a = ap.parse_args()
    tmp = os.path.join(os.environ.get("TEMP", "."), "osp_tmp")
    if a.proof:
        from PIL import Image
        L, _, _ = build_layers(TITLE, DATE, PROGRESS, True, None)
        b = panel_outline().buffer(4).bounds
        im = paint(L, b, 8, None, ss=2)
        bg = Image.new("RGBA", im.size, (236, 236, 236, 255))
        from PIL import ImageDraw
        dr = ImageDraw.Draw(bg)
        for yy in range(0, im.size[1], 24):
            for xx in range(0, im.size[0], 24):
                if (xx // 24 + yy // 24) % 2:
                    dr.rectangle([xx, yy, xx + 23, yy + 23], fill=(214, 214, 214, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(a.proof)
        print(a.proof)
    elif a.cost:
        p = build(write=False, prod_dir=tmp)
        print(p.price, f"margin {p._margin10 * 100:.1f}%  cost ${p._cost10:.2f}  50% at ${p._p50:.0f}  "
              f"{per_bed()} per bed")
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    else:
        ap.print_help()
