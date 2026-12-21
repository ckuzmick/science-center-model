"""328-1: Cambridge Rindge and Latin School campus, west block (Ellery St / Cambridge St / Joan Lorentz Park).
Also hosts the shared CRLS facade kit used by b_328_2.py.

Real building: CRLS = 1932-33 Rindge Technical School (Ralph Harrington Doane, limestone-faced) + 1976-77 additions by
Eduardo Catalano (Brutalist board-formed poured concrete and glass, rounded concrete stair/drum towers, a second-storey
link bridge between the blocks) + the War Memorial Recreation Center (1640 Cambridge St, three tall storeys incl. field
house and 1955 pools, gutted and renovated by HMFH 2009); whole school renovated by HMFH/Consigli 2008-11.
Modelling: the park / Broadway / Ellery sides are Catalano's concrete: deep projecting spandrel bands at each floor,
full-height concrete fins between bays, ribbon glazing in deep reveals with dark-bronze frames/mullions/hopper transoms,
a recessed ground storey behind square concrete piers (pilotis) on the long walls, solid curved concrete drums where
the footprint is rounded, plain concrete attic and parapet. The Cambridge St face of this block is the War Memorial:
red brick over a limestone base, tall field-house windows, limestone belts / cornice / coping."""
from sc_lib import *
import math, random
import sc_site
from sc_site import pane, ring, vbar, hbar

K = "b328_1_"
NRM = (0.42, 0.90)        # unit-ish direction from Broadway (SW) toward Cambridge St (NE) in model coords


def materials(M):
    if K + "conc" in M: return
    M[K + "conc"] = mat_concrete(K + "conc", (0.38, 0.36, 0.32), joint_v=0.61, joint_w=0.004, stain=0.6, speck=0.18)
    M[K + "roof"] = mat_membrane(K + "roof", (0.21, 0.21, 0.205))
    M[K + "concsoffit"] = mat_concrete(K + "concsoffit", (0.30, 0.285, 0.26), stain=0.2)
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.30, 0.13, 0.08), rough=0.85)
    M[K + "lime"] = M.get("c_lime") or mat_concrete(K + "lime", (0.60, 0.57, 0.50))
    M[K + "ashlar"] = mat_pbr(K + "ashlar", "white_plaster_02", 1.8, (0.60, 0.565, 0.49), sat=0.5, joint_u=1.22, joint_v=0.46,
                              joint_w=0.008, streak=0.45, ao=0.5, ao_dist=0.4, mottle=0.14)
    M[K + "frame"] = mat_paint(K + "frame", (0.045, 0.035, 0.028), rough=0.35, metallic=0.7, dirt=0.05)
    M[K + "mullion"] = M[K + "frame"]
    M[K + "door"] = mat_paint(K + "door", (0.05, 0.045, 0.04), rough=0.3, metallic=0.8)
    M[K + "mech"] = mat_paint(K + "mech", (0.52, 0.53, 0.52), rough=0.5, metallic=0.4, dirt=0.3)
    M[K + "rail"] = mat_paint(K + "rail", (0.22, 0.23, 0.23), rough=0.5, metallic=0.6)
    M[K + "canopy"] = mat_paint(K + "canopy", (0.62, 0.63, 0.64), rough=0.35, metallic=0.8)


def _poly(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _reveal(B, m, F, a, b, zb, zt, dd, sill_m=None):
    """Four return faces of an opening cut dd deep into the wall plane d=0."""
    B.poly(m, [F.p(a, -dd, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(a, -dd, zt)])
    B.poly(m, [F.p(b, 0, zb), F.p(b, -dd, zb), F.p(b, -dd, zt), F.p(b, 0, zt)])
    B.poly(m, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -dd, zt), F.p(a, -dd, zt)])
    B.poly(sill_m or m, [F.p(a, -dd, zb), F.p(b, -dd, zb), F.p(b, 0, zb), F.p(a, 0, zb)])


