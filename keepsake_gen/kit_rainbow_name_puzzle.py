"""Kit (round 15, #197): rainbow toddler name puzzle "OLIVER".

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 197 (built from the written concept; no concept image):
  the child's name cut as chunky letters, each a different bright colour (UV printed birch in rainbow colours),
  set into a birch tray with a stars-and-moon background print.

Construction (a real toddler name puzzle, 2 x 3 mm tray + 6 mm letters):
  backer   birch 3, plain. The bottom of the tray; the empty pockets show its natural birch letter shapes.
  frame    birch 3, UV printed night sky (navy, moon, stars, dotted border), letter pockets + finger notches.
           The customer glues it on the backer (wood glue) -> pockets 3 mm deep.
  letters  birch 6, one per letter, each UV printed one rainbow colour (counters printed navy). They sit on
           the backer and stand 3 mm PROUD of the frame, so small fingers can grip them; a 9 mm finger notch at
           the top of every pocket helps too.
  Pocket = letter outline + 0.3 mm per side (plus the kerf, ~0.5 mm real clearance per side).

Child safety by design (16 CFR 1501 small parts, for under-3s):
  * Letter counters (O, R, A, B, D, P, Q) are NOT cut: the letters are solid and the counter is PRINTED (navy).
    A cut counter would leave a small loose island in the frame and a ring-shaped letter with a thin web.
  * Letters are >= 72 mm tall and the narrowest ("I") is ~20 x 75 x 6 mm: nothing fits the small-parts cylinder.
  * Font: geom.FONTS["sans_bold"] (Arial Bold) made chunky and rounded here (concave fillets, rounded corners,
    +1.5 mm all round): no sharp points, strokes >= 17 mm.
  * No pegs/knobs (a glued knob is the classic detachable small part); the letters are gripped by their edges.

NAME is the parameter (3-10 letters A-Z). 1-7 letters: one row; 8-10 letters: two rows. Letters are 72 mm cap
(shrunk to >= 70 mm only if needed). The tray width snaps to 5 fixed sizes so the night-sky frame print is a
FIXED layout per size (stars stay clear of the letter band), and only the letters' print changes per name.

Per-name batch (several names nest on shared UV print layouts):
    python kit_rainbow_name_puzzle.py --csv names.csv [--name nov-orders]     # columns: name [, order_id]

Blender (UV print textures; this module's post-step gives the printed parts birch edges):
    blender -b --factory-startup --python blender_build.py -- --no-render rainbow-name-puzzle
    blender -b --factory-startup --python kit_rainbow_name_puzzle.py -- --samples 64 --view Standard -2.1 rainbow-name-puzzle
  (Standard view: AgX washed the rainbow print out to pastels.)
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "rainbow-name-puzzle"


def _blender_main():
    """fixkit_post's UV mapping + render, but the printed parts keep laser-cut birch EDGES (print on the top
    face only), then render + GLB."""
    import bpy
    import json
    import fixkit_post as FP
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        meta = json.load(open(FP._meta_path(slug), encoding="utf-8"))
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        uvm, prints, done = {}, [], set()
        edge_mat = None
        for o in objs:
            if o.get("material", "").startswith("birch") and o.material_slots and o.material_slots[0].material:
                edge_mat = edge_mat or o.material_slots[0].material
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
                m = bpy.data.materials.new(f"uvprint_{base}")
                m.use_nodes = True
                nt = m.node_tree
                b = nt.nodes.get("Principled BSDF")
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
                gam = nt.nodes.new("ShaderNodeGamma")
                gam.inputs["Gamma"].default_value = 1.15
                nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
                nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
                b.inputs["Roughness"].default_value = 0.42
                b.inputs["Coat Weight"].default_value = 0.15
                m.diffuse_color = (0.7, 0.7, 0.7, 1)
                uvm[base] = m
                prints.append((nt, tex, b))
            # slot 0 = print (top face), slot 1 = birch (edges and underside)
            if o.material_slots:
                o.material_slots[0].material = uvm[base]
            else:
                o.data.materials.append(uvm[base])
            if edge_mat is not None:
                if len(o.material_slots) < 2:
                    o.data.materials.append(edge_mat)
                else:
                    o.material_slots[1].material = edge_mat
                for poly in me.polygons:
                    poly.material_index = 0 if poly.normal.z > 0.9 else 1
        sc = bpy.context.scene
        if sc.camera is not None:            # the long flat tray only fills ~60% of the default fit
            sc.camera.data.lens *= 1.15
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        for nt, tex, b in prints:
            nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {len(uvm)} UV-printed parts, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import T, flat  # noqa: E402
from model import Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# UV-printed birch (Pololu). Same definition as kit_flip_scoreboard's birch_3_uv; costed at the birch rates
# plus the UV print area ($15/sq ft) and setup (see cost section).
model.MATERIALS.setdefault("birch_3_uv", dict(
    t=3.0, label='Baltic birch ply 3 mm, UV colour printed (Pololu)', render="birch", laser=True))
model.MATERIALS.setdefault("birch_6_uv", dict(
    t=6.0, label='Baltic birch ply 6 mm, UV colour printed (Pololu)', render="birch", laser=True))
R.RATE_ALIAS.setdefault("birch_3_uv", "birch_3")
R.RATE_ALIAS.setdefault("birch_6_uv", "birch_6")

# ------------------------------------------------------------------ parameters
NAME = "OLIVER"
FONT = "sans_bold"
CAP = 72.0                   # letter cap height before the chunk buffer (letters ~75 mm tall)
CAP_MIN = 70.0
CHUNK = 1.5                  # outward buffer: chunkier strokes
R_CONCAVE, R_CONVEX = 3.0, 4.0
GAP = 11.0                   # letter-to-letter (bounding box) gap -> >= 10 mm frame web between pockets
ROW_GAP = 16.0
CLR = 0.3                    # pocket offset per side (+ kerf ~0.2 -> ~0.5 mm real clearance)
NOTCH_R = 9.0                # finger notch radius
END = 50.0                   # left/right end margins (moon, star cluster)
TOP, BOT = 36.0, 28.0        # top margin holds the finger notches + a star strip
TRAY_R = 14.0
TIERS = (260.0, 320.0, 380.0, 440.0, 490.0)   # fixed tray widths (fixed sky layouts)
SHEET = (305.0, 508.0)
MAT_TRAY, MAT_FRAME, MAT_LETTER = "birch_3", "birch_3_uv", "birch_6_uv"
tB, tF, tL = T(MAT_TRAY), T(MAT_FRAME), T(MAT_LETTER)

# print colours (sRGB)
RAINBOW = [(232, 52, 64), (250, 132, 24), (255, 200, 30), (60, 178, 84), (34, 128, 224), (142, 78, 206),
           (240, 92, 168), (24, 182, 182)]    # red orange yellow green blue purple, then pink, teal
NAVY = (28, 42, 104)
STAR = (255, 211, 74)
MOON = (255, 240, 196)
DOT = (236, 236, 250)

UV_SETUP, UV_SQFT = costing.UV_SETUP, costing.UV_SQFT    # $50 per layout, $15 / sq ft (VERIFIED)
BATCH = 10
SKY_RUN = 50                 # frame sky sheets printed per setup (fixed layout per tray size)
PRICE = 55.0
SHINE = False               # white gloss stroke on the letters (looked like stickers on I / L / E: off)
GLUE = 0.40                  # ESTIMATE: 10 ml wood-glue sachet


# ------------------------------------------------------------------ letters
def _round(g):
    g = g.buffer(R_CONCAVE, quad_segs=8).buffer(-R_CONCAVE, quad_segs=8)    # fillet inside corners
    g = g.buffer(-R_CONVEX, quad_segs=8).buffer(R_CONVEX, quad_segs=8)      # round outside corners
    return g


def letter_geom(ch, cap=CAP):
    """(solid outline, printed counters) in mm, baseline y = 0, left edge x = 0."""
    g = G.text(ch, FONT, cap, 0.0, 0.0, "left")
    ps = G.polys(g)
    solid = unary_union([Polygon(p.exterior) for p in ps])
    counters = unary_union([Polygon(r) for p in ps for r in p.interiors])
    s = _round(solid).buffer(CHUNK, quad_segs=8)
    if s.geom_type != "Polygon":
        s = max(G.polys(s), key=lambda q: q.area)
    cnt = counters.buffer(-CHUNK * 0.6, quad_segs=8) if not counters.is_empty else counters
    if not cnt.is_empty:
        cnt = cnt.buffer(-2.0, quad_segs=8).buffer(2.0, quad_segs=8)
    dx = -s.bounds[0]
    return affinity.translate(s, dx, 0), affinity.translate(cnt, dx, 0)


def shine(s):
    """White gloss stroke inside the top-left of the letter (toy-like polish)."""
    band = s.buffer(-4.0).difference(s.buffer(-8.0))
    x0, y0, x1, y1 = s.bounds
    w, h = x1 - x0, y1 - y0
    zone = box(x0, y1 - 0.42 * h, x0 + max(0.42 * w, 14.0), y1)
    g = band.intersection(zone)
    return unary_union([p for p in G.polys(g) if p.area > 12.0]).buffer(0.8).buffer(-0.8)


def notch_centre(pocket):
    """Highest point of the pocket's top edge, preferring the middle."""
    x0, y0, x1, y1 = pocket.bounds
    cx = (x0 + x1) / 2
    best = None
    for i in range(1, 24):
        x = x0 + (x1 - x0) * i / 24
        seg = pocket.intersection(LineString([(x, y0 - 1), (x, y1 + 1)]))
        if seg.is_empty:
            continue
        yt = seg.bounds[3]
        score = yt - 0.12 * abs(x - cx)
        if best is None or score > best[0]:
            best = (score, x, yt)
    return best[1], best[2]


