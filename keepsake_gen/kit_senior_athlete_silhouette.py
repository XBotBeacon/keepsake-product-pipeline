"""Advanced flat-pack kit: Senior Night athlete silhouette trophy (round 15 #203).

Concept (09_Ideabook/concepts/round15/PROMPT.md #203, written, no image): "The senior's own action pose
(a basketball player mid-jump shot) is cut as a silhouette from 3 mm red acrylic and layered over a black
acrylic shadow, with a big jersey number "23" and "SENIOR NIGHT — MARCUS HILL" engraved on the walnut base.
On a trophy shelf."

Build:
  * figure      red acrylic 3 mm (Ponoko): the athlete, ONE connected piece, every web >= 2 mm; the ball
                seams are frost-engraved.
  * shadow      black acrylic 3 mm (Ponoko): the same silhouette grown 2 mm and dropped 5 mm right /
                3.5 mm down (the offset shadow), a contact wedge under the lowest foot, a floor bar and two
                tabs. The red figure is stuck on its front with clear adhesive dots.
  * base        2 walnut 6.4 slabs (Ponoko), stepped 5 mm; the shadow's 2 tabs go through both (12.8 mm deep
                sockets, so the 6 mm figure stack stands firm). Top engraved with the big jersey number and
                the "SENIOR NIGHT — NAME" line.
Poses: senior_athlete_poses.py (hand-drawn basketball jump shot = default; soccer, volleyball, football,
softball), or the customer's own photo traced with trace_art.py (pose="art:<name>", see process_notes).

World: X right, -Y = front, Z up, mm. Upright parts are drawn in world (x, z) and posed upright(0, y_back, 0).

    python kit_senior_athlete_silhouette.py --csv seniors.csv [--name senior-night-2027]
        columns: name, number [, event, pose, figure, shadow, mirror, order_id]
    python kit_senior_athlete_silhouette.py --cost
    python kit_senior_athlete_silhouette.py --poses      (proof sheet of the pose library)

Blender (gloss red / black acrylic tints, render, GLB):
    blender -b --factory-startup --python blender_build.py -- --no-render senior-athlete-silhouette
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 senior-athlete-silhouette
"""
import os
import sys

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import costing
import fixkit_post
import geom as G
import model
import senior_athlete_poses as AP
from builders import flat, upright
from model import SLOT_CLEARANCE, Part, Product
from products import product

SLUG = "senior-athlete-silhouette"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# Ponoko 3 mm stock colours: name -> (material key, label, render key, Blender linear tint, roughness, coat)
COLOURS = {
    "red":    ("acrylic_red_3", "Cast acrylic, red 3 mm (Ponoko stock colour)", "burgundy_photo",
               (0.36, 0.004, 0.008), 0.18, 0.35),
    "black":  ("acrylic_black_3", "Cast acrylic, black gloss 3 mm (Ponoko stock colour)", "black_metal",
               (0.006, 0.006, 0.007), 0.08, 0.6),
    "blue":   ("acrylic_blue_3", "Cast acrylic, blue 3 mm (Ponoko stock colour)", "navy",
               (0.01, 0.06, 0.42), 0.08, 0.6),
    "green":  ("acrylic_green_3", "Cast acrylic, green 3 mm (Ponoko stock colour)", "forest_photo",
               (0.01, 0.22, 0.05), 0.08, 0.6),
    "purple": ("acrylic_purple_3", "Cast acrylic, purple 3 mm (Ponoko stock colour)", "navy",
               (0.10, 0.02, 0.30), 0.08, 0.6),
    "orange": ("acrylic_orange_3", "Cast acrylic, orange 3 mm (Ponoko stock colour)", "ochre_photo",
               (0.80, 0.17, 0.01), 0.08, 0.6),
    "yellow": ("acrylic_yellow_3", "Cast acrylic, yellow 3 mm (Ponoko stock colour)", "ochre_photo",
               (0.85, 0.55, 0.01), 0.08, 0.6),
    "white":  ("acrylic_white_3", "Cast acrylic, white 3 mm", "cream", (0.85, 0.85, 0.82), 0.12, 0.4),
    "gold":   ("acrylic_gold_3", "Mirror acrylic, gold 3 mm (Ponoko stock colour)", "gold_mirror", None, 0.08, 0.0),
}
for _n, (_k, _lab, _r, *_x) in COLOURS.items():
    model.MATERIALS.setdefault(_k, dict(t=3.0, label=_lab, render=_r, laser=True))
