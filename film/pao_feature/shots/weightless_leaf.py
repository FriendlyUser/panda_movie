"""S021 weightless_leaf - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag ark_cabin (set module ark_cabin), palette green, cyan, warm_cream, starlight. Transition: ['dissolve', 0.5, 'S022'].
"""

FRAMES = 420
SET = "ark_cabin"
CUES = {"leaf_slips": 1.000, "buckle_open": 6.000, "slow_tumble": 9.000, "floating_pat": 13.000}
STILLS = (1.00, 6.00, 9.00, 13.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

