"""S04 where: Blue boings off the pillow in a burst of stars: "WHERE?"."""
import math

from kit import fx

from .. import draw as d

FRAMES = 75
CUES = {"boing": 0.0, "peak": 0.25, "bubble": 0.375, "sparkle": 0.625, "chord": 1.875}
STILLS = (0.15, 0.75, 2.2)

PINK_AT = (655, 925)
PILLOW_AT = (1305, 920)
PEAK_AT = (1285, 810)
RUG_AT = (1285, 925)


def act(t):
    return None


def camera(t):
    return dict(at=(0.0, -5.0, 1.0), look=(0.0, 0.0, 1.0), lens=35)


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def _blue(t):
    """Blue's boing: anticipation squash, launch to the peak, then a damped spring
    onto the rug. Returns (x, y, squash_x, squash_y)."""
    if t < 0.08:
        u = max(0.0, t) / 0.08
        return fx.mix(PILLOW_AT[0], PEAK_AT[0], 0.12 * u), PILLOW_AT[1] + 8.0 * u, 1.15, 0.85
    if t < CUES["peak"]:
        u = _ease((t - 0.08) / (CUES["peak"] - 0.08))
        return (fx.mix(PILLOW_AT[0], PEAK_AT[0], u),
                fx.mix(PILLOW_AT[1] + 8.0, PEAK_AT[1], u),
                fx.mix(1.15, 0.86, u), fx.mix(0.85, 1.18, u))
    u = t - CUES["peak"]
    spring = math.exp(-u * 6.0) * math.cos(2.0 * math.pi * 2.6 * u)
    return (RUG_AT[0] + (PEAK_AT[0] - RUG_AT[0]) * spring,
            RUG_AT[1] + (PEAK_AT[1] - RUG_AT[1]) * spring,
            1.0 - 0.14 * spring, 1.0 + 0.18 * spring)


def _shake(t):
    """A micro camera shake, damped out over the first 0.45 s."""
    if t >= 0.45:
        return (0.0, 0.0)
    damp = (1.0 - t / 0.45) ** 2 * math.exp(-t * 7.5)
    return (12.0 * damp * math.sin(t * 88.0), 8.0 * damp * math.cos(t * 71.0))


def _arcs(t):
    if not 0.06 <= t <= 0.45:
        return None
    return dict(pos=(1285, 935),
                strength=1.0 + 0.6 * math.sin(math.pi * (t - 0.06) / 0.39))


def draw(frame_index, size=(1920, 1080)):
    t = frame_index / 24.0
    bx, by, sx, sy = _blue(t)

    pink = dict(facing=1, stance="sit", flippers="crossed", eyes="half",
                brows="raised_one", mouth="smirk", look=(0.6, -0.05),
                breath=0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.5))
    blue = dict(facing=-1, stance="stand", eyes="wide", brows="up",
                mouth="shout", mouth_open=0.92 - 0.25 * fx.smooth(t, 1.8, 0.7),
                flipper_near="point", flipper_far="reach_in",
                squash=(sx, sy), look=(0.6, 0.0),
                breath=0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.2))

    pop = (t - CUES["bubble"]) / 0.22
    bubble = dict(text="WHERE?", center=(1005, 190), tail_tip=(1160, 420),
                  pop=pop, style="solid", font_size=100)
    return d.render_scene(
        size, pink, blue, pink_at=PINK_AT, blue_at=(bx, by),
        pink_scale=0.86, blue_scale=0.86, bubble=bubble,
        sparkles=dict(positions=[(1075, 480, 30.0), (1440, 410, 32.0),
                                 (1470, 535, 22.0)], t=t,
                      appear=fx.smooth(t, 0.35, 0.3)),
        boing_arcs=_arcs(t), cam_offset=_shake(t),
        cam_zoom=1.0 + 0.012 * math.exp(-t * 8.0))
