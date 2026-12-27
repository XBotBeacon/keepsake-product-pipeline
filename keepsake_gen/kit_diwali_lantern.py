"""Profit kit (round 10, #95): walnut-framed acrylic Diwali lantern with a bold UV-printed rangoli, LED tealight ONLY.

2026-10-29 AUDIT FIX (AUDIT_3 #95): (1) the thin white-on-frost outline rangoli is replaced by a bold, FILLED,
multi-colour rangoli (magenta, saffron, marigold, green, white dots) UV colour printed by Pololu on clear cast
acrylic over a translucent warm-white "frost" layer, so it reads unlit AND glows lit; (2) a lit render
(diwali_lantern_lit.py -> diwali-lantern_lit.png); (3) frosted 3 mm acrylic (not Pololu stock) -> Pololu clear
acrylic, frosted by the print's white layer (no engraving at all now); the walnut is Ponoko solid walnut, so the
posts are solid wood, not ply. Backup: _replaced/kit_diwali_lantern_pre_fix.py.
Blender: blender_build.py --no-render diwali-lantern, then fixkit_post.py (UV textures, preview, GLB), then
diwali_lantern_lit.py (lit render).

Concept: 09_Ideabook/concepts/round10/95-diwali-lantern.png (round10/PROMPT.md concept 95).

Laser parts:
  4 corner posts   walnut 6.4 strips 6.4 mm wide = square 6.4 x 6.4 mm columns, a tab top and bottom;
  4 panels         clear cast acrylic 3 mm, UV colour printed on the outside face (frost layer + filled rangoli),
                   set between the posts with a tab top and bottom;
  base             walnut 3.2 with slots for the panel tabs and square holes for the post tabs; its top
                   (inside) is engraved "LED TEALIGHT ONLY / NEVER A FLAME";
  lid              walnut 3.2, same slots and holes; drops over the tabs and lifts off by the finial;
  finial           3 stacked walnut 6.4 discs (22 / 16 / 9 mm) glued into a stepped knob on the lid.
No glue in the frame: the tabs in the base and lid hold posts and panels square (only the finial is glued).
Bought: 1 warm-white flickering LED tealight (CR2032). NEVER a real flame: acrylic softens at ~80 C and burns.

Parameter: GREETING, an optional short line under the rangoli on the front panel ("" = none, as in the concept).
World: lantern on a table, centred on the origin, bottom at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import fixkit_post
import r12_corp as R

import geom as G
import model
import r10_art as A
from builders import T
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "diwali-lantern"
GREETING = ""                    # e.g. "HAPPY DIWALI" - optional, under the rangoli on the front panel
FONT = "serif_book"
PRICE = 115
PANEL = "acrylic_clear_3_uv"      # was acrylic_frost_3 (frosted 3 mm is not Pololu stock)
model.MATERIALS.setdefault(PANEL, dict(
    t=3.0, label='Cast acrylic, clear 3 mm, UV colour printed (Pololu)', render="acrylic_clear", laser=True))
R.RATE_ALIAS.setdefault(PANEL, "acrylic_clear_3")
UV_SETUP, UV_SQFT = 50.0, 15.0   # Pololu UV print (costing.py, VERIFIED): $50 per layout, $15 per sq ft
FROST = (250, 243, 228)          # translucent warm-white print layer = the "frost"
INK = dict(magenta=(196, 28, 98), saffron=(240, 112, 18), marigold=(250, 192, 30), green=(26, 128, 74),
           white=(255, 255, 255))
tA, tW, P = T(PANEL), T("walnut_3"), T("walnut_6")
W = 100.0                        # outside of the frame (posts)
H = 100.0                        # visible height between base and lid
OV = 6.0                         # base / lid overhang
PW = W - 2 * P                   # panel width between the posts
TAB_W, POST_TAB = 30.0, 3.2
RANG = 64.0                      # rangoli size
LW = 0.4
FINIAL = (22.0, 16.0, 9.0)       # stacked disc diameters
HW_COST_BASE = 1.30   # ESTIMATE: warm flicker LED tealight with CR2032 $0.60, 4 felt pads $0.20, wood glue 2 ml $0.20,
                 # safety card + bag $0.30
SLOT_W, SLOT_T = TAB_W + 0.3, tA + SLOT_CLEARANCE
HOLE = POST_TAB + SLOT_CLEARANCE
S = W + 2 * OV


def panel_shape():
    body = G.rect(PW, H, 0.0, tW)
    tabs = [G.rect(TAB_W, tW, PW / 2 - TAB_W / 2, 0.0), G.rect(TAB_W, tW, PW / 2 - TAB_W / 2, tW + H)]
    return unary_union([body] + tabs)


def rangoli_layers(cx, cy, size):
    """Bold FILLED 8-fold rangoli as UV-print colour layers [(geometry, rgb)], painted in order (AUDIT_3 #95:
    the old one was a 0.4 mm outline)."""
    Rr = size / 2
    out = []
    scal = unary_union([Point(cx, cy).buffer(Rr * 0.86, quad_segs=32)]
                       + [Point(cx + Rr * 0.86 * math.cos(math.radians(22.5 * k)),
                                cy + Rr * 0.86 * math.sin(math.radians(22.5 * k))).buffer(Rr * 0.13, quad_segs=16)
                          for k in range(16)])
    out.append((scal, INK["magenta"]))                                                  # scalloped outer ring
    out.append((Point(cx, cy).buffer(Rr * 0.74, quad_segs=32), INK["saffron"]))
    drop = Polygon(A.chaikin([(0, 0), (Rr * 0.13, Rr * 0.10), (Rr * 0.34, 0), (Rr * 0.13, -Rr * 0.10)], 3, closed=True))
    out.append((unary_union([A.place(affinity.translate(drop, Rr * 0.44, 0), cx, cy, 45 * k) for k in range(8)]),
                INK["marigold"]))                                                       # 8 marigold drops
    out.append((Point(cx, cy).buffer(Rr * 0.48, quad_segs=32), INK["green"]))
    out.append((unary_union([A.place(A.lens(Rr * 0.46, 0.46), cx, cy, 22.5 + 45 * k) for k in range(8)]),
                INK["marigold"]))                                                       # 8 inner petals
    out.append((unary_union([A.place(A.lens(Rr * 0.30, 0.40), cx, cy, 45 * k) for k in range(8)]),
                INK["magenta"]))
    out.append((Point(cx, cy).buffer(Rr * 0.12, quad_segs=24), INK["saffron"]))
    dots = [A.place(Point(Rr * 0.62, 0).buffer(Rr * 0.045), cx, cy, 22.5 + 45 * k) for k in range(8)]
    dots += [A.place(Point(Rr * 0.86, 0).buffer(Rr * 0.04), cx, cy, 22.5 * k) for k in range(16)]
    dots.append(Point(cx, cy).buffer(Rr * 0.05))
    out.append((unary_union(dots), INK["white"]))
    return out


def panel_layers(greeting=""):
    cy = tW + H / 2 + (5.0 if greeting else 0.0)
    layers = rangoli_layers(PW / 2, cy, RANG)
    if greeting:
        layers.append((G.text(greeting, FONT, 5.5, PW / 2, tW + 7.0, "center", 1.0, max_w=PW - 14).buffer(0.3),
                       INK["magenta"]))
    return layers


def uv_sqft():
    return PW * H / 92903.04                  # print area of one panel face


def post_shape():
    return unary_union([G.rect(P, H, 0.0, tW), G.rect(POST_TAB, tW, (P - POST_TAB) / 2, 0.0),
                        G.rect(POST_TAB, tW, (P - POST_TAB) / 2, tW + H)])


def plate_shape():
    plate = G.rrect(S, S, 3.0)
    c, a, b = S / 2, OV + P / 2, S - OV - P / 2
    cuts = [G.rect(SLOT_W, SLOT_T, c - SLOT_W / 2, a - SLOT_T / 2), G.rect(SLOT_W, SLOT_T, c - SLOT_W / 2, b - SLOT_T / 2),
            G.rect(SLOT_T, SLOT_W, a - SLOT_T / 2, c - SLOT_W / 2), G.rect(SLOT_T, SLOT_W, b - SLOT_T / 2, c - SLOT_W / 2)]
    cuts += [G.rect(HOLE, HOLE, x - HOLE / 2, y - HOLE / 2) for x in (a, b) for y in (a, b)]
    return plate.difference(unary_union(cuts))


def base_engrave():
    c = S / 2
    return unary_union([G.text("LED TEALIGHT ONLY", "sans", 3.0, c, c + 26.0, "center", 0.5),
                        G.text("NEVER A FLAME", "sans", 3.0, c, c + 20.5, "center", 0.5)])


NOTES = """Profit-designed round 10 kit, QA redo (walnut frame + finial + rangoli on all 4 panels, as in the concept). Price ${price} is a guess (framed decorative lanterns retail ~$60-130).

