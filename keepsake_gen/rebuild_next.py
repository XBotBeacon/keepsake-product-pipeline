"""Apply a reviewed photo definition, then generate only that product."""
import sys
from rebuild_control import replace_definition

DEFINITIONS = {}
DEFINITIONS['acrylic-cake-topper'] = '''def acrylic_cake_topper():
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
'''
DEFINITIONS['anniversary-shadow-box'] = '''def anniversary_shadow_box():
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
'''
DEFINITIONS['class-keychain'] = '''def class_keychain():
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
'''
DEFINITIONS['class-ornament'] = '''def class_ornament():
    from rebuild_helpers import make,label,panel,ring
    d=88.9
    eng=unary_union([label('2026',d/2,46,14,64,'serif_bold'),label('WILDCATS',d/2,28,8,74,'sans')])
    p=panel('round_ornament','pale_3',d,d,engrave=eng,shape=ornament_outline(d,6,4))
    cord=ring('gold_cord_loop',18,.35,(0,-1.7,d+20.7),(0,90,0),'brushed_gold')
    return make('class-ornament',[p],[cord],summary='88.9 mm pale wood ornament, two source text lines and gold cord.',
        text='2026 / WILDCATS',notes='Removed extra name, class-of and border. Cord shown as a closed loop; knot and fiber texture omitted.')
'''

from rebuild_more import DEFINITIONS as MORE
DEFINITIONS.update(MORE)
from rebuild_frames import DEFINITIONS as FRAMES
DEFINITIONS.update(FRAMES)
from rebuild_objects import DEFINITIONS as OBJECTS
DEFINITIONS.update(OBJECTS)
from rebuild_final_set import DEFINITIONS as FINAL
DEFINITIONS.update(FINAL)

from rebuild_session_definitions import revise
revise(DEFINITIONS)

if __name__ == '__main__':
    slug=sys.argv[1]
    replace_definition(slug,DEFINITIONS[slug])
    import run_all
    run_all.main({slug})
