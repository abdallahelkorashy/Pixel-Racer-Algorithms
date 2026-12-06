import math
from algorithms.s1_framebuffer import *
from algorithms.s2_lines import bresenham_line, dda_line
from algorithms.s3_circle import midpoint_circle
from algorithms.s7_scanline_fill import fill_polygon
from algorithms.s8_transforms import *
from game.font import draw_text, text_width

DIAL_R = 26
DIAL_C = (W - 32, H - 32)
KMH_MAX = 300.0

# Section 3 + 2 + 8: speedometer = midpoint circles (dial), Bresenham lines (ticks, needle), rotation matrix places them
def draw_speedometer(fb, speed_px):
    kmh = abs(speed_px) * 1.1
    cx, cy = DIAL_C
    # Section 3: midpoint circle for the dial (filled background, grey rim, black outer ring)
    midpoint_circle(fb, cx, cy, DIAL_R, SHADOW, filled=True)
    midpoint_circle(fb, cx, cy, DIAL_R, LGRAY)
    midpoint_circle(fb, cx, cy, DIAL_R + 1, BLACK)
    # Section 3/2: 11 tick marks around the dial; rotate() turns each tick, Bresenham draws it (long every 5th, red at the end)
    for i in range(11):
        T = compose(translate(cx, cy), rotate(math.radians(135 + 27 * i)))
        bresenham_line(fb, *apply(T, (DIAL_R - (6 if i % 5 == 0 else 3), 0)),
                       *apply(T, (DIAL_R - 1, 0)), RED if i >= 9 else WHITE)
    # Section 8: rotation matrix turns the needle by an angle proportional to the speed
    T = compose(translate(cx, cy), rotate(math.radians(135 + 270 * min(kmh / KMH_MAX, 1.0))))
    # Section 2: Bresenham draws the speedometer needle
    bresenham_line(fb, cx, cy, *apply(T, (DIAL_R - 4, 0)), YELLOW)
    # Section 2: DDA draws the short needle tail
    dda_line(fb, cx, cy, *apply(T, (-5, 0)), ORANGE)
    # Section 3: midpoint circle for the needle hub
    midpoint_circle(fb, cx, cy, 2, WHITE, filled=True)
    s = str(int(kmh))
    draw_text(fb, cx - text_width(s) // 2, cy + 9, s, WHITE)

# Section 7 + 8 + 2: boost bar = convex polygon fill (background and bar), scaling matrix sets the bar width, Bresenham draws the frame
def draw_boost_bar(fb, frac):
    x, y, w, h = 4, H - 11, 60, 7
    draw_text(fb, x, y - 8, "BOOST", ORANGE, shadow=BLACK)
    fill_polygon(fb, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], SHADOW)
    if frac > 0:
        # Section 8: scaling matrix stretches a unit square to frac*w wide; Section 7 fills it
        S = compose(translate(x, y), scale(frac * w, h))
        fill_polygon(fb, apply_all(S, [(0, 0), (1, 0), (1, 1), (0, 1)]), ORANGE)
    # Section 2: Bresenham draws the four sides of the boost bar frame
    for a, b in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)),
                 ((x + w, y + h), (x, y + h)), ((x, y + h), (x, y))):
        bresenham_line(fb, *a, *b, WHITE)

# Draws the text (pixel font, put_pixel only), the speedometer and the boost bar
def draw_hud(fb, g):
    draw_text(fb, 4, 4, "LAP %d/%d" % (min(g.laps_done + 1, g.LAPS), g.LAPS), WHITE, 1, BLACK)
    draw_text(fb, 4, 12, "SCORE %d" % g.score, YELLOW, 1, BLACK)
    draw_text(fb, 4, 20, "TIME %.1f" % g.race_time, LGRAY, 1, BLACK)
    draw_text(fb, 4, 28, "POS %d/4" % g.pos, CYAN, 1, BLACK)
    draw_speedometer(fb, g.v)
    draw_boost_bar(fb, g.boost_t / g.BOOST_TIME)
    if g.clock < 3.0 and not g.finished:
        s = "ARROWS = DRIVE"
        draw_text(fb, (W - text_width(s, 2)) // 2, 120, s, WHITE, 2, BLACK)
    if g.finished:
        for s, y, c, sc in (("FINISH!", 100, YELLOW, 3),
                            ("POS %d/4" % g.pos, 122, CYAN, 2),
                            ("SCORE %d  TIME %.1f" % (g.score, g.race_time), 138, WHITE, 1),
                            ("R = RESTART", 148, LGRAY, 1)):
            draw_text(fb, (W - text_width(s, sc)) // 2, y, s, c, sc, BLACK)
