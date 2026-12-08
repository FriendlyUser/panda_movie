"""S02 fake_sleep: Blue fakes a nap; Pink crosses her flippers and taps her foot."""
import math

from .. import draw as d

FRAMES = 75
CUES = {"cross": 0.0, "shut": 0.125, "tap1": 0.625, "snore1": 1.25, "tap2": 1.875, "snore2": 2.5}
STILLS = (0.3, 1.5, 2.6)

PINK_AT = (555, 795)
BLUE_AT = (1350, 785)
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

    pink = dict(facing=1, eye_mode="sly", look_dir=(0.45, 0.0), brow="grumpy",
                mouth_open=0.0, flipper_back="rest", flipper_front="crossed",
                foot_r_lift=(-26.0 * tap, 0.0))
    blue = dict(facing=-1, eye_mode="sleep" if asleep else "open",
                flipper_back="lounge", flipper_front="lounge",
                lean_deg=-21.0, breath=2.0 * snore, head_nod=-2.0 * snore)

    return d.render_scene(size, pink, blue, pink_at=PINK_AT, blue_at=BLUE_AT,
                          zzz=dict(origin=(1420, 390), t=t) if asleep else None)
