"""Photo-reviewed definitions applied individually by rebuild_next.py."""
DEFINITIONS = {}
DEFINITIONS['dorm-nameplate'] = '''def dorm_nameplate():
    from rebuild_helpers import make,label,panel
    W,H=254,53
    p=panel('white_nameplate','acrylic_white_3',W,H,
        engrave=label('MAYA CHEN',W/2,19,14,190),shape=G.rrect(W,H,3))
    return make('dorm-nameplate',[p],summary='254 x 53 mm thin white rounded nameplate.',text='MAYA CHEN',
        notes='Height reduced from 76.2 to 53 mm to match wide shallow source. Rear support/stability must be verified; no visible feet invented.')
'''
DEFINITIONS['engraved-cutting-board'] = '''def engraved_cutting_board():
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
'''
DEFINITIONS['engraved-guest-book'] = '''def engraved_guest_book():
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
'''
DEFINITIONS['family-sign'] = '''def family_sign():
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
'''
DEFINITIONS['graduation-portrait'] = '''def graduation_portrait():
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
'''
DEFINITIONS['save-the-date-magnet'] = '''def save_the_date_magnet():
    from rebuild_helpers import make,label,panel
    W,H=88.9,63.5
    eng=unary_union([label('Grace & Theo',W/2,35,8,W-12),label('Save the Date',W/2,23,5,W-30,'serif_italic'),
        label('10.10.26',W/2,13,3.8,W-25),G.line_rect(9,26,20,26,.35),G.line_rect(69,26,80,26,.35)])
    p=panel('magnet_front','birch_3',W,H,shape=G.rrect(W,H,7),engrave=eng,y=-1)
    magnet=panel('full_magnetic_back','magnetic_sheet_1',W-1,H-1,z=.5,thickness=1,shape=G.rrect(W-1,H-1,6),cut=False)
    return make('save-the-date-magnet',[magnet,p],summary='88.9 x 63.5 mm rounded tan magnet with full dark magnetic backing.',
        text='Grace & Theo / Save the Date / 10.10.26',stand='wall',camera='wall',
        notes='Text and rounded rectangle match main; magnetic sheet is a bought blank/reference, verify sheet material before laser work.')
'''
DEFINITIONS['save-the-date-ornament'] = '''def save_the_date_ornament():
    from rebuild_helpers import make,label,panel,ring
    W,H=88.9,63.5
    eng=unary_union([label('Grace & Theo',W/2,34,8,W-12),label('Save the Date',W/2,23,5,W-30,'serif_italic'),
        label('10.10.26',W/2,12,3.8,W-25),G.line_rect(9,26,20,26,.35),G.line_rect(69,26,80,26,.35)])
    p=panel('rounded_rectangle_ornament','birch_3',W,H,engrave=eng,
            shape=G.rrect(W,H,7).difference(G.circle(W/2,H-5,1.8)))
    loop=ring('jute_loop',23,.6,(0,-1.5,H+18),(0,90,0),'oak_photo')
    return make('save-the-date-ornament',[p],[loop],summary='88.9 x 63.5 mm rounded tan ornament with centered hole and jute loop.',
        text='Grace & Theo / Save the Date / 10.10.26',notes='Circular original replaced by photographed rectangle. Jute loop simplified; knot/fibers not reproduced.')
'''
DEFINITIONS['table-designators'] = '''def table_designators():
    from rebuild_helpers import make,label
    W,H=152.4,101.6
    eng=unary_union([label('Eleanor Vance',W/2,55,16,W-18,'script'),label('Table 4',W/2,24,12,W-22,'script')])
    # Two equal thin panels meet at their top edges, like the photographed tent.
    a=math.radians(15)
    front=Part('tent_front','oak_3',G.rect(W,H),engrave=eng,poses=[Pose((-W/2,-H*math.sin(a),0),(75,0,0))])
    back=Part('tent_back','oak_3',G.rect(W,H),poses=[Pose((-W/2,H*math.sin(a),0),(105,0,0))])
    return make('table-designators',[front,back],summary='152.4 x 101.6 mm light wood tent place card.',
        text='Eleanor Vance / Table 4',notes='Replaced ten arch/table-number designs with one photographed place card. Top hinge/crease inferred; verify veneer hinge assembly.')
'''
DEFINITIONS['pet-memorial'] = '''def pet_memorial():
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
'''
DEFINITIONS['milestone-plaque'] = '''def milestone_plaque():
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
'''
DEFINITIONS['nursery-sign'] = '''def nursery_sign():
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
'''
DEFINITIONS['house-sign-metal'] = '''def house_sign_metal():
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
'''
DEFINITIONS['house-sign-wood'] = '''def house_sign_wood():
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
'''
