"""Niche kit (2026-12, senior-living and apartment residents): no-nail over-door name plaque.

Concept: 09_Ideabook/image_queue/out/concept/no-nail-door-plaque/main.png - a birch bracket-shaped plaque with a
stepped (layered) birch rim, a walnut name band across the middle engraved "RUTH & WALTER" in bold black caps,
"APT 212" engraved below, small leaf sprigs above and below, and a birch hook rising from the top that goes over
the door, so no nails or screws.

Distinct from office-door-sign (screwed-on office sign with slider), classroom-door-sign (pencil cut-out),
address-plaque (wall house number on standoffs) and monogram-door-hanger (acrylic wreath hung from a ribbon):
this is a resident name plaque that hangs over the top of an apartment door, sized for older eyes.

Parts (two vendors, four pieces):
  plaque      birch 3, 220 x 90 mm body + 26 mm hook strap rising 42 mm (the front leg of the hook);
              engraved APT line + leaf sprigs.
  band        walnut 3.2, 204 x 30 mm, glued on the plaque; engraved name, 16 mm bold caps.
  hook_top    birch 3, 26 x 58 mm bridge that lies on top of the door; three tenon slots.
  hook_back   birch 3, 26 x 32 mm back leg behind the door.

PRICE FIT: the first build (stepped two-layer birch rim, bottom sprig, 34 mm hook) cost $29.41 at batch 10
(36% at $46). The niche sells at $20-40, so the rim layer and the bottom sprig were dropped and the top sprigs
and the hook made smaller rather than pricing it at $59.

Two-size over-door hook (35-45 mm doors): the bridge has two slots for the back leg. Near slot = doors
35-40 mm (1-3/8 to 1-9/16 in, standard interior / many apartment doors); far slot = doors 40-46 mm
(1-9/16 to 1-3/4 in, standard entry doors). The customer measures the door and glues the back leg into the
matching slot; the 0-5 mm play left is taken up by a felt dot on the back leg.

World: plaque centred on x = 0, front toward -Y, bottom edge at z = 0, leaning back on a shelf, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString
from shapely.ops import unary_union

import costing
import geom as G
import r12_corp as R
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "no-nail-door-plaque"
NAME, APT = "RUTH & WALTER", "APT 212"
MAT_B, MAT_BAND = "birch_3", "walnut_3"
tb, tw = T(MAT_B), T(MAT_BAND)

W, H = 220.0, 90.0                     # plaque body (spec)
LOBE_Z0, LOBE_H, LOBE_R = 22.0, 54.0, 22.0     # side lobes (full width) at band height
DOME_RX, DOME_RY, DOME_CZ = 84.0, 47.0, 44.0   # central dome (ellipse clipped to the body height)
BAND_W, BAND_H, BAND_R, BAND_Z = 204.0, 30.0, 9.0, 37.0
NAME_CAP, NAME_MAXW = 16.0, 186.0
APT_CAP = 12.0
FONT = "clean_bold"                    # Outfit SemiBold (OFL): rounded heavy sans like the concept
BOLD = 0.35                            # faux-bold offset (mm): heavier strokes for senior readability

STRAP_W, LEG_H = 26.0, 42.0            # hook strap width; strap rises LEG_H above the plaque top
TEN_W = 14.0                           # tenon width on the strap / back leg (3 mm tall = bridge thickness)
BACK_LEG = 32.0                        # back leg length below the bridge
DOORS = (40.0, 46.0)                   # back-leg slot positions = largest door each slot takes
BR_FRONT = 3.0                         # bridge web in front of the strap
HW_COST = 0.40                         # ESTIMATE: wood-glue sachet $0.30 + 2 felt dots $0.10
BOX_COST = 1.50                        # ESTIMATE: flat mailer + printed card / placement guide
PRICE = 48.0
PACK10_PRICE = 460.0                   # facility 10-pack: one order, 10 kits in one carton
PACK_BOX = 0.40                        # ESTIMATE: one shipping carton + 10 cards, per kit
TOP = H + LEG_H                        # z of the bridge underside


# ------------------------------------------------------------------ geometry (plaque coords, lower-left 0,0)
def body():
    dome = G.ellipse(W / 2, DOME_CZ, DOME_RX, DOME_RY, res=128).intersection(G.rect(W, H))
    dome = dome.buffer(-10, quad_segs=16).buffer(10, quad_segs=16)          # round the dome's cut corners
    lobes = G.rrect(W, LOBE_H, LOBE_R, 0.0, LOBE_Z0, res=16)
    b = unary_union([dome, lobes])
    return b.buffer(6, quad_segs=16).buffer(-6, quad_segs=16)                 # concave fillets at the steps


def plaque_shape():
    strap = G.rect(STRAP_W, LEG_H + 12.0, W / 2 - STRAP_W / 2, H - 12.0)
    s = unary_union([body(), strap]).buffer(5, quad_segs=12).buffer(-5, quad_segs=12)
    s = s.intersection(G.rect(W + 2, TOP, -1, 0))                            # square strap top
    tenon = G.rect(TEN_W, tb, W / 2 - TEN_W / 2, TOP - 0.01)
    return unary_union([s, tenon])


def lens(L, Wd):
    s = Wd / 2
    r = (L * L / 4 + s * s) / (2 * s)
    a = G.circle(L / 2, -(r - s), r, res=96)
    b = G.circle(L / 2, r - s, r, res=96)
    return a.intersection(b)


def sprig(pts, n_leaves, leaf_l, leaf_w, stem=2.2, tip=True):
    """Curved stem through pts with leaves alternating along it, angled toward the tip; own geometry."""
    ln = LineString(pts)
    out = [ln.buffer(stem / 2, quad_segs=8)]
    for i in range(n_leaves):
        t = 0.22 + 0.72 * i / max(n_leaves - 1, 1)
        p = ln.interpolate(t, normalized=True)
        q = ln.interpolate(min(t + 0.03, 1.0), normalized=True)
        ang = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        side = 1 if i % 2 == 0 else -1
        lf = affinity.rotate(lens(leaf_l, leaf_w), ang + side * 42, origin=(0, 0))
        out.append(affinity.translate(lf, p.x, p.y))
    if tip:
        p = ln.interpolate(1.0, normalized=True)
        q = ln.interpolate(0.97, normalized=True)
        ang = math.degrees(math.atan2(p.y - q.y, p.x - q.x))
        out.append(affinity.translate(affinity.rotate(lens(leaf_l, leaf_w), ang, origin=(0, 0)), p.x - 1.0, p.y))
    return unary_union(out)


def sprig_pair(cx, cy, span, rise, n, leaf_l, leaf_w, droop=0.0):
    out = []
    for side in (-1, 1):
        pts = [(cx + side * 1.5, cy)]
        for k in range(1, 9):
            u = k / 8
            pts.append((cx + side * span * u, cy + rise * math.sin(u * math.pi * 0.62) - droop * u * u))
        out.append(sprig(pts, n, leaf_l, leaf_w))
    return unary_union(out)


def plaque_engrave(apt=APT):
    apt_g, fit = R.fit_text(apt, FONT, APT_CAP, W / 2, 15.0, 120.0)
    top = sprig_pair(W / 2, 72.0, 30.0, 6.0, 4, 8.0, 3.8)
    g = unary_union([apt_g.buffer(BOLD, quad_segs=4), top])
    return g.intersection(body().buffer(-3.0)), fit


def band_shape():
    return G.rrect(BAND_W, BAND_H, BAND_R, 0.0, 0.0, res=12)


def band_engrave(name=NAME):
    g, fit = R.fit_text(name, FONT, NAME_CAP, BAND_W / 2, BAND_H / 2 - NAME_CAP / 2, NAME_MAXW)
    return g.buffer(BOLD, quad_segs=4), fit


def slot(cx, cy, w, h):
    return G.rect(w + SLOT_CLEARANCE, h + SLOT_CLEARANCE, cx - (w + SLOT_CLEARANCE) / 2, cy - (h + SLOT_CLEARANCE) / 2)


def bridge_layout():
    """Bridge (flat, local y runs from the front edge toward the door). Returns (shape, length,
    y of front slot centre, [y of back-slot centres])."""
    y_strap = BR_FRONT + tb / 2                     # strap (back layer) centre, bridge-local
    ys = [BR_FRONT + tb + d + tb / 2 for d in DOORS]
    L = ys[-1] + tb / 2 + 3.0
    s = G.rrect(STRAP_W, L, 2.0, 0.0, 0.0, res=6)
    holes = [slot(STRAP_W / 2, y_strap, TEN_W, tb)] + [slot(STRAP_W / 2, y, TEN_W, tb) for y in ys]
    return s.difference(unary_union(holes)), L, y_strap, ys


def back_leg_shape():
    leg = G.rrect(STRAP_W, BACK_LEG, 3.0, 0.0, 0.0, res=6)
    leg = unary_union([leg, G.rect(STRAP_W, 4.0, 0.0, BACK_LEG - 4.0)])   # square top corners
    return unary_union([leg, G.rect(TEN_W, tb, STRAP_W / 2 - TEN_W / 2, BACK_LEG - 0.01)])


def build(name=NAME, apt=APT, door_slot=1):
    beng, nfit = band_engrave(name)
    feng, afit = plaque_engrave(apt)
    br, L, y_strap, ys = bridge_layout()
    xl = -W / 2
    # world y: band [-tw, 0], plaque [0, tb]; bridge-local 0 sits BR_FRONT in front of the strap
    br_y0 = -BR_FRONT                                # bridge-local 0 in world y
    leg_y = br_y0 + ys[door_slot] - tb / 2           # back leg front face
    parts = [
        Part("plaque", MAT_B, plaque_shape(), engrave=feng, poses=[upright(xl, tb, 0.0)], engrave_render="eng_dark",
             note=("Birch 3 plaque with the hook strap; engrave APT line + leaf sprigs on the top (front) face. "
                   "The strap's 14 mm tenon goes up through the bridge's front slot.")),
        Part("band", MAT_BAND, band_shape(), engrave=beng, engrave_render="eng_black",
             poses=[upright(-BAND_W / 2, 0.0, BAND_Z)],
             note="Walnut 3.2 name band; engrave the name on the top (front) face, solid fill, deep/dark pass."),
        Part("hook_top", MAT_B, br, poses=[flat(-STRAP_W / 2, br_y0, TOP)],
             note=("Birch 3 bridge over the door top: front slot for the strap tenon, near slot = doors 35-40 mm, "
                   "far slot = doors 40-46 mm.")),
        Part("hook_back", MAT_B, back_leg_shape(),
             poses=[Pose((-STRAP_W / 2, leg_y, TOP - BACK_LEG), (90, 0, 0))],
             note="Birch 3 back leg; its tenon goes up into the slot that matches the door thickness."),
    ]
    # Pose for hook_back: rot 90 about X sends local z (thickness) to -Y, so the part spans [y - t, y]
    parts[-1].poses = [Pose((-STRAP_W / 2, leg_y + tb, TOP - BACK_LEG), (90, 0, 0))]
    comps = [
        Component("felt_dot", "cyl", (4.5, 1.5), "black_metal",
                  [Pose((0.0, leg_y + tb + 1.5, TOP - BACK_LEG + 10.0), (90, 0, 0))],
                  note="felt dot on the back leg (takes up door play), bought part"),
    ]
    return parts, comps, (nfit, afit), (L, ys)


costing.EXTRAS.setdefault(SLUG, (HW_COST + BOX_COST, "wood-glue sachet, 2 felt dots, flat mailer + card"))


NOTES = """Retail kit for senior-living and apartment residents (door of the resident's own apartment). Niche typical price $20-40; our price ${price:.0f} (an ESTIMATE, 20% above the top of the range, inside the brief's ~25%; at $46 the margin is 49%). Facility 10-pack ${pack:.0f} (${pack_u:.0f} each, one order, ten kits in one carton instead of ten mailers), for activity directors and move-in gifts.

