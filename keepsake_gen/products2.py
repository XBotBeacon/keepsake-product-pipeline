"""Product definitions, part 2: signs, boxes, shadow boxes, small flat goods,
pet, home and game products. Registered into products.REGISTRY on import."""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import (T, easel, finger_box, flat, hinge_open, shadow_box,
                      slotted_base, stacked_plaque, upright)
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import lines, product

FAMILY = "Bennett"   # neutral sample surname used across the samples


def centered(geom, w, h):
    return G.fit_block_center(geom, w / 2, h / 2)


def split_pieces(geom):
    """Each polygon of a geometry as (local shape at origin, x, y offset)."""
    out = []
    for p in G.polys(geom):
        minx, miny, _, _ = p.bounds
        out.append((affinity.translate(p, -minx, -miny), minx, miny))
    return out


# =============================================================== SIGNS
@product
def family_sign():
    from rebuild_helpers import make,label,panel,neutral
    W,H=457.2,342.9
    opening=G.rect(352.5,219,52.35,76.5)
    face=panel('oak_frame','oak_6',W,H,y=-3.2,shape=G.rect(W,H).difference(opening),
        engrave=label('OUR HAPPY PLACE - SUMMER 2024',W/2,30,15,W-52.5,'sans'))
    mat=panel('ivory_photo_mat','ivory_3',373.5,240,z=66,x=0,y=-2.9,
        shape=G.rect(373.5,240).difference(G.rect(333,198,20.25,21)))
    back=panel('rear_board','hardboard_3',W,H)
    return make('family-sign',[back,mat,face],[neutral('photo_placeholder',333,198,0,87,-3.1)],
        summary='457.2 x 342.9 mm oak photo frame with ivory mat and bottom caption.',
        text='OUR HAPPY PLACE - SUMMER 2024',notes='457.2 mm width retained; photo contradicts original shallow 152.4 mm height. Neutral photo, miters/bevel and rear fasteners approximate.')


@product
def house_sign_wood():
    from rebuild_helpers import make,label,panel,oak_leaves
    W,H=457.2,268
    eng=unary_union([label('IN LOVING MEMORY OF',W/2,222,18,W-30),
        label('MARGARET ANNE DAVIS',W/2,182,23,W-30),label('1948 - 2022',W/2,146,19,W-50),
        label('FOREVER IN OUR HEARTS AND GARDEN',W/2,35,13,W-35),oak_leaves(W/2,93,73,50)])
    p=panel('walnut_garden_plaque','walnut_board_19',W,H,z=310,engrave=eng,cut=False)
    stake=panel('square_wood_stake','walnut_board_19',48,350,thickness=38,cut=False,y=38)
    return make('house-sign-wood',[stake,p],summary='457.2 x 268 mm walnut-tone memorial plaque on square timber stake.',
        text='IN LOVING MEMORY OF / MARGARET ANNE DAVIS / 1948 - 2022 / FOREVER IN OUR HEARTS AND GARDEN',
        notes='Source memorial replaces address sign. Bevel and oak leaf motif approximate; bought wood blanks require exterior finish and physical joint review.')


@product
def house_sign_metal():
    from rebuild_helpers import make,label,panel,floral_sprigs
    W,H=457.2,292.6
    eng=unary_union([G.border_line(W,H,10,.9,r=3),label('IN LOVING MEMORY',W/2,234,23,W-40),
        label('ROBERT DANIEL SMITH',W/2,180,25,W-35),label('FOREVER BLOOMING',W/2,131,17,W-60),
        label('IN OUR HEARTS.',W/2,104,17,W-90),floral_sprigs(W/2,29,W-65,49)])
    plate=panel('silver_memorial_plate','alu_brushed_1_6',W,H,z=300,shape=G.rrect(W,H,8),engrave=eng)
    stake=panel('silver_garden_stake','alu_brushed_1_6',37,340,y=1.6,
                shape=Polygon([(0,30),(18.5,0),(37,30),(37,340),(0,340)]))
    return make('house-sign-metal',[stake,plate],summary='457.2 x 292.6 mm brushed silver memorial plaque on single garden stake.',
        text='IN LOVING MEMORY / ROBERT DANIEL SMITH / FOREVER BLOOMING / IN OUR HEARTS.',
        notes='Address sign replaced by source memorial garden stake. Height and stake lengths inferred; floral sprigs approximated by line-art laurel. Outdoor metal fabrication required.')


@product
def nursery_sign():
    from rebuild_helpers import make,label,panel,leaf_wreath
    W,H=406,406
    wreath=leaf_wreath(W/2,H/2,330,325,24,.65)
    eng=unary_union([wreath,
        label('OCTOBER 14, 2023',W/2,169,15,W-93,'sans'),
        label('40.7128° N, 74.0060° W',W/2,139,12,W-93,'sans'),G.ring(G.circle(W/2,88,12),G.circle(W/2,88,8))])
    p=panel('blush_proposal_plaque','pink_6',W,H,engrave=eng)
    p.engrave_render='eng_dark'
    title=Part('gold_script_transfer','brass_plate',label('The Day It All Began',W/2,221,29,W-75,'script'),
        thickness=.12,cut=False,poses=[upright(-W/2,-6,0)],note='Gold printed/foil lettering guide, not a structural metal layer.')
    return make('nursery-sign',[p,title],summary='406 mm square blush proposal plaque, gold script and fine dark leafy wreath.',
        text='The Day It All Began / OCTOBER 14, 2023 / 40.7128° N, 74.0060° W',
        notes='Catalog nursery name superseded by actual main photo. Square size inferred; gold ink and wreath tracing/font approximate.')


