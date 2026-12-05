import math
from algorithms.s1_framebuffer import *
from algorithms.s2_lines import bresenham_line
from algorithms.s3_circle import midpoint_circle
from algorithms.s4_ellipse import midpoint_ellipse
from algorithms.s7_scanline_fill import fill_polygon
from algorithms.s8_transforms import *

# Section 7: these vertex lists are the car polygons (in car space, centred on the origin); they are filled with convex polygon fill
BODY = [(-12, -7), (8, -7), (13, -3), (13, 3), (8, 7), (-12, 7)]
STRIPE = [(-12, -1), (11, -1), (11, 1), (-12, 1)]
CABIN = [(-6, -4), (2, -4), (5, -2), (5, 2), (2, 4), (-6, 4)]
# the spoiler is a thin light-grey wing at the rear, narrower than the body (half-height 6 < 7), so it never reads as a black block
SPOILER = [(-14, -6), (-12, -6), (-12, 6), (-14, 6)]
# Section 3: wheel centres in car space; each wheel is a filled midpoint circle of radius 2, fully inside the body (half-height 7)
WHEELS = [(7, -5), (7, 5), (-8, -5), (-8, 5)]
WHEEL_R = 2

def draw_car(fb, x, y, heading, cam, body, cabin, scale_f=1.0, shear_x=0.0,
             pre=None, ghost=False):
    # Section 8: view = translate by minus the camera (world to screen), M = translate * rotate * scale * shear (car space to screen)
    view = compose(translate(-cam[0], -cam[1]), pre or identity())
    # Section 8: translate to the car position, rotate by heading (rotation about the car centre), scale (boost grow), shear (lean on impact)
    M = compose(view, translate(x, y), rotate(heading), scale(scale_f), shear(shear_x, 0))
    if ghost:
        # Section 2: the ghost car is only an outline: Bresenham lines along the body and cabin edges (no fill, so it reads as see-through)
        for pts, c in ((BODY, body), (CABIN, cabin)):
            p = apply_all(M, pts)
            for i in range(len(p)):
                bresenham_line(fb, *p[i], *p[(i + 1) % len(p)], c)
        return
    sx, sy = apply(view, (x + 2, y + 3))
    c, s = abs(math.cos(heading)), abs(math.sin(heading))
    # Section 4: midpoint ellipse (filled) for the car shadow under the car, offset 2,3 pixels
    midpoint_ellipse(fb, sx, sy, math.hypot(12 * c, 7 * s) * scale_f, math.hypot(12 * s, 7 * c) * scale_f,
                     SHADOW, filled=True)
    # Section 7: convex polygon fill for the spoiler (light grey wing) and the body; vertices were transformed by apply_all(M, ...)
    fill_polygon(fb, apply_all(M, SPOILER), LGRAY)
    fill_polygon(fb, apply_all(M, BODY), body)
    for w in WHEELS:
        px, py = apply(M, w)
        # Section 3: midpoint circle (filled) for each wheel/tyre, position moved by matrix M; drawn on top of the body, inside its outline
        midpoint_circle(fb, px, py, WHEEL_R * scale_f, BLACK, filled=True)
    for pts, c in ((STRIPE, WHITE), (CABIN, cabin)):
        # Section 7: convex polygon fill for the stripe and cabin
        fill_polygon(fb, apply_all(M, pts), c)
    for px, py in (apply(M, (12, -3)), apply(M, (12, 3))):
        fb.put_pixel(int(round(px)), int(round(py)), YELLOW)
