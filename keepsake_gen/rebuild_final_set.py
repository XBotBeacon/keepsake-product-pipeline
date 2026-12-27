DEFINITIONS={}
DEFINITIONS['custom-toy-blocks']='''def custom_toy_blocks():
    from rebuild_helpers import make,label,fit
    U=44.5
    parts=[]
    def inscription(text,w=U,h=U,rotate=False):
        if not text: return None
        lines=text.split('/')
        if len(lines)==1 and text.isdigit():
            return fit(label(text,0,0,24,w,'sans'),(.34 if len(text)==1 else .68)*w,.71*h,
                       (.33 if len(text)==1 else .16)*w,.14*h)
        cap=.25*h if len(lines)>1 else .58*h
        art=unary_union([label(t,w/2,(.58-i*.33)*h,cap,w*.86,'sans') for i,t in enumerate(lines)])
        if rotate: art=affinity.rotate(art,90,origin=(w/2,h/2))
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
'''
DEFINITIONS['pet-silhouette-wall-art']='''def pet_silhouette_wall_art():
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
'''
DEFINITIONS['family-ornaments']='''def family_ornaments():
    from rebuild_helpers import make,label,panel,ring,snowflake,leaf_wreath,floral_sprigs
    d=76.2
    positions=[(-95,120),(0,112),(95,102),(-142,3),(-47,0),(47,0),(142,0)]
    materials=['forest_3','burgundy_3','ivory_3','ochre_3','ivory_3','forest_3','ochre_3']
    designs=[]
    trees=[]
    for x in (15,30,46,61):
        trees.append(Polygon([(x-7,14),(x,31),(x+7,14)]).boundary.buffer(.4))
    designs.append(unary_union([label('Merry',d/2,48,8,55),label('2026',d/2,36,6,48)]+trees))
    designs.append(unary_union([label('The',d/2,48,8,60),label('Andersons',d/2,32,8,67),floral_sprigs(d/2,15,44,8)]))
    designs.append(snowflake(d/2,d/2,22).boundary.buffer(.35))
    designs.append(unary_union([label('Family',d/2,43,7,52),label('of 4',d/2,31,7,48),G.heart(d/2,19,6),leaf_wreath(d/2,37,53,54,12,.35)]))
    designs.append(unary_union([label('Let it',d/2,42,5.5,43),label('Snow',d/2,31,5.5,43)]))
    designs.append(unary_union([label('Est.',d/2,46,8,55),label('2016',d/2,32,8,55),floral_sprigs(d/2,15,44,8)]))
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
        if i==6: outline=outline.difference(deer)
        outline=outline.difference(G.circle(d/2,d-4.2,1.6))
        part=panel('ornament_'+str(i+1),mat,d,d,x=x,z=z,shape=outline,engrave=designs[i] if i<6 else None)
        parts.append(part)
        cords.append(ring('gold_loop_'+str(i+1),17,.35,(x,-1.5,z+d+12.8),(0,90,0),'brushed_gold'))
    return make('family-ornaments',parts,cords,summary='Seven source holiday ornaments: green/burgundy/ivory/ochre discs, cream cut snowflake and reindeer disc.',
        text='Merry / 2026 / The / Andersons / Family / of 4 / Let it / Snow / Est. / 2016',
        notes='Replaced four name discs with all seven source designs. Line-art trees, leaves, snowflakes and reindeer are approximations; verify tracing, hole webs and cord knots before cutting.')
'''
DEFINITIONS['photo-puzzle']='''def photo_puzzle():
    from rebuild_helpers import make
    from shapely.ops import polygonize
    W,H=254,177.8
    cuts=G.jigsaw_lines(W,H,10,7,seed=7,tab=.22)
    pieces=list(polygonize(unary_union([G.rect(W,H).boundary]+cuts)))
    pieces.sort(key=lambda p:(round(p.centroid.y,1),p.centroid.x))
    parts=[];loose=0
    for i,shape in enumerate(pieces):
        x,y=shape.centroid.coords[0]
        pose=Pose((-W/2,-H/2,0))
        if y<H*.23 and x<W*.48 and loose<6:
            # Same piece, translated out of the lower edge as in the main photo.
            pose=Pose((-W/2-45+loose*13,-H/2-53-(loose%2)*12,0),(0,0,(-1)**loose*14))
            loose+=1
        parts.append(Part('puzzle_piece_'+str(i+1),'ivory_3',shape.buffer(-.08),poses=[pose],thickness=3,
                          note='Birch/photo-print stock; face shown plain neutral by policy. Jigsaw contour same as cut file.'))
    # Source also includes a small heart-shaped loose piece.
    heart=Part('loose_heart','ivory_3',G.heart(8,8,16),thickness=3,
               poses=[Pose((-70,-H/2-31,0))],note='Neutral-print heart whimsy piece; verify actual puzzle artwork/placement.')
    return make('photo-puzzle',parts+[heart],camera='top_3q',summary='254 x 177.8 mm neutral-print landscape jigsaw, partially assembled with six moved pieces and loose heart.',
        notes='Family photograph deliberately replaced by plain neutral panels. Height inferred from landscape photo; exact jigsaw tab pattern and loose-piece arrangement approximate. Confirm piece inventory, kerf and print registration before cutting.')
'''
DEFINITIONS['signed-wedding-board']='''def signed_wedding_board():
    from rebuild_helpers import make,label,panel
    from pathlib import Path
    import json
    record=Path(__file__).resolve().parents[2].parent/'keepsake-site/photos/gallery/records/signed-wedding-board.json'
    text=json.loads(record.read_text(encoding='utf-8'))['textOnPiece']
    # Transcription's heart may be UTF-8 decoded through Windows-1252.
    text=text.replace('â™¡','♡')
    messages=[m for m in text.split('\\n\\n') if m.strip()]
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
            baseline=d/2+(len(lines)/2-n)*5.1-3
            if t.strip()=='♡': art.append(G.heart(d/2,baseline+2,5))
            else: art.append(label(t,d/2,baseline,3.7,d-9,'script'))
        mat='walnut_3' if i in (5,9,16) else 'pale_3'
        disc=panel('signed_disc_'+str(i+1),mat,d,d,x=x-W/2,z=z,y=-6.4,
                   shape=G.circle(d/2,d/2,d/2),engrave=unary_union(art) if art else None)
        parts.append(disc)
    return make('signed-wedding-board',parts,summary='508 x 250 mm walnut board with three rows of seven pale/stained round signed discs.',
        text=text,notes='Portrait heart-drop frame replaced by 21 source round discs. Handwriting fonts/stain placement and hidden mounting approximate; transcription has fewer distinct messages than discs, so untranscribed disc stays blank. Verify signatures and layout before production.')
'''
DEFINITIONS['wedding-shadow-box']='''def wedding_shadow_box():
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
'''