def _glaze(B, F, a, b, zb, zt, d, rnd, nv=2, transom=0.8, fw=0.07, gm="c_glass"):
    """Dark-bronze aluminium window: perimeter frame, vertical mullions, hopper transom, glass panes."""
    fr = K + "frame"
    ring(B, fr, F, a, b, zb, zt, fw, d + 0.04, d - 0.06)
    zh = zb + transom if transom else None
    for k in range(nv):
        s0 = a + fw + (b - a - 2 * fw) * k / nv; s1 = a + fw + (b - a - 2 * fw) * (k + 1) / nv
        r = rnd.random()
        if zh and zt - zb > transom + 0.6:
            pane(B, F, s0, s1, zb + fw, zh, d - 0.02, r, v0=0.0, v1=0.3, m=gm)
            pane(B, F, s0, s1, zh, zt - fw, d - 0.02, r, v0=0.3, v1=1.0, m=gm)
        else:
            pane(B, F, s0, s1, zb + fw, zt - fw, d - 0.02, r, m=gm)
    for k in range(1, nv):
        vbar(B, K + "mullion", F, a + fw + (b - a - 2 * fw) * k / nv, zb + fw, zt - fw, d + 0.03, w=0.07, dep=0.08)
    if zh and zt - zb > transom + 0.6:
        hbar(B, K + "mullion", F, a + fw, b - fw, zh, d + 0.03, w=0.07, dep=0.08)


