"""The original (v1) generic facade helpers, kept for the per-building modules in bldg/ that were written against them
(sc_site.facade/opening/shopfront/STYLES were later rewritten with different signatures)."""
import random
from sc_lib import *
from sc_site import _h

STYLES = {   # bay, window w, window h, ground-floor h, floor h, sill
    "brick": (2.9, 1.15, 2.05, 4.2, 3.7, 0.85),
    "house": (2.2, 0.85, 1.5, 3.0, 3.0, 0.8),
    "modern": (1.6, 1.32, 1.85, 4.5, 3.8, 0.9),
    "gothic": (4.2, 1.5, 5.2, 7.5, 6.0, 1.6),
}
SHOP_ZONES = []          # (x0, x1, y0, y1): ground floors become shopfronts (Harvard Square, Mass Ave) - filled in below
LANDMARKS = {}           # BldgID -> overrides, see end of file

def opening(B, F, a, b, zb, zt, wall, detail, style):
    d = 0.2 if style != "modern" else 0.12
    for s_ in (a, b):                                                    # reveals
        B.poly(wall, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime" if style != "house" else wall, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    if style == "gothic":                                                # lancet: pointed head in a stone surround
        m_, h_ = (a + b) / 2, (b - a) * 0.75
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(m_, -d, zt + h_), F.p(a, -d, zt)])
        B.poly("c_lime", [F.p(a - 0.15, 0.03, zt), F.p(a, 0.03, zt), F.p(m_, 0.03, zt + h_), F.p(b, 0.03, zt), F.p(b + 0.15, 0.03, zt), F.p(m_, 0.03, zt + h_ + 0.25)])
        B.fbox("c_lime", F, m_ - 0.05, m_ + 0.05, -d, -d + 0.06, zb, zt + h_ * 0.8)            # mullion
        B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)
        return
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    if not detail: return
    fm = "c_trim" if style != "modern" else "alu"
    t = 0.06
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.05, zb, zt)
    if style in ("brick", "house"):                                     # double-hung sash: meeting rail + muntin
        zm = (zb + zt) / 2
        B.fbox(fm, F, a, b, -d, -d + 0.04, zm - 0.03, zm + 0.03)
        B.fbox(fm, F, (a + b) / 2 - 0.018, (a + b) / 2 + 0.018, -d, -d + 0.03, zb, zt)
        if style == "brick":
            B.fbox("c_lime", F, a - 0.08, b + 0.08, -0.02, 0.06, zb - 0.09, zb)            # stone sill
            B.fbox("c_lime", F, a - 0.12, b + 0.12, -0.01, 0.02, zt, zt + 0.28)            # flat stone lintel
        else:
            B.fbox(fm, F, a - 0.07, b + 0.07, 0.0, 0.05, zb - 0.06, zb)
            B.fbox(fm, F, a - 0.07, b + 0.07, 0.0, 0.04, zt, zt + 0.14)
            if _h((round(a, 1), zb)) < 0.5:                              # louvred shutters, painted per house
                sh = "c_shutter0" if _h(round(F.o[0], 1)) < 0.5 else "c_shutter1"
                B.fbox(sh, F, a - 0.44, a - 0.06, 0.0, 0.035, zb, zt); B.fbox(sh, F, b + 0.06, b + 0.44, 0.0, 0.035, zb, zt)

def shopfront(B, F, L, wall, rnd):
    """Harvard Square ground floor: big display glazing between brick piers, signboard and a canvas awning per bay."""
    zt = 3.6; n = max(1, int(L // 5.5)); st = L / n
    B.poly(wall, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, zt + 0.6), F.p(0, 0, zt + 0.6)])
    for i in range(n):
        a, b = i * st + 0.45, (i + 1) * st - 0.45
        B.fbox(wall, F, i * st, a, -0.3, 0.0, 0.0, zt); B.fbox(wall, F, b, (i + 1) * st, -0.3, 0.0, 0.0, zt)
        B.poly("c_glass", [F.p(a, -0.3, 0.45), F.p(b, -0.3, 0.45), F.p(b, -0.3, zt - 0.7), F.p(a, -0.3, zt - 0.7)])
        B.fbox("c_trim", F, a, b, -0.32, -0.25, 0.0, 0.45)                                      # stall riser
        B.fbox("louver", F, a, b, -0.3, -0.24, zt - 0.7, zt)                                     # signboard
        aw = "c_awn%d" % int(rnd.random() * 4)
        B.hexa(aw, [F.p(a, 0.0, zt - 0.05), F.p(b, 0.0, zt - 0.05), F.p(b, 1.3, zt - 0.75), F.p(a, 1.3, zt - 0.75),
                     F.p(a, 0.0, zt), F.p(b, 0.0, zt), F.p(b, 1.3, zt - 0.7), F.p(a, 1.3, zt - 0.7)]) if rnd.random() < 0.7 else None
        B.poly("c_lampshop", [F.p(a + 0.3, -0.5, zt - 0.72), F.p(b - 0.3, -0.5, zt - 0.72), F.p(b - 0.3, -0.9, zt - 0.72), F.p(a + 0.3, -0.9, zt - 0.72)])
    return zt + 0.6

