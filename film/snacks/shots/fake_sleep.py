"""S02 fake_sleep: Blue fakes a nap; Pink crosses her flippers and taps her foot."""
import math

from .. import draw as d

FRAMES = 75
CUES = {"cross": 0.0, "shut": 0.125, "tap1": 0.625, "snore1": 1.25, "tap2": 1.875, "snore2": 2.5}
STILLS = (0.3, 1.5, 2.6)

PINK_AT = (655, 920)
BLUE_AT = (1295, 920)
SNORE = 1.25                                    # seconds between snores


def act(t):
    return None


def camera(t):
    return dict(at=(0.0, -5.0, 1.0), look=(0.0, 0.0, 1.0), lens=35)


def _tap(t, cue):
    """One sharp foot tap: up fast, down faster."""
    u = (t - cue) / 0.18
    if not 0.0 <= u <= 1.0:
        return 0.0
    return math.sin(math.pi * u) ** 3


def draw(frame_index, size=(1920, 1080)):
    t = frame_index / 24.0
    asleep = t >= CUES["shut"]
    tap = max(_tap(t, CUES["tap1"]), _tap(t, CUES["tap2"]))
    # peaks exactly on snore1 and snore2, exaggerated for comedy
    snore = math.cos(2.0 * math.pi * (t - CUES["snore1"]) / SNORE) if asleep else 0.0

    pink = dict(facing=1, stance="stand", flippers="crossed", eyes="half",
                brows="grumpy", mouth="frown", look=(0.6, 0.0), tap=tap,
                breath=0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.4))
    blue = dict(facing=-1, stance="sit", lean=-16, flippers="behind_head",
                eyes="closed" if asleep else "open", mouth="smile",
                breath=0.5 + 0.5 * snore)

    return d.render_scene(size, pink, blue, pink_at=PINK_AT, blue_at=BLUE_AT,
                          pink_scale=0.86, blue_scale=0.86,
                          zzz=dict(origin=(1365, 385), t=t) if asleep else None)
