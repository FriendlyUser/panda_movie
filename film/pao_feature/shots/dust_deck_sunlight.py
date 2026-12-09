"""S020 dust_deck_sunlight - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag ark_ascent_exterior (set module ark_yard), palette amber, slate, starlight, gold. Transition: ['dissolve', 0.5, 'S021'].
"""

FRAMES = 270
SET = "ark_yard"
CUES = {"dust_break": 1.000, "first_star": 3.750, "booster_fires": 5.000, "peel_away": 6.500, "silent_height": 9.500}
STILLS = (1.00, 3.75, 5.00, 6.50, 9.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

