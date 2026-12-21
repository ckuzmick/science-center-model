"""437-13: The Charles Hotel / Charles Square (1 Bennett St, Cambridge; 1985) - red-brick mixed-use block
wrapping the courtyard between Bennett St, Eliot St and University Rd. Four-storey brick perimeter wings with
punched, deep-set windows (cast-stone sills and flat lintels, dark bronze frames with mullion + transom),
cast-stone belt course over a tall ground storey with shop/lobby glazing, brick corbelled cornice and parapet
with stone coping, flat membrane roofs with mechanicals, and the taller hotel block rising to ~44 m."""
from sc_lib import *
import sc_site
import math

PFX = "b437_13_"
BR = "c_brick1"
ST = PFX + "stone"


def materials(M):
    M[ST] = mat_paint(ST, (0.62, 0.58, 0.50), rough=0.75, dirt=0.3)
    M[PFX + "frame"] = mat_paint(PFX + "frame", (0.075, 0.065, 0.055), rough=0.35, metallic=0.6, dirt=0.1)
    M[PFX + "mull"] = mat_paint(PFX + "mull", (0.075, 0.065, 0.055), rough=0.35, metallic=0.6, dirt=0.1)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.05, 0.045, 0.04))
    M[PFX + "lobby"] = mat_flat(PFX + "lobby", (0.55, 0.45, 0.32), 0.7, emission=0.5)
    M[PFX + "roof"] = mat_membrane(PFX + "roof", (0.42, 0.42, 0.41))
    M[PFX + "mech"] = mat_paint(PFX + "mech", (0.52, 0.53, 0.52), rough=0.5, metallic=0.4)
    M[PFX + "awning"] = mat_paint(PFX + "awning", (0.10, 0.16, 0.12), rough=0.8)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _wq(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _window(B, F, a, b, zb, zt, d=0.22, back=PFX + "interior", transom=True, sill=True):
    for s_ in (a, b):                                                   # brick reveals
        B.poly(BR, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(BR, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(ST, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    _wq(B, "c_glass", F, a, b, zb, zt, -d)
    B.fbox(back, F, a, b, -d - 0.9, -d - 0.85, zb, zt)
    fm = PFX + "frame"; t = 0.07; dd = -d + 0.07
    B.fbox(fm, F, a, b, -d, dd, zb, zb + t); B.fbox(fm, F, a, b, -d, dd, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, dd, zb, zt); B.fbox(fm, F, b - t, b, -d, dd, zb, zt)
    mm = PFX + "mull"
    if b - a > 1.1:
        s = 0.5 * (a + b); B.fbox(mm, F, s - 0.035, s + 0.035, -d, dd + 0.02, zb, zt)
    if transom and zt - zb > 1.6:
        z = zt - 0.45; B.fbox(mm, F, a, b, -d, dd + 0.02, z - 0.03, z + 0.03)
    if sill:
        B.fbox(ST, F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.12, zb)                 # cast-stone sill
        B.fbox(ST, F, a - 0.12, b + 0.12, -0.01, 0.03, zt, zt + 0.28)                 # flat lintel


def _band(B, F, L, z0, z1, cols, m=BR):
    """Wall strip z0..z1 with openings cols[(a,b)] spanning the full strip height."""
    cur = 0.0
    for a, b in cols:
        _wq(B, m, F, cur, a, z0, z1); cur = b
    _wq(B, m, F, cur, L, z0, z1)


def _bays(L, bay=3.3, w=1.5, margin=0.9):
    if L < 2 * margin + w: return []
    n = max(1, int((L - 2 * margin) // bay))
    sp = (L - 2 * margin) / n
    return [(margin + sp * (k + 0.5) - w / 2, margin + sp * (k + 0.5) + w / 2) for k in range(n)]


def _facade(B, F, L, zg, levels, top, ground=True, rnd=0):
    """Brick wall from 0 to top with ground storey zg and upper floor lines `levels`."""
    # ground storey
    if ground and L > 6:
        gc = _bays(L, bay=4.2, w=2.8, margin=1.0)
        if not gc:
            _wq(B, BR, F, 0, L, 0, zg)
        else:
            zt = zg - 0.9
            _wq(B, BR, F, 0, L, 0, 0.35); _wq(B, BR, F, 0, L, zt, zg)
            _band(B, F, L, 0.35, zt, gc)
            for i, (a, b) in enumerate(gc):
                lob = (i % 3 == 1)
                _window(B, F, a, b, 0.35, zt, d=0.35, back=PFX + ("lobby" if lob else "interior"), sill=False)
                if lob and L > 18:
                    B.fbox(PFX + "awning", F, a - 0.2, b + 0.2, 0.0, 1.1, zt + 0.05, zt + 0.12)
            B.fbox(ST, F, 0, L, 0, 0.05, 0, 0.35)                                     # granite base
    else:
        _wq(B, BR, F, 0, L, 0, zg)
    B.fbox(ST, F, 0, L, 0, 0.12, zg - 0.05, zg + 0.35)                                 # belt course
    # upper floors
    cols = _bays(L)
    for z0, z1 in zip(levels[:-1], levels[1:]):
        zb, zt = z0 + 0.85, z1 - 0.55
        if not cols:
            _wq(B, BR, F, 0, L, z0, z1); continue
        _wq(B, BR, F, 0, L, z0, zb); _wq(B, BR, F, 0, L, zt, z1)
        _band(B, F, L, zb, zt, cols)
        for a, b in cols: _window(B, F, a, b, zb, zt)
    _wq(B, BR, F, 0, L, levels[-1], top)
    # corbelled cornice + parapet coping
    B.fbox(BR, F, 0, L, 0, 0.10, top - 1.5, top - 1.3)
    B.fbox(BR, F, 0, L, 0, 0.20, top - 1.3, top - 1.1)
    B.fbox(ST, F, 0, L, 0, 0.30, top - 1.1, top - 0.95)
    B.fbox(ST, F, -0.35, L, -0.35, 0.08, top, top + 0.12)                             # coping


def _roof(B, P, z, top):
    m = PFX + "roof"
    B.poly(m, [(p[0], p[1], z) for p in P])
    n = len(P)
    for i in range(n):                                                                  # parapet inner face
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.05: _wq(B, BR, F, 0, L, z, top, -0.35)


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.5))
    n = len(P)
    zg = 4.6
    top = He
    nf = max(1, int(round((He - 1.4 - zg) / 3.2)))
    levels = [zg + k * (He - 1.4 - zg) / nf for k in range(nf + 1)]
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        lv = levels
        _facade(B, F, L, zg, lv, top, ground=L > 8, rnd=i)
    _roof(B, P, top - 0.9, top)
    # rooftop mechanicals on the wings
    for (x, y, w, h) in [(-590, -548, 5, 3), (-560, -522, 4, 3), (-540, -560, 3.5, 2.5), (-575, -595, 4, 3)]:
        if sc_site._pip(x, y, P):
            B.box(PFX + "mech", x - w / 2, x + w / 2, y - h / 2, y + h / 2, top - 0.9, top + 1.6)
            B.box(PFX + "mech", x - w / 2 + 0.3, x + w / 2 - 0.3, y - h / 2 + 0.3, y + h / 2 - 0.3, top + 1.6, top + 1.9)
    # ---------------- taller hotel block over the south wing
    cx, cy, w, h, ang = -548.0, -601.0, 28.0, 11.0, math.radians(-10.0)
    ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
    T = [(cx + ux * s + vx * q, cy + uy * s + vy * q) for s, q in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    tt = max(Ht - 3.5, top + 10)
    tl = [top]
    while tl[-1] + 3.1 < tt - 1.0: tl.append(tl[-1] + 3.1)
    tl.append(tt - 1.4)
    for i in range(4):
        F, L = Frame.between(T[i], T[(i + 1) % 4])
        cols = _bays(L, bay=3.1, w=1.4, margin=0.8)
        _wq(B, BR, F, 0, L, top - 0.9, top)
        for z0, z1 in zip(tl[:-1], tl[1:]):
            zb, zt = z0 + 0.8, z1 - 0.5
            _wq(B, BR, F, 0, L, z0, zb); _wq(B, BR, F, 0, L, zt, z1)
            _band(B, F, L, zb, zt, cols)
            for a, b in cols: _window(B, F, a, b, zb, zt)
        B.fbox(ST, F, 0, L, 0, 0.12, top + 0.0, top + 0.35)
        _wq(B, BR, F, 0, L, tl[-1], tt)
        B.fbox(BR, F, 0, L, 0, 0.12, tt - 1.3, tt - 1.1)
        B.fbox(ST, F, 0, L, 0, 0.28, tt - 1.1, tt - 0.95)
        B.fbox(ST, F, -0.35, L, -0.35, 0.08, tt, tt + 0.12)
    _roof(B, T, tt - 0.9, tt)
    # elevator / mechanical penthouse to the recorded top
    s0, s1, q0, q1 = -6.0, 6.0, -3.5, 3.5
    PH = [(cx + ux * s + vx * q, cy + uy * s + vy * q) for s, q in ((s0, q0), (s1, q0), (s1, q1), (s0, q1))]
    B.prism(BR, PH, tt - 0.9, Ht - 0.15, cap_m=PFX + "roof")
    B.prism(ST, PH, Ht - 0.15, Ht, cap_m=ST)
    for k in range(3):
        s = -9.5 + k * 1.6
        B.box(PFX + "mech", cx + ux * s - 0.6, cx + ux * s + 0.6, cy + uy * s - 0.6, cy + uy * s + 0.6, tt - 0.9, tt + 1.2)
