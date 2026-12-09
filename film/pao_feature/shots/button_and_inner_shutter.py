"""S102 button_and_inner_shutter - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag airlock_chamber (set module airlock), palette green, gold, amber, slate. Transition: ['cut', None, 'S103'].
"""

FRAMES = 360
SET = "airlock"
CUES = {"button_clunk": 2.500, "shutter_starts": 5.250, "lantern_gutters_final": 11.750, "inner_shutter_seals": 12.500}
STILLS = (2.50, 5.25, 11.75, 12.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