# ------------------------------------------------------------------ layout
def layout(name=NAME):
    """Letters placed in tray coords (tray lower-left at 0, 0).
    Returns dict(W, H, cap, rows, letters=[(ch, shape, counters, colour)], band=(x0, y0, x1, y1))."""
    name = "".join(c for c in name.upper() if c.isalpha())
    if not 3 <= len(name) <= 10:
        raise ValueError(f"name {name!r}: 3-10 letters A-Z")
    max_w = TIERS[-1] - 2 * END
    for n_rows in ((1, 2) if len(name) <= 7 else (2,)):
        k = math.ceil(len(name) / n_rows)
        rows = [name[:k], name[k:]] if n_rows == 2 else [name]
        cap = CAP
        while True:
            geoms = [[letter_geom(c, cap) for c in r] for r in rows]
            widths = [sum(g[0].bounds[2] for g in rg) + GAP * (len(rg) - 1) for rg in geoms]
            if max(widths) <= max_w or cap <= CAP_MIN:
                break
            cap = max(CAP_MIN, cap * max_w / max(widths) - 0.05)
        if max(widths) <= max_w + 0.01:
            break
    if max(widths) > max_w + 0.01:
        raise ValueError(f"name {name!r} does not fit {TIERS[-1]:.0f} mm at {CAP_MIN:.0f} mm letters")
    W = next(t for t in TIERS if t >= max(widths) + 2 * END - 0.01)
    row_h = cap * 1.04 + 2 * CHUNK
    H = round(TOP + BOT + n_rows * row_h + (n_rows - 1) * ROW_GAP, 1)
    letters, i = [], 0
    for r, (rg, w) in enumerate(zip(geoms, widths)):
        base = BOT + CHUNK + 0.012 * cap + (n_rows - 1 - r) * (row_h + ROW_GAP)
        x = (W - w) / 2
        for s, cnt in rg:
            letters.append((name[i], affinity.translate(s, x, base), affinity.translate(cnt, x, base),
                            RAINBOW[i % len(RAINBOW)]))
            x += s.bounds[2] + GAP
            i += 1
    band = (END - 6, BOT - 4, W - END + 6, H - TOP + 2 * NOTCH_R - 2)
    return dict(name=name, W=W, H=H, cap=cap, rows=n_rows, letters=letters, band=band)