def facade(B, F, L, He, wall, style, rnd, detail=True, z_start=0.0, entrance=False):
    bay, ww, wh, fg, fh, sill = STYLES[style]
    if L < 2.4 or He - z_start < 2.6:
        B.poly(wall, [F.p(0, 0, z_start), F.p(L, 0, z_start), F.p(L, 0, He), F.p(0, 0, He)]); return
    rows = []; z = z_start; k = 0 if z_start == 0 else 1
    while True:
        h = fg if k == 0 else fh
        if z + min(h, wh + sill + 0.3) > He - 0.2: break
        zb = z + (sill if k else max(sill, 0.7)); zt = min(zb + (wh + (0.35 if k == 0 and style not in ("house", "gothic") else 0)), z + h - 0.35, He - (1.2 if style == "gothic" else 0.4))
        if zt - zb > 0.8: rows.append((zb, zt))
        z += h; k += 1
    n = int((L - 0.9) // bay)
    if n < 1 or not rows:
        B.poly(wall, [F.p(0, 0, z_start), F.p(L, 0, z_start), F.p(L, 0, He), F.p(0, 0, He)]); return
    margin = (L - n * bay) / 2
    skip = set(i for i in range(n) if rnd.random() < (0.08 if style not in ("modern", "gothic") else 0.0))
    door = n // 2 if (entrance and z_start == 0 and style in ("brick", "house") and n >= 3) else None
    if door is not None: skip.add(door)
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2) for i in range(n) if i not in skip]
    if style == "modern": cols = [(margin + i * bay + 0.14, margin + (i + 1) * bay - 0.14) for i in range(n)]
    zs = [z_start]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):                                      # solid horizontal bands
        if zs[j + 1] > zs[j] + 1e-3: B.poly(wall, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):                                    # piers between openings
        cur = 0.0
        rc = cols
        if ri == 0 and door is not None:                                    # the door bay is solid wall in row 0; door added on top
            pass
        for (a, b) in rc:
            if a > cur + 1e-3: B.poly(wall, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            opening(B, F, a, b, zb, zt, wall, detail, style); cur = b
        if L > cur + 1e-3: B.poly(wall, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if not detail: return
    if style in ("brick", "gothic"):                                        # granite water table + stone belt courses at each floor
        B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.07, z_start, z_start + 0.65)
        zz = z_start + fg
        while zz < He - 1.0:
            B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.05, zz - 0.12, zz + 0.06); zz += fh
    elif style == "modern":
        B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.04, 0.0, 0.45)
    if door is not None:                                                    # entrance: panelled door, fanlight, stone surround, granite steps
        c = margin + door * bay + bay / 2; dw = 1.25 if style == "brick" else 0.95
        B.fbox("c_door", F, c - dw / 2, c + dw / 2, -0.04, 0.02, 0.45, 2.75)
        B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.03, 0.025, 2.78, 3.25)
        B.fbox("c_trim" if style == "house" else "c_lime", F, c - dw / 2 - 0.22, c - dw / 2, 0.0, 0.1, 0.45, 3.35)
        B.fbox("c_trim" if style == "house" else "c_lime", F, c + dw / 2, c + dw / 2 + 0.22, 0.0, 0.1, 0.45, 3.35)
        B.fbox("c_trim" if style == "house" else "c_lime", F, c - dw / 2 - 0.35, c + dw / 2 + 0.35, 0.0, 0.18, 3.3, 3.55)
        for k_ in range(3): B.fbox("g_curb", F, c - dw / 2 - 0.4, c + dw / 2 + 0.4, 0.0, 0.35 * (3 - k_), 0.15 * k_, 0.15 * (k_ + 1))

