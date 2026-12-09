"""Comic overlays for the Free Snacks shot: bubbles, cloud frame, sparkles.

Every overlay is composed on a local RGBA tile and then laid onto the canvas,
so translucent fades and rotations never punch holes in the scene. Shapes are
given in canonical 1920x1080 units and multiplied by `k`.
"""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

try:
    from . import style as st
except ImportError:  # pragma: no cover - direct script import
    import style as st

INK = st.INK
WHITE = st.WHITE
TEXT_INK = st.TEXT_INK
SPARKLE_FILL = (247, 215, 116, 255)
SPARKLE_EDGE = (201, 162, 74, 255)
ZZZ_FILL = (127, 149, 194, 255)
CLOUD_SHADOW = (176, 198, 224)
CLOUD_LINE = (150, 170, 196)


# ------------------------------------------------------------------ helpers
def _alpha(tile, amount):
    """Scale a tile's alpha channel (0..1) for a gentle fade."""
    amount = max(0.0, min(1.0, float(amount)))
    if amount >= 0.999:
        return tile
    a = tile.getchannel("A").point(lambda v: int(v * amount))
    tile.putalpha(a)
    return tile


def _blit(canvas, tile, anchor, target, scale=1.0, angle=0.0):
    """Composite `tile` so its local `anchor` lands on canonical `target`."""
    tw, th = tile.size
    ax, ay = anchor
    if abs(scale - 1.0) > 1e-4:
        s = max(0.01, scale)
        nw, nh = max(1, int(round(tw * s))), max(1, int(round(th * s)))
        tile = tile.resize((nw, nh), Image.LANCZOS)
        ax *= nw / float(tw)
        ay *= nh / float(th)
        tw, th = nw, nh
    if abs(angle) > 0.05:
        cx, cy = tw / 2.0, th / 2.0
        dx, dy = ax - cx, ay - cy
        a = math.radians(angle)
        ca, sa = math.cos(a), math.sin(a)
        dx, dy = dx * ca + dy * sa, -dx * sa + dy * ca
        tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
        ax = tile.size[0] / 2.0 + dx
        ay = tile.size[1] / 2.0 + dy
    canvas.alpha_composite(tile, (int(round(target[0] - ax)), int(round(target[1] - ay))))


def _text_metrics(text, font, spacing):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    box = d.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align="center")
    return box


def _tail_shape(center, rx, ry, tip, stroke):
    """Curved tapered tail in canonical units: ink outline and white interior."""
    ux, uy = tip[0] - center[0], tip[1] - center[1]
    n = math.hypot(ux, uy)
    if n < 1e-6:
        return None
    ux, uy = ux / n, uy / n
    tx, ty = -uy, ux
    ang = math.atan2(uy / ry, ux / rx)
    edge = (center[0] + rx * math.cos(ang), center[1] + ry * math.sin(ang))
    vx, vy = tip[0] - edge[0], tip[1] - edge[1]
    back = stroke * 1.7
    half = 32.0
    b1 = (edge[0] - ux * back + tx * half, edge[1] - uy * back + ty * half)
    b2 = (edge[0] - ux * back - tx * half, edge[1] - uy * back - ty * half)
    m1 = (0.5 * (b1[0] + tip[0]) + tx * 6.0,
          0.5 * (b1[1] + tip[1]) + ty * 6.0)
    m2 = (0.5 * (b2[0] + tip[0]) - tx * 6.0,
          0.5 * (b2[1] + tip[1]) - ty * 6.0)
    ink = [b1, m1, tip, m2, b2]

    iw = max(2.0, half - stroke * 1.15)
    wb1 = (edge[0] - ux * (back + stroke * 0.8) + tx * iw,
           edge[1] - uy * (back + stroke * 0.8) + ty * iw)
    wb2 = (edge[0] - ux * (back + stroke * 0.8) - tx * iw,
           edge[1] - uy * (back + stroke * 0.8) - ty * iw)
    tipw = (tip[0] + (edge[0] - tip[0]) * 0.05,
            tip[1] + (edge[1] - tip[1]) * 0.05)
    wm1 = (0.5 * (wb1[0] + tipw[0]) + tx * 2.0,
           0.5 * (wb1[1] + tipw[1]) + ty * 2.0)
    wm2 = (0.5 * (wb2[0] + tipw[0]) - tx * 2.0,
           0.5 * (wb2[1] + tipw[1]) - ty * 2.0)
    white = [wb1, wm1, tipw, wm2, wb2]
    return ink, white