def tray_outline(W, H):
    return G.rrect(W, H, TRAY_R)


def pockets(L):
    out = []
    for ch, s, cnt, col in L["letters"]:
        p = s.buffer(CLR, quad_segs=8)
        nx, ny = notch_centre(p)
        out.append(unary_union([p, G.circle(nx, ny - 1.0, NOTCH_R, 48)]))
    return out


# ------------------------------------------------------------------ night-sky print (fixed per tray size)
def crescent(cx, cy, r):
    return G.circle(cx, cy, r, 96).difference(G.circle(cx + 0.42 * r, cy + 0.22 * r, 0.86 * r, 96))


def sky_layers(W, H, band):
    """Print layers for the frame top. Depends only on the tray size (W, H) and its letter band."""
    rng = random.Random(int(W * 7 + H))
    out = tray_outline(W, H)
    layers = [(out, NAVY)]
    # dotted "stitched" border
    ring = G.rrect(W - 16, H - 16, TRAY_R - 8, 8, 8).exterior
    n = int(ring.length // 7.0)
    dots = [ring.interpolate(i * ring.length / n).buffer(1.25, quad_segs=6) for i in range(n)]
    layers.append((unary_union(dots), DOT))
    # moon (left end) and a big star (right end)
    mx, my = END / 2 + 1, H / 2
    moon = affinity.rotate(crescent(mx, my, 17.5), -25, origin=(mx, my))
    layers.append((moon, MOON))
    big = [G.star(W - END / 2 - 1, H / 2 + 6, 13.0, 5.6, rot=90), G.star(W - END / 2 + 7, H / 2 - 17, 6.0, 2.6),
           G.star(W - END / 2 - 10, H / 2 - 15, 4.2, 1.9)]
    taken = [moon.buffer(4)] + [b.buffer(3) for b in big]
    # small stars + dots in the margins, clear of the letter band (pockets / notches) and the border
    bx0, by0, bx1, by1 = band
    keep_out = unary_union([box(bx0, by0, bx1, by1)] + taken)
    allowed = out.buffer(-13.0).difference(keep_out)
    stars, sdots = [], []
    tries = 0
    while tries < 4000 and len(stars) < int(W / 22):
        tries += 1
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.choice((3.2, 3.8, 4.5, 5.0))
        st = G.star(x, y, r, r * 0.44, rot=90 + rng.uniform(-14, 14))
        if allowed.contains(st.buffer(1.5)) and not any(st.buffer(3.5).intersects(o) for o in stars):
            stars.append(st)
    tries = 0
    while tries < 3000 and len(sdots) < int(W / 14):
        tries += 1
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        d = G.circle(x, y, rng.choice((1.1, 1.4)), 12)
        if allowed.contains(d.buffer(1)) and not any(d.buffer(3).intersects(o) for o in stars + sdots):
            sdots.append(d)
    layers.append((unary_union(big + stars), STAR))
    layers.append((unary_union(sdots), DOT))
    return layers


def letter_layers(s, cnt, col):
    tint = tuple(int(c + (255 - c) * 0.62) for c in col)
    lay = [(s, col)]
    if not cnt.is_empty:
        lay.append((cnt, NAVY))
    if SHINE:
        lay.append((shine(s), tint))
    return lay


# ------------------------------------------------------------------ parts
def build_parts(L, write_uv=True):
    W, H = L["W"], L["H"]
    out = tray_outline(W, H)
    pk = pockets(L)
    frame = out.difference(unary_union(pk))
    backer = Part("tray_backer", MAT_TRAY, out, poses=[flat(-W / 2, -H / 2, 0.0)],
                  note="Tray bottom, plain birch 3 mm (no print, no engraving). Same file for every name of this "
                       "tray size.")
    fr = Part("tray_frame", MAT_FRAME, frame, photo=frame.buffer(-0.01), poses=[flat(-W / 2, -H / 2, tB)],
              note=f"Top layer: UV print the night-sky layout for the {W:.0f} x {H:.0f} tray "
                   f"(uv_print/tray_frame_600dpi.png, fixed per tray size) on the good face, THEN cut the letter "
                   f"pockets (letter + {CLR} mm, finger notch at the top). Customer glues it on the backer.")
    parts = [backer, fr]
    if write_uv:
        fixkit_post.uv_print(SLUG, "tray_frame", frame, sky_layers(W, H, L["band"]), bg=NAVY)
    n = len(L["letters"])
    for i, (ch, s, cnt, col) in enumerate(L["letters"]):
        x0, y0 = s.bounds[0], s.bounds[1]
        local = affinity.translate(s, -x0, -y0)
        lc = affinity.translate(cnt, -x0, -y0)
        nm = f"letter_{i + 1:02d}_{ch}"
        if i == n - 1 and n >= 4:
            # shown lifted out: lying in front of its pocket, turned a little
            pose = Pose((-W / 2 + x0 - 6.0, -H / 2 - 92.0, 0.0), (0, 0, 9.0))
        else:
            pose = flat(-W / 2 + x0, -H / 2 + y0, tB)
        parts.append(Part(nm, MAT_LETTER, local, photo=local.buffer(-0.01), poses=[pose],
                          note=f"Letter {ch} ({i + 1} of {n}), birch 6 mm, UV printed solid "
                               f"rgb{col}{' with the counter printed navy' if not cnt.is_empty else ''}. Solid piece (no cut counter). Sits in its pocket 3 mm proud."))
        if write_uv:
            fixkit_post.uv_print(SLUG, nm, local, letter_layers(local, lc, col), bg=col)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > SHEET[0] or b > SHEET[1]:
            raise ValueError(f"{p.name} {x1 - x0:.0f} x {y1 - y0:.0f} mm exceeds the sheet")
    return parts


# ------------------------------------------------------------------ cost (costing.py rates, COSTING.md method)
def print_sqft(L):
    W, H = L["W"], L["H"]
    frame = tray_outline(W, H).area - sum(p.area for p in pockets(L))
    letters = sum(s.area for _, s, _, _ in L["letters"])
    return frame / 92903.04, letters / 92903.04


def box_cost(W):
    return 4.0 if W <= 450 else 7.0


def uv_cost(L, batch=BATCH):
    f, l = print_sqft(L)
    return (f + l) * UV_SQFT + UV_SETUP / batch + UV_SETUP / SKY_RUN


# ------------------------------------------------------------------ product
TOUCH = [
    ("Print the night-sky layout on 3 mm birch frame blanks (fixed file per tray size, a run of ~50), cut "
     "per-name frames + plain backers", "Pololu", "The sky file never changes, so it is printed in bulk runs"),
    ("Print + cut the letters for a batch of names nested on shared 6 mm sheets (one letter layout per batch)",
     "Pololu", "`python kit_rainbow_name_puzzle.py --csv names.csv` writes the nested letter sheets + print PNGs"),
    ("Bag each name's frame, backer, letters, glue sachet and the card; ship flat", "Pololu", "No finishing"),
    ("Collect the week's names into the CSV and send the batch", "Andrew",
     "~10 min per batch; an order form that writes the CSV removes it"),
    ("Glue the frame onto the backer (once), let it dry 1 h", "Customer", ""),
]

NOTES_HEAD = """Round 15 kit #197, built from the WRITTEN concept (no concept image). Codex image generation was out of credits, so every shape is drawn by hand: letters from `geom.FONTS["sans_bold"]` (Arial Bold) made chunky and rounded in this module (concave fillets 3 mm, corners rounded 4 mm, +1.5 mm all round); moon, stars and dotted border are shapely geometry.

**Construction.** Tray = 2 x 3 mm birch: a plain backer and a UV-printed frame with the letter pockets (customer glues them, 1 h). Letters = 6 mm birch, UV printed one rainbow colour each, standing 3 mm proud of the frame so a toddler can grip them; a 9 mm finger notch at the top of every pocket. Pocket = letter + 0.3 mm per side (with the ~0.2 mm kerf about 0.5 mm real clearance per side: loose enough for small hands, tight enough to look neat). Letters 72 mm cap (~75 mm tall); 1-7 letters in one row, 8-10 in two rows; tray widths snap to 260/320/380/440/490 mm. OLIVER = 490 x 141 mm.

**Small parts (16 CFR 1501, under 3).** Designed around it: counters of O/R/A/B/D/P/Q are printed, not cut (no loose counter islands, no thin ring webs); the smallest piece is the "I" at about 20 x 75 x 6 mm, well outside the small-parts cylinder (31.7 mm dia); no glued knobs or pegs; all corners rounded.

**CHILD SAFETY - DECISION FOR ANDREW (honest).** A name puzzle for a toddler is a *children's product for under 3* under the CPSIA, whatever the listing says. Before selling: (1) a **Children's Product Certificate** backed by a CPSC-accepted third-party lab: lead in surface coatings (UV ink) <= 90 ppm (16 CFR 1303), lead in substrate <= 100 ppm, ASTM F963 heavy metals in coatings, small parts / use-and-abuse (drop, torque, tension) tests, sharp edges. Small-batch registration does NOT exempt lead-in-paint or small-parts testing. (2) Ask Pololu which UV ink they run and for its toy-safety data (EN 71-3 / ASTM F963 certificates exist for some UV inks, e.g. toy-grade LED-UV lines); fully cured UV ink is inert, under-cured ink is a skin sensitiser, so mouthing is the real question. (3) Birch ply must be CARB2 / TSCA Title VI compliant (ask for the sheet's certificate). (4) Permanent tracking label (engrave a tiny batch code on the backer underside) and age grading on the card. Budget roughly $300-800 for the first lab test set. Until then, do not market it for under-3s.

**Vendor split.** Everything is Pololu (birch + UV print, one vendor, one parcel). No Ponoko parts.

**UV layouts and batching (how it is priced).** Pololu charges $50 setup per print layout. (a) The frame's night sky depends only on the tray size (its stars stay clear of the letter band), so each size is ONE fixed layout printed on frame blanks in runs (costed as $50 per 50 frames, $1/kit); the pockets are cut afterwards. (b) The letters change per name, so a week's names are nested on shared 6 mm sheets (OLIVER-size names: about 3-4 per 305 x 508 sheet (10 names = 3 sheets)) and printed as ONE batch layout: $50 / 10 names = $5/kit. A one-off name would carry the whole $50 (+$45). If Pololu counts every printed sheet as its own layout, add ~$10-15/kit: get that confirmed in the quote."""


@product
def rainbow_name_puzzle(name=NAME):
    fixkit_post.reset(SLUG)
    L = layout(name)
    parts = build_parts(L)
    W, H = L["W"], L["H"]
    top = tB + tL
    nl = len(L["letters"])
    f_sq, l_sq = print_sqft(L)
    summary = (f"Rainbow toddler name puzzle \"{L['name']}\", {W:.0f} x {H:.0f} x {top:.0f} mm "
               f"({W / 25.4:.1f} x {H / 25.4:.1f} in). {nl} chunky rounded letters ({L['cap'] + 2 * CHUNK:.0f} mm "
               f"tall) cut from 6 mm birch, each UV printed a different bright rainbow colour, lift out of pockets "
               f"in a 2-layer birch tray printed with a navy night sky, crescent moon and stars.")
    prod = Product(
        SLUG, "Rainbow Name Puzzle", PRICE, "family", summary, parts,
        camera="top_3q", priority=1,
        hardware=["1 x wood glue sachet, 10 ml (PVA, e.g. Titebond II; non-toxic when dry) for the tray layers"],
        assembly=[
            "Take the letters out of the frame and set them aside. Peel any masking off the printed faces.",
            "Lay the plain backer on the table. Spread a thin layer of wood glue on its top face, keeping 10 mm away "
            "from the edges and the pocket areas (look through the frame to see where they are).",
            "Lay the printed frame on top, edges flush all round. Wipe any glue that squeezes into a pocket at once "
            "with a damp cloth. Weigh it down evenly with books for 1 hour.",
            "Drop each letter into its pocket (each colour fits only its own shape). It's ready to play.",
            "Grown-up check before every play: no splinters or loose layers. For children under 3, always play "
            "with an adult; wipe clean with a damp cloth, do not soak.",
        ],
        sample_text=L["name"],
        personalization="NAME: first name, 3-10 letters A-Z (1-7 letters in one row, 8-10 in two rows). Letter "
                        "colours follow the rainbow order (red, orange, yellow, green, blue, purple, then pink, teal).",
    )
    prod._hw_cost = GLUE + uv_cost(L)
    prod._max_mm = W
    box = box_cost(W)
    market = ("custom wooden name puzzles sell for about $30-55 on Etsy (6 letters, painted or printed, with a "
              "tray); $55 is the top of that band")
    hw = (f"(glue ${GLUE:.2f}; UV print {f_sq + l_sq:.2f} sq ft x ${UV_SQFT:.0f} = ${(f_sq + l_sq) * UV_SQFT:.2f}; "
          f"UV setup ${UV_SETUP:.0f}/{BATCH} letter layout + ${UV_SETUP:.0f}/{SKY_RUN} sky layout) ")
    prod = XA.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=box, market=market, hw_note=hw)
    p50 = XA.price_for(prod, 0.5, 10, box)
    prod.process_notes += cost_verdict(prod, L, p50)
    return prod


