"""Road centrelines for the street-detail pass (sc_street.py): medial axis of the surveyed paved-road polygon.
Rasterise RD-PAVED (minus traffic islands) at 0.5 m, thin it to a 1-px skeleton (Zhang-Suen), trace the skeleton
into a graph (junctions / ends / edges), prune driveway spurs, smooth, and store each edge as a polyline with the
local half-width of the carriageway -> gis/streets.json.
Needs numpy, scipy, pillow (run once, outside Blender):  python gis/streets.py"""
import json, os, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); import sys; sys.path.insert(0, HERE); import region
s = json.load(open(os.path.join(HERE, "site.json")))
RES = 0.5; X0, X1, Y0, Y1 = region.BBOX
X0 -= 40; X1 += 40; Y0 -= 40; Y1 += 40
NX = int((X1 - X0) / RES); NY = int((Y1 - Y0) / RES)
def px(p): return ((p[0] - X0) / RES, (Y1 - p[1]) / RES)
def world(r, c): return (X0 + (c + 0.5) * RES, Y1 - (r + 0.5) * RES)

rd = Image.new("L", (NX, NY), 0); dr = ImageDraw.Draw(rd)
for r in s["roads"]:
    if r.get("TYPE") == "RD-PAVED":
        dr.polygon([px(p) for p in r["p"]], fill=1)
        for h in r.get("h", []): dr.polygon([px(p) for p in h], fill=0)
for r in s["roads"]:
    if r.get("TYPE") == "RD-TRAF-ISLAND": dr.polygon([px(p) for p in r["p"]], fill=0)
for key in ("parking", "plazas", "sidewalks", "impervious", "footpaths", "stairs", "buildings", "bridges"):
    for r in s[key]:                                  # anything drawn above the base asphalt plane is not carriageway
        if r.get("TYPE") == "RD-BRIDGE": continue
        dr.polygon([px(p) for p in r["p"]], fill=0)
dr.polygon([px(p) for p in [(-90.5, -48.5), (43.0, -48.5), (43.0, 29.0), (-90.5, 29.0)]], fill=0)   # the Science Center itself
ROAD = np.array(rd) > 0
yy, xx = np.mgrid[0:NY, 0:NX]; gx = X0 + (xx + 0.5) * RES; gy = Y1 - (yy + 0.5) * RES
dx, dy = region.C2[0] - region.C1[0], region.C2[1] - region.C1[1]
t = np.clip(((gx - region.C1[0]) * dx + (gy - region.C1[1]) * dy) / (dx * dx + dy * dy), 0, 1)
marg = region.R1 + t * (region.R2 - region.R1) - np.hypot(gx - region.C1[0] - t * dx, gy - region.C1[1] - t * dy)
ROAD &= marg > -30
np.savez_compressed(os.path.join(HERE, "roadmask.npz"), m=np.packbits(ROAD), shape=np.array(ROAD.shape), geo=np.array([X0, Y1, RES]))
# smooth the outline a little so driveway notches and kerb jogs do not sprout skeleton branches
road = ndimage.binary_closing(ROAD, iterations=2)
road = ndimage.binary_opening(road, iterations=3)
lab, n = ndimage.label(road); sz = ndimage.sum(road, lab, range(1, n + 1))
road = np.isin(lab, 1 + np.flatnonzero(sz > 400))
DIST = ndimage.distance_transform_edt(road) * RES

