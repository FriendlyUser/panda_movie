"""S001 dust_ridge_overlook - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag last_valley_ridge (set module earth_valley), palette amber, green, ash. Transition: ['dissolve', 0.5, 'S002'].
"""

FRAMES = 420
SET = "earth_valley"
CUES = {"wind_gust": 3.750, "valley_mist": 6.250, "dry_leaf_skitter": 11.000, "green_glimmer": 13.750}
STILLS = (3.75, 6.25, 11.00, 13.75,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

