"""S118 year_zero_counter - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag escape_pod_interior (set module escape_pod_interior), palette cyan, green, amber, warm_cream. Transition: ['dissolve', 0.75, 'S119'].
"""

FRAMES = 300
SET = "escape_pod_interior"
CUES = {"counter_holds_five_thousand": 2.500, "counter_rolls_cyan": 5.000, "year_zero_lands": 7.500, "dew_tip_glisten": 10.000}
STILLS = (2.50, 5.00, 7.50, 10.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

