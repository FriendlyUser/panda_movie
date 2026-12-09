"""S116 seat_buckle_launch_button - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag escape_pod_interior (set module escape_pod_interior), palette amber, cyan, green, warm_cream, gold. Transition: ['cut', None, 'S117'].
"""

FRAMES = 360
SET = "escape_pod_interior"
CUES = {"harness_click": 5.500, "pinned_sketch_notice": 8.000, "launch_button_press": 13.750}
STILLS = (5.50, 8.00, 13.75,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

