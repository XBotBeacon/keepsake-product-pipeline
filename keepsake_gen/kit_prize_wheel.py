"""Kit: countertop spin-to-win prize wheel (concept round3 #19). B2B: sold to cafes and events.

Layout (world mm, X right, -Y toward the viewer, Z up). Wheel centre at (0, *, ZC).

  Behind -> front:
    upright_doubler   walnut 6   Y  12.8 ..  6.4   glued behind post + band (axle and seam)
    stand_post +      walnut 6   Y   6.4 ..  0.0   post + base band (split at z=150 with a dovetail
    stand_base_band                                key; the doubler laps the seam), 2 cross-lap feet
    (6 mm nylon spacer on the axle bolt, wheel spins on a 608 bearing)
    wheel_back_disc   walnut 6   Y  -3.4 .. -9.8   2 half discs, seam vertical
    wheel_face_print  white acr 3 Y -9.8 .. -12.8  2 halves, UV printed segments + labels (Pololu)
    wheel_segment_frame walnut 3 Y -12.8 .. -16.0  2 halves (seam along a spoke), 8 windows
    wheel_front_rim   walnut 6   Y -16.0 .. -22.4  2 half rings, seam horizontal
    hub_cap           birch 6    Y -16.0 .. -22.0  covers the hub and the bearing
    flapper           clear acr 3 Y -25.0 .. -28.0 hangs on a brass standoff above the wheel

Wheel parts > 400 mm are split into halves (a 406 mm disc does not fit a 600 x 400 sheet);
the three seams are staggered (90, 22.5 and 0 deg) so the glued stack is stiff.

Segment labels are a parameter: edit LABELS (any 4-12 entries) and re-run
`python run_kits.py prize-wheel`, or call build(labels=[...]).
"""
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product, trimesh2d
from products import product

PROD_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                        "06_Production_Files"))

# ---------------------------------------------------------------- parameters
LABELS = ["FREE COFFEE", "10% OFF", "SPIN AGAIN", "FREE PASTRY",
          "TRY AGAIN", "SIZE UP", "FREE SHOT", "JACKPOT"]      # clockwise from the top
# "top": every label reads upright when its segment stops under the flapper (functional).
# "level": labels upright in the photo pose (as drawn in the concept picture).
LABEL_ORIENT = "top"

# FIX 2026-10-29 (audit 1, kit 18): the 8 coloured acrylic wedges (8 sheet colours) and the
# acetal flapper are gone. All segment colours and labels are UV printed (Pololu) on ONE white
# 3 mm acrylic disc (2 halves, one print layout) that sits behind the walnut frame, so the
# colours show through the frame windows between walnut spokes as before.
# Print colours in segment order (cycled if there are more labels):
# (tag, name, print hex, fallback render key, label printed dark?)
PRINT_COLOURS = [
    ("cream",    "cream",    "#EFE4CC", "cream",          True),
    ("amber",    "amber",    "#E3A008", "ochre_photo",    True),
    ("emerald",  "emerald",  "#1E7B3A", "forest_photo",   False),
    ("peach",    "peach",    "#F0A08A", "pink_photo",     True),
    ("ruby",     "ruby",     "#A3122A", "burgundy_photo", False),
    ("sapphire", "sapphire", "#1F4FA0", "navy",           False),
    ("amethyst", "amethyst", "#6A3FB5", "tassel",         False),
    ("orange",   "orange",   "#E0561B", "rust_photo",     False),
]
TEXT_DARK = ("text", "walnut brown", "#4A2A17", "eng_dark")   # labels on light segments
# labels on dark segments are left unprinted: the white acrylic reads as the concept's cream text
MATERIALS.setdefault("acrylic_white_3_uv", dict(
    t=3.0, label='Cast acrylic, white 3 mm, UV colour printed (Pololu)', render="cream", laser=True))

W6, W3, MP, FLAP, FACE = "walnut_6", "walnut_3", "birch_6", "acrylic_clear_3", "acrylic_white_3_uv"
T6 = MATERIALS[W6]["t"]          # 6.4
T3 = MATERIALS[W3]["t"]          # 3.2
TF = MATERIALS[FACE]["t"]        # 3.0
TA = 3.0
C = SLOT_CLEARANCE

