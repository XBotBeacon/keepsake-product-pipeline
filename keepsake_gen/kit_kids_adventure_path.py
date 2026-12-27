"""Round 15 kit (#188): a children's path game, "kids-adventure-path".

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 188 (built from the written concept; no picture):
  a UV-printed birch board shows a winding path through illustrated landmarks from the child's own life
  ("MIA'S HOUSE", "SUNNYSIDE SCHOOL", "GRANDPA'S FARM", "THE BIG PARK"), with 4 chunky star pawns and a spinner.

2026-10-30 polish pass (Andrew: "looks AI"): Scandinavian wooden-toy / picture-book look. Flat matte shapes in one
palette (coral, marigold, leaf, sky, blush + ink navy), bare birch grain showing between them (partial-coverage
print, transparent = no ink), Fraunces + Outfit type, no outlines / gloss / pills / flowers. All parts birch, Pololu
only (the Ponoko acrylic stars and arrow became UV-printed birch). Pre-polish: _replaced/kit_kids_adventure_path_pre_polish.py

  board    406 x 292 mm (16 x 11.5 in) Baltic birch 3 mm, UV printed (partial coverage), corners R 22. A cream
           path of 27 flat coloured stones (6 colours) winds from START to FINISH past 4 landmarks.
  spinner  3 mm birch dial (130 mm, printed 6 flat wedges) glued on a 60 mm birch pedestal disc (customer glues), a
           3 mm birch arrow printed ink navy, on a 3/16 in aluminium Chicago screw (3/8 in post, thread-locking
           patch) with 3 nylon washers. The stack is shorter than the post, so the arrow spins freely.
  pawns    4 stars, 54 mm, rounded points, 3 mm birch printed both faces (coral, marigold, sky, leaf; fixed run),
           each in a 34 mm round birch 6 mm foot (tab push fit).

Rules (printed on the box card): spin, move your star to the NEXT stone of that colour; a stone with a cream
star means spin again; first star to FINISH wins. Colour matching, no counting or reading: ages 3+.

Personalisation (parameters): PLACES = 4 x (name, picture) in path order (first = START, last = FINISH),
picture from PICTURES (house, school, farm, park, beach, icecream, zoo, library). CSV batch:
    python kit_kids_adventure_path.py --csv orders.csv [--name batch-name]
columns: place_1..place_4 (blank = default), pic_1..pic_4 (blank = default), order_id.

Blender (prints with birch showing through + playroom rug + preview + GLB), after run_kits:
    blender -b --factory-startup --python blender_build.py -- --no-render kids-adventure-path
    blender -b --factory-startup --python kit_kids_adventure_path.py -- --samples 64 --view Standard -1.6 kids-adventure-path

World: board flat on the rug, x right, y back, z up, mm; board centred on the origin.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "kids-adventure-path"


# ====================================================================== Blender side
def _blender_main():
    """Planar UV prints that MIX with the real birch grain (transparent print pixels = bare birch), birch edges,
    pawns printed on both faces, a wool felt playmat on an oak floor, a parent's off-axis look down."""
    import bpy
    import json
    from mathutils import Vector
    import fixkit_post as FP
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        meta = json.load(open(FP._meta_path(slug), encoding="utf-8"))
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        birch = None
        for o in objs:
            if o.get("material", "").startswith("birch") and o.material_slots and o.material_slots[0].material \
                    and not o.material_slots[0].material.name.startswith("photo"):
                birch = birch or o.material_slots[0].material
        if birch is None:
            birch = BB.wood("birch_k", (0.88, 0.76, 0.58), (0.74, 0.60, 0.42), scale=1.3, rough=0.6)
        uvm, prints, done = {}, [], set()
        for o in objs:
            base = o.name.split(".")[0]
            info = meta.get("uv", {}).get(base)
            if info is None:
                continue
            me = o.data
            if me.name not in done:
                done.add(me.name)
                x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
                while me.uv_layers:
                    me.uv_layers.remove(me.uv_layers[0])
                uv = me.uv_layers.new(name="UVMap")
                for li, loop in enumerate(me.loops):
                    co = me.vertices[loop.vertex_index].co
                    uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
            if base not in uvm:
                m = birch.copy()
                m.name = f"uvprint_{base}"
                nt = m.node_tree
                b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
                grain = b.inputs["Base Color"].links[0].from_socket
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
                tex.image.alpha_mode = "STRAIGHT"
                gam = nt.nodes.new("ShaderNodeGamma")
                gam.inputs["Gamma"].default_value = 1.08
                nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                s_in = {s.identifier: s for s in mix.inputs}
                s_out = {s.identifier: s for s in mix.outputs}
                nt.links.new(tex.outputs["Alpha"], s_in["Factor_Float"])
                nt.links.new(grain, s_in["A_Color"])
                nt.links.new(gam.outputs["Color"], s_in["B_Color"])
                nt.links.new(s_out["Result_Color"], b.inputs["Base Color"])
                b.inputs["Roughness"].default_value = 0.62          # matte UV ink on wood
                b.inputs["Coat Weight"].default_value = 0.0
                m.diffuse_color = (0.75, 0.66, 0.52, 1)
                uvm[base] = m
                prints.append((nt, tex, b))
            if o.material_slots:
                o.material_slots[0].material = uvm[base]
            else:
                o.data.materials.append(uvm[base])
            if len(o.material_slots) < 2:
                o.data.materials.append(birch)
            else:
                o.material_slots[1].material = birch
            both = info.get("both", False)
            for poly in me.polygons:
                top = poly.normal.z > 0.9 or (both and poly.normal.z < -0.9)
                poly.material_index = 0 if top else 1
        # ---- playroom: oak floor + a round oatmeal wool felt playmat instead of the studio sweep
        bd = bpy.data.objects.get("_backdrop")
        if bd is not None:
            bpy.data.objects.remove(bd)
        import bmesh
        z0 = root.location.z

        def slab(name, verts_fn, mat):
            bm = bmesh.new()
            verts_fn(bm)
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(name, me)
            bpy.context.scene.collection.objects.link(ob)
            ob.data.materials.append(mat)
            return ob

        def floor(bm):
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector((4.0, 4.0, 0.02)), verts=bm.verts)
            bmesh.ops.translate(bm, vec=Vector((0, 0.6, z0 - 0.012 - 0.010)), verts=bm.verts)

        def rug(bm):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=160, radius1=0.70, radius2=0.70, depth=0.010)
            bmesh.ops.translate(bm, vec=Vector((0.04, 0.12, z0 - 0.005 - 0.0002)), verts=bm.verts)

        slab("_floor", floor, BB.wood("floor_oak", (0.50, 0.33, 0.19), (0.32, 0.20, 0.10), scale=1.6, rough=0.55))
        rm = bpy.data.materials.new("wool_felt")
        rm.use_nodes = True
        nt = rm.node_tree
        b = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 260.0
        nz.inputs["Detail"].default_value = 8.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        els = cr.color_ramp.elements
        els[0].position, els[0].color = 0.35, (0.56, 0.47, 0.36, 1)
        els[1].position, els[1].color = 0.70, (0.66, 0.57, 0.45, 1)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.15
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        b.inputs["Roughness"].default_value = 1.0
        if "Sheen Weight" in b.inputs:
            b.inputs["Sheen Weight"].default_value = 0.4
        rm.diffuse_color = (0.55, 0.52, 0.46, 1)
        slab("_rug", rug, rm)
        # ---- camera: a parent's look down at the game on the mat, slightly off-axis
        sc = bpy.context.scene
        cam = sc.camera
        tgt = Vector((0.075, 0.0, z0))
        az, el, dist = math.radians(-16), math.radians(52), 0.92
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 50
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        for nt_, tex, b_ in prints:          # GLB: print colours straight from the texture (birch tone under no-ink)
            nt_.links.new(tex.outputs["Color"], b_.inputs["Base Color"])
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {len(uvm)} printed parts, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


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
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_home as HM  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import T  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ materials
# 2026-10-30 polish: ONE vendor (Pololu). Every part is birch; the colour is matte UV print with bare birch
# left showing between the shapes (transparent pixels in the print PNG = no ink). The glossy Ponoko acrylic
# stars and arrow are gone: the pawns are birch stars printed on both faces, like a wooden toy.
BOARD_MAT, PRINT3, PRINT6 = "birch_3_uv", "birch_3_uv", "birch_6_uv"
model.MATERIALS.setdefault(PRINT3, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed (Pololu)", render="birch", laser=True))
model.MATERIALS.setdefault(PRINT6, dict(
    t=6.0, label="Baltic birch ply 6 mm, UV colour printed both faces (Pololu)", render="birch", laser=True))
R.RATE_ALIAS.setdefault(PRINT3, "birch_3")
R.RATE_ALIAS.setdefault(PRINT6, "birch_6")

# ------------------------------------------------------------------ personalisation
PLACES = [("MIA'S HOUSE", "house"), ("SUNNYSIDE SCHOOL", "school"), ("GRANDPA'S FARM", "farm"),
          ("THE BIG PARK", "park")]

# ------------------------------------------------------------------ sizes (mm)
W, H = 406.0, 292.0             # 16 x 11.5 in: 6 boards per 24 x 48 in UV bed
BOARD_R = 22.0
STONE_R = 14.0                  # 28 mm stepping stones
N_STONES = 27
DIAL_R = 65.0                   # spinner dial 130 mm
FOOT_R = 17.0                   # 34 mm pawn foot (> 31.7 mm small-parts cylinder)
STAR_R, STAR_RI, STAR_ROUND = 27.0, 13.5, 3.0     # pawn star 54 mm tip circle, points rounded R 3
TAB_W, TAB_D = 12.0, 5.5
SCREW_HOLE, ARROW_HOLE, HEAD_HOLE = 5.0, 5.6, 12.0   # 3/16 in (4.76 mm) Chicago screw barrel, ~10 mm head
tB6, tB3 = T("birch_6"), T("birch_3")
tP = tB3                        # pawn thickness (3 mm birch, as thick as the old acrylic)
SPIN_FOOT_R = 30.0              # 60 mm pedestal disc under the dial (holds the screw head)

# ------------------------------------------------------------------ palette (sRGB)
# Five soft brights + ink navy, nothing else. "birch" is only the RGB under transparent pixels (no ink).
C = dict(
    birch=(222, 196, 156), ink=(31, 42, 68), cream=(246, 238, 222),
    coral=(222, 106, 82), marigold=(236, 176, 62), leaf=(110, 156, 104), sky=(104, 156, 204),
    blush=(236, 168, 162),
    leaf_dk=(74, 116, 84), sage_pale=(200, 212, 180), sky_pale=(176, 206, 224))
STONES = ["coral", "marigold", "leaf", "sky", "blush", "ink"]
STAR_STONES = (6, 15, 22)       # spin-again stones (index along the path)
FONT_PLACE, FONT_SMALL = "display", "clean_bold"     # Fraunces SemiBold + Outfit SemiBold, nothing else


# ------------------------------------------------------------------ small helpers
def stroke(pts, w, smooth=False):
    if smooth:
        pts = HM.open_spline(pts, 10)
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=8)


