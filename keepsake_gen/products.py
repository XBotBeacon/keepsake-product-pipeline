"""Product definitions: one function per catalog product (47 total).

Dimensions are the studio's standard sizes. The website catalog does not
state sizes, so these follow common retail sizes for each product type (see
05_3D_Models/SPECS.md). Sample personalization matches the site photos.
To make a customer order, change the text in the function (or pass overrides
through make_order.py) and re-run the generator.
"""
from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union

import geom as G
from builders import (T, easel, finger_box, flat, shadow_box, slotted_base,
                      stacked_plaque, upright)
from model import SLOT_CLEARANCE, Component, Part, Pose, Product

REGISTRY = []


def product(fn):
    REGISTRY.append(fn)
    return fn


def lines(spec, cx):
    """Engrave a list of (text, font, cap, baseline_y[, tracking]) centred on cx."""
    out = []
    for item in spec:
        s, font, cap, y = item[:4]
        tr = item[4] if len(item) > 4 else 0.0
        out.append(G.text(s, font, cap, cx, y, "center", tr))
    return unary_union(out)


# =========================================================== TROPHIES & AWARDS
@product
def engraved_award():
    W, Hv, tab = 127.0, 177.8, 12.8          # 5 x 7 in visible acrylic, tab into base
    up = unary_union([G.rrect(W, Hv + tab, 6.0), G.rect(W, 20)])
    eng = unary_union([
        lines([("Sarah Kim", "serif_bold", 10.5, tab + 98)], W / 2),
        G.flourish(W / 2, tab + 89, 62, 0.7),
        lines([("TOP SALES", "serif", 5.2, tab + 74, 0.6),
               ("2025", "serif", 5.2, tab + 61),
               ("ACME CORP", "serif", 5.2, tab + 48, 0.6)], W / 2),
    ])
    base, bh, slot_d = slotted_base(152.4, 50.8, 6, "walnut_6", W + 1.0, T("acrylic_clear_6"))
    upr = Part("award_upright", "acrylic_clear_6", up, engrave=eng,
               poses=[upright(-W / 2, T("acrylic_clear_6") / 2, bh - slot_d)],
               note="Frosted (sanded/bead-blasted) cast acrylic reads like the site photo; clear also works")
    return Product(
        "engraved-award", "Engraved Award", 65, "award",
        "6 mm acrylic upright (5 x 7 in visible) in a laminated walnut base 6 x 2 x 1.5 in.",
        [upr] + base, priority=1, camera="front_3q",
        hardware=["Wood glue (Titebond II) for the base lamination",
                  "Clear 2-part epoxy or a tight friction fit for the acrylic in the slot"],
        assembly=["Glue the 4 solid + 2 slotted walnut layers into a block; clamp flat 1 h.",
                  "Sand the block edges flush (120 -> 220 grit), oil finish.",
                  "Peel the acrylic film, press the upright into the slot (drop of epoxy optional)."],
        sample_text="Sarah Kim / TOP SALES / 2025 / ACME CORP",
        personalization="Name, award title, year, organisation",
        process_notes="Acrylic: CO2 laser cut + engrave. Walnut: CO2 laser cut. "
                      "Alternative: buy a pre-slotted solid walnut award base and only laser the acrylic.")


@product
def sport_plaque():
    BW, BH, PW, PH = 304.8, 228.6, 254.0, 177.8      # 12x9 walnut, 10x7 plate
    plate_eng = unary_union([
        G.border_line(PW, PH, 7, 1.8),
        G.text("12", "serif_bold", 36, 62, 70, "center"),
        lines([("Diego Ruiz", "serif_bold", 10, 110),
               ("Ironwood Varsity Soccer", "sans", 6.6, 88),
               ("Senior Night · 2026", "sans", 6.6, 75)], 170),
    ])
    backer = Part("plaque_backer", "walnut_6", G.rrect(BW, BH, 5.0))
    plate = Part("plaque_plate", "rowmark_navy_gold", G.rrect(PW, PH, 1.5), engrave=plate_eng,
                 note="Engraving removes the navy cap layer to show gold. Mount with 3M 300LSE tape.")
    parts = stacked_plaque([(backer, (BW, 0, 0)), (plate, (PW, 0, (BH - PH) / 2))], BW)
    return Product(
        "sport-plaque", "Sport Plaque", 58, "award",
        "12 x 9 in walnut plaque with a 10 x 7 in navy/gold engraved plate (matches site photo).",
        parts, components=easel(BW, BH), priority=1, lean=14, stand="table",
        hardware=["3M 300LSE double-sided tape sheet (plate to backer)", "Small black plate easel",
                  "Optional keyhole hanger on the back"],
        assembly=["Engrave the navy/gold plate; cut to size.", "Oil the walnut backer, let cure.",
                  "Tape the plate centred on the backer (use a cut 3 mm spacer jig)."],
        sample_text="12 / Diego Ruiz / Ironwood Varsity Soccer / Senior Night · 2026",
        personalization="Number, name, team, event, year",
        process_notes="Rowmark-type two-tone plastic is standard trophy-shop stock - easiest at a local "
                      "awards shop; most online DXF services do not stock it (fallback: engraved gold "
                      "anodized aluminium plate, see couples-plaque).")


