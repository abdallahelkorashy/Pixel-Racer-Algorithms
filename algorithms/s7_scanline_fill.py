# Section 7 - convex polygon fill (done scan-line style).
import math

# Section 7: convex polygon fill, scan-line style: each scan line crosses a convex polygon exactly twice, so fill from the smaller x to the larger x
# (the code sorts the crossings and fills between each pair, which gives the same result)
def fill_polygon(fb, points, color):
    n = len(points)
    if n < 3:
        return
    edges = []
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        if y0 == y1:
            continue
        if y0 > y1:
            x0, y0, x1, y1 = x1, y1, x0, y0
        edges.append((y0, y1, x0, (x1 - x0) / (y1 - y0)))
    if not edges:
        return
    y_min = max(0, int(math.floor(min(e[0] for e in edges))))
    y_max = min(fb.h - 1, int(math.ceil(max(e[1] for e in edges))))
    for y in range(y_min, y_max + 1):
        yc = y + 0.5
        xs = sorted(x0 + (yc - ya) * s for ya, yb, x0, s in edges if ya <= yc < yb)
        for i in range(0, len(xs) - 1, 2):
            xa = int(math.ceil(xs[i] - 0.5))
            xb = int(math.ceil(xs[i + 1] - 0.5)) - 1
            for x in range(max(xa, 0), min(xb, fb.w - 1) + 1):
                fb.put_pixel(x, y, color)