def _dash_polylines(pts, dash, gap):
    """Split a polyline into dash sub-polylines (a simple marching pattern)."""
    if len(pts) < 2:
        return []
    out, cur = [], []
    on, remain = True, dash
    for i in range(len(pts) - 1):
        p0 = np.asarray(pts[i], dtype=np.float64)
        p1 = np.asarray(pts[i + 1], dtype=np.float64)
        seg = p1 - p0
        length = float(np.hypot(seg[0], seg[1]))
        if length < 1e-9:
            continue
        pos = 0.0
        while pos < length - 1e-9:
            take = min(remain, length - pos)
            q0 = p0 + seg * (pos / length)
            q1 = p0 + seg * ((pos + take) / length)
            if on:
                cur.append((float(q0[0]), float(q0[1])))
                cur.append((float(q1[0]), float(q1[1])))
            pos += take
            remain -= take
            if remain <= 1e-6:
                if on and cur:
                    out.append(cur)
                    cur = []
                on = not on
                remain = dash if on else gap
    if on and cur:
        out.append(cur)
    return out


def _draw_dashes(draw, pts, k, dash=16.0, gap=11.0, width=5.0, fill=INK):
    """Dashed path from points already in canvas pixels."""
    w = st.lw(k, width)
    r = w / 2.0
    for part in _dash_polylines(pts, dash * k, gap * k):
        draw.line(part, fill=fill, width=w, joint="curve")
        for x, y in (part[0], part[-1]):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def _ellipse_pts(center, rx, ry, steps=720):
    a = np.linspace(0.0, 2.0 * math.pi, steps, endpoint=True)
    return [(center[0] + rx * math.cos(t), center[1] + ry * math.sin(t)) for t in a]