G.FONTS.setdefault("slab_xb", "ROCKEB.TTF")   # Rockwell Extra Bold, same key as kit_flip_scoreboard / senior story

# ---------------------------------------------------------------- customer data (exact concept text)
NAME = "MARCUS HILL"
NUMBER = "23"
EVENT = "SENIOR NIGHT"
POSE = "basketball"
FIGURE_COL, SHADOW_COL = "red", "black"

# ---------------------------------------------------------------- sizes (mm)
C = SLOT_CLEARANCE
TW = model.MATERIALS["walnut_6"]["t"]        # 6.4
TA = 3.0
FIG_H, FIG_W_MAX = 190.0, 150.0              # figure box (wide poses shrink to fit the width)
GROW, SH_DX, SH_DZ = 2.0, 5.0, -3.5          # shadow: outline growth + drop offset (right, down)
BAR_H = 8.0                                  # black floor bar above the base top
TAB_W = 24.0
BASE_W, BASE_D = 170.0, 90.0                 # bottom slab
STEP = 5.0                                   # top slab inset all round
TOP_W, TOP_D = BASE_W - 2 * STEP, BASE_D - 2 * STEP
Z_TOP = 2 * TW                               # base top surface (12.8)
Z_FLOOR = Z_TOP + BAR_H                      # where the lowest foot touches
Y_SH = 22.0                                  # back face of the black shadow
GLUE = 0.3                                   # adhesive dot gap between the layers
Y_FIG = Y_SH - TA - GLUE                     # back face of the red figure


def colour(name):
    if name not in COLOURS:
        raise ValueError(f"colour '{name}' is not a Ponoko 3 mm stock colour: {', '.join(COLOURS)}")
    return COLOURS[name]


# ---------------------------------------------------------------- figure + shadow
def figure_shape(pose=POSE, mirror=False):
    """(figure, details) in world (x, z): feet on Z_FLOOR, centred on x = 0, fitted in FIG_W_MAX x FIG_H."""
    if pose.startswith("art:"):
        g, det = traced_figure(pose[4:])
    else:
        g, det = AP.figure(pose, FIG_H, mirror=mirror)
        w = g.bounds[2] - g.bounds[0]
        if w > FIG_W_MAX:
            g, det = AP.figure(pose, FIG_H * FIG_W_MAX / w, mirror=mirror)
    x0, y0, x1, _ = g.bounds
    dx, dz = -(x0 + x1) / 2, Z_FLOOR - y0
    g = affinity.translate(g, dx, dz)
    det = affinity.translate(det, dx, dz) if det is not None and not det.is_empty else None
    return g, det


def traced_figure(name, web=2.0):
    """Production path: a customer's photo traced with trace_art.py (art/<name>.json), cleaned exactly like
    the drawn poses (closing + opening at the web, largest piece only)."""
    from trace_art import art
    g = art(name, height=FIG_H)
    w = g.bounds[2] - g.bounds[0]
    if w > FIG_W_MAX:
        g = art(name, width=FIG_W_MAX)
    r = web / 2 + 0.1
    g = g.buffer(r, 16).buffer(-r, 16).buffer(-r, 16).buffer(r, 16)
    if g.geom_type != "Polygon":
        g = max(g.geoms, key=lambda q: q.area)
    g = Polygon(g.exterior, [i for i in g.interiors if Polygon(i).area > 6.0])
    return g, None


