"""333-2: Carpenter Center for the Visual Arts (Le Corbusier with Sert, Jackson & Gourley, 1961-63), 24 Quincy St.
Le Corbusier's only building in North America and an inventory of his late vocabulary, all in smooth plywood-formed
grey concrete: a square central block (five storeys above Quincy St grade + roof terrace) with two curved studio lobes
hung off opposite (NW, SE) corners on a diagonal; round pilotis carrying the slabs over a recessed glazed ground floor;
deep egg-crate brise-soleil (angled fins on the east/west faces, radial fins on the curved studios) on the sunny sides;
'ondulatoire' glazing (thin precast concrete mullions at irregular Modulor spacing) on the north faces and other floors,
with narrow opaque 'aerateur' ventilation panels; and the S-shaped concrete ramp that rises from Quincy St, passes
through the building at the third level between glass walls and descends to Prescott St.
The lobes step down: NW studio 3 storeys, SE studio 4, the central block 5 + parapet (GIS eave 19.54 m).
The ramp arms are modelled here from the two GIS walkway footprints (999-3378 east, 999-3379 west)."""
from sc_lib import *
import math, random
import sc_site

PFX = "b333_2_"
C = PFX + "conc"; FIN = PFX + "fin"; DECK = PFX + "deck"; GL = PFX + "glass"; FR = PFX + "frame"
AER = PFX + "aer"; DOOR = PFX + "door"; ROOF = PFX + "roof"; MUL = PFX + "muntin"; PLT = PFX + "plant"

FL = [0.0, 4.2, 7.9, 11.6, 15.3, 19.0]          # floor levels above Quincy St grade
T = 0.40                                         # slab thickness
GLD = -0.22                                      # glass line behind the slab edge
BSD = 1.10                                       # brise-soleil depth in front of the slab line
TUN = (-357.7, -354.4)                           # ramp passage through the building (y range) at level 3
XW, XE = 76.3, 104.6                             # central block west / east lines (lobes beyond)
YS = -368.6                                      # central block south line (SE lobe beyond)
MOD = [0.43, 0.53, 0.70, 0.86, 1.13, 0.53, 0.70, 0.43, 1.40, 0.86]   # Modulor blue/red series for the ondulatoires


def materials(M):
    M.update({
        C: mat_pbr("B333_2_Concrete", "concrete_floor_worn_001", 3.0, (0.36, 0.355, 0.335), sat=0.1, joint_u=1.22, joint_v=2.44,
                   joint_w=0.004, streak=0.3, ao=0.55, ao_dist=0.6, mottle=0.12, stains=0.08, stain_size=12.0, nstrength=0.5),
        FIN: mat_pbr("B333_2_FinConcrete", "concrete_floor_worn_001", 2.4, (0.38, 0.375, 0.355), sat=0.1, streak=0.25, ao=0.6,
                     ao_dist=0.5, mottle=0.1, stains=0.06, stain_size=8.0, nstrength=0.4),
        DECK: mat_pbr("B333_2_Deck", "concrete_floor_worn_001", 2.0, (0.36, 0.355, 0.34), sat=0.2, joint_u=3.0, joint_v=3.0,
                      joint_w=0.008, stains=0.35, stain_size=6.0, mottle=0.15, ao=0.4),
        GL: sc_site.mat_window("B333_2_Glass", reflect=(0.5, 0.55, 0.58), curtain_wall=True),
        FR: mat_paint("B333_2_SteelFrame", (0.045, 0.047, 0.05), rough=0.4, metallic=0.6, dirt=0.1),
        MUL: mat_paint("B333_2_SteelMuntin", (0.045, 0.047, 0.05), rough=0.4, metallic=0.6, dirt=0.1),
        AER: mat_paint("B333_2_Aerateur", (0.11, 0.115, 0.12), rough=0.55, metallic=0.3, dirt=0.25),
        DOOR: mat_paint("B333_2_Door", (0.05, 0.05, 0.055), rough=0.35, metallic=0.5, dirt=0.1),
        ROOF: mat_pbr("B333_2_RoofGravel", "gravel_concrete", 2.0, (0.30, 0.29, 0.27), sat=0.3, mottle=0.2, stains=0.3, ao=0.5),
        PLT: mat_pbr("B333_2_RoofPlanting", "leafy_grass", 2.0, (0.09, 0.11, 0.05), sat=0.8, mottle=0.25),
    })


