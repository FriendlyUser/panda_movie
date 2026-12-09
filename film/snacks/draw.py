"""The Free Snacks scene composer: set, two penguins, comic dressing, camera.

Everything is drawn in canonical 1920x1080 space and scaled by `k`, the canvas
pixels one canonical unit is worth.  The static igloo is cached by `set.py`, so
a frame only has to copy it and add the characters and comic overlays.  Nothing
here remembers the previous frame: the same pose always draws the same pixels,
so frames may be rendered alone or in any order.
"""
from PIL import Image

try:  # imported as `snacks.draw` from film/make.py
    from . import comic, penguin, style
    from . import set as setmod
except ImportError:  # pragma: no cover - direct script import
    import comic
    import penguin
    import style
    import set as setmod

BASE_W, BASE_H = style.BASE_W, style.BASE_H
SUPERSAMPLE = style.SUPERSAMPLE

PINK = style.PINK
BLUE = style.BLUE
INK = style.INK
WHITE = style.WHITE

ease_back_out = style.ease_back_out


def _as_opts(value, **defaults):
    """A dict of options from a dict, a single value, or None."""
    out = dict(defaults)
    if isinstance(value, dict):
        out.update(value)
    elif value is not None:
        out["value"] = value
    return out


def render_scene(size, pink_pose, blue_pose, pink_at=(690, 935), blue_at=(1260, 935),
                 pink_scale=1.0, blue_scale=1.0, bubble=None, cloud=None, zzz=None,
                 sparkles=None, boing_arcs=None, cam_offset=(0.0, 0.0), cam_zoom=1.0):
    """One whole frame: the igloo, Pink, Blue, the comic dressing, and a camera move.

    `size` is the finished frame size.  The scene is composed at
    `size * SUPERSAMPLE`, then reduced to `size` (an exact 2x box average, else
    LANCZOS), and the fixed cloud frame is laid on last.
    """
    W, H = int(size[0]), int(size[1])

    canvas = setmod.get_background(size).copy()
    k = canvas.width / float(BASE_W)

    penguin.draw_penguin(canvas, k, pink_at[0], pink_at[1], pink_scale, PINK,
                         pink_pose or {})
    penguin.draw_penguin(canvas, k, blue_at[0], blue_at[1], blue_scale, BLUE,
                         blue_pose or {})

    if boing_arcs is not None:
        opts = _as_opts(boing_arcs, pos=blue_at, strength=1.0)
        comic.draw_boing_arcs(canvas, k, opts.get("pos", blue_at),
                              opts.get("strength", 1.0))

    if sparkles is not None:
        opts = _as_opts(sparkles, center=(blue_at[0], blue_at[1] - 480), t=0.0,
                        appear=1.0)
        positions = opts.get("positions", opts.get("center"))
        comic.draw_sparkles(canvas, k, positions, opts.get("t", 0.0),
                            opts.get("appear", 1.0))

    if zzz is not None:
        opts = _as_opts(zzz, origin=(blue_at[0] + 80, blue_at[1] - 600), t=0.0)
        comic.draw_zzz(canvas, k, opts.get("origin"), opts.get("t", 0.0))

    if bubble is not None:
        opts = _as_opts(bubble)
        center = opts.get("center", (960, 230))
        tail_tip = opts.get("tail_tip", (center[0] + 60, center[1] + 170))
        bubble_style = opts.get("style", "dashed" if opts.get("dotted") else "solid")
        comic.draw_speech_bubble(canvas, k, opts.get("text", ""), center, tail_tip,
                                 opts.get("pop", 1.0), bubble_style,
                                 opts.get("font_size", 74))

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

    # An exact 2x supersample reduces with an area-average box, which is the
    # cleanest antialias for line art and far faster than a general LANCZOS.
    if canvas.width == 2 * W and canvas.height == 2 * H:
        frame = canvas.reduce(2)
    else:
        frame = canvas.resize((W, H), Image.LANCZOS)
    frame = frame.convert("RGB")

    # The dream cloud is a fixed frame around the finished picture, so it is laid
    # on after the camera and downscale.  That keeps it still under a camera move
    # and composites it at 1x instead of at the supersampled size.
    if cloud:
        opts = cloud if isinstance(cloud, dict) else dict(amount=cloud)
        frame = frame.convert("RGBA")
        comic.draw_cloud_border(frame, frame.width / float(BASE_W),
                                opts.get("t", 0.0), opts.get("amount", 1.0))
        frame = frame.convert("RGB")

    return frame
