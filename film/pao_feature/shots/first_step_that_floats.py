"""S104 first_step_that_floats - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag airlock_iris (set module airlock), palette green, starlight, frost, slate. Transition: ['dip', 1.0, 'S105'].
"""

FRAMES = 480
SET = "airlock"
CUES = {"foot_leaves_deck": 1.250, "step_never_lands": 3.750, "weightless_rise": 8.750, "iris_starlight": 13.750}
STILLS = (1.25, 3.75, 8.75, 13.75,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

