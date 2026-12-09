"""S111 crater_pod_beacon - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag moon_crater_edge (set module moon), palette cyan, gold, green, ash, slate, starlight. Transition: ['dissolve', 0.33, 'S112'].
"""

FRAMES = 270
SET = "moon"
CUES = {"beacon_ping": 1.250, "pod_reveal": 2.000, "cyan_band_wake": 4.000, "hatch_welcome_glow": 9.250}
STILLS = (1.25, 2.00, 4.00, 9.25,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

