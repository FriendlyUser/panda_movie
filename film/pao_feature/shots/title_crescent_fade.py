"""S120 title_crescent_fade - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag earth_orbit (set module moon), palette earth_blue, gold, warm_cream, starlight, black. Transition: ['fade_out', 0.75, 'END'].
"""

FRAMES = 420
SET = "moon"
CUES = {"pao_title_fade_in": 5.000, "five_thousand_bell_struck": 7.500, "subtitle_rises": 7.750, "final_tummy_rumble": 13.750, "picture_fades_black": 16.750}
STILLS = (5.00, 7.50, 7.75, 13.75, 16.75,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

