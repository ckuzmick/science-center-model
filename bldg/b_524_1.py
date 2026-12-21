"""524-1: Mather House low-rise ranges (Shepley Bulfinch, 1970), Cowperthwaite St / Memorial Dr.
Brutalist board-formed / precast concrete: projecting vertical concrete fins between deep-set slot windows,
continuous spandrel bands at each floor, recessed dark-glazed ground floor behind a concrete colonnade,
heavy concrete parapet, flat membrane roof with stair/elevator penthouses and mechanicals."""
from sc_lib import *
import sc_site

PFX = "b524_1_"
CON = PFX + "conc"
FIN = PFX + "fin"


def materials(M):
    M[CON] = mat_pbr(PFX + "Concrete_Board", "concrete_floor_worn_001", 2.4, (0.36, 0.345, 0.32), sat=0.3, nstrength=0.6,
                     rough_min=0.55, joint_v=2.9, joint_w=0.012, streak=0.55, ao=0.55, ao_dist=0.6, mottle=0.18)
    M[FIN] = mat_pbr(PFX + "Concrete_Fin", "concrete_floor_worn_001", 2.0, (0.39, 0.375, 0.35), sat=0.3, nstrength=0.5,
                     rough_min=0.55, streak=0.5, ao=0.5, ao_dist=0.4, mottle=0.15)
    M[PFX + "frame"] = mat_paint(PFX + "frame", (0.035, 0.035, 0.035), rough=0.4, metallic=0.5)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.05, 0.045, 0.04))
    M[PFX + "curtain"] = mat_flat(PFX + "curtain", (0.55, 0.50, 0.42))
    M[PFX + "roof"] = mat_membrane(PFX + "roof", (0.42, 0.42, 0.40))
    M[PFX + "mech"] = mat_paint(PFX + "mech", (0.50, 0.51, 0.50), rough=0.5, metallic=0.3)
    M[PFX + "rail"] = mat_paint(PFX + "rail", (0.06, 0.06, 0.06), rough=0.5, metallic=0.6)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _quad(B, m, F, s0, s1, d, z0, z1):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _window(B, F, a, b, zb, zt, rnd):
    d = 0.38                                                       # deep reveal in thick concrete
    for s_ in (a, b):
        B.poly(CON, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(CON, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(CON, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm = PFX + "frame"; t = 0.05
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.05, zb, zt)
    zm = zb + (zt - zb) * 0.68                                     # fixed upper light over operable lower sash
    B.fbox(fm, F, a, b, -d, -d + 0.05, zm - 0.03, zm + 0.03)
    B.fbox(PFX + "interior", F, a, b, -d - 0.9, -d - 0.85, zb, zt)
    if rnd.random() < 0.45:                                        # drawn curtains/blinds
        f = rnd.uniform(0.3, 0.9)
        B.fbox(PFX + "curtain", F, a + 0.05, a + 0.05 + (b - a - 0.1) * f, -d - 0.25, -d - 0.2, zb + 0.1, zt - 0.05)
    B.fbox(PFX + "frame", F, a - 0.02, b + 0.02, -0.02, 0.04, zb - 0.04, zb)     # metal drip sill


def _range(B, F, L, z0, z1, rnd, fh):
    """Upper floors: spandrel bands, fins every bay, slot windows."""
    bay = 2.0
    n = max(1, int(L // bay))
    if L < 2.2:
        _quad(B, CON, F, 0, L, 0, z0, z1); return
    m0 = (L - n * bay) / 2
    zs = []; z = z0
    while z + fh <= z1 - 0.6:
        zs.append(z); z += fh
    if not zs:
        _quad(B, CON, F, 0, L, 0, z0, z1); return
    top = zs[-1] + fh
    _quad(B, CON, F, 0, L, 0, top, z1)
    for zf in zs:
        zb, zt = zf + 0.95, zf + fh - 0.3
        _quad(B, CON, F, 0, L, 0, zf, zb); _quad(B, CON, F, 0, L, 0, zt, zf + fh)
        cur = 0.0
        for i in range(n):
            a = m0 + i * bay + 0.35; b = m0 + (i + 1) * bay - 0.35
            _quad(B, CON, F, cur, a, 0, zb, zt)
            _window(B, F, a, b, zb, zt, rnd); cur = b
        _quad(B, CON, F, cur, L, 0, zb, zt)
        B.fbox(FIN, F, -0.02, L + 0.02, 0.0, 0.16, zf - 0.08, zf + 0.22)           # floor-slab band
    for i in range(n + 1):                                                         # vertical fins
        s = m0 + i * bay
        B.fbox(FIN, F, s - 0.13, s + 0.13, 0.0, 0.55, z0, top)


def _ground(B, F, L, zt, rnd, entrance):
    """Recessed glazed ground floor behind square concrete columns."""
    rec = 2.2
    _quad(B, CON, F, 0, L, 0, zt - 0.7, zt)                                       # beam fascia
    B.poly(CON, [F.p(0, 0, zt - 0.7), F.p(L, 0, zt - 0.7), F.p(L, -rec, zt - 0.7), F.p(0, -rec, zt - 0.7)])  # soffit
    for s_ in (0, L):
        B.poly(CON, [F.p(s_, 0, 0), F.p(s_, -rec, 0), F.p(s_, -rec, zt - 0.7), F.p(s_, 0, zt - 0.7)])
    B.poly("g_plaza", [F.p(0, 0, 0.02), F.p(0, -rec, 0.02), F.p(L, -rec, 0.02), F.p(L, 0, 0.02)][::-1])
    _quad(B, "c_glass", F, 0, L, -rec, 0.3, zt - 0.7)
    _quad(B, CON, F, 0, L, -rec, 0, 0.3)
    B.fbox(PFX + "interior", F, 0, L, -rec - 3.0, -rec - 2.95, 0, zt - 0.7)
    m = max(1, int(L // 1.8))
    for i in range(m + 1):
        s = i * L / m
        B.fbox(PFX + "frame", F, s - 0.04, s + 0.04, -rec, -rec + 0.08, 0.3, zt - 0.7)
    B.fbox(PFX + "frame", F, 0, L, -rec, -rec + 0.08, 2.35, 2.42)
    n = max(1, int(L // 6.0))
    for i in range(n + 1):
        s = min(max(i * L / n, 0.3), L - 0.3)
        B.fbox(FIN, F, s - 0.3, s + 0.3, -0.6, 0.0, 0.0, zt - 0.7)
    if entrance and L > 8:
        c = L / 2
        B.fbox(PFX + "frame", F, c - 1.0, c + 1.0, -rec, -rec + 0.12, 0.0, 2.35)
        B.fbox("c_glass", F, c - 0.95, c - 0.03, -rec + 0.05, -rec + 0.14, 0.05, 2.3)
        B.fbox("c_glass", F, c + 0.03, c + 0.95, -rec + 0.05, -rec + 0.14, 0.05, 2.3)
        for sg in (-1, 1):
            B.fbox(PFX + "rail", F, c + sg * 0.15 - 0.02, c + sg * 0.15 + 0.02, -rec + 0.14, -rec + 0.2, 0.9, 1.6)


def _roof(B, P, He, Ht):
    zr = He
    sc_site.cap(B, PFX + "roof", P, [], zr)
    n = len(P)
    for i in range(n):                                                             # parapet: inner face + cap
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        B.fbox(FIN, F, 0, L, -0.35, 0.05, He, He + 1.1)
        B.fbox(FIN, F, -0.05, L + 0.05, -0.4, 0.12, He + 1.1, He + 1.25)
    # penthouses / mechanicals placed on the largest interior sites
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    rnd = random.Random(5241)
    pts = []
    for p in P:
        for t in (0.25, 0.45):
            x, y = p[0] + (cx - p[0]) * t, p[1] + (cy - p[1]) * t
            if sc_site._pip(x, y, P): pts.append((x, y))
    rnd.shuffle(pts)
    placed = []
    for k, (x, y) in enumerate(pts[:10]):
        if any(math.hypot(x - qx, y - qy) < 9 for qx, qy in placed): continue
        placed.append((x, y))
        if len(placed) <= 2:                                                       # stair/elevator penthouse up to TOP
            w = 3.5
            B.box(CON, x - w, x + w, y - 2.6, y + 2.6, zr, Ht - 0.2)
            B.box(FIN, x - w - 0.15, x + w + 0.15, y - 2.75, y + 2.75, Ht - 0.2, Ht)
            B.box("louver", x - 1.2, x + 1.2, y - 2.62, y - 2.58, zr + 2.0, zr + 3.2)
            B.box("c_door", x + 1.5, x + 2.5, y - 2.63, y - 2.6, zr, zr + 2.2)
        else:                                                                      # AHU / condenser units with fans
            B.box(PFX + "mech", x - 1.8, x + 1.8, y - 1.1, y + 1.1, zr + 0.3, zr + 1.9)
            B.box(PFX + "rail", x - 1.9, x + 1.9, y - 1.2, y + 1.2, zr, zr + 0.3)
            for sx in (-0.9, 0.9):
                B.cyl("louver", x + sx, y, 0.55, zr + 1.9, zr + 2.0, seg=16)
            B.pipe(PFX + "mech", (x + 1.8, y, zr + 0.8), (x + 3.0, y, zr + 0.8), 0.15, seg=8)


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    rnd = random.Random(524001)
    fg = 4.0; fh = 2.9
    n = len(P)
    longest = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        if L >= 5.0:
            _ground(B, F, L, fg, rnd, entrance=(i == longest or L > 25))
        else:
            _quad(B, CON, F, 0, L, 0, 0, fg)
        _range(B, F, L, fg, He, rnd, fh)
        B.fbox(FIN, F, -0.05, L + 0.05, 0.0, 0.25, He - 0.9, He + 1.25)          # deep coping fascia
    _roof(B, P, He, Ht)