# ---------------------------------------------------------------- Catalano concrete facade
def _conc_wall(B, F, L, cfg, rnd, pilotis, entrance=None):
    C = K + "conc"; fl = cfg["floors"]; top = cfg["top"]; He = cfg["He"]
    nb = max(1, int(round(L / cfg.get("bay", 3.3)))); bw = L / nb
    fin = 0.6; dd = 0.6
    gz = fl[1]
    s_lo, s_hi = (1.2, L - 1.2) if pilotis else (0.0, L)
    # ---- ground storey
    if pilotis:
        rec = 2.2
        _poly(B, C, F, 0, s_lo, 0, gz); _poly(B, C, F, s_hi, L, 0, gz)
        B.poly(C, [F.p(s_lo, 0, 0), F.p(s_lo, -rec, 0), F.p(s_lo, -rec, gz), F.p(s_lo, 0, gz)])
        B.poly(C, [F.p(s_hi, -rec, 0), F.p(s_hi, 0, 0), F.p(s_hi, 0, gz), F.p(s_hi, -rec, gz)])
        B.poly(K + "concsoffit", [F.p(s_lo, 0, gz), F.p(s_lo, -rec, gz), F.p(s_hi, -rec, gz), F.p(s_hi, 0, gz)])
        B.poly("g_conc", [F.p(s_lo, 0, 0.02), F.p(s_hi, 0, 0.02), F.p(s_hi, -rec, 0.02), F.p(s_lo, -rec, 0.02)])
        # storefront glazing at the recess: aluminium grid, 1.6 m modules, transom at door height
        n = max(1, int(round((s_hi - s_lo) / 1.6))); w = (s_hi - s_lo) / n; zt = gz - 0.6
        _poly(B, C, F, s_lo, s_hi, zt, gz, d=-rec)                                  # concrete fascia above glass
        for k in range(n):
            a = s_lo + k * w; b = a + w
            _glaze(B, F, a, b, 0.0, zt, -rec, rnd, nv=1, transom=2.7, fw=0.06, gm="c_cwglass")
        # base kerb under storefront
        B.fbox(K + "frame", F, s_lo, s_hi, -rec, -rec + 0.12, 0.0, 0.12)
        # square concrete piers on the facade line, one per two bays
        step = 2 * bw if nb >= 4 else bw
        s = step
        while s < L - 1.0:
            if s_lo + 0.4 < s < s_hi - 0.4:
                B.fbox(C, F, s - 0.35, s + 0.35, -0.7, 0.0, 0.0, gz)
            s += step
    else:
        # ground storey of a short / side wall: solid with deep punched windows
        _poly(B, C, F, 0, L, 0, 1.0)
        _poly(B, C, F, 0, L, gz - 1.2, gz)
        cur = 0.0
        for k in range(nb):
            a = k * bw + fin / 2 + 0.25; b = (k + 1) * bw - fin / 2 - 0.25
            if b - a < 0.8: continue
            _poly(B, C, F, cur, a, 1.0, gz - 1.2); _reveal(B, C, F, a, b, 1.0, gz - 1.2, dd)
            _glaze(B, F, a, b, 1.0, gz - 1.2, -dd, rnd); cur = b
        _poly(B, C, F, cur, L, 1.0, gz - 1.2)
    B.fbox(C, F, -0.25, L + 0.25, 0.0, 0.08, 0.0, 0.35)                              # base plinth
    # ---- upper storeys: projecting spandrel band, recessed ribbon windows between fins
    for i in range(1, len(fl)):
        z0 = fl[i]; z1 = fl[i + 1] if i + 1 < len(fl) else top
        zb = z0 + cfg["sill"]; zt = z1 - cfg["head"]
        B.fbox(C, F, -0.25, L + 0.25, 0.0, 0.28, z0 - cfg["head"], zb)                   # spandrel band (wraps corners)
        B.poly(C, [F.p(0, 0, z0 - cfg["head"]), F.p(L, 0, z0 - cfg["head"]), F.p(L, 0, zb), F.p(0, 0, zb)])
        cur = 0.0
        for k in range(nb):
            a = k * bw + fin / 2; b = (k + 1) * bw - fin / 2
            if k == 0: a = fin
            if k == nb - 1: b = L - fin
            if b - a < 0.6: continue
            _poly(B, C, F, cur, a, zb, zt); _reveal(B, C, F, a, b, zb, zt, dd)
            _glaze(B, F, a, b, zb, zt, -dd, rnd, nv=2 if b - a > 1.9 else 1)
            cur = b
        _poly(B, C, F, cur, L, zb, zt)
    # top band / attic, parapet, coping
    B.fbox(C, F, -0.25, L + 0.25, 0.0, 0.28, top - cfg["head"], He)
    B.poly(C, [F.p(0, 0, top - cfg["head"]), F.p(L, 0, top - cfg["head"]), F.p(L, 0, He), F.p(0, 0, He)])
    B.fbox(C, F, -0.25, L + 0.25, -0.35, 0.28, He, He + cfg["par"])
    B.fbox(K + "mullion", F, -0.25, L + 0.25, -0.38, 0.31, He + cfg["par"], He + cfg["par"] + 0.05)  # metal coping
    # full-height fins between bays (project past the bands): the Brutalist vertical rhythm
    for k in range(1, nb):
        s = k * bw
        B.fbox(C, F, s - fin / 2, s + fin / 2, 0.0, 0.6, gz - cfg["head"] - 0.0, He + cfg["par"] * 0.5)
    if entrance is not None:
        _entrance(B, F, entrance, gz, rnd)