# ------------------------------------------------------------------ bubble
def draw_speech_bubble(canvas, k, text, center, tail_tip, pop=1.0,
                       style="solid", font_size=74):
    """A true ellipse bubble (solid or dashed) with a short tapered tail."""
    dashed = (style == "dashed")
    pop = max(0.0, min(1.0, float(pop)))

    font_px = max(8, int(round(font_size * k)))
    font = st.load_font(font_px)
    spacing = max(2, int(round(font_size * 0.14 * k)))
    box = _text_metrics(text, font, spacing)
    text_w = (box[2] - box[0]) / float(k)
    text_h = (box[3] - box[1]) / float(k)

    rx = text_w / 2.0 + 70.0
    ry = text_h / 2.0 + 52.0
    stroke_px = st.lw(k, st.STROKE_MAIN)
    stroke = stroke_px / float(k)
    pad = 34.0

    left = min(center[0] - rx, tail_tip[0]) - pad - stroke
    top = min(center[1] - ry, tail_tip[1]) - pad - stroke
    right = max(center[0] + rx, tail_tip[0]) + pad + stroke
    bottom = max(center[1] + ry, tail_tip[1]) + pad + stroke
    ox, oy = int(math.floor(left * k)), int(math.floor(top * k))
    tw = max(4, int(math.ceil(right * k)) - ox)
    th = max(4, int(math.ceil(bottom * k)) - oy)

    tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)

    def P(pt):
        return ((pt[0] * k) - ox, (pt[1] * k) - oy)

    tail = _tail_shape(center, rx, ry, tail_tip, stroke)

    if dashed:
        d.ellipse([P((center[0] - rx, center[1] - ry))[0], P((center[0] - rx, center[1] - ry))[1],
                   P((center[0] + rx, center[1] + ry))[0], P((center[0] + rx, center[1] + ry))[1]],
                  fill=WHITE)
        ux, uy = tail_tip[0] - center[0], tail_tip[1] - center[1]
        norm = math.hypot(ux, uy)
        if norm < 1e-6:
            _draw_dashes(d, [P(p) for p in _ellipse_pts(center, rx, ry)], k)
        else:
            ux, uy = ux / norm, uy / norm
            tx, ty = -uy, ux
            # Parametric angle on the ellipse in the tail's direction, and the
            # half-opening that makes the tail base about 60 canonical units wide.
            t_mid = math.atan2(uy / max(ry, 1e-6), ux / max(rx, 1e-6))
            speed = math.hypot(rx * math.sin(t_mid), ry * math.cos(t_mid))
            dtheta = min(1.15, 30.0 / max(speed, 1e-6))
            e1 = (center[0] + rx * math.cos(t_mid - dtheta),
                  center[1] + ry * math.sin(t_mid - dtheta))
            e2 = (center[0] + rx * math.cos(t_mid + dtheta),
                  center[1] + ry * math.sin(t_mid + dtheta))
            # Gently concave sides so the tail reads as a cartoon speech spike.
            b1 = (0.5 * (e1[0] + tail_tip[0]) - tx * 6.0,
                  0.5 * (e1[1] + tail_tip[1]) - ty * 6.0)
            b2 = (0.5 * (e2[0] + tail_tip[0]) + tx * 6.0,
                  0.5 * (e2[1] + tail_tip[1]) + ty * 6.0)
            d.polygon([P(p) for p in (e1, b1, tail_tip, b2, e2)], fill=WHITE)
            # One open dashed arc: the gap at the tail keeps the contour unbroken.
            steps = max(48, int(round(720 * (1.0 - dtheta / math.pi))))
            angles = np.linspace(t_mid + dtheta, t_mid - dtheta + 2.0 * math.pi, steps)
            arc = [(center[0] + rx * math.cos(a), center[1] + ry * math.sin(a))
                   for a in angles]
            _draw_dashes(d, [P(p) for p in arc], k)
            _draw_dashes(d, [P(e1), P(b1), P(tail_tip)], k)
            _draw_dashes(d, [P(e2), P(b2), P(tail_tip)], k)
    else:
        s = stroke / 2.0
        outer = [P((center[0] - rx - s, center[1] - ry - s))[0],
                 P((center[0] - rx - s, center[1] - ry - s))[1],
                 P((center[0] + rx + s, center[1] + ry + s))[0],
                 P((center[0] + rx + s, center[1] + ry + s))[1]]
        d.ellipse(outer, fill=INK)
        if tail is not None:
            d.polygon([P(p) for p in tail[0]], fill=INK)
        inner = [P((center[0] - rx + s, center[1] - ry + s))[0],
                 P((center[0] - rx + s, center[1] - ry + s))[1],
                 P((center[0] + rx - s, center[1] + ry - s))[0],
                 P((center[0] + rx - s, center[1] + ry - s))[1]]
        d.ellipse(inner, fill=WHITE)
        if tail is not None:
            d.polygon([P(p) for p in tail[1]], fill=WHITE)

    d.multiline_text(P(center), text, font=font, fill=TEXT_INK, anchor="mm",
                     align="center", spacing=spacing)

    anchor = P(center)
    if dashed:
        drift = 12.0 * (1.0 - pop)
        _alpha(tile, pop)
        _blit(canvas, tile, anchor, ((center[0]) * k, (center[1] + drift) * k))
    else:
        s = st.ease_back_out(pop)
        if s < 0.02:
            return
        wobble = 0.0 if pop >= 0.999 else 2.2 * math.sin(pop * math.pi * 1.6) * (1.0 - pop)
        _blit(canvas, tile, anchor, (center[0] * k, center[1] * k), scale=s, angle=wobble)


# ------------------------------------------------------------------ cloud frame
def _round_path(x0, y0, x1, y1, corner, step_px=7.0):
    """Dense points along a rounded rectangle, clockwise."""
    rc = max(2.0, min(corner, 0.5 * min(x1 - x0, y1 - y0)))
    pts = []

    def line(a, b):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step_px))
        for i in range(n):
            u = i / float(n)
            pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))

    def arc(cx, cy, a0, a1, steps=12):
        for i in range(steps):
            u = i / float(steps)
            a = a0 + (a1 - a0) * u
            pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))

    line((x0 + rc, y0), (x1 - rc, y0))
    arc(x1 - rc, y0 + rc, -math.pi / 2, 0.0)
    line((x1, y0 + rc), (x1, y1 - rc))
    arc(x1 - rc, y1 - rc, 0.0, math.pi / 2)
    line((x1 - rc, y1), (x0 + rc, y1))
    arc(x0 + rc, y1 - rc, math.pi / 2, math.pi)
    line((x0, y1 - rc), (x0, y0 + rc))
    arc(x0 + rc, y0 + rc, math.pi, 1.5 * math.pi)
    return pts


