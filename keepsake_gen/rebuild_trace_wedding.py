"""Vector cut outline from the photographed wood topper, never a photo texture."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import shapely
from shapely.geometry import mapping,Polygon
from shapely import affinity
from rebuild_helpers import connect
from rebuild_control import snapshot
root=Path(__file__).resolve().parents[2]
im=Image.open(root.parent/'keepsake-site/photos/gallery/wedding-cake-topper/back.jpg').convert('RGB').resize((640,800))
a=np.asarray(im).astype(float)
r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
mask=(r<155)&(g<100)&(b<70)&(r>g*1.12)&(g>b*1.05)
roi=Image.new('1',im.size)
points=[(540,280),(967,280),(967,366),(921,408),(910,467),(1048,450),(1055,770),
        (953,798),(870,758),(711,770),(700,902),(648,902),(645,770),(582,764),
        (578,802),(490,807),(486,743),(415,740),(367,663),(367,578),(410,516),
        (526,522),(583,466),(534,423)]
ImageDraw.Draw(roi).polygon([(x/2,y/2) for x,y in points],fill=1)
mask &= np.asarray(roi).astype(bool)
maskim=Image.fromarray((mask*255).astype('uint8'))
# The M sits against similarly brown background. Trace its visible face manually
# rather than allowing the color threshold to bridge its narrow counters.
draw=ImageDraw.Draw(maskim)
region=[(370,510),(538,510),(538,700),(593,756),(593,806),(490,806),(420,740),(370,670)]
draw.polygon([(x/2,y/2) for x,y in region],fill=0)
m=[(405,656),(394,655),(384,646),(381,630),(382,612),(392,595),(410,577),(421,566),
   (429,549),(434,534),(441,526),(451,527),(457,532),(454,546),(447,570),
   (467,543),(477,539),(485,540),(488,549),(486,565),(479,604),(498,550),
   (505,535),(512,531),(521,531),(527,536),(528,552),(527,586),(527,627),
   (529,668),(532,701),(538,733),(545,752),(553,766),(561,774),(567,773),
   (571,765),(575,761),(580,763),(581,771),(575,780),(565,785),(553,784),
   (542,777),(533,763),(524,744),(519,721),(512,685),(509,640),(508,593),
   (497,633),(490,654),(482,666),(474,669),(465,665),(462,656),(463,632),
   (469,594),(462,611),(455,640),(448,674),(443,706),(443,720),(438,726),
   (429,725),(426,718),(424,685),(423,640),(423,579),(413,587),(400,602),
   (393,616),(391,630),(393,642),(399,646),(405,646)]
draw.polygon([(x/2,y/2) for x,y in m],fill=255)
maskim=maskim.filter(ImageFilter.MedianFilter(3))
y,x=np.where(np.asarray(maskim)>0)
shape=shapely.coverage_union_all(shapely.box(x,y,x+1,y+1)).buffer(.5).buffer(-.5)
shape=shapely.union_all([Polygon(p.exterior,[ring for ring in p.interiors if Polygon(ring).area>12])
    for p in getattr(shape,'geoms',[shape]) if p.area>50]).simplify(.4,preserve_topology=True)
shape=affinity.scale(shape,1,-1,origin=(0,0))
x0,y0,x1,y1=shape.bounds
shape=affinity.scale(affinity.translate(shape,-x0,-y0),166/(x1-x0),166/(x1-x0),origin=(0,0))
shape=connect(shape,1.1)
out=root/'05_3D_Models/_rebuild_sources/session_20261026/wedding_topper_trace.geojson'
snapshot(out)
snapshot(out.with_suffix('.png'))
out.write_text(json.dumps(mapping(shape)),encoding='utf-8')
maskim.save(out.with_suffix('.png'))
print(shape.bounds,shape.geom_type,shape.area)
