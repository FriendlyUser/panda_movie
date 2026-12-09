"""S024 touchdown_helmet - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag moon_landing_field (set module moon), palette bone, slate, gold, earth_blue, starlight. Transition: ['dip', 0.75, 'S025'].
"""

FRAMES = 540
SET = "moon"
CUES = {"pads_bite": 0.500, "ramp_lowers": 3.750, "pao_at_hatch": 7.500, "dome_frame": 12.000, "earth_overhead": 16.000}
STILLS = (0.50, 3.75, 7.50, 12.00, 16.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