def _hash01(i, seed):
    """Deterministic pseudo-random value in [0, 1) for puff jitter."""
    v = math.sin(i * 12.9898 + seed * 78.233) * 43758.5453
    return v - math.floor(v)


def _cloud_ring(rect, r_lo, r_hi, phase, step=1.28):
    """Overlapping round cloud puffs walking one rounded-rectangle edge.

    Puffs are laid down with irregular sizes and spacing so the silhouette reads
    as hand-drawn clouds rather than a regular gear-tooth scallop.
    """
    x0, y0, x1, y1 = rect
    r_avg = 0.5 * (r_lo + r_hi)
    path = _round_path(x0, y0, x1, y1, 1.7 * r_avg)
    arr = np.asarray(path, dtype=np.float64)
    if len(arr) < 2:
        return []
    loop = np.vstack([arr, arr[:1]])
    seg = np.linalg.norm(np.diff(loop, axis=0), axis=1)
    total = float(seg.sum())
    if total < 1e-6:
        return []
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    out = []
    d = 0.0
    i = 0
    while d < total:
        j = int(np.searchsorted(cum, d, side="right") - 1)
        j = max(0, min(j, len(seg) - 1))
        u = (d - cum[j]) / max(seg[j], 1e-9)
        x = loop[j, 0] + (loop[j + 1, 0] - loop[j, 0]) * u
        y = loop[j, 1] + (loop[j + 1, 1] - loop[j, 1]) * u
        # Mix two waves with a hash so neighbouring puffs swell and shrink
        # unevenly, like hand-drawn cloud lobes.
        wave = 0.5 + 0.5 * math.sin(i * 2.399 + phase)
        wave2 = 0.5 + 0.5 * math.sin(i * 5.11 + 1.7 * phase)
        r = r_lo + (r_hi - r_lo) * (0.55 * wave + 0.25 * wave2
                                    + 0.20 * _hash01(i * 3.1, phase))
        out.append((x, y, r))
        # Advance by a fraction of the radius: neighbours overlap into lobes,
        # and the jittered step keeps the spacing from looking machine-regular.
        d += r * (0.72 + 0.40 * _hash01(i, phase))
        i += 1
    return out


def _discs_mask(size, discs):
    """The union of a set of filled discs, as an L mask."""
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for cx, cy, r in discs:
        rr = max(0.5, r)
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=255)
    return mask


def _band(mask, radius):
    """A thin band just inside a binary mask's boundary, without rank filters."""
    r = max(1.0, float(radius))
    eroded = mask.filter(ImageFilter.GaussianBlur(r))
    eroded = eroded.point(lambda v: 255 if v >= 244 else 0)
    return ImageChops.subtract(mask, eroded)


_CLOUD_CACHE = {}


