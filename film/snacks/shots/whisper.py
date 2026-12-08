"""S03 whisper: in a cloud border, Pink whispers "FREE SNACKS." and Blue twitches."""
import math

from kit import fx

from .. import draw as d

FRAMES = 60
CUES = {"cloud": 0.0, "whisper": 0.375, "bubble": 0.625, "twitch": 1.875}
STILLS = (0.25, 1.1, 2.1)

PINK_AT = (580, 795)
BLUE_AT = (1335, 785)


def act(t):
    return None


def camera(t):
    return dict(at=(0.0, -5.0, 1.0), look=(0.0, 0.0, 1.0), lens=35)


def _whisper_mouth(t):
    """A soft murmur between 0.375 and 1.6 s, moving between 0.15 and 0.38."""
    saying = fx.smooth(t, CUES["whisper"], 0.12) * (1.0 - fx.smooth(t, 1.6, 0.2))
    return 0.15 + 0.23 * saying * (0.5 + 0.5 * math.sin(2.0 * math.pi * 5.5 * t))


def draw(frame_index, size=(1920, 1080)):
    t = frame_index / 24.0
    twitch = fx.smooth(t, CUES["twitch"], 0.18)
    breathed = 0.95 + 0.05 * math.sin(2.0 * math.pi * t / 1.7)

    pink = dict(facing=1, eye_mode="open", look_dir=(0.55, 0.05), brow="none",
                mouth_open=_whisper_mouth(t), flipper_back="rest", flipper_front="whisper",
                lean_deg=7.5 * fx.smooth(t, 0.0, 0.3), head_nod=2.0)
    blue = dict(facing=-1, eye_mode="happy" if t >= CUES["twitch"] else "sleep",
                brow="smug" if t >= CUES["twitch"] else "none",
                flipper_back="lounge", flipper_front="lounge",
                lean_deg=-7.0, head_nod=4.0 * twitch,
                breath=0.5 * math.sin(2.0 * math.pi * t / 1.4))

    pop = (t - CUES["bubble"]) / 0.38
    bubble = dict(text="FREE\nSNACKS.", center=(935, 345), tail_tip=(715, 455),
                  pop=pop, dotted=True, font_size=60)
    return d.render_scene(size, pink, blue, pink_at=PINK_AT, blue_at=BLUE_AT,
                          bubble=bubble, cloud=dict(t=t, amount=breathed))
