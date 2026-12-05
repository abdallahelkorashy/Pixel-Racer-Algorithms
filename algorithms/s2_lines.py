# Section 2 - line drawing: DDA and Bresenham.
# Section 2: DDA line algorithm (step along the longer axis, add a constant float increment to x and y)
def dda_line(fb, x0, y0, x1, y1, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)))
    if steps == 0:
        fb.put_pixel(int(round(x0)), int(round(y0)), color)
        return
    xi, yi = (x1 - x0) / steps, (y1 - y0) / steps
    x, y = float(x0), float(y0)
    for _ in range(steps + 1):
        fb.put_pixel(int(round(x)), int(round(y)), color)
        x, y = x + xi, y + yi

# Section 2: Bresenham line algorithm (integer error term only, no floating point)
def bresenham_line(fb, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        fb.put_pixel(x0, y0, color)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
