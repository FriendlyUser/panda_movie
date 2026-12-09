"""Procedural chibi penguin rig for the Free Snacks comic look.

One local unit is `2 * scale` canonical pixels, so the 300-unit standing
height is 600 canonical px at `scale=1` and the pair fills the frame the way
the reference comic does.  Every shape is built in local units, transformed
once, and drawn in canonical space through `style`, which keeps line weights
and soft shading identical at any render scale.
"""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw

try:  # works both as `snacks.penguin` and with `film/snacks` on sys.path
    from . import style
except ImportError:  # pragma: no cover - direct script import
    import style

PI = math.pi

# ------------------------------------------------------------------ geometry
# Smooth egg silhouette, facing +x.  The little three-point notch at the lower
# back is the tail stub; everything else is one continuous bean with no waist.
BODY_KEYS = np.array([
    (0, -300), (50, -295), (88, -272), (110, -235), (114, -205), (118, -168),
    (126, -120), (132, -72), (132, -55), (128, -24), (108, 0), (64, 14), (0, 19),
    (-64, 14), (-108, 0), (-124, 3), (-148, -6), (-130, -24),
    (-132, -55), (-132, -72), (-126, -120), (-118, -168), (-114, -205),
    (-110, -235), (-88, -272), (-50, -295),
], dtype=float)

# Heart-topped white face that flows into the belly.  Biased toward +x, with
# the heart dip at (22, -236).  Never outlined: it is a colour-to-colour seam.
MASK_KEYS = np.array([
    (22, -236), (50, -262), (86, -252), (104, -222), (107, -190), (101, -160),
    (106, -120), (116, -70), (112, -28), (92, 0), (40, 12), (0, 14),
    (-40, 10), (-80, -6), (-96, -40), (-98, -90), (-86, -140), (-72, -170),
    (-74, -205), (-62, -240), (-26, -262), (4, -254),
], dtype=float)

# Plump rounded down-pointing beak: soft dome across the top (y=-188) and a
# lower tip (24,-161), so it reads as a squishy chibi button rather than a wedge.
BEAK_KEYS = np.array([
    (8, -188), (16, -191), (32, -191), (40, -188), (40, -180), (36, -171),
    (30, -165), (24, -161), (18, -165), (12, -171), (8, -180),
], dtype=float)


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _ellipse(cx, cy, rx, ry, tilt=0.0, samples=28):
    """A smooth ellipse as (n, 2), optionally rotated by `tilt` radians."""
    a = np.linspace(0.0, 2.0 * PI, samples, endpoint=False)
    x, y = rx * np.cos(a), ry * np.sin(a)
    if tilt:
        c, s = math.cos(tilt), math.sin(tilt)
        x, y = x * c - y * s, x * s + y * c
    return np.stack([cx + x, cy + y], axis=1)


def _rotate_about(points, pivot, angle):
    p = np.asarray(points, dtype=float)
    if not angle:
        return p
    c, s = math.cos(angle), math.sin(angle)
    x, y = p[:, 0] - pivot[0], p[:, 1] - pivot[1]
    return np.stack([pivot[0] + x * c - y * s, pivot[1] + x * s + y * c], axis=1)


def _trim_around_root(path, anchor, radius):
    """The middle run of a paddle outline that lies outside the shoulder disc.

    A flipper drawn over the belly keeps its ink only beyond the root, so the
    shoulder blends into the body with no cutoff line.
    """
    p = np.asarray(path, dtype=float)
    outside = np.flatnonzero(np.linalg.norm(p - np.asarray(anchor, dtype=float), axis=1) > radius)
    if len(outside) == 0:
        return p
    return p[outside[0]:outside[-1] + 1]


def _tile_bounds(points, width, height, pad):
    p = np.asarray(points, dtype=float)
    lo, hi = p.min(axis=0) - pad, p.max(axis=0) + pad
    x0, y0 = max(0, int(math.floor(lo[0]))), max(0, int(math.floor(lo[1])))
    x1 = min(width, int(math.ceil(hi[0])) + 1)
    y1 = min(height, int(math.ceil(hi[1])) + 1)
    return x0, y0, x1, y1


