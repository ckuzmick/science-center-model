"""Detailed-model region: the convex hull of two circles (Science Center block + Harvard Square / river houses down to the Charles)."""
import math
C1, R1 = (0.0, 0.0), 520.0
C2, R2 = (-130.0, -600.0), 700.0
BBOX = (min(C1[0] - R1, C2[0] - R2), max(C1[0] + R1, C2[0] + R2), min(C1[1] - R1, C2[1] - R2), max(C1[1] + R1, C2[1] + R2))

def margin(x, y):
    """Signed distance inside (+) the region boundary (approximate: tapered capsule)."""
    dx, dy = C2[0] - C1[0], C2[1] - C1[1]; L2 = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((x - C1[0]) * dx + (y - C1[1]) * dy) / L2))
    px, py = C1[0] + t * dx, C1[1] + t * dy
    return (R1 + t * (R2 - R1)) - math.hypot(x - px, y - py)

def inside(x, y, pad=0.0):
    return margin(x, y) > pad

def outline(n=160):
    """CCW polygon of the region boundary (convex hull of both circles)."""
    pts = [(C1[0] + R1 * math.cos(2 * math.pi * i / n), C1[1] + R1 * math.sin(2 * math.pi * i / n)) for i in range(n)] + \
          [(C2[0] + R2 * math.cos(2 * math.pi * i / n), C2[1] + R2 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    pts = sorted(set(pts))
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]