@product
def signed_wedding_board():
    from rebuild_helpers import make,label,panel
    from pathlib import Path
    import json
    record=Path(__file__).resolve().parents[2].parent/'keepsake-site/photos/gallery/records/signed-wedding-board.json'
    text=json.loads(record.read_text(encoding='utf-8'))['textOnPiece']
    # Transcription's heart may be UTF-8 decoded through Windows-1252.
    text=text.replace('â™¡','♡')
    messages=[m for m in text.split(chr(10)*2) if m.strip()]
    W,H,d=508,250,49
    board=panel('walnut_message_board','walnut_6',W,H)
    parts=[board]
    for i in range(21):
        x=40+(i%7)*71.3
        z=171-(i//7)*72
        message=messages[i] if i<len(messages) else ''
        lines=message.splitlines()
        art=[]
        for n,t in enumerate(lines):
            baseline=d/2+(len(lines)/2-n)*7-4
            if t.strip()==chr(0x2661): art.append(G.heart(d/2,baseline+2,5))
            else: art.append(label(t,d/2,baseline,6,d-9,'script'))
        mat='walnut_3' if i in (5,9,16) else 'pale_3'
        disc=panel('signed_disc_'+str(i+1),mat,d,d,x=x-W/2,z=z,y=-6.4,
                   shape=G.circle(d/2,d/2,d/2),engrave=unary_union(art) if art else None)
        parts.append(disc)
    return make('signed-wedding-board',parts,summary='508 x 250 mm walnut board with three rows of seven pale/stained round signed discs.',
        text=text,notes='Portrait heart-drop frame replaced by 21 source round discs. Handwriting fonts/stain placement and hidden mounting approximate; all 21 transcribed messages mapped row by row. Verify signatures and layout before production.')


@product
def table_designators():
    from rebuild_helpers import make,label
    W,H=152.4,101.6
    eng=unary_union([label('Eleanor Vance',W/2,55,16,W-18,'script'),label('Table 4',W/2,24,12,W-22,'script')])
    # Two equal thin panels meet at their top edges, like the photographed tent.
    a=math.radians(15)
    front=Part('tent_front','oak_3',G.rect(W,H),engrave=eng,poses=[Pose((-W/2,-H*math.sin(a),0),(75,0,0))])
    back=Part('tent_back','oak_3',G.rect(W,H),poses=[Pose((-W/2,H*math.sin(a),0),(105,0,0))])
    return make('table-designators',[front,back],summary='152.4 x 101.6 mm light wood tent place card.',
        text='Eleanor Vance / Table 4',notes='Replaced ten arch/table-number designs with one photographed place card. Top hinge/crease inferred; verify veneer hinge assembly.')


def cake_topper(text, font, width, mat):
    g = G.text(text, font, 40, 0, 0, "left")
    k = width / (g.bounds[2] - g.bounds[0])
    g = affinity.scale(g, k, k, origin=(0, 0))
    shape = G.connected_cutout(g, bridge_h=5.0, fuse=1.0)
    minx, miny, maxx, maxy = shape.bounds
    stakes = []
    for fx in (0.3, 0.7):
        x = minx + fx * (maxx - minx)
        stakes += [G.rect(6, 106, x - 3, miny - 100),
                   Polygon([(x - 3, miny - 100), (x + 3, miny - 100), (x, miny - 112)])]
    shape = G.drop_small_holes(unary_union([shape] + stakes).buffer(0))
    minx, miny, _, _ = shape.bounds
    return affinity.translate(shape, -minx, -miny)


def _topper_product(slug, name, price, text, font, width, mat, summary):
    shape = cake_topper(text, font, width, mat)
    w, h = shape.bounds[2], shape.bounds[3]
    p = Part("topper", mat, shape, note="Wash with soap before use; stakes go ~60 mm into the cake")
    cake_h = 200.0
    p.poses = [upright(-w / 2, T(mat) / 2, cake_h - 70)]
    cake = [Component("cake_lower", "cyl", (115, 110), "paper", [Pose((0, 0, 0))]),
            Component("cake_upper", "cyl", (80, 90), "paper", [Pose((0, 0, 110))])]
    return Product(slug, name, price, "wedding", summary, [p], cake, camera="front_3q",
                   hardware=["Food-safe: wrap stakes in cling film or use lollipop sticks"],
                   assembly=["Peel film (acrylic) / light sand (wood); insert into the top tier."],
                   sample_text=text, personalization="Names, monogram or phrase; font")


@product
def wedding_cake_topper():
    from rebuild_helpers import make
    from pathlib import Path
    from shapely.geometry import shape as read_shape
    import json
    trace=Path(__file__).resolve().parents[2]/'05_3D_Models/_rebuild_sources/session_20261026/wedding_topper_trace.geojson'
    shape=read_shape(json.loads(trace.read_text(encoding='utf-8')))
    p=Part('traced_just_married_topper','walnut_3',shape,poses=[upright(-83,0,0)])
    return make('wedding-cake-topper',[p],summary='166 mm walnut Just / Married topper traced from the product gallery, integral pick.',
        text='Just / Married',notes='Photo-traced script replaces font substitution. Perspective, charred edge and 1.1 mm local bridges approximate. Cake and flowers omitted; verify thin webs and food-safe pick.')


@product
def acrylic_cake_topper():
    from rebuild_helpers import make, label, fit, connect, panel
    # Trace of the actual warm wood face; no photographic texture is used.
    import json
    from pathlib import Path
    from shapely.geometry import shape as read_shape
    trace=Path(__file__).resolve().parents[2]/'05_3D_Models/_rebuild_sources/acrylic_topper_trace.geojson'
    shape=read_shape(json.loads(trace.read_text())).buffer(.12).buffer(-.12).simplify(.08)
    face = Part('monogram','oak_3',shape,poses=[upright(-75.5,0,38)],
                note='Actual wood face traced from gallery, with 1.1 mm local connections. Perspective/thickness estimated; review webs.')
    rods=[Component('left_clear_pick','cyl',(1.3,88),'acrylic_clear',[Pose((-35,1.0,0))]),
          Component('right_clear_pick','cyl',(1.3,50),'acrylic_clear',[Pose((34,1.0,0))])]
    return make('acrylic-cake-topper',[face],rods,
        summary='151 mm wide wood-look Mr/Mrs AJ&J monogram on two clear cake picks.',
        text='Mr / Mrs / AJ&J',notes='Photo-traced lettering; source perspective and hidden joints approximate. Verify thin webs and food-safe pick attachment. Cake/flowers omitted.')


@product
def engraved_guest_book():
    from rebuild_helpers import make,label
    W,H=279.4,215.9
    eng=unary_union([label('EMILY & MICHAEL',W/2,113,16,235),label('OCTOBER 14, 2023',W/2,93,8,205)])
    back=Part('back_leather_cover','leather_cover',G.rrect(W,H,4),cut=False)
    front=Part('engraved_front_cover','leather_cover',G.rrect(W,H,4),engrave=eng,
               poses=[Pose((0,0,25))],cut=False)
    pages=Component('cream_page_block','box',(W-9,H-8,21),'paper',[Pose((5,4,4))])
    spine=Component('rounded_leather_spine','cyl',(14,H),'leather',[Pose((0,0,14),(-90,0,0))])
    return make('engraved-guest-book',[back,front],[pages,spine],camera='top_3q',
        summary='Landscape leather-bound guest book with cream page block and rounded spine.',
        text='EMILY & MICHAEL / OCTOBER 14, 2023',notes='279.4 x 215.9 mm cover retained; page/spine thickness estimated. Bought book, engraving guides only.')


# =============================================================== SMALL FLAT GOODS
def ornament_outline(d, tab_r=6.0, hole=4.0):
    c = G.circle(d / 2, d / 2, d / 2, 64)
    tab = G.circle(d / 2, d + tab_r * 0.3, tab_r, 32)
    return unary_union([c, tab]).difference(G.circle(d / 2, d + tab_r * 0.3, hole / 2, 24))


def flat_row(parts_and_w, gap=20.0, z=0.0, angle=0):
    total = sum(w for _, w in parts_and_w) + gap * (len(parts_and_w) - 1)
    x = -total / 2
    for p, w in parts_and_w:
        p.poses = [Pose((x, -40, z), (0, 0, angle))]
        x += w + gap


@product
def save_the_date_magnet():
    from rebuild_helpers import make,label,panel
    W,H=88.9,63.5
    eng=unary_union([label('Grace & Theo',W/2,35,8,W-12),label('Save the Date',W/2,23,5,W-30,'serif_italic'),
        label('10.10.26',W/2,13,3.8,W-25),G.line_rect(9,26,20,26,.35),G.line_rect(69,26,80,26,.35)])
    p=panel('magnet_front','birch_3',W,H,shape=G.rrect(W,H,7),engrave=eng,y=-1)
    magnet=panel('full_magnetic_back','magnetic_sheet_1',W-1,H-1,z=.5,thickness=1,shape=G.rrect(W-1,H-1,6),cut=False)
    return make('save-the-date-magnet',[magnet,p],summary='88.9 x 63.5 mm rounded tan magnet with full dark magnetic backing.',
        text='Grace & Theo / Save the Date / 10.10.26',stand='wall',camera='wall',
        notes='Text and rounded rectangle match main; magnetic sheet is a bought blank/reference, verify sheet material before laser work.')


@product
def save_the_date_ornament():
    from rebuild_helpers import make,label,panel,ring
    W,H=88.9,63.5
    eng=unary_union([label('Grace & Theo',W/2,34,8,W-12),label('Save the Date',W/2,23,5,W-30,'serif_italic'),
        label('10.10.26',W/2,12,3.8,W-25),G.line_rect(9,26,20,26,.35),G.line_rect(69,26,80,26,.35)])
    p=panel('rounded_rectangle_ornament','birch_3',W,H,engrave=eng,
            shape=G.rrect(W,H,7).difference(G.circle(W/2,H-5,1.8)))
    loop=ring('jute_loop',23,.6,(0,-1.5,H+18),(0,90,0),'oak_photo')
    return make('save-the-date-ornament',[p],[loop],summary='88.9 x 63.5 mm rounded tan ornament with centered hole and jute loop.',
        text='Grace & Theo / Save the Date / 10.10.26',notes='Circular original replaced by photographed rectangle. Jute loop simplified; knot/fibers not reproduced.')


@product
def class_ornament():
    from rebuild_helpers import make,label,panel,ring
    d=88.9
    eng=unary_union([label('2026',d/2,46,14,64,'serif_bold'),label('WILDCATS',d/2,28,8,74,'sans')])
    p=panel('round_ornament','pale_3',d,d,engrave=eng,shape=ornament_outline(d,6,4))
    cord=ring('gold_cord_loop',18,.35,(0,-1.7,d+20.7),(0,90,0),'brushed_gold')
    return make('class-ornament',[p],[cord],summary='88.9 mm pale wood ornament, two source text lines and gold cord.',
        text='2026 / WILDCATS',notes='Removed extra name, class-of and border. Cord shown as a closed loop; knot and fiber texture omitted.')


@product
def family_ornaments():
    from rebuild_helpers import make,label,panel,ring,snowflake,leaf_wreath,floral_sprigs,fit
    d=76.2
    positions=[(-95,120),(0,112),(95,102),(-142,3),(-47,0),(47,0),(142,0)]
    materials=['forest_3','burgundy_3','ivory_3','ochre_3','ivory_3','forest_3','ochre_3']
    designs=[]
    trees=[]
    for x in (15,30,46,61):
        trees.append(Polygon([(x-4,18),(x,31),(x+4,18)]).boundary.buffer(.4))
    designs.append(unary_union([label('Merry',d/2,48,8,55),label('2026',d/2,36,6,48)]+trees))
    designs.append(unary_union([label('The',d/2,48,8,60),label('Andersons',d/2,32,8,67),fit(floral_sprigs(d/2,15,44,8),46,13,15,11)]))
    designs.append(snowflake(d/2,d/2,22).boundary.buffer(.35))
    designs.append(unary_union([label('Family',d/2,43,7,52),label('of 4',d/2,31,7,48),G.heart(d/2,19,6),leaf_wreath(d/2,37,53,54,12,.35)]))
    designs.append(unary_union([label('Let it',d/2,42,5.5,43),label('Snow',d/2,31,5.5,43)]))
    designs.append(unary_union([label('Est.',d/2,46,8,55),label('2016',d/2,32,8,55),fit(floral_sprigs(d/2,15,44,8),46,13,15,11)]))
    head=unary_union([G.ellipse(d/2,37,8,16),G.ellipse(d/2,54,6,9),
        Polygon([(30,57),(20,64),(28,51)]),Polygon([(46,57),(56,64),(48,51)])])
    antlers=[]
    for sign in (-1,1):
        x=d/2+sign*5
        antlers.append(LineString([(x,58),(x+sign*8,67),(x+sign*9,73)]).buffer(1))
        antlers.append(LineString([(x+sign*4,63),(x+sign*12,64),(x+sign*14,69)]).buffer(.8))
    deer=unary_union([head]+antlers)
    parts=[];cords=[]
    for i,((x,z),mat) in enumerate(zip(positions,materials)):
        outline=G.circle(d/2,d/2,d/2)
        if i==4: outline=unary_union([affinity.rotate(snowflake(d/2,d/2,d/2-1),30,origin=(d/2,d/2)),G.circle(d/2,d/2,18)])
        if i==6: designs.append(unary_union([fit(deer,32,43,22,23),G.star(d/2,13,3,n=5)]))
        outline=outline.difference(G.circle(d/2,d-4.2,1.6))
        part=panel('ornament_'+str(i+1),mat,d,d,x=x,z=z,shape=outline,engrave=designs[i])
        part.engrave_render='eng_gold' if i in (0,1,5) else 'eng_dark'
        parts.append(part)
        cords.append(ring('gold_loop_'+str(i+1),17,.35,(x,-1.5,z+d+12.8),(90,0,0),'brushed_gold'))
    return make('family-ornaments',parts,cords,summary='Seven source holiday ornaments: green/burgundy/ivory/ochre discs, cream cut snowflake and engraved reindeer disc.',
        text='Merry / 2026 / The / Andersons / Family / of 4 / Let it / Snow / Est. / 2016',
        notes='Replaced four name discs with all seven source designs. Line-art trees, leaves, snowflakes and reindeer are approximations; verify tracing, hole webs and cord knots before cutting.')


@product
def metal_ornament():
    from rebuild_helpers import make,label,panel,ring
    d=88.9
    title='Baby’s First Christmas'
    total=sum(G.text_width(ch,'sans',4.7)+.7 for ch in title)
    cursor=0
    arc=[]
    for ch in title:
        width=G.text_width(ch,'sans',4.7)+.7
        angle=145-110*(cursor+width/2)/total
        theta=math.radians(angle)
        letter=label(ch,0,0,4.7,10,'sans')
        arc.append(affinity.translate(affinity.rotate(letter,angle-90,origin=(0,0)),
                                      d/2+34*math.cos(theta),d/2+34*math.sin(theta)))
        cursor+=width
    eng=unary_union(arc+[label('OLIVIA',d/2,34,15,53,'serif'),label('2024',d/2,17,7,40,'sans')])
    p=panel('silver_baby_ornament','alu_brushed_0_8',d,d,engrave=eng,
        shape=G.circle(d/2,d/2,d/2).difference(G.circle(d/2,d-4.5,1.7)))
    chain=[ring('silver_link_'+str(i),2.2,.4,(0,-.4,d-3+i*3.7),(0,90,0) if i%2==0 else (90,0,0)) for i in range(3)]
    chain.append(ring('silver_hanging_loop',14,.4,(0,-.4,d+18),(90,0,0)))
    return make('metal-ornament',[p],chain,summary='88.9 mm brushed silver circular baby ornament with arched Christmas header and silver loop.',
        text='Baby’s First Christmas / OLIVIA / 2024',notes='Source wording, circular blank and arched header restored; font spacing and hook/link hardware approximate. Verify hole web and engraving stock.')


@product
def class_keychain():
    from rebuild_helpers import make,label,panel,ring
    d=57.0
    shape=ornament_outline(d,4.3,3.2)
    eng=unary_union([label('2026',d/2,31,9,39,'serif_bold'),label('WILDCATS',d/2,18,5,46,'sans')])
    p=panel('round_tag','pale_3',d,d,engrave=eng,shape=shape)
    comps=[ring('jump_ring',3.1,.5,(0,-1.6,d+3),(0,90,0))]
    for i in range(4):
        comps.append(ring('chain_link_'+str(i),2.3,.4,(0,-1.6,d+8+i*3.5),(90,0,0) if i%2 else (0,90,0)))
    comps.append(ring('split_keyring',12,.7,(0,-1.6,d+29)))
    return make('class-keychain',[p],comps,summary='57 mm pale wood disc, integral eyelet, short silver chain and keyring.',
                text='2026 / WILDCATS',notes='Round blank replaces rectangle. Approximate chain and split-ring hardware; verify eyelet web and link fit.')


@product
def grad_cap_topper():
    from rebuild_helpers import make,label,connect
    W,H=241.3,241.3
    outline=Polygon([(0,135),(78,14),(163.3,14),(W,135),(163.3,227.3),(78,227.3)])
    rim=outline.difference(outline.buffer(-4))
    band=G.rect(W,67,0,104).intersection(outline)
    rule=G.rect(W,4,0,81).intersection(outline)
    cut_words=unary_union([label('CLASS OF',W/2,202,11,104,'serif_bold'),
        label('2024',W/2,174,25,110,'serif_bold'),label('GRAD',W/2,86,13,90,'serif_bold'),
        label('YEAR',W/2,22,58,96,'serif_bold')])
    shape=connect(unary_union([rim,band,rule,cut_words]).intersection(outline),1.4)
    shape=shape.difference(G.circle(W/2,145,4))
    name=label("SARAH'S",W/2,112,30,182,'sans_bold')
    p=Part('graduation_overlay','pale_3',shape,engrave=name)
    return make('grad-cap-topper',[p],camera='top_3q',summary='241.3 mm truncated-diamond wood cap overlay: broad center band, dark Sarah engraving and cut class/year lettering.',
        text="CLASS OF / 2024 / SARAH'S / GRAD / YEAR",notes='Third-round full-resolution detail resolves engraved SARAH name on solid wood band, rather than cut name. Fabric cap, tassel and button omitted. Proportions, fonts, hole and fine bridges approximate; inspect before cutting.')


@product
def graduation_cards():
    from rebuild_helpers import make,label
    W,H=127,177.8
    shape=Polygon([(0,9),(9,0),(W-9,0),(W,9),(W,H-9),(W-9,H),(9,H),(0,H-9)])
    content=[('CLASS OF',5,154,'serif'),('2026',12,136,'serif_bold'),
        ('PLEASE JOIN US IN CELEBRATING',3.1,119,'serif'),('THE GRADUATION OF',3.1,112,'serif'),
        ('Andrew James Demopoulos',6,94,'script'),('VALENCIA HIGH SCHOOL',3.8,78,'serif'),
        ('SATURDAY, JUNE 14, 2026 AT 5:00 PM',3,66,'serif'),('THE DEMOPOULOS RESIDENCE',3,57,'serif'),
        ('1234 OAK RIDGE DRIVE',3,50,'serif'),('VALENCIA, CA 91355',3,43,'serif'),
        ('RSVP TO MARIA',3,24,'serif'),('555-123-4567 BY JUNE 1ST',3,16,'serif')]
    eng=unary_union([label(t,W/2,y,c,W-15,font) for t,c,y,font in content]+[G.star(W/2,168,3.4,n=4)])
    p=Part('ivory_invitation','ivory_3',shape,engrave=eng,thickness=.5,
        poses=[Pose((-W/2+(i-1.5)*16,0,i*.55),(0,0,(i-1.5)*8)) for i in range(4)],
        note='Four ivory cardstock invitations, not wood; printed/marked artwork and trimmed outline.')
    return make('graduation-cards',[p],camera='top_3q',summary='Four fanned ivory 127 x 177.8 mm graduation invitations with beveled corners and exact source text.',
        text=' / '.join(t for t,c,y,f in content),notes='Date inconsistency retained verbatim from source. Fonts, cap icon, card stock and corner cuts approximate; verify printing proof and paper process.')


# =============================================================== PET
@product
def custom_collar_tag():
    # Main close-up and detail/back/in-use gallery: a brass rounded rectangle,
    # centered top hole and three black bold lines. The "back" shot is oblique
    # front; no rear inscription is established. Width stays 44 mm; the visible
    # ~1.28:1 aspect contradicts the old 44 x 25 mm bone-shaped blank.
    W, H = 44.0, 34.5
    shape = G.rrect(W, H, 4.0).difference(G.circle(W / 2, H - 4.0, 1.75))
    eng = unary_union([
        G.text("LUNA", "sans_bold", 7.4, W / 2, 17.6, "center", max_w=29.0),
        G.text("602-555-0199", "sans_bold", 3.6, W / 2, 11.7, "center", max_w=33.0),
        G.text("MICROCHIPPED", "sans_bold", 3.6, W / 2, 5.7, "center", max_w=38.0),
    ])
    p = Part("tag", "brass_plate", shape, engrave=eng, thickness=1.0, cut=False,
             note="Buy a 44 x 34.5 x 1 mm rounded brass blank with centered 3.5 mm top hole; "
                  "reference outline only. Black-fill the engraving. Confirm blank and ring fit.")
    p.poses = [upright(-W / 2, 0, 0)]
    # Two close turns approximate the photographed silver split ring. Its plane
    # is perpendicular to the tag so the lower arc passes through the top hole.
    # The fabric collar and its large D-ring are staging props and are omitted.
    ring = Component("split_ring", "torus", (5.5, 0.45), "brushed_alu",
                     [Pose((x, -0.5, H + 1.5), (0, 90, 0)) for x in (-0.5, 0.5)],
                     note="Two closed turns approximate a real split ring; no modeled spiral gap")
    return Product("custom-collar-tag", "Custom Collar Tag", 24, "pet",
                   "44 x 34.5 x 1 mm rounded brass tag, centered top hole and black engraving.",
                   [p], [ring], camera="front_3q",
                   hardware=["Silver split ring, approximately 11 mm diameter"],
                   assembly=["Black-fill the three engraved lines; wipe and seal the face.",
                             "Thread the split ring through the top hole."],
                   sample_text="LUNA / 602-555-0199 / MICROCHIPPED",
                   personalization="Pet name, phone, line",
                   process_notes="Bought brass blank, not a CO2 metal-cutting file. Have a suitable metal "
                                 "engraver mark and black-fill the face. Verify actual blank dimensions, "
                                 "hole position and hardware before production. Photo proportions and "
                                 "surface finish are estimates; dog, collar and collar D-ring omitted.")


@product
def pet_silhouette_wall_art():
    from rebuild_helpers import make,label,panel,ring
    import json
    from pathlib import Path
    from shapely.geometry import shape as read_shape
    path=Path(__file__).resolve().parents[2]/'05_3D_Models/_rebuild_sources/luna_engraving_trace.geojson'
    trace=read_shape(json.loads(path.read_text()))
    eng=unary_union([trace,label('LUNA',152.4,15,27,190,'sans')])
    board=panel('luna_walnut_engraving','walnut_6',304.8,304.8,thickness=12.8,engrave=eng,cut=False)
    hanger=ring('top_hanger',2,.4,(0,.4,306.4))
    return make('pet-silhouette-wall-art',[board],[hanger],stand='wall',camera='wall',
        summary='304.8 mm square walnut LUNA panel with photo-traced shepherd contour and dark coat engraving.',
        text='LUNA',notes='Featured LUNA variant chosen from main montage, confirmed by all gallery shots. Dark artwork traced as vector engraving; no photo texture. Grain, trace edge, hanger and depth approximate.')


@product
def dog_bowl_holder():
    from rebuild_helpers import make,label,panel
    W,D,H=508,279.4,164
    top=Part('two_bowl_top','walnut_6',G.rrect(W,D,24).difference(unary_union([G.circle(x,D/2,82.5) for x in (130,W-130)])),
        thickness=12,poses=[Pose((-W/2,-D/2,H-12))],note='12 mm walnut finish; confirm bowl flange and cutouts.')
    posts=[]
    for i,x in enumerate((-W/2+35,W/2-59)):
        posts.append(Part('solid_square_posts_'+str(i),'walnut_6',G.rect(24,H-12),thickness=24,cut=False,
            poses=[upright(x,y,0) for y in (-D/2+40,D/2-16)],note='Bought square timber posts, 24 mm section; hidden rear pair inferred.'))
    rail=panel('front_name_rail','walnut_6',W,68,y=-D/2+16,thickness=12,
        engrave=label('BISCUIT',W/2,25,24,W-100),shape=G.rrect(W,68,5))
    rail.engrave_render='eng_frost'
    return make('dog-bowl-holder',[top,rail]+posts,summary='508 x 279.4 x 164 mm walnut two-bowl stand, open posts and low BISCUIT rail.',
        text='BISCUIT',notes='Source solid sides replaced by posts/open space and front light-filled lettering. Bowls omitted. Post joints and rear construction inferred; confirm stability and bowl sizes before cutting.')


# =============================================================== BOXES
@product
def hospital_bracelet_box():
    from rebuild_helpers import make,label,panel,neutral,shadow_frame
    W,H=228.6,228.6
    parts,depth=shadow_frame(W,H,'ivory_6',14,4)
    mat=panel('neutral_display_mat','ivory_3',W-28,H-28,z=14,y=-7)
    parts.append(mat)
    for name,z,material,text in [('baby_band',120,'pink_6','DOS: 03/02/2026 / NAME: WILLA MARIE / DOB: 03/32/2026 / SEX: F / MRN: 012345678'),
        ('mother_band',81,'ivory_3','NAME: MOTHER, EMMA / DOS: 03/02/2026 / DOB: 09/16/1991 / SEX: F')]:
        outline=G.rrect(162,14,3).difference(unary_union([G.circle(x,7,1) for x in range(115,157,6)]))
        band=panel(name,material,162,14,x=-2,z=z,y=-10,shape=outline,thickness=.7,cut=False)
        eng=unary_union([label(t,41,11-i*2.2,1.4,76,'sans') for i,t in enumerate(text.split(' / '))])
        label_part=panel(name+'_label','ivory_3',83,14,x=-20,z=z,y=-10.7,engrave=eng,thickness=.25,cut=False)
        parts.extend([band,label_part])
    plate_eng=unary_union([label('Willa Marie',48,15,6,85),label('March 2, 2026 · 7 lb 4 oz · 20 in',48,5,3.1,90)])
    plate=panel('brass_nameplate','brass_plate',96,26,z=36,y=-10,engrave=plate_eng,cut=False)
    parts.append(plate)
    parts.append(panel('clear_front','acrylic_clear_3',W-28,H-28,z=14,y=-depth+3))
    return make('hospital-bracelet-box',parts,[neutral('baby_photo_placeholder',39,48,67,150,-10.3)],
        summary='228.6 mm square ivory bracelet preservation shadow frame with brass birth plate and neutral photo.',
        text='Willa Marie / March 2, 2026 · 7 lb 4 oz · 20 in',
        notes='Old storage box replaced by photographed display frame. Bands are simplified bought reference blanks; tiny ID markings partly occluded, compare record before engraving. Neutral portrait; backing construction estimated.')


@product
def in_loving_memory_box():
    from rebuild_helpers import make,label
    W,D,H=254,177.8,101.6
    eng=unary_union([label('IN LOVING MEMORY',W/2,133,10,W-28,'sans'),
        label('Memory',W/2,96,27,W-35,'script'),label('SARAH ELIZABETH CHEN',W/2,65,14,W-22),
        label('Always in our hearts. 1965-2023.',W/2,43,10,W-22)])
    parts=finger_box(W,D,H,'walnut_6',name='memory_box',engrave_lid=eng,finger=16)
    clasp=Component('brass_front_clasp','box',(17,3,20),'brass',[Pose((-8.5,-D/2-3,H-12))])
    recess=Component('clasp_dark_recess','box',(4,.3,8),'black_metal',[Pose((-2,-D/2-3.25,H-5))])
    lever=Component('clasp_brass_lever','box',(2,.6,9),'brass',[Pose((-1,-D/2-3.65,H-5.5))])
    latch=Component('clasp_loop','torus',(2.5,.6),'brass',[Pose((0,-D/2-3.3,H+1),(90,0,0))])
    hinges=Component('brass_rear_hinges','box',(24,3,13),'brass',
        [Pose((x,D/2,H-6)) for x in (-80,56)])
    return make('in-loving-memory-box',parts,[clasp,recess,lever,latch,hinges],camera='top_3q',
        summary='254 x 177.8 mm closed walnut memory box with four lid text groups and brass clasp.',
        text='IN LOVING MEMORY / Memory / SARAH ELIZABETH CHEN / Always in our hearts. 1965-2023.',
        notes='Source lid wording and clasp restored; finger joints, hinge and clasp details estimated. Closed main-photo pose controls display.')


@product
def recipe_box():
    from rebuild_helpers import make,label
    W,D,H=174.8,134.8,127
    parts=finger_box(W,D,H,'oak_6',name='recipe_box',lid=False,finger=12)
    eng=label('Recipes - The Alvarez Family',W/2,64,8,W-17)
    lid=Part('open_engraved_lid','oak_6',G.rect(W,D),engrave=eng,
             poses=[Pose((-W/2,D/2,H),(70,0,0))])
    # Five tabbed index dividers, bought paper/card blanks rather than wood cutting parts.
    for i,text in enumerate(['Appetizers','Soups','Entrees','Desserts','Misc.']):
        ch=H-6.4
        shape=unary_union([G.rect(W-18,ch),G.rrect(29,12,2,3+i*29,ch-2)])
        card=Part('divider_'+str(i+1),'ivory_3',shape,
            engrave=label(text,17.5+i*29,ch+1,3.1,27,'sans'),thickness=.5,cut=False,
            poses=[upright(-W/2+9,-D/2+18+i*18,6.4)],note='Bought index divider, printed/marked label; reference only.')
        parts.append(card)
    hinges=Component('lid_hinges','box',(18,5,8),'brass',[Pose((x,D/2-2,H-4)) for x in (-58,40)])
    return make('recipe-box',parts+[lid],[hinges],summary='174.8 x 134.8 mm open honey-wood recipe box with inner-lid caption and five tabbed dividers.',
        text='Recipes - The Alvarez Family / Appetizers / Soups / Entrees / Desserts / Misc.',
        notes='Source open pose, inner-lid engraving and divider labels restored; wood tone, hinge, hidden joinery and card spacing approximate.')


@product
def wine_anniversary_box():
    from rebuild_helpers import make,label
    W,D,H=381,228.6,127
    parts=finger_box(W,D,H,'walnut_6',name='wine_box',lid=False,dividers_x=(105,176,247),finger=14)
    eng=label('The Millers · June 6, 2026',W/2,117,13,W-35)
    lid=Part('open_inner_engraved_lid','walnut_6',G.rect(W,D),engrave=eng,
        poses=[Pose((-W/2,D/2,H),(70,0,0))])
    # Two cradle ribs hold the bottle bay without modeling the bottle prop.
    cradle=G.rect(92,45).difference(G.circle(46,47,27))
    supports=Part('bottle_cradle_ribs','walnut_6',cradle,
        poses=[upright(-W/2+6.4,y,6.4) for y in (-D/2+48,D/2-42)])
    inner_lid=Part('letter_compartment_lid','walnut_3',G.rect(121,D*.52-9),
        engrave=label('est. joinery front panel',60.5,(D*.52-9)/2,4.4,110),
        poses=[Pose((W/2-127,-D/2+D*.48,H-31))])
    ledges=Part('letter_lid_support_ledges','walnut_3',G.rect(125,6),
        poses=[Pose((W/2-130.8,y,H-34.2)) for y in (-D/2+D*.48,D/2-12.4)])
    hinges=Component('brass_lid_hinges','box',(26,6,10),'brass',[Pose((x,D/2-3,H-5)) for x in (-120,94)])
    return make('wine-anniversary-box',parts+[lid,supports,ledges,inner_lid],[hinges],camera='top_3q',
        summary='381 x 228.6 x 127 mm walnut ceremony box, open engraved lid, bottle/glass bays and letter compartment.',
        text='The Millers · June 6, 2026 / TO BE OPENED / On Our 1st Anniversary / June 6, 2027',
        notes='Bottle, glass and loose anniversary-letter props omitted. Compartment layout, cradles, hinges and joinery inferred; confirm actual bottle/glass fit. Full-resolution main crop confirms literal est. joinery front panel on the compartment cover; retained verbatim despite unusual wording.')


@product
def keepsake_ring_box():
    from rebuild_helpers import make,label,fit
    W,D,H=76.2,76.2,28
    parts=finger_box(W,D,H,'oak_6',name='ring_tray',lid=False,finger=9)
    for part in parts:
        part.poses=[Pose((q.loc[0]+37,q.loc[1],q.loc[2]),q.rot) for q in part.poses]
    initials=fit(G.text('E & L','calligraphy',20,0,0,'left'),W-20,25,10,37)
    eng=unary_union([initials,label('EST. 2024',W/2,20,6,W-14)])
    lid=Part('separate_ring_box_lid','oak_6',G.rrect(W,D,2),engrave=eng,
        poses=[Pose((-77.3,-40,0),(60,0,0))],note='Separate lift-off lid, displayed leaning against the tray side.')
    return make('keepsake-ring-box',parts+[lid],summary='76.2 mm square honey-oak open ring tray with separate E & L / EST. 2024 lid.',
        text='E & L / EST. 2024',notes='Replaced hinged dark box/interior message. Fabric cushions, ribbon, rings and staging pillow omitted. Hidden lid locator/joints inferred.')


@product
def playing_card_holder():
    from rebuild_helpers import make,label
    import json
    from pathlib import Path
    from shapely.geometry import shape as read_shape
    W,D,H=151.2,114.3,44.5
    parts=finger_box(W,D,H,'walnut_6',name='deck_box',lid=False,finger=10)
    for p in parts:
        if p.name=='deck_box_front':
            p.shape=p.shape.difference(G.circle(W/2,H+2,10))
        p.poses=[Pose((q.loc[0]+85,q.loc[1],q.loc[2]),q.rot) for q in p.poses]
    path=Path(__file__).resolve().parents[2]/'05_3D_Models/_rebuild_sources/card_box_crest_trace.geojson'
    crest=read_shape(json.loads(path.read_text()))
    eng=unary_union([crest,label('THE MILLER FAMILY',W/2,38,5.2,W-15),label('EST. 2021',W/2,29,4.2,W-20),
        label('LEGENDS OF ARCADIA',W/2,12,8,W-14,'serif_bold'),
        G.line_rect(11,35,W-11,35,.6),G.line_rect(11,45,W-11,45,.6)])
    lid=Part('magnetic_deck_box_lid','walnut_6',G.rect(W,D),engrave=eng,
             poses=[Pose((-W-24,-D/2,6.4))])
    lid_ring=Part('lid_depth_ring','walnut_6',G.rect(W,D).difference(G.rect(W-12.8,D-12.8,6.4,6.4)),
        poses=[Pose((-W-24,-D/2,0))],note='Photo-inferred laminated lift-off lid rim; verify magnet fit and register.')
    magnets=Component('silver_closure_magnets','cyl',(3,1.5),'brushed_alu',
        [Pose((85+x,-D/2+3.2,H-1.3)) for x in (-W/2+12,W/2-12)])
    return make('playing-card-holder',parts+[lid,lid_ring],[magnets],camera='top_3q',
        summary='151.2 x 114.3 mm walnut card-deck box with separate engraved magnetic lid.',
        text='THE MILLER FAMILY / EST. 2021 / LEGENDS OF ARCADIA',
        notes='Replaced stepped playing-card rack. Front finger notch and deeper lift-off lid restored. Source heraldic crest photo-traced, with perspective/edge approximation. Verify magnets, deck fit and finger joints. Printed playing-card deck omitted as prop.')


# =============================================================== SHADOW BOXES / FRAMES
def _shadow_product(slug, name, price, cat, Wo, Ho, title, sub, contents, summary, priority=3,
                    extra_parts=(), border=28.0, border_bottom=44.0, spacers=3):
    eng = unary_union([G.text(title, "script", 11, Wo / 2, border_bottom * 0.5, "center"),
                       G.text(sub, "sans", 3.8, Wo / 2, border_bottom * 0.5 - 11, "center", 1.6)]) \
        if title else None
    parts, depth, interior = shadow_box(Wo, Ho, "walnut_6", border, border_bottom, spacers,
                                        engrave_front=eng, back_mat="walnut_6")
    return Product(slug, name, price, cat, summary, parts + list(extra_parts), contents,
                   stand="wall", camera="wall", priority=priority,
                   hardware=["Wood glue", "Sawtooth hanger", "Linen-covered foam board liner (optional)",
                             "Pins / mounting dots for keepsakes"],
                   assembly=["Glue spacer rings together, then onto the back panel.",
                             "Mount the keepsakes on the back panel.",
                             "Drop in the acrylic glazing, glue the retainer ring and front frame on top."],
                   sample_text=f"{title} / {sub}", personalization="Name/title line, date; customer keepsakes")


@product
def tassel_shadow_box():
    from rebuild_helpers import make,label,panel,shadow_frame
    W,H=228.6,304.8
    parts,depth=shadow_frame(W,H,'navy_6',15,4)
    mat=panel('ivory_mat','ivory_3',W-30,H-30,z=15,y=-8)
    border=G.border_line(W-30,H-30,8,.7)
    mat.engrave=border
    mat.engrave_render='eng_gold'
    parts.append(mat)
    iw,ih=63.5,88.9
    insert=panel('navy_photo_insert','navy_insert_1',iw,ih,x=49,z=137,y=-11,thickness=.3,
        engrave=unary_union([label('PHOTO',iw/2,57,6,iw-10),label('INSERT',iw/2,45,6,iw-10),
                            label('2.5" x 3.5"',iw/2,30,5,iw-9)]))
    gold_border=panel('gold_photo_border','brass_plate',iw+3,ih+3,x=49,z=135.5,y=-11,
        shape=G.rect(iw+3,ih+3).difference(G.rect(iw,ih,1.5,1.5)),cut=False)
    plate=panel('brass_nameplate','brass_plate',144,32,z=37,y=-11,cut=False,
        engrave=unary_union([label('Andrew Demopoulos',72,19,6,134),label('Faith Lutheran · Class of 2026',72,7,4.6,135)]))
    pin=Component('tassel_mount_pin','cyl',(2.8,4),'brass',[Pose((-57,-11,249),(90,0,0))])
    glass=panel('clear_front','acrylic_clear_3',W-30,H-30,z=15,y=-depth+3)
    return make('tassel-shadow-box',parts+[gold_border,insert,plate,glass],[pin],
        summary='228.6 x 304.8 mm navy preservation frame with ivory/gold mat, portrait insert and brass nameplate.',
        text='PHOTO / INSERT / 2.5" x 3.5" / Andrew Demopoulos / Faith Lutheran · Class of 2026',
        notes='Fabric tassel omitted per workflow prop rule; its brass mount remains. Source layout/nameplate restored, frame/mat joinery inferred.')


@product
def wedding_shadow_box():
    from rebuild_helpers import make,label,panel,shadow_frame
    W,H=304.8,304.8
    parts,depth=shadow_frame(W,H,'ivory_6',14,5)
    back=panel('neutral_botanical_backing','ivory_3',W-28,H-28,z=14,y=-7)
    carrier=panel('clear_letter_carrier','acrylic_clear_3',W-29,H-29,z=14.5,y=-depth+3)
    parts.extend([back,carrier])
    text=unary_union([label('Welcome to Our Happily Ever After',W/2,246,9,W-40,'serif_bold'),
        label('The Thompson',W/2,192,28,W-38,'serif_bold'),label('Wedding',W/2,145,34,W-45,'serif_bold'),
        label('Sarah & Michael',W/2,95,21,W-35,'serif_bold'),label('10.14.2023',W/2,62,17,W-55,'serif_bold')])
    outline=Part('letter_shadow_layer','walnut_3',text.buffer(.6),thickness=1,
                 poses=[upright(-W/2,-depth,0)])
    letters=Part('raised_ivory_letters','ivory_3',text,poses=[upright(-W/2,-depth-1,0)])
    parts.extend([outline,letters])
    for p in parts:
        p.poses=[Pose((q.loc[0],q.loc[1],q.loc[2]+12),q.rot) for q in p.poses]
    foot=G.rect(110,38).difference(G.rect(depth+.2,26,15,12))
    stand=Part('wood_tabletop_feet','oak_6',foot,
        poses=[Pose((x,-depth-15,0),(90,0,90)) for x in (-95,88.6)],
        note='Two photo-inferred tabletop support cheeks; verify slot and rear brace geometry.')
    parts.append(stand)
    return make('wedding-shadow-box',parts,summary='304.8 mm square ivory wedding welcome shadow frame, clear carrier, raised wording and wood feet.',
        text='Welcome to Our Happily Ever After / The Thompson / Wedding / Sarah & Michael / 10.14.2023',
        notes='Floral/fabric fill omitted per workflow prop rule, leaving a plain neutral backing. Letter fonts, shadow outline, frame joinery and tabletop feet approximate; confirm stand stability.')


@product
def family_shadow_box():
    from rebuild_helpers import make,label,panel,shadow_frame
    W,H=304.8,177.8
    parts,depth=shadow_frame(W,H,'walnut_6',13,3)
    # The source fill is sheet music: neutral cream printed paper with vector staff lines/notes.
    score=[]
    for y in (28,63,98,133):
        for n in range(5): score.append(G.line_rect(5,y+n*3,W-5,y+n*3,.18))
        for k,x in enumerate(range(16,300,16)):
            ny=y+3*(k%4)
            score.extend([G.ellipse(x,ny,1.7,1.2),G.line_rect(x+1.5,ny,x+1.5,ny+11,.28)])
    score_base=unary_union(score)
    collage=unary_union([affinity.rotate(score_base,angle,origin=(x+48,H/2)).intersection(G.rect(96,H,x,0))
                         for x,angle in [(8,-18),(104,14),(200,-27)]])
    fill=panel('sheet_music_fill','ivory_3',W-26,H-26,z=13,y=-7,engrave=collage)
    fill.engrave_render='eng_burn'
    # score uses overall coordinates, so translate into the fill's own frame.
    fill.engrave=affinity.translate(fill.engrave,-13,-13).intersection(fill.shape)
    carrier=panel('clear_front_carrier','acrylic_clear_3',W-27,H-27,z=13.5,y=-(depth-3))
    words=unary_union([label('THE MILLER FAMILY',W/2,72,24,W-43,'serif_bold'),label('EST. 2023',W/2,43,13,130,'serif_bold')])
    lettering=Part('raised_family_letters','alu_black_1_6',words,poses=[upright(-W/2,-depth,0)])
    tree=unary_union([G.rect(3,10,W/2-1.5,112),G.circle(W/2,128,10),
                     G.circle(W/2-8,124,6),G.circle(W/2+8,124,6),
                     G.circle(W/2-5,134,7),G.circle(W/2+5,134,7)])
    emblem=Part('wood_tree_emblem','oak_3',tree,poses=[upright(-W/2,-depth,0)])
    bolts=Component('silver_standoffs','cyl',(3.3,depth-6.4+2),'brushed_alu',
        [Pose((x,-6.4,z),(90,0,0)) for x in (-W/2+19,W/2-19) for z in (19,H-19)])
    return make('family-shadow-box',parts+[fill,carrier,lettering,emblem],[bolts],
        summary='304.8 x 177.8 mm walnut landscape shadow box, music fill, raised Miller lettering, clear carrier and silver corner posts.',
        text='THE MILLER FAMILY / EST. 2023',stand='wall',camera='wall',
        notes='Portrait box changed to source landscape aspect. Music score, tree outline and hidden frame joinery approximate; no photo textures.')


@product
def memorial_shadow_box():
    from rebuild_helpers import make,label,panel,shadow_frame
    W,H=254,203.2
    parts,depth=shadow_frame(W,H,'champagne_6',15,4)
    inner=196
    inner_h=H-58
    eng=unary_union([label('Walter James Cole',inner/2,80,14,inner-15),
        label('1951 – 2025 · Forever loved, never forgotten',inner/2,59,5.5,inner-12,'serif_italic')])
    memorial=panel('ivory_memorial_panel','ivory_3',inner,inner_h,z=29,y=-depth+8,engrave=eng)
    parts.append(memorial)
    # Subtle blush leaf forms are part of the printed memorial artwork, not flower props.
    for i,(x,z,angle) in enumerate([(-74,151,-35),(74,156,35),(-61,60,20),(71,47,-20)]):
        leaf=affinity.rotate(Polygon([(0,-11),(-4,-6),(-5,0),(-3,7),(0,11),(3,6),(5,0),(3,-7)]),angle,origin=(0,0))
        parts.append(Part('blush_leaf_'+str(i),'pink_6',leaf,thickness=.15,
                          poses=[upright(x,-depth+5,z)]))
    clear=panel('clear_front','acrylic_clear_3',W-30,H-30,z=15,y=-depth+3)
    parts.append(clear)
    bolts=Component('brass_standoffs','cyl',(2.5,depth-9),'brass',
        [Pose((x,-6,z),(90,0,0)) for x in (-94,94) for z in (35,H-35)])
    return make('memorial-shadow-box',parts,[bolts],summary='254 x 203.2 mm landscape pale champagne/ivory memorial shadow frame on four brass posts.',
        text='Walter James Cole / 1951 – 2025 · Forever loved, never forgotten',stand='wall',camera='wall',
        notes='254 mm width retained; 203.2 mm height follows the landscape main-photo surround. Replaces portrait memorabilia layout. Frame finish, subtle printed leaves and paper texture approximate; no portrait invented.')


@product
def anniversary_shadow_box():
    from rebuild_helpers import make,label,panel,neutral
    W,H=304.8,203.2
    window=G.rect(119,92,165,27)
    eng=unary_union([label('THE ANDERSON FAMILY',W/2,160,16,W-25),
        label('Established 1995',84,112,10,140,'script'),
        label('25 Years of',84,76,12,137,'script'),
        label('Love & Laughter',84,52,12,142,'script')])
    back=panel('plain_back','oak_3',W,H)
    face=panel('oak_photo_frame','oak_6',W,H,y=-3.2,shape=G.rect(W,H).difference(window),engrave=eng)
    return make('anniversary-shadow-box',[back,face],[neutral('photo_placeholder',119,92,72.1,27,-8.9)],
        summary='304.8 x 203.2 mm honey-wood landscape anniversary photo frame.',
        text='THE ANDERSON FAMILY / Established 1995 / 25 Years of / Love & Laughter',
        notes='Width retained; square height reduced to 203.2 mm per photo. Plain neutral photograph. Maple approximates oak grain; fonts estimated.')


@product
def graduation_portrait():
    from rebuild_helpers import make,label,panel,neutral
    W,H=279.4,355.6
    opening=G.rect(W-18,H-66,9,56)
    eng=unary_union([label('Class of 2025',W/2,31,13,W-20),label('The best is yet to come.',W/2,12,9,W-18)])
    face=panel('pale_photo_frame','maple_6',W,H,y=-3,shape=G.rrect(W,H,6).difference(opening),engrave=eng)
    back=panel('black_rear','alu_black_1_6',W,H)
    leg=Component('rear_easel_leg','box',(70,6,140),'black_metal',[Pose((-35,59.1666,0),(25,0,0))])
    hinge=Component('rear_easel_hinge','cyl',(2,70),'black_metal',[Pose((-35,0,127),(0,90,0))])
    return make('graduation-portrait',[back,face],[neutral('portrait_placeholder',W-18,H-66,0,56,-5.7),leg,hinge],
        summary='279.4 x 355.6 mm pale rounded photo frame, bottom caption and black rear easel.',
        text='Class of 2025 / The best is yet to come.',notes='Nominal width/height retained. Neutral portrait; font, back leg/hinge and edge bevel estimated.')


@product
def family_tree_wall_art():
    from rebuild_helpers import make,label,panel
    W,H=457.2,304.8
    eng=[]
    def line(points):
        eng.append(LineString(points).buffer(.75))
    for name,x,y in [('Richard',172,264),('Margaret',285,264),('James',49,170),('Elizabeth',101,170),
        ('William',203,170),('Jennifer',253,170),('Robert',357,170),('Lisa',409,170),
        ('Michael',30,65),('Sarah',75,65),('David',120,65),('Christopher',190,65),('Amanda',266,65),
        ('Matthew',349,65),('Lauren',414,65)]:
        eng.append(label(name,x,y,7.2,70))
    line([(172,249),(228,226),(285,249)])
    line([(228,226),(228,201)])
    line([(75,177),(75,201),(383,201),(383,177)])
    line([(228,201),(228,177)])
    for center in (75,228,383):
        line([(center-26,157),(center,140),(center+26,157)])
        line([(center,140),(center,110)])
    eng.extend([G.circle(x,y,2) for x,y in [(228,226),(75,140),(228,140),(383,140),
        (49,157),(101,157),(203,157),(253,157),(357,157),(409,157)]])
    for xs,c in [([30,75,120],75),([190,266],228),([349,414],383)]:
        line([(min(xs),82),(min(xs),110),(max(xs),110),(max(xs),82)])
        for x in xs:
            line([(x,110),(x,82)])
            eng.append(G.circle(x,82,2))
    board=panel('engraved_family_chart','oak_6',W,H,engrave=unary_union(eng))
    rim=panel('thin_oak_frame','oak_3',W,H,y=-6.4,
        shape=G.rect(W,H).difference(G.rect(W-12,H-12,6,6)))
    return make('family-tree-wall-art',[board,rim],summary='457.2 x 304.8 mm landscape honey-oak engraved family chart.',
        text='Richard / Margaret / James / Elizabeth / William / Jennifer / Robert / Lisa / Michael / Sarah / David / Christopher / Amanda / Matthew / Lauren',
        stand='wall',camera='wall',notes='Square layered tree replaced by landscape geometric genealogy graph. Parent connections and frame joinery inferred from source; verify genealogy before manufacture.')


@product
def height_chart_ruler():
    from rebuild_helpers import make,label,panel
    W,H=184.1,1524
    marks=[]
    for inch in range(61):
        y=inch*25.4
        if 8<y<H-8:
            length=70 if inch%12==6 else 45 if inch%6==0 else 30 if inch%3==0 else 18
            marks.append(G.line_rect(8,y,length,y,1.2 if length==70 else .65))
    for number in (2,3,4,5):
        marks.append(label(str(number),135,(number-.5)*304.8-13,39,53))
    board=panel('continuous_growth_board','oak_6',W,H,shape=G.rrect(W,H,12),engrave=unary_union(marks))
    arrow=Polygon([(0,0),(136,0),(158,32),(136,64),(0,64)])
    eng=unary_union([label('GOTCHA DAY',66,37,9,123,'sans_bold'),label('4.12.24',66,17,10,120,'sans')])
    marker=panel('gotcha_day_marker','rust_3',158,64,x=40,z=610,y=-6.4,shape=arrow,engrave=eng)
    marker.engrave_render='eng_frost'
    return make('height-chart-ruler',[board,marker],summary='1524 x 184.1 mm continuous growth ruler with rust Gotcha Day arrow.',
        text='5 / 4 / 3 / 2 / GOTCHA DAY / 4.12.24',stand='wall',camera='wall',
        notes='Replaced two-piece dovetail seam with source continuous rounded board. Mount bottom 6 inches above floor; tick calibration and marker position require physical review. Rust/gold marker approximates rust/white.')


@product
def engraved_cutting_board():
    from rebuild_helpers import make,label
    W,H=349.25,247.65
    shape=G.rrect(W,H,10).difference(G.circle(W-28,H-27,10))
    eng=unary_union([label('M & J',W/2,133,19,180),label('June 14, 2019',W/2,108,10,180,'serif_italic'),
                     label('41.8781° N, 87.6298° W',W/2,84,10,245)])
    p=Part('board_blank','oak_board_19',shape,engrave=eng,cut=False,
           note='Bought 19 mm solid wood board, rounded corners and upper-right hanging hole. Reference outline only.')
    return make('engraved-cutting-board',[p],summary='349.25 x 247.65 x 19 mm engraved honey-wood cutting board.',
        camera='top_3q',text='M & J / June 14, 2019 / 41.8781° N, 87.6298° W',
        notes='Degree symbols normalized from visibly verified photo. Bevel and grain approximate; use food-safe finish and confirm blank dimensions.')


@product
def custom_toy_blocks():
    from rebuild_helpers import make,label,fit
    U=44.5
    parts=[]
    def inscription(text,w=U,h=U,rotate=False):
        if not text: return None
        lines=text.split('/')
        if len(lines)==1 and text.isdigit():
            return fit(label(text,0,0,24,w,'sans'),(.34 if len(text)==1 else .68)*w,.71*h,
                       (.33 if len(text)==1 else .16)*w,.14*h)
        rows=[]
        for i,t in enumerate(lines):
            raw=label(t,0,0,20,w,'sans')
            if len(lines)>1:
                rows.append(fit(raw,.82*w,.28*h,.09*w,(.54-i*.36)*h))
            else:
                rows.append(fit(raw,.84*w,.64*h,.08*w,.18*h))
        art=unary_union(rows)
        if rotate:
            art=affinity.rotate(art,90,origin=(w/2,h/2))
            art=fit(art,.64*w,.84*h,.18*w,.08*h)
        return art
    def block(name,x,y,z,front='',left='',right='',upper='',width=1,rotate=False):
        w=width*U
        p=Part(name,'milestone_maple_44',G.rrect(w,U,1.4),engrave=inscription(front,w,U,rotate),
            engrave_left=inscription(left),engrave_right=inscription(right),
            engrave_upper=inscription(upper,w,U),cut=False,
            poses=[upright(x*U,y*U,z*U)],
            note='Same bought block: front plus named LEFT/RIGHT/UPPER face engraving guides, not extra pieces. Hidden faces blank.')
        parts.append(p)
    block('first_tooth',-4.5,-.1,0,'FIRST/TOOTH','FIRST')
    block('occluded_rear_left',-3.3,.9,0)
    block('nine_side_eight',-3,-.1,0,'9','8')
    block('ten_rear',-2,.7,0,'10')
    block('week',-1.2,-.4,0,'WEEK','WOOT',rotate=True)
    block('weeks',-.2,-.4,0,'WEEKS')
    block('first_steps',.8,-.4,0,'FIRST/STEPS')
    block('first_vertical',1.8,-.4,0,'FIRST',rotate=True)
    block('months',-.6,-.4,1,'MONTHS',width=2)
    block('four',-2.9,-.15,1,'4','WOOT')
    block('five',-1.8,-.15,1,'5')
    block('one_side_two',-2.4,-.15,2,'1','2')
    block('three',1.4,-.4,1,'3',right='3')
    block('first_rear',2.5,.8,0,'FIRST')
    block('twelve',2.8,.25,0,'12')
    block('seven_side_eight',4,-.3,1,'7',right='8')
    block('eight_right',4,-.3,0,'8')
    block('ten_right',5.05,-.3,0,'10',right='10',upper='10')
    block('first_word',5.4,.9,0,'FIRST/WORD')
    return make('custom-toy-blocks',parts,summary='Nineteen honey-maple milestone cubes and long MONTHS block in the source stepped arrangement.',
        text='19-block source inventory; repeated numerals and WOOT retained verbatim.',
        notes='44.5 mm block unit retained. All visible groups included; partly occluded rear-left face left blank. Font, block spacing and rounded edges approximate. Side/upper jigs refer to the same blanks; verify face inventory and stack stability before production.')


@product
def game_night_coasters():
    from rebuild_helpers import make,fit
    d=101.6
    heart=G.heart(d/2,d/2,23)
    heart=heart.difference(heart.buffer(-1.5))
    spade=affinity.rotate(G.heart(d/2,d/2+5,24),180,origin=(d/2,d/2+5))
    spade=unary_union([spade,G.rect(7,13,d/2-3.5,d/2-18)])
    spade=spade.difference(spade.buffer(-1.3))
    cube=Polygon([(33,41),(50,31),(68,42),(68,63),(50,73),(33,63)])
    dice=unary_union([cube.boundary.buffer(.9),LineString([(33,63),(50,53),(68,63)]).buffer(.9),
        G.line_rect(50,53,50,31,1.5)]+[G.circle(x,y,1.8) for x,y in [(40,55),(41,45),(58,47),(59,56),(50,64)]])
    parts=[]
    for i,(name,motif,angle,x,y) in enumerate([('spade',spade,-25,-160,-40),('die',dice,0,-50,0),('heart',heart,25,65,-40)]):
        parts.append(Part('coaster_'+name,'pale_3',G.rrect(d,d,5),engrave=motif,
            poses=[Pose((x,y,i*3.2),(0,0,angle))]))
    return make('game-night-coasters',parts,camera='top_3q',summary='Three pale rounded square coasters with spade, die and heart line art.',
        text='',notes='Replaced walnut engraved-word coasters/holder. Source fanned set retained without hand; motifs/fonts are vector approximations. Verify card-suit artwork.')


@product
def genealogy_coasters():
    from rebuild_helpers import make,label
    d=101.6
    parts=[]
    for i,(title,year) in enumerate([('Grandpa','1948'),('Parent','1974'),('Us','2001'),('Next Gen','2024')]):
        if i<2: pose=upright(-d-3+i*(d+6),1.6,19.2)
        else: pose=Pose((-d-3+(i-2)*(d+6),-d-45,0))
        eng=unary_union([label(title,d/2,55,10,d-12),label(year,d/2,36,8,d-15)])
        disc=Part('coaster_'+str(i+1),'ivory_3',G.circle(d/2,d/2,d/2-1.8),engrave=eng,poses=[pose])
        rim=Part('gold_rim_'+str(i+1),'brass_plate',G.circle(d/2,d/2,d/2).difference(G.circle(d/2,d/2,d/2-1.8)),
                 poses=[pose],thickness=3.2,cut=False)
        parts.extend([disc,rim])
    base,bh,sd=slotted_base(220,30,4,'walnut_6',d+1,3.2,slot_layers=1,slots_x=(-53.8,53.8))
    return make('genealogy-coasters',parts+base,camera='top_3q',
        summary='Four 101.6 mm ivory round generation coasters with gold rims and small walnut holder.',
        text='Grandpa / 1948 / Parent / 1974 / Us / 2001 / Next Gen / 2024',
        notes='Source has two upright and two flat discs; glass prop omitted. Metallic edging/holder construction approximate; verify slot fit and holder assembly.')


@product
def photo_puzzle():
    from rebuild_helpers import make
    from shapely.ops import polygonize
    W,H=254,177.8
    heart=G.heart(89,10,16)
    cuts=G.jigsaw_lines(W,H,10,7,seed=7,tab=.22)
    pieces=list(polygonize(unary_union([G.rect(W,H).boundary,heart.boundary]+cuts)))
    pieces.sort(key=lambda p:(round(p.centroid.y,1),p.centroid.x))
    parts=[];loose=0
    for i,shape in enumerate(pieces):
        x,y=shape.centroid.coords[0]
        pose=Pose((-W/2,-H/2,0))
        is_heart=shape.symmetric_difference(heart).area<.1
        if is_heart:
            angle=-12
            target=(-W/2+42,-H/2-13)
            c=affinity.rotate(shape,angle,origin=(0,0)).centroid
            pose=Pose((target[0]-c.x,target[1]-c.y,0),(0,0,angle))
        elif y<H*.20 and x<W*.60 and loose<6:
            targets=[(-W/2-24,-H/2-10),(-W/2-22,-H/2-50),(-W/2+28,-H/2-45),
                     (-W/2+72,-H/2-70),(-W/2+119,-H/2-45),(-W/2+166,-H/2-62)]
            angle=(-1)**loose*14
            c=affinity.rotate(shape,angle,origin=(0,0)).centroid
            target=targets[loose]
            pose=Pose((target[0]-c.x,target[1]-c.y,0),(0,0,angle))
            loose+=1
        parts.append(Part('puzzle_piece_'+str(i+1),'ivory_3',shape.buffer(-.08),poses=[pose],thickness=3,
                          note='Plain neutral photo-print placeholder. Same piece contour as the cutting file; heart is cut from an actual cell, not an additional unmatched piece.'))
    return make('photo-puzzle',parts,camera='top_3q',summary='254 x 177.8 mm neutral landscape jigsaw with six scattered pieces and a matching heart whimsy piece.',
        notes='Real family photo omitted; plain neutral faces required. Height follows landscape proportions; tab pattern, heart position and loose-piece arrangement approximate. Verify inventory, kerf and print registration before cutting.')