def shadow_shape(fig):
    """Grown + dropped copy of the figure, a contact wedge under the lowest foot, floor bar, 2 tabs."""
    grown = fig.buffer(GROW, 16)
    drop = affinity.translate(grown, SH_DX, SH_DZ)
    x0, _, x1, _ = fig.bounds
    foot = fig.intersection(box(x0 - 1, Z_FLOOR - 1, x1 + 1, Z_FLOOR + 7.0))
    fx = (foot.bounds[0] + foot.bounds[2]) / 2
    wedge = unary_union([foot.buffer(GROW, 16), G.rect(26.0, 1.0, fx - 13.0 + SH_DX / 2, Z_FLOOR - 1.0)]).convex_hull
    bar_w = min(TOP_W - 16.0, max(110.0, x1 - x0 + 30.0))
    bar = G.rrect(bar_w, BAR_H + 2.0, 1.5, -bar_w / 2, Z_TOP).intersection(box(-1e3, Z_TOP, 1e3, Z_FLOOR))
    bar = unary_union([bar, G.rect(bar_w - 3.0, 0.01, -bar_w / 2 + 1.5, Z_FLOOR - 0.005)])
    tab_xs = (-bar_w * 0.3, bar_w * 0.3)
    tabs = [G.rect(TAB_W, Z_TOP - 0.4 + 0.5, x - TAB_W / 2, 0.4) for x in tab_xs]
    sh = unary_union([grown, drop, wedge]).intersection(box(-1e3, Z_FLOOR - 2.0, 1e3, 1e3))
    sh = unary_union([sh, bar] + tabs)
    sh = sh.buffer(1.2, 16).buffer(-1.2, 16)                       # clean the notches between the copies
    sh = unary_union([sh] + tabs).buffer(0)
    sh = G.drop_small_holes(sh, 12.0)
    return sh, tab_xs, bar_w


# ---------------------------------------------------------------- base
def engraving(name, number, event):
    """Top-slab engraving: the big jersey number and the event / name line (flat part coords = world x, y)."""
    num = G.text(number, "slab_xb", 26.0, 0, -15.0, "center", tracking=1.0, max_w=TOP_W - 30)
    line = f"{event} — {name}" if event else name
    txt = G.text(line, "sans_bold", 6.0, 0, -TOP_D / 2 + 6.5, "center", tracking=0.6, max_w=TOP_W - 14)
    nb = num.bounds
    rules = unary_union([G.rect(18.0, 2.0, nb[0] - 26.0, (nb[1] + nb[3]) / 2 - 1.0),
                         G.rect(18.0, 2.0, nb[2] + 8.0, (nb[1] + nb[3]) / 2 - 1.0)])
    return unary_union([num, txt, rules]), line


def base_parts(tab_xs, name, number, event):
    socket = unary_union([G.rect(TAB_W + C, TA + C, x - (TAB_W + C) / 2, Y_SH - TA - C / 2) for x in tab_xs])
    bottom = G.rrect(BASE_W, BASE_D, 6.0, -BASE_W / 2, -BASE_D / 2).difference(socket)
    top = G.rrect(TOP_W, TOP_D, 4.0, -TOP_W / 2, -TOP_D / 2).difference(socket)
    eng, line = engraving(name, number, event)
    return [
        Part("base_top", "walnut_6", top, engrave=eng, poses=[flat(0, 0, TW)],
             note=f"Walnut top slab, engraved \"{number}\" and \"{line}\"; 2 sockets for the shadow tabs. Glue "
                  "centred on the bottom slab, sockets aligned (a tab through both keeps them lined up)."),
        Part("base_bottom", "walnut_6", bottom, poses=[flat(0, 0, 0)],
             note="Walnut bottom slab (5 mm step all round); sockets continue through it. 4 felt pads underneath."),
    ], line