def soft(g, r=1.2):
    """Round every corner (wooden-toy look)."""
    return g.buffer(-r, quad_segs=6).buffer(2 * r, quad_segs=6).buffer(-r, quad_segs=6)


def P(*pts):
    return Polygon(pts)


def circ(x, y, r):
    return G.circle(x, y, r, 48)


def rounded_star(cx, cy, ro, ri, rr, rot=90):
    s = G.star(cx, cy, ro + rr * 1.6, ri, rot=rot)
    return s.buffer(-rr, quad_segs=10).buffer(rr, quad_segs=10)


def small_caps(s, cap, cx, y, max_w=None, tracking=0.7):
    """Outfit SemiBold tracked caps (baseline y)."""
    return G.text(s.upper(), FONT_SMALL, cap, cx, y, "center", tracking, max_w)


def nice_case(name):
    """MIA'S HOUSE -> Mia's House (Fraunces reads best in title case)."""
    import string
    return string.capwords(name.lower())


def paint_rgba(outline, layers, px_mm, path):
    """Like fixkit_post._paint, but unprinted pixels are TRANSPARENT (= bare birch, no ink). Their RGB is a
    birch tone so the GLB (which ignores alpha) still shows a believable board."""
    from PIL import Image, ImageDraw
    from geom import polys
    x0, y0, x1, y1 = outline.bounds
    w, h = max(2, int(round((x1 - x0) * px_mm))), max(2, int(round((y1 - y0) * px_mm)))
    im = Image.new("RGBA", (w, h), (*C["birch"], 0))

    def xy(c):
        return [((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in c]

    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        mk = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mk)
        for p in polys(g):
            md.polygon(xy(p.exterior.coords), fill=255)
            for r in p.interiors:
                md.polygon(xy(r.coords), fill=0)
        im.paste(Image.new("RGBA", (w, h), (*[int(v) for v in rgb], 255)), (0, 0), mk)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))


