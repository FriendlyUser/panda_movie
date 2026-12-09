"""Shared style for the Free Snacks comic look: palette, strokes and smooth shapes.

Every colour here is sampled from the reference comic, and every helper draws in
the canonical 1920x1080 space: a point given in canonical units is multiplied by
`k` (canvas pixels per canonical pixel) before it reaches Pillow, so the same
picture can be rendered at any size. Soft shading is blurred on a small local
tile and clipped to its silhouette, which keeps 1080p frames fast.
"""
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

BASE_W, BASE_H = 1920, 1080
SUPERSAMPLE = 2

# ------------------------------------------------------------------ line art
INK = (74, 59, 66, 255)             # warm dark plum-brown
STROKE_MAIN = 7.0                   # silhouettes, flippers, feet, beak, big props
STROKE_DETAIL = 4.0                 # brows, lashes, lids, mouth line, creases

# ------------------------------------------------------------------ characters
PINK = dict(body=(241, 182, 209), shade=(227, 155, 190), light=(249, 211, 228))
BLUE = dict(body=(140, 170, 220), shade=(111, 141, 203), light=(175, 198, 236))

WHITE = (255, 253, 254, 255)
WHITE_SHADE = (230, 233, 242, 255)
BEAK = (242, 167, 102, 255)
BEAK_SHADE = (220, 136, 72, 255)
MOUTH = (180, 84, 92, 255)
TONGUE = (232, 140, 146, 255)
BLUSH = (244, 155, 182)
EYE = (51, 40, 45, 255)

# ------------------------------------------------------------------ the igloo set
WALL_LIGHT = (228, 243, 253)
WALL_MID = (207, 229, 246)
WALL_EDGE = (185, 210, 234)
MORTAR = (167, 185, 213)
MORTAR_HI = (241, 248, 254)
FLOOR = (238, 246, 251)
FLOOR_SHADE = (217, 230, 241)
RUG = (200, 174, 210)
RUG_RIM = (169, 147, 191)
RUG_LIGHT = (216, 195, 223)
PILLOW = (245, 220, 158)
PILLOW_SHADE = (226, 190, 119)
PILLOW_LIGHT = (251, 237, 200)
WOOD = (180, 142, 115)
WOOD_FRONT = (156, 119, 96)
WOOD_DARK = (119, 88, 74)
CARD = (210, 174, 132)
CARD_DARK = (169, 132, 94)
GREEN = (163, 201, 142)
GREEN_DARK = (120, 168, 103)
CANDY = (228, 100, 110)
PAPER_LINE = (159, 176, 200)
TEXT_INK = (43, 36, 39, 255)

_FONTS = {}
_FONT_DIRS = (r"C:/Windows/Fonts", "/usr/share/fonts/truetype/msttcorefonts", "/Library/Fonts")
_FONT_NAMES = ("segoeuib.ttf", "arialbd.ttf", "calibrib.ttf", "trebucbd.ttf")


def lw(k, base=STROKE_MAIN):
    """A canonical stroke width in canvas pixels, never thinner than 2."""
    return max(2, int(round(base * k)))


def rgba(col, a=255):
    """A palette colour as RGBA. An explicit alpha overrides a colour's own."""
    col = tuple(col)
    if len(col) == 4:
        return col if a == 255 else col[:3] + (int(a),)
    return col + (int(a),)


def ease_back_out(u, s=1.70158):
    """Elastic comic pop-in: overshoots a little past 1, then settles."""
    u = min(1.0, max(0.0, float(u)))
    return 1.0 + (s + 1.0) * (u - 1.0) ** 3 + s * (u - 1.0) ** 2


def spline_poly(points, samples_per_seg=14, closed=True):
    """Sample a smooth Catmull-Rom spline through `points` (n, 2), as numpy."""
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


def poly(draw, pts, k, fill=None, outline=INK, width=None):
    """Fill and/or outline a closed shape given in canonical units."""
    p = np.asarray(pts, dtype=np.float64) * k
    if len(p) < 2:
        return
    xy = [(float(x), float(y)) for x, y in p]
    if fill is not None:
        draw.polygon(xy, fill=fill)
    if outline is not None:
        draw.line(xy + [xy[0]], fill=outline, width=lw(k) if width is None else int(width),
                  joint="curve")


