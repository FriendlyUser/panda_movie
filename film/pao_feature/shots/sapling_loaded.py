"""S014 sapling_loaded - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag ark_bay_loading (set module ark_yard), palette green, cyan, gold, slate. Transition: ['cut', None, 'S015'].
"""

FRAMES = 360
SET = "ark_yard"
CUES = {"cradle_opens": 0.500, "cable_tightens": 3.000, "cylinder_descends": 8.000, "clamps_close": 12.000}
STILLS = (0.50, 3.00, 8.00, 12.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