def uv_print(part, outline, layers, tex_px_mm=6.0, both=False):
    """fixkit_post.uv_print with transparency; both=True: the same print on both faces (pawns)."""
    root = fixkit_post.ROOT
    paint_rgba(outline, layers, tex_px_mm, os.path.join(root, "05_3D_Models", SLUG, "uv", f"{part}.png"))
    paint_rgba(outline, layers, 600 / 25.4, os.path.join(root, "06_Production_Files", SLUG, "uv_print",
                                                          f"{part}_600dpi.png"))
    meta = fixkit_post._load(SLUG)
    meta["uv"][part] = {"file": f"{part}.png", "bounds": list(outline.bounds), "trans": 0.0, "both": both}
    fixkit_post._save(SLUG, meta)


class Art:
    """A picture = list of (geometry, rgb) painted in order. Flat shapes, no outlines, no sticker halo."""

    def __init__(self):
        self.items = []

    def add(self, g, col):
        if g is not None and not g.is_empty:
            self.items.append((g, C[col] if isinstance(col, str) else tuple(col)))
        return self

    def silhouette(self):
        return unary_union([g for g, _ in self.items])

    def placed(self, cx, by, s=1.0):
        return [(affinity.translate(affinity.scale(g, s, s, origin=(0, 0)), cx, by), col) for g, col in self.items]


def ground(a, w):
    """A soft pale-sage patch the building stands on (anchors it on the bare birch)."""
    a.add(G.ellipse(0, 1.5, w / 2, 6.0, 64), "sage_pale")


# ------------------------------------------------------------------ landmark pictures (base centre at 0, 0; ~80 mm wide)
# One manner for all: flat matte shapes, 2-3 palette colours each, ink only for doors and small details.
def pic_house():
    a = Art()
    ground(a, 84)
    a.add(G.rrect(8, 18, 1.0, 13, 40), "ink")                                   # chimney
    a.add(G.rrect(56, 38, 1.5, -28, 0), "blush")
    a.add(soft(P((-36, 35), (36, 35), (0, 66)), 2.0), "coral")
    a.add(circ(0, 47, 4.5), "cream")
    for x0 in (-22, 11):
        a.add(G.rrect(11, 11, 1.0, x0, 15), "cream")
    a.add(G.rrect(12, 22, 6.0, -6, 0), "ink")
    a.add(box(-6, 0, 6, 6), "ink")
    return a


def pic_school():
    a = Art()
    ground(a, 104)
    a.add(stroke([(34, 34), (34, 62)], 1.8), "ink")                             # flag pole
    a.add(P((35, 62), (47, 58), (35, 54)), "coral")
    a.add(G.rrect(86, 34, 1.5, -43, 0), "marigold")
    a.add(G.rrect(28, 52, 1.5, -14, 0), "marigold")
    a.add(soft(P((-19, 50), (19, 50), (0, 70)), 1.6), "coral")
    a.add(circ(0, 40, 6.0), "cream")
    a.add(stroke([(0, 40), (0, 44.2)], 1.4), "ink")
    a.add(stroke([(0, 40), (3.0, 40)], 1.4), "ink")
    for x0 in (-37, -25, 15, 27):
        a.add(G.rrect(10, 12, 1.0, x0, 13), "cream")
    a.add(G.rrect(16, 22, 8.0, -8, 0), "ink")
    a.add(box(-8, 0, 8, 8), "ink")
    return a


def pic_farm():
    a = Art()
    ground(a, 108)
    a.add(G.rrect(15, 44, 2.0, 30, 0), "cream")                                # silo
    a.add(circ(37.5, 44, 7.5).intersection(box(20, 44, 60, 60)), "ink")
    barn = soft(P((-27, 0), (27, 0), (27, 31), (17, 46), (0, 54), (-17, 46), (-27, 31)), 1.5)
    a.add(barn, "coral")
    a.add(G.rrect(10, 9, 1.0, -5, 34), "cream")
    door = box(-10, 0, 10, 23)
    a.add(door, "cream")
    a.add(stroke([(-10, 0), (10, 23)], 2.4).intersection(door), "coral")
    a.add(stroke([(-10, 23), (10, 0)], 2.4).intersection(door), "coral")
    for x in (-50, -42, -34):                                                    # little fence
        a.add(G.rrect(3.0, 13, 1.0, x - 1.5, 0), "ink")
    a.add(box(-52, 7, -32, 9), "ink")
    return a


def tree_round(a, x, y, h, col="leaf"):
    a.add(stroke([(x, y), (x, y + h * 0.5)], max(1.8, h * 0.07)), "ink")
    a.add(G.ellipse(x, y + h * 0.62, h * 0.24, h * 0.38, 48), col)
    return a


def tree_fir(a, x, y, h, col="leaf_dk"):
    a.add(stroke([(x, y), (x, y + h * 0.3)], max(1.8, h * 0.07)), "ink")
    a.add(soft(P((x - h * 0.27, y + h * 0.18), (x + h * 0.27, y + h * 0.18), (x, y + h)), 1.4), col)
    return a


def pic_park():
    a = Art()
    ground(a, 104)
    tree_round(a, -34, 0, 44)
    tree_fir(a, -18, 0, 34)
    for x in (-2, 6):                                                            # slide ladder
        a.add(stroke([(x, 0), (x, 32)], 2.2), "sky")
    for y in (8, 16, 24):
        a.add(stroke([(-2, y), (6, y)], 1.8), "sky")
    a.add(stroke([(7, 32), (22, 20), (32, 5), (44, 2)], 5.5, smooth=True), "marigold")
    a.add(stroke([(18, 0), (26, 30), (34, 0)], 2.0).union(stroke([(26, 30), (44, 30)], 2.0)), "ink")
    a.add(stroke([(40, 30), (40, 15)], 1.2), "ink")
    a.add(G.rrect(8, 2.6, 1.0, 36, 13), "coral")
    return a


