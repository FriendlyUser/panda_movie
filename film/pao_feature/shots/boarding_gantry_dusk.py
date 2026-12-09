"""S016 boarding_gantry_dusk - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag ark_gantry_dusk (set module ark_yard), palette amber, starlight, warm_cream, black. Transition: ['dip', 0.75, 'S017'].
"""

FRAMES = 390
SET = "ark_yard"
CUES = {"ramp_lights": 1.000, "first_walker": 2.750, "pao_pauses": 11.000, "hatch_begins": 15.000}
STILLS = (1.00, 2.75, 11.00, 15.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

