"""S035 pipeline_snap - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag dome (set module dome), palette frost, red, slate. Transition: ['cut', None, 'S036'].
"""

FRAMES = 180
SET = "dome"
CUES = {"pressure_climbs": 0.750, "pipe_snaps": 3.000, "shutter_drops": 5.500, "shutter_slams": 7.250}
STILLS = (0.75, 3.00, 5.50, 7.25,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

