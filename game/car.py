import math
from algorithms.s1_framebuffer import *
from algorithms.s3_circle import midpoint_circle
from algorithms.s4_ellipse import midpoint_ellipse
from algorithms.s7_scanline_fill import fill_polygon
from algorithms.s8_transforms import *

# Section 7: these vertex lists are the car polygons (in car space, centred on the origin); they are filled with convex polygon fill
BODY = [(-12, -6), (8, -6), (13, -3), (13, 3), (8, 6), (-12, 6)]
STRIPE = [(-12, -1), (11, -1), (11, 1), (-12, 1)]
CABIN = [(-6, -4), (2, -4), (5, -2), (5, 2), (2, 4), (-6, 4)]
SPOILER = [(-14, -7), (-11, -7), (-11, 7), (-14, 7)]
# Section 3: wheel centres in car space; each wheel is a filled midpoint circle
WHEELS = [(7, -7), (7, 7), (-8, -7), (-8, 7)]

# Ghost car colour: draws every other pixel (checker pattern) so the car looks see-through
dither = lambda c: lambda x, y: c if (x + y) & 1 else None

def draw_car(fb, x, y, heading, cam, body, cabin, scale_f=1.0, shear_x=0.0,
             pre=None, ghost=False):
    # Section 8: view = translate by minus the camera (world to screen), M = translate * rotate * scale * shear (car space to screen)
    view = compose(translate(-cam[0], -cam[1]), pre or identity())
    # Section 8: translate to the car position, rotate by heading (rotation about the car centre), scale (boost grow), shear (lean on impact)
    M = compose(view, translate(x, y), rotate(heading), scale(scale_f), shear(shear_x, 0))
    col = dither if ghost else (lambda c: c)
    if not ghost:
        sx, sy = apply(view, (x + 3, y + 4))
        c, s = abs(math.cos(heading)), abs(math.sin(heading))
        # Section 4: midpoint ellipse (filled) for the car shadow under the car, offset 3,4 pixels
        midpoint_ellipse(fb, sx, sy, (14 * c + 8 * s) * scale_f, (14 * s + 8 * c) * scale_f,
                         SHADOW, filled=True)
    for w in WHEELS:
        px, py = apply(M, w)
        # Section 3: midpoint circle (filled) for each wheel/tyre, position moved by matrix M
        midpoint_circle(fb, px, py, 3 * scale_f, col(BLACK), filled=True)
        if not ghost:
            fb.put_pixel(int(round(px)), int(round(py)), LGRAY)
    for pts, c in ((SPOILER, BLACK), (BODY, body), (STRIPE, WHITE), (CABIN, cabin)):
        # Section 7: convex polygon fill for spoiler, body, stripe and cabin; vertices were transformed by apply_all(M, ...)
        fill_polygon(fb, apply_all(M, pts), col(c))
    if not ghost:
        for px, py in (apply(M, (12, -3)), apply(M, (12, 3))):
            fb.put_pixel(int(round(px)), int(round(py)), YELLOW)
