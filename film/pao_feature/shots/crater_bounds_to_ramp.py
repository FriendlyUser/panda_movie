"""S114 crater_bounds_to_ramp - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag moon_crater (set module moon), palette ash, bone, green, cyan, starlight. Transition: ['dissolve', 0.33, 'S115'].
"""

FRAMES = 360
SET = "moon"
CUES = {"touchdown_dust": 0.500, "first_bound": 2.500, "second_bound": 5.000, "boarding_ramp_landing": 10.000}
STILLS = (0.50, 2.50, 5.00, 10.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

