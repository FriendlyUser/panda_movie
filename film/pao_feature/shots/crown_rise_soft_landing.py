"""S105 crown_rise_soft_landing - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag moon_crown (set module moon), palette green, starlight, slate, bone. Transition: ['dissolve', 0.5, 'S106'].
"""

FRAMES = 450
SET = "moon"
CUES = {"crown_iris_below": 1.000, "moon_gravity_arc": 3.750, "soft_crown_thump": 13.750}
STILLS = (1.00, 3.75, 13.75,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