@product
def couples_plaque():
    BW, BH, PW, PH = 304.8, 203.2, 279.4, 177.8     # 12x8 walnut, 11x7 brushed gold plate
    eng = unary_union([
        lines([("David & Priya Shah", "serif_bold", 12, 112)], PW / 2),
        lines([("“Still choosing you, every day.”", "serif_italic", 6.8, 88)], PW / 2),
        lines([("2006 · 20 Years · 2026", "sans", 6.6, 62)], PW / 2),
    ])
    backer = Part("plaque_backer", "walnut_6", G.rrect(BW, BH, 5.0))
    plate = Part("plaque_plate", "anod_gold_0_5", G.rrect(PW, PH, 1.0), engrave=eng,
                 note="Laser-markable anodized aluminium: CO2 laser turns the engraving black-brown.")
    parts = stacked_plaque([(backer, (BW, 0, 0)), (plate, (PW, 0, (BH - PH) / 2))], BW)
    return Product(
        "couples-plaque", "Couple's Plaque", 58, "wedding",
        "12 x 8 in walnut plaque with an 11 x 7 in brushed-gold engraved plate.",
        parts, components=easel(BW, BH), priority=1, lean=14,
        hardware=["3M 300LSE tape sheet", "Plate easel"],
        assembly=["Engrave plate, shear to size.", "Oil walnut.", "Tape plate centred."],
        sample_text="David & Priya Shah / “Still choosing you, every day.” / 2006 · 20 Years · 2026",
        personalization="Names, a line, years",
        process_notes="Plate stock (AlumaMark / Unimark brushed gold) is cut with a shear or fiber laser, "
                      "so order the plate from an awards shop; the walnut backer can come from any DXF service.")


@product
def baby_stats_plaque():
    BW, BH, b = 304.8, 177.8, 10.0
    PW, PH = BW - 2 * b, BH - 2 * b
    eng = [G.text("Oliver James", "humanist", 17, PW / 2, 92, "center")]
    for cx, val, lab in ((PW * 0.25, "7 lb 4 oz", "WEIGHT"), (PW * 0.5, "20.5 in", "LENGTH"),
                         (PW * 0.75, "3.02.26", "BORN")):
        eng.append(G.text(val, "serif_bold", 8.2, cx, 54, "center"))
        eng.append(G.text(lab, "sans", 4.2, cx, 42, "center", 1.2))
    backer = Part("plaque_backer", "birch_6_sage", G.rrect(BW, BH, 2.0),
                  note="Paint sage (e.g. milk paint) after cutting; edges included")
    panel = Part("plaque_panel", "maple_3", G.rect(PW, PH), engrave=unary_union(eng),
                 note="Clear-coat first, engrave, then wipe sage paint into engraving (mask-and-fill)")
    parts = stacked_plaque([(backer, (BW, 0, 0)), (panel, (PW, 0, b))], BW)
    return Product(
        "baby-stats-plaque", "Baby Stats Plaque", 62, "family",
        "12 x 7 in sage-framed plaque with an engraved maple panel.",
        parts, components=easel(BW, BH), priority=1, lean=12,
        hardware=["Wood glue or 3M tape (panel to backer)", "Easel or keyhole hanger"],
        assembly=["Paint backer sage.", "Engrave + colour-fill the maple panel.", "Glue panel centred."],
        sample_text="Oliver James / 7 lb 4 oz WEIGHT / 20.5 in LENGTH / 3.02.26 BORN",
        personalization="Name, weight, length, date (optionally time, city)")


