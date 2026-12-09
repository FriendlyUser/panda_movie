"""S015 seed_rack_tap - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag ark_bay_loading (set module ark_yard), palette green, cyan, gold, slate. Transition: ['dissolve', 0.5, 'S016'].
"""

FRAMES = 360
SET = "ark_yard"
CUES = {"rack_seats": 1.500, "latch_snap": 3.500, "center_tap": 7.500, "noses_close": 10.500}
STILLS = (1.50, 3.50, 7.50, 10.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

