DEFINITIONS = {}
DEFINITIONS['family-tree-wall-art'] = '''def family_tree_wall_art():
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
'''
DEFINITIONS['height-chart-ruler'] = '''def height_chart_ruler():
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
'''
DEFINITIONS['family-shadow-box'] = '''def family_shadow_box():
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
'''
DEFINITIONS['memorial-shadow-box'] = '''def memorial_shadow_box():
    from rebuild_helpers import make,label,panel,shadow_frame
    W,H=254,254
    parts,depth=shadow_frame(W,H,'champagne_6',15,4)
    inner=196
    eng=unary_union([label('Walter James Cole',inner/2,103,16,inner-15),
        label('1951 – 2025 · Forever loved, never forgotten',inner/2,78,5.8,inner-12,'serif_italic')])
    memorial=panel('ivory_memorial_panel','ivory_3',inner,inner,z=29,y=-depth+8,engrave=eng)
    parts.append(memorial)
    # Subtle blush leaf forms are part of the printed memorial artwork, not flower props.
    for i,(x,z,angle) in enumerate([(-74,199,-35),(74,204,35),(-61,65,20),(71,47,-20)]):
        leaf=G.ellipse(0,0,6,14,angle=angle)
        parts.append(Part('blush_leaf_'+str(i),'pink_6',leaf,thickness=.15,
                          poses=[upright(x,-depth+5,z)]))
    clear=panel('clear_front','acrylic_clear_3',W-30,H-30,z=15,y=-depth+3)
    parts.append(clear)
    bolts=Component('brass_standoffs','cyl',(2.5,depth-9),'brass',
        [Pose((x,-6,z),(90,0,0)) for x in (-94,94) for z in (35,219)])
    return make('memorial-shadow-box',parts,[bolts],summary='254 mm square pale champagne/ivory memorial shadow frame on four brass posts.',
        text='Walter James Cole / 1951 – 2025 · Forever loved, never forgotten',stand='wall',camera='wall',
        notes='Square source replaces portrait memorabilia layout. Frame finish, subtle printed leaves and paper texture approximate; no portrait invented.')
'''
DEFINITIONS['hospital-bracelet-box'] = '''def hospital_bracelet_box():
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
'''
DEFINITIONS['tassel-shadow-box'] = '''def tassel_shadow_box():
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
'''
DEFINITIONS['game-night-coasters'] = '''def game_night_coasters():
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
'''
DEFINITIONS['genealogy-coasters'] = '''def genealogy_coasters():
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
'''
