"""Classify the GIS gaps into road vs lawn and emit lawn rectangles (run-length merged) -> gis/landcover.json.
Needs numpy, scipy, pillow (run once, outside Blender):  python gis/landcover.py"""
import json, os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); import sys; sys.path.insert(0, HERE); import region
s = json.load(open(os.path.join(HERE, "site.json")))
RES = 0.5; X0, X1, Y0, Y1 = region.BBOX; NX = int((X1 - X0) / RES); NY = int((Y1 - Y0) / RES)
def px(p): return ((p[0] - X0) / RES, (Y1 - p[1]) / RES)
cls = Image.new("L", (NX, NY), 0); d = ImageDraw.Draw(cls)
rd = Image.new("L", (NX, NY), 0); dr = ImageDraw.Draw(rd)          # surveyed paved road surface (one city-wide polygon with block holes)
for r in s["roads"]:
    if r.get("TYPE") != "RD-PAVED": continue
    dr.polygon([px(p) for p in r["p"]], fill=1)
    for h in r.get("h", []): dr.polygon([px(p) for p in h], fill=0)
ROAD = np.array(rd) > 0
for key in ("parking", "impervious", "footpaths", "plazas", "sidewalks", "stairs", "roads", "bridges", "water", "buildings"):
    for r in s[key]:
        if r.get("TYPE") in ("RD-PAVED", "TUNNEL"): continue
        d.polygon([px(p) for p in r["p"]], fill=1)
        for h in r.get("h", []): d.polygon([px(p) for p in h], fill=0)
d.polygon([px(p) for p in [(-88.9, -47.2), (41.2, -47.2), (41.2, 25.6), (-88.9, 25.6)]], fill=1)
bar = Image.new("L", (NX, NY), 0); db = ImageDraw.Draw(bar); cb = Image.new("L", (NX, NY), 0); dc = ImageDraw.Draw(cb)
for key in ("curbs", "walls", "fences"):
    for r in s[key]:
        db.line([px(p) for p in r["p"]], fill=1, width=3)
        if key == "curbs": dc.line([px(p) for p in r["p"]], fill=1, width=1)
A = np.array(cls) > 0; Bm = np.array(bar) > 0; curb = np.array(cb) > 0
yy, xx = np.mgrid[0:NY, 0:NX]; gx = X0 + (xx + 0.5) * RES; gy = Y1 - (yy + 0.5) * RES
dx, dy = region.C2[0] - region.C1[0], region.C2[1] - region.C1[1]
t = np.clip(((gx - region.C1[0]) * dx + (gy - region.C1[1]) * dy) / (dx * dx + dy * dy), 0, 1)
marg = region.R1 + t * (region.R2 - region.R1) - np.hypot(gx - region.C1[0] - t * dx, gy - region.C1[1] - t * dy)
inside = marg > 2
free = (~A & ~Bm) | (marg < -40)                     # everything well outside the survey is one open region joining all streets
lab, n = ndimage.label(free)
big = lab[0, 0]          # road network = the gap region connected to the outside of the survey area
dist = ndimage.distance_transform_edt(~curb) * RES
road = (ROAD & ~A) | ((lab == big) & (dist < 11.0))
lawn = ~A & ~road & inside
lawn = ndimage.binary_opening(lawn, iterations=1)
lawn = ndimage.binary_dilation(lawn, iterations=1)          # slide 0.5 m under the neighbouring hard surfaces
rects = []; open_runs = {}
for y in range(NY):
    row = lawn[y]; runs = []
    x = 0
    edges = np.flatnonzero(np.diff(np.concatenate(([0], row.view(np.int8), [0]))))
    for a, b in zip(edges[::2], edges[1::2]): runs.append((int(a), int(b)))
    new = {}
    for r in runs:
        if r in open_runs: new[r] = open_runs[r]
        else: new[r] = y
    for r, y0 in open_runs.items():
        if r not in new: rects.append((r[0], r[1], y0, y))
    open_runs = new
for r, y0 in open_runs.items(): rects.append((r[0], r[1], y0, NY))
out = [[round(X0 + a * RES, 2), round(X0 + b * RES, 2), round(Y1 - y1 * RES, 2), round(Y1 - y0 * RES, 2)] for a, b, y0, y1 in rects]
json.dump({"lawn": out}, open(os.path.join(HERE, "landcover.json"), "w"), separators=(",", ":"))
img = np.zeros((NY, NX, 3), np.uint8); img[A] = (90, 90, 90); img[road] = (30, 30, 30); img[lawn] = (60, 140, 40); img[Bm] = (255, 255, 255)
Image.fromarray(img).resize((NX // 3, NY // 3), Image.NEAREST).save(os.path.join(HERE, "landcover_preview.png"))
print("lawn rects", len(out), "lawn m2", int(lawn.sum() * RES * RES), "road m2", int(road.sum() * RES * RES))