def pic_beach():
    a = Art()
    a.add(circ(30, 46, 9), "marigold")
    a.add(G.rrect(100, 12, 6, -50, -2), "sage_pale")
    for y in (14, 20):
        pts = [(-46 + 92 * i / 30, y + 1.5 * math.sin(i / 30 * 6 * math.pi)) for i in range(31)]
        a.add(stroke(pts, 2.6), "sky")
    a.add(stroke([(-12, 2), (-6, 48)], 2.0), "ink")
    um = circ(-6, 46, 24).intersection(box(-40, 46, 30, 80))
    a.add(um, "coral")
    for k in (-1, 1):
        a.add(P((-6, 46), (-6 + 26 * math.cos(math.radians(90 + k * 30 - 9)), 46 + 26 * math.sin(math.radians(90 + k * 30 - 9))),
                (-6 + 26 * math.cos(math.radians(90 + k * 30 + 9)), 46 + 26 * math.sin(math.radians(90 + k * 30 + 9))))
              .intersection(um), "cream")
    a.add(G.rrect(14, 10, 2, 20, 0), "sky")
    return a


def pic_icecream():
    a = Art()
    ground(a, 82)
    a.add(G.rrect(66, 34, 1.5, -33, 0), "cream")
    for k in range(-3, 4):
        a.add(box(k * 10 - 5, 30, k * 10 + 5, 40), "coral" if k % 2 == 0 else "blush")
    a.add(G.rrect(20, 14, 1.0, -26, 10), "sky")
    a.add(G.rrect(12, 22, 6.0, 10, 0), "ink")
    a.add(box(10, 0, 22, 6), "ink")
    a.add(P((-6, 41), (6, 41), (0, 52)), "marigold")
    a.add(circ(0, 55, 7.0), "blush")
    return a


def pic_zoo():
    a = Art()
    ground(a, 94)
    for x in range(-38, 40, 8):
        a.add(G.rrect(3, 30, 1.4, x - 1.5, 0), "ink")
    a.add(box(-40, 10, 40, 12.5), "ink")
    a.add(G.rrect(52, 12, 6, -26, 34), "leaf")
    a.add(small_caps("ZOO", 6.0, 0, 37.0, tracking=1.0), "cream")
    a.add(stroke([(28, 24), (30, 56)], 5), "marigold")                            # giraffe peeking
    a.add(G.ellipse(33, 58, 6, 4, 24, angle=-10), "marigold")
    a.add(circ(34.5, 59, 1.0), "ink")
    return a


def pic_library():
    a = Art()
    ground(a, 96)
    a.add(G.rrect(84, 32, 1.5, -42, 0), "sky")
    a.add(soft(P((-46, 32), (46, 32), (0, 52)), 1.6), "ink")
    for x in (-32, -18, 18, 32):
        a.add(G.rrect(5, 28, 1.2, x - 2.5, 0), "cream")
    a.add(G.rrect(16, 22, 8.0, -8, 0), "ink")
    a.add(box(-8, 0, 8, 8), "ink")
    a.add(P((-9, 36), (0, 38), (0, 45), (-9, 43)), "cream")
    a.add(P((9, 36), (0, 38), (0, 45), (9, 43)), "cream")
    return a


PICTURES = {"house": pic_house, "school": pic_school, "farm": pic_farm, "park": pic_park, "beach": pic_beach,
            "icecream": pic_icecream, "zoo": pic_zoo, "library": pic_library}


# ------------------------------------------------------------------ board layout
# landmark slots in path order: (picture base centre x, base y, scale), label centre (x, y)
SLOTS = [((62, 44, 0.8), (62, 26)), ((176, 68, 0.7), (262, 92)),
         ((66, 229, 0.8), (66, 213)), ((348, 214, 0.82), (346, 197))]
POND = (250, 196)
PATH_PTS = [(128, 36), (190, 30), (260, 32), (322, 38), (364, 62), (370, 104), (340, 140), (280, 150), (210, 148),
            (140, 140), (80, 136), (56, 154), (80, 172), (140, 182), (166, 212), (196, 244), (246, 256), (286, 250)]
PATH_HALF = 19.0                # cream path band 38 mm wide


def path_line():
    return LineString(HM.open_spline(PATH_PTS, 16))


def stone_centres(n=N_STONES):
    ln = path_line()
    L = ln.length
    return [(ln.interpolate(L * i / (n - 1)).x, ln.interpolate(L * i / (n - 1)).y) for i in range(n)]


def label(name, cx, cy, max_w=100.0):
    """Place name set straight on the birch in Fraunces, ink navy, no banner. 1 or 2 lines, 7 mm caps."""
    cap = 7.0
    text = nice_case(name)
    lines = [text]
    if G.text_width(text, FONT_PLACE, cap) > max_w:
        words = text.split()
        best = None
        for k in range(1, len(words)):
            a, b = " ".join(words[:k]), " ".join(words[k:])
            w = max(G.text_width(a, FONT_PLACE, cap), G.text_width(b, FONT_PLACE, cap))
            if best is None or w < best[0]:
                best = (w, [a, b])
        if best:
            lines = best[1]
    out, fits = [], 1.0
    for i, ln in enumerate(lines):
        y = cy - cap / 2 + (len(lines) - 1) * (cap + 3.0) / 2 - i * (cap + 3.0)
        out.append((G.text(ln, FONT_PLACE, cap, cx, y, "center", 0.15, max_w), C["ink"]))
        fits = min(fits, max_w / max(1e-6, G.text_width(ln, FONT_PLACE, cap)))
    return out, min(1.0, fits)


