"""S115 twin_cradle_seed_setdown - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag escape_pod_interior (set module escape_pod_interior), palette amber, cyan, green, warm_cream. Transition: ['dissolve', 0.33, 'S116'].
"""

FRAMES = 330
SET = "escape_pod_interior"
CUES = {"cabin_lamp_wakes": 1.000, "cradle_power_glow": 5.000, "seed_seated": 10.000, "clasp_one_click": 10.500, "clasp_two_click": 11.000}
STILLS = (1.00, 5.00, 10.00, 10.50, 11.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

