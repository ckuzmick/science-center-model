"""424-3: large four-storey neo-Georgian courtyard residential house by the river (Harvard river-house type,
Coolidge Shepley Bulfinch & Abbott 1920s-30s; Winthrop/Gore-Standish style).  Red brick, limestone trim, granite
water table, 8-over-8 sash with jack arches + keystones, limestone belt course over the ground floor, white
modillion cornice, slate mansard-hip band with shed dormers around both the street ring and the courtyard,
flat membrane roof inside, brick chimneys, classical doorcases on the long fronts and into the court."""
from sc_lib import *
import sc_site, math, random

WALL = "c_brick1"
LIME = "c_lime"
FLOORS = (0.0, 4.0, 7.4, 10.8)          # floor levels; eave He ~14.6
BAY = 3.4


def materials(M):
    M["b424_3_sash"] = mat_paint("b424_3_sash", (0.90, 0.89, 0.85), rough=0.4)
    M["b424_3_muntin"] = mat_paint("b424_3_muntin", (0.88, 0.87, 0.83), rough=0.4)
    M["b424_3_cornice"] = mat_paint("b424_3_cornice", (0.90, 0.89, 0.84), rough=0.5)
    M["b424_3_door"] = mat_paint("b424_3_door", (0.04, 0.08, 0.05), rough=0.35)
    M["b424_3_roof"] = mat_membrane("b424_3_roof", (0.42, 0.42, 0.41))


def _offset(R, t):
    """Miter offset of a CCW-or-CW ring to the LEFT of travel (inward for CCW) by t."""
    n = len(R); out = []
    for i in range(n):
        a, b, c = R[i - 1], R[i], R[(i + 1) % n]
        d1 = (b[0] - a[0], b[1] - a[1]); l1 = math.hypot(*d1) or 1
        d2 = (c[0] - b[0], c[1] - b[1]); l2 = math.hypot(*d2) or 1
        n1 = (-d1[1] / l1, d1[0] / l1); n2 = (-d2[1] / l2, d2[0] / l2)
        m = (n1[0] + n2[0], n1[1] + n2[1]); ml = math.hypot(*m)
        if ml < 1e-6: m = n1; ml = 1
        m = (m[0] / ml, m[1] / ml); cos = m[0] * n1[0] + m[1] * n1[1]
        k = t / max(cos, 0.45)
        out.append((b[0] + m[0] * k, b[1] + m[1] * k))
    return out


def _window(B, F, a, b, zb, zt):
    d = 0.24
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; fm = "b424_3_sash"
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(fm, F, a, b, -d, -d + 0.08, zm - 0.035, zm + 0.035)
    mm = "b424_3_muntin"; c = (a + b) / 2
    B.fbox(mm, F, c - 0.014, c + 0.014, -d, -d + 0.035, zb, zt)                         # 8-over-8 approx: 2 wide x 2 high per sash
    for z in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(mm, F, a, b, -d, -d + 0.035, z - 0.014, z + 0.014)
    B.fbox(LIME, F, a - 0.1, b + 0.1, -0.03, 0.07, zb - 0.11, zb)                       # stone sill
    B.poly(WALL, [F.p(a - 0.18, 0.02, zt + 0.32), F.p(a, 0.02, zt), F.p(b, 0.02, zt), F.p(b + 0.18, 0.02, zt + 0.32)])   # jack arch face
    B.hexa(LIME, [F.p(c - 0.12, 0.0, zt - 0.05), F.p(c + 0.12, 0.0, zt - 0.05), F.p(c + 0.12, 0.06, zt - 0.05), F.p(c - 0.12, 0.06, zt - 0.05),
                  F.p(c - 0.17, 0.0, zt + 0.36), F.p(c + 0.17, 0.0, zt + 0.36), F.p(c + 0.17, 0.06, zt + 0.36), F.p(c - 0.17, 0.06, zt + 0.36)])


def _door(B, F, c):
    dw = 1.5
    B.fbox(WALL, F, c - 1.0, c + 1.0, -0.6, -0.55, 0.0, 3.2)                              # recess back (behind door)
    B.fbox("b424_3_door", F, c - dw / 2, c + dw / 2, -0.3, -0.24, 0.3, 2.7)
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.3, -0.25, 2.75, 3.25)                 # transom
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(WALL, [F.p(s_, 0, 0.3), F.p(s_, -0.3, 0.3), F.p(s_, -0.3, 3.3), F.p(s_, 0, 3.3)][:: 1 if s_ > c else -1])
    B.poly(WALL, [F.p(c - dw / 2, 0, 3.3), F.p(c + dw / 2, 0, 3.3), F.p(c + dw / 2, -0.3, 3.3), F.p(c - dw / 2, -0.3, 3.3)])
    for s0 in (c - dw / 2 - 0.55, c + dw / 2 + 0.15):                                      # limestone pilasters
        B.fbox(LIME, F, s0, s0 + 0.4, 0.0, 0.16, 0.3, 3.3)
        B.fbox(LIME, F, s0 - 0.04, s0 + 0.44, 0.0, 0.2, 3.3, 3.42)
    B.fbox(LIME, F, c - dw / 2 - 0.7, c + dw / 2 + 0.7, 0.0, 0.32, 3.42, 3.75)            # entablature
    w = dw / 2 + 0.75                                                                     # triangular pediment
    B.hexa(LIME, [F.p(c - w, 0, 3.75), F.p(c + w, 0, 3.75), F.p(c + w, 0.34, 3.75), F.p(c - w, 0.34, 3.75),
                  F.p(c - 0.02, 0, 4.45), F.p(c + 0.02, 0, 4.45), F.p(c + 0.02, 0.34, 4.45), F.p(c - 0.02, 0.34, 4.45)])
    for k in range(2): B.fbox("g_curb", F, c - 1.3, c + 1.3, 0.0, 0.4 * (2 - k) + 0.1, 0.15 * k - 0.05, 0.15 * (k + 1))