**AUDIT FIX 2026-10-29 (AUDIT_3 #95).** (1) **Rangoli:** the concept's rangoli is bold and filled; ours was a 0.4 mm white outline on frost, invisible unlit. It is now a filled 8-fold rangoli (scalloped magenta ring, saffron field, marigold drops and petals, green centre ring, white dots), UV colour printed. (2) **Glow:** printed on CLEAR acrylic over a translucent warm-white layer (the "frost"), so the LED behind it lights the colours like stained glass; see the lit render `05_3D_Models/diwali-lantern/diwali-lantern_lit.png`. (3) **Frosted acrylic** is not Pololu stock: the panels are Pololu clear cast acrylic and the print's white layer does the frosting, so there is no engraving at all (cheaper than the old $26 of line engraving). (4) **Posts:** walnut 6.4 comes from Ponoko as SOLID walnut, so the posts show solid wood edges, not ply layers.

**Vendor split:** **Pololu** cuts and UV-prints the 4 clear acrylic panels (one fixed print layout, $50 setup per batch; UV print is a Pololu-only service). **Ponoko** cuts the walnut frame (4 posts, base, lid and finial discs, solid walnut 3.2 and 6.4; Pololu has no walnut). Two vendors because the print and the walnut each exist at only one of them; the walnut parts can ship to Pololu for packing, or both ship to the customer in one box from whoever packs.

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): laser ${laser:.2f} (walnut frame at the costing.py walnut rate + clear panels; no engraving except the base safety line) + UV print ${uv:.2f} (4 panels at $15/sq ft + the $50 setup shared by 10) + LED tealight, pads, glue, card ${hw:.2f} + box $4 + card fee = **${c10:.2f} per kit, {m10:.1f}% margin at ${price}** (qty 1 pays the whole UV setup: ~${c1:.0f}, {m1:.0f}%; batch the orders).

