"""S108 hunger_in_vacuum - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag moon_crown (set module moon), palette green, starlight, frost, black. Transition: ['dissolve', 0.25, 'S109'].
"""

FRAMES = 330
SET = "moon"
CUES = {"tummy_rumble_vacuum": 5.000, "string_note_drops": 7.500, "paw_drifts_bellyward": 11.250}
STILLS = (5.00, 7.50, 11.25,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

