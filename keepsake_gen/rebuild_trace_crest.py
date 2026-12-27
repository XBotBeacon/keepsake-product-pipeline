"""Photo-trace the source crest as engraving geometry; no raster material is exported."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import shapely
from shapely import affinity
from shapely.geometry import mapping
from rebuild_helpers import fit
root=Path(__file__).resolve().parents[2]
im=Image.open(root.parent/'keepsake-site/photos/gallery/playing-card-holder/detail.jpg').convert('RGB').resize((640,800))
rgb=np.array(im)
mask=(rgb[:,:,0]<90)&(rgb[:,:,1]<64)&(rgb[:,:,2]<48)
roi=Image.new('1',im.size)
points=[(193,651),(272,565),(400,527),(416,499),(550,472),(550,434),(656,431),
        (675,477),(801,451),(851,487),(946,483),(990,526),(1098,551),(1130,628),
        (1150,715),(874,778),(684,811),(403,863),(283,869),(242,831),(237,772),(196,757)]
ImageDraw.Draw(roi).polygon([(x/2,y/2) for x,y in points],fill=1)
mask &= np.array(roi).astype(bool)
maskim=Image.fromarray((mask*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
ys,xs=np.where(np.array(maskim)>0)
shape=shapely.coverage_union_all(shapely.box(xs,ys,xs+1,ys+1)).buffer(.45).buffer(-.45)
shape=shapely.union_all([p for p in getattr(shape,'geoms',[shape]) if p.area>2]).simplify(.4,preserve_topology=True)
shape=affinity.affine_transform(shape,[1,0,.19,1,0,0])
shape=affinity.scale(shape,1,-1,origin=(0,0))
shape=fit(shape,129.2,62,11,45)
out=root/'05_3D_Models/_rebuild_sources/card_box_crest_trace.geojson'
out.write_text(json.dumps(mapping(shape)),encoding='utf-8')
maskim.save(out.with_suffix('.png'))
print(shape.geom_type,shape.area)