def stroke(draw, pts, k, fill=INK, width=None, caps=True):
    """An open comic stroke: curved joins plus true round caps at both ends."""
    p = np.asarray(pts, dtype=np.float64) * k
    if len(p) < 2:
        return
    w = lw(k) if width is None else max(1, int(round(width)))
    xy = [(float(x), float(y)) for x, y in p]
    draw.line(xy, fill=fill, width=w, joint="curve")
    if caps:
        r = w / 2.0
        for x, y in (xy[0], xy[-1]):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def _tile_bounds(pts, canvas, pad):
    p = np.asarray(pts, dtype=np.float64)
    lo = p.min(axis=0) - pad
    hi = p.max(axis=0) + pad
    x0, y0 = max(0, int(math.floor(lo[0]))), max(0, int(math.floor(lo[1])))
    x1, y1 = min(canvas.width, int(math.ceil(hi[0])) + 1), min(canvas.height, int(math.ceil(hi[1])) + 1)
    return x0, y0, x1, y1


def soft_poly(canvas, pts_px, fill, blur_radius):
    """A soft translucent shape, blurred on a small tile and laid in place."""
    p = np.asarray(pts_px, dtype=np.float64)
    if len(p) < 3:
        return
    blur = max(0.5, float(blur_radius))
    x0, y0, x1, y1 = _tile_bounds(p, canvas, blur + 2)
    if x1 <= x0 or y1 <= y0:
        return
    tile = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    ImageDraw.Draw(tile).polygon([(float(x - x0), float(y - y0)) for x, y in p], fill=fill)
    canvas.alpha_composite(tile.filter(ImageFilter.GaussianBlur(blur)), (x0, y0))


def clipped_soft_band(canvas, clip_pts_px, band_pts_px, fill, blur_radius):
    """A soft blurred band painted strictly inside a silhouette.

    Cel shading and belly shadows stay inside the penguin (or pillow) they belong
    to, however soft they are. The band mask is blurred at a reduced resolution
    when it is large, which is invisible after the blur and keeps frames fast.
    """
    clip = np.asarray(clip_pts_px, dtype=np.float64)
    band = np.asarray(band_pts_px, dtype=np.float64)
    if len(clip) < 3 or len(band) < 3:
        return
    blur = max(0.5, float(blur_radius))
    # the clip only matters where the blurred band reaches, so tile the band alone
    x0, y0, x1, y1 = _tile_bounds(band, canvas, blur + 2)
    if x1 <= x0 or y1 <= y0:
        return
    size = (x1 - x0, y1 - y0)

    def shift(pts):
        return [(float(x - x0), float(y - y0)) for x, y in pts]

    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(shift(clip), fill=255)

    factor = 1
    if blur > 4 and size[0] * size[1] > 40000:
        factor = max(1, min(6, int(round(blur / 4.0))))
    small = (max(1, size[0] // factor), max(1, size[1] // factor))
    b = Image.new("L", small, 0)
    ImageDraw.Draw(b).polygon([(x / factor, y / factor) for x, y in shift(band)], fill=255)
    b = b.filter(ImageFilter.GaussianBlur(blur / factor)).resize(size, Image.BILINEAR)
    b = ImageChops.multiply(b, mask)
    alpha = fill[3] if len(fill) == 4 else 255
    if alpha < 255:
        b = b.point(lambda v: v * alpha // 255)
    tile = Image.new("RGB", size, tuple(fill[:3]))
    tile.putalpha(b)
    canvas.alpha_composite(tile, (x0, y0))


def load_font(size):
    """A bold sans, cached, with a fallback if no system font is found."""
    size = max(8, int(round(size)))
    if size in _FONTS:
        return _FONTS[size]
    font = None
    for name in _FONT_NAMES:
        for folder in _FONT_DIRS:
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