def _entrance(B, F, c, gz, rnd):
    """2011 HMFH main entry: double-height glass box pushed out of the concrete, steel canopy, doors, steps."""
    a, b = c - 5.0, c + 5.0; dp = 3.0; zt = gz + 4.2
    fr = K + "frame"
    for s0, s1 in ((a, a + 0.2), (b - 0.2, b)):
        B.fbox(fr, F, s0, s1, 0.0, dp, 0.0, zt)
    B.fbox(fr, F, a, b, 0.0, dp, zt - 0.4, zt)                                        # roof slab fascia
    n = 6; w = (b - a) / n
    for k in range(n):
        s0 = a + k * w; s1 = s0 + w
        _glaze(B, F, s0, s1, 0.0, zt - 0.4, dp, rnd, nv=1, transom=2.6 if k in (2, 3) else 3.2, fw=0.06, gm="c_cwglass")
    for s0, s1, d in ((a, a + 0.01, 0), (b - 0.01, b, 0)):
        pass
    for side in (a, b):                                                               # glazed side returns
        for k in range(2):
            d0, d1 = k * dp / 2, (k + 1) * dp / 2
            B.poly("c_cwglass", [F.p(side, d0, 0.12), F.p(side, d1, 0.12), F.p(side, d1, zt - 0.4), F.p(side, d0, zt - 0.4)])
    # doors (two pairs) in the centre bays
    for s0 in (c - w + 0.15, c + 0.15):
        for j in range(2):
            x0 = s0 + j * (w - 0.3) / 2
            B.fbox(K + "door", F, x0 + 0.03, x0 + (w - 0.3) / 2 - 0.03, dp + 0.01, dp + 0.05, 0.0, 2.6)
            B.fbox(K + "rail", F, x0 + 0.2, x0 + 0.25, dp + 0.05, dp + 0.12, 0.9, 1.9)
    # cantilevered metal canopy
    B.fbox(K + "canopy", F, a - 1.5, b + 1.5, 0.0, dp + 2.5, gz - 0.1, gz + 0.35)
    # two low steps + landing across the front
    for k, (d0, h) in enumerate(((dp + 2.4, 0.15), (dp + 1.8, 0.30))):
        B.fbox("g_conc", F, a - 1.0, b + 1.0, dp, d0, 0.0, h)
    for s in (a - 0.6, b + 0.6):                                                      # handrails at step ends
        B.fbox(K + "rail", F, s - 0.03, s + 0.03, dp + 0.2, dp + 2.6, 1.0, 1.05)
        for d in (dp + 0.3, dp + 2.5):
            B.fbox(K + "rail", F, s - 0.03, s + 0.03, d - 0.03, d + 0.03, 0.0, 1.05)


def _drum(B, F, L, cfg, idx):
    """Rounded concrete drum (footprint arc): solid board-formed concrete, bands continue, narrow slot windows."""
    C = K + "conc"; fl = cfg["floors"]; top = cfg["top"]; He = cfg["He"]
    if idx % 4 == 1 and L > 0.45:
        _poly(B, C, F, 0, L, 0, fl[1] - 1.0)
        for i in range(1, len(fl)):
            z0 = fl[i]; z1 = fl[i + 1] if i + 1 < len(fl) else top
            _poly(B, C, F, 0, L, z0 - 1.0, z0 + 0.6)
            a, b = L * 0.2, L * 0.8
            _poly(B, C, F, 0, a, z0 + 0.6, z1 - 1.0); _poly(B, C, F, b, L, z0 + 0.6, z1 - 1.0)
            _reveal(B, C, F, a, b, z0 + 0.6, z1 - 1.0, 0.45)
            pane(B, F, a, b, z0 + 0.6, z1 - 1.0, -0.45, 0.5)
        _poly(B, C, F, 0, L, top - 1.0, He)
    else:
        _poly(B, C, F, 0, L, 0, He)
    for i in range(1, len(fl)):
        B.fbox(C, F, -0.05, L + 0.05, 0.0, 0.28, fl[i] - cfg["head"], fl[i] + cfg["sill"])
    B.fbox(C, F, -0.05, L + 0.05, 0.0, 0.28, top - cfg["head"], He)
    B.fbox(C, F, -0.05, L + 0.05, -0.35, 0.28, He, He + cfg["par"])
    B.fbox(K + "mullion", F, -0.05, L + 0.05, -0.38, 0.31, He + cfg["par"], He + cfg["par"] + 0.05)


