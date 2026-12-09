"""S081 warm_loft_return - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act4_the_climb_and_the_choice.md. Set tag loft (set module loft), palette gold, warm_cream, frost. Transition: ['dissolve', 0.5, 'S082'].
"""

FRAMES = 390
SET = "loft"
CUES = {"door_closes": 1.500, "dust_motes": 5.500, "pane_star": 10.500, "breath_steadies": 14.500}
STILLS = (1.50, 5.50, 10.50, 14.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