def thin(img):
    """Zhang-Suen thinning, vectorised."""
    img = img.copy().astype(np.uint8)
    while True:
        changed = 0
        for step in (0, 1):
            P = np.pad(img, 1)
            p2, p3, p4, p5 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:]
            p6, p7, p8, p9 = P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(v.astype(np.int32) for v in nb)
            A = sum(((nb[i] == 0) & (nb[(i + 1) % 8] == 1)).astype(np.int32) for i in range(8))
            if step == 0: c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else: c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            m = (img == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            img[m] = 0; changed += int(m.sum())
        if not changed: return img > 0

SK = thin(road)
print("skeleton px", int(SK.sum()))
# --- graph
K = np.ones((3, 3), int); K[1, 1] = 0
deg = ndimage.convolve(SK.astype(int), K, mode="constant") * SK
nodes_px = SK & ((deg == 1) | (deg >= 3))
# merge adjacent junction pixels into one node
nl, nn = ndimage.label(nodes_px, structure=np.ones((3, 3)))
node_of = {}
cent = ndimage.center_of_mass(nodes_px, nl, range(1, nn + 1))
for (r, c) in zip(*np.nonzero(nl)): node_of[(r, c)] = nl[r, c] - 1
OFF = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
visited = set(); edges = []
def nbrs(r, c):
    for a, b in OFF:
        rr, cc = r + a, c + b
        if 0 <= rr < NY and 0 <= cc < NX and SK[rr, cc]: yield rr, cc
for (r, c), nid in node_of.items():
    for (r1, c1) in nbrs(r, c):
        if (r1, c1) in node_of:
            continue
        key = ((r, c), (r1, c1))
        if key in visited: continue
        path = [(r, c), (r1, c1)]; prev = (r, c); cur = (r1, c1); end = None
        while True:
            visited.add((prev, cur))
            if cur in node_of: end = node_of[cur]; break
            nx_ = [q for q in nbrs(*cur) if q != prev and q not in path[-3:]]
            if not nx_: end = None; break
            # prefer a node pixel if adjacent
            nq = [q for q in nx_ if q in node_of]
            q = nq[0] if nq else nx_[0]
            prev, cur = cur, q; path.append(cur)
            if len(path) > 20000: break
        visited.add((path[-1], path[-2])) if len(path) > 1 else None
        visited.add(tuple(reversed(path[:2])))
        edges.append([nid, end, path])
# deduplicate (each edge is found from both ends)
seen = set(); E = []
for a, b, p in edges:
    k = (min(p[0], p[-1]), max(p[0], p[-1]), len(p))
    if k in seen: continue
    seen.add(k); E.append([a, b, p])
print("nodes", nn, "edges", len(E))
NODE = [world(r, c) for r, c in cent]
def node_deg(E):
    d = {}
    for a, b, p in E:
        for x in (a, b):
            if x is not None: d[x] = d.get(x, 0) + 1
    return d
# --- prune spurs: dead-end edges shorter than the road they hang off (driveways, kerb notches)
for it in range(6):
    d = node_deg(E); keep = []; removed = 0
    for a, b, p in E:
        L = len(p) * RES
        ends_dead = [x for x in (a, b) if x is None or d.get(x, 0) == 1]
        if len(ends_dead) == 1:
            other = b if (a is None or d.get(a, 0) == 1) else a
            hw = DIST[p[0]] if other == a else DIST[p[-1]]
            if L < max(10.0, 2.2 * hw): removed += 1; continue
        if len(ends_dead) == 2 and L < 20: removed += 1; continue
        keep.append([a, b, p])
    E = keep
    # merge chains through degree-2 nodes
    d = node_deg(E)
    merged = True
    while merged:
        merged = False
        for nid, k in list(d.items()):
            if k != 2: continue
            inc = [e for e in E if e[0] == nid or e[1] == nid]
            if len(inc) != 2 or inc[0] is inc[1]: continue
            e1, e2 = inc
            p1 = e1[2] if e1[1] == nid else e1[2][::-1]; a1 = e1[0] if e1[1] == nid else e1[1]
            p2 = e2[2] if e2[0] == nid else e2[2][::-1]; b2 = e2[1] if e2[0] == nid else e2[0]
            E.remove(e1); E.remove(e2); E.append([a1, b2, p1 + p2[1:]]); merged = True
            d = node_deg(E); break
    if not removed: break
print("after prune", len(E))

def smooth(P, k=6):
    P = np.array(P, float)
    if len(P) < 2 * k + 2: return P
    out = P.copy()
    for i in range(1, len(P) - 1):
        a, b = max(0, i - k), min(len(P), i + k + 1)
        out[i] = P[a:b].mean(0)
    return out
def resample(P, step):
    P = np.asarray(P); seg = np.hypot(*np.diff(P, axis=0).T); s = np.concatenate(([0], np.cumsum(seg)))
    if s[-1] < step: return P[[0, -1]]
    n = max(2, int(round(s[-1] / step)) + 1); ss = np.linspace(0, s[-1], n)
    return np.stack([np.interp(ss, s, P[:, 0]), np.interp(ss, s, P[:, 1])], 1)

out_e = []
for a, b, p in E:
    W = [world(r, c) for r, c in p]
    if len(W) < 4: continue
    Q = resample(smooth(W), 2.0)
    hw = []
    for x, y in Q:
        c = int((x - X0) / RES); r = int((Y1 - y) / RES)
        r0, r1, c0, c1 = max(0, r - 2), min(NY, r + 3), max(0, c - 2), min(NX, c + 3)
        hw.append(round(float(DIST[r0:r1, c0:c1].max()), 2))
    if not any(region.inside(x, y, -10) for x, y in Q): continue
    out_e.append({"a": None if a is None else int(a), "b": None if b is None else int(b), "p": [[round(float(x), 2), round(float(y), 2)] for x, y in Q], "hw": hw})
d = node_deg([[e["a"], e["b"], None] for e in out_e])
out_n = {str(int(i)): {"x": round(NODE[i][0], 2), "y": round(NODE[i][1], 2), "deg": d.get(i, 0),
                  "hw": round(float(DIST[int(round(cent[i][0])), int(round(cent[i][1]))]), 2)} for i in d}
json.dump({"edges": out_e, "nodes": out_n}, open(os.path.join(HERE, "streets.json"), "w"), separators=(",", ":"))
print("edges", len(out_e), "nodes", len(out_n), "junctions", sum(1 for v in out_n.values() if v["deg"] >= 3))
# preview
img = np.zeros((NY, NX, 3), np.uint8); img[ROAD] = (60, 60, 60); img[road & ~ROAD] = (90, 40, 40)
dimg = Image.fromarray(img); dd = ImageDraw.Draw(dimg)
for e in out_e:
    dd.line([px(p) for p in e["p"]], fill=(255, 220, 0), width=3)
for k, v in out_n.items():
    x, y = px((v["x"], v["y"])); col = (0, 200, 255) if v["deg"] >= 3 else (255, 0, 0)
    dd.ellipse([x - 5, y - 5, x + 5, y + 5], fill=col)
for gxv in range(-800, 600, 100):
    dd.line([px((gxv, Y0)), px((gxv, Y1))], fill=(0, 90, 0), width=1)
for gyv in range(-1300, 600, 100):
    dd.line([px((X0, gyv)), px((X1, gyv))], fill=(0, 90, 0), width=1)
dimg.save("/private/tmp/claude-502/s/862340381581/scratchpad/streets_full.png")
dimg.resize((NX // 3, NY // 3)).save("/private/tmp/claude-502/s/862340381581/scratchpad/streets_preview.png")