# ---------------------------------------------------------------- masonry facades (War Memorial brick / Rindge limestone)
def _masonry_wall(B, F, L, cfg, rnd, mat, trim):
    fl = cfg["mfloors"]; top = cfg["mtop"]; He = cfg["He"]
    bay = cfg.get("mbay", 3.6); nb = max(1, int(round(L / bay))); bw = L / nb
    ww = min(cfg.get("mww", 1.9), bw - 0.9); dd = 0.32
    rows = []
    for i in range(len(fl)):
        z0 = fl[i]; z1 = fl[i + 1] if i + 1 < len(fl) else top
        rows.append((z0 + (1.3 if i == 0 else 0.9), z1 - 0.8))
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2): _poly(B, mat, F, 0, L, zs[j], zs[j + 1])
    if L < 2.5 or ww < 0.7:
        for zb, zt in rows: _poly(B, mat, F, 0, L, zb, zt)
    else:
        for zb, zt in rows:
            cur = 0.0
            for k in range(nb):
                c = (k + 0.5) * bw; a, b = c - ww / 2, c + ww / 2
                _poly(B, mat, F, cur, a, zb, zt); _reveal(B, mat, F, a, b, zb, zt, dd, sill_m=trim)
                nvv = 3 if ww > 1.6 else 2
                _glaze(B, F, a, b, zb, zt, -dd, rnd, nv=nvv, transom=(zt - zb) * 0.62, fw=0.06)
                B.fbox(trim, F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.14, zb)              # sill
                B.fbox(trim, F, a - 0.1, b + 0.1, 0.0, 0.05, zt, zt + 0.32)                # flat lintel
                cur = b
            _poly(B, mat, F, cur, L, zb, zt)
            # pilaster strips between window bays
            if cfg.get("pilasters"):
                for k in range(1, nb):
                    s = k * bw
                    B.fbox(mat, F, s - 0.35, s + 0.35, 0.0, 0.12, 1.2, top - 0.3)
    if L > 40 and cfg.get("portal"):                                                      # stone frontispiece + entry
        c = L / 2; z1 = fl[1] + 0.4
        B.fbox(trim, F, c - 3.4, c + 3.4, 0.0, 0.45, 0.0, z1)
        B.fbox(trim, F, c - 3.7, c + 3.7, 0.0, 0.7, z1, z1 + 0.5)                              # entablature
        for s in (c - 2.9, c + 2.3):
            B.fbox(trim, F, s, s + 0.6, 0.45, 0.75, 0.0, z1)                                     # flat pilasters
        B.fbox(K + "door", F, c - 1.5, c + 1.5, 0.46, 0.5, 0.45, 3.2)                            # bronze doors
        B.fbox(K + "frame", F, c - 1.6, c + 1.6, 0.46, 0.52, 3.2, 3.35)
        pane(B, F, c - 1.5, c + 1.5, 3.35, z1 - 0.8, 0.47, 0.3)                                  # transom light
        for k in range(3):                                                                       # granite steps
            B.fbox("g_conc", F, c - 3.0 - 0.3 * (2 - k), c + 3.0 + 0.3 * (2 - k), 0.45, 0.45 + 0.35 * (3 - k), 0.15 * k, 0.15 * (k + 1))
    B.fbox(trim, F, -0.1, L + 0.1, 0.0, 0.1, 0.0, 1.2)                                     # stone base
    for z in fl[1:]:
        B.fbox(trim, F, -0.05, L + 0.05, 0.0, 0.07, z - 0.1, z + 0.18)                     # belt course
    B.fbox(trim, F, -0.1, L + 0.1, 0.0, 0.14, top - 0.3, top)                              # architrave band
    B.fbox(trim, F, -0.2, L + 0.2, 0.0, 0.35, He - 0.35, He)                               # cornice
    B.fbox(mat, F, -0.2, L + 0.2, -0.35, 0.0, He, He + cfg["par"])                          # parapet
    B.fbox(trim, F, -0.25, L + 0.25, -0.4, 0.06, He + cfg["par"], He + cfg["par"] + 0.12)  # coping


# ---------------------------------------------------------------- whole block
def _runs(P):
    """Mark each edge as part of a curved run (several short edges in a row) or not."""
    n = len(P); Ls = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    short = [L < 2.6 for L in Ls]
    curved = [False] * n
    for i in range(n):
        if short[i] and (short[i - 1] or short[(i + 1) % n]): curved[i] = True
    return Ls, curved