def _build_cloud(size):
    """The dream frame at full opacity, built once per canvas size.

    It is a static comic frame, so it is cached rather than redrawn every frame;
    only its overall opacity changes from frame to frame.
    """
    w, h = size
    # Compose at most at 1080p, then scale up in one go: 4x less work at 4K and
    # full resolution at 1080p.
    scale = min(1.0, float(st.BASE_W) / w)
    ws, wh = max(8, int(round(w * scale))), max(8, int(round(h * scale)))
    kk = (w / float(st.BASE_W)) * scale
    phase = 0.4

    # The hole: a rectangle with big puffs biting in from every edge.  The
    # border is deliberately thick, like the reference's pillowy frame, and the
    # bottom edge is kept shallow so the characters' feet stay visible.
    ix0, iy0 = 96.0 * kk, 50.0 * kk
    ix1, iy1 = ws - 96.0 * kk, wh - 2.0 * kk
    r_lo, r_hi = 100.0 * kk, 158.0 * kk
    inner = _cloud_ring((ix0, iy0, ix1, iy1), r_lo, r_hi, phase, step=1.30)
    # Keep the top puffs from swallowing the speech bubble, and the bottom puffs
    # from covering the feet: cap the radius near those edges.
    inner = [(x, y, (min(r, 120.0 * kk) if y < 0.20 * wh
                     else min(r, 80.0 * kk) if y > 0.87 * wh else r))
             for x, y, r in inner]
    inner_m = _discs_mask((ws, wh), inner)
    rect = Image.new("L", (ws, wh), 0)
    ImageDraw.Draw(rect).rounded_rectangle(
        [ix0, iy0, ix1, iy1], radius=1.7 * 0.5 * (r_lo + r_hi), fill=255)
    hole = ImageChops.subtract(rect, inner_m).filter(ImageFilter.GaussianBlur(1.2 * kk))
    page = ImageChops.invert(hole)

    overlay = Image.new("RGBA", (ws, wh), (0, 0, 0, 0))
    overlay.paste((255, 255, 255, 255), (0, 0), page)

    # Soft blue shading just inside the white rim: the cloud's own volume, so the
    # puffs read as rounded clouds instead of a flat cut-out.
    rim = ImageChops.subtract(page, page.filter(ImageFilter.GaussianBlur(10.0 * kk)))
    rim = rim.filter(ImageFilter.GaussianBlur(6.0 * kk))
    puff = Image.new("RGBA", (ws, wh), (206, 222, 240, 0))
    puff.putalpha(rim.point(lambda v: min(130, int(v * 0.95))))
    overlay.alpha_composite(puff)

    # Soft blue-grey cloud shadow on the scene side of the inner scallops.
    fac = 0.5
    sw, sh = max(8, int(ws * fac)), max(8, int(wh * fac))
    hole_s = hole.resize((sw, sh), Image.BILINEAR)
    blur_s = hole_s.filter(ImageFilter.GaussianBlur(max(1.0, 24.0 * kk * fac)))
    band_s = ImageChops.subtract(hole_s, blur_s).point(
        lambda v: min(255, int(v * 1.9)))
    shadow = Image.new("RGBA", (ws, wh), CLOUD_SHADOW + (0,))
    shadow.putalpha(band_s.resize((ws, wh), Image.BILINEAR))
    overlay.alpha_composite(shadow)

    # Slate outline along the scene-facing cloud edge.
    line = Image.new("RGBA", (ws, wh), CLOUD_LINE + (0,))
    line.putalpha(_band(hole, 2.2 * kk))
    overlay.alpha_composite(line)

    # A fainter outer scallop near the page edge for the fluffy silhouette.
    ox0, oy0 = 4.0 * kk, 4.0 * kk
    ox1, oy1 = ws - 4.0 * kk, wh - 4.0 * kk
    outer = _cloud_ring((ox0, oy0, ox1, oy1), 70.0 * kk, 96.0 * kk,
                        phase + 1.7, step=1.55)
    outer_m = _discs_mask((ws, wh), outer).filter(ImageFilter.GaussianBlur(1.2 * kk))
    outer_a = _band(outer_m, 1.6 * kk).point(lambda v: int(v * 0.35))
    outer_line = Image.new("RGBA", (ws, wh), CLOUD_LINE + (0,))
    outer_line.putalpha(outer_a)
    overlay.alpha_composite(outer_line)

    return overlay.resize((w, h), Image.BILINEAR)


def draw_cloud_border(canvas, k, t, amount=1.0):
    """The S03 dream frame: big overlapping cloud puffs around a scalloped hole,
    a white page, a slate outline on the scene side, and a soft blue shadow.

    The hole is a rounded rectangle with cloud puffs biting into it from every
    edge, so the white border bulges into the scene like the reference.  Edges
    are unions of convex discs (never a sawtooth), and the outline is a thin band
    taken from the union silhouette, so no circle line shows inside the frame.
    """
    amount = max(0.0, min(1.0, float(amount)))
    if amount <= 0.001:
        return
    overlay = _CLOUD_CACHE.get(canvas.size)
    if overlay is None:
        overlay = _build_cloud(canvas.size)
        _CLOUD_CACHE[canvas.size] = overlay
    if amount >= 0.999:
        canvas.alpha_composite(overlay)
    else:
        faded = overlay.copy()
        faded.putalpha(overlay.getchannel("A").point(lambda v: int(v * amount)))
        canvas.alpha_composite(faded)


