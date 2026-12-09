"""S03 whisper: in a cloud border, Pink whispers "FREE SNACKS." and Blue twitches."""
import math

from kit import fx

from .. import draw as d

FRAMES = 60
CUES = {"cloud": 0.0, "whisper": 0.375, "bubble": 0.625, "twitch": 1.875}
STILLS = (0.25, 1.1, 2.1)

PINK_AT = (675, 925)
BLUE_AT = (1275, 925)


def act(t):
    return None


def camera(t):
    return dict(at=(0.0, -5.0, 1.0), look=(0.0, 0.0, 1.0), lens=35)


def _whisper_mouth(t):
    """A soft murmur between 0.375 and 1.6 s, moving between 0.12 and 0.38."""
    saying = fx.smooth(t, CUES["whisper"], 0.12) * (1.0 - fx.smooth(t, 1.6, 0.2))
    return 0.12 + 0.26 * saying * (0.5 + 0.5 * math.sin(2.0 * math.pi * 5.5 * t))


def draw(frame_index, size=(1920, 1080)):
    t = frame_index / 24.0
    twitch = fx.smooth(t, CUES["twitch"], 0.18)

    pink = dict(facing=1, stance="sit", lean=6.0 * fx.smooth(t, 0.0, 0.3),
                eyes="half", look=(0.6, 0.0), blush=0.78, mouth="talk",
                brows="sly",
                mouth_open=_whisper_mouth(t), flipper_near="to_beak",
                flipper_far="rest", breath=0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.7))
    blue = dict(facing=-1, stance="sit", lean=-4.0,
                eyes="happy" if t >= CUES["twitch"] else "closed",
                mouth="smile", head_tilt=6.0 * twitch,
                flipper_near="rest", flipper_far="rest",
                breath=0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.4))

    pop = (t - CUES["bubble"]) / 0.38
    bubble = dict(text="FREE\nSNACKS.", center=(925, 290), tail_tip=(815, 445),
                  pop=pop, style="dashed", font_size=60)
    return d.render_scene(size, pink, blue, pink_at=PINK_AT, blue_at=BLUE_AT,
                          pink_scale=0.86, blue_scale=0.86,
                          bubble=bubble, cloud=dict(t=t, amount=1.0))
