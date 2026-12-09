"""S085 food_instinct - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act4_the_climb_and_the_choice.md. Set tag loft (set module loft), palette green, cyan, warm_cream. Transition: ['cut', None, 'S086'].
"""

FRAMES = 300
SET = "loft"
CUES = {"lean_in": 1.000, "sniff_one": 3.500, "lip_smack": 4.000, "capsule_lifted": 10.000}
STILLS = (1.00, 3.50, 4.00, 10.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

