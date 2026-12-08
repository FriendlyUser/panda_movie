"""S01 ask: Pink bounces in and asks for help; Blue lounges and glances back."""
import math

from kit import fx

from .. import draw as d

FRAMES = 90
CUES = {"bounce_in": 0.0, "bubble": 0.625, "chirp2": 1.25, "blink": 2.0, "glance": 2.5}
STILLS = (0.3, 1.25, 2.8)

RUG_Y = 795
BLUE_AT = (1350, 785)
BEAT = 0.625                                   # 96 bpm


def act(t):
    return None


def camera(t):
    return dict(at=(0.0, -5.0, 1.0), look=(0.0, 0.0, 1.0), lens=35)


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def _bounce_in(t):
    """Pink's way in over 0..0.65 s: x slides 495 -> 555 with two bouncy arcs,
    and squash/stretch as she lands. Returns (x, dy, squash_x, squash_y)."""
    if t >= 0.65:
        return 555.0, 0.0, 1.0, 1.0
    u = max(0.0, t) / 0.65
    x = fx.mix(495.0, 555.0, _ease(u))
    arc = abs(math.sin(2.0 * math.pi * u)) * 95.0 * (1.0 - u) ** 0.7
    landing = math.exp(-((u - 1.0) / 0.12) ** 2) + 0.6 * math.exp(-((u - 0.5) / 0.10) ** 2)
    sy = 1.0 - 0.16 * landing + 0.08 * arc / 95.0
    return x, -arc, 1.0 / math.sqrt(max(0.6, sy)), sy


def _talk(t):
    """Cheerful syllables from 0.6 to 3.1 s, with a bigger chirp at 1.25 s."""
    saying = fx.smooth(t, 0.6, 0.15) * (1.0 - fx.smooth(t, 3.1, 0.2))
    chirp = 0.5 + 0.5 * math.sin(2.0 * math.pi * 6.5 * t)
    return min(1.0, saying * (0.25 + 0.55 * chirp)
               + 0.25 * math.exp(-((t - CUES["chirp2"]) / 0.10) ** 2))


def _blink(t):
    return max(0.0, 1.0 - abs(t - CUES["blink"]) / 0.09)


def _half_blink(t):
    return 0.55 * max(0.0, 1.0 - abs(t - CUES["glance"]) / 0.18)


def draw(frame_index, size=(1920, 1080)):
    t = frame_index / 24.0
    x, dy, sx, sy = _bounce_in(t)
    breath = math.sin(2.0 * math.pi * t / BEAT)

    pink = dict(facing=1, eye_mode="open", blink=_blink(t), brow="none",
                mouth_open=_talk(t), flipper_back="rest", flipper_front="gesture",
                squash_x=sx, squash_y=sy, breath=breath, head_nod=2.5 + 2.0 * breath)
    blue = dict(facing=-1, eye_mode="open", blink=_half_blink(t),
                brow="raised" if t >= CUES["glance"] else "none",
                look_dir=(-0.45, -0.05), mouth_open=0.0,
                flipper_back="lounge", flipper_front="lounge",
                lean_deg=-18.0, head_nod=3.0,
                breath=0.7 * math.sin(2.0 * math.pi * t / 1.9 + 1.3))

    pop = (t - CUES["bubble"]) / 0.32
    bubble = dict(text="CAN YOU HELP\nCLEAN UP?", center=(945, 225),
                  tail_tip=(660, 395), pop=pop, font_size=56)
    return d.render_scene(size, pink, blue, pink_at=(x, RUG_Y + dy),
                          blue_at=BLUE_AT, bubble=bubble)
