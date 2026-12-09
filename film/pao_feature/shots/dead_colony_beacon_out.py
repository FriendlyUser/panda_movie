"""S106 dead_colony_beacon_out - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag moon_colony (set module moon), palette ash, bone, red, green, starlight, slate. Transition: ['dissolve', 0.5, 'S107'].
"""

FRAMES = 420
SET = "moon"
CUES = {"sister_domes_sprawl": 2.500, "pipeline_ghost_plume": 7.500, "last_red_beacon_dies": 15.000}
STILLS = (2.50, 7.50, 15.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

