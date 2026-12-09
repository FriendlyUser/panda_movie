"""S117 hatch_seal_thruster_lift - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag moon_crater (set module moon), palette ash, bone, cyan, frost, starlight. Transition: ['dissolve', 0.5, 'S118'].
"""

FRAMES = 330
SET = "moon"
CUES = {"hatch_seals": 2.500, "thruster_vapour_bloom": 5.000, "vertical_liftoff": 7.500, "dome04_falls_away": 12.500}
STILLS = (2.50, 5.00, 7.50, 12.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

