# Section 4 - midpoint ellipse algorithm (two regions).
# Section 4: midpoint ellipse algorithm (region 1 where slope < 1, region 2 where slope >= 1, 4-way symmetry)
def midpoint_ellipse(fb, cx, cy, rx, ry, color, filled=False):
    cx, cy = int(round(cx)), int(round(cy))
    rx, ry = max(1, int(round(rx))), max(1, int(round(ry)))

    def plot4(x, y):
        if filled:
            for px in range(cx - x, cx + x + 1):
                fb.put_pixel(px, cy + y, color)
                fb.put_pixel(px, cy - y, color)
        else:
            for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                fb.put_pixel(cx + sx * x, cy + sy * y, color)

    # Section 4: region 1 starts here (loop runs while dx < dy), region 2 follows after it
    rx2, ry2 = rx * rx, ry * ry
    x, y, dx, dy = 0, ry, 0, 2 * rx * rx * ry
    d1 = ry2 - rx2 * ry + 0.25 * rx2
    while dx < dy:
        plot4(x, y)
        x, dx = x + 1, dx + 2 * ry2
        if d1 < 0:
            d1 += dx + ry2
        else:
            y, dy = y - 1, dy - 2 * rx2
            d1 += dx - dy + ry2
    # Section 4: region 2 starts here (loop runs until y < 0)
    d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        plot4(x, y)
        y, dy = y - 1, dy - 2 * rx2
        if d2 > 0:
            d2 += rx2 - dy
        else:
            x, dx = x + 1, dx + 2 * ry2
            d2 += dx - dy + rx2
