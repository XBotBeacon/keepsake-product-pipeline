"""Corrections from direct main/gallery comparison on 26 October."""
def revise(definitions):
    s=definitions['custom-toy-blocks']
    start=s.index('        cap=.25*h')
    end=s.index('        return art',start)
    s=s[:start]+'''        rows=[]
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
'''+s[end:]
    definitions['custom-toy-blocks']=s
    s=definitions['family-ornaments']
    s=s.replace('make,label,panel,ring,snowflake,leaf_wreath,floral_sprigs', 'make,label,panel,ring,snowflake,leaf_wreath,floral_sprigs,fit')
    s=s.replace('floral_sprigs(d/2,15,44,8)', 'fit(floral_sprigs(d/2,15,44,8),46,13,15,11)')
    s=s.replace("if i==6: outline=outline.difference(deer)", "if i==6: designs.append(unary_union([fit(deer,32,43,22,23),G.star(d/2,13,3,n=5)]))")
    s=s.replace('Polygon([(x-7,14),(x,31),(x+7,14)])', 'Polygon([(x-4,18),(x,31),(x+4,18)])')
    s=s.replace("engrave=designs[i] if i<6 else None", "engrave=designs[i]")
    s=s.replace("parts.append(part)", "part.engrave_render='eng_gold' if i in (0,1,5) else 'eng_dark'\n        parts.append(part)")
    s=s.replace("(0,90,0),'brushed_gold'", "(90,0,0),'brushed_gold'")
    s=s.replace("and reindeer disc.", "and engraved reindeer disc.")
    definitions['family-ornaments']=s
    definitions['grad-cap-topper']='''def grad_cap_topper():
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
'''
    s=definitions['metal-ornament']
    s=s.replace("label('OLIVIA',d/2,34,15,60,'sans')", "label('OLIVIA',d/2,34,15,53,'serif')")
    s=s.replace("(0,90,0)))", "(90,0,0)))")
    definitions['metal-ornament']=s
    # Loose letter is a staging prop. Wording is retained in the documented source,
    # but only the studio's wood compartment and lid are modeled.
    s=definitions['wine-anniversary-box']
    s=s.replace('dividers_x=(105,247)', 'dividers_x=(105,176,247)')
    s=s.replace('G.rect(121,D-18)', 'G.rect(121,D*.52-9)')
    s=s.replace('Pose((W/2-127,-D/2+9,H-31))', 'Pose((W/2-127,-D/2+D*.48,H-31))')
    s=s.replace('for y in (-D/2+6.4,D/2-12.4)', 'for y in (-D/2+D*.48,D/2-12.4)')
    s=s.replace("G.rect(121,D*.52-9),", "G.rect(121,D*.52-9),\n        engrave=label('est. joinery front panel',60.5,(D*.52-9)/2,4.4,110),")
    start=s.index("    envelope=Part(")
    end=s.index("    hinges=Component",start)
    s=s[:start]+s[end:]
    s=s.replace("inner_lid,envelope]", "inner_lid]")
    s=s.replace("Bottle and glass props omitted.", "Bottle, glass and loose anniversary-letter props omitted.")
    s=s.replace('Record annotation est. joinery front panel is not physical engraving and is omitted.',
        'Full-resolution main crop confirms literal est. joinery front panel on the compartment cover; retained verbatim despite unusual wording.')
    definitions['wine-anniversary-box']=s
    s=definitions['signed-wedding-board']
    s='\n'.join("    messages=[m for m in text.split(chr(10)*2) if m.strip()]" if line.strip().startswith('messages=') else line for line in s.splitlines())
    s='\n'.join("            if t.strip()==chr(0x2661): art.append(G.heart(d/2,baseline+2,5))" if line.strip().startswith('if t.strip()==') else line for line in s.splitlines())
    s=s.replace('transcription has fewer distinct messages than discs, so untranscribed disc stays blank.', 'all 21 transcribed messages mapped row by row.')
    s=s.replace('(len(lines)/2-n)*5.1-3', '(len(lines)/2-n)*7-4')
    s=s.replace("baseline,3.7,d-9,'script'", "baseline,6,d-9,'script'")
    definitions['signed-wedding-board']=s
    s=definitions['playing-card-holder']
    s=s.replace('    for p in parts:', "    for p in parts:\n        if p.name=='deck_box_front':\n            p.shape=p.shape.difference(G.circle(W/2,H+2,10))")
    s=s.replace("poses=[Pose((-W-24,-D/2,0))])", "poses=[Pose((-W-24,-D/2,6.4))])")
    s=s.replace("    magnets=Component", "    lid_ring=Part('lid_depth_ring','walnut_6',G.rect(W,D).difference(G.rect(W-12.8,D-12.8,6.4,6.4)),\n        poses=[Pose((-W-24,-D/2,0))],note='Photo-inferred laminated lift-off lid rim; verify magnet fit and register.')\n    magnets=Component")
    s=s.replace("parts+[lid],[magnets]", "parts+[lid,lid_ring],[magnets]")
    s=s.replace('Source heraldic crest photo-traced,', 'Front finger notch and deeper lift-off lid restored. Source heraldic crest photo-traced,')
    definitions['playing-card-holder']=s
    s=definitions['memorial-shadow-box']
    s=s.replace('W,H=254,254','W,H=254,203.2')
    s=s.replace('inner=196','inner=196\n    inner_h=H-58')
    s=s.replace("inner/2,103,16", "inner/2,80,14")
    s=s.replace("inner/2,78,5.8", "inner/2,59,5.5")
    s=s.replace("inner,inner,z=29", "inner,inner_h,z=29")
    s=s.replace("(-74,199,-35),(74,204,35),(-61,65,20),(71,47,-20)", "(-74,151,-35),(74,156,35),(-61,60,20),(71,47,-20)")
    s=s.replace("leaf=G.ellipse(0,0,6,14,angle=angle)", "leaf=affinity.rotate(Polygon([(0,-11),(-4,-6),(-5,0),(-3,7),(0,11),(3,6),(5,0),(3,-7)]),angle,origin=(0,0))")
    s=s.replace("for z in (35,219)", "for z in (35,H-35)")
    s=s.replace("254 mm square pale", "254 x 203.2 mm landscape pale")
    s=s.replace("Square source replaces portrait memorabilia layout.", "254 mm width retained; 203.2 mm height follows the landscape main-photo surround. Replaces portrait memorabilia layout.")
    definitions['memorial-shadow-box']=s
    definitions['wedding-cake-topper']='''def wedding_cake_topper():
    from rebuild_helpers import make
    from pathlib import Path
    from shapely.geometry import shape as read_shape
    import json
    trace=Path(__file__).resolve().parents[2]/'05_3D_Models/_rebuild_sources/session_20261026/wedding_topper_trace.geojson'
    shape=read_shape(json.loads(trace.read_text(encoding='utf-8')))
    p=Part('traced_just_married_topper','walnut_3',shape,poses=[upright(-83,0,0)])
    return make('wedding-cake-topper',[p],summary='166 mm walnut Just / Married topper traced from the product gallery, integral pick.',
        text='Just / Married',notes='Photo-traced script replaces font substitution. Perspective, charred edge and 1.1 mm local bridges approximate. Cake and flowers omitted; verify thin webs and food-safe pick.')
'''
    definitions['photo-puzzle']='''def photo_puzzle():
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
'''
