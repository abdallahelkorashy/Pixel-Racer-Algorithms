# Section 3 - midpoint circle algorithm.
# Section 3: midpoint circle algorithm (decision variable d, 8-way symmetry; filled=True draws horizontal spans)
def midpoint_circle(fb, cx, cy, r, color, filled=False):
    cx, cy, r = int(round(cx)), int(round(cy)), int(round(r))
    if r <= 0:
        fb.put_pixel(cx, cy, color)
        return
    x, y, d = 0, r, 1 - r
    while x <= y:
        if filled:
            for px in range(cx - x, cx + x + 1):
                fb.put_pixel(px, cy + y, color)
                fb.put_pixel(px, cy - y, color)
            for px in range(cx - y, cx + y + 1):
                fb.put_pixel(px, cy + x, color)
                fb.put_pixel(px, cy - x, color)
        else:
            for px, py in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                fb.put_pixel(cx + px, cy + py, color)
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1
