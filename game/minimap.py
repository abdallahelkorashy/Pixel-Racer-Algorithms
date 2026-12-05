from algorithms.s1_framebuffer import *
from algorithms.s2_lines import bresenham_line, dda_line
from algorithms.s3_circle import midpoint_circle
from algorithms.s7_scanline_fill import fill_polygon
from algorithms.s8_transforms import *
from game.track import *

# Mini-map: the same algorithms run on the world at scale 0.125 (Section 8 scaling matrix)
SCALE = 0.125
MW, MH = int(WORLD_W * SCALE), int(WORLD_H * SCALE)
# Section 8: scaling matrix 0.125 applied to every world coordinate for the mini-map
M = scale(SCALE, SCALE)

def build_minimap_layer():
    fb = Framebuffer(MW, MH, SHADOW)
    # Section 7: convex polygon fill for the mini-map ground (scaled polygon)
    fill_polygon(fb, apply_all(M, [(0, 0), (WORLD_W, 0), (WORLD_W, WORLD_H), (0, WORLD_H)]), DKGREEN)
    # Section 7: convex polygon fill for the mini-map road (outer oval), inner oval filled with ground colour
    fill_polygon(fb, apply_all(M, ellipse_points(CX, CY, OUT[0], OUT[1], 96)), ROAD2)
    fill_polygon(fb, apply_all(M, ellipse_points(CX, CY, INN[0], INN[1], 96)), DKGREEN)
    # Section 2: Bresenham for the start/finish line on the mini-map
    bresenham_line(fb, *apply(M, (CX, START_Y0)), *apply(M, (CX, START_Y1)), WHITE)
    return fb

def draw_minimap(fb, layer, game, x0, y0):
    fb.blit_rows(layer, 0, 0, x0, y0, MW, MH)
    T = compose(translate(x0, y0), M)
    cx, cy = game.cam
    cs = apply_all(T, [(cx, cy), (cx + W, cy), (cx + W, cy + H), (cx, cy + H)])
    # Section 2: DDA lines draw the cyan rectangle showing what the camera sees
    for i in range(4):
        dda_line(fb, *cs[i], *cs[(i + 1) % 4], CYAN)
    # Section 3: midpoint circle (filled) for rival dots (red) and the player dot (yellow, blinking)
    for r in game.rivals:
        midpoint_circle(fb, *apply(T, (r["x"], r["y"])), 1, RED, filled=True)
    midpoint_circle(fb, *apply(T, (game.x, game.y)), 2,
                    YELLOW if int(game.clock * 6) % 2 == 0 else WHITE, filled=True)
    # Section 2: Bresenham for the mini-map border
    x1, y1 = x0 + MW - 1, y0 + MH - 1
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                 ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        bresenham_line(fb, *a, *b, WHITE)
