"""Extract only the dark vector engraving artwork on the photographed LUNA board."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
import shapely
from shapely import affinity
from shapely.geometry import mapping
from rebuild_helpers import fit
root=Path(__file__).resolve().parents[2]
image=Image.open(root.parent/'keepsake-site/photos/gallery/pet-silhouette-wall-art/in-use.jpg').convert('RGB')
crop=image.crop((425,310,1000,814)).resize((575,504))
rgb=np.array(crop)
mask=(rgb[:,:,0]<98)&(rgb[:,:,1]<67)&(rgb[:,:,2]<43)
maskim=Image.fromarray((mask*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
ys,xs=np.where(np.array(maskim)>0)
shape=shapely.coverage_union_all(shapely.box(xs,ys,xs+1,ys+1)).buffer(.6).buffer(-.6)
polys=[p for p in getattr(shape,'geoms',[shape]) if p.area>150]
shape=shapely.union_all(polys).simplify(.7,preserve_topology=True)
shape=fit(affinity.scale(shape,1,-1,origin=(0,0)),274,235,15,49)
out=root/'05_3D_Models/_rebuild_sources/luna_engraving_trace.geojson'
out.write_text(json.dumps(mapping(shape)),encoding='utf-8')
maskim.save(out.with_suffix('.png'))
print(shape.geom_type,shape.area)
