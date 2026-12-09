"""S019 cabin_g_force - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag ark_cabin (set module ark_cabin), palette cyan, warm_cream, slate, amber. Transition: ['cut', None, 'S020'].
"""

FRAMES = 210
SET = "ark_cabin"
CUES = {"g_force_push": 0.000, "box_slides": 2.000, "kibo_catch": 4.000, "crayon_caught": 6.000}
STILLS = (0.00, 2.00, 4.00, 6.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

