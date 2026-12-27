"""Data model shared by the production exporter and the Blender builder."""
from dataclasses import dataclass, field
from typing import Optional

import shapely
import shapely.prepared
from shapely.geometry import Polygon
from shapely.ops import unary_union


def trimesh2d(geom):
    """Constrained-Delaunay triangulation of a (multi)polygon with holes.
    Returns {"v": [[x, y]...], "t": [[a, b, c]...], "r": [[ring vertex ids]...]}
    so Blender can extrude it into a watertight prism without its own fill."""
    verts, index, tris, rings = [], {}, [], []

    def vid(c):
        k = (round(c[0], 4), round(c[1], 4))
        if k not in index:
            index[k] = len(verts)
            verts.append([k[0], k[1]])
        return index[k]

    geoms = [geom] if isinstance(geom, Polygon) else list(getattr(geom, "geoms", []))
    for poly in geoms:
        if not isinstance(poly, Polygon) or poly.is_empty:
            continue
        poly = shapely.set_precision(poly, 1e-4)
        if poly.is_empty or not isinstance(poly, Polygon):
            continue
        poly = shapely.geometry.polygon.orient(poly, 1.0)   # exterior CCW, holes CW
        index.clear()            # never weld vertices between separate polygons
        for ring in [poly.exterior] + list(poly.interiors):
            ids = [vid(c) for c in list(ring.coords)[:-1]]
            rings.append(ids)
        guard = shapely.prepared.prep(poly.buffer(1e-3))
        for tri in shapely.constrained_delaunay_triangles(poly).geoms:
            if not guard.contains(tri.centroid):   # drop slivers bridging outside the shape
                continue
            cs = list(tri.exterior.coords)[:3]
            a, b, c = (vid(x) for x in cs)
            if len({a, b, c}) < 3:
                continue
            # keep CCW winding
            (x1, y1), (x2, y2), (x3, y3) = cs
            if (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) < 0:
                b, c = c, b
            tris.append([a, b, c])
    return {"v": verts, "t": tris, "r": rings}

# Material library. `t` is the thickness the geometry is designed around (mm).
# Laser stock is sold in nominal inch sizes; real sheets run slightly thin,
# which is why slots get SLOT_CLEARANCE added. `render` keys map to Blender
# materials in blender_build.py.
MATERIALS = {
    "walnut_3":        dict(t=3.2,  label='Walnut hardwood ply 1/8" (3.2 mm)', render="walnut", laser=True),
    "walnut_6":        dict(t=6.4,  label='Walnut hardwood ply 1/4" (6.4 mm)', render="walnut", laser=True),
    "maple_3":         dict(t=3.2,  label='Maple hardwood ply 1/8" (3.2 mm)', render="maple", laser=True),
    "maple_6":         dict(t=6.4,  label='Maple hardwood ply 1/4" (6.4 mm)', render="maple", laser=True),
    "birch_3":         dict(t=3.0,  label='Baltic birch ply 3 mm (1/8")', render="birch", laser=True),
    "birch_6":         dict(t=6.0,  label='Baltic birch ply 6 mm (1/4")', render="birch", laser=True),
    "birch_12":        dict(t=12.0, label='Baltic birch ply 12 mm (1/2")', render="birch", laser=True),
    "birch_6_sage":    dict(t=6.0,  label='Baltic birch ply 6 mm, painted sage after cutting', render="sage", laser=True),
    "acrylic_clear_3": dict(t=3.0,  label='Cast acrylic, clear 3 mm (1/8")', render="acrylic_clear", laser=True),
    "acrylic_clear_6": dict(t=6.0,  label='Cast acrylic, clear 6 mm (1/4")', render="acrylic_frost", laser=True),
    "acrylic_gold_3":  dict(t=3.0,  label='Mirror acrylic, gold 3 mm', render="gold_mirror", laser=True),
    "acrylic_white_3": dict(t=3.0,  label='Cast acrylic, white 3 mm', render="cream", laser=True),
    "rowmark_navy_gold": dict(t=1.6, label='Two-tone engraving plastic, navy/gold 1/16" (Rowmark LaserMax type)', render="navy", laser=True),
    "alu_black_1_6":   dict(t=1.6,  label='Aluminium 5052 0.063" (1.6 mm), black powder coat', render="black_metal", laser=True),
    "alu_brushed_1_6": dict(t=1.6,  label='Aluminium 5052 0.063" (1.6 mm), brushed / clear coat', render="brushed_alu", laser=True),
    "alu_brushed_0_8": dict(t=0.8,  label='Aluminium 0.032" (0.8 mm), brushed', render="brushed_alu", laser=True),
    "anod_gold_0_5":   dict(t=0.5,  label='Laser-markable anodized aluminium, brushed gold 0.020"', render="brushed_gold", laser=True),
    "anod_tag_blank":  dict(t=1.0,  label='Anodized aluminium pet-tag blank (bought pre-cut)', render="brushed_gold", laser=False),
    "brass_plate":     dict(t=0.8,  label='Engraving brass plate 0.032" (bought blank)', render="brass", laser=False),
    "walnut_board_19": dict(t=19.0, label='Walnut end/edge-grain cutting board 3/4" (bought blank)', render="walnut", laser=False),
    "maple_block_44":  dict(t=44.5, label='Hard maple block 1-3/4" (bought blank)', render="maple", laser=False),
    "walnut_block_38": dict(t=38.0, label='Solid walnut block 1-1/2" (bought blank)', render="walnut", laser=False),
    "leather_cover":   dict(t=4.0,  label='Leather album cover (bought blank, laser-engraved)', render="leather", laser=False),
    "pine_board_19":   dict(t=19.0, label='Pine/poplar board 1x8 (bought, engraved)', render="pine", laser=False),
    "hardboard_3":     dict(t=3.0,  label='Hardboard / MDF 3 mm backing', render="hardboard", laser=True),
}
SLOT_CLEARANCE = 0.15  # added to slot widths so tabs slide in after kerf