def build_block(B, P, cfg):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random(cfg["seed"])
    n = len(P); Ls, curved = _runs(P)
    He = cfg["He"]
    ent = cfg.get("entrance")
    ent_edge = None
    if ent:
        best = 1e9
        for i in range(n):
            if Ls[i] < 14 or curved[i]: continue
            a, b = P[i], P[(i + 1) % n]
            F, L = Frame.between(a, b)
            s = max(6.0, min(L - 6.0, (ent[0] - a[0]) * F.t[0] + (ent[1] - a[1]) * F.t[1]))
            q = F.p(s, 0, 0); dist = math.hypot(q[0] - ent[0], q[1] - ent[1])
            if dist < best: best, ent_edge = dist, (i, s)
    ci = 0
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dn = NRM[0] * mx + NRM[1] * my
        style = cfg["style"](dn, F)
        if style == "conc" and curved[i]:
            _drum(B, F, L, cfg, ci); ci += 1
        elif style == "conc":
            _conc_wall(B, F, L, cfg, rnd, pilotis=L >= cfg.get("pil_min", 16.0),
                       entrance=ent_edge[1] if ent_edge and ent_edge[0] == i else None)
        elif style == "brick":
            _masonry_wall(B, F, L, cfg, rnd, K + "brick", K + "lime")
        else:
            _masonry_wall(B, F, L, cfg, rnd, K + "ashlar", K + "lime")
    sc_site.cap(B, K + "roof", P, [], He)
    _roof(B, P, cfg, rnd)


def _roof(B, P, cfg, rnd):
    He = cfg["He"]; Ht = cfg["Ht"]; n = len(P)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    def clear(x, y, h):
        return all(sc_site._pip(x + dx, y + dy, P) for dx in (-h, 0, h) for dy in (-h, 0, h))
    ang = cfg.get("ang", 0.0); ca, sa = math.cos(ang), math.sin(ang)
    def rbox(m, x, y, w, l, z0, z1):
        pts = [(x + ca * u - sa * v, y + sa * u + ca * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
        B.prism(m, pts, z0, z1)
    M = K + "mech"; placed = 0; tries = 0
    while placed < cfg.get("nmech", 10) and tries < 500:
        tries += 1
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        w = rnd.uniform(1.5, 4.0); l = rnd.uniform(1.2, 2.4)
        if not clear(x, y, max(w, l) + 5): continue
        h = rnd.uniform(1.6, 2.6)
        rbox(M, x, y, w, l, He, He + h)
        rbox(K + "frame", x, y, w + 0.1, l + 0.1, He, He + 0.25)
        for f in range(int(w / 1.3)):
            B.cyl(M, x + ca * (-w + 0.8 + f * 2.0), y + sa * (-w + 0.8 + f * 2.0), 0.55, He + h, He + h + 0.35, seg=16)
        placed += 1
    pl = 0; tries = 0
    while pl < cfg.get("nbulk", 3) and tries < 400:                      # concrete stair / elevator bulkheads
        tries += 1
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if not clear(x, y, 9): continue
        rbox(K + "conc", x, y, 3.0, 2.4, He, Ht + 0.2)
        rbox(K + "mullion", x, y, 3.1, 2.5, Ht + 0.2, Ht + 0.3)
        pl += 1


CFG = dict(
    seed=3281, floors=[0.0, 5.2, 9.6, 14.0, 18.4], top=22.6, sill=1.05, head=0.75, par=1.05, bay=3.3,
    mfloors=[0.0, 7.4, 14.6], mtop=21.0, mbay=4.2, mww=2.4, pil_min=18.0,
    nmech=12, nbulk=3, ang=math.radians(25),
)


def build(B, r, P, He, Ht):
    cfg = dict(CFG, He=He, Ht=Ht)
    # War Memorial (brick) on the Cambridge St frontage, Catalano concrete elsewhere
    cfg["style"] = lambda dn, F: "brick" if (dn > -122 and F.n[1] > 0.3) else "conc"
    build_block(B, P, cfg)
