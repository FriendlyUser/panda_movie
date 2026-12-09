"""S056 blast_door_grinds_open - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act3_awakening_and_ruin.md. Set tag vault (set module vault), palette slate, frost, starlight, black. Transition: ['dip', 1.0, 'S057'].
"""

FRAMES = 390
SET = "vault"
CUES = {"door_grind": 0.500, "air_seam_hiss": 2.750, "earthlight_spill": 4.000, "leak_whistle_birth": 9.000, "door_boom": 13.500}
STILLS = (0.50, 2.75, 4.00, 9.00, 13.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