# ---------------------------------------------------------------- dimensions
R = 203.0                # wheel outer radius (406 mm = 16 in)
R_RIM_IN = 174.0         # inner edge of the front rim
R_WIN_OUT = 176.0        # frame windows (rim overlaps 2 mm and traps the wedges)
R_WIN_IN = 34.0          # frame hub radius
R_HUB = 38.0             # birch hub cap (covers the hub and bearing)
HUB_HOLE = 20.0          # clears the M8 acorn nut
SPOKE = 8.0              # walnut spoke width between segments
R_PEG = 190.5            # peg circle
PEG_D, PEG_L = 6.0, 30.0
BEARING_D, BEARING_W = 22.0, 7.0   # 608ZZ
ZC = 283.0               # wheel centre height (wheel bottom 80 mm above the counter)

# Y planes
Y_GAP = 3.4
Y_BACK = -Y_GAP                      # back face of the wheel
Y_FACE = Y_BACK - T6                 # -9.8   printed white disc
Y_FRAME = Y_FACE - TF                # -12.8
Y_RIM = Y_FRAME - T3                 # -16.0
Y_FRONT = Y_RIM - T6                 # -22.4
Y_FLAP = -25.0                       # flapper back face (25 mm standoff)
FACE_SEAM = 22.5                     # printed disc seam: along a spoke, hidden under it

# stand
BAND_W, BAND_H = 340.0, 120.0
POST_W = 90.0
PIVOT_Z = ZC + R + 35.0              # 521: flapper pivot
POST_TOP = PIVOT_Z + POST_W / 2      # 566
FOOT_L, FOOT_H = 200.0, 120.0
FOOT_Y0 = -110.0                     # foot front edge (world Y)
FOOT_X = 150.0                       # foot centre planes at x = +/-150
FLAP_L = 56.0                        # pivot -> tip
# upright split (post / base band) so every part fits 305 x 508 mm
SEAM_Z = BAND_H + 30.0               # 150: above the 25 mm fillets, post is a plain 90 mm bar here
DOVE_NECK, DOVE_W, DOVE_D = 30.0, 42.0, 16.0   # dovetail key on the post foot
DBL_BOT, DBL_TOP = SEAM_Z - 60.0, ZC + 65.0     # doubler laps 60 mm over the band


# ---------------------------------------------------------------- UV print helpers
class PrintedProduct(Product):
    """Product whose UV-printed parts carry the print area in Part.photo (PHOTO_AREA layer in the
    production files) and colour separations in Part.uv_layers [(render key, geom, tag)]. In the
    3D model each separation is a 0.12 mm render-only overlay on the printed face (object name
    '<part>_print_<tag>', recoloured to the print hex by prize_wheel_blender.py) instead of the
    photo placeholder. Overlays have no production file and no cost."""

    def to_json(self):
        d = super().to_json()
        extra = []
        for p, pj in zip(self.parts, d["parts"]):
            if "uv" not in p.material or not getattr(p, "uv_layers", None):
                continue
            pj["photo"] = None
            for rk, art, tag in p.uv_layers:
                poses = []
                for q in p.poses:
                    off = _rot_xyz(q.rot, (0.0, 0.0, p.t))
                    poses.append({"loc": [q.loc[i] + off[i] for i in range(3)], "rot": list(q.rot)})
                extra.append({"name": f"{p.name}_print_{tag}", "material": p.material, "render": rk,
                              "t": 0.12, "shape": trimesh2d(art), "engrave": None, "engrave_face": "top",
                              "photo": None, "engrave_left": None, "engrave_render": None,
                              "engrave_right": None, "engrave_upper": None, "grooves": None, "poses": poses})
        d["parts"] += extra
        return d


def _rot_xyz(rot, v):
    """Rotate vector v by a Blender XYZ euler (degrees)."""
    x, y, z = v
    rx, ry, rz = (math.radians(a) for a in rot)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    return x, y, z


def write_print_art(slug, part, seps):
    """Colour print file for the UV printer: <slug>__<part>__UV-PRINT-ART.svg in the part's
    production frame (same origin as its DXF/SVG), each separation filled with its hex colour."""
    from export import _svg_path
    minx, miny, maxx, maxy = part.shape.bounds
    W, H = maxx - minx, maxy - miny
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" '
           f'viewBox="0 0 {W:.3f} {H:.3f}">',
           f"<title>{slug} - {part.name} - UV colour print art (front face, not mirrored)</title>",
           "<!-- 1 unit = 1 mm, same origin as the part's cut file. Print each fill colour as drawn; "
           "unfilled areas stay white acrylic. The blue hairline is the cut outline, for registration only. -->"]
    for hexc, g in seps:
        g = affinity.translate(g, -minx, -miny)
        out.append(f'<path d="{_svg_path(g, H)}" fill="{hexc}" fill-rule="evenodd" stroke="none"/>')
    out.append(f'<path d="{_svg_path(affinity.translate(part.shape, -minx, -miny), H)}" fill="none" '
               f'stroke="#0000FF" stroke-width="0.05"/>')
    out.append("</svg>")
    d = os.path.join(PROD_DIR, slug)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{slug}__{part.name}__UV-PRINT-ART.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))