def _facade(B, F, L, He, door=False):
    if L < 2.6:
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)]); return
    n = int((L - 0.8) // BAY)
    rows = [(f + (1.05 if f > 0 else 1.1), f + (1.05 if f > 0 else 1.1) + (2.1 if f > 0 else 2.3)) for f in FLOORS]
    if n < 1:
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)]); return
    m = (L - n * BAY) / 2; ww = 1.12
    dbay = n // 2 if (door and n >= 3) else None
    cols = [(m + i * BAY + (BAY - ww) / 2, m + i * BAY + (BAY + ww) / 2) for i in range(n)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        if zs[j + 1] > zs[j] + 1e-3: B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for i, (a, b) in enumerate(cols):
            if ri == 0 and i == dbay: continue
            if a > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt); cur = b
        if L > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        c = m + dbay * BAY + BAY / 2
        _door(B, F, c)
    # granite water table, limestone belt course, white cornice with modillions
    B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.08, -0.05, 0.75)
    B.fbox(LIME, F, -0.04, L + 0.04, 0.0, 0.07, FLOORS[1] - 0.15, FLOORS[1] + 0.12)
    B.fbox(LIME, F, -0.03, L + 0.03, 0.0, 0.04, FLOORS[3] - 0.08, FLOORS[3] + 0.04)
    cm = "b424_3_cornice"
    B.fbox(cm, F, -0.1, L + 0.1, 0.0, 0.12, He - 0.55, He - 0.25)
    B.fbox(cm, F, -0.25, L + 0.25, 0.0, 0.3, He - 0.25, He - 0.12)
    B.fbox(cm, F, -0.45, L + 0.45, 0.0, 0.55, He - 0.12, He + 0.1)
    k = 0.5
    while k < L - 0.3:
        B.fbox(cm, F, k - 0.06, k + 0.06, 0.12, 0.5, He - 0.25, He - 0.13); k += 0.6


def _band(B, R, Ri, He, Ht):
    """Slate mansard band from eave ring R up to inset ring Ri."""
    n = len(R)
    for i in range(n):
        j = (i + 1) % n
        B.poly("c_slate", [(R[i][0], R[i][1], He + 0.1), (R[j][0], R[j][1], He + 0.1), (Ri[j][0], Ri[j][1], Ht), (Ri[i][0], Ri[i][1], Ht)])
        B.poly("c_copper", [(Ri[i][0], Ri[i][1], Ht), (Ri[j][0], Ri[j][1], Ht), (Ri[j][0], Ri[j][1], Ht + 0.18), (Ri[i][0], Ri[i][1], Ht + 0.18)])


def build(B, r, P, He, Ht):
    rnd = random.Random(4243)
    O = P if sc_site.area(P) > 0 else P[::-1]
    holes = []
    for h in r.get("h", []):
        H = sc_site.simplify(h)
        if len(H) >= 3: holes.append(H if sc_site.area(H) < 0 else H[::-1])     # CW: frame normal points into the court
    lens = sorted([math.hypot(O[(i + 1) % len(O)][0] - O[i][0], O[(i + 1) % len(O)][1] - O[i][1]) for i in range(len(O))], reverse=True)
    dlen = lens[3] if len(lens) > 3 else 0
    T = 2.6; pitch = math.degrees(math.atan2(Ht - He, T))
    for ri, R in enumerate([O] + holes):
        nR = len(R)
        for i in range(nR):
            a, b = R[i], R[(i + 1) % nR]
            F, L = Frame.between(a, b)
            if L < 0.05: continue
            _facade(B, F, L, He, door=(L >= dlen and ri == 0) or (ri > 0 and L > 25))
            sc_site.dormers(B, F, L, He, T, WALL, "brick", rnd, pitch=pitch)
    # roof: slate band around outer ring (inset inward) and around court (inset outward into the building)
    Oi = _offset(O, T)
    _band(B, O, Oi, He, Ht)
    His = []
    for H in holes:
        Hi = _offset(H, T)          # H is CW: left of travel is outside the hole = into the building
        _band(B, H, Hi, He, Ht); His.append(Hi)
    sc_site.cap(B, "b424_3_roof", Oi, His, Ht)
    # brick chimneys on the flat, near the ridge line, at roughly every 4th long edge
    k = 0
    for i in range(len(Oi)):
        a, b = Oi[i], Oi[(i + 1) % len(Oi)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 18: continue
        k += 1
        if k % 2: continue
        tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for f in (0.25, 0.75):
            x, y = a[0] + tx * L * f - ty * 1.2, a[1] + ty * L * f + tx * 1.2
            sc_site.chimney(B, x, y, Ht - 0.5, Ht + 2.0, WALL, ang=math.atan2(ty, tx))
    # rooftop mechanical / elevator penthouse
    cx = sum(p[0] for p in Oi) / len(Oi); cy = sum(p[1] for p in Oi) / len(Oi)
