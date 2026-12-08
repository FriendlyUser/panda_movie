"""The Free Snacks look: an igloo parlour and two penguins, drawn as flat comic shapes.

Everything is drawn in a canonical 1920x1080 design space and scaled by `k`, the number
of canvas pixels one canonical unit is worth, so the same picture can be rendered at any
size. Nothing here remembers the frame before: the same poses always draw the same
pixels, so a frame can be rendered alone, or the frames in any order.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

try:                                      # run from film/, as film/make.py does
    from kit import fx
except ImportError:                       # imported as film.snacks.draw from the repo root
    from film.kit import fx

BASE_W, BASE_H = 1920, 1080
SUPERSAMPLE = 2
INK = (40, 43, 52, 255)
LINE_W = 4.5
WHITE = (255, 255, 255, 255)

_FONTS = {}
_BG_CACHE = {}


# ---------------------------------------------------------------- small helpers

def _lw(k, scale=1.0):
    """The canonical line width, in canvas pixels, never thinner than 2."""
    return max(2, int(round(LINE_W * k * scale)))


def _c(color, a=255):
    """A palette colour (r, g, b), with an alpha."""
    return tuple(color) + (a,) if len(color) == 3 else tuple(color)


def _xy(points, k):
    return [(float(x) * k, float(y) * k) for x, y in points]


def _poly(draw, points, k, fill=None, outline=INK, width=None):
    pts = _xy(points, k)
    if len(pts) < 2:
        return
    if fill is not None:
        draw.polygon(pts, fill=fill)
    if outline is not None:
        draw.line(pts + [pts[0]], fill=outline, width=_lw(k) if width is None else width, joint="curve")


def _line(draw, points, k, fill=INK, width=None):
    pts = _xy(points, k)
    if len(pts) < 2:
        return
    draw.line(pts, fill=fill, width=_lw(k) if width is None else width, joint="curve")


def _ellipse(draw, k, cx, cy, rx, ry, fill=None, outline=None, width=None):
    box = [(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k]
    if outline is None:
        draw.ellipse(box, fill=fill)
    else:
        draw.ellipse(box, fill=fill, outline=outline, width=_lw(k) if width is None else width)


def _layer(canvas):
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    return lay, ImageDraw.Draw(lay)


def _merge(canvas, lay):
    canvas.alpha_composite(lay)


def _soft_poly(canvas, pts_px, fill, blur):
    """A translucent shape, blurred on a small tile only, then laid in place.

    (Blurring the whole canvas for a cheek or a contact shadow was most of a frame's time.)
    """
    p = np.asarray(pts_px, float)
    if len(p) < 3:
        return
    lo, hi = p.min(axis=0) - blur - 2, p.max(axis=0) + blur + 2
    x0, y0 = max(0, int(lo[0])), max(0, int(lo[1]))
    x1, y1 = min(canvas.width, int(hi[0])), min(canvas.height, int(hi[1]))
    if x1 <= x0 or y1 <= y0:
        return
    tile = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    ImageDraw.Draw(tile).polygon([(x - x0, y - y0) for x, y in p], fill=fill)
    canvas.alpha_composite(tile.filter(ImageFilter.GaussianBlur(blur)), (x0, y0))


def spline_poly(points, samples_per_seg=14, closed=True):
    """Sample a smooth Catmull-Rom spline through `points` (n, 2), as numpy.

    Closed by default, so a handful of key points becomes one organic comic curve:
    a penguin's body, a heart-shaped face, a pillow, a flipper, a rug.
    """
    p = np.asarray(points, dtype=np.float64)
    n = len(p)
    if n < 3:
        return p
    if closed:
        ext = np.vstack([p[-1], p, p[0], p[1]])
        segs = n
    else:
        ext = np.vstack([p[0], p, p[-1]])
        segs = n - 1
    t = np.linspace(0.0, 1.0, samples_per_seg, endpoint=False)[:, None]
    t2, t3 = t * t, t * t * t
    out = []
    for i in range(segs):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t
                         + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                         + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(out[0][:1] if closed else p[-1][None, :])
    return np.vstack(out)


def ease_back_out(u, s=1.70158):
    """Elastic comic pop-in: overshoots a little past 1, then settles."""
    u = min(1.0, max(0.0, float(u)))
    return 1.0 + (s + 1.0) * (u - 1.0) ** 3 + s * (u - 1.0) ** 2


def _ellipse_pts(cx, cy, rx, ry, n=24, phase=0.0):
    a = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False) + phase
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], axis=1)


def _smooth_ellipse(draw, k, cx, cy, rx, ry, fill=None, outline=INK, width=None, n=12, samples=8):
    pts = spline_poly(_ellipse_pts(cx, cy, rx, ry, n), samples, closed=True)
    _poly(draw, pts, k, fill=fill, outline=outline, width=width)
    return pts


def _gradient(canvas, k, top, bottom, y0, y1, mask=None):
    """A soft vertical band of colour, from `top` at y0 to `bottom` at y1."""
    W, H = canvas.size
    arr = np.empty((H, W, 4), np.uint8)
    ys = np.arange(H, dtype=np.float64)
    u = np.clip((ys - y0 * k) / max(1e-9, (y1 - y0) * k), 0.0, 1.0)
    for ch in range(3):
        arr[:, :, ch] = (top[ch] + (bottom[ch] - top[ch]) * u).astype(np.uint8)[:, None]
    arr[:, :, 3] = 255
    canvas.paste(Image.fromarray(arr, "RGBA"), (0, 0), mask)


def _limb(start, end, ctrl, w0, w1, n=12):
    """A tapered flipper along a quadratic curve: wide at the shoulder, round and soft at the tip."""
    t = np.linspace(0.0, 1.0, n)[:, None]
    p0, p1, p2 = (np.asarray(v, np.float64) for v in (start, ctrl, end))
    centre = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
    d = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    normal = np.stack([-d[:, 1], d[:, 0]], axis=1)
    width = (w0 * (1 - t[:, 0]) + w1 * t[:, 0])[:, None]
    left = centre + normal * width
    right = centre - normal * width
    # the distal cap: a semicircle round `end` at the tip's radius, so the flipper ends round
    tip_n, tip_d = normal[-1], d[-1]
    cap = [p2 + w1 * (math.cos(a) * tip_n + math.sin(a) * tip_d) for a in np.linspace(0.0, math.pi, max(5, n // 2))]
    return np.vstack([left, np.array(cap), right[::-1]])


def _font(size):
    size = max(8, int(round(size)))
    if size in _FONTS:
        return _FONTS[size]
    font = None
    for name in ("calibrib.ttf", "trebucbd.ttf", "segoeuib.ttf", "arialbd.ttf"):
        for folder in (r"C:/Windows/Fonts", "/usr/share/fonts/truetype/msttcorefonts", "/Library/Fonts"):
            path = os.path.join(folder, name)
            if os.path.exists(path):
                try:
                    font = ImageFont.truetype(path, size)
                    break
                except OSError:
                    pass
        if font is not None:
            break
    if font is None:
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:
            font = ImageFont.load_default()
    _FONTS[size] = font
    return font


def _stadium(w, h, n=64):
    """The outline of a rounded pill `w` by `h`, as a dense polyline in pixels."""
    r = h / 2.0
    half = max(0.0, w / 2.0 - r)
    pts = []
    for a in np.linspace(-math.pi / 2, math.pi / 2, n, endpoint=False):
        pts.append((half + r * math.cos(a), r * math.sin(a)))
    for a in np.linspace(math.pi / 2, 3 * math.pi / 2, n, endpoint=False):
        pts.append((-half + r * math.cos(a), r * math.sin(a)))
    pts.append(pts[0])
    return np.array(pts)


def _dots_along(pts, spacing, radius, draw, fill=INK, offset=0.0):
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    total = cum[-1]
    d = offset % max(spacing, 1e-6)
    while d < total:
        i = int(np.searchsorted(cum, d, side="right") - 1)
        i = max(0, min(i, len(seg) - 1))
        u = (d - cum[i]) / max(seg[i], 1e-9)
        x, y = pts[i] + (pts[i + 1] - pts[i]) * u
        draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=fill)
        d += spacing


# ---------------------------------------------------------------- the igloo set

COURSES = ((115, 52), (255, 45), (405, 38), (555, 33), (695, 28))
MORTAR = (176, 200, 226, 255)
WOOD_TOP = (157, 124, 103, 255)
WOOD_DARK = (123, 93, 75, 255)
WOOD_GRAIN = (104, 78, 62, 255)


def _course_y(x, y0, arch):
    return y0 - arch * ((x - BASE_W / 2) / (BASE_W / 2)) ** 2


def _igloo_wall(canvas, k):
    """The curved brick wall of the igloo: icy powder blue, arched courses, staggered seams."""
    _gradient(canvas, k, (214, 232, 249), (238, 246, 254), 0, 695)
    lay, ld = _layer(canvas)
    rng = np.random.default_rng(7)
    for row in range(len(COURSES) - 1):
        y0, arch = COURSES[row]
        y1, arch1 = COURSES[row + 1]
        width = 190
        off = 30 + (row % 2) * width / 2
        x = -width + off
        while x < BASE_W + width:
            quad = [
                (x, _course_y(x, y0, arch)),
                (x + width, _course_y(x + width, y0, arch)),
                (x + width, _course_y(x + width, y1, arch1)),
                (x, _course_y(x, y1, arch1)),
            ]
            tint = int(rng.integers(-8, 9))
            ld.polygon(_xy(quad, k), fill=(232 + tint, 243 + tint, 253 + tint, 80))
            x += width
    _merge(canvas, lay)
    draw = ImageDraw.Draw(canvas)
    for y0, arch in COURSES:
        pts = [(float(x), float(_course_y(x, y0, arch))) for x in np.arange(-24, BASE_W + 25, 12)]
        _line(draw, [(x, y + 4) for x, y in pts], k, fill=(204, 221, 240, 255), width=max(2, int(3 * k)))
        _line(draw, pts, k, fill=MORTAR, width=max(2, int(5 * k)))
        _line(draw, [(x, y - 3) for x, y in pts], k, fill=(228, 239, 250, 255), width=max(2, int(2 * k)))
    for row in range(len(COURSES) - 1):
        y0, arch = COURSES[row]
        y1, arch1 = COURSES[row + 1]
        width = 190
        off = 30 + (row % 2) * width / 2
        x = off
        while x < BASE_W:
            top_x = x + (x - BASE_W / 2) * 0.03          # leaning out towards the top edges
            _line(draw, [(top_x, _course_y(top_x, y0, arch) + 6), (x, _course_y(x, y1, arch1) - 6)],
                  k, fill=(190, 211, 233, 255), width=max(2, int(3 * k)))
            x += width


def _igloo_floor(canvas, k):
    """The bright ice floor, under a gently curved seam."""
    W, H = canvas.size

    def seam_y(x):
        return 700 - 30 * ((x - 960) / 960) ** 2

    seam = [(x, seam_y(x)) for x in range(-30, 1951, 15)]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(x * k, y * k) for x, y in seam] + [(W, H), (0, H)], fill=255)
    _gradient(canvas, k, (236, 244, 252), (246, 250, 254), 670, 1080, mask=mask)
    draw = ImageDraw.Draw(canvas)
    _line(draw, seam, k, fill=(208, 223, 240, 255), width=max(2, int(3 * k)))
    for cx, cy, rx, ry in ((300, 900, 120, 18), (1500, 960, 160, 22), (900, 1010, 90, 12)):
        draw.arc([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k],
                 200, 340, fill=(222, 232, 245, 255), width=max(1, int(2 * k)))


def _side_table(canvas, k):
    draw = ImageDraw.Draw(canvas)
    _poly(draw, [(150, 500), (178, 492), (172, 760), (148, 768)], k, fill=(112, 84, 68, 255), width=_lw(k))
    _poly(draw, [(0, 470), (235, 452), (222, 486), (0, 506)], k, fill=WOOD_TOP)
    _poly(draw, [(0, 506), (222, 486), (222, 504), (0, 524)], k, fill=WOOD_DARK)
    _poly(draw, [(10, 524), (212, 504), (212, 548), (10, 566)], k, fill=WOOD_DARK)
    _poly(draw, [(18, 558), (46, 554), (40, 805), (12, 805)], k, fill=WOOD_DARK)
    _poly(draw, [(178, 540), (206, 536), (200, 790), (172, 790)], k, fill=WOOD_DARK)
    for i, y in enumerate((486, 494, 500)):
        _line(draw, [(16, y + 12), (110, y + 2), (205, y - 8)], k, fill=WOOD_GRAIN, width=max(1, int(2 * k)))


def _glass_jar(canvas, k):
    lay, ld = _layer(canvas)
    ld.rounded_rectangle([62 * k, 358 * k, 154 * k, 460 * k], radius=20 * k,
                         fill=(206, 233, 244, 215), outline=INK, width=_lw(k))
    ld.ellipse([56 * k, 344 * k, 160 * k, 370 * k], fill=(224, 241, 250, 235), outline=INK, width=_lw(k))
    ld.line([(66 * k, 430 * k), (150 * k, 430 * k)], fill=(176, 214, 233, 220), width=max(2, int(3 * k)))
    _merge(canvas, lay)
    draw = ImageDraw.Draw(canvas)
    draw.arc([70 * k, 374 * k, 110 * k, 442 * k], 120, 215, fill=(255, 255, 255, 235), width=max(2, int(5 * k)))
    _ellipse(draw, k, 86, 388, 5, 9, fill=(255, 255, 255, 210))


def _rug(canvas, k):
    cx, cy, rx, ry = 960, 865, 615, 135
    _soft_poly(canvas, _ellipse_pts(cx, cy + 55, rx - 20, ry + 15, 28) * k, (195, 204, 222, 120), max(1.0, 6 * k))
    draw = ImageDraw.Draw(canvas)
    _smooth_ellipse(draw, k, cx, cy, rx, ry, fill=(155, 127, 175, 255), outline=INK, n=16, samples=8)
    _smooth_ellipse(draw, k, cx, cy + 4, rx - 20, ry - 13, fill=(184, 157, 200, 255), outline=None, n=16, samples=8)
    _smooth_ellipse(draw, k, cx, cy + 8, rx - 70, ry - 36, fill=(202, 175, 217, 255), outline=None, n=16, samples=8)
    for r in (0.35, 0.6, 0.82):
        pts = spline_poly(_ellipse_pts(cx, cy + 8, (rx - 70) * r, (ry - 36) * r, 20), 6)
        _line(draw, pts, k, fill=(214, 190, 228, 180), width=max(1, int(2 * k)))


def _pillow(canvas, k):
    draw = ImageDraw.Draw(canvas)
    key = [(1170, 500), (1300, 462), (1505, 452), (1710, 462), (1840, 500),
           (1868, 590), (1856, 675), (1868, 760), (1840, 850),
           (1710, 886), (1505, 898), (1300, 886), (1170, 850),
           (1142, 760), (1154, 675), (1142, 590)]
    _poly(draw, spline_poly(key, 12), k, fill=(245, 227, 170, 255), outline=INK)
    # the folds that radiate from under Blue's weight
    for a, b, c in (((1330, 770), (1260, 700), (1230, 640)),
                    ((1330, 790), (1250, 800), (1210, 830)),
                    ((1350, 800), (1400, 860), (1450, 880))):
        _line(draw, spline_poly(np.array([a, b, c]), 10, closed=False), k,
              fill=(224, 200, 134, 255), width=max(2, int(8 * k)))
    hl = spline_poly([(1250, 520), (1400, 480), (1560, 478), (1700, 505),
                      (1690, 540), (1540, 512), (1400, 516), (1268, 548)], 12)
    _poly(draw, hl, k, fill=(250, 240, 203, 255), outline=None)
    seam = spline_poly([(1200, 690), (1505, 660), (1810, 690)], 10, closed=False)
    _line(draw, seam, k, fill=(224, 200, 134, 180), width=max(1, int(3 * k)))


def _paper_ball(draw, k, cx, cy, r, seed=0):
    rng = np.random.default_rng(seed)
    n = 9
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    rad = r * rng.uniform(0.82, 1.12, n)
    pts = np.stack([cx + rad * np.cos(a), cy + rad * np.sin(a)], axis=1)
    _poly(draw, spline_poly(pts, 6), k, fill=(248, 250, 253, 255), width=max(2, int(3 * k)))
    for i in range(3):
        p, q = pts[(i * 3) % n], pts[(i * 3 + 4) % n]
        _line(draw, [(cx + (p[0] - cx) * 0.2, cy + (p[1] - cy) * 0.2),
                     ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (q[0], q[1])],
              k, fill=(214, 223, 236, 255), width=max(1, int(2 * k)))


def _candy(draw, k, cx, cy, colour, seed=0, scale=1.0, angle=0.0):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def T(pts):
        out = []
        for x, y in pts:
            x, y = (x - cx) * scale, (y - cy) * scale
            out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        return out

    for side in (-1, 1):
        tip = (cx + side * 52, cy - 6)
        base_a = (cx + side * 22, cy - 16)
        base_b = (cx + side * 22, cy + 16)
        wrap = spline_poly([base_a, (cx + side * 38, cy - 22), tip, (cx + side * 38, cy + 10), base_b], 8)
        _poly(draw, T(wrap), k, fill=colour, width=max(2, int(3 * k)))
        _line(draw, T([(cx + side * 30, cy - 8), (cx + side * 44, cy - 4)]), k, fill=INK, width=max(1, int(2 * k)))
    _ellipse(draw, k, cx, cy, 30 * scale, 22 * scale, fill=colour, outline=INK, width=max(2, int(3 * k)))
    hx, hy = T([(cx - 8, cy - 6)])[0]
    _ellipse(draw, k, hx, hy, 10 * scale, 6 * scale, fill=(255, 255, 255, 170))


def _carton_box(draw, k):
    _poly(draw, [(58, 806), (252, 806), (276, 884), (34, 884)], k, fill=(158, 122, 83, 255))
    _poly(draw, [(10, 792), (84, 856), (52, 890), (0, 846)], k, fill=(201, 164, 122, 255))
    _poly(draw, [(295, 792), (222, 856), (254, 890), (305, 846)], k, fill=(201, 164, 122, 255))
    _poly(draw, [(22, 878), (284, 878), (296, 1072), (10, 1072)], k, fill=(201, 164, 122, 255))
    _poly(draw, [(38, 878), (268, 878), (292, 938), (16, 938)], k, fill=(180, 142, 102, 255))
    _line(draw, [(150, 884), (152, 1070)], k, fill=(168, 132, 94, 255), width=max(2, int(3 * k)))


def _lined_paper(draw, k):
    pts = [(410, 962), (558, 952), (550, 1024), (402, 1032)]
    _poly(draw, spline_poly(pts, 14), k, fill=(250, 251, 253, 255), width=max(2, int(3 * k)))
    for i in range(4):
        y = 976 + i * 13
        _line(draw, [(418, y + 2), (543, y - 2)], k, fill=(190, 198, 212, 255), width=max(1, int(2 * k)))


def _donut(draw, k, cx, cy):
    _ellipse(draw, k, cx, cy, 34, 20, fill=(225, 188, 137, 255), outline=INK, width=max(2, int(3 * k)))
    _ellipse(draw, k, cx, cy, 12, 7, fill=(246, 250, 254, 255), outline=INK, width=max(2, int(3 * k)))
    draw.arc([(cx - 26) * k, (cy - 14) * k, (cx + 26) * k, (cy + 14) * k],
             20, 160, fill=(196, 154, 101, 255), width=max(1, int(3 * k)))


def _blanket(draw, k):
    body = spline_poly([(1610, 980), (1640, 930), (1720, 908), (1830, 912), (1912, 930),
                        (1920, 1000), (1918, 1078), (1610, 1078), (1600, 1030)], 10)
    _poly(draw, body, k, fill=(124, 147, 178, 255), outline=INK)
    _ellipse(draw, k, 1700, 990, 88, 80, fill=(140, 163, 192, 255), outline=INK)
    for i, (r, col) in enumerate(((64, (227, 138, 150, 255)), (44, (124, 147, 178, 255)), (26, (227, 138, 150, 255)))):
        draw.arc([(1700 - r) * k, (990 - r * 0.9) * k, (1700 + r) * k, (990 + r * 0.9) * k],
                 0, 300, fill=col, width=max(2, int(8 * k)))


def _clutter(canvas, k):
    draw = ImageDraw.Draw(canvas)
    _carton_box(draw, k)
    for cx, cy, r, seed in ((70, 850, 40, 1), (140, 832, 46, 2), (212, 856, 38, 3)):
        _paper_ball(draw, k, cx, cy, r, seed)
    for cx, cy, r, seed in ((245, 765, 26, 4), (365, 960, 22, 5), (1010, 965, 24, 6)):
        _paper_ball(draw, k, cx, cy, r, seed)
    _lined_paper(draw, k)
    _candy(draw, k, 1235, 990, (234, 120, 133, 255))
    _candy(draw, k, 325, 1030, (241, 152, 104, 255), scale=0.85, angle=-9)
    _donut(draw, k, 1485, 1015)
    _blanket(draw, k)


def draw_igloo_scene(canvas, k):
    """The parlour: igloo wall and floor, table and jar, rug, beanbag and clutter."""
    _igloo_wall(canvas, k)
    _igloo_floor(canvas, k)
    _side_table(canvas, k)
    _glass_jar(canvas, k)
    _rug(canvas, k)
    _pillow(canvas, k)
    _clutter(canvas, k)


# ---------------------------------------------------------------- the penguins

PINK = dict(body=(246, 185, 201), shade=(228, 149, 172), highlight=(252, 211, 223),
            belly=(255, 255, 255), belly_shade=(234, 239, 247), cheek=(247, 156, 168),
            beak=(245, 164, 83), beak_shade=(222, 131, 52), mouth=(201, 88, 88))
BLUE = dict(body=(142, 184, 236), shade=(110, 156, 216), highlight=(172, 207, 246),
            belly=(255, 255, 255), belly_shade=(234, 239, 247), cheek=(247, 156, 168),
            beak=(245, 164, 83), beak_shade=(222, 131, 52), mouth=(201, 88, 88))

BODY = np.array([
    (0, -272), (44, -266), (82, -240), (100, -205), (98, -172), (80, -142), (72, -120),
    (92, -88), (116, -48), (121, -8), (106, 20), (72, 34), (36, 40), (0, 42),
    (-36, 40), (-72, 34), (-106, 20), (-121, -8), (-116, -48), (-92, -88), (-72, -120),
    (-80, -142), (-98, -172), (-100, -205), (-82, -240), (-44, -266),
])

BELLY = np.array([
    (0, -224), (-30, -246), (-58, -238), (-74, -212), (-76, -184),
    (-62, -160), (-52, -140), (-58, -110), (-78, -70), (-86, -24),
    (-72, 8), (-40, 26), (0, 30), (40, 26), (72, 8), (86, -24),
    (78, -70), (58, -110), (52, -140), (62, -160), (76, -184),
    (74, -212), (58, -238), (30, -246),
])

FOOT = np.array([(-34, -4), (-28, 12), (-10, 18), (8, 18), (28, 12), (34, -2), (18, -6), (0, -4), (-18, -6)])

_DEFAULT_POSE = dict(
    facing=1, lean_deg=0.0, squash_x=1.0, squash_y=1.0, breath=0.0,
    head_nod=0.0, eye_mode="open", blink=0.0, look_dir=(0.0, 0.0),
    brow="none", mouth_open=0.0,
    flipper_back="rest", flipper_front="rest",
    foot_l_lift=(0.0, 0.0), foot_r_lift=(0.0, 0.0),
)


def _pose(user):
    p = dict(_DEFAULT_POSE)
    if user:
        p.update(user)
    return p


def _lift(v):
    if isinstance(v, (int, float)):
        return (float(v), 0.0)
    return (float(v[0]), float(v[1]) if len(v) > 1 else 0.0)


def _penguin_place(pts, p, cx, cy, scale):
    """Local penguin space (feet at the origin, up is -y) to canvas space."""
    q = np.asarray(pts, dtype=np.float64).copy()
    q[:, 0] *= float(p["facing"])
    q[:, 1] *= 1.0 + 0.035 * float(p["breath"])
    nod = float(p["head_nod"])
    if nod:
        pivot = np.array([0.0, -140.0])
        a = math.radians(nod) * float(p["facing"])
        ca, sa = math.cos(a), math.sin(a)
        d = q - pivot
        q = np.stack([pivot[0] + d[:, 0] * ca - d[:, 1] * sa,
                      pivot[1] + d[:, 0] * sa + d[:, 1] * ca], axis=1)
    q[:, 0] *= float(p["squash_x"])
    q[:, 1] *= float(p["squash_y"])
    a = math.radians(float(p["lean_deg"]))
    ca, sa = math.cos(a), math.sin(a)
    x = q[:, 0] * ca - q[:, 1] * sa
    y = q[:, 0] * sa + q[:, 1] * ca
    return np.stack([cx + x * scale, cy + y * scale], axis=1)


def _draw_eye(draw, k, centre, rx, ry, mode, blink, look, lw):
    x, y = centre
    dark = (30, 32, 38, 255)
    if mode == "sleep":
        draw.arc([(x - rx) * k, (y - ry * 0.7) * k, (x + rx) * k, (y + ry * 0.9) * k], 20, 160, fill=INK, width=lw)
        return
    if mode == "happy":
        draw.arc([(x - rx) * k, (y - ry * 0.9) * k, (x + rx) * k, (y + ry * 0.7) * k], 200, 340, fill=INK, width=lw)
        return
    shut = min(1.0, max(0.0, float(blink)))
    if mode == "blink":
        shut = max(shut, 0.35)
    if shut > 0.9:
        draw.arc([(x - rx) * k, (y - ry * 0.7) * k, (x + rx) * k, (y + ry * 0.9) * k], 200, 340, fill=INK, width=lw)
        return
    rx_e, ry_e = rx, ry * (1.0 - 0.85 * shut)
    if mode == "wide":
        rx_e, ry_e = rx * 1.25, ry * 1.25
    lx, ly = look
    if mode == "sly":
        draw.chord([(x - rx_e) * k, (y - ry_e * 0.4) * k, (x + rx_e) * k, (y + ry_e * 1.5) * k],
                   0, 180, fill=dark, outline=INK, width=max(1, lw // 2))
        draw.line([((x - rx_e) * k, (y - ry_e * 0.4) * k), ((x + rx_e) * k, (y - ry_e * 0.4) * k)],
                  fill=INK, width=lw)
    else:
        draw.ellipse([(x - rx_e) * k, (y - ry_e) * k, (x + rx_e) * k, (y + ry_e) * k], fill=dark)
    cw = max(1.5, 3.6 * rx / 13.0)
    cx1, cy1 = x - rx_e * 0.32 + lx * 5, y - ry_e * 0.35 + ly * 5
    draw.ellipse([(cx1 - cw) * k, (cy1 - cw) * k, (cx1 + cw) * k, (cy1 + cw) * k], fill=WHITE)
    cw2 = cw * 0.45
    cx2, cy2 = x + rx_e * 0.3 + lx * 5, y + ry_e * 0.4 + ly * 5
    draw.ellipse([(cx2 - cw2) * k, (cy2 - cw2) * k, (cx2 + cw2) * k, (cy2 + cw2) * k], fill=(255, 255, 255, 235))


def _draw_brow(draw, k, x, y, rx, side, mode, lw):
    if mode == "none":
        return
    if mode == "grumpy":
        _line(draw, [(x + side * rx * 1.1, y - 6), (x - side * rx * 0.2, y + 6)], k, fill=INK, width=lw)
    elif mode == "smug":
        if side > 0:
            draw.arc([(x - rx) * k, (y - 16) * k, (x + rx) * k, (y + 8) * k], 200, 340, fill=INK, width=lw)
        else:
            _line(draw, [(x - rx, y), (x + rx, y - 2)], k, fill=INK, width=lw)
    elif mode == "raised":
        draw.arc([(x - rx) * k, (y - 18) * k, (x + rx) * k, (y + 10) * k], 200, 340, fill=INK, width=lw)


def draw_penguin(canvas, k, cx, cy, scale=1.0, palette=PINK, pose=None):
    """One penguin: a plump pear of a body, a white heart-face and egg belly, big feet."""
    p = _pose(pose)
    draw = ImageDraw.Draw(canvas)
    lw = max(2, int(round(LINE_W * k * scale)))
    body_c = _c(palette["body"])
    shade_c = _c(palette["shade"])
    hi_c = _c(palette["highlight"])
    belly_c = _c(palette["belly"])
    cheek_c = _c(palette["cheek"])
    beak_c = _c(palette["beak"])
    beak_sh = _c(palette["beak_shade"])
    mouth_c = _c(palette["mouth"])

    def at(pts):
        return _penguin_place(pts, p, cx, cy, scale)

    sx = scale * float(p["squash_x"])
    sy = scale * float(p["squash_y"]) * (1.0 + 0.035 * float(p["breath"]))

    # 1. the soft shadow on the floor (or the pillow)
    sh = at(_ellipse_pts(0, 30, 104, 24, 20))
    _soft_poly(canvas, sh * k, (72, 84, 106, 80), max(1.0, 2.5 * k))

    # 2. the back flipper, behind everything (skip when front flippers are crossed)
    back = p["flipper_back"]
    if back in ("rest", "lounge", "gesture", "reach") and p["flipper_front"] != "crossed":
        starts = {"rest": (-68, -120), "lounge": (-74, -122), "gesture": (-68, -120), "reach": (-68, -120)}
        ends = {"rest": (-116, 8), "lounge": (-116, -24), "gesture": (-180, -160), "reach": (-210, -70)}
        ctrls = {"rest": (-128, -60), "lounge": (-126, -92), "gesture": (-150, -170), "reach": (-160, -100)}
        limb = spline_poly(_limb(starts[back], ends[back], ctrls[back], 22, 9), 6)
        _poly(draw, at(limb), k, fill=shade_c, outline=INK, width=lw)

    # 3. tail stub, crown tuft, then the plump pear of a body
    tail = spline_poly([(-92, 6), (-124, 14), (-140, 30), (-126, 36), (-98, 30), (-86, 20)], 8)
    _poly(draw, at(tail), k, fill=shade_c, outline=INK, width=lw)
    for dx, tipx, ln in ((-12, -20, 20), (0, 0, 27), (12, 20, 19)):
        feather = spline_poly([(dx - 9, -268), (dx + tipx * 0.3, -268 - ln * 0.6),
                               (dx + tipx, -268 - ln), (dx + 9, -268), (dx + 2, -260)], 7)
        _poly(draw, at(feather), k, fill=body_c, outline=INK, width=lw)
    body = spline_poly(BODY, 14)
    _poly(draw, at(body), k, fill=shade_c, outline=None)
    centre = body.mean(axis=0)
    inner = centre + (body - centre) * 0.94 + np.array([4.0, -6.0])
    _poly(draw, at(inner), k, fill=body_c, outline=None)
    _poly(draw, at(body), k, fill=None, outline=INK, width=lw)
    hl = spline_poly([(-56, -238), (-32, -252), (-8, -256), (-18, -242), (-40, -228), (-54, -220)], 8)
    _poly(draw, at(hl), k, fill=hi_c, outline=None)

    # 4. the white heart face and egg belly mask
    mask = spline_poly(BELLY, 14)
    _poly(draw, at(mask), k, fill=belly_c, outline=None)
    shade_pts = at(spline_poly(_ellipse_pts(0, 8, 54, 18, 16), 8))
    _soft_poly(canvas, shade_pts * k, (234, 239, 247, 130), max(1.0, 3 * k))

    # 5. cheeks, eyes, brows, beak
    for side in (-1, 1):
        c = at(np.array([[side * 62.0, -170.0]]))[0]
        rx, ry = 15 * sx, 9 * sy
        _soft_poly(canvas, _ellipse_pts(c[0], c[1], rx, ry, 20) * k, _c(cheek_c, 165), max(1.0, 2 * k))

    for side in (-1, 1):
        c = at(np.array([[side * 34.0, -198.0]]))[0]
        _draw_eye(draw, k, c, 13 * sx, 17 * sy, p["eye_mode"], p["blink"], p["look_dir"], lw)
        _draw_brow(draw, k, c[0], c[1] - 26 * sy, 16 * sx, side, p["brow"], lw)

    bc = at(np.array([[0.0, -166.0]]))[0]
    m = min(1.0, max(0.0, float(p["mouth_open"])))
    if m < 0.05:
        beak = spline_poly([(bc[0], bc[1] - 14), (bc[0] + 15, bc[1] - 2),
                            (bc[0], bc[1] + 10), (bc[0] - 15, bc[1] - 2)], 8)
        _poly(draw, beak, k, fill=beak_c, outline=INK, width=lw)
        _poly(draw, [(bc[0] - 8, bc[1] + 2), (bc[0] + 8, bc[1] + 2), (bc[0], bc[1] + 10)],
              k, fill=beak_sh, outline=None)
    else:
        # one plump open beak, with the mouth tucked inside its cavity
        outer = spline_poly([(bc[0], bc[1] - 20), (bc[0] + 18, bc[1] - 8),
                             (bc[0] + 11, bc[1] + 10 + 8 * m), (bc[0], bc[1] + 8 + 12 * m),
                             (bc[0] - 11, bc[1] + 10 + 8 * m), (bc[0] - 18, bc[1] - 8)], 8)
        _poly(draw, outer, k, fill=beak_c, outline=INK, width=lw)
        _ellipse(draw, k, bc[0], bc[1] + 3 + 5 * m, 6 + 6 * m, 2.5 + 6 * m, fill=mouth_c)
        _line(draw, [(bc[0] - 9, bc[1] - 3), (bc[0] + 9, bc[1] - 3)], k, fill=beak_sh, width=max(1, lw // 2))

    # 6. plump webbed feet: soft oval pillows
    for side, lift in ((-1, _lift(p["foot_l_lift"])), (1, _lift(p["foot_r_lift"]))):
        dy, tilt = lift
        c = at(np.array([[side * 46.0, 36.0 + dy]]))[0]
        _smooth_ellipse(draw, k, c[0] + tilt * 0.15, c[1], 32 * sx, 19 * sy,
                        fill=beak_c, outline=INK, width=lw, n=12, samples=6)

    # 7. the front flipper: resting, gesturing, crossed, whispering, lounging or reaching
    front = p["flipper_front"]
    if front == "crossed":
        for a, b, c in (((-74, -120), (-16, -92), (48, -86)), ((74, -120), (18, -98), (-46, -74))):
            limb = spline_poly(_limb(a, c, b, 18, 10), 6)
            _poly(draw, at(limb), k, fill=body_c, outline=INK, width=lw)
    elif front == "whisper":
        limb = spline_poly(_limb((70, -112), (44, -162), (96, -140), 21, 8), 6)
        _poly(draw, at(limb), k, fill=body_c, outline=INK, width=lw)
        c = at(np.array([[72.0, -116.0]]))[0]
        _ellipse(draw, k, c[0], c[1], 14 * sx, 14 * sy, fill=body_c)
    else:
        starts = {"rest": (68, -120), "gesture": (68, -120), "lounge": (72, -122), "reach": (68, -120)}
        ends = {"rest": (122, 8), "gesture": (206, -176), "lounge": (112, -14), "reach": (238, -54)}
        ctrls = {"rest": (136, -56), "gesture": (164, -164), "lounge": (122, -82), "reach": (182, -78)}
        key = front if front in starts else "rest"
        limb = spline_poly(_limb(starts[key], ends[key], ctrls[key], 22, 9), 6)
        _poly(draw, at(limb), k, fill=body_c, outline=INK, width=lw)
        if key in ("rest", "gesture", "reach"):
            # blend the shoulder into the torso: no black cutoff line across it
            c = at(np.array([[72.0, -118.0]]))[0]
            _ellipse(draw, k, c[0], c[1], 18 * sx, 18 * sy, fill=body_c)


# ---------------------------------------------------------------- bubbles and comic bits

def draw_speech_bubble(canvas, k, text, center, tail_tip, pop=1.0, dotted=False, font_size=52):
    """A rounded comic bubble with a curved pointer tail, popping in elastically."""
    pop = ease_back_out(pop)
    if pop <= 0.02:
        return
    draw = ImageDraw.Draw(canvas)
    lw = _lw(k)
    font = _font(font_size * k * pop)
    lines = str(text).split("\n")
    widths, heights = [], []
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        widths.append(box[2] - box[0])
        heights.append(box[3] - box[1])
    tw = max(widths) if widths else 0
    gap = font_size * 0.32 * k * pop
    th = sum(heights) + gap * (len(lines) - 1)
    pad = 38 * k * pop
    w, h = tw + 2 * pad, th + 2 * pad
    centre = np.array([center[0] * k, center[1] * k])
    tip = centre + (np.array([tail_tip[0] * k, tail_tip[1] * k]) - centre) * pop

    d = tip - centre
    if np.linalg.norm(d) < 1e-6:
        d = np.array([0.0, 1.0])
    d = d / np.linalg.norm(d)
    t = 1.0 / math.sqrt((d[0] / max(w / 2, 1e-6)) ** 2 + (d[1] / max(h / 2, 1e-6)) ** 2)
    base = centre + d * max(0.0, t - (0.0 if dotted else 10.0 * k * pop))
    n = np.array([-d[1], d[0]])
    spread = min(26 * k * pop, h * 0.2)
    a = base + n * spread
    b = base - n * spread

    tail = None
    if dotted:
        for u, r in ((0.3, 9.0), (0.62, 6.5), (0.9, 4.0)):
            q = base + (tip - base) * u
            r = r * k * pop
            draw.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=WHITE, outline=INK, width=max(1, lw // 2))
    else:
        mid1 = a + (tip - a) * 0.55 + n * (spread * 0.4)
        mid2 = b + (tip - b) * 0.55 - n * (spread * 0.4)
        tail = spline_poly(np.array([a, mid1, tip, mid2, b]), 8, closed=False)

    box = [centre[0] - w / 2, centre[1] - h / 2, centre[0] + w / 2, centre[1] + h / 2]
    if dotted:
        draw.rounded_rectangle(box, radius=h / 2, fill=WHITE)
        _dots_along(_stadium(w, h) + centre, 17 * k * pop, 3.2 * k * pop, draw, fill=INK)
    else:
        # pass 1: one outline silhouette of the bubble and its tail, so no seam shows between them
        outer = [box[0] - lw, box[1] - lw, box[2] + lw, box[3] + lw]
        draw.rounded_rectangle(outer, radius=h / 2 + lw, fill=INK)
        draw.polygon([tuple(v) for v in tail], fill=INK)
        draw.line([tuple(v) for v in tail], fill=INK, width=lw * 2 + 2, joint="curve")
        # pass 2: the clean white interior, over the tail base too
        draw.rounded_rectangle(box, radius=h / 2, fill=WHITE)
        draw.polygon([tuple(v) for v in tail], fill=WHITE)

    y = centre[1] - th / 2
    for line, hgt in zip(lines, heights):
        box = draw.textbbox((0, 0), line, font=font)
        draw.text((centre[0] - (box[2] - box[0]) / 2 - box[0], y - box[1]), line, font=font, fill=INK)
        y += hgt + gap


def draw_cloud_border(canvas, k, t, amount=1.0):
    """Thirty fluffy cloud puffs round the edge, framing the panel like a comic border."""
    amount = min(1.0, max(0.0, float(amount)))
    if amount <= 0.01:
        return
    perimeter = 2 * (BASE_W + BASE_H)
    count = 30
    lay, ld = _layer(canvas)
    clouds = []
    for i in range(count):
        d = (i + 0.5) / count * perimeter
        if d < BASE_W:
            x, y, nx, ny = d, 0.0, 0.0, 1.0
        elif d < BASE_W + BASE_H:
            x, y, nx, ny = BASE_W, d - BASE_W, -1.0, 0.0
        elif d < 2 * BASE_W + BASE_H:
            x, y, nx, ny = BASE_W - (d - BASE_W - BASE_H), BASE_H, 0.0, -1.0
        else:
            x, y, nx, ny = 0.0, BASE_H - (d - 2 * BASE_W - BASE_H), 1.0, 0.0
        wob = fx.noise(i * 0.37, seed=3)
        drift = 10.0 * fx.mix(-1.0, 1.0, 0.5 + 0.5 * math.sin(t * 0.7 + i * 1.3))
        r = (72 + 48 * (0.5 + 0.5 * math.sin(i * 2.1 + 0.7))) * amount
        cx = x + nx * 12 + (drift if ny else 0.0)
        cy = y + ny * 12 + (wob * 16 if nx else 0.0) + (drift * 0.6 if nx else 0.0)
        clouds.append((cx, cy, r))
    # pass 1: one slate silhouette a little larger than the puffs, so no circle outline shows inside
    for cx, cy, r in clouds:
        rr = r + 4
        ld.ellipse([(cx - rr) * k, (cy - rr) * k, (cx + rr) * k, (cy + rr) * k], fill=(118, 142, 168, 255))
    # pass 2: the white cloud over it, then a soft pale-blue shadow inside the inner edge
    for cx, cy, r in clouds:
        ld.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=WHITE)
    rim, rd = _layer(canvas)
    for cx, cy, r in clouds:
        vx, vy = BASE_W / 2 - cx, BASE_H / 2 - cy
        a = math.degrees(math.atan2(vy, vx))
        rd.arc([(cx - r * 0.9) * k, (cy - r * 0.9) * k, (cx + r * 0.9) * k, (cy + r * 0.9) * k],
               a - 70, a + 70, fill=(208, 226, 244, 220), width=max(2, int(7 * k)))
    lay.alpha_composite(rim)
    _merge(canvas, lay)


def draw_zzz(canvas, k, origin, t):
    """Three sleepy Zs drifting up from a napping penguin."""
    draw = ImageDraw.Draw(canvas)
    x0, y0 = origin
    for i in range(3):
        u = (t * 0.5 + i * 0.33) % 1.0
        x = x0 + 26 * math.sin(t * 1.4 + i * 1.7) + i * 16
        y = y0 - i * 52 - u * 90
        size = (44 - i * 8) * (0.6 + 0.4 * fx.smooth(u, 0.0, 0.25)) * k
        draw.text((x * k, y * k), "Z" if i == 0 else "z", font=_font(size),
                  fill=(92, 112, 148, 255), stroke_width=max(2, int(5 * k)), stroke_fill=WHITE)


def draw_sparkles(canvas, k, center, t, appear=1.0):
    """Four gold four-point stars twinkling round a delighted penguin's head."""
    draw = ImageDraw.Draw(canvas)
    cx, cy = center
    for i in range(4):
        a = t * 0.8 + i * math.pi / 2 + 0.55
        px, py = cx + 155 * math.cos(a), cy + 95 * math.sin(a)
        tw = 0.5 + 0.5 * fx.pulse(t + i * 0.21, every=1.1, on=0.55, soft=0.25)
        R = 34 * tw * appear
        r = R * 0.32
        rot = t * 1.5 + i
        pts = []
        for j in range(8):
            ang = rot + j * math.pi / 4
            rad = R if j % 2 == 0 else r
            pts.append((px + rad * math.cos(ang), py + rad * math.sin(ang)))
        _poly(draw, pts, k, fill=(255, 217, 82, 255), outline=(201, 140, 34, 255), width=max(1, int(3 * k)))


def draw_motion_arcs(canvas, k, pos, strength=1.0):
    """Little comic boing arcs under a penguin who has just landed."""
    draw = ImageDraw.Draw(canvas)
    x, y = pos
    for i in range(3):
        rx = (66 + i * 34) * strength
        ry = (16 + i * 8) * strength
        draw.arc([(x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k],
                 15, 165, fill=(88, 100, 124, 255), width=max(2, int(4 * k)))


# ---------------------------------------------------------------- the scene

def render_scene(size, pink_pose, blue_pose, pink_at=(555, 795), blue_at=(1345, 780), bubble=None,
                 cloud=0.0, zzz=None, sparkles=None, motion_arcs=None, cam_offset=(0.0, 0.0), cam_zoom=1.0):
    """A whole frame: the igloo, the two penguins, the comic dressing, and a camera move."""
    W, H = int(size[0]), int(size[1])
    k = (W * SUPERSAMPLE) / float(BASE_W)
    canvas_size = (W * SUPERSAMPLE, H * SUPERSAMPLE)
    bg = _BG_CACHE.get(canvas_size)
    if bg is None:
        bg = Image.new("RGBA", canvas_size, WHITE)
        draw_igloo_scene(bg, k)
        _BG_CACHE[canvas_size] = bg
    canvas = bg.copy()
    draw_penguin(canvas, k, pink_at[0], pink_at[1], 1.15, PINK, pink_pose or {})
    draw_penguin(canvas, k, blue_at[0], blue_at[1], 1.15, BLUE, blue_pose or {})
    if bubble is not None:
        opts = dict(text=bubble) if isinstance(bubble, str) else dict(bubble)
        center = opts.get("center", (960, 230))
        draw_speech_bubble(canvas, k, opts.get("text", ""), center,
                           opts.get("tail_tip", (center[0] + 60, center[1] + 170)),
                           opts.get("pop", 1.0), opts.get("dotted", False), opts.get("font_size", 52))
    if motion_arcs is not None:
        opts = motion_arcs if isinstance(motion_arcs, dict) else dict(pos=motion_arcs)
        draw_motion_arcs(canvas, k, opts.get("pos", (1345, 900)), opts.get("strength", 1.0))
    if sparkles is not None:
        opts = sparkles if isinstance(sparkles, dict) else dict(center=sparkles)
        draw_sparkles(canvas, k, opts.get("center", (1345, 520)), opts.get("t", 0.0), opts.get("appear", 1.0))
    if zzz is not None:
        opts = zzz if isinstance(zzz, dict) else dict(origin=zzz)
        draw_zzz(canvas, k, opts.get("origin", (600, 520)), opts.get("t", 0.0))
    if cloud:
        opts = cloud if isinstance(cloud, dict) else dict(amount=cloud)
        draw_cloud_border(canvas, k, opts.get("t", 0.0), opts.get("amount", 1.0))

    zoom = float(cam_zoom)
    ox, oy = float(cam_offset[0]) * k, float(cam_offset[1]) * k
    if abs(zoom - 1.0) > 1e-6 or abs(ox) > 1e-9 or abs(oy) > 1e-9:
        cw, ch = canvas.size
        ccx, ccy = cw / 2.0, ch / 2.0
        a = 1.0 / zoom
        c = -((1.0 - zoom) * ccx + ox) / zoom
        f = -((1.0 - zoom) * ccy + oy) / zoom
        canvas = canvas.transform(canvas.size, Image.AFFINE, (a, 0, c, 0, a, f),
                                  resample=Image.BICUBIC, fillcolor=WHITE)
    return canvas.resize((W, H), Image.LANCZOS).convert("RGB")