def board_layers(places=PLACES):
    """Board print (board-local mm, lower-left at 0, 0). Returns (layers, min text fit, stone centres).
    Partial coverage: the birch stays bare except for the path, the pond, the landmarks and a few trees."""
    lay = []
    inner = G.rrect(W - 24, H - 24, BOARD_R - 12, 12, 12)
    stones = stone_centres()
    road = path_line().buffer(PATH_HALF, quad_segs=12)
    px_, py_ = POND
    pond = G.ellipse(px_, py_, 30, 13, 64)
    lay.append((pond, C["sky_pale"]))
    for dx, dy, w in ((-10, 2, 14), (9, -4, 10)):                                # two ripples
        lay.append((stroke([(px_ + dx - w / 2, py_ + dy), (px_ + dx, py_ + dy + 1.4), (px_ + dx + w / 2, py_ + dy)],
                           1.6, smooth=True), C["cream"]))
    lay.append((road, C["cream"]))
    # landmarks + names
    fits, marks, taken = [], [], [road.buffer(5.0), pond.buffer(6.0)]
    for (name, pic), ((px, py, s), (lx, ly)) in zip(places, SLOTS):
        art = PICTURES[pic]()
        top = art.silhouette().bounds[3]
        s = min(s, (H - 14.0 - py) / top)                # tall pictures (beach umbrella) stay on the board
        items = art.placed(px, py, s)
        marks += items
        taken.append(unary_union([g for g, _ in items]).buffer(5.0))
        items, f = label(name, lx, ly)
        marks += items
        taken.append(unary_union([g for g, _ in items]).envelope.buffer(4.0))
        fits.append(f)
    # a few trees in small groves (fixed seed): flat round + fir trees, no scattered flowers or grass tufts
    rng = random.Random(188)
    free = inner.difference(unary_union(taken))
    trees, placed = Art(), []
    groves = 0
    for _ in range(4000):
        if groves >= 4:
            break
        x, y = rng.uniform(24, W - 24), rng.uniform(18, H - 40)
        group = [(x, y, 30, "round"), (x + 13, y - 4, 22, "fir"), (x - 12, y - 2, 20, "fir")]
        fps = [box(gx - 9, gy - 2, gx + 9, gy + gh + 1) for gx, gy, gh, _ in group]
        ok = [fp for fp in fps if free.contains(fp)]
        if len(ok) < 2 or not free.contains(fps[0]):
            continue
        if any(fp.buffer(16.0).intersects(q) for fp in fps for q in placed):
            continue
        groves += 1
        for (gx, gy, gh, kind), fp in zip(group, fps):
            if not free.contains(fp) or any(fp.buffer(2.0).intersects(q) for q in placed):
                continue
            placed.append(fp)
            if kind == "round":
                tree_round(trees, gx, gy, gh, "leaf")
            else:
                tree_fir(trees, gx, gy, gh, "leaf_dk")
    lay += trees.items
    lay += marks
    # stepping stones: flat matte discs (no rim, no highlight, no drop shadow)
    for i, (x, y) in enumerate(stones):
        if i == 0 or i == len(stones) - 1:
            continue
        col = STONES[i % len(STONES)]
        lay.append((circ(x, y, STONE_R - 1.0), C[col]))
        if i in STAR_STONES:
            lay.append((rounded_star(x, y - 0.5, 8.0, 3.8, 1.0), C["cream"]))
    # START and FINISH
    sx, sy = stones[0]
    lay.append((circ(sx, sy, STONE_R + 3.0), C["ink"]))
    lay.append((small_caps("START", 4.4, sx, sy - 2.2, max_w=2 * STONE_R - 2), C["cream"]))
    fx, fy = stones[-1]
    lay.append((circ(fx, fy, STONE_R + 3.0), C["coral"]))
    lay.append((small_caps("FINISH", 4.2, fx, fy - 2.1, max_w=2 * STONE_R - 2), C["cream"]))
    return lay, min(fits), stones


# ------------------------------------------------------------------ spinner
def dial_layers():
    """Spinner dial print (local, centre at 0, 0): 6 flat wedges with bare-birch gaps and rim, ink hub."""
    lay = []
    rr = DIAL_R - 6.0
    for k, col in enumerate(STONES):
        a0, a1 = math.radians(90 - 30 - 60 * k), math.radians(90 + 30 - 60 * k)
        pts = [(0, 0)] + [(rr * math.cos(a0 + (a1 - a0) * i / 24), rr * math.sin(a0 + (a1 - a0) * i / 24))
                          for i in range(25)]
        lay.append((Polygon(pts).buffer(-1.6, join_style="round").difference(circ(0, 0, 14.0)), C[col]))
    lay.append((circ(0, 0, 10.0), C["ink"]))
    return lay


def arrow_shape():
    """Chunky spinner arrow (local: pivot at 0, 0, pointing +y). Rounded tip: no sharp point."""
    tail = G.circle(0, 0, 11.0, 48)
    shaft = G.rrect(13.0, 50.0, 4.0, -6.5, -2.0)
    head = Polygon([(-15.0, 40.0), (15.0, 40.0), (0.0, 60.0)])
    tail_fin = G.rrect(20.0, 12.0, 6.0, -10.0, -24.0)
    g = unary_union([tail, shaft, head, tail_fin, G.rrect(9, 16, 3, -4.5, -18)])
    g = g.buffer(-3.0, quad_segs=10).buffer(3.0, quad_segs=10)
    return g.difference(G.circle(0, 0, ARROW_HOLE / 2, 32))


# ------------------------------------------------------------------ pawns
def star_pawn():
    """Star (local x centred, foot line y = 0) + tab below."""
    s = rounded_star(0, 0, STAR_R, STAR_RI, STAR_ROUND)
    miny = s.bounds[1]
    s = affinity.translate(s, 0, -miny + 0.0)
    tab = G.rrect(TAB_W, TAB_D + 6.0, 1.0, -TAB_W / 2, -TAB_D)
    return unary_union([s, tab]).buffer(0)


def foot_shape():
    f = G.circle(0, 0, FOOT_R, 64)
    sw, st = TAB_W + model.SLOT_CLEARANCE, tP + model.SLOT_CLEARANCE
    return f.difference(box(-sw / 2, -st / 2, sw / 2, st / 2))


def star_print(col):
    """Solid colour star face; the tab (hidden in the foot) stays bare birch."""
    s = star_pawn()
    return [(s.intersection(box(-40, 0.5, 40, 80)), C[col])]


# ------------------------------------------------------------------ poses
def upright_rz(cx, cy, z, rz, t):
    a = math.radians(rz)
    return Pose((cx - t / 2 * math.sin(a), cy + t / 2 * math.cos(a), z), (90, 0, rz))


def bxy(x, y):
    """Board-local -> world (board centred on the origin)."""
    return x - W / 2, y - H / 2


# ------------------------------------------------------------------ build
PAWNS = ["coral", "marigold", "sky", "leaf"]