# ---------------------------------------------------------------- costing (costing.py rates)
RATE_ALIAS = {k: "acrylic_white_3" for _, (k, *_r) in COLOURS.items() if k not in costing.RATES}
HW_COST, BOX_COST = 1.10, 3.50
PRICE = 79


def cost(parts, price=PRICE, n=10):
    """costing.py method: bounding-box material x waste, cut length, $1 / sq in engraving; every part is
    Ponoko (priced at the costing.py Pololu-type rates, as the other round 15 kits); route minimum spread
    over a batch of n; hardware, box and card fee per unit."""
    tot, mats = 0.0, set()
    for p in parts:
        _, sqft, cut_rate = costing.RATES[RATE_ALIAS.get(p.material, p.material)][:3]
        x0, y0, x1, y1 = p.shape.bounds
        mat = (x1 - x0) / 25.4 * (y1 - y0) / 25.4 / 144 * costing.WASTE * sqft
        cut = p.shape.boundary.length / 25.4 * cut_rate
        eng = costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        tot += p.qty * (mat + cut + eng)
        mats.add(p.material)
    mn = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT["Pololu"] * (len(mats) - 1)
    fab = max(tot * n, mn) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = fab + HW_COST + BOX_COST + fee
    return unit, (price - unit) / price, tot


def price_for(parts, margin=0.5):
    p = 30.0
    while cost(parts, p)[1] < margin and p < 500:
        p += 1.0
    return p