# ---------------------------------------------------------------- helpers
def pol(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def sector(r0, r1, a0, a1, n=64):
    pts = [pol(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts += [pol(r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    return Polygon(pts)


def seg_angles(n):
    """Centre angle of each segment (deg, CCW from +X in the front view); segment 0 at the top,
    then clockwise as seen from the front."""
    return [90.0 - 360.0 / n * k for k in range(n)]


def spoke_angles(n):
    return [a + 180.0 / n for a in seg_angles(n)]


def peg_holes(n):
    return unary_union([G.circle(*pol(R_PEG, a), PEG_D / 2, 24) for a in spoke_angles(n)])


def half(full, seam_deg):
    """Rotate so the seam lies on the X axis and keep the upper half (canonical half part)."""
    g = affinity.rotate(full, -seam_deg, origin=(0, 0))
    return g.intersection(box(-R - 1, 0, R + 1, R + 1)).buffer(0)


def wheel_pose(y_back, rot_deg):
    """Upright part whose local origin is the wheel centre, turned rot_deg in its own plane."""
    return Pose((0.0, y_back, ZC), (90.0, -rot_deg, 0.0))


def window(n, k):
    a = seg_angles(n)[k]
    half_a = 180.0 / n
    sec = sector(R_WIN_IN, R_WIN_OUT, a - half_a - 2, a + half_a + 2)
    spokes = unary_union([LineString([(0, 0), pol(R + 5, s)]).buffer(SPOKE / 2, cap_style="flat")
                          for s in (a - half_a, a + half_a)])
    w = sec.difference(spokes)
    w = max(G.polys(w), key=lambda p: p.area)
    return w.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")


# ---------------------------------------------------------------- labels
def _wrap_options(label):
    words = label.split()
    opts = [[label]]
    if len(words) == 2:
        opts.append(words)
    elif len(words) > 2:
        best = min(range(1, len(words)),
                   key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
        opts.append([" ".join(words[:best]), " ".join(words[best:])])
    return opts


def fit_label(label, n, font="sans", track=0.8):
    """Largest cap height that fits the wedge (canonical: wedge pointing up, text upright)."""
    half_a = math.radians(180.0 / n)
    edge_off = (SPOKE / 2 + 0.15) / math.cos(half_a)

    def halfw(y):
        return y * math.tan(half_a) - edge_off - 4.0

    best = None
    for lines in _wrap_options(label):
        w10 = [G.text_width(s, font, 10.0) for s in lines]
        for cap10 in range(180, 70, -5):
            cap = cap10 / 10
            pitch = cap * 1.45
            H = cap + pitch * (len(lines) - 1)
            ws = [w * cap / 10 + track * (len(s) - 1) for w, s in zip(w10, lines)]
            ok_yc = None
            for yc in range(128, 80, -2):
                top = yc + H / 2
                good = True
                for i, w in enumerate(ws):
                    yb = top - cap - i * pitch
                    if yb < R_HUB + 18 or w / 2 > halfw(yb) or math.hypot(w / 2, yb + cap) > R_RIM_IN - 9:
                        good = False
                        break
                if good:
                    ok_yc = yc
                    break
            if ok_yc is not None:
                if best is None or cap > best[0] * (1.12 if len(lines) > len(best[1]) else 1.0):
                    best = (cap, lines, ok_yc)
                break
    if best is None:
        raise ValueError(f"label {label!r} does not fit a segment; shorten it")
    cap, lines, yc = best
    pitch = cap * 1.45
    top = yc + (cap + pitch * (len(lines) - 1)) / 2
    geo = unary_union([G.text(s, font, cap, 0.0, top - cap - i * pitch, "center", track)
                       for i, s in enumerate(lines)])
    return geo, cap, lines


# ---------------------------------------------------------------- parts
def wheel_parts(labels):
    n = len(labels)
    pegs = peg_holes(n)
    bore = G.circle(0, 0, BEARING_D / 2, 48)
    disc = G.circle(0, 0, R, 180)
    parts = []

    back = disc.difference(pegs).difference(bore)
    parts.append(Part("wheel_back_disc_half", W6, half(back, 90.0),
                      poses=[wheel_pose(Y_BACK, 90.0), wheel_pose(Y_BACK, 270.0)],
                      note="2 identical halves, seam vertical. Bearing pocket in the centre"))

    wins = unary_union([window(n, k) for k in range(n)])
    frame = disc.difference(wins).difference(pegs).difference(bore)
    seam = spoke_angles(n)[0] % 180.0
    parts.append(Part("wheel_segment_frame_half", W3, half(frame, seam),
                      poses=[wheel_pose(Y_FRAME, seam), wheel_pose(Y_FRAME, seam + 180.0)],
                      note="2 identical halves, seam along a spoke; the windows hold the acrylic segments"))

    rim = disc.difference(G.circle(0, 0, R_RIM_IN, 180)).difference(pegs)
    parts.append(Part("wheel_front_rim_half", W6, half(rim, 0.0),
                      poses=[wheel_pose(Y_RIM, 0.0), wheel_pose(Y_RIM, 180.0)],
                      note="2 identical half rings, seam horizontal; 8 brass pegs press through"))

    parts.append(Part("hub_cap", MP, G.circle(0, 0, R_HUB, 64).difference(G.circle(0, 0, HUB_HOLE / 2, 48)),
                      poses=[wheel_pose(Y_RIM, 0.0)],
                      note="Glued on the frame hub; holds the bearing and the segment tips"))

    # printed face: one white disc (2 halves), all segment colours + labels UV printed on it
    layers = {}                      # tag -> (render key, [geoms])
    caps = []
    for k, lab in enumerate(labels):
        a = seg_angles(n)[k]
        rot = a - 90.0
        half_a = 180.0 / n
        tag, cname, hexc, rk, dark = PRINT_COLOURS[k % len(PRINT_COLOURS)]
        txt, cap, lines = fit_label(lab, n)
        caps.append(cap)
        txt = affinity.rotate(txt, rot, origin=(0, 0))
        if LABEL_ORIENT == "level":
            txt = affinity.rotate(txt, -rot, origin=txt.centroid)
        # colour runs 2 mm under the walnut spokes / hub / rim (bleed): seams are never visible
        colour = sector(R_WIN_IN - 2.0, R_WIN_OUT + 2.0, a - half_a, a + half_a).difference(txt)
        layers.setdefault(tag, (rk, []))[1].append(colour)
        if dark:
            layers.setdefault(TEXT_DARK[0], (TEXT_DARK[3], []))[1].append(txt)
    face = disc.difference(pegs).difference(bore)
    face_seam = spoke_angles(n)[2] % 180.0
    for i, s in enumerate((face_seam, face_seam + 180.0)):
        shape = half(face, s)
        uv = []
        for tag, (rk, gs) in layers.items():
            g = half(unary_union(gs), s).intersection(shape)
            if not g.is_empty and g.area > 1.0:
                uv.append((rk, g, tag))
        p = Part(f"wheel_face_print_half_{'AB'[i]}", FACE, shape,
                 photo=unary_union([g for _, g, _ in uv]), poses=[wheel_pose(Y_FACE, s)],
                 note=f"White 3 mm acrylic, UV colour printed on the FRONT face (PHOTO_AREA layer = print "
                      f"area; colour separations in the process notes). Half {'AB'[i]} of the printed disc; "
                      f"seam along a spoke, hidden behind the walnut frame. Label cap height "
                      f"{min(caps):.1f}-{max(caps):.1f} mm.")
        p.uv_layers = uv
        parts.append(p)
    return parts


def stand_parts():
    s = 6.4 + C
    band = G.rect(BAND_W, BAND_H, -BAND_W / 2, 0)
    post = unary_union([G.rect(POST_W, PIVOT_Z, -POST_W / 2, 0), G.circle(0, PIVOT_Z, POST_W / 2, 64)])
    up = unary_union([band, post])
    # concave fillets where the post meets the band
    up = up.buffer(25, join_style="round").buffer(-25, join_style="round")
    up = unary_union([up, band])   # keep the band's own corners square at the bottom
    up = up.buffer(-4, join_style="round").buffer(4, join_style="round")  # soften outer corners
    slots = unary_union([G.rect(s, FOOT_H / 2, x - s / 2, -1) for x in (-FOOT_X, FOOT_X)])
    relief = G.rect(250.0, 8.0, -125.0, -1)
    holes = unary_union([G.circle(0, ZC, 4.25, 32), G.circle(0, PIVOT_Z, 2.25, 24)])
    upright = up.difference(slots).difference(relief).difference(holes)
    # The one-piece upright (340 x 566) does not fit Pololu's 305 x 508 mm sheet, so it is split
    # just above the base-band fillets: a dovetail key on the post drops into the band (in-plane,
    # glued), and the doubler behind the post is extended down across the seam as a glued lap.
    dove = Polygon([(-DOVE_NECK / 2, SEAM_Z + 0.01), (-DOVE_W / 2, SEAM_Z - DOVE_D),
                    (DOVE_W / 2, SEAM_Z - DOVE_D), (DOVE_NECK / 2, SEAM_Z + 0.01)])
    big = 1000.0
    post = unary_union([upright.intersection(box(-big, SEAM_Z, big, big)), dove]).buffer(0)
    band_p = upright.intersection(box(-big, -big, big, SEAM_Z)).difference(
        dove.buffer(0.05, join_style="mitre")).buffer(0)
    p_up = Part("stand_post", W6, post, poses=[Pose((0.0, T6, 0.0), (90, 0, 0))],
                note="Post behind the wheel; the dovetail key at its foot drops into the base band "
                     "(glue), the doubler laps the seam from behind")
    p_band = Part("stand_base_band", W6, band_p, poses=[Pose((0.0, T6, 0.0), (90, 0, 0))],
                  note="Base band; dovetail socket takes the post, bottom slots cross-lap with the two feet")

    dbl = G.rrect(POST_W, DBL_TOP - DBL_BOT, 10.0, -POST_W / 2, DBL_BOT).difference(
        G.circle(0, ZC, 4.25, 32))
    p_dbl = Part("upright_doubler", W6, dbl, poses=[Pose((0.0, 2 * T6, 0.0), (90, 0, 0))],
                 note="Glued behind the post AND the base band: laps the post/band seam and backs the "
                      "axle hole (12.8 mm of wood for the M8 bolt)")

    y_up0 = 0.0 - FOOT_Y0              # local x of the upright's front face
    foot = Polygon([(0, 0), (FOOT_L, 0), (FOOT_L - 55, FOOT_H), (y_up0 - 25, FOOT_H)])
    foot = foot.buffer(-5, join_style="round").buffer(5, join_style="round")
    fslot = G.rect(s, FOOT_H / 2 + 1, y_up0 - C / 2, FOOT_H / 2)
    frelief = G.rect(FOOT_L - 80, 6.0, 40.0, -1)
    foot = foot.difference(fslot).difference(frelief)
    p_foot = Part("stand_foot", W6, foot,
                  poses=[Pose((x - T6 / 2, FOOT_Y0, 0.0), (90, 0, 90)) for x in (-FOOT_X, FOOT_X)],
                  note="2 identical feet; slot down from the top cross-laps with the upright")
    return [p_up, p_band, p_dbl, p_foot]


def flapper_part():
    tip_w = 6.0          # blunt 6 mm tip (was 3 mm in acetal): acrylic must not have a fragile point
    pts = [(-12, 0), (-10, -FLAP_L + 16), (-tip_w / 2, -FLAP_L + 3.0), (tip_w / 2, -FLAP_L + 3.0),
           (10, -FLAP_L + 16), (12, 0)]
    body = unary_union([Polygon(pts), G.circle(0, 0, 12, 48)])
    body = body.buffer(2.5, join_style="round").buffer(-2.5, join_style="round")
    body = body.difference(G.circle(0, 0, 2.6, 24))      # 5.2 mm pivot hole, swings free on M4
    return Part("flapper", FLAP, body, poses=[Pose((0.0, Y_FLAP, PIVOT_Z), (90, 0, 0))], count=2,
                note="Clear 3 mm cast acrylic (Pololu). It hangs free on the brass pivot and the pegs "
                     "swing it aside (it does not flex), so a stiff material works; a spare is in the "
                     "kit (count 2) because acrylic can chip if the wheel is slammed.")


def components(n):
    out = []
    pegs = [pol(R_PEG, a) for a in spoke_angles(n)]
    out.append(Component("brass_peg_pin", "cyl", (PEG_D / 2, PEG_L), "brass",
                         [Pose((x, Y_BACK, ZC + z), (90, 0, 0)) for x, z in pegs]))
    out.append(Component("bearing_608zz", "cyl", (BEARING_D / 2 - 0.05, BEARING_W), "brushed_alu",
                         [Pose((0, Y_RIM + BEARING_W, ZC), (90, 0, 0))]))
    out.append(Component("axle_spacer_rear_6mm", "cyl", (6.0, 6.0),
                         "cream", [Pose((0, 0.0, ZC), (90, 0, 0))]))
    out.append(Component("axle_spacer_front_3mm", "cyl", (6.0, 3.0), "cream",
                         [Pose((0, Y_RIM, ZC), (90, 0, 0))]))
    out.append(Component("acorn_nut_m8_brass", "cyl", (7.2, 8.0), "brass",
                         [Pose((0, Y_RIM - 3.0, ZC), (90, 0, 0))]))
    out.append(Component("acorn_nut_dome", "cyl", (5.5, 4.0), "brass",
                         [Pose((0, Y_RIM - 11.0, ZC), (90, 0, 0))]))
    out.append(Component("axle_bolt_head_m8", "cyl", (6.5, 5.5), "brushed_alu",
                         [Pose((0, 2 * T6, ZC), (-90, 0, 0))]))
    out.append(Component("flapper_standoff_m4x25", "cyl", (3.5, 25.0), "brass",
                         [Pose((0, 0.0, PIVOT_Z), (90, 0, 0))]))
    out.append(Component("flapper_pivot_screw_head", "cyl", (4.0, 2.6), "brass",
                         [Pose((0, Y_FLAP - 1.5, PIVOT_Z), (90, 0, 0))]))
    out.append(Component("standoff_rear_screw_head", "cyl", (3.6, 2.4), "brass",
                         [Pose((0, T6, PIVOT_Z), (-90, 0, 0))]))
    return out


FULFILMENT = """

## Fulfilment / touch points

| Step | Who |
|---|---|
| Cut walnut 6.4 mm (back disc halves, rim halves, post, base band, doubler, 2 feet) and walnut 3.2 mm (frame halves) | Ponoko (solid walnut; every walnut part is inside its 295 x 508 mm limit) |
| Cut the 2 white acrylic disc halves and UV colour print them from the `__UV-PRINT-ART.svg` files (one layout, both halves); cut the birch 6 mm hub cap and the 2 clear 3 mm flappers | Pololu |
| Brass pegs (6 x 30 mm dowel pins), 608ZZ bearing, M8 x 50 bolt / acorn nut / nylon spacers, M4 brass standoff + 2 screws + nylon washer, felt pads, wood glue, gel CA | Hardware supplier (McMaster-Carr / Amazon Business), drop-shipped in bulk and packed into each kit as one pre-counted hardware bag |
| Custom labels for a business order: edit `LABELS` in `kit_prize_wheel.py`, re-run `python run_kits.py prize-wheel`, send the 2 print-art SVGs to Pololu | Andrew (about 5 minutes per order) |
| Glue the wheel stack, press the bearing and pegs, assemble the stand | Customer (the cafe / event organiser) |

No sanding, staining, painting or paint-fill by anyone; only the customer glues. Walnut comes off the laser finished, the colours are printed.

Still needs Andrew's hands: (1) per-order label edits - remove it with an order form that writes the labels and runs the generator, or sell the default 8 labels as stock (printed in batches, one $50 setup per batch) and offer custom labels as a paid add-on; (2) pairing the Ponoko walnut, the Pololu printed parts and the hardware bag - ask Pololu to receive the Ponoko parcel and the hardware and pack the kit, or ship 2-3 parcels to the customer.
"""


def build(labels=None, slug="prize-wheel"):
    labels = list(labels or LABELS)
    n = len(labels)
    if not 4 <= n <= 12:
        raise ValueError("4 to 12 segments supported")
    parts = wheel_parts(labels) + stand_parts() + [flapper_part()]
    hexes = {c[0]: c[2] for c in PRINT_COLOURS}
    hexes[TEXT_DARK[0]] = TEXT_DARK[2]
    for p in parts:
        if getattr(p, "uv_layers", None):
            write_print_art(slug, p, [(hexes[tag], g) for _, g, tag in p.uv_layers])
    width = 2 * R
    height = POST_TOP
    return PrintedProduct(
        slug, "Spin-to-Win Prize Wheel", 189, "sign",
        f"Countertop spin-to-win prize wheel for cafes and events, {width:.0f} W x 196 D x "
        f"{height:.0f} H mm overall (16 x 7.7 x 22.3 in). A {width:.0f} mm (16 in) walnut wheel framing {n} "
        f"jewel-tone segments UV printed on one white acrylic disc "
        f"({', '.join(chr(34) + s + chr(34) for s in labels)}), "
        f"{n} brass peg pins in the rim, a birch hub spinning on a 608 ball bearing, and a clear acrylic "
        f"flapper that clicks over the pegs, on a slotted walnut stand (cross-lap feet, no tools "
        f"except one spanner).",
        parts, components=components(n), priority=1, camera="front_3q", stand="table",
        hardware=[
            f"{n} x brass dowel pin 6 mm x 30 mm (solid brass, press-fit pegs)",
            "1 x 608ZZ ball bearing (8 x 22 x 7 mm, shielded)",
            "1 x M8 x 50 mm hex bolt (zinc or stainless) - the axle (the wheel is 3 mm deeper than before)",
            "1 x M8 brass acorn (dome) nut",
            "2 x nylon round spacer 8 mm ID x 12 mm OD: one 6 mm long, one 3 mm long (touch only the bearing's inner ring)",
            "1 x M4 x 25 mm brass hex standoff (female-female) + 2 x M4 x 8 mm brass pan-head screws + 1 x M4 nylon washer (flapper pivot)",
            "4 x self-adhesive felt pads, 12 mm (under the feet)",
            "1 x wood glue, 1 oz",
            "1 x gel CA (super glue), 5 g - walnut to printed acrylic",
            "Tools the customer needs: 13 mm spanner, small hammer or mallet",
        ],
        assembly=[
            "Peel the protective film off the back of the two printed disc halves and both sides of the "
            "clear flappers (the printed front has no film).",
            "Upright: put glue in the dovetail socket at the top of the base band and drop the post's dovetail "
            "key into it from the front, faces flush. Then glue the doubler behind the post so it runs down "
            "across the seam onto the band, lining up the M8 holes (push the bolt through to align). Clamp "
            "for 1 hour on a flat table.",
            "Stand (after step 2 has dried): slide the two feet down onto the base band's bottom slots (cross-lap), feet pointing forward "
            "and back, slots meeting. Push until the bottoms are flush. Stick a felt pad under each foot end.",
            "Wheel back: lay the two back-disc halves on the table, flat edges together (vertical seam). "
            "Lay the two printed disc halves on top, printed side up, so the colours form the full wheel ("
            + labels[0] + " at the top) and the 8 peg holes and the centre bore line up (put two pegs in "
            "loosely as alignment pins). Lift each half, put 8-10 small dots of gel CA on the walnut, and lay "
            "it back on the pins.",
            "Put small dots of gel CA on the back of the two walnut frame halves (spokes, hub and outer ring "
            "only) and lay them on the printed disc, frame seam along a spoke, every window over one colour "
            "and the pegs as alignment pins. Weigh down flat for 15 minutes.",
            "Glue the birch hub cap on the centre of the frame, centred over the bore.",
            "Glue the two front-rim halves on top (seam horizontal) so they cover the outer edge of the "
            "colours. Line up the peg holes and weigh down for 1 hour.",
            "Tap the 8 brass pegs through the rim from the front until each is flush with the back face of the "
            "wheel (about 14 mm stands proud at the front).",
            "Press the 608 bearing into the bore from the back until it seats against the hub cap.",
            "Axle: push the M8 bolt through the doubler and post from the back, slide on the 6 mm nylon spacer, "
            "hang the wheel on the bolt through the bearing, add the 3 mm spacer and screw on the brass acorn "
            "nut. Tighten with a 13 mm spanner: the nut clamps only the bearing's inner ring, so the wheel "
            "still spins freely.",
            "Flapper: screw the brass standoff to the front of the post through the top hole from the back. "
            "Hang the flapper on it with the nylon washer and the second brass screw, snug but loose enough to "
            "swing. Its tip must hang between two pegs.",
            "Spin: the pegs flick the flapper aside and it snaps back with a click; the segment under its tip "
            "wins.",
        ],
        sample_text="Segments: " + ", ".join(labels),
        personalization=(f"Segment labels: a list of {n} short labels (about 12 characters each, one or two "
                         "words; the text auto-sizes to fit). Set LABELS in kit_prize_wheel.py or call "
                         "build(labels=[...]). Optional add-on: the business name engraved on the hub cap "
                         "or the post top."),
        process_notes=(
            "B2B product: sold to cafes, coffee shops and bakeries for counter promotions, and to event, "
            "trade-show and fundraiser organisers (custom labels per business). "
            "FIX 2026-10-29 (audit 1, kit 18; old module in _replaced/kit_prize_wheel_pre_fix.py): the 8 "
            "single-colour acrylic wedges (8 sheet colours) are replaced by ONE white 3 mm acrylic disc (2 "
            "halves, seam under a spoke) UV colour printed with all 8 jewel-tone segments and the labels, "
            "placed behind the unchanged walnut frame so the colours still show between walnut spokes. Labels "
            "are printed, not engraved: dark walnut-brown on the light segments, unprinted white acrylic on "
            "the dark ones (no Lacquer-Stik fill). The 1.5 mm acetal flapper is now clear 3 mm acrylic with a "
            "blunt 6 mm tip, with a spare (it hangs free on its pivot, so it never flexes); the maple hub cap "
            "is birch 6 mm. The wheel is 3 mm deeper (M8 x 50 axle instead of x 40). Print colours (sRGB): "
            "cream #EFE4CC, amber #E3A008, emerald #1E7B3A, peach #F0A08A, ruby #A3122A, sapphire #1F4FA0, "
            "amethyst #6A3FB5, orange #E0561B, label brown #4A2A17 (cycled for more than 8 labels). The "
            "print files are `prize-wheel__wheel_face_print_half_A/B__UV-PRINT-ART.svg` (front face, same "
            "origin as the cut files); the PHOTO_AREA layer of the cut files marks the printed area.\n\n"
            "Vendor split: Ponoko cuts all walnut (6.4 and 3.2 mm; Pololu has no walnut). Pololu cuts and UV "
            "prints the two white acrylic disc halves (one layout, one $50 setup per print batch; Pololu is the "
            "UV printer) and cuts the birch hub cap and the clear flappers, so the kit uses no Ponoko colour "
            "acrylic at all (was 8 colours + acetal from 2-3 suppliers).\n\n"
            "Price $189 kept (a guess at retail; commercial tabletop prize wheels sell for about $90-300). "
            "costing.py-method estimate (scratch cost_kit, batch of 10, unverified rates, Ponoko assumed at "
            "costing.py's walnut rates, UV $15/sq ft + $50 setup): about $290 per kit incl. ~$22 hardware/box "
            "and the card fee (old build ~$293): no margin at $189 at these rates. The walnut wheel (back disc, "
            "rim and frame halves, ~$139) dominates; custom labels add a $50 print setup per order unless "
            "batched. Get a real Ponoko + Pololu quote before pricing. "
            "SHEETS (305 x 508 mm; every part fits): walnut 6.4 mm x 4 (back-disc halves 406 x 203; rim halves "
            "with the feet and doubler nested inside the ring; base band 340 x 150 + post 90 x 432, split with a "
            "dovetail key and a glued doubler lap), walnut 3.2 mm x 1 (frame halves), white acrylic 3 mm x 2 "
            "(disc halves 406 x 203), birch 6 mm offcut (hub cap), clear acrylic 3 mm offcut (2 flappers). "
            "RENDER: the print colours are applied by `prize_wheel_blender.py` after blender_build (no jewel "
            "render keys exist); the white disc shows as a thin light line between the walnut layers at the "
            "wheel edge. "
            "DIFFERENCES FROM THE CONCEPT: labels default to 'upright at the top' (each label reads upright "
            "when it stops under the flapper), so in the photo pose the lower labels are rotated; set "
            "LABEL_ORIENT = 'level' for the picture's look. "
            "NEEDS A TEST CUT: 608 bearing press-fit in the 22.0 mm bore through walnut + acrylic, 6 mm pegs in "
            "6.0 mm holes (kerf-dependent snug fit), print registration on the disc halves (colour bleeds 2 mm "
            "under the spokes, so +/-1 mm is hidden), and the 6.55 mm cross-lap slots."
            + FULFILMENT),
    )


@product
def prize_wheel():
    return build(LABELS)