def build(places=PLACES, render=True):
    if len(places) != 4:
        raise ValueError("PLACES needs 4 (name, picture) pairs")
    for nm, pic in places:
        if pic not in PICTURES:
            raise ValueError(f"picture {pic!r}: one of {', '.join(PICTURES)}")
    lay, fit, stones = board_layers(places)
    board = G.rrect(W, H, BOARD_R)
    parts = []
    if render:
        uv_print("board", board, lay, tex_px_mm=6.0)
    bx0, by0 = bxy(0, 0)
    parts.append(Part("board", BOARD_MAT, board, photo=board.buffer(-0.01), poses=[Pose((bx0, by0, 0.0))],
                      note="Game board, Baltic birch 3 mm, UV colour printed on the top face with PARTIAL "
                           "coverage (uv_print/board_600dpi.png: transparent = bare birch, no ink, no white "
                           "underbase; print first, then cut the R 22 outline on the same registration). Edges "
                           "left natural birch; lightly break the edge if the cut is sharp."))
    # spinner, to the right in front of the board
    sx, sy = W / 2 + 60.0, -H / 2 + 20.0
    dial = G.circle(0, 0, DIAL_R, 96).difference(G.circle(0, 0, SCREW_HOLE / 2, 32))
    foot = G.circle(0, 0, SPIN_FOOT_R, 96).difference(G.circle(0, 0, HEAD_HOLE / 2, 32))
    if render:
        uv_print("spinner_dial", dial, dial_layers(), tex_px_mm=10.0)
    parts.append(Part("spinner_foot", "birch_3", foot, poses=[Pose((sx, sy, 0.0))],
                      note="Spinner foot, plain birch 3 mm, 60 mm pedestal disc glued centred under the dial (lifts the "
                           "dial off the table; its 12 mm hole is the recess for the Chicago screw's barrel head)."))
    parts.append(Part("spinner_dial", BOARD_MAT, dial, photo=dial.buffer(-0.01), poses=[Pose((sx, sy, tB3))],
                      note="Spinner dial, birch 3 mm, UV printed 6 flat colour wedges with bare-birch gaps (FIXED "
                           "layout, the same in every kit: printed in runs). 5.0 mm pivot hole."))
    arrow_rz = -38.0
    arrow = arrow_shape()
    if render:
        uv_print("spinner_arrow", arrow, [(arrow, C["ink"])], tex_px_mm=10.0)
    parts.append(Part("spinner_arrow", PRINT3, arrow,
                      poses=[Pose((sx, sy, tB3 + tB3 + 0.8), (0, 0, arrow_rz))],
                      note="Spinner arrow, birch 3 mm UV printed solid ink navy on top (fixed run). 5.6 mm hole: "
                           "spins loose on the 4.76 mm barrel. Rounded tip, no point."))
    # pawns on the board
    spots = [(stones[1][0], stones[1][1], -14), (stones[4][0], stones[4][1], 8),
             (stones[9][0], stones[9][1], -22), (stones[16][0], stones[16][1], 12)]
    fposes = []
    for col, (x, y, rz) in zip(PAWNS, spots):
        wx, wy = bxy(x, y)
        fposes.append(Pose((wx, wy, tB3), (0, 0, rz)))
        shape = star_pawn()
        nm = f"pawn_star_{col}"
        if render:
            uv_print(nm, shape, star_print(col), tex_px_mm=12.0, both=True)
        parts.append(Part(nm, PRINT3, shape, poses=[upright_rz(wx, wy, tB3 + tB6, rz, tP)],
                          note=f"Pawn ({col} star, 54 mm), {model.MATERIALS[PRINT3]['label']}: the same flat "
                               f"colour on both faces (fixed run), birch edges. Rounded points (R {STAR_ROUND:.0f}). "
                               f"The {TAB_W:.0f} mm tab pushes into a birch foot."))
    parts.append(Part("pawn_foot", "birch_6", foot_shape(), poses=fposes,
                      note=f"Pawn foot (4), birch 6 mm, {2 * FOOT_R:.0f} mm round (bigger than the 31.7 mm "
                           "small-parts cylinder): the star's 3 mm tab is a snug push fit in the slot."))
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > 305.0 or b > 508.0:
            raise ValueError(f"{p.name} {x1 - x0:.0f} x {y1 - y0:.0f} mm exceeds the 12 x 20 in sheet")
    comps = [
        Component("chicago_screw_barrel", "cyl", (2.38, 9.0), "brushed_alu", [Pose((sx, sy, 1.4))]),
        Component("chicago_screw_head", "cyl", (5.0, 1.6), "brushed_alu",
                  [Pose((sx, sy, tB3 + tB3 + 0.8 + tB3 + 1.6 + 0.2))]),
        Component("nylon_washer", "cyl", (5.0, 0.8), "cream", [Pose((sx, sy, tB3 + tB3)),
                                                                  Pose((sx, sy, tB3 + tB3 + 0.8 + tB3 + 0.02)), Pose((sx, sy, tB3 + tB3 + 1.6 + tB3 + 0.04))]),
    ]
    return parts, comps, fit


# ------------------------------------------------------------------ cost
PRICE = 119.0
BATCH = 10
BOARDS_PER_LAYOUT = 6          # 406 x 292 boards: 3 x 2 on Pololu's 24 x 48 in UV bed
FIXED_RUN = 50                 # dial, arrow, 4 stars (both faces): fixed artwork, printed in runs of 50
HW = dict(chicago_screw=0.45, washers=0.15, glue=0.40, bag=0.25, rules_card=0.60)   # ESTIMATES
BOX = 6.0                       # 17 x 12.5 x 2 in mailer box (ESTIMATE)


def uv_costs():
    board_sqft = W * H / 92903.04
    dial_sqft = math.pi * DIAL_R ** 2 / 92903.04
    star_sqft = 4 * 2 * star_pawn().area / 92903.04          # 4 stars, both faces
    arrow_sqft = arrow_shape().area / 92903.04
    board = board_sqft * costing.UV_SQFT + costing.UV_SETUP * math.ceil(BATCH / BOARDS_PER_LAYOUT) / BATCH
    # fixed run: layout 1 = dial + arrow + star fronts, layout 2 = star backs (flip, same registration jig)
    fixed = (dial_sqft + star_sqft + arrow_sqft) * costing.UV_SQFT + 2 * costing.UV_SETUP / FIXED_RUN
    return board, fixed, board_sqft