Size: plaque body {w:.0f} x {h:.0f} mm; the hook strap rises {leg:.0f} mm above it; overall thickness 6.2 mm at the band.

Lettering for older eyes: the name is {ncap:.1f} mm caps and APT {acap:.0f} mm caps, Outfit SemiBold (OFL) offset {bold} mm for heavier strokes (~2.4-2.8 mm stems), dark engraving on walnut and on birch: the highest-contrast pair the brand's materials give without paint.

No-nail over-door hook, two sizes in one part: the birch bridge (hook_top) has a front slot for the strap tenon and two back-leg slots. Near slot = doors 35-40 mm (1-3/8 in interior and most apartment doors); far slot = doors 40-46 mm (1-3/4 in entry doors). The customer measures the door edge and glues the back leg into the matching slot; the felt dot on the back leg takes up the 0-5 mm play and protects the paint. The bridge is 3 mm birch: the door needs >= 3.5 mm clearance at the top of the frame (normal is 3-5 mm). A tight door, or one with a top seal, will rub: say so on the listing.

Height: the plaque top hangs {leg:.0f} mm below the top of the door (centre ~1.9 m on a 2.03 m door) - higher than eye level for seated readers; the 16 mm name stays legible from ~5 m. A longer strap (drop) is an easy later option but costs ~$1.

