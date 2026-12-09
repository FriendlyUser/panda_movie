"""The cozy dome-igloo set for the Free Snacks medium close-up.

Everything is drawn in the canonical 1920x1080 space and scaled by `k`, the
canvas pixels per canonical pixel. The static picture is rendered once per
output size and cached, so a frame only has to copy it.

Wall: a dome seen from inside. Brick rows are ∩-shaped arcs (centre high, ends
dropping toward the sides) and vertical joints radiate from a vanishing point
above the centre, so the top ends lean gently inward. Blocks are soft ice with
no ink, only blue mortar.

Props: nightstand + glass jar on the far left, lavender rug, puffy butter
cushion behind Blue, and the comic foreground clutter.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

try:
    from . import style
except ImportError:  # pragma: no cover - direct script import
    import style

BASE_W, BASE_H = style.BASE_W, style.BASE_H
SUPERSAMPLE = style.SUPERSAMPLE

INK = style.INK
WHITE = style.WHITE
WHITE_SHADE = style.WHITE_SHADE
PAPER_LINE = style.PAPER_LINE

# Extra prop colours that are not in the shared palette.
GLASS = (201, 232, 238, 190)
GLASS_RIM = (223, 244, 248, 220)
GLASS_CONTENT = (250, 253, 255, 150)
ORANGE_TAN = (232, 178, 122)
ORANGE_TAN_DARK = (196, 141, 92)
BLANKET_BLUE = (126, 155, 211)
BLANKET_PINK = (229, 122, 134)
PAPER = (255, 252, 248, 255)

# (y0, a) for the five horizontal seams, top to bottom.
ROW_BOUNDS = ((-60.0, 200.0), (120.0, 160.0), (300.0, 115.0),
              (470.0, 66.0), (640.0, 22.0))
ROW_WIDTHS = (230.0, 260.0, 290.0, 320.0)
VANISH = (960.0, -900.0)

_SET_CACHE = {}


# ------------------------------------------------------------------ geometry
def _seam(y0, a, x):
    """The ∩ arc y(x) = y0 + a * ((x - 960) / 960) ** 2."""
    return y0 + a * ((x - 960.0) / 960.0) ** 2


def _smoothstep(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _ray_top(xb, yb, y0, a):
    """Follow the ray from the vanishing point through (xb, yb) up to seam y0."""
    def gap(s):
        x = VANISH[0] + (xb - VANISH[0]) * s
        y = VANISH[1] + (yb - VANISH[1]) * s
        return y - _seam(y0, a, x)

    lo, hi = 0.0, 1.0
    for _ in range(20):
        mid = 0.5 * (lo + hi)
        if gap(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    s = 0.5 * (lo + hi)
    return (VANISH[0] + (xb - VANISH[0]) * s,
            VANISH[1] + (yb - VANISH[1]) * s)


def _brick_faces():
    """Every ice block as (canonical polygon, tint in -0.04..0.04)."""
    faces = []
    rng = random.Random(7)
    for row in range(4):
        ytop, atop = ROW_BOUNDS[row]
        ybot, abot = ROW_BOUNDS[row + 1]
        step = ROW_WIDTHS[row]
        offset = 0.5 * step if row % 2 else 0.0
        start = -140.0 + offset
        count = int((BASE_W + 300.0) / step) + 2
        bottoms = [start + i * step for i in range(count)]
        for i in range(len(bottoms) - 1):
            xa, xb = bottoms[i], bottoms[i + 1]
            if xb < -160 or xa > BASE_W + 160:
                continue
            ya, yb = _seam(ybot, abot, xa), _seam(ybot, abot, xb)
            ta = _ray_top(xa, ya, ytop, atop)
            tb = _ray_top(xb, yb, ytop, atop)
            pts = [(xa, ya), (xb, yb), tb]
            samples = 10
            for s in range(samples - 1, 0, -1):
                u = s / float(samples)
                # walk the top seam back from tb to ta
                x = tb[0] + (ta[0] - tb[0]) * u
                pts.append((x, _seam(ytop, atop, x)))
            pts.append(ta)
            faces.append((pts, (rng.random() * 2.0 - 1.0) * 0.04))
    return faces


_FACES = _brick_faces()


# ------------------------------------------------------------------ shading
def _smooth_base(size):
    """Wall and floor gradients, computed small and upscaled (they are smooth)."""
    w, h = size
    nx, ny = 480, 270
    xs = (np.arange(nx) + 0.5) * (BASE_W / nx)
    ys = (np.arange(ny) + 0.5) * (BASE_H / ny)
    X, Y = np.meshgrid(xs, ys)

    light = np.array(style.WALL_LIGHT, dtype=np.float64)
    mid = np.array(style.WALL_MID, dtype=np.float64)
    # The dome's cool rim, and the bright cozy ice that glows behind the penguins.
    edge = np.array((181.0, 208.0, 234.0))
    glow_col = np.array((234.0, 245.0, 254.0))

    t = np.clip((Y + 60.0) / 800.0, 0.0, 1.0)[..., None]
    wall = light + (mid - light) * t

    r = np.hypot((X - 960.0) / 1150.0, (Y - 380.0) / 860.0)
    wall = wall + (edge - wall) * (_smoothstep(0.35, 1.2, r)[..., None]) * 0.92
    # A whisper more vignette in the upper-left and upper-right ice corners, so
    # the dome reads as genuinely curved above the brick rows.
    rc = np.hypot((X - 960.0) / 1080.0, (Y - 420.0) / 760.0)
    upper = 0.5 + 0.5 * np.clip((420.0 - Y) / 420.0, 0.0, 1.0)
    corner = _smoothstep(0.55, 1.25, rc) * upper
    wall = wall + (edge - wall) * corner[..., None] * 0.5
    glow = np.clip(1.0 - r, 0.0, 1.0) ** 1.55
    wall = wall + (glow_col - wall) * glow[..., None] * 0.55

    ybase = 640.0 + 22.0 * ((X - 960.0) / 960.0) ** 2
    tf = np.clip((Y - ybase) / 440.0, 0.0, 1.0)[..., None]
    floor = np.array(style.FLOOR, dtype=np.float64) + (
        np.array(style.FLOOR_SHADE, dtype=np.float64)
        - np.array(style.FLOOR, dtype=np.float64)) * tf
    floor = floor + (np.array((255.0, 255.0, 255.0)) - floor) * 0.12

    wall_img = Image.fromarray(np.clip(wall, 0, 255).astype(np.uint8), "RGB")
    wall_img = wall_img.resize((w, h), Image.BILINEAR).convert("RGBA")
    floor_img = Image.fromarray(np.clip(floor, 0, 255).astype(np.uint8), "RGB")
    floor_img = floor_img.resize((w, h), Image.BILINEAR).convert("RGBA")
    return wall_img, floor_img


def _ellipse(draw, k, cx, cy, rx, ry, fill=None, outline=None, base=style.STROKE_MAIN):
    draw.ellipse([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k],
                 fill=fill, outline=outline,
                 width=style.lw(k, base) if outline is not None else 0)


def _shadow(canvas, k, cx, cy, rx, ry, col=(120, 145, 175, 48), blur=18.0):
    pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a))
           for a in np.linspace(0.0, 2.0 * math.pi, 48, endpoint=False)]
    style.soft_poly(canvas, [(x * k, y * k) for x, y in pts], col, blur * k)


def _clip_soft(canvas, k, clip_pts, fill, blur=10.0, dx=0.0, dy=0.0):
    """A soft shade clipped inside `clip_pts`, revealed on the opposite side."""
    clip = [(x * k, y * k) for x, y in clip_pts]
    band = [((x + dx) * k, (y + dy) * k) for x, y in clip_pts]
    style.clipped_soft_band(canvas, clip, band, fill, blur * k)


# ------------------------------------------------------------------ wall
def _draw_wall(canvas, k):
    w, h = canvas.size
    wall_img, floor_img = _smooth_base((w, h))
    canvas.alpha_composite(wall_img)

    draw = ImageDraw.Draw(canvas, "RGBA")

    # Per-block tint: a whisper of deterministic variation, no ink.
    tints = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tints)
    for pts, tint in _FACES:
        px = [(x * k, y * k) for x, y in pts]
        if tint >= 0:
            col = (255, 255, 255, int(abs(tint) / 0.04 * 26))
        else:
            col = (120, 156, 196, int(abs(tint) / 0.04 * 26))
        tdraw.polygon(px, fill=col)
    canvas.alpha_composite(tints)

    # Radial vertical joints: every joint is a ray from the vanishing point.
    for row in range(4):
        ytop, atop = ROW_BOUNDS[row]
        ybot, abot = ROW_BOUNDS[row + 1]
        step = ROW_WIDTHS[row]
        offset = 0.5 * step if row % 2 else 0.0
        start = -140.0 + offset
        count = int((BASE_W + 300.0) / step) + 2
        for i in range(count):
            xb = start + i * step
            if xb < -120 or xb > BASE_W + 120:
                continue
            yb = _seam(ybot, abot, xb)
            xt, yt = _ray_top(xb, yb, ytop, atop)
            style.stroke(draw, [(xt, yt), (xb, yb)], k, fill=style.MORTAR,
                         width=style.lw(k, 4.0), caps=False)

    # Horizontal seams: 4 px mortar with a 2 px bevel just below.
    for y0, a in ROW_BOUNDS[:4]:
        pts = [(x, _seam(y0, a, x)) for x in np.arange(-40.0, BASE_W + 41.0, 12.0)]
        style.stroke(draw, pts, k, fill=style.MORTAR, width=style.lw(k, 4.0), caps=False)
        hi = [(x, y + 3.0) for x, y in pts]
        style.stroke(draw, hi, k, fill=style.MORTAR_HI, width=style.lw(k, 2.0), caps=False)

    # Ice floor below the curved base seam, clipped by the seam shape.
    floor_pts = [(x, _seam(*ROW_BOUNDS[4], x)) for x in np.arange(-40.0, BASE_W + 41.0, 8.0)]
    floor_pts += [(BASE_W + 40.0, BASE_H + 40.0), (-40.0, BASE_H + 40.0)]
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon([(x * k, y * k) for x, y in floor_pts], fill=255)
    canvas.paste(floor_img, (0, 0), mask)

    # The wall/floor seam, drawn after the floor so it stays crisp.
    base_pts = [(x, _seam(*ROW_BOUNDS[4], x)) for x in np.arange(-40.0, BASE_W + 41.0, 12.0)]
    style.stroke(draw, base_pts, k, fill=style.MORTAR, width=style.lw(k, 4.0), caps=False)
    hi = [(x, y + 2.0) for x, y in base_pts]
    style.stroke(draw, hi, k, fill=style.MORTAR_HI, width=style.lw(k, 2.0), caps=False)


# ------------------------------------------------------------------ props
def _nightstand(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")
    _shadow(canvas, k, 105, 782, 175, 26, (110, 132, 165, 46), 16)

    # Top slab, slightly tipped in perspective.
    top = [(-70, 548), (262, 536), (272, 574), (-70, 588)]
    style.poly(draw, top, k, fill=style.WOOD, outline=INK)
    top_face = [(-70, 548), (262, 536), (266, 550), (-70, 562)]
    style.poly(draw, top_face, k, fill=rgba_light(style.WOOD, 18), outline=None)
    for gx, gy in ((-20, 557), (90, 553), (200, 549)):
        style.stroke(draw, [(gx, gy), (gx + 42, gy - 1.5)], k,
                     fill=(150, 116, 98, 255), width=style.lw(k, 2.5))

    # A soft dark-wood lip right under the tabletop overhang.
    style.soft_poly(canvas, [(x * k, y * k) for x, y in
                            ((-70, 560), (266, 548), (264, 570), (-70, 582))],
                    (92, 63, 52, 115), 6.0 * k)

    # Front apron and drawer.
    front = [(0, 580), (238, 568), (240, 704), (2, 718)]
    style.poly(draw, front, k, fill=style.WOOD_FRONT, outline=INK)
    drawer = [(18, 598), (220, 588), (221, 666), (19, 678)]
    style.poly(draw, drawer, k, fill=style.WOOD, outline=INK, width=style.lw(k, 5.0))
    _ellipse(draw, k, 119, 632, 13, 12, fill=style.WOOD_DARK, outline=INK,
             base=style.STROKE_DETAIL)
    style.stroke(draw, [(114, 627), (117, 624)], k, fill=(236, 216, 196, 255),
                 width=style.lw(k, 3.0))

    # Legs and a low stretcher.
    for lx in (8, 206):
        leg = [(lx, 704), (lx + 30, 702), (lx + 32, 786), (lx + 2, 788)]
        style.poly(draw, leg, k, fill=style.WOOD_DARK, outline=INK)
    style.poly(draw, [(30, 738), (212, 728), (213, 746), (31, 756)], k,
               fill=style.WOOD_FRONT, outline=INK, width=style.lw(k, 5.0))


def rgba_light(col, amount):
    """A palette colour nudged toward white, keeping it opaque."""
    return tuple(min(255, int(c + (255 - c) * amount / 100.0)) for c in col[:3]) + (255,)


def _fishbowl(canvas, k):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    _shadow(layer, k, 95, 562, 56, 10, (110, 132, 165, 40), 7)

    # Rounded bulb + the white contents inside.
    _ellipse(draw, k, 95, 500, 62, 62, fill=GLASS, outline=INK, base=5.0)
    _ellipse(draw, k, 95, 528, 48, 32, fill=GLASS_CONTENT, outline=None)
    _ellipse(draw, k, 95, 448, 44, 10, fill=GLASS_RIM, outline=INK, base=5.0)
    _ellipse(draw, k, 95, 448, 34, 6, fill=(240, 250, 252, 255), outline=None)

    # Curved specular highlight on the left.
    style.stroke(draw, [(64, 470), (56, 500), (63, 532)], k,
                 fill=(255, 255, 255, 225), width=style.lw(k, 6.0))
    _ellipse(draw, k, 72, 462, 6, 8, fill=(255, 255, 255, 230), outline=None)
    canvas.alpha_composite(layer)


def _rug(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")
    _shadow(canvas, k, 930, 936, 592, 78, (116, 138, 170, 44), 22)
    _ellipse(draw, k, 930, 905, 600, 125, fill=style.RUG, outline=INK)
    _ellipse(draw, k, 930, 905, 584, 109, fill=None, outline=style.RUG_RIM,
             base=10.0)

    pts = [(930 + 584 * math.cos(a), 905 + 109 * math.sin(a))
           for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
    clip = [(x * k, y * k) for x, y in pts]
    band = [(930 + 340 * math.cos(a), 892 + 64 * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    style.clipped_soft_band(canvas, clip, [(x * k, y * k) for x, y in band],
                            style.rgba(style.RUG_LIGHT, 150), 24 * k)


_PILLOW_AT = (1365.0, 730.0)


def _pillow_shape():
    """A plump butter cushion, 640 x 465, tipped -9 degrees: a full rounded
    square whose four corners swell into soft pillow ears."""
    w, h = 320.0, 232.5
    ang = math.radians(-9.0)
    ca, sa = math.cos(ang), math.sin(ang)
    cx, cy = _PILLOW_AT

    def place(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    def corner_swell(th):
        dev = min(abs(((th - (math.pi / 4.0 + q * math.pi / 2.0)) + math.pi)
                      % (2.0 * math.pi) - math.pi) for q in range(4))
        return 1.0 + 0.10 * math.exp(-(dev / 0.30) ** 2)

    pts = []
    steps = 96
    for i in range(steps):
        th = 2.0 * math.pi * i / steps
        ct, stt = math.cos(th), math.sin(th)
        x = w * math.copysign(abs(ct) ** 0.62, ct)
        y = h * math.copysign(abs(stt) ** 0.62, stt)
        ear = corner_swell(th)
        pts.append(place(x * ear, y * ear))
    corners = []
    for q in range(4):
        th = math.pi / 4.0 + q * math.pi / 2.0
        ct, stt = math.cos(th), math.sin(th)
        x = w * math.copysign(abs(ct) ** 0.62, ct)
        y = h * math.copysign(abs(stt) ** 0.62, stt)
        corners.append(place(x * corner_swell(th), y * corner_swell(th)))
    return pts, corners


_PILLOW, _PILLOW_CORNERS = _pillow_shape()


def _pillow(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")
    cx, cy = _PILLOW_AT
    _shadow(canvas, k, cx + 55, cy + 238, 330, 38, (116, 138, 170, 46), 18)

    style.poly(draw, _PILLOW, k, fill=style.PILLOW, outline=INK)
    # Warm shade along the bottom-right and a cream highlight on the top-left,
    # both clipped to the cushion.
    _clip_soft(canvas, k, _PILLOW, style.rgba(style.PILLOW_SHADE, 205), 18.0,
               dx=46.0, dy=56.0)
    _clip_soft(canvas, k, _PILLOW, style.rgba(style.PILLOW_LIGHT, 210), 16.0,
               dx=-32.0, dy=-40.0)

    # Gentle warm-gold fold creases radiating in from the four plump corners.
    gold = (196, 158, 91, 215)
    for p0 in _PILLOW_CORNERS:
        p1 = (cx + (p0[0] - cx) * 0.70, cy + (p0[1] - cy) * 0.70)
        mx = 0.5 * (p0[0] + p1[0]) + (p1[1] - p0[1]) * 0.09
        my = 0.5 * (p0[1] + p1[1]) - (p1[0] - p0[0]) * 0.09
        style.stroke(draw, [p0, (mx, my), p1], k, fill=gold,
                     width=style.lw(k, 3.0))
    style.poly(draw, _PILLOW, k, fill=None, outline=INK)


def _paper_ball(canvas, k, cx, cy, r, seed):
    """A hand-drawn crumpled paper ball: a bumpy alternating silhouette, soft
    cool-grey crease facets and short fold strokes, deterministic per seed."""
    draw = ImageDraw.Draw(canvas, "RGBA")
    rng = random.Random(seed)
    n = rng.randint(10, 12)
    pts = []
    for i in range(n):
        a = 2.0 * math.pi * i / n + rng.uniform(-0.10, 0.10)
        if i % 2 == 0:  # convex bump
            rr = r * rng.uniform(0.92, 1.06)
        else:          # concave dent
            rr = r * rng.uniform(0.62, 0.78)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    shape = style.spline_poly(pts, samples_per_seg=5)
    style.poly(draw, shape, k, fill=WHITE, outline=None)
    _clip_soft(canvas, k, shape, style.rgba(WHITE_SHADE, 150), 7.0,
               dx=5.0, dy=6.0)

    # Two or three soft cool-grey crease facets, built from the smooth boundary
    # so every vertex sits on (or inside) the ball.
    m = len(shape)
    facet = (216, 226, 238, 220)
    for _ in range(rng.randint(2, 3)):
        i0 = rng.randrange(m)
        i1 = (i0 + rng.randint(max(2, m // 22), max(3, m // 9))) % m
        p0 = (float(shape[i0][0]), float(shape[i0][1]))
        p1 = (float(shape[i1][0]), float(shape[i1][1]))
        g = rng.uniform(0.30, 0.55)
        c0 = (cx + (p0[0] - cx) * g, cy + (p0[1] - cy) * g)
        c1 = (cx + (p1[0] - cx) * g, cy + (p1[1] - cy) * g)
        style.poly(draw, [(cx, cy), c0, p0, p1, c1], k, fill=facet, outline=None)

    # Short interior fold strokes in the paper-line grey.
    for _ in range(rng.randint(3, 4)):
        a0 = rng.uniform(0.0, 2.0 * math.pi)
        a1 = a0 + rng.uniform(0.5, 1.4)
        r0, r1 = r * rng.uniform(0.15, 0.35), r * rng.uniform(0.55, 0.80)
        style.stroke(draw, [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)),
                            (cx + r1 * math.cos(a0 + 0.12), cy + r1 * math.sin(a0 + 0.12)),
                            (cx + (r1 - r0) * 0.8 * math.cos(a1),
                             cy + (r1 - r0) * 0.8 * math.sin(a1))],
                     k, fill=PAPER_LINE, width=style.lw(k, 3.0))

    style.poly(draw, shape, k, fill=None, outline=INK, width=style.lw(k, 5.0))


def _sheet(canvas, k, cx, cy, w, h, angle_deg):
    draw = ImageDraw.Draw(canvas, "RGBA")
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    quad = [tr(-w / 2, -h / 2), tr(w / 2, -h / 2), tr(w / 2, h / 2), tr(-w / 2, h / 2)]
    style.poly(draw, quad, k, fill=PAPER, outline=INK, width=style.lw(k, 5.0))
    for i in range(4):
        y = -h / 2 + (i + 1) * h / 5.0
        style.stroke(draw, [tr(-w / 2 + 16, y), tr(w / 2 - 16, y)], k,
                     fill=PAPER_LINE, width=style.lw(k, 3.0))


def _capsule_pts(p0, p1, r, steps=18):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ang = math.atan2(dy, dx)
    pts = []
    for i in range(steps + 1):
        a = ang - math.pi / 2 + math.pi * i / steps
        pts.append((p0[0] + r * math.cos(a), p0[1] + r * math.sin(a)))
    for i in range(steps + 1):
        a = ang + math.pi / 2 + math.pi * i / steps
        pts.append((p1[0] + r * math.cos(a), p1[1] + r * math.sin(a)))
    return pts


def _box(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")
    _shadow(canvas, k, 140, 1005, 165, 30, (110, 132, 165, 44), 14)

    # Dark card interior behind the open top.
    style.poly(draw, [(8, 930), (212, 916), (292, 936), (84, 952)], k,
               fill=style.rgba(style.CARD_DARK, 255), outline=None)
    # Back flap.
    style.poly(draw, [(8, 930), (28, 856), (194, 870), (212, 916)], k,
               fill=style.CARD, outline=INK)
    # Front face and right side.
    style.poly(draw, [(6, 928), (212, 914), (216, 1080), (2, 1080)], k,
               fill=style.CARD, outline=INK)
    style.poly(draw, [(212, 914), (292, 936), (298, 1080), (216, 1080)], k,
               fill=style.CARD_DARK, outline=INK)
    style.stroke(draw, [(14, 990), (210, 976)], k, fill=(150, 116, 82, 255),
                 width=style.lw(k, 3.0))
    style.stroke(draw, [(108, 920), (110, 1080)], k, fill=(188, 152, 112, 255),
                 width=style.lw(k, 3.0))

    # A warm inner shadow on the box's back wall, behind the crumpled paper.
    _clip_soft(canvas, k, [(10, 928), (30, 858), (192, 872), (210, 914)],
               (116, 82, 58, 135), 9.0, dx=10.0, dy=12.0)

    # Crumpled green paper spilling out of the open top.
    green = style.spline_poly([(52, 918), (58, 866), (102, 842), (146, 860),
                               (176, 892), (166, 924), (120, 934), (76, 934)],
                              samples_per_seg=5)
    style.poly(draw, green, k, fill=style.GREEN, outline=INK)
    _clip_soft(canvas, k, green, style.rgba(style.GREEN_DARK, 200), 8.0,
               dx=-7.0, dy=-8.0)
    for pts in ([(78, 880), (104, 900), (128, 878)], [(120, 862), (146, 888), (162, 912)]):
        style.stroke(draw, pts, k, fill=style.GREEN_DARK,
                     width=style.lw(k, 4.0))
    _paper_ball(canvas, k, 168, 916, 27, 41)

    # Front lip folded down over the opening.
    style.poly(draw, [(6, 928), (212, 914), (212, 940), (10, 954)], k,
               fill=style.rgba(style.CARD, 255), outline=INK, width=style.lw(k, 5.0))


def _bean(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")
    pts = _capsule_pts((734, 1060), (786, 1046), 17)
    style.poly(draw, pts, k, fill=style.GREEN, outline=INK,
               width=style.lw(k, style.STROKE_DETAIL))
    style.stroke(draw, [(742, 1055), (776, 1046)], k, fill=rgba_light(style.GREEN, 60),
                 width=style.lw(k, 5.0))


def _candy(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")
    body = [(1120 + 38 * math.cos(a), 1032 + 24 * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    style.poly(draw, body, k, fill=style.CANDY, outline=INK,
               width=style.lw(k, style.STROKE_MAIN))
    _clip_soft(canvas, k, body, style.rgba((176, 62, 72), 180), 7.0,
               dx=-5.0, dy=-6.0)
    for sign in (-1, 1):
        tip = (1120 + sign * 86, 1032 + sign * 3)
        flare = [(1120 + sign * 30, 1012), tip,
                 (1120 + sign * 34, 1024), (1120 + sign * 44, 1028),
                 (1120 + sign * 34, 1032), (1120 + sign * 46, 1040),
                 (1120 + sign * 32, 1042), (1120 + sign * 52, 1052),
                 (1120 + sign * 30, 1052)]
        style.poly(draw, flare, k, fill=style.CANDY, outline=INK,
                   width=style.lw(k, 5.0))
    _ellipse(draw, k, 1108, 1024, 9, 6, fill=(255, 236, 236, 255), outline=None)


def _tape_roll(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")
    _shadow(canvas, k, 1545, 1072, 68, 15, (110, 132, 165, 40), 8)
    _ellipse(draw, k, 1545, 1040, 70, 47, fill=ORANGE_TAN, outline=INK)
    _ellipse(draw, k, 1545, 1040, 30, 18, fill=ORANGE_TAN_DARK, outline=INK,
             base=style.STROKE_DETAIL)
    _ellipse(draw, k, 1545, 1040, 20, 11, fill=style.FLOOR_SHADE, outline=None)
    style.stroke(draw, [(1504, 1016), (1494, 1038), (1502, 1058)], k,
                 fill=rgba_light(ORANGE_TAN, 45), width=style.lw(k, 5.0))


def _blanket_roll(canvas, k):
    """A clean horizontal blue mat in the bottom-right corner, its pink-red
    spiral end facing left into the room."""
    draw = ImageDraw.Draw(canvas, "RGBA")
    _shadow(canvas, k, 1810, 1080, 178, 24, (110, 132, 165, 42), 12)

    mat = _capsule_pts((1718, 1030), (1960, 1030), 52)
    style.poly(draw, mat, k, fill=BLANKET_BLUE, outline=INK)
    _clip_soft(canvas, k, mat, style.rgba((88, 112, 166), 185), 9.0,
               dx=-8.0, dy=-14.0)

    # Soft pink-red bands run across the roll, kept short so they stay inside.
    for cx in (1800.0, 1888.0):
        style.stroke(draw, [(cx - 5, 988), (cx + 5, 1072)], k,
                     fill=BLANKET_PINK, width=style.lw(k, 14.0))

    # The spiral end cap on the left, facing the room.
    cx, cy = 1718, 1030
    _ellipse(draw, k, cx, cy, 30, 52, fill=BLANKET_BLUE, outline=INK)
    for i in range(3):
        rx, ry = 24 - i * 7.5, 43 - i * 13.5
        draw.arc([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k],
                 start=95, end=445, fill=BLANKET_PINK,
                 width=style.lw(k, 6.5))
    _ellipse(draw, k, cx, cy, 9, 9, fill=BLANKET_PINK, outline=INK,
             base=style.STROKE_DETAIL)


def _clutter(canvas, k):
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Red ball just left of the box.
    _shadow(canvas, k, 60, 854, 26, 7, (110, 132, 165, 40), 5)
    _ellipse(draw, k, 60, 830, 24, 24, fill=style.CANDY, outline=INK,
             base=style.STROKE_MAIN)
    _clip_soft(canvas, k, [(84 * math.cos(a) + 60, 24 * math.sin(a) + 830)
                           for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)],
               style.rgba((176, 62, 72), 180), 5.0, dx=-4.0, dy=-5.0)
    _ellipse(draw, k, 52, 820, 7, 6, fill=(255, 236, 236, 255), outline=None)

    _box(canvas, k)
    _paper_ball(canvas, k, 240, 880, 30, 11)
    _paper_ball(canvas, k, 960, 1004, 26, 23)
    _paper_ball(canvas, k, 1185, 1008, 22, 37)

    _sheet(canvas, k, 440, 1022, 152, 100, -8.0)
    _sheet(canvas, k, 575, 1038, 160, 106, 6.0)

    _bean(canvas, k)
    _candy(canvas, k)
    _tape_roll(canvas, k)
    _blanket_roll(canvas, k)


# ------------------------------------------------------------------ public
def draw_set(canvas, k):
    """Draw the whole static set directly onto an RGBA canvas at scale `k`."""
    _draw_wall(canvas, k)
    _nightstand(canvas, k)
    _fishbowl(canvas, k)
    _rug(canvas, k)
    _pillow(canvas, k)
    _clutter(canvas, k)


def get_background(size=(BASE_W, BASE_H)):
    """A cached RGBA set image at `size * SUPERSAMPLE`; callers `.copy()` it."""
    key = (int(size[0]), int(size[1]))
    if key not in _SET_CACHE:
        w, h = key
        cw, ch = int(round(w * SUPERSAMPLE)), int(round(h * SUPERSAMPLE))
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        k = cw / float(BASE_W)
        draw_set(canvas, k)
        _SET_CACHE[key] = canvas
    return _SET_CACHE[key]
