"""S097 one_pawed_stair_climb - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag airlock_steps (set module airlock), palette green, gold, red, slate. Transition: ['cut', None, 'S098'].
"""

FRAMES = 300
SET = "airlock"
CUES = {"wind_roar": 0.000, "gauge_18": 1.250, "gauge_14": 5.000, "gauge_10": 10.000}
STILLS = (0.00, 1.25, 5.00, 10.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