@product
def kids_adventure_path(places=PLACES):
    fixkit_post.reset(SLUG)
    parts, comps, fit = build(places)
    uv_board, uv_fixed, board_sqft = uv_costs()
    hw = sum(HW.values()) + uv_board + uv_fixed
    n_pieces = sum(p.qty for p in parts)
    names = ", ".join(f'"{n}"' for n, _ in places)
    summary = (f"Children's path game: a {W:.0f} x {H:.0f} mm (16 x 11.5 in) birch board UV printed in "
               f"six soft matte colours with the birch grain left showing, a winding path of {N_STONES} coloured stepping stones from START to FINISH past "
               f"4 illustrated landmarks from the child's own life ({names}); a real spinner (130 mm printed dial, "
               f"navy-printed birch arrow on a metal pivot) and 4 chunky birch star pawns (coral, marigold, sky, "
               f"leaf) on round birch feet. Ages 3+.")
    prod = Product(
        SLUG, "Kids' Adventure Path Game", PRICE, "game", summary, parts, components=comps,
        camera="top_3q", priority=1,
        hardware=[
            "1 x aluminium Chicago screw (binding post), 3/16 in (4.76 mm) barrel, 3/8 in (9.5 mm) post, ~10 mm "
            "heads, with pre-applied thread-locking patch (stock item, e.g. McMaster / Amazon bulk)",
            "3 x nylon flat washers, #10 (4.9 mm ID x 9.5 mm OD x 0.8 mm)",
            "1 x wood glue sachet, 5 ml (PVA, e.g. Titebond II; non-toxic when dry) for the spinner foot",
            "Rules card (printed 4 x 6 in) + 1 small zip bag (pawns, feet, screw)",
            "Kit box ~17 x 12.5 x 2 in",
        ],
        assembly=[
            "Peel any masking off the board, the dial, the arrow and the 4 stars.",
            "Spinner foot: spread a thin layer of wood glue on the small plain 3 mm disc (keep 10 mm away from the "
            "hole), lay the printed dial on top, centred (the hole lines up with the pivot hole), and weigh it down with a book for 1 hour.",
            "Spinner pivot (grown-up): push the screw's barrel up from underneath through the dial (its flat head "
            "sits in the recess of the foot). On top, slide on a nylon washer, the arrow, then two nylon washers.",
            "Turn the top screw into the barrel with a coin until it stops. It bottoms out in the barrel, so the "
            "arrow still spins freely; the thread-lock patch stops it working loose. Give the arrow a flick.",
            "Pawns: push each star's tab straight down into the slot of a round birch foot (snug push fit).",
            "To play: everyone puts their star on START. Spin and move to the NEXT stone of that colour. A cream "
            "star on your stone means spin again. No stone of that colour left before FINISH? Go to FINISH: "
            "first star there wins.",
            "Grown-up check before play: the pivot screw is tight, no splinters. Wipe clean with a damp cloth.",
        ],
        sample_text=" / ".join(n for n, _ in places),
        personalization="PLACES: 4 place names in path order (START at the first, FINISH at the last), up to ~22 "
                        "characters each (set in 2 lines if long), and a picture for each: " + ", ".join(PICTURES) + ". "
                        "CSV batch: `python kit_kids_adventure_path.py --csv orders.csv`.",
    )
    prod._hw_cost = hw
    prod._max_mm = W
    prod._text_fit = fit
    head = HEAD.format(board_sqft=board_sqft, uv_board=uv_board, uv_fixed=uv_fixed, hw=hw, n=n_pieces, fit=fit, fixed_run=FIXED_RUN,
                       bpl=BOARDS_PER_LAYOUT)
    prod = XA.finish(prod, PRICE, head, TOUCH, box=BOX,
                     market="custom personalised kids' board games on Etsy sell for about $59-119 (printed "
                            "wooden boards with pawns; most without a real spinner)",
                     hw_note="(board UV print + setup share, fixed dial/star print runs, Chicago screw, washers, glue, "
                             "rules card, bag) ")
    p50 = XA.price_for(prod, 0.5, 10, BOX)
    prod.process_notes += cost_verdict(prod, p50)
    return prod


def cost_verdict(prod, p50):
    m = prod._margin10
    if m >= 0.5:
        return (f"\n\n**Price.** ${PRICE:.0f} reaches {m * 100:.1f}% at the batch-of-10 estimate "
                f"(50% floor = ${p50:.0f}).\n")
    return (f"\n\n**Price decision (FLAG FOR ANDREW).** At ${PRICE:.0f} the batch-of-10 margin is {m * 100:.1f}%; "
            f"50% at the costing.py rates needs ${p50:.0f}. See the cost pass above for what was cut.\n")