def cost_verdict(prod, L, p50):
    rows = R._part_rows(prod)
    rate = lambda m: costing.RATES[R.RATE_ALIAS.get(m, m)]          # noqa: E731
    cut = sum(p.qty * p.shape.boundary.length / 25.4 * rate(m)[2] for _, v, m, p in rows)
    letters = sum(v for _, v, m, p in rows if m == MAT_LETTER)
    fr = next(p for _, v, m, p in rows if p.name == "tray_frame")
    b = fr.shape.bounds
    fr_sqft = (b[2] - b[0]) * (b[3] - b[1]) / 92903.04 * costing.WASTE
    extra6 = (fr.shape.boundary.length / 25.4 * (rate("birch_6")[2] - rate("birch_3")[2])
              + fr_sqft * (rate("birch_6")[1] - rate("birch_3")[1]))
    shared = letters - extra6
    f_sq, _ = print_sqft(L)
    return (f"\n\n**Price decision (FLAG FOR ANDREW).** ${PRICE:.0f} is the top of the Etsy band; 50% at the "
            f"costing.py rates would need ${p50:.0f}, which no buyer pays for a name puzzle. The cost is mostly CUT "
            f"LENGTH at the estimated per-inch rates (${cut:.2f} of the ${sum(R.breakdown(prod).values()):.2f} laser "
            f"cost): every letter is cut twice (letter + pocket) and the tray outline twice (frame + backer). "
            f"Material already cut: 3 mm frame instead of 6 mm, plain unprinted backer, no knobs, solid letters, "
            f"the smallest letters allowed (72 mm cap), tray widths in fixed sizes. Options looked at and rejected: "
            f"(1) shared cut (letters dropped out of a 6 mm printed frame, one cut line) saves only ~${shared:.0f}/kit "
            f"because the frame then cuts at the 6 mm rate, and leaves a kerf-only fit (~0.1 mm a side), too tight "
            f"for toddler hands; (2) printing only the stars and moon on natural birch instead of the navy sky saves "
            f"~${f_sq * UV_SQFT * 0.9:.0f}/kit but loses most of the look. Neither reaches 50%. The real lever is "
            f"the cut rate: Etsy sellers cut these in-house for a few dollars of machine time. Get a real Pololu "
            f"quote for a 10-name batch (priced on machine time, not $/inch) before listing, or cut in-house.\n")


