"""S004 amber_gust_yellow_leaf - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag last_grove (set module earth_valley), palette amber, green, gold, ash. Transition: ['dissolve', 0.5, 'S005'].
"""

FRAMES = 270
SET = "earth_valley"
CUES = {"gust_comb": 2.250, "leaf_let_go": 5.000, "nose_landing": 7.500, "worried_huff": 10.000}
STILLS = (2.25, 5.00, 7.50, 10.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

