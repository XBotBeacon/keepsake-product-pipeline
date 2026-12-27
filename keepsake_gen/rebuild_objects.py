DEFINITIONS={}
DEFINITIONS['dog-bowl-holder']='''def dog_bowl_holder():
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
'''
DEFINITIONS['in-loving-memory-box']='''def in_loving_memory_box():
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
'''
DEFINITIONS['keepsake-ring-box']='''def keepsake_ring_box():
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
'''
DEFINITIONS['recipe-box']='''def recipe_box():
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
'''
DEFINITIONS['playing-card-holder']='''def playing_card_holder():
    from rebuild_helpers import make,label
    import json
    from pathlib import Path
    from shapely.geometry import shape as read_shape
    W,D,H=151.2,114.3,44.5
    parts=finger_box(W,D,H,'walnut_6',name='deck_box',lid=False,finger=10)
    for p in parts:
        p.poses=[Pose((q.loc[0]+85,q.loc[1],q.loc[2]),q.rot) for q in p.poses]
    path=Path(__file__).resolve().parents[2]/'05_3D_Models/_rebuild_sources/card_box_crest_trace.geojson'
    crest=read_shape(json.loads(path.read_text()))
    eng=unary_union([crest,label('THE MILLER FAMILY',W/2,38,5.2,W-15),label('EST. 2021',W/2,29,4.2,W-20),
        label('LEGENDS OF ARCADIA',W/2,12,8,W-14,'serif_bold'),
        G.line_rect(11,35,W-11,35,.6),G.line_rect(11,45,W-11,45,.6)])
    lid=Part('magnetic_deck_box_lid','walnut_6',G.rect(W,D),engrave=eng,
             poses=[Pose((-W-24,-D/2,0))])
    magnets=Component('silver_closure_magnets','cyl',(3,1.5),'brushed_alu',
        [Pose((85+x,-D/2+3.2,H-1.3)) for x in (-W/2+12,W/2-12)])
    return make('playing-card-holder',parts+[lid],[magnets],camera='top_3q',
        summary='151.2 x 114.3 mm walnut card-deck box with separate engraved magnetic lid.',
        text='THE MILLER FAMILY / EST. 2021 / LEGENDS OF ARCADIA',
        notes='Replaced stepped playing-card rack. Source heraldic crest photo-traced, with perspective/edge approximation. Verify magnets, deck fit and finger joints. Printed playing-card deck omitted as prop.')
'''
DEFINITIONS['wine-anniversary-box']='''def wine_anniversary_box():
    from rebuild_helpers import make,label
    W,D,H=381,228.6,127
    parts=finger_box(W,D,H,'walnut_6',name='wine_box',lid=False,dividers_x=(105,247),finger=14)
    eng=label('The Millers · June 6, 2026',W/2,117,13,W-35)
    lid=Part('open_inner_engraved_lid','walnut_6',G.rect(W,D),engrave=eng,
        poses=[Pose((-W/2,D/2,H),(70,0,0))])
    # Two cradle ribs hold the bottle bay without modeling the bottle prop.
    cradle=G.rect(92,45).difference(G.circle(46,47,27))
    supports=Part('bottle_cradle_ribs','walnut_6',cradle,
        poses=[upright(-W/2+6.4,y,6.4) for y in (-D/2+48,D/2-42)])
    inner_lid=Part('letter_compartment_lid','walnut_3',G.rect(121,D-18),
        poses=[Pose((W/2-127,-D/2+9,H-31))])
    ledges=Part('letter_lid_support_ledges','walnut_3',G.rect(125,6),
        poses=[Pose((W/2-130.8,y,H-34.2)) for y in (-D/2+6.4,D/2-12.4)])
    envelope=Part('neutral_anniversary_letter','ivory_3',G.rect(112,82),thickness=.5,cut=False,
        engrave=unary_union([label('TO BE OPENED',56,60,5.5,103),label('On Our 1st Anniversary',56,40,4.2,105),
                            label('June 6, 2027',56,24,5.2,102)]),poses=[Pose((W/2-122,-D/2+20,H-27.65))])
    hinges=Component('brass_lid_hinges','box',(26,6,10),'brass',[Pose((x,D/2-3,H-5)) for x in (-120,94)])
    return make('wine-anniversary-box',parts+[lid,supports,ledges,inner_lid,envelope],[hinges],camera='top_3q',
        summary='381 x 228.6 x 127 mm walnut ceremony box, open engraved lid, bottle/glass bays and letter compartment.',
        text='The Millers · June 6, 2026 / TO BE OPENED / On Our 1st Anniversary / June 6, 2027',
        notes='Bottle and glass props omitted. Compartment layout, cradles, hinges and joinery inferred; confirm actual bottle/glass fit. Record annotation est. joinery front panel is not physical engraving and is omitted.')
'''
DEFINITIONS['metal-ornament']='''def metal_ornament():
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
    eng=unary_union(arc+[label('OLIVIA',d/2,34,15,60,'sans'),label('2024',d/2,17,7,40,'sans')])
    p=panel('silver_baby_ornament','alu_brushed_0_8',d,d,engrave=eng,
        shape=G.circle(d/2,d/2,d/2).difference(G.circle(d/2,d-4.5,1.7)))
    chain=[ring('silver_link_'+str(i),2.2,.4,(0,-.4,d-3+i*3.7),(0,90,0) if i%2==0 else (90,0,0)) for i in range(3)]
    chain.append(ring('silver_hanging_loop',14,.4,(0,-.4,d+18),(0,90,0)))
    return make('metal-ornament',[p],chain,summary='88.9 mm brushed silver circular baby ornament with arched Christmas header and silver loop.',
        text='Baby’s First Christmas / OLIVIA / 2024',notes='Source wording, circular blank and arched header restored; font spacing and hook/link hardware approximate. Verify hole web and engraving stock.')
'''
DEFINITIONS['wedding-cake-topper']='''def wedding_cake_topper():
    from rebuild_helpers import make,fit,connect
    W=166
    words=unary_union([fit(G.text('Just','brush',35,0,0,'left'),104,48,35,82),
                      fit(G.text('Married','brush',35,0,0,'left'),166,60,0,30)])
    shape=connect(unary_union([words,G.rect(4,58,81,0)]),1.3)
    p=Part('just_married_topper','walnut_3',shape,poses=[upright(-W/2,0,0)])
    return make('wedding-cake-topper',[p],summary='166 mm dark walnut Just / Married calligraphy topper with integral center pick.',
        text='Just / Married',notes='Source two-line phrase replaces personalized names. Brush font and connecting strokes approximate; verify minimum webs and food-safe pick. Cake/flowers omitted.')
'''
DEFINITIONS['grad-cap-topper']='''def grad_cap_topper():
    from rebuild_helpers import make,label,connect
    W,H=241.3,241.3
    diamond=Polygon([(0,H/2),(W/2,H),(W,H/2),(W/2,0)])
    border=diamond.difference(diamond.buffer(-4.5))
    band=G.rect(W,16,0,119).intersection(diamond)
    words=unary_union([label('CLASS OF',W/2,185,11,105,'serif_bold'),label('2024',W/2,157,25,110,'serif_bold'),
        label("SARAH'S",W/2,77,29,170,'serif_bold'),label('GRAD',W/2,56,13,90,'serif_bold'),
        label('YEAR',W/2,24,29,94,'serif_bold')])
    shape=connect(unary_union([border,band,words]),1.4).difference(G.circle(W/2,H/2,4))
    p=Part('diamond_graduation_overlay','pale_3',shape)
    return make('grad-cap-topper',[p],camera='top_3q',summary='241.3 mm diamond wood cap overlay with source 2024/SARAH’S/GRAD/YEAR cut lettering.',
        text="CLASS OF / 2024 / SARAH'S / GRAD / YEAR",notes='Mortarboard fabric, tassel and button omitted as props. Diamond proportions/lettering joins approximate; verify button opening and thin bridges before cutting.')
'''
DEFINITIONS['graduation-cards']='''def graduation_cards():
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
'''