# ------------------------------------------------------------------ 2D helpers
def _clean(P, tol=0.25):
    out = []
    for p in P:
        p = (float(p[0]), float(p[1]))
        if out and math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) < tol: continue
        out.append(p)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < tol: out.pop()
    return out if sc_site.area(out) > 0 else out[::-1]


def _clip(P, a, b, c):
    """Sutherland-Hodgman: keep a*x + b*y + c >= 0."""
    out = []; n = len(P)
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if fp >= 0: out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return _clean(out, 0.05) if len(out) >= 3 else []


def _inside(P, x, y):
    c = False; n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if (a[1] > y) != (b[1] > y) and x < a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]): c = not c
    return c


def _edge(P, i):
    a, b = P[i], P[(i + 1) % len(P)]
    F, L = Frame.between(a, b)
    return F, L


def _runs(P):
    """Group edges into runs: long straight walls stand alone, chains of short edges with small turns form curves."""
    n = len(P); L = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    def ang(i):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        t1 = math.atan2(b[1] - a[1], b[0] - a[0]); t2 = math.atan2(c[1] - b[1], c[0] - b[0])
        return abs((t2 - t1 + math.pi) % (2 * math.pi) - math.pi)
    brk = [i for i in range(n) if ang(i) > math.radians(24) or L[i] > 3.2 or L[i - 1] > 3.2]
    if not brk: brk = [0]
    runs = []
    for k, b0 in enumerate(brk):
        b1 = brk[(k + 1) % len(brk)]
        idx = []; i = b0
        while True:
            idx.append(i); i = (i + 1) % n
            if i == b1: break
        runs.append(idx)
    return runs, L


def _strip(B, m, A, Bo, i, za, zb):
    """Mitred solid between inner ring A and outer ring Bo along edge i."""
    n = len(A); j = (i + 1) % n
    B.hexa(m, [(A[i][0], A[i][1], za), (Bo[i][0], Bo[i][1], za), (Bo[j][0], Bo[j][1], za), (A[j][0], A[j][1], za),
               (A[i][0], A[i][1], zb), (Bo[i][0], Bo[i][1], zb), (Bo[j][0], Bo[j][1], zb), (A[j][0], A[j][1], zb)])


# ------------------------------------------------------------------ facades
def _ondulatoire(B, P, run, L, Q, z0, z1, rnd, tunnel=False):
    """Floor-to-ceiling glass divided by slender precast mullions at Modulor intervals; some gaps are opaque aerateurs."""
    S = sum(L[i] for i in run)
    if S < 0.3: return
    pos = [0.0]; k = rnd.randrange(len(MOD))
    while pos[-1] + MOD[k % len(MOD)] < S - 0.3:
        pos.append(pos[-1] + MOD[k % len(MOD)]); k += 1
    pos.append(S)
    cum = [0.0]
    for i in run: cum.append(cum[-1] + L[i])
    def loc(s):
        for e, i in enumerate(run):
            if s <= cum[e + 1] + 1e-6 or e == len(run) - 1: return i, s - cum[e]
    aer = set()
    for g in range(len(pos) - 1):
        w = pos[g + 1] - pos[g]
        if w < 0.56 and rnd.random() < 0.45 and not tunnel: aer.add(g)
    zt = z1 - T; zk = z0 + 0.12
    # glass panes (pieces per polygon edge, UV over the whole gap)
    for g in range(len(pos) - 1):
        a_, b_ = pos[g], pos[g + 1]; w = b_ - a_
        rr = rnd.random()
        for e, i in enumerate(run):
            s0, s1 = max(a_, cum[e]), min(b_, cum[e + 1])
            if s1 - s0 < 1e-3: continue
            F, Le = _edge(Q, i)
            k0 = (s0 - cum[e]) / max(L[i], 1e-6) * Le; k1 = (s1 - cum[e]) / max(L[i], 1e-6) * Le
            if g in aer:
                B.fbox(AER, F, k0, k1, -0.08, 0.0, zk, zt)
            else:
                sc_site.pane(B, F, k0, k1, zk, zt, 0.0, rr, (s0 - a_) / w, (s1 - a_) / w, 0.0, 1.0, m=GL)
                B.fbox(MUL, F, k0, k1, 0.0, 0.035, zk + 2.26 - 0.025, zk + 2.26 + 0.025)    # transom at Modulor 2.26
    # concrete kerb under the glass
    for i in run:
        F, Le = _edge(Q, i)
        B.fbox(FIN, F, 0.0, Le, -0.05, 0.12, z0, zk)
    # precast mullions (the 'ondulatoire' fins), 6 cm thick, 30 cm deep, mitred to the slab edge
    for g, s in enumerate(pos):
        i, ls = loc(s)
        F, Le = _edge(P, i)
        hw = 0.035 if 0 < g < len(pos) - 1 else 0.08
        B.fbox(FIN, F, ls - hw, ls + hw, GLD - 0.02, 0.10, z0, zt)


