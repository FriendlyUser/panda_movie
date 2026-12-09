"""S119 orbital_wide_homeward - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag earth_orbit (set module moon), palette earth_blue, gold, green, starlight, black. Transition: ['dissolve', 0.75, 'S120'].
"""

FRAMES = 330
SET = "moon"
CUES = {"moon_falls_behind": 2.500, "earth_fills_ahead": 7.500, "sunrise_gold_horizon": 10.000, "pod_homeward_arc": 12.500}
STILLS = (2.50, 7.50, 10.00, 12.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