@dataclass
class Pose:
    loc: tuple = (0.0, 0.0, 0.0)   # mm
    rot: tuple = (0.0, 0.0, 0.0)   # degrees, Blender XYZ euler

    def as_dict(self):
        return {"loc": list(self.loc), "rot": list(self.rot)}


@dataclass
class Part:
    name: str
    material: str
    shape: object                      # shapely geometry, closed outline (+ holes)
    engrave: object = None             # shapely geometry engraved (filled) areas
    engrave_face: str = "top"          # top | bottom (bottom = mirrored in file)
    photo: object = None               # area that gets a UV print / photo (guide only)
    poses: list = field(default_factory=lambda: [Pose()])
    thickness: Optional[float] = None  # override material thickness
    cut: bool = True                   # False -> bought blank, only engraved (outline = reference)
    open_cuts: list = field(default_factory=list)  # open cut lines (jigsaw), LineStrings
    count: Optional[int] = None        # production quantity when it differs from the 3D poses
    note: str = ""
    engrave_left: object = None         # bought-block left face: depth x height coordinates
    engrave_right: object = None
    engrave_upper: object = None        # bought-block upper face: width x depth coordinates
    engrave_render: Optional[str] = None  # e.g. light paint-fill, without altering cut geometry

    @property
    def t(self):
        return self.thickness if self.thickness is not None else MATERIALS[self.material]["t"]

    @property
    def qty(self):
        return self.count if self.count is not None else len(self.poses)


@dataclass
class Component:
    """Non-laser, 3D-only item: hardware, glass, photo prints, velvet..."""
    name: str
    kind: str          # box | cyl | photo | bottle | glass_stem | easel
    dims: tuple        # box: (x,y,z); cyl: (r, h); photo: (w, h)
    material: str      # render material key
    poses: list = field(default_factory=lambda: [Pose()])
    note: str = ""


@dataclass
class Product:
    slug: str
    name: str
    price: float
    category: str
    summary: str
    parts: list
    components: list = field(default_factory=list)
    hardware: list = field(default_factory=list)   # bill of materials lines (text)
    assembly: list = field(default_factory=list)   # assembly steps (text)
    sample_text: str = ""
    personalization: str = ""
    camera: str = "front_3q"       # front_3q | top_3q | wall
    stand: str = "table"           # table | wall
    lean: float = 0.0              # degrees the whole assembly leans back (easel display)
    priority: int = 3              # 1 = build first (awards / top plaques)
    process_notes: str = ""

    def to_json(self):
        def g(geom, cutter=False):
            if geom is None or geom.is_empty:
                return None
            if cutter:
                # boolean cutters only: shave 5 microns so glyphs whose holes touch
                # their outline at a single point become clean, separable solids
                geom = geom.buffer(-0.005, join_style="mitre")
                if geom.is_empty:
                    return None
            return trimesh2d(geom)
        return {
            "slug": self.slug, "name": self.name, "price": self.price,
            "category": self.category, "camera": self.camera, "stand": self.stand,
            "lean": self.lean,
            "parts": [{
                "name": p.name, "material": p.material,
                "render": MATERIALS[p.material]["render"], "t": p.t,
                "shape": g(p.shape), "engrave": g(p.engrave, True),
                "engrave_face": p.engrave_face, "photo": g(p.photo, True),
                "engrave_left": g(p.engrave_left, True), "engrave_render": p.engrave_render,
                "engrave_right": g(p.engrave_right, True), "engrave_upper": g(p.engrave_upper, True),
                "grooves": g(unary_union([ln.buffer(0.25) for ln in p.open_cuts]), True) if p.open_cuts else None,
                "poses": [q.as_dict() for q in p.poses],
            } for p in self.parts],
            "components": [{
                "name": c.name, "kind": c.kind, "dims": list(c.dims),
                "material": c.material, "poses": [q.as_dict() for q in c.poses],
            } for c in self.components],
        }
