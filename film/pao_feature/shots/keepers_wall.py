"""S030 keepers_wall - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag loft (set module loft), palette warm_cream, sepia, green. Transition: ['dissolve', 0.5, 'S031'].
"""

FRAMES = 360
SET = "loft"
CUES = {"last_hand_drawn": 1.250, "paper_lifted": 5.250, "pin_pressed": 9.000, "wall_complete": 14.250}
STILLS = (1.25, 5.25, 9.00, 14.25,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