# ------------------------------------------------------------------ CSV batch: per-name cut files + nested letter sheets
def _nest(items, sheet_w=SHEET[1] - 6, sheet_h=SHEET[0] - 6, sp=4.0):
    """Shelf-pack (tag, shape) items (lower-left at 0,0) onto sheets. Returns [[(tag, shape placed)]]."""
    sheets, cur, x, y, row_h = [], [], sp, sp, 0.0
    for tag, s in sorted(items, key=lambda t: -t[1].bounds[3]):
        w, h = s.bounds[2], s.bounds[3]
        if x + w > sheet_w:
            x, y, row_h = sp, y + row_h + sp, 0.0
        if y + h > sheet_h:
            sheets.append(cur)
            cur, x, y, row_h = [], sp, sp, 0.0
        cur.append((tag, affinity.translate(s, x, y)))
        x += w + sp
        row_h = max(row_h, h)
    if cur:
        sheets.append(cur)
    return sheets


def run_batch(csv_path, batch_name=None):
    import csv as _csv
    batch_name = batch_name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(R.PROD_DIR, SLUG, "batch", batch_name)
    os.makedirs(out, exist_ok=True)
    man, items, sizes = [], [], {}
    for i, r in enumerate(R.read_csv(csv_path), 1):
        nm = r.get("name", "")
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        rec = {"row": i, "order_id": oid, "name": nm, "tray": "", "letter_cap_mm": "", "files": "", "status": ""}
        try:
            L = layout(nm)
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        parts = build_parts(L, write_uv=False)
        fr = parts[1]
        base = f"{oid}_{R.tag(L['name'])}"
        R.write_part_files(fr, out, base + "__tray_frame",
                           f"{SLUG} - frame - {L['name']} - {model.MATERIALS[MAT_FRAME]['label']}")
        key = (L["W"], L["H"])
        if key not in sizes:
            sizes[key] = L
            tag = f"size_{L['W']:.0f}x{L['H']:.0f}"
            R.write_part_files(parts[0], out, tag + "__tray_backer", f"{SLUG} - backer {tag} - birch 3 mm")
            fixkit_post._paint(fr.shape, sky_layers(L["W"], L["H"], L["band"]), NAVY, 600 / 25.4,
                               os.path.join(out, tag + "__sky_print_600dpi.png"))
        for j, (ch, s, cnt, col) in enumerate(L["letters"]):
            x0, y0 = s.bounds[0], s.bounds[1]
            items.append(((f"{oid}-{j + 1}{ch}", col, affinity.translate(cnt, -x0, -y0)),
                          affinity.translate(s, -x0, -y0)))
        rec.update(tray=f"{L['W']:.0f} x {L['H']:.0f}", letter_cap_mm=f"{L['cap']:.1f}",
                   files=base + "__tray_frame.svg", status="OK" if L["cap"] >= CAP_MIN else "CHECK")
        man.append(rec)
    sheets = _nest(items)
    for k, sh in enumerate(sheets, 1):
        shapes = unary_union([s for _, s in sh])
        part = Part(f"letters_sheet_{k:02d}", MAT_LETTER, shapes, photo=shapes.buffer(-0.01))
        R.write_part_files(part, out, f"letters_sheet_{k:02d}",
                           f"{SLUG} - letters sheet {k} ({len(sh)} letters) - {model.MATERIALS[MAT_LETTER]['label']}")
        layers = []
        for (tag, col, cnt), s in sh:
            dx, dy = s.bounds[0], s.bounds[1]
            layers += letter_layers(s, affinity.translate(cnt, dx, dy), col)
        fixkit_post._paint(shapes, layers, (255, 255, 255), 600 / 25.4,
                           os.path.join(out, f"letters_sheet_{k:02d}_print_600dpi.png"))
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = _csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
        f.write(f"\n# {sum(1 for m in man if m['status'] == 'OK')} names; {len(sheets)} nested letter sheet(s) "
                f"= ONE letter print layout for the batch; {len(sizes)} tray size(s) (fixed sky layouts).\n")
    return out, man, len(sheets)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Rainbow name puzzle: per-name frames + nested letter sheets")
    ap.add_argument("--csv", required=True, help="columns name [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man, ns = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:6]:7} {m['name']:12} {m['tray']:10} {m['files']}")
    print(f"{ns} letter sheet(s) ->", out)
    sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
