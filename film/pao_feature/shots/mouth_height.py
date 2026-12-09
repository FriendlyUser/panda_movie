"""S086 mouth_height - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act4_the_climb_and_the_choice.md. Set tag loft (set module loft), palette green, cyan, amber. Transition: ['dissolve', 0.25, 'S087'].
"""

FRAMES = 330
SET = "loft"
CUES = {"jaw_opens": 0.750, "capsule_at_mouth": 2.000, "chord_thins": 4.000, "held_note": 13.000}
STILLS = (0.75, 2.00, 4.00, 13.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