How it differs from the concept: the concept's hook is one bent strip with round bends; a laser kit cannot bend 3 mm birch without a living hinge (+$10 of cut length), so the hook is three flat pieces with square corners (strap, bridge, back leg) glued at tenons. The concept's stepped two-layer birch rim and its engraved inner line are left out, and so is the small sprig under APT 212: with them the kit cost $29.41 at batch 10 and would have to sell at ~$59, far over the niche's $20-40. One birch layer with the walnut band keeps the shape, the band and the type, which carry the look.

**Vendor split.** Walnut band from **Ponoko** (Pololu has no walnut); the four birch pieces from **Pololu** (Baltic birch 3 mm). Option: Ponoko cuts the birch too (one vendor, one box); costing.py prices both at its Pololu-route rates (walnut rate ESTIMATE). No paint, no stain, no finishing.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Name + apartment -> files | Andrew | Set NAME / APT and re-run `python run_kits.py no-nail-door-plaque` (a CSV batch script would remove this; facility 10-packs come as one list) |
| Cut + engrave 4 birch parts, pack flat | Fabricator (Pololu) | No finishing |
| Cut + engrave walnut band | Fabricator (Ponoko), shipped to Pololu or straight to the customer | Or Ponoko cuts everything |
| Glue sachet, felt dots, printed placement card | Hardware supplier drop-ship to the fabricator | Card shows band position and the door-size slot chart |
| Glue layers, glue hook, hang | Customer (10 minutes + 1 hour glue cure, no tools) | Facility staff can assemble a 10-pack in under an hour |
"""


@product
def no_nail_door_plaque():
    parts, comps, (nfit, afit), (L, ys) = build()
    prod = Product(
        SLUG, "No-Nail Apartment Door Plaque", PRICE, "home",
        f"Apartment door name plaque, {W:.0f} x {H:.0f} mm, layered birch with a walnut name band engraved "
        f"\"{NAME}\" in large bold letters and \"{APT}\" below; hangs from a birch over-door hook (fits 35-45 mm "
        f"doors), so no nails or screws.",
        parts, components=comps, camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["1 x wood-glue sachet (5 ml)", "2 x self-adhesive felt dot, 9 mm (one spare)",
                  "1 x printed card: band placement guide + door-thickness slot chart"],
        assembly=[
            "Lay the placement card on the birch plaque and glue the walnut name band centred across it, its top "
            "edge just under the leaf sprigs and an even margin at both ends. Weigh it down for 1 hour.",
            "Push the strap's tenon up into the front slot of the bridge (the short birch piece with three slots) "
            "so the tenon is flush with the top of the bridge. Glue it.",
            "Measure the thickness of your door edge. 35-40 mm (1-3/8 in): use the middle slot. 40-45 mm (1-3/4 in): "
            "use the slot at the far end. Glue the back leg's tenon into that slot, flush on top.",
            "Stick a felt dot on the inside of the back leg. When the glue is dry, open the door and slip the hook "
            "over the top edge so the plaque faces the hallway. Check that the door still closes freely.",
        ],
        sample_text=f"{NAME} / {APT}",
        personalization="NAME (up to ~16 characters, shrinks to fit the band); APT / room line (up to ~12 characters).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    c10 = R.cost_per_unit(prod, 10, PRICE, box=BOX_COST)
    pack_u = PACK10_PRICE / 10
    c10p = R.cost_per_unit(prod, 10, pack_u, box=PACK_BOX)
    prod.process_notes = (NOTES.format(price=PRICE, pack=PACK10_PRICE, pack_u=pack_u, w=W, h=H, leg=LEG_H,
                                       ncap=NAME_CAP * nfit, acap=APT_CAP * afit, bold=BOLD)
                          + f"\n## Cost (costing.py method, batch of 10)\n\nUnit cost ${c10:.2f}, margin "
                            f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE:.0f}. Facility 10-pack at "
                            f"${pack_u:.0f} each: unit cost ${c10p:.2f}, margin "
                            f"{(pack_u - c10p) / pack_u * 100:.1f}%.\n\n" + TOUCH)
    return prod