def _clip_fill(canvas, clip_px, shape_px, fill):
    """A hard-edged shape painted only where it overlaps `clip_px`."""
    clip = np.asarray(clip_px, dtype=float)
    shape = np.asarray(shape_px, dtype=float)
    if len(clip) < 3 or len(shape) < 3:
        return
    x0, y0, x1, y1 = _tile_bounds(np.vstack([clip, shape]), canvas.width, canvas.height, 1)
    if x1 <= x0 or y1 <= y0:
        return
    size = (x1 - x0, y1 - y0)

    def shift(points):
        return [(float(x - x0), float(y - y0)) for x, y in points]

    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(shift(clip), fill=255)
    inside = Image.new("L", size, 0)
    ImageDraw.Draw(inside).polygon(shift(shape), fill=255)
    mask = ImageChops.multiply(mask, inside)

    colour = style.rgba(fill)
    if colour[3] < 255:
        mask = mask.point(lambda v: v * colour[3] // 255)
    tile = Image.new("RGBA", size, colour[:3] + (255,))
    tile.putalpha(mask)
    canvas.alpha_composite(tile, (x0, y0))


# ------------------------------------------------------------------ flippers
# shoulder, control, tip, root width, tip width (local units)
FLIPPERS = {
    "rest": ((98, -150), (130, -108), (122, -50), 46, 36),
    "gesture": ((96, -145), (148, -146), (192, -164), 46, 36),
    # The reference whisper: the back (-x) arm crosses the chest to the beak.
    "to_beak": ((-92, -135), (-26, -108), (28, -162), 40, 28),
    "point": ((96, -142), (146, -142), (186, -162), 46, 34),
    "reach_in": ((98, -146), (58, -190), (8, -146), 46, 34),
    "out": ((98, -150), (150, -166), (178, -214), 46, 36),
}
FAR_FLIPPERS = {
    "rest": ((-104, -150), (-136, -108), (-124, -52), 46, 36),
    "gesture": ((-96, -142), (-132, -84), (-152, -24), 46, 36),
    "to_beak": ((-92, -135), (-26, -108), (28, -162), 40, 28),
    "point": ((-104, -146), (-174, -150), (-236, -128), 46, 36),
    # Blue's back arm sweeps forward across his chest/belly toward Pink (below the beak).
    "reach_in": ((-106, -124), (-36, -96), (38, -104), 44, 30),
    "out": ((-104, -150), (-152, -166), (-178, -210), 46, 36),
    "behind_head": ((-98, -145), (-148, -196), (-82, -238), 48, 38),
}
CROSSED_NEAR = ((100, -138), (20, -120), (-50, -94), 44, 30)
CROSSED_FAR = ((-96, -140), (-10, -130), (56, -104), 44, 30)
BEHIND_HEAD_NEAR = ((96, -145), (148, -196), (82, -238), 48, 38)


def _paddle(shoulder, control, tip, w0, w1):
    """Return a tapered, round-tipped paddle outline in local units."""
    spine = style.spline_poly(np.array([shoulder, control, tip], dtype=float),
                              samples_per_seg=9, closed=False)
    if len(spine) < 3:
        return np.asarray([shoulder, control, tip], dtype=float)
    delta = np.gradient(spine, axis=0)
    length = np.hypot(delta[:, 0], delta[:, 1])
    length[length == 0] = 1.0
    tangent = delta / length[:, None]
    normal = np.stack([-tangent[:, 1], tangent[:, 0]], axis=1)
    u = np.linspace(0.0, 1.0, len(spine))
    width = w0 + (w1 - w0) * (u ** 1.25)
    side_a = spine + normal * (width * 0.5)[:, None]
    side_b = spine - normal * (width * 0.5)[:, None]

    radius = w1 * 0.5
    angles = np.linspace(0.0, PI, 10)[1:-1]
    cap = (spine[-1]
           + radius * np.cos(angles)[:, None] * normal[-1]
           + radius * np.sin(angles)[:, None] * tangent[-1])
    keep = np.vstack([side_a, cap, side_b[::-1]])
    return keep


# ------------------------------------------------------------------ drawing
def draw_penguin(canvas, k, gx, gy, scale=1.0, palette=style.PINK, pose=None):
    """Draw one chibi penguin with its ground contact at canonical `(gx, gy)`.

    `k` is canvas pixels per canonical pixel, `scale` is the character size
    (standing height 300 local units -> 600 canonical px at 1.0), and `pose`
    is the optional dict documented in `snacks_art_bible.md`.
    """
    pose = dict(pose or {})
    facing = -1 if pose.get("facing", 1) < 0 else 1
    stance = pose.get("stance", "stand")
    sitting = stance == "sit"
    lean = math.radians(float(pose.get("lean", 0.0)))
    head_tilt = math.radians(float(pose.get("head_tilt", 0.0)))
    squash = pose.get("squash", (1.0, 1.0))
    breath = _clamp(float(pose.get("breath", 0.0)))
    look = pose.get("look", (0.0, 0.0))
    eyes = pose.get("eyes", "open")
    blink = _clamp(float(pose.get("blink", 0.0)))
    brows = pose.get("brows", "none")
    mouth = pose.get("mouth", "closed")
    tap = _clamp(float(pose.get("tap", 0.0)))
    kick = _clamp(float(pose.get("kick", 0.0)))
    blush = _clamp(float(pose.get("blush", 0.55)))
    if pose.get("lashes") is None:
        lashes = tuple(palette["body"]) == tuple(style.PINK["body"])
    else:
        lashes = bool(pose.get("lashes"))

    # The whole rig is scaled about the ground point; the seated pose is a
    # shorter, rounder body, not a different character.
    sx = (1.02 if sitting else 1.0) * float(squash[0])
    sy = (0.93 if sitting else 1.0) * float(squash[1])
    sx *= 1.0 + 0.03 * breath

    def T(points):
        p = np.array(points, dtype=float, copy=True).reshape(-1, 2) * L
        p[:, 0] *= sx
        p[:, 1] *= sy
        if lean:
            c, s = math.cos(lean), math.sin(lean)
            x, y = p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c
            p = np.stack([x, y], axis=1)
        p[:, 0] *= facing
        p[:, 0] += gx
        p[:, 1] += gy
        return p

    def H(points):
        p = np.array(points, dtype=float, copy=True).reshape(-1, 2)
        if head_tilt:
            c, s = math.cos(head_tilt), math.sin(head_tilt)
            px, py = 20.0, -170.0
            x, y = p[:, 0] - px, p[:, 1] - py
            p[:, 0] = px + x * c - y * s
            p[:, 1] = py + x * s + y * c
        return p

    def TH(points):
        return T(H(points))

    body = style.rgba(palette["body"])
    shade = style.rgba(palette["shade"])
    light = style.rgba(palette["light"])
    L = 2.0 * scale
    unit_px = L * k
    radial = unit_px * math.sqrt(max(0.01, sx * sy))
    draw = ImageDraw.Draw(canvas)

    def blur_of(local_px):
        return max(2.0, local_px * unit_px)

    def flipper_pose(name):
        return FLIPPERS.get(name, FLIPPERS["rest"])

    def far_flipper(name):
        return FAR_FLIPPERS.get(name, FAR_FLIPPERS["rest"])

    def draw_paddle(spec, seamless=False):
        shoulder, control, tip, w0, w1 = spec
        path = _paddle(shoulder, control, tip, w0, w1)
        path_c = T(path)
        style.poly(draw, path_c, k, fill=body, outline=None)

        if not seamless:
            # A soft shade patch partway down the paddle: keeping it clear of
            # the open root avoids a hard colour step where the flipper meets
            # the body.  Seamless arms skip it entirely so the shoulder stays
            # exact `body` colour with no blurred halo over the outline.
            root_x = shoulder[0] + (control[0] - shoulder[0]) * 0.35
            root_y = shoulder[1] + (control[1] - shoulder[1]) * 0.35
            root = _ellipse(root_x, root_y, 10, 13)
            style.clipped_soft_band(canvas, path_c * k, T(root) * k, style.rgba(shade, 215),
                                    blur_of(7))
        if seamless:
            # Flippers that cross the belly keep their outline, except right at
            # the shoulder where it blends into the body: no cutoff line there.
            keep = _trim_around_root(path_c, T(np.array([shoulder]))[0], 30.0 * L)
            style.stroke(draw, keep, k, width=style.lw(k), caps=True)
        else:
            style.stroke(draw, path_c, k, width=style.lw(k), caps=False)

    def draw_flipper(name, near, seamless=False):
        if name == "crossed":
            spec = CROSSED_NEAR if near else CROSSED_FAR
        elif name == "behind_head":
            spec = BEHIND_HEAD_NEAR if near else FAR_FLIPPERS["behind_head"]
        elif near:
            spec = flipper_pose(name)
        else:
            spec = far_flipper(name)
        draw_paddle(spec, seamless)

    def draw_foot(cx, cy, rx, ry, tilt, card, near):
        outer = _ellipse(cx, cy, rx, ry, tilt)
        inner = _ellipse(cx, cy - 6, max(2, rx - 2), max(2, ry - 10), tilt)
        if near and stance == "stand" and tap:
            heel = (cx - rx, cy)
            angle = -math.radians(20.0) * tap
            outer = _rotate_about(outer, heel, angle)
            inner = _rotate_about(inner, heel, angle)
        outer_c, inner_c = T(outer), T(inner)
        style.poly(draw, outer_c, k, fill=style.BEAK_SHADE, outline=None)
        style.poly(draw, inner_c, k, fill=card, outline=None)
        style.poly(draw, outer_c, k, fill=None, outline=style.INK)

    def draw_flat_eye(ex, ey, rx, ry, outer_sign):
        """Glossy open eye, optionally lidded by `half`/`blink`."""
        scale_eye = 1.2 if eyes == "wide" else 1.0
        erx, ery = rx * scale_eye, ry * scale_eye
        oval = TH(_ellipse(ex, ey, erx, ery))
        style.poly(draw, oval, k, fill=style.EYE, outline=None)

        light_scale = radial * scale_eye
        for ox, oy, radius in ((-3, -5, 5.5), (4, 5, 2.2)):
            p = TH(np.array([[ex + ox, ey + oy]], dtype=float))[0] * k
            r = radius * light_scale
            draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=style.WHITE)

        if eyes == "wide":
            for ox, oy, radius in ((-5, -7, 3.2), (5, 6, 2.0)):
                p = TH(np.array([[ex + ox, ey + oy]], dtype=float))[0] * k
                r = radius * light_scale
                star = np.array([
                    (0, -r), (r * 0.26, -r * 0.26), (r, 0), (r * 0.26, r * 0.26),
                    (0, r), (-r * 0.26, r * 0.26), (-r, 0), (-r * 0.26, -r * 0.26),
                ]) + p
                draw.polygon([(float(a), float(b)) for a, b in star], fill=style.WHITE)

        coverage = 0.45 if eyes == "half" else 0.0
        if blink > 0.0:
            coverage = max(coverage, min(0.95, blink))
        beak_dir = -1 if ex > 24 else 1
        if coverage > 0.02:
            y0 = ey - ery + 2.0 * ery * coverage
            xl, xr = ex - erx * 1.55, ex + erx * 1.55
            if eyes == "half" and brows != "grumpy":
                # Playful half-lid: nearly horizontal with a gentle cheeky bow,
                # so a smirk reads cheeky instead of furious.
                slope = 0.05 * beak_dir
                lid = style.spline_poly(
                    np.array([[xl, y0 + slope * (xl - ex)],
                              [ex, y0 - 2.0],
                              [xr, y0 + slope * (xr - ex)]]),
                    samples_per_seg=10, closed=False)
            else:
                # Grumpy (or a blink): the sharp inward-slanted annoyed lid.
                slope = 0.22 * beak_dir
                lid = np.array([[xl, y0 + slope * (xl - ex)],
                                [xr, y0 + slope * (xr - ex)]])
            cover = np.vstack([lid, [[xr, ey - ery * 3.2], [xl, ey - ery * 3.2]]])
            _clip_fill(canvas, mask_c * k, TH(cover) * k, style.WHITE)
            style.stroke(draw, TH(lid), k, width=style.lw(k, style.STROKE_DETAIL))

            if lashes and eyes == "half" and blink < 0.55 and brows != "grumpy":
                outer_x = ex - beak_dir * erx * 0.93
                outer_y = y0 + slope * (outer_x - ex)
                _lash(outer_x, outer_y, outer_sign=-beak_dir, base_up=0.0)
        elif lashes:
            outer_x = ex + outer_sign * erx * 0.76
            outer_y = ey - ery * 0.55
            _lash(outer_x, outer_y, outer_sign=outer_sign, base_up=0.0)

    def _lash(ex, ey, outer_sign, base_up=0.0):
        """Two short curved lashes flicking out and up from an eye corner."""
        for out, up, drop in ((8.0, 7.0, 0.0), (6.5, 5.6, 3.4)):
            start = np.array([[ex, ey + drop - base_up]])
            mid = np.array([[ex + outer_sign * out * 0.55,
                             ey + drop - base_up - up * 0.52]])
            tip = np.array([[ex + outer_sign * out,
                             ey + drop - base_up - up]])
            style.stroke(draw, TH(np.vstack([start, mid, tip])), k,
                         width=style.lw(k, style.STROKE_DETAIL))

    def draw_arc_eye(ex, ey, rx, ry, happy=False):
        """A soft five-point arc: closed ‿, or happy ∩, with round caps."""
        outer = 1 if ex > 24 else -1
        half = 13.0
        if happy:
            ys = (ry * 0.26, -ry * 0.14, -ry * 0.30, -ry * 0.14, ry * 0.26)
        else:
            ys = (-ry * 0.14, ry * 0.14, ry * 0.28, ry * 0.14, -ry * 0.14)
        xs = (-half, -half * 0.52, 0.0, half * 0.52, half)
        pts = np.array([[ex + outer * x, ey + y] for x, y in zip(xs, ys)])
        style.stroke(draw, TH(style.spline_poly(pts, samples_per_seg=12, closed=False)), k,
                     width=style.lw(k, 4.6))
        if not happy:
            tick_start = pts[-1] if outer > 0 else pts[0]
            tick_end = tick_start + np.array([outer * 6.5, -6.0])
            style.stroke(draw, TH(np.array([tick_start, tick_end])), k,
                         width=style.lw(k, style.STROKE_DETAIL))

    def _brow_curve(ex, y0, direction, y_outer, y_inner, arch, half=13.0):
        """Five smooth control points from the outer end to the inner end."""
        xs = np.linspace(-direction * half, direction * half, 5)
        ys = np.linspace(y_outer, y_inner, 5)
        ys[1:4] += arch * np.array([0.55, 1.0, 0.55])
        return np.array([[ex + x, y0 + y] for x, y in zip(xs, ys)])

    def draw_brow(ex, ey, ry, kind, near):
        if kind == "none":
            return
        direction = -1 if ex > 24 else 1
        y0 = ey - ry - 22.0
        if kind == "grumpy":
            # inner ends low, slanting down toward the beak, with a soft bow
            pts = _brow_curve(ex, y0, direction, -4.0, 5.0, -1.2)
        elif kind == "sly":
            # Playful sneaky: a small raised arch, not an angry furrow.
            pts = _brow_curve(ex, y0 - 2.0, direction, 3.0, 1.0, -5.0)
        elif kind == "up":
            pts = _brow_curve(ex, y0, direction, 2.0, 2.0, -6.5)
        elif kind == "raised_one":
            if not near:
                # far brow: flat, angled slightly downward toward the beak
                pts = _brow_curve(ex, y0, direction, -1.0, 4.0, -0.8)
            else:
                # near brow: one smooth high ∩ arch
                pts = _brow_curve(ex, y0, direction, 2.0, 2.0, -8.0)
        else:
            pts = _brow_curve(ex, y0, direction, 2.0, 2.0, -2.0)
        style.stroke(draw, TH(style.spline_poly(pts, samples_per_seg=12, closed=False)), k,
                     width=style.lw(k, style.STROKE_DETAIL))

    def _beak_highlight(beak_c):
        """A soft warm-cream crescent along the upper-left beak dome."""
        hi = TH(_ellipse(16.0, -186.0, 8.0, 2.8, tilt=-0.35))
        style.clipped_soft_band(canvas, beak_c * k, hi * k,
                                (255, 224, 180, 170), blur_of(1.8))

    def draw_beak_open(drop, shift):
        lower = -163.0 + drop
        widen = 1.0 + 0.10 * min(1.0, drop / 12.0)

        def q(x, y):
            return (24.0 + (x - 24.0) * widen + shift, y)

        cavity = np.array([
            q(8, -185), q(24, -188), q(40, -185),
            q(43, -179), q(43, -174),
            q(40, -169 + drop * 0.20),
            q(34, lower + 3), q(24, lower + 5), q(14, lower + 3),
            q(8, -169 + drop * 0.20),
            q(5, -174), q(5, -179),
        ])
        cavity_c = TH(style.spline_poly(cavity, samples_per_seg=10, closed=True))
        style.poly(draw, cavity_c, k, fill=style.MOUTH, outline=style.INK)

        tongue = TH(_ellipse(24 + shift, lower - 2, 8.2, 5.4))
        _clip_fill(canvas, cavity_c * k, tongue * k, style.TONGUE)

        beak_c = TH(style.spline_poly(BEAK_KEYS, samples_per_seg=12, closed=True))
        style.poly(draw, beak_c, k, fill=style.BEAK, outline=None)
        lower_band = TH(np.array([[-12, -179], [60, -179], [60, -145], [-12, -145]]))
        _clip_fill(canvas, beak_c * k, lower_band * k, style.BEAK_SHADE)
        _beak_highlight(beak_c)
        style.poly(draw, beak_c, k, fill=None, outline=style.INK)

    def draw_beak_closed():
        beak_c = TH(style.spline_poly(BEAK_KEYS, samples_per_seg=12, closed=True))
        style.poly(draw, beak_c, k, fill=style.BEAK, outline=None)
        lower_band = TH(np.array([[-12, -177], [60, -177], [60, -145], [-12, -145]]))
        _clip_fill(canvas, beak_c * k, lower_band * k, style.BEAK_SHADE)
        _beak_highlight(beak_c)
        style.poly(draw, beak_c, k, fill=None, outline=style.INK)

    # -------------------------------------------------------------- pose names
    flippers = pose.get("flippers")
    near_name = pose.get("flipper_near")
    far_name = pose.get("flipper_far")
    if flippers:
        if flippers in ("crossed", "behind_head", "out"):
            near_name = near_name or flippers
            far_name = far_name or flippers
        else:
            near_name = near_name or flippers
    near_name = near_name or "rest"
    far_name = far_name or "rest"

    # The whisper pose in the reference is the *back* arm crossing the chest to
    # the beak, while the facing arm rests.  Whichever side names "to_beak", the
    # facing arm therefore hangs at rest and the back arm is laid over the face.
    to_beak = near_name == "to_beak" or far_name == "to_beak"
    if near_name == "to_beak":
        near_name = "rest"
    if far_name == "to_beak":
        far_name = "rest"

    # --------------------------------------------------------------- contact shadow
    shadow_rx = 160 if sitting else 150
    shadow = _ellipse(0, 10, shadow_rx, 22)
    style.soft_poly(canvas, T(shadow) * k, style.rgba((64, 52, 78), 58), blur_of(11))

    # --------------------------------------------------------------- far layer
    if stance == "stand":
        draw_foot(-52, 22, 36, 14, 0.0, style.BEAK, near=False)
    if far_name not in ("crossed", "reach_in"):
        draw_flipper(far_name, near=False)
    # Outward near flippers are laid in before the body too, so the egg hides
    # the open root and there is no ink seam or colour step at the shoulder.
    if near_name in ("behind_head", "rest", "gesture", "point", "out"):
        draw_flipper(near_name, near=True)

    # --------------------------------------------------------------- crown tuft
    tuft_shapes = []
    for base_x, length in ((-8.0, 18.0), (4.0, 23.0), (16.0, 16.0)):
        leaf = np.array([
            [base_x + 9.5, -298.0],
            [base_x + 5.0, -298.0 - length * 0.50],
            [base_x - 4.0 - length * 0.50, -298.0 - length],
            [base_x - 11.5, -298.0 - length * 0.45],
            [base_x - 9.5, -298.0],
        ])
        tuft_shapes.append(TH(style.spline_poly(leaf, samples_per_seg=10, closed=True)))
    for shape in tuft_shapes:
        style.poly(draw, shape, k, fill=body, outline=style.INK)

    # --------------------------------------------------------------- the egg
    body_c = T(style.spline_poly(BODY_KEYS, samples_per_seg=16, closed=True))
    style.poly(draw, body_c, k, fill=body, outline=style.INK)

    # Fill the tuft again so no ink seam slices across the crown where the
    # feathers meet the head.
    for shape in tuft_shapes:
        style.poly(draw, shape, k, fill=body, outline=None)

    # Soft clipped cel shading: back/lower band, crown highlight.
    back_band = np.array([
        [-175, -320], [-40, -320], [-58, -260], [-84, -180], [-96, -100],
        [-80, -20], [-58, 40], [-175, 120],
    ])
    style.clipped_soft_band(canvas, body_c * k, T(back_band) * k, shade, blur_of(15))
    crown = np.array([
        [-82, -299], [-32, -322], [22, -322], [62, -299], [51, -279],
        [12, -292], [-38, -286],
    ])
    style.clipped_soft_band(canvas, body_c * k, T(crown) * k, style.rgba(light, 235),
                            blur_of(13))

    # Huge heart face, flowing into the belly.  No outline on the seam.
    mask_c = T(style.spline_poly(MASK_KEYS, samples_per_seg=14, closed=True))
    _clip_fill(canvas, body_c * k, mask_c * k, style.WHITE)

    belly_band = np.array([
        [-90, -32], [-66, 6], [0, 20], [66, 10], [98, -20], [80, -44],
        [38, -6], [-30, -2],
    ])
    style.clipped_soft_band(canvas, mask_c * k, T(belly_band) * k,
                            style.WHITE_SHADE, blur_of(12))

    # --------------------------------------------------------------- near feet
    if stance == "sit":
        draw_foot(-34, 2, 30, 38, math.radians(-12 - 10 * kick), style.BEAK, near=False)
        draw_foot(66, 4, 30, 38, math.radians(12 + 10 * kick), style.BEAK, near=True)
    else:
        draw_foot(46, 20, 36, 14, 0.0, style.BEAK, near=True)

    # --------------------------------------------------------------- arms over belly
    if far_name == "crossed":
        draw_flipper("crossed", near=False)
    elif far_name == "reach_in":
        draw_flipper(far_name, near=False, seamless=True)
    if near_name == "crossed":
        draw_flipper(near_name, near=True)
    elif near_name == "reach_in":
        draw_flipper(near_name, near=True, seamless=True)

    # --------------------------------------------------------------- face
    if blush > 0.0:
        for cx, cy, rx, ry in ((-40, -176, 17, 10), (88, -174, 15, 9)):
            cheek = TH(_ellipse(cx, cy, rx, ry))
            # Clip to the body so the blurred tile never leaves a square edge.
            style.clipped_soft_band(canvas, body_c * k, cheek * k,
                                    style.rgba(style.BLUSH, int(255 * blush)),
                                    blur_of(9))

    look_x = float(look[0]) * 7.5
    look_y = float(look[1]) * 7.5
    far_eye = (-14.0 + look_x, -200.0 + look_y)
    near_eye = (60.0 + look_x, -198.0 + look_y)

    for ex, ey, rx, ry, is_near in ((*far_eye, 13.0, 16.0, False),
                                    (*near_eye, 14.0, 17.0, True)):
        outer_sign = 1 if is_near else -1
        if eyes in ("closed", "happy") or blink >= 0.9:
            draw_arc_eye(ex, ey, rx, ry, happy=(eyes == "happy"))
        else:
            draw_flat_eye(ex, ey, rx, ry, outer_sign)

    for ex, ey, ry, is_near in ((*far_eye, 16.0, False),
                                (*near_eye, 17.0, True)):
        draw_brow(ex, ey, ry, brows, is_near)

    # --------------------------------------------------------------- beak
    if mouth in ("talk", "shout", "smirk"):
        default_open = {"talk": 0.50, "shout": 0.90, "smirk": 0.32}[mouth]
        mouth_open = _clamp(float(pose.get("mouth_open", default_open)))
        shift = 4.0 if mouth == "smirk" else 0.0
        draw_beak_open(mouth_open * 12.0, shift)
    else:
        draw_beak_closed()
        if mouth == "smile":
            line = np.array([[15, -158], [24, -154], [33, -158]])
        elif mouth == "frown":
            line = np.array([[15, -154], [24, -159], [33, -154]])
        else:
            line = None
        if line is not None:
            style.stroke(draw, TH(line), k, width=style.lw(k, style.STROKE_DETAIL))

    # The back arm crosses the chest and cups the beak: laid over the belly and
    # face, with its shoulder root trimmed so it blends into the body.
    if to_beak:
        draw_paddle(FLIPPERS["to_beak"], seamless=True)

    return canvas