# ---------------------------------------------------------------- product
def build(name=NAME, number=NUMBER, event=EVENT, pose=POSE, figure=FIGURE_COL, shadow=SHADOW_COL, mirror=False,
          post=True):
    fc, sc = colour(figure), colour(shadow)
    if fc[0] == sc[0]:
        raise ValueError("figure and shadow must be different colours")
    fig, det = figure_shape(pose, mirror)
    sh, tab_xs, bar_w = shadow_shape(fig)
    base, line = base_parts(tab_xs, name, number, event)
    pose_label = AP.POSES[pose][1] if pose in AP.POSES else "customer's own photo (traced)"
    parts = base + [
        Part("shadow", sc[0], sh, poses=[upright(0, Y_SH, 0)],
             note=f"{shadow.capitalize()} offset shadow + floor bar ({bar_w:.0f} mm) + 2 tabs through both base "
                  "slabs. The figure is stuck on its front."),
        Part("figure", fc[0], fig, engrave=det, engrave_render="eng_frost", poses=[upright(0, Y_FIG, 0)],
             note=f"{figure.capitalize()} athlete silhouette ({pose_label}), one piece, webs >= 2 mm"
                  + ("; ball seams frost-engraved on the front" if det is not None else "")
                  + ". Stick on the shadow with 6 clear adhesive dots, toe on the floor bar."),
    ]
    if post:
        fixkit_post.reset(SLUG)
        fixkit_post.tints(SLUG, {k: (list(t), r, c) for k, _l, _r, t, r, c in (fc, sc) if t is not None})

    fh = fig.bounds[3] - fig.bounds[1]
    H = max(fig.bounds[3], sh.bounds[3])
    unit, margin, fab = cost(parts, PRICE)
    p50 = price_for(parts)
    summary = (f"Senior Night trophy, {BASE_W:.0f} x {BASE_D:.0f} x {H:.0f} mm ({BASE_W / 25.4:.1f} x "
               f"{BASE_D / 25.4:.1f} x {H / 25.4:.1f} in). The senior's action pose ({pose_label.lower()}, "
               f"{fh:.0f} mm tall) is cut as one silhouette from 3 mm {figure} acrylic and layered over a {shadow} "
               f"acrylic offset shadow that stands on a {shadow} floor bar; a stepped walnut base is engraved with "
               f"the big jersey number \"{number}\" and \"{line}\".")
    hardware = [
        "6 x clear permanent adhesive dots 12 mm (e.g. Glue Dots High Tack, 0.3 mm) - figure onto the shadow",
        "Wood glue (Titebond II), 3 ml sachet - the two walnut slabs",
        "4 x self-adhesive felt pads 10 mm (under the base)",
    ]
    assembly = [
        "Peel the paper / film off both acrylic parts (front and back).",
        f"Glue the walnut top slab (engraved \"{number}\") centred on the bottom slab, with the 2 sockets lined "
        "up. Push the shadow's tabs through both slabs to align them while the glue grabs, then pull it out "
        "again and leave the base under a book for 30 minutes.",
        f"Lay the {shadow} shadow flat, floor bar toward you. Put the 6 adhesive dots on the back of the {figure} "
        "figure (one on the ball, hand, head, chest, hip and each leg), then set it on the shadow: the lowest toe "
        "sits on the floor bar and the even shadow edge shows on the upper left, the deeper drop shadow on the "
        "lower right. Press firmly for 30 seconds.",
        "Stick the 4 felt pads under the base. Push the shadow's 2 tabs down into the sockets until the floor bar "
        "sits on the walnut (figure to the front, engraving facing you).",
    ]
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut + engrave the 2 walnut slabs (engraving on the top one), cut the 2 acrylic layers (frost-engrave "
        "the ball seams on the figure); pack flat with the hardware bag | Ponoko (one order, 3 materials) |\n"
        "| Adhesive dots, glue sachet, felt pads (pre-counted bag) | Hardware supplier, drop-shipped to Ponoko or "
        "the packer |\n"
        "| Per order: name, number, event, pose or photo -> `python kit_senior_athlete_silhouette.py --csv "
        "orders.csv` (personalised figure / shadow / base-top files in 06_Production_Files/"
        "senior-athlete-silhouette/batch/) | Andrew (about 2 minutes for a library pose) |\n"
        "| Own-photo orders: cut the athlete out of the photo, trace, check the proof (see process notes) | "
        "Andrew (about 10-15 minutes per photo) |\n"
        "| Glue the base, stick the figure on, push in 2 tabs (about 10 minutes + 30 min glue) | Customer |\n\n"
        "Still needs Andrew's hands: the own-photo trace (rembg + trace_art.py + a look at the proof). Remove it "
        "with an upload form that runs the cut-out and trace and shows the customer the silhouette proof to "
        "approve; library poses need no hands at all.")
    return Product(
        SLUG, "Senior Night Athlete Silhouette Trophy", PRICE, "award", summary, parts,
        camera="front_3q", priority=1, hardware=hardware, assembly=assembly,
        sample_text=f"{number} / {line}",
        personalization=(
            "Name (up to ~22 characters), jersey number (1-3 characters), event line (default SENIOR NIGHT; e.g. "
            "SENIOR DAY, CLASS OF 2027 or empty), pose: the athlete's own photo (traced) or the library: "
            + ", ".join(f"{k} ({v[1].lower()})" for k, v in AP.POSES.items()) + ", optionally mirrored (left-"
            "handed / facing left); figure colour (school colour, Ponoko 3 mm stock: " + ", ".join(COLOURS) + ") "
            "and shadow colour (default black). Customer uploads: ONE full-body action photo, side-on, whole "
            "body and ball in frame, any size (phone photo is fine). CSV batch: python kit_senior_athlete_"
            "silhouette.py --csv orders.csv (columns name, number [, event, pose, figure, shadow, mirror, "
            "order_id]; pose = a library key or art:<traced name>)."),
        process_notes=(
            "Built 2026-10-30 from the written concept (no concept image, no Codex). The default figure is a "
            "hand-drawn basketball jump shot (senior_athlete_poses.py: a 2-D skeleton with real adult proportions "
            "posed by forward kinematics, dressed with tapered muscle-profile limbs and Catmull-Rom spline torso, "
            "face profile, sneakers, shorts and ball), plus 4 more library poses: soccer kick, volleyball spike, "
            "football catch, softball load. Each is closed and opened at 2.2 mm so it is ONE piece with every web "
            "and slit >= 2 mm. "
            "PRODUCTION SILHOUETTE FROM THE CUSTOMER'S PHOTO (the selling point; the library is the fallback): "
            "(1) save the upload as art/senior-athlete-silhouette/orders/<order>_photo.jpg; "
            "(2) cut the athlete out with rembg in its venv: C:\\Users\\you\\.venvs\\rembg\\Scripts\\rembg.exe "
            "i <photo> <cutout.png>; (3) turn the alpha into a pure black-on-white mask (alpha > 128 = black) "
            "saved as art/senior-athlete-silhouette/orders/<order>.png, painting out other players and the hoop "
            "and adding the ball if it is separated from the hands (it must touch the hand); (4) trace it: "
            "C:\\Users\\you\\.venvs\\rembg\\Scripts\\python.exe trace_art.py art/senior-athlete-silhouette/orders/"
            "<order>.png and check <order>_trace.png; (5) put pose = art:senior-athlete-silhouette/orders/<order> "
            "in the CSV. traced_figure() fits it in the same 150 x 190 mm box and applies the same 2 mm close/open "
            "cleanup and largest-piece rule; the lowest point always lands on the floor bar and the black contact "
            "wedge carries it, so an airborne pose still stands. Proof the result to the customer before cutting "
            "(fingers and flying hair are what the cleanup changes). "
            "STRUCTURE: the black shadow layer carries everything: the grown + dropped silhouette, a contact "
            "wedge under the lowest foot (so the figure is not hanging on a toe-sized neck), an 8 mm floor bar and "
            f"2 x {TAB_W:.0f} mm tabs that go 12.4 mm deep through both walnut slabs (12.8 mm). The red figure is "
            "stuck to it with 6 clear adhesive dots, making a 6 mm laminated stack (no solvent welding). "
            "VENDOR SPLIT: everything is Ponoko in one order: solid walnut 6.4 (base; Pololu has no walnut), red "
            "and black 3 mm acrylic (Ponoko stock colours; Pololu cuts only clear). 2 acrylic colours (rule <= 3). "
            "No UV print, so no $50 setup. "
            f"PRICE ${PRICE} (a guess at the Etsy senior-night market, $49-89 for custom silhouette trophies; "
            f"layered acrylic on walnut sits at the upper half). COST (costing.py rates, batch 10, Ponoko colour "
            f"acrylic at the 3 mm acrylic rate, walnut at the walnut_6 estimate, ${HW_COST:.2f} hardware, "
            f"${BOX_COST:.2f} flat mailer box, card fee): fabrication ${fab:.2f}, unit ${unit:.2f}, margin "
            f"{margin * 100:.1f}% at ${PRICE}; 50% needs ${p50:.0f}. The cost is mostly cut length (two figure "
            "outlines and two walnut slab outlines). "
            "FONTS (geom.FONTS keys, licence swap pending): number Rockwell Extra Bold (`slab_xb`, registered with "
            "setdefault as in kit_flip_scoreboard), name line Arial Bold (`sans_bold`). "
            "NEEDS A TEST CUT: tab fit (3.0 mm acrylic in 3.15 mm sockets through 2 slabs), the adhesive-dot bond "
            "red-to-black, and the 2 mm webs at the wrist and ankles in cast acrylic." + fulfil),
    )