def _brise(B, P, run, L, Q, Ro, z0, z1, rnd, slant=0.0):
    """Egg-crate brise-soleil: deep vertical fins (slanted on E/W faces, radial on curves) and a mid-height shelf,
    glass wall behind with slim steel mullions."""
    S = sum(L[i] for i in run)
    zt = z1 - T; zm = z0 + 2.26
    cum = [0.0]
    for i in run: cum.append(cum[-1] + L[i])
    # glass behind
    for i in run:
        F, Le = _edge(Q, i)
        if Le < 0.05: continue
        nb = max(1, int(round(Le / 1.13)))
        for k in range(nb):
            sc_site.pane(B, F, Le * k / nb, Le * (k + 1) / nb, z0 + 0.1, zt, 0.0, rnd.random(), m=GL)
            B.fbox(MUL, F, Le * k / nb - 0.02, Le * k / nb + 0.02, 0.0, 0.05, z0 + 0.1, zt)
        B.fbox(MUL, F, 0.0, Le, 0.0, 0.05, zm - 0.03, zm + 0.03)
        B.fbox(FIN, F, 0.0, Le, -0.05, 0.12, z0, z0 + 0.1)
    # shelf (mitred ring piece) at mid height and a deep head beam under the slab
    for i in run:
        _strip(B, FIN, Q, Ro, i, zm - 0.07, zm + 0.07)
        _strip(B, FIN, Q, Ro, i, zt - 0.16, zt)
    # vertical fins
    nf = max(1, int(round(S / 1.48)))
    for k in range(nf + 1):
        s = S * k / nf
        for e, i in enumerate(run):
            if s <= cum[e + 1] + 1e-6 or e == len(run) - 1: break
        ls = s - cum[e]
        F, Le = _edge(P, i)
        t = 0.09 if 0 < k < nf else 0.12
        if slant and 0 < k < nf:
            sk = math.tan(slant)
            pts = []
            for z in (z0, zt):
                for (d, side) in ((BSD, -1), (BSD, 1), (GLD, 1), (GLD, -1)):
                    pts.append(F.p(ls + side * t + (d - GLD) * sk - 0.5 * (BSD - GLD) * sk, d, z))
            B.hexa(FIN, pts)
        else:
            B.fbox(FIN, F, ls - t, ls + t, GLD, BSD, z0, zt)


def _wall(B, P, run, z0, z1):
    for i in run:
        F, Le = _edge(P, i)
        B.fbox(C, F, 0.0, Le, -0.25, 0.0, z0, z1 - T)


