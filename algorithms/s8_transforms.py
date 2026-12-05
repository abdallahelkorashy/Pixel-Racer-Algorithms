# Section 8 - 2D transformations as 3x3 homogeneous matrices.
import math

# Section 8: every transform is a 3x3 homogeneous matrix (identity = no change)
IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

def identity():
    return IDENTITY

# Section 8: translation matrix (move by tx, ty)
def translate(tx, ty):
    return ((1, 0, tx), (0, 1, ty), (0, 0, 1))

# Section 8: scaling matrix (sx, sy; sy defaults to sx)
def scale(sx, sy=None):
    return ((sx, 0, 0), (0, sx if sy is None else sy, 0), (0, 0, 1))

# Section 8: rotation matrix (angle theta in radians, about the origin)
def rotate(theta):
    c, s = math.cos(theta), math.sin(theta)
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))

# Section 8: shearing matrix (shx slants x by y, shy slants y by x)
def shear(shx=0.0, shy=0.0):
    return ((1, shx, 0), (shy, 1, 0), (0, 0, 1))

# Section 8: reflection matrix (mirror x, i.e. flip across the y axis)
def reflect_y_axis():
    return ((-1, 0, 0), (0, 1, 0), (0, 0, 1))

# Section 8: 3x3 matrix multiplication (used to combine transforms)
def matmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3))
                 for i in range(3))

# Section 8: composite transform = product of matrices, applied right to left (e.g. translate * rotate rotates first)
def compose(*mats):
    m = IDENTITY
    for x in mats:
        m = matmul(m, x)
    return m

# Section 8: reflection about any vertical line x = x0 (translate to origin, reflect, translate back)
def reflect_about_vertical_line(x0):
    return compose(translate(x0, 0), reflect_y_axis(), translate(-x0, 0))

# Section 8: apply a matrix to one point (x, y)
def apply(m, p):
    x, y = p
    return (m[0][0] * x + m[0][1] * y + m[0][2],
            m[1][0] * x + m[1][1] * y + m[1][2])

# Section 8: apply a matrix to every vertex of a polygon
def apply_all(m, pts):
    return [apply(m, p) for p in pts]

# Section 8: shearing applied to the whole screen, each row is shifted by an amount proportional to its y (screen shake on impact)
def shear_framebuffer(fb, k):
    w, h = fb.w, fb.h
    for y in range(h):
        s = max(1 - w, min(w - 1, int(round(k * (y - h / 2)))))
        if s:
            row = fb.data[y * w:(y + 1) * w]
            fb.data[y * w:(y + 1) * w] = (bytes([row[0]]) * s + row[:w - s] if s > 0
                                          else row[-s:] + bytes([row[-1]]) * -s)
