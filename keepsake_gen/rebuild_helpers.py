"""Small shared photo-rebuild helpers; all laser geometry stays in the generator."""
import json
import math
from pathlib import Path
from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union, nearest_points
import geom as G
from model import Component, Part, Pose, Product, MATERIALS
from builders import upright

ROOT = Path(__file__).resolve().parents[2]
META = json.loads((ROOT/'05_3D_Models/_rebuild_sources/original_product_metadata.json').read_text())
G.FONTS.update(calligraphy='ITCEDSCR.TTF', brush='BRUSHSCI.TTF', photo_sans='arial.ttf')
for key,thickness,render in [('oak_3',3.2,'oak_photo'),('oak_6',6.4,'oak_photo'),
                            ('oak_board_19',19,'oak_photo'),('pink_6',6,'pink_photo'),
                            ('forest_3',3,'forest_photo'),('burgundy_3',3,'burgundy_photo'),
                            ('ochre_3',3,'ochre_photo'),('ivory_3',3,'ivory_photo'),
                            ('ivory_6',6,'ivory_photo'),('navy_6',6.4,'navy'),('pale_3',3.2,'pale_photo')]:
    MATERIALS[key]=dict(t=thickness,label=key.replace('_',' ')+' mm; estimated photo finish',render=render,laser=True)
MATERIALS['magnetic_sheet_1']=dict(t=1,label='Bought flexible magnetic sheet 1 mm; reference only',render='black_metal',laser=False)
MATERIALS['milestone_maple_44']=dict(t=44.5,label='Bought hard maple milestone block 44.5 mm; engrave only',render='pale_photo',laser=False)
MATERIALS['rust_3']=dict(t=3,label='Painted wood 3 mm, rust-brown finish',render='rust_photo',laser=True)
MATERIALS['champagne_6']=dict(t=6,label='Champagne-finished frame stock 6 mm',render='champagne_photo',laser=True)
MATERIALS['navy_6']['render']='navy_photo'
MATERIALS['navy_insert_1']=dict(t=1.6,label='Navy/gold photo placeholder insert 1.6 mm',render='navy_photo',laser=True)

def make(slug, parts, components=(), summary='', camera='front_3q', stand='table', text='', notes=''):
    m = META[slug]
    return Product(slug, m['name'], m['price'], m['category'], summary, parts, list(components),
        camera=camera, stand=stand, priority=m['priority'], sample_text=text,
        hardware=['Hardware dimensions estimated from product photos; verify against physical stock.'],
        assembly=['Dry-fit all parts and verify kerf, stock and joints before finishing and assembly.'],
        process_notes=notes or 'Photo-based estimated dimensions. Verify physical construction before cutting.')

def label(text, x, y, cap, width, font='serif'):
    if font=='script': font='brush'
    if font=='sans': font='photo_sans'
    return G.text(text, font, cap, x, y, 'center', max_w=width).simplify(.025,preserve_topology=True)

def panel(name, mat, w, h, x=0, z=0, y=0, engrave=None, thickness=None, shape=None, cut=True):
    return Part(name, mat, G.rect(w,h) if shape is None else shape, engrave=engrave,
        thickness=thickness, poses=[upright(x-w/2,y,z)], cut=cut)

def neutral(name,w,h,x,z,y):
    return Component(name,'box',(w,0.5,h),'paper',[Pose((x-w/2,y,z))],
                     note='Plain neutral printed-photo placeholder; never a photograph texture.')

def ring(name,r,wire,loc,rot=(90,0,0),mat='brushed_alu'):
    return Component(name,'torus',(r,wire),mat,[Pose(loc,rot)])

def connect(shape, width=1.4):
    """Connect cut lettering islands along shortest local bridges, not a long baseline bar."""
    shape = shape.buffer(0)
    while shape.geom_type == 'MultiPolygon':
        pieces = list(shape.geoms)
        a,b = min(((a,b) for i,a in enumerate(pieces) for b in pieces[i+1:]), key=lambda ab:ab[0].distance(ab[1]))
        p,q = nearest_points(a,b)
        shape = unary_union([shape,LineString([p,q]).buffer(width/2,quad_segs=4)])
    return shape

def shadow_frame(w,h,mat='walnut_6',border=16,layers=4):
    """Photo frame rebuilt as repeatable sheet rings, with a plain rear panel."""
    t=MATERIALS[mat]['t']
    shape=G.rect(w,h).difference(G.rect(w-2*border,h-2*border,border,border))
    back=panel('frame_back',mat,w,h)
    sides=Part('frame_depth_rings',mat,shape,
               poses=[upright(-w/2,-(i+1)*t,0) for i in range(layers)],
               note='Hidden frame construction inferred as laminated rings; verify original joinery.')
    return [back,sides],(layers+1)*t

def snowflake(cx,cy,r):
    strokes=[]
    for k in range(6):
        a=math.radians(k*60)
        direction=(math.cos(a),math.sin(a))
        end=(cx+r*direction[0],cy+r*direction[1])
        strokes.append(LineString([(cx,cy),end]).buffer(r*.065,quad_segs=3))
        for f in (.48,.76):
            base=(cx+r*f*direction[0],cy+r*f*direction[1])
            for sign in (-1,1):
                b=a+sign*math.radians(55)
                target=(base[0]+r*.24*math.cos(b),base[1]+r*.24*math.sin(b))
                strokes.append(LineString([base,target]).buffer(r*.035,quad_segs=3))
    return unary_union(strokes)

def leaf_wreath(cx,cy,w,h,leaves=20,stroke=.45):
    marks=[G.ellipse(cx,cy,w/2,h/2).boundary.buffer(stroke/2)]
    for k in range(leaves):
        a=2*math.pi*k/leaves
        x=cx+(w/2)*math.cos(a)
        y=cy+(h/2)*math.sin(a)
        angle=math.degrees(a)+40
        leaf=G.ellipse(x,y,w*.017,h*.040,angle=angle)
        marks.append(leaf.boundary.buffer(stroke/2))
    return unary_union(marks)

def floral_sprigs(cx,cy,w,h):
    marks=[]
    for sign in (-1,1):
        points=[(cx+sign*w*f/2,cy+h*f*f) for f in (0,.25,.5,.75,1)]
        marks.append(LineString(points).buffer(.6))
        for f in (.35,.55,.75,.92):
            x=cx+sign*w*f/2
            y=cy+h*f*f
            for side in (-1,1):
                leaf=G.ellipse(x+sign*side*4,y+side*7,4,11,angle=-sign*side*35)
                marks.append(leaf.boundary.buffer(.45))
        marks.append(G.ellipse(cx+sign*w/2,cy+h+7,5,9).boundary.buffer(.5))
    return unary_union(marks)

def oak_leaves(cx,cy,w,h):
    outline=Polygon([(0,0),(-4,8),(-13,8),(-8,15),(-17,18),(-9,23),(-15,29),
                     (-6,29),(-8,37),(0,43),(8,37),(6,29),(15,29),(9,23),
                     (17,18),(8,15),(13,8),(4,8)])
    marks=[]
    for angle in (-37,35):
        leaf=affinity.rotate(outline,angle,origin=(0,0))
        marks.extend([leaf.boundary.buffer(.6),affinity.rotate(G.line_rect(0,-5,0,37,.8),angle,origin=(0,0))])
    return fit(unary_union(marks),w,h,cx-w/2,cy-h/2)

def fit(shape,w,h,x=0,y=0):
    a,b,c,d=shape.bounds
    return affinity.translate(affinity.scale(affinity.translate(shape,-a,-b),w/(c-a),h/(d-b),origin=(0,0)),x,y)
