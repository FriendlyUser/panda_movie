"""S041 sensor_buried - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag dome (set module dome), palette ash, cyan, gold. Transition: ['dissolve', 0.33, 'S042'].
"""

FRAMES = 360
SET = "dome"
CUES = {"soil_parted": 1.500, "sensor_wakes": 5.500, "wire_climbs": 10.000, "lantern_above": 14.500}
STILLS = (1.50, 5.50, 10.00, 14.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