# ------------------------------------------------------------------ sparkles
def _sparkle_poly(cx, cy, R, rot):
    pts = []
    steps = 9
    for q in range(4):
        a0 = rot + q * math.pi / 2.0
        a1 = a0 + math.pi / 2.0
        am = 0.5 * (a0 + a1)
        p0 = (cx + R * math.cos(a0), cy + R * math.sin(a0))
        p1 = (cx + R * math.cos(a1), cy + R * math.sin(a1))
        c = (cx + R * 0.17 * math.cos(am), cy + R * 0.17 * math.sin(am))
        for j in range(steps):
            u = j / float(steps)
            x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0]
            y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1]
            pts.append((x, y))
    return pts


def draw_sparkles(canvas, k, positions, t, appear=1.0):
    """2-4 concave four-point twinkles near Blue's head."""
    appear = max(0.0, min(1.0, float(appear)))
    if appear <= 0.001:
        return
    if positions is None:
        positions = [(1392, 430, 31.0), (1478, 356, 22.0), (1318, 338, 16.0)]
    elif len(positions) == 2 and not isinstance(positions[0], (tuple, list)):
        cx, cy = positions
        positions = [(cx, cy - 62, 26.0), (cx + 84, cy - 122, 18.0),
                     (cx - 70, cy - 146, 14.0)]

    rmax = max([float(p[2]) for p in positions] + [10.0])
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    pad = rmax + 12.0 * k
    ox = int(math.floor((min(xs) - pad) * k))
    oy = int(math.floor((min(ys) - pad) * k))
    tw = max(4, int(math.ceil((max(xs) + pad) * k)) - ox)
    th = max(4, int(math.ceil((max(ys) + pad) * k)) - oy)

    tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    for i, (cx, cy, base_r) in enumerate(positions):
        twinkle = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(2.2 * t + i * 1.9))
        R = base_r * twinkle * appear
        rot = 0.5 * t + i * 0.7
        pts = [(x * k - ox, y * k - oy) for x, y in _sparkle_poly(cx, cy, R, rot)]
        d.polygon(pts, fill=SPARKLE_FILL, outline=SPARKLE_EDGE,
                  width=max(2, int(round(3.0 * k))))
    _alpha(tile, appear)
    canvas.alpha_composite(tile, (ox, oy))


# ------------------------------------------------------------------ Zzz
def draw_zzz(canvas, k, origin, t):
    """Three bold Z/z letters rising and fading above Blue's head."""
    letters = ("Z", "z", "z")
    sizes = (46, 38, 30)
    for i, (ch, size) in enumerate(zip(letters, sizes)):
        p = (t * 0.55 + i * 0.30) % 1.0
        fade = min(1.0, p / 0.18) * (1.0 - p) ** 0.9
        if fade <= 0.02:
            continue
        x = origin[0] + 14.0 + p * (34.0 + i * 20.0) + i * 5.0
        y = origin[1] - 12.0 - p * (118.0 + i * 10.0)
        font = st.load_font(max(8, int(round(size * k))))
        sw = max(1, int(round(3.0 * k)))
        bbox = font.getbbox(ch, stroke_width=sw)
        tw = bbox[2] - bbox[0] + 8
        th = bbox[3] - bbox[1] + 8
        tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((4 - bbox[0], 4 - bbox[1]), ch, font=font,
                                  fill=ZZZ_FILL, stroke_width=sw,
                                  stroke_fill=(255, 255, 255, 255))
        _alpha(tile, fade)
        canvas.alpha_composite(tile, (int(round(x * k - tw / 2.0)),
                                      int(round(y * k - th / 2.0))))


# ------------------------------------------------------------------ boings
def draw_boing_arcs(canvas, k, pos, strength=1.0):
    """Three short tapered ink motion arcs on each side of Blue's feet."""
    strength = max(0.0, min(1.5, float(strength)))
    if strength <= 0.01:
        return
    draw = ImageDraw.Draw(canvas, "RGBA")
    for side in (-1, 1):
        for i in range(3):
            r = (64.0 + i * 26.0) * strength
            span = math.radians(30.0)
            start = math.radians(90.0 - side * (58.0 + i * 7.0)) - span * 0.5
            pts = []
            steps = 8
            for j in range(steps + 1):
                a = start + span * j / steps
                pts.append((pos[0] + r * math.cos(a), pos[1] - 18.0 + r * math.sin(a)))
            for j in range(steps):
                w0 = (8.0 - i * 1.6) * (1.0 - j / float(steps)) + 2.0
                st.stroke(draw, [pts[j], pts[j + 1]], k, fill=INK,
                          width=st.lw(k, w0))