def _ground(B, P, rnd):
    """Recessed, full-height glazed ground floor behind a row of round pilotis."""
    Gi = sc_site.offset_poly(P, -1.8)
    zt = FL[1] - T
    n = len(Gi)
    for i in range(n):
        F, Le = _edge(Gi, i)
        if Le < 0.05: continue
        nb = max(1, int(round(Le / 1.5)))
        for k in range(nb):
            sc_site.pane(B, F, Le * k / nb, Le * (k + 1) / nb, 0.12, zt, 0.0, rnd.random(), m=GL)
            B.fbox(FR, F, Le * k / nb - 0.035, Le * k / nb + 0.035, 0.0, 0.1, 0.0, zt)
        B.fbox(FR, F, 0.0, Le, 0.0, 0.08, 2.26, 2.33)
        B.fbox(FIN, F, 0.0, Le, -0.05, 0.12, 0.0, 0.12)
    # soffit returns: a down-stand beam at the glass head
    for i in range(n):
        F, Le = _edge(Gi, i)
        if Le > 0.05: B.fbox(C, F, 0.0, Le, -0.1, 0.12, zt - 0.3, zt)
    # pilotis: tapered round columns at ~5.6 m along the perimeter
    Pc = sc_site.offset_poly(P, -0.7)
    acc = 0.0; nxt = 2.0
    m = len(Pc)
    for i in range(m):
        a, b = Pc[i], Pc[(i + 1) % m]
        Le = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc + Le >= nxt:
            t = (nxt - acc) / max(Le, 1e-6)
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if not (TUN[0] - 0.6 < y < TUN[1] + 0.6 and (abs(x - 76.1) < 1.5 or abs(x - 104.3) < 1.5)):
                B.cyl(C, x, y, 0.3, 0.0, zt, seg=20, r_top=0.27)
            nxt += 5.6
        acc += Le
    return Gi


def _door(B, Gi, x, y, w=2.26, h=2.26):
    """Pair of glazed steel doors on the nearest recessed glass edge."""
    best = None
    for i in range(len(Gi)):
        F, Le = _edge(Gi, i)
        if Le < w + 0.4: continue
        dx, dy = x - F.o[0], y - F.o[1]
        s = dx * F.t[0] + dy * F.t[1]; d = dx * F.n[0] + dy * F.n[1]
        s = min(max(s, w / 2 + 0.2), Le - w / 2 - 0.2)
        dist = math.hypot(*(lambda p: (p[0] - x, p[1] - y))(F.p(s, 0, 0)))
        if best is None or dist < best[0]: best = (dist, F, s)
    _, F, s = best
    a, b = s - w / 2, s + w / 2
    B.fbox(DOOR, F, a - 0.08, b + 0.08, 0.0, 0.14, 0.0, h + 0.1)
    for (p, q) in ((a, s - 0.02), (s + 0.02, b)):
        B.fbox(DOOR, F, p, q, 0.14, 0.2, 0.0, 0.18)
        B.fbox(DOOR, F, p, p + 0.09, 0.14, 0.2, 0.0, h); B.fbox(DOOR, F, q - 0.09, q, 0.14, 0.2, 0.0, h)
        B.fbox(DOOR, F, p, q, 0.14, 0.2, h - 0.09, h)
        sc_site.pane(B, F, p + 0.09, q - 0.09, 0.18, h - 0.09, 0.17, 0.97, m=GL)
        B.fbox(MUL, F, p + 0.15, q - 0.15, 0.2, 0.24, 1.0, 1.04)                         # push bar
    B.fbox(DECK, F, a - 0.6, b + 0.6, 0.0, 1.6, 0.0, 0.06)                             # door mat / sill pad


