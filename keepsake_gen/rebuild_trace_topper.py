"""Trace the warm wood face in the source photo into cut geometry, without using any photo texture."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import shapely
from shapely.geometry import box, mapping
from shapely import affinity
from rebuild_helpers import connect

root=Path(__file__).resolve().parents[2]
photo=root.parent/'keepsake-site/photos/gallery/acrylic-cake-topper/back.jpg'
im=Image.open(photo).convert('RGB')
im=im.resize((640,800))
rgb=np.array(im).astype(float)
r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
mask=(r>90)&(r>g*1.10)&(r<g*1.7)&(g>b*1.16)&(g<b*2.7)
roi=Image.new('1',im.size)
points=[(145,329),(286,330),(383,488),(514,483),(665,237),(732,239),(667,490),
        (854,487),(922,618),(939,706),(1206,579),(1181,920),(1195,979),(1120,1007),
        (1084,1150),(992,1242),(853,1242),(811,1181),(824,1090),(886,1010),(862,997),
        (825,1030),(768,943),(737,1019),(664,1051),(550,1046),(527,965),(565,859),
        (660,810),(614,800),(514,734),(488,803),(466,875),(400,894),(348,851),
        (285,863),(266,803),(199,822),(199,599),(231,591),(225,580),(148,575)]
ImageDraw.Draw(roi).polygon([(x/2,y/2) for x,y in points],fill=1)
mask &= np.array(roi).astype(bool)
maskim=Image.fromarray((mask*255).astype('uint8')).filter(ImageFilter.MedianFilter(3))
mask=np.array(maskim)>0
ys,xs=np.where(mask)
rects=shapely.box(xs,ys,xs+1,ys+1)
shape=shapely.coverage_union_all(rects).buffer(.7).buffer(-.7).simplify(.5,preserve_topology=True)
polys=[p for p in getattr(shape,'geoms',[shape]) if p.area>20]
shape=shapely.union_all(polys)
shape=affinity.scale(shape,1,-1,origin=(0,0))
x0,y0,x1,y1=shape.bounds
shape=affinity.translate(shape,-x0,-y0)
shape=affinity.scale(shape,151/(x1-x0),107/(y1-y0),origin=(0,0))
shape=connect(shape,1.1)
out=root/'05_3D_Models/_rebuild_sources/acrylic_topper_trace.geojson'
out.write_text(json.dumps(mapping(shape)),encoding='utf-8')
maskim.save(out.with_suffix('.png'))
print(shape.geom_type,shape.bounds,shape.area,'wood-face trace only; perspective approximation')
