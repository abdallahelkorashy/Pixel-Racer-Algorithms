import math
from algorithms.s1_framebuffer import *
from algorithms.s2_lines import bresenham_line
from algorithms.s3_circle import midpoint_circle
from algorithms.s4_ellipse import midpoint_ellipse
from algorithms.s7_scanline_fill import fill_polygon

WORLD_W, WORLD_H = 640, 480
CX, CY = 320, 240
OUT = (295, 215)      # outer road radii
INN = (185, 105)      # inner road radii
MID = (240, 160)      # centre line radii
LANE = 45
START_Y0, START_Y1 = CY + INN[1], CY + OUT[1]

# Section 4 support: sample points on an ellipse (used as polygon vertices for the oval road fill)
def ellipse_points(cx, cy, rx, ry, n):
    return [(cx + rx * math.cos(2 * math.pi * i / n),
             cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]

def track_point(t, off=0.0):
    a, b = MID[0] + off * LANE, MID[1] + off * LANE
    return CX + a * math.cos(t), CY + b * math.sin(t)

def track_heading(t, off=0.0):
    a, b = MID[0] + off * LANE, MID[1] + off * LANE
    return math.atan2(-b * math.cos(t), a * math.sin(t))

on_road = lambda x, y: (((x - CX) / OUT[0]) ** 2 + ((y - CY) / OUT[1]) ** 2 <= 1
                        and ((x - CX) / INN[0]) ** 2 + ((y - CY) / INN[1]) ** 2 > 1)
grass_color = lambda x, y: GRASS if (y // 12) % 2 == 0 else GRASS2
road_color = lambda x, y: ROAD2 if (x * 7 + y * 13) % 17 == 0 else ROAD

def curb_color(x, y):
    seg = int((math.atan2(y - CY, x - CX) + math.pi) / (2 * math.pi) * 72)
    return RED if seg % 2 == 0 else WHITE

# Draws the whole static world once (640x480) using the algorithms; the camera later copies a 400x300 window
def build_world_layer():
    fb = Framebuffer(WORLD_W, WORLD_H, GRASS)
    # Section 7: convex polygon fill for the grass over the whole world (striped colour from grass_color)
    fill_polygon(fb, [(0, 0), (WORLD_W, 0), (WORLD_W, WORLD_H), (0, WORLD_H)], grass_color)
    # Section 7: convex polygon fill for the road (outer oval polygon), then the inner oval is filled with grass
    fill_polygon(fb, ellipse_points(CX, CY, *OUT, 160), road_color)
    fill_polygon(fb, ellipse_points(CX, CY, *INN, 160), grass_color)
    # Section 4: midpoint ellipse for the oval track corners/edges, drawn 2 pixels thick with red/white curb colours
    for d in (0, 1):
        midpoint_ellipse(fb, CX, CY, OUT[0] - d, OUT[1] - d, curb_color)
        midpoint_ellipse(fb, CX, CY, INN[0] + d, INN[1] + d, curb_color)
    # Section 2: Bresenham for the dashed centre line (short segments between every second pair of oval points)
    pts = ellipse_points(CX, CY, MID[0], MID[1], 120)
    for i in range(0, 120, 2):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 120]
        bresenham_line(fb, x0, y0, x1, y1, WHITE)
        bresenham_line(fb, x0 + 1, y0, x1 + 1, y1, WHITE)
    # Section 2: Bresenham horizontal lines draw the black/white checkered start/finish line
    for j in range((START_Y1 - START_Y0 - 2) // 4):
        for i in range(2):
            col = WHITE if (i + j) % 2 == 0 else BLACK
            for k in range(4):
                y = START_Y0 + 2 + j * 4 + k
                bresenham_line(fb, CX - 4 + i * 4, y, CX - 1 + i * 4, y, col)
    # Section 4: midpoint ellipse for the pond in the infield (filled, outline, highlight)
    midpoint_ellipse(fb, CX, CY, 62, 26, BLUE, filled=True)
    midpoint_ellipse(fb, CX, CY, 62, 26, CYAN)
    midpoint_ellipse(fb, CX - 16, CY - 7, 18, 5, CYAN, filled=True)
    # Section 3: midpoint circle (filled) for the round bushes in the corners
    for bx, by in ((45, 45), (75, 35), (595, 45), (565, 35),
                   (45, 435), (75, 445), (595, 435), (565, 445)):
        midpoint_circle(fb, bx, by, 11, DKGREEN, filled=True)
        midpoint_circle(fb, bx - 2, by - 2, 7, GRASS, filled=True)
        midpoint_circle(fb, bx - 4, by - 4, 3, GRASS2, filled=True)
    # Section 2: Bresenham lines (3 pixels thick, red/white pattern) draw the outer wall around the world
    wall = lambda x, y: RED if (x // 8 + y // 8) % 2 == 0 else WHITE
    for d in range(3):
        for a, b in (((0, d), (WORLD_W - 1, d)),
                     ((0, WORLD_H - 1 - d), (WORLD_W - 1, WORLD_H - 1 - d)),
                     ((d, 0), (d, WORLD_H - 1)),
                     ((WORLD_W - 1 - d, 0), (WORLD_W - 1 - d, WORLD_H - 1))):
            bresenham_line(fb, *a, *b, wall)
    return fb
