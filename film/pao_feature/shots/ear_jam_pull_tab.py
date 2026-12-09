"""S099 ear_jam_pull_tab - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag airlock_mouth (set module airlock), palette green, cyan, bone, slate. Transition: ['cut', None, 'S100'].
"""

FRAMES = 270
SET = "airlock"
CUES = {"pull_tab_yank": 1.880, "ear_jam_squeak": 5.750, "determined_hop": 9.500}
STILLS = (1.88, 5.75, 9.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