@product
def baby_blessing_plaque():
    W, H = 254.0, 177.8
    eng = unary_union([
        G.border_line(W, H, 7, 1.0),
        lines([("Blessings for baby", "serif_book", 9, 146),
               ("Theodore James", "serif_book", 11, 124),
               ("May you be surrounded by love", "serif_book", 5.6, 98),
               ("and guided by faith", "serif_book", 5.6, 87),
               ("throughout your life.", "serif_book", 5.6, 76),
               ("Godparents: Eleanor Vance and Samuel Reed", "serif_book", 5.0, 40)], W / 2),
    ])
    plq = Part("plaque", "maple_6", G.rrect(W, H, 1.5), engrave=eng)
    parts = stacked_plaque([(plq, (W, 0, 0))], W)
    return Product(
        "baby-blessing-plaque", "Baby Blessing Plaque", 64, "family",
        "10 x 7 in maple plaque, engraved blessing with inset border.",
        parts, components=easel(W, H), priority=1, lean=12,
        hardware=["Plate easel or keyhole hanger"],
        assembly=["Engrave, light sand, clear finish (spray lacquer / wipe-on poly)."],
        sample_text="Blessings for baby / Theodore James / verse / Godparents line",
        personalization="Name, verse/blessing, godparents, date")


@product
def milestone_plaque():
    from rebuild_helpers import make,label,panel,neutral
    W,H=355.6,304.8
    top=H-23-96
    wins=[G.rect(146,96,23,top),G.rect(146,96,186.6,top),G.rect(W-46,142,23,21)]
    back=panel('walnut_back','walnut_6',W,H)
    face=panel('walnut_window_frame','walnut_3',W,H,y=-6.4,shape=G.rect(W,H).difference(unary_union(wins)))
    eng=unary_union([label('25 Years',(W-46)/2,81,29,W-70,'serif_italic'),
        label('2001–2026',(W-46)/2,45,16,W-100),G.flourish((W-46)/2,120,120,.7),G.flourish((W-46)/2,23,120,.7)])
    text=panel('ivory_anniversary_panel','ivory_3',W-46,142,z=21,y=-6.4,engrave=eng)
    return make('milestone-plaque',[back,face,text],
        [neutral('left_photo',146,96,-81.8,top,-8.9),neutral('right_photo',146,96,81.8,top,-8.9)],
        summary='355.6 x 304.8 mm walnut two-photo anniversary frame with ivory lower panel.',
        text='25 Years / 2001–2026',stand='wall',camera='wall',
        notes='Height increased from 254 to 304.8 mm for photographed proportions. Neutral photos and approximate decorative flourishes.')


@product
def dorm_nameplate():
    from rebuild_helpers import make,label,panel
    W,H=254,53
    p=panel('white_nameplate','acrylic_white_3',W,H,
        engrave=label('MAYA CHEN',W/2,19,14,190),shape=G.rrect(W,H,3))
    return make('dorm-nameplate',[p],summary='254 x 53 mm thin white rounded nameplate.',text='MAYA CHEN',
        notes='Height reduced from 76.2 to 53 mm to match wide shallow source. Rear support/stability must be verified; no visible feet invented.')


@product
def pet_memorial():
    from rebuild_helpers import make,label,panel,neutral
    W,H=254,177.8
    photo=G.circle(W-39,39,24)
    eng=unary_union([label('In Loving Memory',W/2,137,17,W-20),
        label('BUDDY',155,88,29,150,'sans'),label('2011 – 2023',98,37,16,155),G.paw(47,100,43)])
    face=panel('rounded_oak_plaque','oak_board_19',W,H,engrave=eng,
        shape=G.rrect(W,H,10).difference(photo),cut=False)
    # Circular plain print, recessed into the oak face.
    disc=Part('neutral_circular_photo','ivory_3',G.circle(24,24,24),cut=False,
              poses=[upright(W/2-63,-18.1,15)],thickness=.5)
    return make('pet-memorial',[face,disc],summary='254 x 177.8 x 19 mm rounded oak memorial with paw and circular neutral photo.',
        text='In Loving Memory / BUDDY / 2011 – 2023',notes='Arched walnut source model replaced by rounded oak rectangle. Neutral photo; grain/font/bevel approximate; bought blank engraving guides.')
