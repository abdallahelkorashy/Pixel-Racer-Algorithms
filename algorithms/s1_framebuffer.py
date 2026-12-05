# Section 1 - framebuffer + palette; put_pixel() is the only pixel writer.
# Section 1: the 400x300 pixel grid size (the whole screen is this framebuffer)
W, H = 400, 300
BLACK, DKGREEN, GRASS, GRASS2, ROAD, ROAD2, WHITE, RED = range(8)
YELLOW, ORANGE, CYAN, BLUE, PINK, SHADOW, OIL, LGRAY = range(8, 16)
# Section 1: the retro palette, only 16 colours; a pixel stores a colour index 0-15
PALETTE = [(15, 15, 25), (0, 82, 51), (0, 135, 81), (0, 160, 95),
           (80, 80, 92), (102, 102, 115), (255, 255, 255), (255, 0, 77),
           (255, 236, 39), (255, 163, 0), (41, 173, 255), (60, 70, 200),
           (255, 119, 168), (20, 24, 30), (60, 30, 90), (194, 195, 199)]

# Section 1: the framebuffer is a flat array of W*H pixels (one byte per pixel)
class Framebuffer:
    def __init__(self, w=W, h=H, fill=0):
        self.w, self.h, self.data = w, h, bytearray([fill]) * (w * h)

    # Section 1: put_pixel(x, y, color) is the ONLY function that writes a pixel; every other algorithm calls it
    def put_pixel(self, x, y, color):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        if type(color) is not int:
            color = color(x, y)
            if color is None:
                return
        self.data[y * self.w + x] = color

    # Section 1 (support): copies rows of already-drawn pixels, used for the camera window and the mini-map layer
    def blit_rows(self, src, sx=0, sy=0, dx=0, dy=0, w=None, h=None):
        w, h = self.w if w is None else w, self.h if h is None else h
        for r in range(h):
            s, d = (sy + r) * src.w + sx, (dy + r) * self.w + dx
            self.data[d:d + w] = src.data[s:s + w]
