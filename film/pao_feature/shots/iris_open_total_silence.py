"""S103 iris_open_total_silence - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag airlock_chamber (set module airlock), palette green, frost, red, black, starlight. Transition: ['cut', None, 'S104'].
"""

FRAMES = 420
SET = "airlock"
CUES = {"iris_grind_open": 1.250, "dome_air_zero": 5.000, "final_air_plume": 6.250, "total_silence": 8.750, "solitary_breath_returns": 12.500}
STILLS = (1.25, 5.00, 6.25, 8.75, 12.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