@product
def senior_athlete_silhouette():
    return build()


# ---------------------------------------------------------------- CSV batch
def run_csv(path, name=None):
    import csv
    import r12_corp as R
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "name": r.get("name", ""), "number": r.get("number", ""), "pose": "", "files": "",
               "status": ""}
        try:
            nm = r["name"].upper()
            num = r.get("number", "").strip()
            ev = r.get("event", EVENT) if "event" in r else EVENT
            pose = (r.get("pose") or POSE).strip()
            if not pose.startswith("art:"):
                pose = pose.lower()
                if pose not in AP.POSES:
                    raise ValueError(f"unknown pose '{pose}' ({', '.join(AP.POSES)} or art:<traced name>)")
            mirror = r.get("mirror", "").lower() in ("1", "y", "yes", "true", "left")
            fig, shd = (r.get("figure") or FIGURE_COL).lower(), (r.get("shadow") or SHADOW_COL).lower()
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            d = os.path.join(out, f"{oid}_{R.tag(nm)[:30]}")
            os.makedirs(d, exist_ok=True)
            prod = build(nm, num, ev.upper(), pose, fig, shd, mirror, post=False)
            for p in prod.parts:
                if p.name in ("figure", "shadow", "base_top", "base_bottom"):
                    R.write_part_files(p, d, p.name,
                                       f"{SLUG} - {p.name} - {nm} {num} - {model.MATERIALS[p.material]['label']}")
            rec.update(pose=pose, files=os.path.basename(d),
                       status="OK" if len(num) <= 3 and len(nm) <= 22 else "CHECK: long name/number (shrunk to fit)")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:5]:6} {rec['files'] or '-':40} {rec['name']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print("->", out)
    return man


def pose_sheet(path=None):
    """Proof sheet of the pose library (figure over shadow, as cut)."""
    from PIL import Image, ImageDraw
    from geom import polys
    path = path or os.path.join(ROOT, "06_Production_Files", SLUG, "pose_library.png")
    S, cells = 3.0, []
    for k in AP.POSES:
        fig, det = figure_shape(k)
        sh, _, _ = shadow_shape(fig)
        x0, y0, x1, y1 = sh.bounds
        im = Image.new("RGB", (int((x1 - x0) * S) + 40, int((y1 - y0) * S) + 60), "white")
        d = ImageDraw.Draw(im)

        def f(c):
            return [((x - x0) * S + 20, (y1 - y) * S + 40) for x, y in c]
        for geo, col in ((sh, (20, 20, 22)), (fig, (196, 24, 34)), (det, (240, 190, 190))):
            for p in polys(geo) if geo is not None else []:
                d.polygon(f(p.exterior.coords), fill=col)
                for r in p.interiors:
                    d.polygon(f(r.coords), fill="white")
        d.text((10, 10), f"{k}: {AP.POSES[k][1]}  ({fig.bounds[2] - fig.bounds[0]:.0f} x "
                         f"{fig.bounds[3] - fig.bounds[1]:.0f} mm)", fill="black")
        cells.append(im)
    W = sum(c.size[0] for c in cells) + 20 * len(cells)
    H = max(c.size[1] for c in cells)
    sheet = Image.new("RGB", (W, H), "white")
    x = 0
    for c in cells:
        sheet.paste(c, (x, H - c.size[1]))
        x += c.size[0] + 20
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)
    print("->", path)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Senior Night athlete silhouette: personalised files per CSV row")
    ap.add_argument("--csv", help="columns name, number [, event, pose, figure, shadow, mirror, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--cost", action="store_true", help="print the cost estimate for every pose")
    ap.add_argument("--poses", action="store_true", help="write the pose library proof sheet")
    a = ap.parse_args()
    if a.cost:
        for k in AP.POSES:
            p = build(pose=k, post=False)
            u, m, fab = cost(p.parts)
            print(f"{k:11} fab ${fab:6.2f} unit ${u:6.2f} margin {m * 100:5.1f}% at ${PRICE}; 50% needs "
                  f"${price_for(p.parts):.0f}")
            for q in p.parts:
                print(f"     {q.name:12} cut {q.shape.boundary.length:6.0f} mm  eng {costing.engrave_sqin(q.engrave):4.2f} sqin")
    elif a.poses:
        pose_sheet()
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"].startswith(("OK", "CHECK")) for m in man) else 1)
    else:
        ap.print_help()