HEAD = """Round 15 kit #188, built from the WRITTEN concept (no concept image). Codex/image generation was not used:
every picture is hand-drawn shapely geometry in this module. The price is my estimate.

**Look (2026-10-30 polish pass, Andrew: "looks AI").** Scandinavian wooden-toy / picture-book style: flat matte
shapes in ONE curated palette (coral, marigold, leaf, sky, blush + ink navy; pale sage and pale sky only as
grounds), no outlines, sticker halos, gloss highlights, drop shadows, pill banners, dashed border, scattered flowers
or grass tufts. Partial-coverage print: the birch grain shows everywhere except the cream path, the pond, the four
landmarks and four small groves of trees. Type: place names in Fraunces SemiBold (geom.FONTS "display"), START /
FINISH / ZOO in tracked Outfit SemiBold caps ("clean_bold"); no Arial. Every part is birch now (no Ponoko acrylic).

**Board.** 406 x 292 mm (16 x 11.5 in) birch 3 mm, rounded R 22 corners: lies flat on a rug. (Cost pass: the first
draft was 6 mm birch board + 6 mm dial = $9.50 more a kit; 3 mm gives up some 'chunky toy' feel, see decisions.)
That size puts 6 boards on Pololu's 24 x 48 in UV bed, so a batch of 10 orders is 2 layouts = ${uv_board:.2f} print +
setup per board ({board_sqft:.2f} sq ft x $15 + $100/10). A lone rush order carries the whole $50 setup.

**Spinner (real, it spins).** Pivot = one aluminium Chicago screw, 3/16 in barrel x 3/8 in post, with a thread-lock
patch, + 3 nylon #10 washers. Stack above the barrel head: dial 3 + washer 0.8 + arrow 3 + 2 washers 1.6 = 8.4 mm,
under the 9.5 mm post, so the screw bottoms out in the barrel instead of clamping the arrow: the arrow spins
freely and the screw stays tight. The barrel head sits in the 12 mm recess of the 3 mm foot disc, so the dial
lies flat. Arrow hole 5.6 mm on a 4.76 mm barrel. The dial, the navy arrow and the 4 stars (both faces) are FIXED
artwork printed in runs of {fixed_run} (2 layouts, ${uv_fixed:.2f} a kit).

**Pawns.** 4 stars, 54 mm across, points rounded R 3, cut from 3 mm birch and UV printed in one flat colour on
both faces (coral, marigold, sky, leaf; the hidden tab stays bare), birch edges, each in a 34 mm round 6 mm birch
foot. Matte, like a painted wooden toy (a 6 mm star was tried: +$3.40 a kit, so 3 mm, as thick as the old acrylic).
Cost pass: the plain spinner foot shrank from a 130 mm disc to a 60 mm pedestal (it only needs to hold the screw
head; the dial now floats 3 mm above the table, which reads as a nice toy shadow).

**Vendor split.** Pololu only: printed board, printed dial and arrow, 4 printed birch stars, spinner foot, 4 pawn
feet (birch + UV print). No Ponoko parcel any more. Hardware: any fastener supplier (drop-ship to Pololu/packer).

**CHILD SAFETY - DECISIONS FOR ANDREW (honest).** This is a children's product (CPSIA) whatever the listing says.
Designed for it: every loose piece is outside the 16 CFR 1501 small-parts cylinder (31.7 mm): stars 54 mm,
feet 34 mm, arrow 120 mm, dial 130 mm; no sharp points (star points R 3, arrow tip rounded R 3, board corners
R 22). The one small part is the pivot screw: it is captive (thread-lock patch, bottoms out) but a removable
screw on a toy must pass the ASTM F963 torque (0.45 N m) and tension (90 N) tests, so it needs the lab test or a
non-removable pivot (a semi-tubular rivet set by the packer: one extra touch). Age grade 3+ with the
"CHOKING HAZARD - small parts" warning on the box until the pivot passes. Before selling: (1) a Children's Product
Certificate from a CPSC-accepted lab: lead in surface coating (UV ink, 90 ppm) and substrate (100 ppm), ASTM F963
heavy metals, use-and-abuse (drop, torque, tension) on the pawns, feet and spinner, sharp edges/points;
(2) Pololu's UV ink toy-safety data (EN 71-3 / F963), birch (CARB2/TSCA VI) certificates;
(3) a permanent tracking label (batch code printed on the board's back or the box) and age grading. Budget roughly
$400-900 for the first lab set. Board corners: ask Pololu to break the cut edge (no splinters).

**Test cut:** star tab in a foot (12 mm x 3 mm tab, snug slot), arrow spin on the Chicago screw (free spin, no
wobble), print registration of the star backs (flip jig), how the soft colours print straight on birch (ask Pololu
for a white underbase only under the stones if they look too faint). Smallest place-name scale {fit:.2f} (1.00 =
full 7 mm Fraunces caps). {n} laser pieces. Hardware/print line in the table: ${hw:.2f}.
"""

TOUCH = [
    ("Enter the 4 place names + pictures into the CSV", "Andrew (from the order form)",
     "`python kit_kids_adventure_path.py --csv orders.csv` writes each order's board print + cut file; an order "
     "form that writes the CSV removes this step"),
    ("UV print + cut the boards (6 per bed layout); dial, arrow and stars from the fixed print run; cut the "
     "spinner foot and pawn feet", "Pololu", "Per-order board print; everything else is fixed stock"),
    ("Chicago screws, washers", "Fastener supplier", "Drop-ship a bag of 100 to Pololu"),
    ("Pack board, dial, foot, stars, feet, arrow, screw, washers, glue, rules card; ship", "Pololu (or a packer)",
     "One vendor now (no Ponoko parcel to merge); only the screws arrive from outside"),
    ("Glue the spinner foot, fit the pivot, push stars into feet", "Customer (grown-up)", "About 10 min + 1 h glue"),
]


# ------------------------------------------------------------------ CSV batch
def _batch(csv_path, name=None):
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out_root = os.path.join(R.PROD_DIR, SLUG, "batch", name)
    os.makedirs(out_root, exist_ok=True)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        rec = {"row": i, "order": "", "places": "", "text_scale": "", "status": ""}
        try:
            places = []
            for k in range(4):
                nm = (r.get(f"place_{k + 1}") or "").strip().upper() or PLACES[k][0]
                pic = (r.get(f"pic_{k + 1}") or "").strip().lower() or PLACES[k][1]
                places.append((nm, pic))
            parts, _, fit = build(places, render=False)
            layers, _, _ = board_layers(places)
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        od = os.path.join(out_root, f"{oid}_{R.tag(places[0][0])}")
        os.makedirs(od, exist_ok=True)
        board = next(p for p in parts if p.name == "board")
        R.write_part_files(board, od, f"{SLUG}__board",
                           f"{SLUG} - board - {places[0][0]} - {model.MATERIALS[BOARD_MAT]['label']}")
        paint_rgba(board.shape, layers, 600 / 25.4, os.path.join(od, "board_UVPRINT_600dpi.png"))
        rec.update(order=os.path.basename(od), places=" / ".join(n for n, _ in places), text_scale=f"{fit:.2f}",
                   status="OK" if fit >= 0.75 else "CHECK: long place name shrunk, review the print PNG")
        man.append(rec)
    import csv
    with open(os.path.join(out_root, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order", "places", "text_scale", "status"])
        w.writeheader()
        w.writerows(man)
        f.write(f"\n# Each order folder: the board cut file (DXF/SVG) + its 600 dpi UV print PNG. Gang {BOARDS_PER_LAYOUT} "
                "boards per UV bed layout. Shared every kit (main production folder): spinner dial, arrow and "
                "the 4 printed stars (fixed print run), spinner foot, pawn feet. Transparent = bare birch, no ink.\n")
    for m in man:
        print(f"{m['status'][:5]:6} {m['order'] or '-':36} {m['places']}")
    print("->", out_root)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Kids' adventure path game: per-order board print + cut files")
    ap.add_argument("--csv", required=True, help="columns place_1..place_4, pic_1..pic_4 [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    m = _batch(a.csv, a.name)
    sys.exit(0 if all(x["order"] for x in m) else 1)
