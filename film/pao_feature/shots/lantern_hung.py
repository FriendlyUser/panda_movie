"""S029 lantern_hung - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag loft (set module loft), palette gold, cyan, amber. Transition: ['dissolve', 0.5, 'S030'].
"""

FRAMES = 330
SET = "loft"
CUES = {"ladder_creak": 1.500, "band_blinks": 4.500, "lantern_set": 5.500, "lantern_lit": 7.000, "light_steadies": 12.500}
STILLS = (1.50, 4.50, 5.50, 7.00, 12.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

