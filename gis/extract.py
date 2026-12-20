"""Cut the Cambridge GIS basemap (2018 flyover, CC-BY City of Cambridge) down to the blocks around the Science Center
and reproject it into the model's building-local frame (+X building east, +Y building north, metres).
Run once with plain python3:  python3 gis/extract.py   ->  gis/site.json"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import region
LAT0, LON0 = 42.3764, -71.1163
ROT = math.radians(15.5)                       # building north is 15.5 deg west of true north
OFF = (12.87, -15.30)                          # fitted: GIS footprint 266-18 bbox -> model extents
R = 520.0                                      # keep everything within this radius of the origin
C, S = math.cos(ROT), math.sin(ROT)
KX = math.cos(math.radians(LAT0)) * 111320.0; KY = 110540.0
FT = 0.3048

def loc(p):
    e = (p[0] - LON0) * KX; n = (p[1] - LAT0) * KY
    return (round(e * C + n * S + OFF[0], 2), round(-e * S + n * C + OFF[1], 2))

def rings(g):
    if g is None: return []
    if g["type"] == "Polygon": return [g["coordinates"]]
    if g["type"] == "MultiPolygon": return g["coordinates"]
    return []

def lines(g):
    if g is None: return []
    if g["type"] == "LineString": return [g["coordinates"]]
    if g["type"] == "MultiLineString": return g["coordinates"]
    return []

def near(P):
    return any(region.inside(x, y, -30) for x, y in P)

def area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))

def poly_layer(name, keep_props=()):
    out = []
    for f in json.load(open(os.path.join(HERE, name + ".geojson")))["features"]:
        for poly in rings(f["geometry"]):
            P = [loc(p) for p in poly[0]]
            if P and P[0] == P[-1]: P = P[:-1]
            if len(P) < 3 or not near(P): continue
            if area(P) < 0: P = P[::-1]                       # outer ring CCW
            holes = []
            for h in poly[1:]:
                H = [loc(p) for p in h]
                if H and H[0] == H[-1]: H = H[:-1]
                if len(H) >= 3: holes.append(H if area(H) < 0 else H[::-1])
            rec = {"p": P}
            if holes: rec["h"] = holes
            for k in keep_props:
                v = (f.get("properties") or {}).get(k)
                if v is not None: rec[k] = v
            out.append(rec)
    return out

def line_layer(name, keep_props=()):
    out = []
    for f in json.load(open(os.path.join(HERE, name + ".geojson")))["features"]:
        for ln in lines(f["geometry"]):
            P = [loc(p) for p in ln]
            if len(P) < 2 or not near(P): continue
            rec = {"p": P}
            for k in keep_props:
                v = (f.get("properties") or {}).get(k)
                if v is not None: rec[k] = v
            out.append(rec)
    return out

site = {}
b = poly_layer("Buildings", ("BldgID", "ELEV_GL", "TOP_GL", "TYPE"))
for r in b:                                          # feet -> metres
    for k in ("ELEV_GL", "TOP_GL"):
        if k in r: r[k] = round(r[k] * FT, 2)
site["buildings"] = [r for r in b if r.get("BldgID") != "266-18"]   # the Science Center itself is modelled in detail
for name, key, props in (("Water", "water", ("TYPE", "NAME")), ("Bridges", "bridges", ("TYPE",)), ("Sidewalks", "sidewalks", ("TYPE",)), ("Roads", "roads", ("TYPE",)), ("Plazas", "plazas", ()),
                         ("Public_Footpaths", "footpaths", ("TYPE",)), ("Parking_Lots", "parking", ()),
                         ("Vegetation", "vegetation", ()), ("Other_Impervious_Surfaces", "impervious", ("TYPE",)),
                         ("Stairs", "stairs", ())):
    site[key] = poly_layer(name, props)
for name, key, props in (("Curbs", "curbs", ("TYPE",)), ("Walls", "walls", ("TYPE", "Width")), ("Fences", "fences", ("TYPE",))):
    site[key] = line_layer(name, props)
trees = []
for f in json.load(open(os.path.join(HERE, "Trees.geojson")))["features"]:
    g = f["geometry"]; pr = f["properties"]
    if not g or g["type"] != "Point" or pr.get("RemovalDate") or pr.get("SiteType") in ("Retired", "Planting Site", "Stump"): continue
    x, y = loc(g["coordinates"])
    if region.inside(x, y):
        trees.append({"x": x, "y": y, "d": pr.get("diameter") or 8, "g": pr.get("Genus") or "", "n": pr.get("CommonName") or ""})
site["trees"] = trees
json.dump(site, open(os.path.join(HERE, "site.json"), "w"), separators=(",", ":"))
print({k: len(v) for k, v in site.items()}, os.path.getsize(os.path.join(HERE, "site.json")) // 1024, "KB")
