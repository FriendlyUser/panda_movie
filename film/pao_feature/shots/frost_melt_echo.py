"""S087 frost_melt_echo - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act4_the_climb_and_the_choice.md. Set tag loft (set module loft), palette green, cyan, frost. Transition: ['dissolve', 0.25, 'S088'].
"""

FRAMES = 360
SET = "loft"
CUES = {"frost_glints": 1.000, "breath_rolls": 4.000, "frost_melts": 5.250, "shoot_uncurls": 8.500}
STILLS = (1.00, 4.00, 5.25, 8.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