# ------------------------------------------------------------------ the ramp
def _ramp_path(pts, z_a, z_b, flat_end=1.5):
    """pts: dense 2D centreline from the building face to the street; z falls linearly from z_a to z_b."""
    S = [0.0]
    for i in range(1, len(pts)): S.append(S[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    Lr = S[-1] - flat_end
    return [(p[0], p[1], z_a + (z_b - z_a) * min(1.0, s / Lr)) for p, s in zip(pts, S)], S


def _arm(start, d0, R, turn, end, step=0.6):
    """Straight from start along d0, arc of radius R turning by `turn` (signed, +CCW), straight to end."""
    th0 = math.atan2(d0[1], d0[0]); sgn = 1 if turn > 0 else -1
    # tangent point: arc ends heading to `end`; solve start-straight length from geometry
    th1 = th0 + turn
    d1 = (math.cos(th1), math.sin(th1))
    # corner = intersection of line(start,d0) and line(end,d1)
    den = d0[0] * d1[1] - d0[1] * d1[0]
    t = ((end[0] - start[0]) * d1[1] - (end[1] - start[1]) * d1[0]) / den
    corner = (start[0] + d0[0] * t, start[1] + d0[1] * t)
    tl = R * math.tan(abs(turn) / 2)
    p1 = (corner[0] - d0[0] * tl, corner[1] - d0[1] * tl)
    nrm = (-d0[1] * sgn, d0[0] * sgn)
    cen = (p1[0] + nrm[0] * R, p1[1] + nrm[1] * R)
    pts = []
    L0 = math.hypot(p1[0] - start[0], p1[1] - start[1]); k = max(1, int(L0 / 2.0))
    for j in range(k): pts.append((start[0] + (p1[0] - start[0]) * j / k, start[1] + (p1[1] - start[1]) * j / k))
    a0 = math.atan2(p1[1] - cen[1], p1[0] - cen[0]); na = max(4, int(R * abs(turn) / step))
    for j in range(na + 1):
        a = a0 + turn * j / na
        pts.append((cen[0] + R * math.cos(a), cen[1] + R * math.sin(a)))
    p2 = pts[-1]
    L2 = math.hypot(end[0] - p2[0], end[1] - p2[1]); k = max(1, int(L2 / 2.0))
    for j in range(1, k + 1): pts.append((p2[0] + (end[0] - p2[0]) * j / k, p2[1] + (end[1] - p2[1]) * j / k))
    return pts


def _loft_ramp(B, P3, W=1.55, t=0.42, h=1.05, pw=0.18):
    n = len(P3)
    lat = []
    for i in range(n):
        a = P3[max(0, i - 1)]; b = P3[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        lat.append((-dy / l, dx / l))
    prof = [(-W, -t), (W, -t), (W, h), (W - pw, h), (W - pw, 0.0), (-W + pw, 0.0), (-W + pw, h), (-W, h)]
    def V(i, j):
        l, v = prof[j]; p = P3[i]
        return (p[0] + lat[i][0] * l, p[1] + lat[i][1] * l, p[2] + v)
    for i in range(n - 1):
        for j in range(len(prof)):
            jj = (j + 1) % len(prof)
            m = DECK if j == 4 else C
            B.poly(m, [V(i, j), V(i, jj), V(i + 1, jj), V(i + 1, j)])
    for i in (0, n - 1):
        B.poly(C, [V(i, 0), V(i, 1), V(i, 2), V(i, 3), V(i, 4), V(i, 5), V(i, 6), V(i, 7)])
    # a slim drip groove line under the parapet copings: small fillet strip on the outer faces
    return lat


def _ramp(B):
    east = _arm((104.3, -356.05), (1.0, 0.0), 7.2, math.radians(64.5), (131.65, -340.35))
    west = _arm((76.1, -355.95), (-1.0, 0.0), 6.65, math.radians(60.0), (47.6, -376.75))
    for pts in (east, west):
        P3, S = _ramp_path(pts, FL[1], 0.0)
        _loft_ramp(B, P3)
        # round columns under the ramp where it is high enough; first one tight against the facade
        nxt = 3.0
        for i, (p, s) in enumerate(zip(P3, S)):
            if s >= nxt:
                if p[2] - 0.42 > 1.0: B.cyl(C, p[0], p[1], 0.26, 0.0, p[2] - 0.42, seg=18)
                nxt += 8.4
    # deck through the passage (the floor of the covered ramp is the level-3 slab; add the parapet stubs at the faces)
    for x0, x1 in ((75.6, 76.3), (104.3, 105.0)):
        for y0, y1 in ((TUN[0], TUN[0] + 0.18), (TUN[1] - 0.18, TUN[1])):
            B.box(C, x0, x1, y0, y1, FL[1], FL[1] + 1.05)


# ------------------------------------------------------------------ building
def build(B, r, P, He, Ht):
    P0 = _clean(r["p"])
    rnd = random.Random(3332)
    Pn = _clip(P0, 0, 1, -TUN[1])                     # y >= TUN[1]
    Ps = _clip(P0, 0, -1, TUN[0])                     # y <= TUN[0]
    P5 = _clip(P0, 1, 0, -XW)                         # x >= XW
    P6 = _clip(_clip(P5, -1, 0, XE), 0, 1, -YS)       # XW <= x <= XE, y >= YS
    bands = [[P0], [Pn, Ps], [P0], [P5], [P6]]

    Gi = _ground(B, P0, rnd)
    _door(B, Gi, 103.0, -347.5)                       # Quincy St side
    _door(B, Gi, 71.0, -364.0)                        # Prescott St side
    _door(B, Gi, 100.0, -379.0)                       # south court

    for k in range(1, 5):
        z0, z1 = FL[k], FL[k + 1]
        for Pb in bands[k]:
            if len(Pb) < 3: continue
            Q = sc_site.offset_poly(Pb, GLD); Ro = sc_site.offset_poly(Pb, BSD)
            runs, L = _runs(Pb)
            for run in runs:
                i0 = run[0]
                F, Le = _edge(Pb, i0)
                S = sum(L[i] for i in run)
                curved = len(run) > 2
                ny = F.n[1]; nx = F.n[0]
                mid = Pb[i0]
                tunnel = k == 1 and not curved and abs(F.t[1]) < 0.05 and any(abs(mid[1] - ty) < 0.08 for ty in TUN)
                if S < 0.3: continue
                if tunnel or ny > 0.72:
                    _ondulatoire(B, Pb, run, L, Q, z0, z1, rnd, tunnel)
                elif not curved and S < 2.6:
                    _wall(B, Pb, run, z0, z1)
                elif curved:
                    if k == 2: _brise(B, Pb, run, L, Q, Ro, z0, z1, rnd)
                    else: _ondulatoire(B, Pb, run, L, Q, z0, z1, rnd)
                else:
                    if k in (2, 4):
                        _brise(B, Pb, run, L, Q, Ro, z0, z1, rnd, slant=math.radians(28) if abs(nx) > 0.7 else 0.0)
                    else:
                        _ondulatoire(B, Pb, run, L, Q, z0, z1, rnd)

    # slabs: projecting slab edges at every level (each band's own outline), soffits included
    for k in range(0, 5):
        z1 = FL[k + 1]
        for Pb in bands[k]:
            if len(Pb) < 3: continue
            So = sc_site.offset_poly(Pb, 0.12)
            B.prism(C, So, z1 - T, z1, cap_m=(DECK if k == 0 else ROOF), top=True, bottom=True)
    # roof terraces + parapets where a band is not covered by the next one
    for k in range(2, 5):
        z1 = FL[k + 1]
        above = bands[k + 1] if k + 1 < len(bands) else []
        ph = 0.54 if k == 4 else 1.0
        for Pb in bands[k]:
            if len(Pb) < 3: continue
            So = sc_site.offset_poly(Pb, 0.12); Si = sc_site.offset_poly(Pb, -0.1)
            n = len(Pb)
            for i in range(n):
                F, Le = _edge(Pb, i)
                if Le < 0.02: continue
                mx, my = F.p(Le / 2, -0.4, 0)[:2]
                if any(_inside(U, mx, my) for U in above): continue
                _strip(B, C, Si, So, i, z1, z1 + ph)
    # tunnel ceiling (underside of the level-4 floor bridging the ramp passage) and its fascias
    B.box(C, 76.1, 104.3, TUN[0], TUN[1], FL[2] - T, FL[2])
    # roof furniture: stair / lift bulkhead on the main roof, planters on the studio roof terraces
    cx, cy = 92.0, -352.0
    B.box(C, cx - 3.4, cx + 3.4, cy - 2.2, cy + 2.2, FL[5], min(Ht, FL[5] + 0.9))
    for (x, y, z) in ((66.0, -344.0, FL[3]), (70.0, -340.0, FL[3]), (110.0, -374.0, FL[4]), (100.0, -377.0, FL[4])):
        B.box(C, x - 1.2, x + 1.2, y - 0.6, y + 0.6, z, z + 0.55)
        B.box(PLT, x - 1.1, x + 1.1, y - 0.5, y + 0.5, z + 0.55, z + 0.62)

    _ramp(B)
