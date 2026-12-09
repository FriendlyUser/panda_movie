"""S037 resin_patch - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag dome (set module dome), palette gold, amber, frost. Transition: ['dissolve', 0.5, 'S038'].
"""

FRAMES = 300
SET = "dome"
CUES = {"harness_swing": 1.250, "lamp_cures": 5.000, "frost_halo": 9.000, "hairline_ticks": 12.000}
STILLS = (1.25, 5.00, 9.00, 12.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

