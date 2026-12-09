"""S100 hop_pop_helmet_seat - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag airlock_mouth (set module airlock), palette green, cyan, bone, slate. Transition: ['cut', None, 'S101'].
"""

FRAMES = 330
SET = "airlock"
CUES = {"helmet_pop": 3.750, "latch_click_one": 8.750, "latch_click_two": 11.250}
STILLS = (3.75, 8.75, 11.25,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