LED ONLY: ships with a warm flicker LED tealight, the base is engraved "LED TEALIGHT ONLY / NEVER A FLAME", and the assembly steps and card say so. Acrylic softens at ~80 C and burns.

Posts are 6.4 mm square (walnut 6.4 strips cut 6.4 wide), slimmer than the concept's posts; there are no separate panel frames (the overhanging base and lid frame top and bottom). The finial is 3 glued discs, a stepped knob.

Test cut: post tabs in the 3.35 mm square holes, panel tab/slot fit; one UV proof panel (check the white layer diffuses the LED evenly; ask Pololu for a single white pass, not a double, if it is too dark).

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| UV-print + cut the 4 clear panels | Fabricator (Pololu) | One fixed layout (uv_print/panel_600dpi.png) |
| Cut + engrave the walnut frame (9 pieces) | Fabricator (Ponoko) | Solid walnut 3.2 + 6.4 |
| LED tealights, pads, glue, card | Hardware supplier | Pre-counted bags |
| Glue the finial, slot together | Customer | ~5 min + 30 min glue dry |
| Optional GREETING line | Andrew | Default has no text (a greeting is a second UV layout) |
"""


@product
def diwali_lantern(greeting=GREETING):
    h = W / 2
    yc = P / 2 + tA / 2                       # panel centre plane sits on the post centre line
    poses = {"front": Pose((-h + P, -h + yc, 0.0), (90, 0, 0)), "back": Pose((h - P, h - yc, 0.0), (90, 0, 180)),
             "left": Pose((-h + yc, h - P, 0.0), (90, 0, -90)), "right": Pose((h - yc, -h + P, 0.0), (90, 0, 90))}
    note = ("Clear cast acrylic panel, UV colour printed on the top face (which faces OUT): warm-white frost layer "
            "over the whole face + the filled rangoli (uv_print/). No engraving. Sits between two posts.")
    fixkit_post.reset(SLUG)
    if greeting:
        panels = [Part("panel_front", PANEL, panel_shape(), poses=[poses["front"]], note=note + " Front: carries the greeting."),
                  Part("panel", PANEL, panel_shape(), poses=[poses["back"], poses["left"], poses["right"]],
                       note=note + " Cut 3.")]
        fixkit_post.uv_print(SLUG, "panel_front", panel_shape(), panel_layers(greeting), bg=FROST)
        n_layouts = 2
    else:
        panels = [Part("panel", PANEL, panel_shape(), poses=list(poses.values()), note=note + " Cut 4.")]
        n_layouts = 1
    fixkit_post.uv_print(SLUG, "panel", panel_shape(), panel_layers(), bg=FROST)
    post = Part("corner_post", "walnut_6", post_shape(),
                poses=[Pose((x, y + P, 0.0), (90, 0, 0)) for x in (-h, h - P) for y in (-h, h - P)],
                note="Solid walnut 6.4 (Ponoko) strip 6.4 mm wide = a square corner column; cut 4. Tabs go into the square holes.")
    base = Part("base", "walnut_3", plate_shape(), engrave=base_engrave(), poses=[Pose((-S / 2, -S / 2, 0.0))],
                note="Walnut 3.2 base: 4 panel slots + 4 post holes. Safety line engraved on the top (inside).")
    lid = Part("lid", "walnut_3", plate_shape(), poses=[Pose((-S / 2, -S / 2, tW + H))],
               note="Walnut 3.2 lid; drops over the panel and post tabs, lifts off by the finial.")
    zl = 2 * tW + H
    fin = []
    for i, d in enumerate(FINIAL):
        fin.append(Part(f"finial_disc_{i + 1}", "walnut_6", Point(d / 2, d / 2).buffer(d / 2, quad_segs=24),
                        poses=[Pose((-d / 2, -d / 2, zl + i * P))],
                        note=f"Walnut 6.4 disc {d:.0f} mm; glue the 3 discs centred on the lid, largest at the bottom."))
    comps = [Component("led_tealight", "cyl", (19.0, 16.0), "cream", [Pose((0.0, 0.0, tW))]),
             Component("led_tealight_flame", "cyl", (3.0, 9.0), "brass", [Pose((0.0, 0.0, tW + 16.0))]),
             Component("felt_pad", "cyl", (5.0, 0.01), "rubber",
                       [Pose((x, y, 0.0)) for x in (-S / 2 + 10, S / 2 - 10) for y in (-S / 2 + 10, S / 2 - 10)])]
    total_h = zl + 3 * P
    summary = (f"Diwali lantern, {S:.0f} x {S:.0f} x {total_h:.0f} mm ({S / 25.4:.1f} x {S / 25.4:.1f} x "
               f"{total_h / 25.4:.1f} in): a walnut frame (square corner posts, slotted base, lift-off lid with a "
               "stepped finial) holding four acrylic panels UV-printed with a bold, filled multi-colour rangoli that glows when lit, lit by a warm "
               "LED tealight (never a real flame).")
    prod = Product(
        SLUG, "Rangoli Diwali Lantern", PRICE, "seasonal", summary, panels + [post, base, lid] + fin, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x warm-white flickering LED tealight with CR2032 battery (included). NEVER use a real candle.",
                  "4 x felt pads 8 mm", "Wood glue 2 ml (finial only)",
                  "Printed card: LED only - acrylic is not heat-proof"],
        assembly=[
            "Glue the three finial discs into a stepped knob (largest at the bottom) and glue it centred on the lid. "
            "Let it dry 30 minutes.",
            "Peel the protective film from the plain (inside) face of the four acrylic panels; the printed face "
            "has no film.",
            "Push the four corner posts into the square holes at the corners of the base.",
            "Slide each panel down between two posts into its slot, printed rangoli facing out.",
            "Switch on the LED tealight and set it in the middle of the base. LED ONLY: never a real flame.",
            "Drop the lid over the post and panel tabs. Lift it by the finial to switch the light on or off.",
        ],
        sample_text=greeting or "(no text - rangoli only, as in the concept)",
        personalization="GREETING: optional short line (up to ~16 characters, e.g. HAPPY DIWALI or a family name) "
                        "printed under the rangoli on the front panel (a second UV layout, +$50 setup). Default: none.",
    )
    uv = 4 * uv_sqft() * UV_SQFT + n_layouts * UV_SETUP / 10        # print per kit + setup shared by a batch of 10
    prod._hw_cost = HW_COST_BASE + uv
    prod._max_mm = S
    c10 = R.cost_per_unit(prod, 10, PRICE, 4.0)
    c1 = R.cost_per_unit(prod, 1, PRICE, 4.0) + UV_SETUP * n_layouts * 0.9     # qty 1 pays the whole setup
    br = R.breakdown(prod)
    prod.process_notes = NOTES.format(
        price=PRICE, laser=sum(br.values()), uv=uv, hw=HW_COST_BASE, c10=c10, m10=(PRICE - c10) / PRICE * 100,
        c1=c1, m1=(PRICE - c1) / PRICE * 100)
    return prod
